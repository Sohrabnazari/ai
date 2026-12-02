import importlib.util
import pathlib
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location("scope_guard", ROOT / "packs/review-loop/tools/scope-guard.py")
scope_guard = importlib.util.module_from_spec(spec)
spec.loader.exec_module(scope_guard)


def ticket(ticket_id, branch, status, owner_files, **extra):
    return {"id": ticket_id, "branch": branch, "status": status, "owner_files": owner_files, **extra}


class ScopeGuardTest(unittest.TestCase):
    def test_parses_ticket_frontmatter(self):
        text = "---\nid: TICKET-1\nstatus: implement\nbranch: feat/a\nowner_files:\n  - src/a\n  - src/b.ts\nblocked_by: []\n---\nbody"
        data = scope_guard.parse_frontmatter(text)
        self.assertEqual(data["owner_files"], ["src/a", "src/b.ts"])
        self.assertEqual(data["blocked_by"], [])

    def test_finds_the_one_in_progress_ticket_for_the_branch(self):
        tickets = [ticket("TICKET-1", "feat/a", "implement", ["a"]), ticket("TICKET-2", "feat/a", "backlog", ["b"])]
        self.assertEqual(scope_guard.find_current_ticket(tickets, "feat/a")["id"], "TICKET-1")
        self.assertIsNone(scope_guard.find_current_ticket(tickets, "feat/b"))

    def test_two_in_progress_tickets_on_one_branch_give_no_ticket(self):
        tickets = [ticket("TICKET-1", "feat/a", "implement", ["a"]), ticket("TICKET-2", "feat/a", "test", ["b"])]
        self.assertIsNone(scope_guard.find_current_ticket(tickets, "feat/a"))

    def test_a_folder_covers_the_files_inside_it(self):
        current = ticket("TICKET-1", "feat/a", "implement", ["src/a", "src/b/file.ts"])
        changed = ["src/a/x.ts", "src/a/deep/y.ts", "src/b/file.ts", "src/ab/z.ts", "src/b/other.ts"]
        self.assertEqual(scope_guard.out_of_scope(changed, current), ["src/ab/z.ts", "src/b/other.ts"])

    def test_ticket_files_and_board_are_always_in_scope(self):
        current = ticket("TICKET-7", "feat/a", "review", ["src"])
        changed = ["tickets/TICKET-7.md", "tickets/TICKET-7.evidence.json", "tickets/BOARD.md", "tickets/TICKET-8.md"]
        self.assertEqual(scope_guard.out_of_scope(changed, current), ["tickets/TICKET-8.md"])


if __name__ == "__main__":
    unittest.main()
