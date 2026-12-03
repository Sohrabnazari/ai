import copy
import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import validate_loop_files as v  # noqa: E402

FIX = Path(__file__).parent / "fixtures/loop"


def tasks():
    return json.loads((FIX / "tasks.json").read_text())


def config():
    return json.loads((FIX / "config.json").read_text())


class LoopFilesTest(unittest.TestCase):
    def test_fixtures_valid(self):
        v.validate_tasks(tasks())
        v.validate_config(config())

    def test_done_requires_passing_evidence(self):
        t = tasks()
        t["tasks"][0]["evidence"][0]["exit_code"] = 1
        with self.assertRaises(v.LoopError):
            v.validate_tasks(t)

    def test_done_without_evidence_rejected(self):
        t = tasks()
        t["tasks"][0]["evidence"] = []
        with self.assertRaises(v.LoopError):
            v.validate_tasks(t)

    def test_cycle_rejected(self):
        t = tasks()
        t["tasks"][0]["status"] = "todo"
        t["tasks"][0]["evidence"] = []
        t["tasks"][0]["depends_on"] = ["T-002"]
        with self.assertRaises(v.LoopError):
            v.validate_tasks(t)

    def test_unknown_dependency_and_duplicate_id(self):
        t = tasks()
        t["tasks"][1]["depends_on"] = ["T-099"]
        with self.assertRaises(v.LoopError):
            v.validate_tasks(t)
        t = tasks()
        t["tasks"][1]["id"] = "T-001"
        with self.assertRaises(v.LoopError):
            v.validate_tasks(t)

    def test_acceptance_needs_command_or_manual(self):
        t = tasks()
        del t["tasks"][1]["acceptance"][0]["command"]
        with self.assertRaises(v.LoopError):
            v.validate_tasks(t)

    def test_extra_key_and_bad_status(self):
        t = tasks()
        t["tasks"][1]["status"] = "finished"
        with self.assertRaises(v.LoopError):
            v.validate_tasks(t)
        t = copy.deepcopy(tasks())
        t["tasks"][1]["surprise"] = 1
        with self.assertRaises(v.LoopError):
            v.validate_tasks(t)

    def test_config_rejects_main_and_bad_budget(self):
        c = config()
        c["branch"] = "main"
        with self.assertRaises(v.LoopError):
            v.validate_config(c)
        c = config()
        c["cost_cap_usd"] = 0
        with self.assertRaises(v.LoopError):
            v.validate_config(c)
        c = config()
        c["stop_on"] = ["whenever"]
        with self.assertRaises(v.LoopError):
            v.validate_config(c)


if __name__ == "__main__":
    unittest.main()
