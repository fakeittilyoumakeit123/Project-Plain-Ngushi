"""Exercise the lead gateway on disposable copies. Run with python test_workflow.py."""
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


class WorkflowTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        for name in ("workflow.py", "board.py"):
            shutil.copyfile(Path(__file__).with_name(name), self.root / name)
        self.data = dict(task="SMOKE-001", role="qa", objective="Check fixture",
                         status="done", completed_work="Reconciled", artifacts="none",
                         files_affected="none", decisions="none", assumptions="synthetic",
                         evidence="1 order <checked> & stock 0", security="synthetic",
                         risks="none", blockers="none", acceptance="PASS", next_action="review")

    def event(self, action, data=None, success=True, role="qa"):
        cmd = (["board.py", "SMOKE-001", role, "queued", "Test"] if action == "queue"
               else ["workflow.py", action, "SMOKE-001", role])
        raw = data if isinstance(data, (str, bytes)) else json.dumps(data)
        proc = subprocess.run([sys.executable, *cmd], cwd=self.root, input=data if isinstance(data, bytes) else raw.encode(),
                              capture_output=True)
        self.assertEqual(proc.returncode, 0 if success else 2, proc.stderr)

    def check(self, state):
        rows = json.loads((self.root / "board.json").read_text(encoding="utf-8"))
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["state"], state)
        html = (self.root / "dashboard.html").read_text(encoding="utf-8")
        self.assertIn(">" + state + "</span>", html)
        self.assertIn(rows[0]["time"], html)
        return html

    def start(self):
        self.event("queue")
        self.event("dispatch")
        self.check("running")

    def test_success_and_replay(self):
        self.event("dispatch", success=False)
        self.start()
        self.event("result", self.data)
        self.event("result", self.data, False)
        self.assertIn("&lt;checked&gt; &amp;", self.check("done"))

    def test_invalid_and_recovery(self):
        for invalid in ("{", {}, b"\xff", json.dumps(self.data).ljust(65537), dict(self.data, evidence="E"*2001),
                        dict(self.data, status="waiting", next_action="none"),
                        dict(self.data, evidence="checked\x00order"), dict(self.data, evidence="\ud800"), dict(self.data, role="builder"), dict(self.data, task="wrong"),
                        dict(self.data, evidence=""), dict(self.data, acceptance="FAIL"),
                        dict(self.data, blockers="pending"), dict(self.data, status="blocked"),
                        '{"role":"qa","role":"qa"}'):
            self.start()
            self.event("result", invalid, False)
            self.check("blocked")
        self.start()
        self.event("result", self.data)
        self.check("done")

    def test_utf8(self):
        self.start()
        raw = json.dumps(dict(self.data, evidence="Tama ✓"), ensure_ascii=False)
        self.event("result", raw.encode("utf-8-sig"))
        self.assertIn("Tama ✓", self.check("done"))

    def test_limits(self):
        self.start()
        raw = json.dumps(dict(self.data, evidence="E"*2000)).ljust(65536)
        self.event("result", raw)
        self.assertIn("evidence | " + "E"*389, self.check("done"))
        self.assertEqual(len(json.loads((self.root / "board.json").read_text())[0]["note"]), 400)

    def test_wait_and_block(self):
        for state in ("waiting", "blocked"):
            self.start()
            self.event("result", dict(self.data, status=state, blockers="No render", acceptance="BLOCKED"))
            self.check(state)

    def test_parallel_review_records(self):
        for role in ("qa", "security"):
            self.event("queue", role=role)
            self.event("dispatch", role=role)
        for role in ("security", "qa"):
            self.event("result", dict(self.data, role=role), role=role)
        rows = json.loads((self.root / "board.json").read_text())
        self.assertCountEqual([(r["role"], r["state"]) for r in rows],
                              [("qa", "done"), ("security", "done")])
        html = (self.root / "dashboard.html").read_text(encoding="utf-8")
        for row in rows:
            self.assertIn("<td>" + row["role"].title() + "</td>", html)
        self.assertEqual(html.count(">done</span>"), 2)
        self.event("dispatch", role="release", success=False)


if __name__ == "__main__":
    unittest.main()
