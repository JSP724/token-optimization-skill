import json
import unittest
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

if __name__ == "__main__":
    unittest.main()
