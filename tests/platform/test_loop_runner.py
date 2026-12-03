import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
import loop_runner as lr  # noqa: E402

FIX = ROOT / "tests/platform/fixtures/loop"
AGENT = """import re, sys, pathlib
prompt = sys.stdin.read()
tid = re.search(r"Task: (T-\\d+)", prompt).group(1)
mode = pathlib.Path('MODE').read_text().strip() if pathlib.Path('MODE').exists() else 'good'
if mode == 'good':
    d = pathlib.Path('src/work'); d.mkdir(parents=True, exist_ok=True)
    (d / (tid + '.txt')).write_text('ok')
elif mode == 'escape':
    pathlib.Path('outside.txt').write_text('x')
"""


def sh(cwd, *args):
    subprocess.run(args, cwd=cwd, check=True, capture_output=True)


class RunnerTest(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp, True)
        p = self.tmp
        sh(p, "git", "init", "-q", "-b", "loop/test")
        sh(p, "git", "config", "user.email", "t@example.com")
        sh(p, "git", "config", "user.name", "t")
        (p / "loop").mkdir()
        cfg = json.loads((FIX / "config.json").read_text())
        cfg.update(branch="loop/test", allowed_commands=["test -f"], verification_commands=["test -f"], max_iterations=5)
        (p / "loop/config.json").write_text(json.dumps(cfg))
        tasks = {"version": 1, "tasks": [
            {"id": f"T-00{i}", "title": f"task {i}", "depends_on": [f"T-00{i-1}"] if i > 1 else [],
             "owned_files": ["src/work/*"], "acceptance": [{"description": "file exists", "command": f"test -f src/work/T-00{i}.txt"}],
             "status": "todo", "attempts": 0, "evidence": []} for i in (1, 2)]}
        (p / "loop/tasks.json").write_text(json.dumps(tasks))
        (p / "loop/progress.md").write_text("# progress\n")
        (p / "agent.py").write_text(AGENT)
        (p / ".gitignore").write_text("MODE\nloop/report.json\n")
        sh(p, "git", "add", "-A")
        sh(p, "git", "commit", "-q", "-m", "init")
        self.cmd = [sys.executable, "agent.py"]

    def test_refuses_without_approval(self):
        with self.assertRaises(SystemExit):
            lr.run(self.tmp, self.cmd, approved=False)

    def test_refuses_wrong_branch(self):
        sh(self.tmp, "git", "checkout", "-q", "-b", "other")
        with self.assertRaises(SystemExit):
            lr.run(self.tmp, self.cmd, approved=True)

    def test_completes_all_tasks_with_runner_evidence(self):
        report = lr.run(self.tmp, self.cmd, approved=True)
        self.assertEqual(report["done"], ["T-001", "T-002"])
        self.assertEqual(report["stopped_because"], "all tasks done")
        tasks = json.loads((self.tmp / "loop/tasks.json").read_text())
        self.assertTrue(all(t["status"] == "done" and t["evidence"][0]["exit_code"] == 0 for t in tasks["tasks"]))

    def test_failing_agent_work_blocks_after_attempt_limit(self):
        (self.tmp / "MODE").write_text("noop")
        report = lr.run(self.tmp, self.cmd, approved=True)
        self.assertIn("T-001", report["blocked"])
        self.assertEqual(report["done"], [])

    def test_out_of_scope_write_stops_the_loop(self):
        (self.tmp / "MODE").write_text("escape")
        report = lr.run(self.tmp, self.cmd, approved=True)
        self.assertTrue(report["stopped_because"].startswith("out_of_scope_change"))
        self.assertEqual(report["done"], [])

    def test_iteration_budget(self):
        (self.tmp / "MODE").write_text("noop")
        cfg = json.loads((self.tmp / "loop/config.json").read_text())
        cfg["max_iterations"] = 1
        cfg["max_attempts_per_task"] = 9
        (self.tmp / "loop/config.json").write_text(json.dumps(cfg))
        sh(self.tmp, "git", "commit", "-qam", "cfg")
        report = lr.run(self.tmp, self.cmd, approved=True)
        self.assertEqual(report["stopped_because"], "budget: max_iterations")

    def test_dry_run_changes_nothing(self):
        head = lr.git(self.tmp, "rev-parse", "HEAD")
        report = lr.run(self.tmp, self.cmd, approved=True, dry_run=True)
        self.assertIn("T-001", report["stopped_because"])
        self.assertEqual(lr.git(self.tmp, "rev-parse", "HEAD"), head)


if __name__ == "__main__":
    unittest.main()
