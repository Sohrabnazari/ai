import shutil, subprocess, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PACK = ROOT / "packs" / "worktree-hub"


class WorktreeHubTests(unittest.TestCase):
    def test_pack_files_listed_in_the_manifest_exist(self):
        import json
        manifest = json.loads((PACK / "manifest.json").read_text())
        for entry in manifest["files"]:
            self.assertTrue((PACK / entry["source"]).is_file(), entry["source"])

    def test_pack_has_no_project_specific_names(self):
        text = "".join(p.read_text() for p in PACK.rglob("*") if p.is_file()).lower()
        for word in ("core-banking", "deposit", "sadad", "vcs."):
            self.assertNotIn(word, text)

    @unittest.skipUnless(shutil.which("node"), "node is not installed")
    def test_guard_unit_tests_pass(self):
        result = subprocess.run(["node", "--test", str(PACK / "tools" / "worktree-branch-guard.test.mjs")],
                                capture_output=True, text=True, timeout=120)
        self.assertEqual(result.returncode, 0, result.stdout[-2000:] + result.stderr[-2000:])


if __name__ == "__main__":
    unittest.main()
