from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from validate_registry import frontmatter_errors, long_reference_errors


class SkillFrontmatterValidationTests(unittest.TestCase):
    def test_accepts_valid_frontmatter(self):
        content = "---\nname: example-skill\ndescription: Formats release notes. Use when drafting a changelog.\n---\n\n# Example\n"
        self.assertEqual(frontmatter_errors("example-skill", content), [])

    def test_rejects_missing_or_mismatched_metadata(self):
        content = "---\nname: another-skill\n---\n"
        errors = frontmatter_errors("example-skill", content)
        self.assertIn("frontmatter name does not match registry ID", errors)
        self.assertIn("frontmatter description is missing", errors)

    def test_rejects_description_over_provider_limit(self):
        content = "---\nname: example-skill\ndescription: " + ("x" * 1025) + "\n---\n"
        self.assertIn(
            "frontmatter description exceeds 1024 characters",
            frontmatter_errors("example-skill", content),
        )

    def test_rejects_description_without_trigger_clause(self):
        content = "---\nname: example-skill\ndescription: Formats release notes.\n---\n"
        self.assertIn(
            "frontmatter description does not say when to use the skill (add a 'Use when ...' sentence)",
            frontmatter_errors("example-skill", content),
        )

    def test_rejects_unquoted_description_with_colon(self):
        content = "---\nname: example-skill\ndescription: Builds services: APIs and workers. Use when coding.\n---\n"
        self.assertIn(
            "frontmatter description has an unquoted ': ' or ' #', which breaks YAML; wrap it in double quotes",
            frontmatter_errors("example-skill", content),
        )

    def test_accepts_quoted_description_with_colon(self):
        content = '---\nname: example-skill\ndescription: "Builds services: APIs and workers. Use when coding."\n---\n'
        self.assertEqual(frontmatter_errors("example-skill", content), [])

    def test_rejects_block_scalar_description(self):
        content = "---\nname: example-skill\ndescription: >\n  Formats notes. Use when drafting.\n---\n"
        self.assertIn(
            "frontmatter description uses a YAML block scalar; write it on one line",
            frontmatter_errors("example-skill", content),
        )

    def test_rejects_xml_tag_in_description(self):
        content = "---\nname: example-skill\ndescription: Formats <notes>. Use when drafting.\n---\n"
        self.assertIn(
            "frontmatter description contains an XML tag",
            frontmatter_errors("example-skill", content),
        )

    def test_rejects_name_over_provider_limit(self):
        skill_id = "a" * 65
        content = f"---\nname: {skill_id}\ndescription: Valid description. Use when testing.\n---\n"
        self.assertIn(
            "frontmatter name exceeds 64 characters",
            frontmatter_errors(skill_id, content),
        )


class LongReferenceNavigationTests(unittest.TestCase):
    def test_accepts_long_reference_with_contents_heading(self):
        with tempfile.TemporaryDirectory() as temporary:
            skill_dir = Path(temporary)
            reference = skill_dir / "references" / "guide.md"
            reference.parent.mkdir()
            reference.write_text("# Guide\n\n## Contents\n\n" + ("body\n" * 110), encoding="utf-8")
            self.assertEqual(long_reference_errors(skill_dir), [])

    def test_rejects_long_reference_without_contents_heading(self):
        with tempfile.TemporaryDirectory() as temporary:
            skill_dir = Path(temporary)
            reference = skill_dir / "references" / "guide.md"
            reference.parent.mkdir()
            reference.write_text("# Guide\n\n" + ("body\n" * 110), encoding="utf-8")
            errors = long_reference_errors(skill_dir)
            self.assertEqual(len(errors), 1)
            self.assertIn("without a contents heading", errors[0])

    def test_does_not_require_contents_for_short_reference(self):
        with tempfile.TemporaryDirectory() as temporary:
            skill_dir = Path(temporary)
            reference = skill_dir / "references" / "guide.md"
            reference.parent.mkdir()
            reference.write_text("# Guide\n\nShort reference.\n", encoding="utf-8")
            self.assertEqual(long_reference_errors(skill_dir), [])


if __name__ == "__main__":
    unittest.main()
