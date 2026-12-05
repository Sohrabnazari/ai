import copy, json, sys, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
import h1_contracts as h1  # noqa: E402

try:
    import jsonschema
except ImportError:
    jsonschema = None

CATALOG = json.loads((ROOT / "registry/h1-control-plane-api.json").read_text())
DOC = (ROOT / CATALOG["source_doc"]).read_text()
TS = "2026-12-05T10:00:00Z"


def schema(name):
    return json.loads((ROOT / f"schemas/{name}.schema.json").read_text())


def valid(name, value):
    if jsonschema is None:
        return True
    try:
        jsonschema.validate(value, schema(name))
        return True
    except jsonschema.ValidationError:
        return False


def audit(payload=None):
    payload = payload if payload is not None else {"title": "Add login"}
    return {"id": "aud_1", "organization_id": "org_1", "project_id": "prj_1", "actor_type": "agent", "actor_id": "agt_1",
            "action": "task.create", "target_type": "task", "target_id": "tsk_1", "decision": "allow",
            "correlation_id": "cor_1", "payload": payload, "payload_hash": h1.payload_hash(payload), "created_at": TS}


class CatalogTests(unittest.TestCase):
    def test_catalog_matches_schema_and_has_no_errors(self):
        self.assertTrue(valid("h1-control-plane-api", CATALOG))
        self.assertEqual(h1.check_catalog(CATALOG, DOC), [])

    def test_every_documented_endpoint_is_in_the_catalog(self):
        self.assertEqual(h1.doc_endpoints(DOC), {(o["method"], o["path"]) for o in CATALOG["operations"]})

    def test_drift_is_reported_both_ways(self):
        extra = copy.deepcopy(CATALOG)
        extra["operations"].append(dict(extra["operations"][0], operation_id="get_extra", path="/extra", path_params=[]))
        self.assertTrue(any("not documented" in e for e in h1.check_catalog(extra, DOC)))
        missing = copy.deepcopy(CATALOG)
        missing["operations"].pop()
        self.assertTrue(any("missing from the catalog" in e for e in h1.check_catalog(missing, DOC)))

    def test_unaudited_write_is_rejected(self):
        bad = copy.deepcopy(CATALOG)
        next(o for o in bad["operations"] if o["method"] == "POST")["audited"] = False
        self.assertTrue(any("must be audited" in e for e in h1.check_catalog(bad)))

    def test_post_without_idempotency_key_is_rejected(self):
        bad = copy.deepcopy(CATALOG)
        op = next(o for o in bad["operations"] if o["path"] == "/projects" and o["method"] == "POST")
        op["idempotency"] = "natural"
        self.assertTrue(any("idempotency key" in e for e in h1.check_catalog(bad)))

    def test_shell_command_field_is_rejected(self):
        bad = copy.deepcopy(CATALOG)
        next(o for o in bad["operations"] if o["path"].endswith("/verify"))["request_fields"].append("Command")
        self.assertTrue(any("shell-like" in e for e in h1.check_catalog(bad)))

    def test_cancel_and_resume_must_be_managed_only(self):
        ops = [o for o in CATALOG["operations"] if o["path"].endswith(("/cancel", "/resume"))]
        self.assertEqual(len(ops), 2)
        bad = copy.deepcopy(CATALOG)
        for o in bad["operations"]:
            if o["path"].endswith("/cancel"):
                o.pop("managed_only")
        self.assertTrue(any("managed_only" in e for e in h1.check_catalog(bad)))

    def test_policy_and_approval_decisions_are_human_only(self):
        for o in CATALOG["operations"]:
            if o["permission"] in ("policy.modify", "approval.decide"):
                self.assertTrue(o["human_only"], o["path"])
        bad = copy.deepcopy(CATALOG)
        next(o for o in bad["operations"] if o["permission"] == "approval.decide")["human_only"] = False
        self.assertTrue(any("human_only" in e for e in h1.check_catalog(bad)))

    def test_event_stream_endpoint_is_marked(self):
        sse = [o for o in CATALOG["operations"] if o.get("response_media_type") == "text/event-stream"]
        self.assertEqual([o["path"] for o in sse], ["/executions/{executionId}/events"])


class AuditTests(unittest.TestCase):
    def test_valid_event_passes(self):
        e = audit()
        self.assertTrue(valid("h1-audit-event", e))
        h1.check_audit_event(e)

    def test_hash_is_stable_across_key_order(self):
        self.assertEqual(h1.payload_hash({"a": 1, "b": 2}), h1.payload_hash({"b": 2, "a": 1}))

    def test_edited_payload_is_detected(self):
        e = audit()
        e["payload"]["title"] = "Something else"
        with self.assertRaises(h1.ContractError):
            h1.check_audit_event(e)

    def test_secret_in_payload_is_refused(self):
        with self.assertRaises(h1.ContractError):
            h1.check_audit_event(audit({"note": "api_key=sk_live_abcdef123456"}))

    def test_unknown_actor_or_decision_fails_schema(self):
        for field, value in (("actor_type", "robot"), ("decision", "maybe"), ("payload_hash", "abc")):
            e = audit()
            e[field] = value
            self.assertFalse(valid("h1-audit-event", e), field)

    def test_no_update_or_delete_operation_exists_for_audit(self):
        for o in CATALOG["operations"]:
            self.assertFalse("audit" in o["path"] and o["method"] in ("PATCH", "DELETE"))


class IdentityTests(unittest.TestCase):
    def test_examples_validate(self):
        examples = [
            {"kind": "organization", "id": "org_1", "name": "Acme", "policy_id": None, "created_at": TS},
            {"kind": "membership", "organization_id": "org_1", "user_id": "usr_1", "role": "owner", "created_at": TS},
            {"kind": "project", "id": "prj_1", "organization_id": "org_1", "name": "App", "repository_url": "https://example.com/r.git",
             "default_branch": "main", "operating_mode": "supervised", "default_profile_id": None, "policy_id": None,
             "status": "active", "created_at": TS, "updated_at": TS},
            {"kind": "repository", "id": "rep_1", "project_id": "prj_1", "provider": "github", "remote_url": "https://example.com/r.git",
             "default_branch": "main", "trust_state": "trusted", "connected_at": TS},
            {"kind": "integration_connection", "id": "con_1", "organization_id": "org_1", "project_id": None,
             "integration_type": "agent", "provider_id": "claude", "external_account_ref": "acct", "credential_ref": "vault://org_1/claude",
             "status": "active", "capabilities": ["cancel"], "created_at": TS},
        ]
        for e in examples:
            self.assertTrue(valid("h1-identity", e), e["kind"])

    def test_raw_secret_is_not_a_credential_ref(self):
        con = {"kind": "integration_connection", "id": "con_1", "organization_id": "org_1", "project_id": None, "integration_type": "agent",
               "provider_id": "claude", "external_account_ref": "acct", "credential_ref": "sk-live-abcdef", "status": "active",
               "capabilities": [], "created_at": TS}
        self.assertFalse(valid("h1-identity", con))

    def test_unknown_role_and_extra_field_fail(self):
        m = {"kind": "membership", "organization_id": "org_1", "user_id": "usr_1", "role": "god", "created_at": TS}
        self.assertFalse(valid("h1-identity", m))
        m["role"] = "owner"
        m["extra"] = 1
        self.assertFalse(valid("h1-identity", m))


if __name__ == "__main__":
    unittest.main()
