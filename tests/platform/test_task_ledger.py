import json, subprocess, sys, tempfile, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
TOOL = ROOT / "tools/task_ledger.py"
sys.path.insert(0, str(ROOT / "tools"))
import task_ledger as tl  # noqa: E402

ROADMAP = {"tracks": [
    {"id": "T", "name": "Track", "items": [
        {"id": "A", "title": "a", "state": "merged"},
        {"id": "B", "title": "b", "state": "planned", "depends_on": ["A"]},
        {"id": "C", "title": "c", "state": "planned", "depends_on": ["B"]},
        {"id": "D", "title": "d", "state": "draft_pr"},
        {"id": "E", "title": "e", "state": "planned", "evidence": "feat/x"},
    ]}]}


def run(*args, stdin=None):
    return subprocess.run([sys.executable, str(TOOL), *args], capture_output=True, text=True, input=stdin)


class DeriveTests(unittest.TestCase):
    def status(self, **kw):
        return {r["id"]: r["status"] for r in tl.derive(ROADMAP, **kw)}

    def test_rules(self):
        self.assertEqual(self.status(), {"A": "done", "B": "todo", "C": "blocked", "D": "in_progress", "E": "todo"})

    def test_merged_pr_head_marks_done(self):
        self.assertEqual(self.status(merged_heads={"feat/x"})["E"], "done")

    def test_override_unblocks_dependents(self):
        s = self.status(overrides={"B": "done"})
        self.assertEqual((s["B"], s["C"]), ("done", "todo"))

    def test_progress_weights(self):
        data = {"milestones": tl.derive(ROADMAP)}
        c = tl.counts(data)
        self.assertEqual((c["done"], c["in_progress"], c["progress"]), (1, 1, 30))


class CliTests(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        self.roadmap = Path(self.dir.name, "roadmap.json")
        self.roadmap.write_text(json.dumps(ROADMAP))
        self.ledger = str(Path(self.dir.name, "tasks.json"))
        self.base = ["--roadmap", str(self.roadmap), "--ledger", self.ledger]

    def tearDown(self):
        self.dir.cleanup()

    def test_start_step_done_flow(self):
        self.assertEqual(run("sync", *self.base).returncode, 0)
        self.assertIn("B", run("start", "B", "--step", "plan", *self.base).stdout)
        self.assertIn("step 2", run("step", "write code", *self.base).stdout)
        self.assertIn("step 2", run("statusline", "--ledger", self.ledger).stdout)
        run("done", "B", *self.base)
        self.assertEqual(json.loads(run("status", "--json", *self.base).stdout)["current"], None)

    def test_blocked_task_cannot_start(self):
        run("sync", *self.base)
        r = run("start", "C", *self.base)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("blocked", r.stderr)

    def test_hook_stores_metadata_only(self):
        run("sync", *self.base)
        run("start", "B", *self.base)
        payload = json.dumps({"hook_event_name": "SubagentStart", "agent_type": "Explore", "prompt": "SECRET PROMPT", "tool_input": {"x": "SECRET"}})
        self.assertEqual(run("hook", "--ledger", self.ledger, stdin=payload).returncode, 0)
        text = Path(self.ledger).read_text()
        self.assertIn("SubagentStart", text)
        self.assertNotIn("SECRET", text)

    def test_task_events_record_subject_but_not_description(self):
        run("sync", *self.base)
        run("start", "B", *self.base)
        payload = json.dumps({"hook_event_name": "TaskCreated", "task_id": "t1", "task_subject": "write tests", "task_description": "SECRET DETAIL"})
        run("hook", "--ledger", self.ledger, stdin=payload)
        text = Path(self.ledger).read_text()
        self.assertIn("TaskCreated: write tests", text)
        self.assertNotIn("SECRET DETAIL", text)

    def test_export_writes_board_files(self):
        run("sync", *self.base)
        out = Path(self.dir.name, "out")
        r = run("export", "--out", str(out), "--ledger", self.ledger)
        self.assertEqual(r.returncode, 0, r.stderr)
        rows = json.loads((out / "milestones.json").read_text())["rows"]
        self.assertEqual({r["id"]: r["status"] for r in rows}["C"], "blocked")
        self.assertEqual(set(rows[0]), set(tl.BOARD_KEYS))
        self.assertTrue((out / "merged_prs.json").is_file())

    def test_capture_records_key_names_never_values(self):
        capture = Path(self.dir.name, "capture.jsonl")
        payload = json.dumps({"hook_event_name": "SubagentStart", "agent_id": "a-1", "agent_type": "Explore", "prompt": "SECRET PROMPT"})
        r = run("hook", "--ledger", self.ledger, "--capture", str(capture), stdin=payload)
        self.assertEqual(r.returncode, 0)
        line = json.loads(capture.read_text().splitlines()[0])
        self.assertEqual(line["event"], "SubagentStart")
        self.assertIn("agent_type", line["keys"])
        self.assertNotIn("SECRET", capture.read_text())
        self.assertNotIn("Explore", capture.read_text())

    def test_hook_fails_open(self):
        self.assertEqual(run("hook", "--ledger", self.ledger, stdin="not json").returncode, 0)
        self.assertEqual(run("hook", "--ledger", self.ledger, stdin='{"hook_event_name":"Stop"}').returncode, 0)
        self.assertFalse(Path(self.ledger).exists())


if __name__ == "__main__":
    unittest.main()
