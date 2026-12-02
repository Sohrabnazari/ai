import copy, sys, unittest
from datetime import datetime, timezone
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]; sys.path.insert(0,str(ROOT/"tools"))
from claude_entitlements import EntitlementError, decide, load, validate
FIXTURE=ROOT/"registry/claude-account-entitlements.example.json"
NOW=datetime(2026,11,29,12,0,tzinfo=timezone.utc)
def verified_snapshot():
    data=load(FIXTURE); data.update({"plan_tier":"max","plan_verified":True,"plan_source":"claude_account_settings","observed_at":"2026-11-29T11:00:00Z"})
    data["capabilities"][0].update({"state":"eligible","evidence_source":"claude_account_settings","observed_at":"2026-11-29T11:00:00Z","expires_at":"2026-11-30T11:00:00Z","verified":True})
    return data
class ClaudeEntitlementTests(unittest.TestCase):
    def test_unverified_example_fails_closed(self):
        data=load(FIXTURE); validate(data); self.assertEqual(decide(data,"cloud_sessions",NOW)["decision"],"needs_human")
    def test_verified_current_capability_is_eligible(self):
        result=decide(verified_snapshot(),"cloud_sessions",NOW); self.assertEqual(result["decision"],"eligible"); self.assertEqual(result["plan_tier"],"max")
    def test_api_key_auth_is_denied(self):
        data=verified_snapshot(); data["account_mode"]="api_key"; self.assertEqual(decide(data,"cloud_sessions",NOW)["decision"],"deny")
    def test_third_party_auth_is_denied(self):
        data=verified_snapshot(); data["account_mode"]="third_party_provider"; self.assertEqual(decide(data,"cloud_sessions",NOW)["decision"],"deny")
    def test_stale_plan_requires_human(self):
        data=verified_snapshot(); data["observed_at"]="2026-11-20T11:00:00Z"; self.assertEqual(decide(data,"cloud_sessions",NOW)["reason"],"account_evidence_stale")
    def test_expired_capability_requires_human(self):
        data=verified_snapshot(); data["capabilities"][0]["expires_at"]="2026-11-29T11:59:00Z"; self.assertEqual(decide(data,"cloud_sessions",NOW)["reason"],"capability_evidence_expired")
    def test_unknown_capability_requires_human(self):
        data=verified_snapshot(); data["capabilities"][0]["state"]="unknown"; self.assertEqual(decide(data,"cloud_sessions",NOW)["decision"],"needs_human")
    def test_ineligible_capability_is_denied(self):
        data=verified_snapshot(); data["capabilities"][0]["state"]="ineligible"; self.assertEqual(decide(data,"cloud_sessions",NOW)["decision"],"deny")
    def test_missing_capability_requires_human(self):
        self.assertEqual(decide(verified_snapshot(),"computer_use",NOW)["reason"],"capability_not_observed")
    def test_duplicate_capabilities_rejected(self):
        data=verified_snapshot(); data["capabilities"].append(copy.deepcopy(data["capabilities"][0]))
        with self.assertRaises(EntitlementError): validate(data)
    def test_raw_email_field_rejected(self):
        data=verified_snapshot(); data["email"]="person@example.invalid"
        with self.assertRaises(EntitlementError): validate(data)
    def test_account_reference_must_be_hashed(self):
        data=verified_snapshot(); data["account_ref_sha256"]="account@example.invalid"
        with self.assertRaises(EntitlementError): validate(data)
    def test_privacy_flags_cannot_be_weakened(self):
        data=verified_snapshot(); data["privacy"]["credentials_saved"]=True
        with self.assertRaises(EntitlementError): validate(data)
    def test_unknown_plan_cannot_be_verified(self):
        data=verified_snapshot(); data["plan_tier"]="unknown"
        with self.assertRaises(EntitlementError): validate(data)
    def test_plan_tier_does_not_infer_capability(self):
        data=verified_snapshot(); data["capabilities"][0]["state"]="unknown"
        self.assertEqual(decide(data,"cloud_sessions",NOW)["decision"],"needs_human")
    def test_future_evidence_requires_human(self):
        data=verified_snapshot(); data["observed_at"]="2026-11-30T11:00:00Z"
        self.assertEqual(decide(data,"cloud_sessions",NOW)["reason"],"account_evidence_from_future")
if __name__=="__main__": unittest.main(verbosity=2)
