#!/usr/bin/env python3
"""Offline structural and JavaScript syntax tests for the Video Studio browser UI."""
from html.parser import HTMLParser
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[2]
UI = ROOT / "packs/media-production/studio-ui/index.html"
REQUIRED_IDS = {
    "projectName", "topic", "audience", "topicDomain", "language", "customLanguage",
    "tone", "hook", "keyPoints", "scriptMode", "scriptText", "scriptTextWrap", "callToAction", "platform", "fps",
    "duration", "visualMode", "palette", "animation", "pacing", "transition",
    "narrationMode", "voiceDirection", "ttsProvider", "musicMode", "musicMood",
    "musicIntensity", "soundEffects", "captionsEnabled", "captionStyle",
    "captionPosition", "sidecar", "burnIn", "budget", "importFile", "downloadButton",
    "downloadProfile", "copyBrief", "jsonPreview",
}

class StudioHTMLParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids = set()
        self.scripts = []
        self.in_script = False
        self.labels = set()
        self.buttons = set()
        self.external_assets = []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if attrs.get("id"):
            self.ids.add(attrs["id"])
        if tag == "label" and attrs.get("for"):
            self.labels.add(attrs["for"])
        if tag == "button" and attrs.get("id"):
            self.buttons.add(attrs["id"])
        if tag == "script":
            if attrs.get("src"):
                self.external_assets.append(attrs["src"])
            self.in_script = True
            self.scripts.append("")
        if tag == "link" and attrs.get("href", "").startswith(("http:", "https:")):
            self.external_assets.append(attrs["href"])

    def handle_endtag(self, tag):
        if tag == "script":
            self.in_script = False

    def handle_data(self, data):
        if self.in_script and self.scripts:
            self.scripts[-1] += data

class VideoStudioUITests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.html = UI.read_text(encoding="utf-8")
        cls.parser = StudioHTMLParser()
        cls.parser.feed(cls.html)

    def test_all_configuration_controls_exist(self):
        self.assertTrue(REQUIRED_IDS.issubset(self.parser.ids),
                        f"missing controls: {sorted(REQUIRED_IDS - self.parser.ids)}")

    def test_ui_is_self_contained_and_offline(self):
        self.assertFalse(self.parser.external_assets, self.parser.external_assets)
        self.assertNotIn("XMLHttpRequest", self.html)
        self.assertNotIn("WebSocket(", self.html)
        self.assertNotIn("fetch(", self.html)
        self.assertIn("LOCAL ONLY", self.html)
        self.assertIn("Configuration UI only", self.html)

    def test_locale_and_visual_options_match_profile_contract(self):
        self.assertIn('pattern="[a-z]{2,3}(-[A-Za-z0-9]{2,8})*"', self.html)
        for option in ("isometric", "diorama", "clay", "paper", "flat", "fa-IR", "instagram-reels", "youtube-shorts", "tiktok"):
            self.assertIn('value="' + option + '"', self.html)

    def test_export_and_import_actions_are_present(self):
        for action in ("downloadButton", "downloadProfile", "copyBrief", "importButton", "resetButton"):
            self.assertIn(action, self.parser.ids)
        self.assertIn("function profile()", self.html)
        self.assertIn("function importProfile(file)", self.html)
        self.assertIn("content_brief", self.html)
        self.assertIn("production_options", self.html)

    def test_browser_and_media_tool_javascript_syntax(self):
        node = shutil.which("node")
        if not node:
            self.skipTest("Node.js is not installed in this validation environment")
        self.assertEqual(len(self.parser.scripts), 1)
        with tempfile.NamedTemporaryFile("w", suffix=".js", encoding="utf-8") as script:
            script.write(self.parser.scripts[0])
            script.flush()
            result = subprocess.run([node, "--check", script.name], capture_output=True, text=True, check=False)
        self.assertEqual(result.returncode, 0, result.stderr)
        for path in (
            ROOT / "packs/media-production/tools/video-studio-renderer.mjs",
            ROOT / "packs/media-production/tools/video-studio-captions.mjs",
        ):
            result = subprocess.run([node, "--check", str(path)], capture_output=True, text=True, check=False)
            self.assertEqual(result.returncode, 0, f"{path}: {result.stderr}")

if __name__ == "__main__":
    unittest.main()
