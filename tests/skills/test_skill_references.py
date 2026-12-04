import tempfile
import unittest
from pathlib import Path

from tests.skills.validate_registry import validate_reference_docs


class SkillReferenceValidationTests(unittest.TestCase):
    def make_skill(self, root: Path, skill_text: str = "# Skill\n") -> Path:
        skill_dir = root / "skills" / "example-skill"
        skill_dir.mkdir(parents=True)
        (skill_dir / "SKILL.md").write_text(skill_text, encoding="utf-8")
        return skill_dir

    def test_accepts_existing_direct_reference(self):
        with tempfile.TemporaryDirectory() as temporary:
            skill_dir = self.make_skill(
                Path(temporary),
                "# Skill\nRead [the guide](references/guide.md).\n",
            )
            references = skill_dir / "references"
            references.mkdir()
            (references / "guide.md").write_text("# Guide\nShort reference.\n", encoding="utf-8")
            self.assertEqual(validate_reference_docs("example-skill", skill_dir), 1)

    def test_rejects_missing_linked_reference(self):
        with tempfile.TemporaryDirectory() as temporary:
            skill_dir = self.make_skill(
                Path(temporary),
                "# Skill\nRead references/missing.md.\n",
            )
            (skill_dir / "references").mkdir()
            with self.assertRaisesRegex(SystemExit, "referenced file does not exist"):
                validate_reference_docs("example-skill", skill_dir)

    def test_rejects_linked_reference_when_directory_is_absent(self):
        with tempfile.TemporaryDirectory() as temporary:
            skill_dir = self.make_skill(
                Path(temporary),
                "# Skill\nRead references/missing.md.\n",
            )
            with self.assertRaisesRegex(SystemExit, "referenced file does not exist"):
                validate_reference_docs("example-skill", skill_dir)

    def test_rejects_nested_reference_markdown(self):
        with tempfile.TemporaryDirectory() as temporary:
            skill_dir = self.make_skill(Path(temporary))
            nested = skill_dir / "references" / "guides"
            nested.mkdir(parents=True)
            (nested / "deep.md").write_text("# Deep\n", encoding="utf-8")
            with self.assertRaisesRegex(SystemExit, "one level deep"):
                validate_reference_docs("example-skill", skill_dir)

    def test_rejects_long_reference_without_contents_heading(self):
        with tempfile.TemporaryDirectory() as temporary:
            skill_dir = self.make_skill(Path(temporary))
            references = skill_dir / "references"
            references.mkdir()
            (references / "long.md").write_text("# Guide\n\n" + "content\n" * 110, encoding="utf-8")
            with self.assertRaisesRegex(SystemExit, "needs a contents heading"):
                validate_reference_docs("example-skill", skill_dir)

    def test_accepts_long_reference_with_contents_heading_near_top(self):
        with tempfile.TemporaryDirectory() as temporary:
            skill_dir = self.make_skill(Path(temporary))
            references = skill_dir / "references"
            references.mkdir()
            content = "# Guide\n\n## Contents\n\n- [Overview](#overview)\n\n## Overview\n" + "content\n" * 110
            (references / "long.md").write_text(content, encoding="utf-8")
            self.assertEqual(validate_reference_docs("example-skill", skill_dir), 1)


if __name__ == "__main__":
    unittest.main()
