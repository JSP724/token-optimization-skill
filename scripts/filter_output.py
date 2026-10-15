#!/usr/bin/env python3
"""Shrink noisy command output before it enters an LLM context.

The filter is deterministic, dependency-free, and reversible by rerunning the
original command without it. It preserves important diagnostic lines first,
then bounded head/tail context.
"""

from __future__ import annotations

import argparse
import re
import subprocess
import sys
from collections import Counter
from dataclasses import dataclass


ANSI = re.compile(r"\x1b\[[0-?]*[ -/]*[@-~]")
TRUNCATION_MARKER = " … [line truncated]"
IMPORTANT = re.compile(
    r"\b(error|fail(?:ed|ure)?|fatal|exception|traceback|panic|warning|warn|"
    r"denied|forbidden|unauthorized|timeout|timed out|segfault)\b",
    re.I,
)
SECRET_PATTERNS = (
    re.compile(r"\bsk-[A-Za-z0-9_-]{16,}\b"),
    re.compile(r"\b(?:ghp|gho|ghu|ghs|ghr)_[A-Za-z0-9]{20,}\b"),
    re.compile(r"\bAKIA[0-9A-Z]{16}\b"),
    re.compile(r"(?i)\b(Bearer\s+)[A-Za-z0-9._~+/=-]{16,}"),
    re.compile(
        r"(?i)\b(api[_-]?key|token|secret|password)\s*[:=]\s*"
        r"(['\"]?)[^\s,'\"]{8,}\2"
    ),
)


@dataclass(frozen=True)
class Profile:
    max_lines: int
    max_chars: int
    head: int
    tail: int


PROFILES = {
    "lite": Profile(160, 16000, 40, 50),
    "balanced": Profile(80, 8000, 20, 25),
    "ultra": Profile(40, 4000, 10, 12),
    "diagnostic": Profile(240, 24000, 80, 80),
    "compact": Profile(60, 6000, 15, 20),  # legacy alias
}


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--profile", choices=PROFILES, default="balanced")
    parser.add_argument("--max-lines", type=int)
    parser.add_argument("--max-chars", type=int)
    parser.add_argument("--head", type=int)
    parser.add_argument("--tail", type=int)
    parser.add_argument("--dedupe", action="store_true", help="collapse consecutive duplicates")
    parser.add_argument(
        "--keep",
        action="append",
        default=[],
        help="case-insensitive regex; matching lines receive diagnostic priority",
    )
    parser.add_argument(
        "--summary",
        action="store_true",
        help="append counts for the most frequent repeated lines",
    )
    parser.add_argument(
        "--no-redact",
        dest="redact",
        action="store_false",
        help="disable default redaction of common secret formats",
    )
    parser.add_argument(
        "--run",
        nargs=argparse.REMAINDER,
        help="run a command directly (no shell), filter its combined output, and preserve its exit code; put filter options before --run",
    )
    parser.set_defaults(redact=True)
    args = parser.parse_args()

    profile = PROFILES[args.profile]
    args.max_lines = profile.max_lines if args.max_lines is None else args.max_lines
    args.max_chars = profile.max_chars if args.max_chars is None else args.max_chars
    args.head = profile.head if args.head is None else args.head
    args.tail = profile.tail if args.tail is None else args.tail
    for name in ("max_lines", "max_chars", "head", "tail"):
        if getattr(args, name) < 0:
            parser.error(f"--{name.replace('_', '-')} must be non-negative")
    if args.max_lines == 0 or args.max_chars == 0:
        parser.error("--max-lines and --max-chars must be greater than zero")
    try:
        args.keep_patterns = [re.compile(value, re.I) for value in args.keep]
    except re.error as exc:
        parser.error(f"invalid --keep regex: {exc}")
    if args.run is not None and not args.run:
        parser.error("--run requires a command")
    return args


def redact_secrets(line: str) -> str:
    result = line
    for index, pattern in enumerate(SECRET_PATTERNS):
        if index == 3:
            result = pattern.sub(r"\1[REDACTED]", result)
        elif index == 4:
            result = pattern.sub(r"\1=[REDACTED]", result)
        else:
            result = pattern.sub("[REDACTED]", result)
    return result


def clean(raw_lines: list[str], args: argparse.Namespace) -> tuple[list[str], Counter[str]]:
    normalized: list[str] = []
    for raw in raw_lines:
        line = ANSI.sub("", raw).rstrip()
        if not line.strip():
            continue
        normalized.append(redact_secrets(line) if args.redact else line)

    counts = Counter(normalized)
    if not args.dedupe:
        return normalized, counts

    deduped: list[str] = []
    previous = None
    for line in normalized:
        if line != previous:
            deduped.append(line)
        previous = line
    return deduped, counts


def is_important(line: str, args: argparse.Namespace) -> bool:
    return bool(IMPORTANT.search(line) or any(pattern.search(line) for pattern in args.keep_patterns))


def bound_line(line: str, max_chars: int) -> str:
    if len(line) <= max_chars:
        return line
    if max_chars <= len(TRUNCATION_MARKER):
        return line[:max_chars]
    return line[: max_chars - len(TRUNCATION_MARKER)] + TRUNCATION_MARKER


def select(lines: list[str], args: argparse.Namespace) -> list[str]:
    lines = [bound_line(line, args.max_chars) for line in lines]
    total_chars = sum(len(line) for line in lines) + max(0, len(lines) - 1)
    if len(lines) <= args.max_lines and total_chars <= args.max_chars:
        return lines

    # Reserve one line and enough characters for the omission marker. This
    # makes the documented limits hard bounds, including the marker itself.
    indices: list[int] = []
    for index in dict.fromkeys(
        [i for i, line in enumerate(lines) if is_important(line, args)]
        + list(range(min(args.head, len(lines))))
        + list(range(max(0, len(lines) - args.tail), len(lines)))
    ):
        if len(indices) >= max(0, args.max_lines - 1):
            continue
        proposed = sorted([*indices, index])
        omitted = len(lines) - len(proposed)
        marker = f"[... {omitted} omitted ...]"
        candidate = [lines[i] for i in proposed] + [marker]
        if len("\n".join(candidate)) <= args.max_chars:
            indices.append(index)
    omitted = len(lines) - len(indices)
    marker = f"[... {omitted} omitted ...]"
    marker = marker[: args.max_chars]
    result = [lines[index] for index in sorted(indices)]
    result.append(marker)
    return result


def append_within_budget(result: list[str], additions: list[str], args: argparse.Namespace) -> list[str]:
    bounded = list(result)
    for line in additions:
        if len(bounded) >= args.max_lines:
            break
        if len("\n".join([*bounded, line])) > args.max_chars:
            break
        bounded.append(line)
    return bounded


def main() -> int:
    args = parse_args()
    exit_code = 0
    if args.run is not None:
        try:
            completed = subprocess.run(
                args.run,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
                check=False,
                shell=False,
            )
        except OSError as exc:
            sys.stderr.write(f"filter_output: could not run command: {exc}\n")
            return 127
        raw_output = completed.stdout
        exit_code = completed.returncode
    else:
        raw_output = sys.stdin.read()
    lines, counts = clean(raw_output.splitlines(), args)
    result = select(lines, args)
    if args.summary:
        repeated = [(line, count) for line, count in counts.items() if count > 1]
        if repeated:
            additions = ["Repeated lines:"] + [
                f"{count}x {line}"
                for line, count in sorted(repeated, key=lambda item: (-item[1], item[0]))[:20]
            ]
            result = append_within_budget(result, additions, args)
    if result:
        sys.stdout.write("\n".join(result) + "\n")
    return exit_code


if __name__ == "__main__":
    raise SystemExit(main())

