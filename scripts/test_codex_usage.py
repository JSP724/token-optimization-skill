import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from codex_usage import scan

def event(kind, **fields):
    return json.dumps({"type": "event_msg", "payload": {"type": kind, **fields}})

def usage(i, c, o):
    return event("token_count", info={"total_token_usage": {
        "input_tokens": i, "cached_input_tokens": c, "output_tokens": o}})

class MonitorTest(unittest.TestCase):
    def test_usage(self):
        meta = json.dumps({"type": "session_meta", "payload": {
            "id": "child", "source": {"subagent": {
                "thread_spawn": {"parent_thread_id": "parent"}}}}})
        log = [meta, event("task_started", turn_id="first"),
               usage(10, 4, 3), usage(10, 4, 3), "{",
               event("task_started", turn_id="second"),
               usage(1, 0, 0), usage(15, 5, 5)]
        r, high = scan(log, "log")
        self.assertEqual(high, (15, 5, 5, 0))
        self.assertEqual(r["snapshots"], 2)
        self.assertEqual(r["malformed"], 1)
        self.assertEqual(r["regressions"], 1)
        self.assertEqual(r["parent"], "parent")
        self.assertTrue(r["child"])
        self.assertEqual(r["turns"]["second"]["uncached_input_tokens"], 4)

    def test_no_usage_is_not_a_measurement(self):
        r, high = scan([event("token_count", info=None)], "empty")
        self.assertEqual(high, (0, 0, 0, 0))
        self.assertFalse(r["turns"])

    def test_cli_labels_after_deduplication(self):
        parent = "fixture-parent-private"
        child = "fixture-child-private"
        shared = "fixture-shared-turn"
        other = "fixture-other-turn"
        child_meta = json.dumps({"type": "session_meta", "payload": {
            "id": child, "source": {"subagent": {
                "thread_spawn": {"parent_thread_id": parent}}}}})
        parent_meta = json.dumps({"type": "session_meta", "payload": {"id": parent}})
        first = [child_meta, event("task_started", turn_id=shared), usage(10, 4, 3)]
        full = first + [event("turn_started", turn_id=other), usage(15, 5, 5)]
        root = [parent_meta, event("task_started", turn_id=shared), usage(8, 2, 1)]
        with tempfile.TemporaryDirectory() as directory:
            files = []
            for index, lines in enumerate((first, root, full)):
                path = Path(directory) / f"fixture-{index}.jsonl"
                path.write_text("\n".join(lines), encoding="utf-8")
                files.append(path)
            result = subprocess.run(
                [sys.executable, "-B", Path(__file__).with_name("codex_usage.py"), *files],
                capture_output=True, text=True, check=True,
            )
        for identifier in (parent, child, shared, other, directory):
            self.assertNotIn(identifier, result.stdout + result.stderr)
        report = json.loads(result.stdout)
        self.assertEqual(report["duplicate_logs"], 1)
        sub, main = report["sessions"]
        self.assertNotEqual(sub["id"], main["id"])
        self.assertEqual(sub["parent"], main["id"])
        self.assertIsNone(main["parent"])
        first_label, second_label = sub["turns"]
        self.assertEqual(list(main["turns"]), [first_label])
        self.assertEqual(sub["snapshots"], 2)
        self.assertEqual(sub["turns"][second_label]["uncached_input_tokens"], 4)
        self.assertEqual(list(sub["turns"].values()), list(scan(full, "child")[0]["turns"].values()))
        self.assertEqual(list(main["turns"].values()), list(scan(root, "parent")[0]["turns"].values()))

if __name__ == "__main__":
    unittest.main()
