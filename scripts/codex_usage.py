#!/usr/bin/env python3
"""Read full Codex JSONL logs; print observed usage, never prompts or paths."""
import argparse
import json
from pathlib import Path

KEYS = ("input_tokens", "cached_input_tokens", "output_tokens", "reasoning_output_tokens")

def scan(lines, fallback):
    r = dict(id=fallback, child=False, parent=None, malformed=0,
             regressions=0, snapshots=0, turns={})
    previous = (0,) * len(KEYS)
    turn = "unassigned"
    for lineno, line in enumerate(lines, 1):
        try:
            event = json.loads(line)
            if not isinstance(event, dict):
                raise ValueError
        except ValueError:
            r["malformed"] += 1
            continue
        p = event.get("payload")
        if not isinstance(p, dict):
            continue
        if event.get("type") == "session_meta":
            sid = p.get("id")
            if isinstance(sid, str) and sid:
                r["id"] = sid
            source = p.get("source")
            if isinstance(source, dict) and "subagent" in source:
                r["child"] = True
                child = source["subagent"]
                spawn = child.get("thread_spawn") if isinstance(child, dict) else None
                if isinstance(spawn, dict):
                    r["parent"] = spawn.get("parent_thread_id")
        if event.get("type") != "event_msg":
            continue
        kind = p.get("type")
        if kind in ("task_started", "turn_started"):
            turn = str(p.get("turn_id") or f"line:{lineno}")
        if kind != "token_count":
            continue
        info = p.get("info")
        usage = info.get("total_token_usage") if isinstance(info, dict) else None
        if not isinstance(usage, dict):
            continue
        now = tuple(usage.get(k, 0) for k in KEYS)
        if (any(type(v) is not int or v < 0 for v in now)
                or now[1] > now[0] or now[3] > now[2]):
            r["malformed"] += 1
            continue
        delta = tuple(a - b for a, b in zip(now, previous))
        if min(delta) < 0 or delta[1] > delta[0] or delta[3] > delta[2]:
            r["regressions"] += 1
            continue
        if not any(delta):
            continue
        previous = now
        r["snapshots"] += 1
        counts = r["turns"].setdefault(turn, dict.fromkeys(KEYS, 0))
        for key, n in zip(KEYS, delta):
            counts[key] += n
    for counts in r["turns"].values():
        counts["uncached_input_tokens"] = counts[KEYS[0]] - counts[KEYS[1]]
    return r, previous

def render_sessions(reports):
    """Assign labels after deduplication, scoped to this report only."""
    session_ids = {}
    turn_ids = {}

    def session_label(value):
        if not isinstance(value, str) or not value:
            return None
        return session_ids.setdefault(value, f"session-{len(session_ids) + 1}")

    rendered = []
    for report in reports:
        turns = {}
        for turn, counts in report["turns"].items():
            label = turn_ids.setdefault(turn, f"turn-{len(turn_ids) + 1}")
            turns[label] = counts
        rendered.append({
            **report,
            "id": session_label(report["id"]),
            "parent": session_label(report["parent"]),
            "turns": turns,
        })
    return rendered


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("logs", nargs="+", type=Path)
    args = parser.parse_args()
    sessions, unreadable = {}, []
    duplicates = 0
    for i, path in enumerate(args.logs, 1):
        try:
            with path.open(encoding="utf-8", errors="replace") as f:
                report, high = scan(f, f"log:{i}")
        except OSError:
            unreadable.append(i)
            continue
        sid = report["id"]
        score = (high[0] + high[2], report["snapshots"], -report["malformed"])
        duplicates += sid in sessions
        if sid not in sessions or score > sessions[sid][0]:
            sessions[sid] = (score, report)
    print(json.dumps({"sessions": render_sessions(report for _, report in sessions.values()),
                      "duplicate_logs": duplicates,
                      "unreadable_log_numbers": unreadable}, indent=2))
    return bool(unreadable)

if __name__ == "__main__":
    raise SystemExit(main())
