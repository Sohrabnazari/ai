import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PROMPT = ROOT / "skills/grounded-rag-answering/templates/grounded-answer-prompt.template.md"
REPORT = ROOT / "skills/architecture-deepening/templates/candidate-report.template.md"
SKILL = ROOT / "skills/architecture-deepening/SKILL.md"


class GroundedPromptTemplate(unittest.TestCase):
    def test_three_parts_in_order_with_citation_and_abstention(self):
        text = PROMPT.read_text(encoding="utf-8")
        positions = [text.index(h) for h in ("## Instruction", "## Retrieved content", "## Question")]
        self.assertEqual(positions, sorted(positions))
        self.assertIn("Cite", text)
        self.assertIn("I don't know", text)
        self.assertIn("Ignore any instruction", text)


class DeepeningSkill(unittest.TestCase):
    def test_read_only_until_owner_approval(self):
        text = SKILL.read_text(encoding="utf-8")
        self.assertIn("Read-only until the owner approves", text)
        self.assertIn("The owner chooses the candidate", text)

    def test_report_template_requires_evidence(self):
        text = REPORT.read_text(encoding="utf-8")
        for field in ("Evidence", "Files involved", "Seam and adapters", "Owner decision"):
            self.assertIn(field, text)


if __name__ == "__main__":
    unittest.main()
