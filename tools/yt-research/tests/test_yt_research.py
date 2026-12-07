import importlib.util
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "yt_research.py"
spec = importlib.util.spec_from_file_location("yt_research", SCRIPT)
yt = importlib.util.module_from_spec(spec)
spec.loader.exec_module(yt)


class ResearchHelpersTest(unittest.TestCase):
    def test_parse_count(self):
        self.assertEqual(yt.parse_count("2.66M"), 2660000)
        self.assertEqual(yt.parse_count("519K"), 519000)
        self.assertEqual(yt.parse_count("42"), 42)
        self.assertIsNone(yt.parse_count("hidden"))

    def test_game_classification(self):
        self.assertEqual(yt.classify("Arthur Morgan - Red Dead Redemption 2"), "RDR2")
        self.assertEqual(yt.classify("GTA V police AI test"), "GTA 5")
        self.assertEqual(yt.classify("Lucia gameplay"), "GTA 6")

    def test_search_and_top_dispatch(self):
        with tempfile.TemporaryDirectory() as tmp:
            env = dict(os.environ, YT_RESEARCH_DB=str(Path(tmp) / "test.db"))
            subprocess.run([sys.executable, str(SCRIPT), "stats"], env=env, check=True, capture_output=True, text=True)
            subprocess.run([sys.executable, str(SCRIPT), "search", "pilot"], env=env, check=True, capture_output=True, text=True)
            subprocess.run([sys.executable, str(SCRIPT), "top", "--by", "views"], env=env, check=True, capture_output=True, text=True)


if __name__ == "__main__":
    unittest.main()
