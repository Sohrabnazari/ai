#!/usr/bin/env python3
import copy,json,unittest
from pathlib import Path
from tools.claude_entitlements import validate
ROOT=Path(__file__).resolve().parents[2]
class Tests(unittest.TestCase):
 def setUp(self): self.data=json.loads((ROOT/"tests/platform/fixtures/claude-account-entitlement.example.json").read_text())
 def test_fixture(self): validate(self.data)
 def test_api_cannot_claim_subscription(self):
  d=copy.deepcopy(self.data); d["auth_surface"]="anthropic_api"
  with self.assertRaisesRegex(ValueError,"cannot claim"): validate(d)
 def test_secret_rejected(self):
  d=copy.deepcopy(self.data); d["access_token"]="redacted"
  with self.assertRaisesRegex(ValueError,"sensitive field"): validate(d)
 def test_available_requires_evidence(self):
  d=copy.deepcopy(self.data); d["capabilities"][0]["evidence"]="not_observed"
  with self.assertRaisesRegex(ValueError,"requires evidence"): validate(d)
 def test_conditional_requires_condition(self):
  d=copy.deepcopy(self.data); d["capabilities"][2].pop("condition")
  with self.assertRaisesRegex(ValueError,"requires condition"): validate(d)
 def test_duplicate_capability(self):
  d=copy.deepcopy(self.data); d["capabilities"].append(copy.deepcopy(d["capabilities"][0]))
  with self.assertRaisesRegex(ValueError,"duplicate"): validate(d)
 def test_unknown_tier_not_authoritative(self):
  d=copy.deepcopy(self.data); d["plan_tier"]="unknown"; d["plan_evidence"]["confidence"]="authoritative"
  with self.assertRaisesRegex(ValueError,"unknown tier"): validate(d)
 def test_api_fallback_forbidden(self):
  d=copy.deepcopy(self.data); d["policy"]["api_fallback_allowed"]=True
  with self.assertRaisesRegex(ValueError,"unsafe policy"): validate(d)
if __name__=="__main__": unittest.main()
