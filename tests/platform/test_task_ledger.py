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


GATED = {"tracks": [{"id": "T", "name": "Track", "items": [
    {"id": "A", "title": "a", "state": "planned", "depends_on": ["G0"]},
    {"id": "B", "title": "b", "state": "planned", "depends_on": ["A"]},
    {"id": "C", "title": "c", "state": "planned", "depends_on": ["A", "B"]},
    {"id": "D", "title": "d", "state": "planned"},
]}]}


class GateTests(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        self.roadmap = Path(self.dir.name, "roadmap.json")
        self.roadmap.write_text(json.dumps(GATED))
        self.gates = Path(self.dir.name, "gates.json")
        self.gates.write_text(json.dumps({"gates": [{"id": "G0", "title": "Gate", "work_packages": [
            {"id": "G0-1", "title": "one", "issue": 1}, {"id": "G0-2", "title": "two", "issue": 2}]}]}))

    def tearDown(self):
        self.dir.cleanup()

    def synced(self, states):
        data = {"milestones": [], "gates": [], "log": [], "overrides": {}}
        tl.sync(data, self.roadmap, None, states, gates_path=self.gates)
        return data

    def test_unaccepted_gate_blocks_its_dependents(self):
        data = self.synced({1: "CLOSED", 2: "OPEN"})
        status = {r["id"]: r["status"] for r in data["milestones"]}
        self.assertEqual((status["A"], status["B"], status["C"], status["D"]), ("blocked", "blocked", "blocked", "todo"))
        self.assertFalse(data["gates"][0]["accepted"])

    def test_gate_accepted_only_when_every_issue_is_closed(self):
        data = self.synced({1: "CLOSED", 2: "CLOSED"})
        status = {r["id"]: r["status"] for r in data["milestones"]}
        self.assertTrue(data["gates"][0]["accepted"])
        self.assertEqual((status["A"], status["B"]), ("todo", "blocked"))

    def test_unreadable_issue_state_counts_as_not_accepted(self):
        data = self.synced({1: "CLOSED"})
        self.assertEqual(data["gates"][0]["work_packages"][1]["state"], "UNKNOWN")
        self.assertFalse(data["gates"][0]["accepted"])
        again = {"milestones": [], "gates": data["gates"], "log": [], "overrides": {}}
        tl.sync(again, self.roadmap, None, None, gates_path=self.gates)
        self.assertEqual(again["gates"][0]["work_packages"][0]["state"], "CLOSED")

    def test_critical_path_counts_direct_and_transitive_downstream(self):
        data = self.synced({1: "OPEN", 2: "OPEN"})
        original = tl.DEFAULT_ROADMAP
        tl.DEFAULT_ROADMAP = self.roadmap
        try:
            rows = {r["id"]: r for r in tl.critical_path(data)}
        finally:
            tl.DEFAULT_ROADMAP = original
        self.assertEqual((rows["G0"]["kind"], rows["G0"]["direct"], rows["G0"]["total"]), ("gate", 1, 3))
        self.assertEqual((rows["A"]["direct"], rows["A"]["total"]), (2, 2))
        self.assertEqual(rows["B"]["total"], 1)
        self.assertNotIn("C", rows)
        self.assertNotIn("D", rows)
        self.assertEqual([r["rank"] for r in sorted(rows.values(), key=lambda r: r["rank"])], [1, 2, 3])
        self.assertEqual(rows["G0"]["detail"], "0 of 2 work packages accepted")

    def test_unblocks_now_depth_and_shared_descendants_count_once(self):
        data = self.synced({1: "OPEN", 2: "OPEN"})
        original = tl.DEFAULT_ROADMAP
        tl.DEFAULT_ROADMAP = self.roadmap
        try:
            rows = {r["id"]: r for r in tl.critical_path(data)}
        finally:
            tl.DEFAULT_ROADMAP = original
        # C depends on both A and B (a diamond under G0): it is counted once for G0 and A.
        self.assertEqual(rows["G0"]["total"], 3)
        self.assertEqual(rows["A"]["total"], 2)
        # A is G0's only open dependent whose sole blocker is G0; B and C also wait on A.
        self.assertEqual(rows["G0"]["unblocks_now"], 1)
        self.assertEqual(rows["A"]["unblocks_now"], 1)   # B waits only on A; C waits on A and B
        self.assertEqual(rows["B"]["unblocks_now"], 0)   # C still also waits on A
        self.assertEqual((rows["G0"]["depth"], rows["A"]["depth"], rows["B"]["depth"]), (3, 2, 1))
        self.assertTrue(all("synced_at" in r for r in rows.values()))

    def test_accepted_gate_leaves_the_critical_path(self):
        data = self.synced({1: "CLOSED", 2: "CLOSED"})
        original = tl.DEFAULT_ROADMAP
        tl.DEFAULT_ROADMAP = self.roadmap
        try:
            ids = [r["id"] for r in tl.critical_path(data)]
        finally:
            tl.DEFAULT_ROADMAP = original
        self.assertNotIn("G0", ids)
        self.assertEqual(ids[0], "A")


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
        self.assertTrue((out / "critical_path.json").is_file())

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

    def hook(self, **payload):
        return run("hook", "--ledger", self.ledger, stdin=json.dumps(payload))

    def subtasks(self):
        return json.loads(Path(self.ledger).read_text())["subtasks"]

    def test_subagent_attaches_to_current_task_and_closes(self):
        run("sync", *self.base)
        run("start", "B", *self.base)
        self.hook(hook_event_name="SubagentStart", agent_id="a-1", agent_type="Explore", prompt="SECRET")
        row = self.subtasks()[0]
        self.assertEqual((row["task_id"], row["agent"], row["status"], row["kind"]), ("B", "Explore", "running", "subagent"))
        self.assertIn("1 agent |", run("statusline", "--ledger", self.ledger).stdout)
        self.hook(hook_event_name="SubagentStop", agent_id="a-1", agent_type="Explore")
        row = self.subtasks()[0]
        self.assertEqual(row["status"], "done")
        self.assertTrue(row["ended_at"])
        self.assertFalse(run("statusline", "--ledger", self.ledger).stdout.startswith("1 agent"))
        self.assertNotIn("SECRET", Path(self.ledger).read_text())

    def test_subagent_without_current_task_is_unassigned(self):
        run("sync", *self.base)
        self.hook(hook_event_name="SubagentStart", agent_id="a-2", agent_type="Plan")
        self.assertEqual(self.subtasks()[0]["task_id"], "unassigned")

    def test_stop_without_start_and_duplicate_start(self):
        run("sync", *self.base)
        self.hook(hook_event_name="SubagentStop", agent_id="a-3", agent_type="Explore")
        self.assertEqual((self.subtasks()[0]["status"], len(self.subtasks())), ("done", 1))
        self.hook(hook_event_name="SubagentStart", agent_id="a-4", agent_type="Explore")
        self.hook(hook_event_name="SubagentStart", agent_id="a-4", agent_type="Explore")
        self.assertEqual(len([r for r in self.subtasks() if r["id"] == "a-4"]), 1)

    def test_task_events_become_task_subtasks_with_clipped_subject(self):
        run("sync", *self.base)
        run("start", "B", *self.base)
        self.hook(hook_event_name="TaskCreated", task_id="t9", task_subject="x" * 200, task_description="SECRET DETAIL")
        row = self.subtasks()[0]
        self.assertEqual((row["id"], row["kind"], len(row["description"])), ("task:t9", "task", 80))
        self.hook(hook_event_name="TaskCompleted", task_id="t9", task_subject="x")
        self.assertEqual(self.subtasks()[0]["status"], "done")
        self.assertNotIn("SECRET DETAIL", Path(self.ledger).read_text())

    def test_manual_subtask_verbs(self):
        run("sync", *self.base)
        r = run("subtask", "start", "B", "Explore", "map", "the", "schemas", *self.base)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(self.subtasks()[0]["description"], "map the schemas")
        sub_id = self.subtasks()[0]["id"]
        self.assertEqual(run("subtask", "done", sub_id, "--failed", *self.base).returncode, 0)
        self.assertEqual(self.subtasks()[0]["status"], "failed")
        self.assertNotEqual(run("subtask", "done", "nope", *self.base).returncode, 0)
        self.assertNotEqual(run("subtask", "start", "ZZ", "Explore", "x", *self.base).returncode, 0)
        self.assertNotEqual(run("subtask", "start", "B", *self.base).returncode, 0)

    def test_export_joins_task_title_and_track(self):
        run("sync", *self.base)
        run("subtask", "start", "B", "Explore", "map", *self.base)
        run("subtask", "start", "unassigned", "Plan", "loose", *self.base)
        out = Path(self.dir.name, "out2")
        self.assertEqual(run("export", "--out", str(out), "--ledger", self.ledger).returncode, 0)
        rows = {r["agent"]: r for r in json.loads((out / "subtasks.json").read_text())["rows"]}
        self.assertEqual((rows["Explore"]["task_title"], rows["Explore"]["track_name"]), ("b", "Track"))
        self.assertEqual(rows["Plan"]["track_name"], "Unassigned")
        self.assertIsNone(rows["Plan"]["minutes"])

    def test_event_cli_for_any_agent(self):
        run("sync", *self.base)
        r = run("event", "--agent", "cursor", "--kind", "subagent_start", "--id", "a1", "--text", "map", *self.base)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual((self.subtasks()[0]["agent"], self.subtasks()[0]["status"]), ("cursor", "running"))
        run("event", "--agent", "cursor", "--kind", "subagent_stop", "--id", "a1", *self.base)
        self.assertEqual(self.subtasks()[0]["status"], "done")
        bad = run("event", "--agent", "cursor", "--kind", "nope", *self.base)
        self.assertNotEqual(bad.returncode, 0)
        self.assertIn("event refused", bad.stderr)

    def test_sync_keeps_subtasks(self):
        run("sync", *self.base)
        run("subtask", "start", "B", "Explore", "map", *self.base)
        run("sync", *self.base)
        self.assertEqual(len(self.subtasks()), 1)

    def test_hook_fails_open(self):
        self.assertEqual(run("hook", "--ledger", self.ledger, stdin="not json").returncode, 0)
        self.assertEqual(run("hook", "--ledger", self.ledger, stdin='{"hook_event_name":"Stop"}').returncode, 0)
        self.assertFalse(Path(self.ledger).exists())


if __name__ == "__main__":
    unittest.main()
