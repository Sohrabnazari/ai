import json, subprocess, sys, tempfile, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
import capability_builder as cb  # noqa: E402

TOOL = ROOT / "tools" / "capability_builder.py"
CARD = "Makes short explainer videos, reels and carousels end to end: research, script, voiceover, coded motion graphics, edit, QA and delivery"
AUD = "creators who want polished short-form content without editing it themselves"


class BuilderTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.out = Path(self.tmp.name) / "proj"

    def tearDown(self):
        self.tmp.cleanup()

    def test_skill_scaffold_has_frontmatter_and_markers(self):
        cb.new("skill", "frontend-review", "Review frontend changes for accessibility and performance.", self.out)
        text = (self.out / "skills/frontend-review/SKILL.md").read_text()
        self.assertTrue(text.startswith("---\nname: frontend-review\ndescription: Review frontend"))
        self.assertIn("[fill in", text)
        self.assertIn("Ask a human before anything is published", text)

    def test_agent_scaffold(self):
        cb.new("agent", "log-triager", "Sorts error logs by cause.", self.out, tools="Read, Grep", model="sonnet")
        text = (self.out / ".claude/agents/log-triager.md").read_text()
        self.assertIn("tools: Read, Grep", text)
        self.assertIn("model: sonnet", text)

    def test_bot_card_follows_the_listing_shape_and_projects_to_every_provider(self):
        files = cb.new("bot", "short-form-studio", CARD, self.out, audience=AUD, stages="research,script,voiceover,edit",
                       providers=list(cb.PROVIDERS))
        card = (self.out / "bots/short-form-studio/bot.md").read_text()
        self.assertIn(CARD + ". For " + AUD + ".", card)
        self.assertEqual([l for l in card.splitlines() if l.startswith("### ")],
                         ["### 1. Research", "### 2. Script", "### 3. Voiceover", "### 4. Edit"])
        self.assertIn("A human approves before the bot publishes", card)
        for rel in (".claude/agents/short-form-studio.md", ".cursor/agents/short-form-studio.md",
                    ".grok/agents/short-form-studio.md", ".codex/agents/short-form-studio.toml"):
            self.assertTrue((self.out / rel).is_file(), rel)
        self.assertEqual(len(files), 5)
        self.assertIn("confirm the field names", (self.out / ".codex/agents/short-form-studio.toml").read_text())

    def test_codex_toml_escapes_quotes(self):
        cb.new("bot", "quote-bot", 'Says "hello" to people', self.out, providers=["codex"])
        text = (self.out / ".codex/agents/quote-bot.toml").read_text()
        self.assertIn('description = "Says \'hello\' to people"', text)

    def test_check_fails_until_markers_are_filled(self):
        cb.new("skill", "my-skill", "Does a thing.", self.out)
        self.assertTrue(cb.check([self.out]))
        path = self.out / "skills/my-skill/SKILL.md"
        import re
        path.write_text(re.sub(r"\[fill in[^\]]*\]", "real content", path.read_text()))
        self.assertEqual(cb.check([self.out]), [])

    def test_check_flags_a_skill_without_frontmatter(self):
        path = self.out / "skills/x"
        path.mkdir(parents=True)
        (path / "SKILL.md").write_text("# no frontmatter\n")
        self.assertTrue(any("frontmatter" in p for p in cb.check([self.out])))

    def test_never_overwrites_without_force_and_never_escapes_out(self):
        cb.new("skill", "dup-skill", "One.", self.out)
        with self.assertRaises(cb.BuildError):
            cb.new("skill", "dup-skill", "Two.", self.out)
        cb.new("skill", "dup-skill", "Two.", self.out, force=True)
        self.assertIn("description: Two.", (self.out / "skills/dup-skill/SKILL.md").read_text())
        for bad in ("../evil", "a/b", "A_B", "x", "-lead", ""):
            with self.assertRaises(cb.BuildError):
                cb.new("skill", bad, "d", self.out)
        self.assertFalse((Path(self.tmp.name) / "evil").exists())

    def test_description_required_and_collapsed_to_one_line(self):
        with self.assertRaises(cb.BuildError):
            cb.new("skill", "empty-one", "   ", self.out)
        cb.new("skill", "multi-line", "Line one\nline two", self.out)
        self.assertIn("description: Line one line two", (self.out / "skills/multi-line/SKILL.md").read_text())

    def test_cli_tags_the_result_in_the_user_file_only(self):
        tags = Path(self.tmp.name) / "tags.json"
        r = subprocess.run([sys.executable, str(TOOL), "new", "bot", "short-form-studio", "--description", CARD, "--audience", AUD,
                            "--for", "all", "--out", str(self.out), "--tag", "short-form", "--tag-name", "Short-form social",
                            "--tags-file", str(tags)], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)
        tag = json.loads(tags.read_text())["tags"][0]
        self.assertEqual((tag["id"], tag["name"], tag["provides"]), ("short-form", "Short-form social", {"bots": ["short-form-studio"]}))
        r2 = subprocess.run([sys.executable, str(TOOL), "new", "skill", "captions", "--description", "Caption videos.", "--out", str(self.out),
                             "--tag", "short-form", "--tags-file", str(tags)], capture_output=True, text=True)
        self.assertEqual(r2.returncode, 0, r2.stderr)
        tag = json.loads(tags.read_text())["tags"][0]
        self.assertEqual((tag["provides"]["bots"], tag["provides"]["skills"], tag["skills"]), (["short-form-studio"], ["captions"], ["captions"]))
        self.assertEqual(tag["name"], "Short-form social")

    def test_cli_errors_exit_nonzero_without_a_traceback(self):
        r = subprocess.run([sys.executable, str(TOOL), "new", "skill", "Bad Name", "--description", "d", "--out", str(self.out)],
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 2)
        self.assertNotIn("Traceback", r.stderr)
        r = subprocess.run([sys.executable, str(TOOL), "new", "bot", "ok-bot", "--description", "d", "--for", "bing", "--out", str(self.out)],
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 2)

    def test_generated_files_hold_no_secrets_or_network_calls(self):
        cb.new("bot", "clean-bot", CARD, self.out, audience=AUD, providers=list(cb.PROVIDERS))
        for path in self.out.rglob("*"):
            if path.is_file():
                text = path.read_text().lower()
                for needle in ("api_key", "password", "token=", "http://", "https://"):
                    self.assertNotIn(needle, text, f"{needle} in {path}")


if __name__ == "__main__":
    unittest.main()
