#!/usr/bin/env python3
"""Runs the loop adapter through the real benchmark harness with a fake agent."""
import importlib.util
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SPEC = importlib.util.spec_from_file_location("benchmark", ROOT / "tools/multi-agent-benchmark/benchmark.py")
benchmark = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(benchmark)
ADAPTER = ROOT / "tools/multi-agent-benchmark/loop_adapter.py"
AGENT = ("import re,sys,pathlib\n"
         "t=re.search(r'Task: (T-\\d+)',sys.stdin.read()).group(1)\n"
         "d=pathlib.Path('src');d.mkdir(exist_ok=True);(d/(t+'.txt')).write_text('ok')\n")
NOOP = "import json,os\njson.dump({'acceptance_pass':False},open(os.environ['BENCHMARK_RESULT_FILE'],'w'))\n"


class LoopAdapterTest(unittest.TestCase):
    def test_loop_config_passes_where_noop_baseline_fails(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            repo = root / "repo"
            repo.mkdir()
            for cmd in (["init", "-q"], ["config", "user.email", "t@example.invalid"], ["config", "user.name", "t"]):
                subprocess.run(["git", *cmd], cwd=repo, check=True)
            (repo / "README.md").write_text("x\n")
            subprocess.run(["git", "add", "."], cwd=repo, check=True)
            subprocess.run(["git", "commit", "-qm", "base"], cwd=repo, check=True)
            base = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=repo, text=True).strip()
            (root / "agent.py").write_text(AGENT)
            (root / "noop.py").write_text(NOOP)
            (root / "verify.py").write_text("from pathlib import Path\nassert Path('src/T-001.txt').exists() and Path('src/T-002.txt').exists()\n")
            fixture = root / "fixture/loop"
            fixture.mkdir(parents=True)
            cfg = json.loads((ROOT / "tests/platform/fixtures/loop/config.json").read_text())
            cfg.update(branch="loop/bench", allowed_commands=["test -f"], verification_commands=["test -f"])
            (fixture / "config.json").write_text(json.dumps(cfg))
            tasks = {"version": 1, "tasks": [
                {"id": f"T-00{i}", "title": f"t{i}", "depends_on": [], "owned_files": ["src/*"],
                 "acceptance": [{"description": "exists", "command": f"test -f src/T-00{i}.txt"}],
                 "status": "todo", "attempts": 0, "evidence": []} for i in (1, 2)]}
            (fixture / "tasks.json").write_text(json.dumps(tasks))
            (fixture / "progress.md").write_text("# p\n")
            plan = {"schema_version": 1, "benchmark_id": "loop-test", "repetitions": 1, "randomize_order": False,
                    "tasks": [{"task_id": "t", "prompt": "do it", "acceptance_criteria": ["files"],
                               "verification": [{"name": "files", "argv": [sys.executable, str(root / "verify.py")]}]}],
                    "configurations": [
                        {"config_id": "A", "kind": "single-agent", "argv": [sys.executable, str(root / "noop.py")], "timeout_seconds": 60},
                        {"config_id": "B", "kind": "loop-harness", "timeout_seconds": 120,
                         "argv": [sys.executable, str(ADAPTER), "--task-file", "{task_file}", "--worktree", "{worktree}",
                                  "--result-file", "{result_file}", "--loop-dir", str(root / "fixture"),
                                  "--agent-cmd", f"{sys.executable} {root / 'agent.py'}"]}]}
            self.assertEqual(benchmark.validate_plan(plan), [])
            benchmark.run_matrix(repo, plan, root / "out", base)
            rows = {r["configuration"]: r for r in benchmark.load_jsonl(root / "out/runs.jsonl")}
            self.assertFalse(rows["A"]["verification_pass"])
            self.assertTrue(rows["B"]["verification_pass"])
            self.assertTrue(rows["B"]["acceptance_pass"])


if __name__ == "__main__":
    unittest.main()
