import copy
import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import validate_phase13_workstreams as v

ROOT = Path(__file__).resolve().parents[2]
ROADMAP = json.loads((ROOT / "registry/platform-roadmap.json").read_text(encoding="utf-8"))
REGISTRY = json.loads((ROOT / "registry/phase-13-workstreams.json").read_text(encoding="utf-8"))


class LiveRoadmapInvariants(unittest.TestCase):
    def test_current_roadmap_passes(self):
        v.check_live_roadmap(ROADMAP)

    def test_duplicate_track_id_rejected(self):
        r = copy.deepcopy(ROADMAP)
        r["tracks"].append(copy.deepcopy(r["tracks"][0]))
        with self.assertRaises(SystemExit):
            v.check_live_roadmap(r)

    def test_empty_track_rejected(self):
        r = copy.deepcopy(ROADMAP)
        r["tracks"][0]["items"] = []
        with self.assertRaises(SystemExit):
            v.check_live_roadmap(r)

    def test_state_counts_mismatch_rejected(self):
        r = copy.deepcopy(ROADMAP)
        state = next(iter(r["state_counts"]))
        r["state_counts"][state] += 1
        with self.assertRaises(SystemExit):
            v.check_live_roadmap(r)

    def test_growth_is_allowed(self):
        r = copy.deepcopy(ROADMAP)
        r["tracks"].append({"id": "new-track", "items": [{"id": "X1", "state": "planned"}]})
        r["state_counts"]["planned"] = r["state_counts"].get("planned", 0) + 1
        v.check_live_roadmap(r)


class SnapshotConsistency(unittest.TestCase):
    def test_recorded_snapshots_pass(self):
        v.check_audit_snapshot(REGISTRY["audit_snapshot"])
        v.check_roadmap_snapshot(REGISTRY["roadmap_snapshot"])

    def test_audit_sum_mismatch_rejected(self):
        a = copy.deepcopy(REGISTRY["audit_snapshot"])
        a["closed_pull_requests"] += 1
        with self.assertRaises(SystemExit):
            v.check_audit_snapshot(a)

    def test_roadmap_snapshot_sum_mismatch_rejected(self):
        s = copy.deepcopy(REGISTRY["roadmap_snapshot"])
        s["total_milestones"] += 1
        with self.assertRaises(SystemExit):
            v.check_roadmap_snapshot(s)


if __name__ == "__main__":
    unittest.main()
