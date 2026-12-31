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

    def test_safe_alert(self):
        s = dict(errors=0)
        monitor.consume(s, {"type": "item.completed", "item": {
            "type": "command_execution", "status": "failed", "command": "private"}})
        self.assertEqual(s, {"errors": 1, "failure_counts": {"command_execution": 1}})

    def test_stream(self):
        import json
        from pathlib import Path
        import subprocess
        import sys
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "snapshot.json"
            cmd = [sys.executable, str(Path(monitor.__file__)), str(path)]
            result = subprocess.run(cmd, input=b'bad\n{"type":"turn.started"}\n')
            self.assertEqual(result.returncode, 1)
            state = json.loads(path.read_text())
            self.assertEqual(state["failure_counts"], {"invalid_event": 1, "incomplete_stream": 1})
            self.assertEqual(subprocess.run(cmd + ["--check"], capture_output=True).returncode, 1)
