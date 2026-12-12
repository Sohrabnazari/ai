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
        self.assertIn("Silence is not approval", card)
        for rel in (".claude/agents/short-form-studio.md", ".cursor/agents/short-form-studio.md",
                    ".grok/agents/short-form-studio.md", ".codex/agents/short-form-studio.toml"):
            self.assertTrue((self.out / rel).is_file(), rel)
        for rel in ("exports/chatgpt/short-form-studio.md", "exports/gemini/short-form-studio.md",
                    "bots/short-form-studio/bot.json", "bots/short-form-studio/RUNBOOK.md", "bots/short-form-studio/tests/cases.json"):
            self.assertTrue((self.out / rel).is_file(), rel)
        self.assertEqual(len(files), 10)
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

    def test_description_with_colon_is_quoted_as_valid_yaml(self):
        cb.new("skill", "colon-one", "Builds services: APIs and workers. Use when coding.", self.out)
        self.assertIn('description: "Builds services: APIs and workers. Use when coding."',
                      (self.out / "skills/colon-one/SKILL.md").read_text())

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


FILLED = "Concrete content written for this test."


def fill(path):
    import re
    for f in Path(path).rglob("*"):
        if f.is_file() and f.suffix in (".md", ".json", ".toml"):
            f.write_text(re.sub(r"\[fill in[^\]]*\]", FILLED, f.read_text()))


class BotLifecycleTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.out = Path(self.tmp.name) / "proj"
        cb.new("bot", "explainer-reels", CARD, self.out, audience=AUD, stages="research,script,edit,QA", providers=["chatgpt"],
               action="sohrab.creator.explainer-video", uses=["files", "network"])
        self.bot = self.out / "bots" / "explainer-reels"

    def tearDown(self):
        self.tmp.cleanup()

    def test_bot_json_is_the_canonical_record(self):
        meta = json.loads((self.bot / "bot.json").read_text())
        self.assertEqual((meta["id"], meta["version"], meta["actions"], meta["uses"], meta["required_secrets"]),
                         ("explainer-reels", "0.1.0", ["sohrab.creator.explainer-video"], ["files", "network"], []))
        self.assertEqual(meta["stages"], ["research", "script", "edit", "QA"])
        self.assertIn("does not publish", meta["note"])

    def test_every_bot_section_exists_in_the_scaffold(self):
        card = (self.bot / "bot.md").read_text()
        for section in cb.BOT_SECTIONS:
            self.assertRegex(card, rf"(?m)^## {section}$", section)

    def test_runbook_names_the_install_command_and_does_not_publish(self):
        text = (self.bot / "RUNBOOK.md").read_text()
        self.assertIn("install <project> @sohrab.creator.explainer-video --apply", text)
        self.assertIn("does not publish anything", text)

    def test_eval_fails_on_the_scaffold_and_passes_when_complete(self):
        self.assertTrue(cb.evaluate(self.bot))
        fill(self.out)
        self.assertEqual(cb.evaluate(self.bot), [])

    def test_eval_catches_each_structural_gap(self):
        fill(self.out)
        card = self.bot / "bot.md"
        text = card.read_text()
        card.write_text(text.replace("Silence is not approval", "Approval is optional"))
        self.assertTrue(any("silence" in p for p in cb.evaluate(self.bot)))
        card.write_text(text.replace("## Anti-jobs", "## Other"))
        self.assertTrue(any("Anti-jobs" in p for p in cb.evaluate(self.bot)))
        card.write_text(text)
        cases = self.bot / "tests" / "cases.json"
        data = json.loads(cases.read_text())
        data["cases"] = data["cases"][:2]
        cases.write_text(json.dumps(data))
        self.assertTrue(any("3 golden" in p for p in cb.evaluate(self.bot)))
        data["cases"] = [{"id": "a", "prompt": "p", "must": [], "must_not": []}] * 3
        cases.write_text(json.dumps(data))
        self.assertTrue(any("needs prompt, must and must_not" in p for p in cb.evaluate(self.bot)))
        (self.bot / "RUNBOOK.md").unlink()
        self.assertTrue(any("RUNBOOK" in p for p in cb.evaluate(self.bot)))

    def test_eval_flags_a_secret_value_but_not_the_word(self):
        fill(self.out)
        self.assertEqual(cb.evaluate(self.bot), [])  # the template text says "No secrets, tokens"
        card = self.bot / "bot.md"
        card.write_text(card.read_text() + "\nOPENAI_API_KEY=abcd1234efgh5678\n")
        self.assertTrue(any("secret value" in p for p in cb.evaluate(self.bot)))

    def test_eval_rejects_secret_values_listed_as_required_secrets(self):
        fill(self.out)
        meta_path = self.bot / "bot.json"
        meta = json.loads(meta_path.read_text())
        meta["required_secrets"] = ["API_KEY=abc123"]
        meta_path.write_text(json.dumps(meta))
        self.assertTrue(any("names only" in p for p in cb.evaluate(self.bot)))

    def test_export_needs_a_finished_bot_unless_drafts_are_allowed(self):
        with self.assertRaises(cb.BuildError):
            cb.export(self.bot, ["grok"], self.out)
        files, notes = cb.export(self.bot, ["grok"], self.out, allow_drafts=True)
        self.assertTrue((self.out / ".grok/agents/explainer-reels.md").is_file())
        self.assertIn("Not published", notes[0])
        self.assertIn("files, network", notes[0])

    def test_export_from_one_canonical_definition_gives_every_provider_the_same_instructions(self):
        fill(self.out)
        cb.export(self.bot, list(cb.PROVIDERS), self.out)
        body = (self.bot / "bot.md").read_text()
        for rel in (".claude/agents/explainer-reels.md", ".cursor/agents/explainer-reels.md", ".grok/agents/explainer-reels.md",
                    "exports/chatgpt/explainer-reels.md", "exports/gemini/explainer-reels.md"):
            self.assertIn(body, (self.out / rel).read_text(), rel)
        gpt = (self.out / "exports/chatgpt/explainer-reels.md").read_text()
        self.assertIn("does not publish a custom GPT", gpt)
        self.assertIn("Conversation starters", gpt)
        self.assertIn("does not publish a Gem", (self.out / "exports/gemini/explainer-reels.md").read_text())

    def test_export_refuses_a_folder_that_is_not_a_bot(self):
        with self.assertRaises(cb.BuildError):
            cb.export(self.out, ["grok"], self.out, allow_drafts=True)

    def test_extend_adds_a_numbered_stage_and_bumps_the_version(self):
        version = cb.extend(self.bot, "subtitles", after="script")
        self.assertEqual(version, "0.2.0")
        stages = [l for l in (self.bot / "bot.md").read_text().splitlines() if l.startswith("### ")]
        self.assertEqual(stages, ["### 1. Research", "### 2. Script", "### 3. Subtitles", "### 4. Edit", "### 5. QA"])
        self.assertEqual(json.loads((self.bot / "bot.json").read_text())["stages"], ["research", "script", "subtitles", "edit", "QA"])
        self.assertTrue(cb.check([self.bot]), "the new stage has a fill-in marker")

    def test_extend_refuses_duplicates_and_unknown_anchors(self):
        with self.assertRaises(cb.BuildError):
            cb.extend(self.bot, "script")
        with self.assertRaises(cb.BuildError):
            cb.extend(self.bot, "x1", after="nope")
        with self.assertRaises(cb.BuildError):
            cb.extend(self.bot, "  ")

    def test_extend_keeps_filled_in_stage_text(self):
        fill(self.out)
        card = self.bot / "bot.md"
        card.write_text(card.read_text().replace(FILLED, "Real script stage text.", 1))
        cb.extend(self.bot, "review", after="research")
        self.assertIn(FILLED, card.read_text())
        self.assertEqual(sum(1 for l in card.read_text().splitlines() if l.startswith("### ")), 5)

    def test_cli_eval_export_and_extend(self):
        run = lambda *a: subprocess.run([sys.executable, str(TOOL), *map(str, a)], capture_output=True, text=True)
        self.assertEqual(run("eval", self.bot).returncode, 1)
        self.assertEqual(run("extend", self.bot, "--stage", "qa review").returncode, 0)
        self.assertEqual(run("export", self.bot, "--for", "grok", "--out", self.out).returncode, 2)
        self.assertEqual(run("export", self.bot, "--for", "grok", "--out", self.out, "--allow-drafts").returncode, 0)
        fill(self.out)
        r = run("eval", self.bot)
        self.assertEqual(r.returncode, 0, r.stdout)


if __name__ == "__main__":
    unittest.main()
