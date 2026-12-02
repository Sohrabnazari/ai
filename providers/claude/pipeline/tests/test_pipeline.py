"""Run with: python3 -m unittest discover -s .claude/pipeline/tests -v"""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "pipeline.py"


class PipelineCliTests(unittest.TestCase):
    def run_cli(self, root, *args):
        target = root / ".claude" / "pipeline"
        target.mkdir(parents=True, exist_ok=True)
        (target / "pipeline.py").write_bytes(SCRIPT.read_bytes())
        config = SCRIPT.with_name("pipeline.json")
        (target / "pipeline.json").write_bytes(config.read_bytes())
        return subprocess.run([sys.executable, str(target / "pipeline.py"), *args],
                              cwd=root, text=True, capture_output=True)

    def test_init_and_sequential_advance(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.assertEqual(self.run_cli(root, "init").returncode, 0)
            first = self.run_cli(root, "advance", "--evidence", "Discovery completed")
            self.assertEqual(first.returncode, 0, first.stderr)
            self.assertIn("Next: Requirements", first.stdout)
            state = json.loads((root / ".claude/pipeline/state.json").read_text())
            self.assertEqual(state["stages"][0]["status"], "done")
            self.assertEqual(state["stages"][1]["status"], "pending")

    def test_skip_requires_reason_and_records_skip(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.run_cli(root, "init")
            result = self.run_cli(root, "skip", "--reason", "Not applicable: no UI")
            self.assertEqual(result.returncode, 0, result.stderr)
            state = json.loads((root / ".claude/pipeline/state.json").read_text())
            self.assertEqual(state["stages"][0]["status"], "skipped")
            self.assertEqual(state["stages"][0]["reason"], "Not applicable: no UI")

    def test_init_does_not_overwrite_state(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.run_cli(root, "init")
            result = self.run_cli(root, "init")
            self.assertNotEqual(result.returncode, 0)


if __name__ == "__main__":
    unittest.main()
