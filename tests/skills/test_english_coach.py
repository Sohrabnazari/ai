import json, re, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SKILL = ROOT / "skills" / "english-coach"
ITEM = re.compile(r"^❌ .+ → ✅ .+ \([^()]+\)$")


class EnglishCoachTests(unittest.TestCase):
    def setUp(self):
        self.skill = (SKILL / "SKILL.md").read_text(encoding="utf-8")
        self.examples = (SKILL / "references" / "correction-examples.md").read_text(encoding="utf-8")

    def test_registered_and_frontmatter(self):
        self.assertEqual(json.loads((ROOT / "registry/skills.json").read_text())["english-coach"], "skills/english-coach")
        head = self.skill.split("---")[1]
        self.assertIn("name: english-coach", head)
        self.assertIn("description:", head)

    def test_core_rules_are_stated(self):
        for needle in ("Up to **3 items**", "English check: no mistakes.", "very end of the reply", "third time", "Rule:",
                       "Do not check", "typos", "pasted text", "code comments, commit messages", "Privacy"):
            self.assertIn(needle, self.skill, needle)

    def test_priority_order(self):
        order = ["Articles", "Does/did", "Verb tense", "Missing subject", "Word forms", "Prepositions"]
        positions = [self.skill.index(f". {name}") for name in order]
        self.assertEqual(positions, sorted(positions))

    def test_every_reference_exists_and_is_linked(self):
        for name in re.findall(r"references/([\w.-]+\.md)", self.skill):
            self.assertTrue((SKILL / "references" / name).is_file(), name)
        for path in (SKILL / "references").glob("*.md"):
            if path.name != "learner-profile.template.md":
                self.assertIn(path.name, self.skill, path.name)

    def test_example_blocks_follow_the_format_and_cap(self):
        blocks = re.findall(r"```\n(English check[^\n]*(?:\n[^\n`]+)*)\n```", self.examples)
        self.assertGreaterEqual(len(blocks), 5)
        for block in blocks:
            lines = block.splitlines()[1:]
            items = [l for l in lines if l.startswith("❌")]
            self.assertLessEqual(len(items), 3, block)
            for line in items:
                self.assertRegex(line, ITEM)
            for line in lines:
                self.assertTrue(line.startswith(("❌", "Rule:")), line)

    def test_no_personal_profile_is_committed(self):
        self.assertFalse((SKILL / "learner-profile.md").exists())
        self.assertFalse((SKILL / "references" / "learner-profile.md").exists())


if __name__ == "__main__":
    unittest.main()
