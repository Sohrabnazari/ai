import json, sys, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
import approval_binding as ab  # noqa: E402
import derive_progress as dp  # noqa: E402
import plan_approval as pa  # noqa: E402
import platform_policy as pp  # noqa: E402
import verification_gate as vg  # noqa: E402

try:
    import jsonschema
except ImportError:  # CI may not have it; the logic tests still run
    jsonschema = None

EXAMPLES = json.loads((ROOT / "registry/autonomy-policies.example.json").read_text())
ORG, PROJECT = EXAMPLES
T0, T1, T2 = "2026-12-03T10:00:00Z", "2026-12-03T10:05:00Z", "2026-12-03T12:00:00Z"


def schema(name):
    return json.loads((ROOT / f"schemas/{name}.schema.json").read_text())


class PolicyTests(unittest.TestCase):
    def test_monitoring_mode_cannot_dispatch_or_mutate(self):
        chain = [{"id": "o", "version": 1, "scope": "organization", "operating_mode": "monitoring", "autonomy_level": "highly_autonomous",
                  "capabilities": {"agent.dispatch": "allow", "repository.write": "allow"}}]
        for cap in ("agent.dispatch", "repository.write", "git.push"):
            self.assertEqual(pp.evaluate(chain, cap)["decision"], "deny")
        self.assertEqual(pp.evaluate(chain, "repository.read")["decision"], "allow")

    def test_child_cannot_widen_a_parent_denial(self):
        child = {"id": "t", "version": 1, "scope": "task", "capabilities": {"deployment.production": "allow"}}
        self.assertEqual(pp.evaluate([ORG, PROJECT, child], "deployment.production")["decision"], "deny")

    def test_least_privilege_intersection_across_scopes(self):
        self.assertEqual(pp.evaluate([ORG, PROJECT], "pull_request.merge")["decision"], "approval")
        self.assertEqual(pp.evaluate([ORG, PROJECT], "repository.write")["decision"], "allow")

    def test_agent_cannot_modify_policy_or_raise_budget(self):
        grant = {"id": "s", "version": 1, "scope": "session", "capabilities": {"policy.modify": "allow", "budget.increase": "allow"}}
        for cap in ("policy.modify", "budget.increase"):
            self.assertEqual(pp.evaluate([ORG, PROJECT, grant], cap)["decision"], "deny")

    def test_unlisted_capability_is_denied_by_default(self):
        lone = {"id": "x", "version": 1, "scope": "project"}
        self.assertEqual(pp.evaluate([lone], "deployment.staging")["decision"], "deny")

    def test_production_is_never_automatic(self):
        grant = {"id": "p", "version": 1, "scope": "project", "capabilities": {"deployment.production": "allow"}}
        self.assertEqual(pp.evaluate([grant], "deployment.production")["decision"], "approval")

    def test_supervised_needs_a_human_for_dispatch(self):
        chain = [{"id": "p", "version": 1, "scope": "project", "autonomy_level": "supervised"}]
        self.assertEqual(pp.evaluate(chain, "agent.dispatch")["decision"], "approval")

    def test_chain_order_and_validation(self):
        with self.assertRaises(pp.PolicyError):
            pp.evaluate([PROJECT, ORG], "project.read")
        with self.assertRaises(pp.PolicyError):
            pp.evaluate([{"id": "b", "version": 0, "scope": "nope"}], "project.read")
        with self.assertRaises(pp.PolicyError):
            pp.evaluate([ORG], "made.up")

    def test_snapshot_detects_edits(self):
        snap = pp.snapshot([ORG, PROJECT])
        self.assertTrue(pp.snapshot_intact(snap))
        snap["decisions"]["deployment.production"] = "allow"
        self.assertFalse(pp.snapshot_intact(snap))

    @unittest.skipIf(jsonschema is None, "jsonschema not installed")
    def test_examples_match_schema(self):
        for policy in EXAMPLES:
            jsonschema.validate(policy, schema("autonomy-policy"))


class ApprovalTests(unittest.TestCase):
    PAYLOAD = {"operation": "git.push", "target": "repo:ai", "branch": "feat/x", "base_sha": "abc"}

    def make(self):
        return ab.request(request_id="r1", requester="agent-1", capability="git.push", payload=self.PAYLOAD,
                          policy_version="p@1", base_revision="abc", requested_at=T0, expires_at=T2)

    def approved(self):
        return ab.decide(self.make(), approver="human-1", approve=True, reason="ok", decided_at=T1)

    def test_hash_ignores_key_order(self):
        self.assertEqual(ab.payload_hash({"a": 1, "b": 2}), ab.payload_hash({"b": 2, "a": 1}))

    def test_valid_approval(self):
        self.assertEqual(ab.check(self.approved(), payload=self.PAYLOAD, base_revision="abc", policy_version="p@1", now=T1), (True, "valid"))

    def test_payload_change_invalidates(self):
        changed = {**self.PAYLOAD, "branch": "main"}
        self.assertEqual(ab.check(self.approved(), payload=changed, base_revision="abc", policy_version="p@1", now=T1)[1], "payload changed after approval")

    def test_base_revision_policy_and_expiry_invalidate(self):
        rec = self.approved()
        self.assertEqual(ab.check(rec, payload=self.PAYLOAD, base_revision="def", policy_version="p@1", now=T1)[1], "base revision changed")
        self.assertEqual(ab.check(rec, payload=self.PAYLOAD, base_revision="abc", policy_version="p@2", now=T1)[1], "policy version changed")
        self.assertEqual(ab.check(rec, payload=self.PAYLOAD, base_revision="abc", policy_version="p@1", now="2026-12-04T00:00:00Z")[1], "approval expired")

    def test_no_self_or_agent_approval(self):
        with self.assertRaises(PermissionError):
            ab.decide(self.make(), approver="agent-1", approve=True, reason="x", decided_at=T1)
        with self.assertRaises(PermissionError):
            ab.decide(self.make(), approver="bot", approve=True, reason="x", decided_at=T1, approver_is_agent=True)

    def test_pending_and_denied_are_not_valid_and_decide_once(self):
        self.assertFalse(ab.check(self.make(), payload=self.PAYLOAD, base_revision="abc", policy_version="p@1", now=T1)[0])
        with self.assertRaises(ValueError):
            ab.decide(self.approved(), approver="human-2", approve=False, reason="x", decided_at=T1)
        with self.assertRaises(ValueError):
            ab.decide(self.make(), approver="human-1", approve=True, reason="x", decided_at="2026-12-05T00:00:00Z")

    def test_payload_needs_operation_and_target(self):
        with self.assertRaises(ValueError):
            ab.request(request_id="r", requester="a", capability="c", payload={"operation": "x"}, policy_version="p", base_revision="b", requested_at=T0, expires_at=T2)

    def test_invalidate_keeps_reason(self):
        rec = ab.invalidate(self.approved(), "policy revoked")
        self.assertEqual((rec["state"], rec["invalidation_reason"]), ("invalidated", "policy revoked"))

    @unittest.skipIf(jsonschema is None, "jsonschema not installed")
    def test_record_matches_schema(self):
        jsonschema.validate(self.approved(), schema("approval-request"))


class VerificationTests(unittest.TestCase):
    EVIDENCE = [{"kind": "test_run", "result": "passed", "ref": "ci/1"}, {"kind": "review_report", "result": "approved", "ref": "pr/1"},
                {"kind": "approval", "result": "approved", "ref": "appr/1"}]

    def test_done_needs_every_gate(self):
        self.assertTrue(vg.is_done({"id": "t", "status": "review", "evidence": self.EVIDENCE})[0])
        missing = {"id": "t", "status": "review", "evidence": self.EVIDENCE[:2]}
        done, why = vg.is_done(missing)
        self.assertFalse(done)
        self.assertIn("approval: no evidence", why)

    def test_failed_evidence_and_missing_reference_do_not_pass(self):
        bad = [{"kind": "test_run", "result": "failed", "ref": "ci/1"}, {"kind": "review_report", "result": "approved", "ref": ""}]
        results = vg.gate_results({"evidence": bad, "required_gates": ["tests", "review"]})
        self.assertFalse(results["tests"]["passed"])
        self.assertFalse(results["review"]["passed"])

    def test_cancelled_is_never_done(self):
        self.assertFalse(vg.is_done({"status": "cancelled", "evidence": self.EVIDENCE})[0])

    def test_unknown_gate_and_scope_change(self):
        with self.assertRaises(ValueError):
            vg.gate_results({"required_gates": ["magic"], "evidence": []})
        self.assertTrue(vg.audited_scope_change({"approver": "h", "reason": "r", "audit_ref": "a"}))
        self.assertFalse(vg.audited_scope_change({"approver": "h", "reason": "r"}))

    @unittest.skipIf(jsonschema is None, "jsonschema not installed")
    def test_evidence_matches_schema(self):
        jsonschema.validate({"id": "t", "status": "review", "evidence": self.EVIDENCE}, schema("verification-evidence"))


class PlanTests(unittest.TestCase):
    CHAIN = [{"id": "p", "version": 1, "scope": "project", "autonomy_level": "semi_autonomous"}]

    def reviewed(self, plan=None, verdict="approve"):
        plan = plan or pa.new_plan("pl1", [{"goal": "add schema"}], allowed_paths=["schemas/"])
        plan = pa.transition(plan, "advisor_review")
        return pa.advisor_review(plan, advisor="advisor-1", verdict=verdict, notes="fine")

    def test_human_approval_flow(self):
        plan = pa.approve(self.reviewed(), approver="human-1")
        self.assertTrue(pa.approval_valid(plan))

    def test_editing_an_approved_plan_voids_the_approval(self):
        plan = pa.approve(self.reviewed(), approver="human-1")
        plan["steps"] = plan["steps"] + [{"goal": "extra"}]
        self.assertFalse(pa.approval_valid(plan))

    def test_edit_after_advisor_review_is_refused(self):
        plan = self.reviewed()
        plan["steps"] = [{"goal": "something else"}]
        with self.assertRaises(ValueError):
            pa.approve(plan, approver="human-1")

    def test_auto_approval_follows_autonomy(self):
        plan = pa.approve(self.reviewed(), approver="system", automatic=True, chain=self.CHAIN)
        self.assertTrue(plan["approval"]["automatic"])
        supervised = [{"id": "p", "version": 1, "scope": "project", "autonomy_level": "supervised"}]
        with self.assertRaises(PermissionError):
            pa.approve(self.reviewed(), approver="system", automatic=True, chain=supervised)

    def test_risky_plan_is_never_automatic(self):
        risky = pa.new_plan("pl2", [{"goal": "touch auth"}], allowed_paths=["auth/"], risk="high")
        with self.assertRaises(PermissionError):
            pa.approve(self.reviewed(risky), approver="system", automatic=True, chain=self.CHAIN)

    def test_advisor_rejection_blocks_approval_and_states_are_enforced(self):
        with self.assertRaises(ValueError):
            pa.approve(self.reviewed(verdict="changes"), approver="human-1")
        with self.assertRaises(ValueError):
            pa.transition(pa.new_plan("p", [{"goal": "g"}], allowed_paths=[]), "approved")
        with self.assertRaises(ValueError):
            pa.new_plan("p", [], allowed_paths=[])

    @unittest.skipIf(jsonschema is None, "jsonschema not installed")
    def test_plan_matches_schema(self):
        jsonschema.validate(pa.approve(self.reviewed(), approver="human-1"), schema("plan-approval"))


class ProgressTests(unittest.TestCase):
    def test_size_weighted_progress(self):
        tasks = [{"id": "a", "status": "done", "size": 3}, {"id": "b", "status": "implementation", "size": 1}, {"id": "c", "status": "todo", "size": 4}]
        self.assertEqual(dp.derive(tasks)["progress"], round(100 * (3 + 0.5) / 8, 1))

    def test_blocked_keeps_last_valid_weight_and_is_reported(self):
        tasks = [{"id": "a", "status": "blocked", "last_valid_status": "review", "size": 1}, {"id": "b", "status": "done", "size": 1}]
        out = dp.derive(tasks)
        self.assertEqual(out["progress"], 95.0)
        self.assertEqual(out["blocked"], ["a"])

    def test_failed_and_cancelled_stay_in_the_denominator(self):
        tasks = [{"id": "a", "status": "done", "size": 1}, {"id": "b", "status": "cancelled", "size": 1}, {"id": "c", "status": "failed", "size": 2}]
        self.assertEqual(dp.derive(tasks)["progress"], 25.0)

    def test_only_audited_scope_change_removes_a_task(self):
        tasks = [{"id": "a", "status": "done", "size": 1}, {"id": "b", "status": "cancelled", "size": 1}]
        unaudited = dp.derive(tasks, scope_changes=[{"task_id": "b", "approver": "h"}])
        audited = dp.derive(tasks, scope_changes=[{"task_id": "b", "approver": "h", "reason": "r", "audit_ref": "x"}])
        self.assertEqual((unaudited["progress"], audited["progress"]), (50.0, 100.0))
        self.assertEqual(audited["removed_by_scope_change"], ["b"])

    def test_self_reported_percentage_is_ignored_and_areas_split(self):
        tasks = [{"id": "a", "status": "todo", "size": 1, "reported_percent": 99, "area": "x"}, {"id": "b", "status": "done", "size": 1, "area": "y"}]
        out = dp.derive(tasks)
        self.assertEqual(out["areas"], {"x": 0.0, "y": 100.0})
        self.assertEqual(out["progress"], 50.0)

    def test_unknown_status_is_an_error(self):
        with self.assertRaises(ValueError):
            dp.derive([{"id": "a", "status": "vibes"}])


if __name__ == "__main__":
    unittest.main()
