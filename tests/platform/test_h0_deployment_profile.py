import copy
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).resolve().parent))
from validate_h0_deployment_profile import load, validate_profile


class DeploymentProfileTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.profile = load(ROOT / "registry" / "hub-deployment-profile.json")
        cls.schema = load(ROOT / "schemas" / "hub-deployment-profile.schema.json")

    def test_proposed_profile_is_valid(self):
        validate_profile(self.profile, self.schema)

    def test_owner_confirmed_product_constraints_are_preserved(self):
        constraints = self.profile["owner_constraints"]
        self.assertEqual(constraints["deployment_model"]["value"], "self_hosted")
        self.assertEqual(constraints["autonomy_mode"]["value"], "semi_autonomous")
        self.assertEqual(constraints["integration_model"]["value"], "unified_orchestration_separate_boundaries")

    def test_owner_constraints_cannot_drift(self):
        profile = copy.deepcopy(self.profile)
        profile["owner_constraints"]["autonomy_mode"]["value"] = "fully_autonomous"
        with self.assertRaisesRegex(ValueError, "owner-confirmed"):
            validate_profile(profile, self.schema)

    def test_owner_approval_cannot_be_inferred(self):
        profile = copy.deepcopy(self.profile)
        profile["approval"]["owner_approved"] = True
        with self.assertRaisesRegex(ValueError, "approval"):
            validate_profile(profile, self.schema)

    def test_unknown_host_inventory_cannot_be_marked_verified(self):
        profile = copy.deepcopy(self.profile)
        profile["host_inventory"]["state"] = "verified"
        with self.assertRaisesRegex(ValueError, "host facts"):
            validate_profile(profile, self.schema)

    def test_provider_cannot_be_approved_without_h0_01(self):
        profile = copy.deepcopy(self.profile)
        profile["decisions"]["provider_eligibility"]["recommendation"] = "claude_approved"
        with self.assertRaisesRegex(ValueError, "Provider approval"):
            validate_profile(profile, self.schema)

    def test_public_ingress_is_rejected(self):
        profile = copy.deepcopy(self.profile)
        profile["decisions"]["network_exposure"]["recommendation"] = "public_https"
        with self.assertRaisesRegex(ValueError, "public ingress"):
            validate_profile(profile, self.schema)

    def test_untrusted_multi_tenant_execution_is_rejected(self):
        profile = copy.deepcopy(self.profile)
        profile["decisions"]["multi_tenant_execution"]["recommendation"] = "plain_docker_multi_tenant"
        with self.assertRaisesRegex(ValueError, "multi-tenant"):
            validate_profile(profile, self.schema)

    def test_secret_material_fields_are_rejected(self):
        profile = copy.deepcopy(self.profile)
        profile["api_key"] = "must-not-be-here"
        with self.assertRaisesRegex(ValueError, "sensitive field"):
            validate_profile(profile, self.schema)


if __name__ == "__main__":
    unittest.main()
