import unittest
import guard
import monitor


class GuardTests(unittest.TestCase):
    def test_sensitive_inputs(self):
        for name, body in [(".env", b"x"), ("key.txt", b"-----BEGIN " + b"PRIVATE KEY-----"),
                           ("src.py", b"x ="), ("board.json", b"{}"),
                           (".github/workflows/x.yml", b"uses: org/name@main"),
                           (".github/workflows/x.yml", b"permissions: write-all"),
                           (".codex/agents/qa.toml", b'name = "wrong"')]:
            with self.subTest(name=name), self.assertRaises((ValueError, SyntaxError)):
                guard.inspect(name, body)

    def test_protected_refs(self):
        for ref in ("heads/main", "heads/master", "heads/release/1", "tags/v1"):
            with self.assertRaises(ValueError):
                guard.protect(["HEAD a refs/" + ref + " b"])
        guard.protect(["HEAD a refs/heads/ci/ngushi-security b"])

    def test_monitor(self):
        s = dict(spawned=0, completions=0, errors=0, finished=False, last_event=1)
        self.assertEqual(monitor.check(s, 2, 5), "pending")
        self.assertEqual(monitor.check(s, 9, 5), "alert")
        monitor.consume(s, {"type": "item.completed", "item": {"tool": "spawn_agent",
                        "status": "completed", "receiver_thread_ids": ["x"]}})
        monitor.consume(s, {"type": "turn.completed"})
        self.assertEqual(monitor.check(s, 2, 5), "alert")
        monitor.consume(s, {"type": "item.completed", "item": {
                        "type": "sub_agent_activity", "kind": "completed"}})
        self.assertEqual(monitor.check(s, 2, 5), "complete")
        monitor.consume(s, {"type": "turn.failed"})
        self.assertEqual(monitor.check(s, 2, 5), "alert")
