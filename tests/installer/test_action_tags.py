#!/usr/bin/env python3
"""Action tags expand to packs in the installer without writing anything on a dry run."""
import subprocess
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[2] / "installer" / "manage.py"


def run(*args, ok=True):
    result = subprocess.run(["python3", str(SCRIPT), *map(str, args)], text=True, capture_output=True)
    if ok and result.returncode:
        raise AssertionError(result.stdout + result.stderr)
    if not ok and not result.returncode:
        raise AssertionError("expected failure: " + result.stdout)
    return result


class ActionTagTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.target = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def test_tags_command_lists_catalog(self):
        out = run("tags").stdout
        for tag in ("fullstack", "video-editing", "short-form-social", "web-design"):
            self.assertIn(tag, out)

    def test_tag_expands_to_packs_and_dependencies(self):
        out = run("plan", self.target, "@fullstack").stdout
        self.assertIn("production-engineering", out)
        self.assertIn("review-loop", out)
        self.assertFalse(any(self.target.iterdir()))

    def test_partial_tag_reports_gaps_and_recommended_skills(self):
        out = run("plan", self.target, "@video-editing").stdout
        self.assertIn("not covered yet", out)
        self.assertIn("Recommended skills for the selected tags: media-production", out)

    def test_tags_and_packs_combine_without_duplicates(self):
        out = run("plan", self.target, "@web-frontend", "frontend").stdout
        lines = [line for line in out.splitlines() if line.startswith("create ")]
        self.assertGreater(len(lines), 0)
        self.assertEqual(len(lines), len(set(lines)))

    def test_unknown_tag_is_rejected(self):
        self.assertIn("Unknown action tag", run("plan", self.target, "@nope", ok=False).stderr)


if __name__ == "__main__":
    unittest.main()
