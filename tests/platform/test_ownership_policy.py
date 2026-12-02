import unittest
from core.contracts.ownership import claims_conflict, normalize_repo_path, paths_overlap


class OwnershipPolicyTests(unittest.TestCase):
    def test_rejects_unsafe_paths(self):
        for path in ('/etc/passwd', '../secret', 'src/../secret', 'C:/repo/file', 'src//file'):
            with self.subTest(path=path), self.assertRaises(ValueError):
                normalize_repo_path(path)

    def test_segment_aware_overlap(self):
        self.assertTrue(paths_overlap('src/ui', 'src/ui/Button.tsx'))
        self.assertFalse(paths_overlap('src/ui', 'src/uikit/Button.tsx'))

    def test_read_read_is_compatible(self):
        self.assertFalse(claims_conflict('shared_read', ['src/ui'], 'shared_read', ['src/ui/Button.tsx']))

    def test_any_overlapping_write_conflicts(self):
        self.assertTrue(claims_conflict('shared_read', ['src/ui'], 'exclusive_write', ['src/ui/Button.tsx']))
        self.assertTrue(claims_conflict('exclusive_write', ['src/ui'], 'shared_read', ['src/ui/Button.tsx']))
        self.assertTrue(claims_conflict('exclusive_write', ['src/ui'], 'exclusive_write', ['src/ui/Button.tsx']))


if __name__ == '__main__':
    unittest.main()
