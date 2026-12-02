import json
import os
import pathlib
import subprocess
import sys
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[2]
GATE = ROOT / "packs/claude-parallel-max/hooks/team-task-gate.py"
SETTINGS = ROOT / "packs/claude-parallel-max/settings/agent-teams.settings.example.json"


def run(mode, event, project_dir):
    env = {**os.environ, "CLAUDE_PROJECT_DIR": str(project_dir)}
    return subprocess.run([sys.executable, str(GATE), mode], input=json.dumps(event), capture_output=True, text=True, env=env)


class TeamTaskGateTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.project = pathlib.Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def test_allows_a_subject_with_a_ticket_id(self):
        self.assertEqual(run("created", {"task_subject": "[TICKET-12] Add the search filter"}, self.project).returncode, 0)

    def test_blocks_a_subject_without_a_ticket_id(self):
        result = run("created", {"task_subject": "Add the search filter"}, self.project)
        self.assertEqual(result.returncode, 2)
        self.assertIn("[TICKET-12]", result.stderr)

    def test_completion_is_allowed_without_a_scope_guard(self):
        self.assertEqual(run("completed", {"task_subject": "[TICKET-1] x"}, self.project).returncode, 0)

    def write_guard(self, exit_code):
        hooks = self.project / ".claude/hooks"
        hooks.mkdir(parents=True)
        (hooks / "scope-guard.py").write_text(f"import sys\nprint('src/other.ts')\nsys.exit({exit_code})\n")

    def test_completion_is_blocked_when_the_scope_guard_fails(self):
        self.write_guard(1)
        result = run("completed", {"cwd": str(self.project)}, self.project)
        self.assertEqual(result.returncode, 2)
        self.assertIn("src/other.ts", result.stderr)

    def test_completion_passes_when_the_scope_guard_passes(self):
        self.write_guard(0)
        self.assertEqual(run("completed", {"cwd": str(self.project)}, self.project).returncode, 0)

    def test_unknown_mode_fails(self):
        self.assertEqual(run("other", {}, self.project).returncode, 1)

    def test_example_settings_keep_agent_teams_opt_in_and_safe(self):
        settings = json.loads(SETTINGS.read_text())
        self.assertEqual(settings["env"]["CLAUDE_CODE_EXPERIMENTAL_AGENT_TEAMS"], "1")
        self.assertNotIn("permissions", settings)
        self.assertEqual(set(settings["hooks"]), {"TaskCreated", "TaskCompleted"})

    def test_fanout_agents_are_read_only_haiku(self):
        for name in ("fanout-explorer", "fanout-reviewer"):
            text = (ROOT / f"packs/claude-parallel-max/agents/{name}.md").read_text()
            self.assertIn("model: haiku", text)
            self.assertIn("tools: Read, Grep, Glob", text)
            self.assertNotIn("permissionMode", text)


if __name__ == "__main__":
    unittest.main()
