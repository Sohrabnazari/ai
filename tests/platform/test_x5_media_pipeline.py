#!/usr/bin/env python3
"""Offline tests for X5 media pipeline adapter contracts. Synthetic data only; no tool is ever executed."""
import copy
import hashlib
import importlib.util
import json
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[2]
FIX = ROOT / "tests/platform/fixtures"


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


mp = load("media_pipeline", ROOT / "tools/media_pipeline.py")
career = load("career_validate", ROOT / "tests/career/validate.py")
SCHEMA = json.loads((ROOT / "schemas/media-pipeline.schema.json").read_text())


def fx(name):
    return json.loads((FIX / name).read_text())


def tool_bytes(name, version):
    return f"synthetic-tool:{name}:{version}".encode()


def sha(b):
    return hashlib.sha256(b).hexdigest()


def schema_ok(value, defname):
    try:
        career.validate(value, SCHEMA["$defs"][defname], defname)
    except SystemExit as e:
        return str(e)
    return None


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        (self.root / "bin").mkdir()
        self.manifest = fx("x5-tool-manifest.json")
        self.pipeline = fx("x5-pipeline.json")
        for t in self.manifest["tools"]:
            (self.root / t["binary_ref"]).write_bytes(tool_bytes(t["name"], t["version"]))
        self.report = mp.discover_tools(self.manifest, self.root)
        self.plan = mp.plan_pipeline(self.pipeline, self.manifest, self.report)

    def vp(self, plan):
        return mp.verify_plan(plan, self.pipeline, self.manifest, self.report)

    def vso(self, outputs):
        return mp.verify_step_outputs(self.plan, outputs, self.pipeline, self.manifest, self.report)


class TestDiscovery(Base):
    def test_present_and_schema(self):
        self.assertEqual(self.report["present"], ["synth-compose", "synth-encode"])
        self.assertEqual(self.report["missing"], [])
        self.assertFalse(self.report["executed"] or self.report["downloaded"])
        for v, d in ((self.manifest, "manifest"), (self.pipeline, "pipeline"), (self.report, "discovery"),
                     (self.plan, "plan")):
            self.assertIsNone(schema_ok(v, d), d)

    def test_missing_tool_reported(self):
        (self.root / "bin/synth-encode").unlink()
        r = mp.discover_tools(self.manifest, self.root)
        self.assertEqual(r["missing"], ["synth-encode"])
        self.assertEqual(r["tools"][1]["status"], "missing")

    def test_hash_mismatch_on_present_tool(self):
        (self.root / "bin/synth-encode").write_bytes(b"tampered")
        r = mp.discover_tools(self.manifest, self.root)
        self.assertEqual(r["tools"][1]["status"], "hash_mismatch")
        self.assertEqual(r["tools"][1]["observed_sha256"], sha(b"tampered"))
        with self.assertRaisesRegex(mp.PipelineError, "hash_mismatch"):
            mp.plan_pipeline(self.pipeline, self.manifest, r)

    def test_missing_tool_refuses_plan(self):
        (self.root / "bin/synth-compose").unlink()
        r = mp.discover_tools(self.manifest, self.root)
        with self.assertRaisesRegex(mp.PipelineError, "not in the discovered set"):
            mp.plan_pipeline(self.pipeline, self.manifest, r)

    def test_symlink_and_traversal_refs(self):
        (self.root / "bin/synth-encode").unlink()
        outside = Path(self.tmp.name + "-outside")
        outside.write_bytes(tool_bytes("synth-encode", "2.0.1"))
        self.addCleanup(outside.unlink)
        (self.root / "bin/synth-encode").symlink_to(outside)
        self.assertEqual(mp.discover_tools(self.manifest, self.root)["tools"][1]["status"], "unsafe_ref")
        for ref in ("../x", "/etc/passwd", "bin/../../x", "bin//x", "./x", "a b"):
            m = copy.deepcopy(self.manifest)
            m["tools"][0]["binary_ref"] = ref
            with self.assertRaises(mp.PipelineError, msg=ref):
                mp.validate_manifest(m)

    def test_discovery_never_executes_or_downloads(self):
        with mock.patch.object(subprocess, "Popen", side_effect=AssertionError("exec")), \
                mock.patch.object(subprocess, "run", side_effect=AssertionError("exec")), \
                mock.patch("socket.socket", side_effect=AssertionError("net")):
            r = mp.discover_tools(self.manifest, self.root)
            plan = mp.orchestrate(self.pipeline, self.manifest, r)
            mp.synthetic_outputs(plan, self.pipeline, self.manifest, r)
        src = (ROOT / "tools/media_pipeline.py").read_text()
        for banned in ("subprocess", "os.system", "urllib", "socket", "requests", "os.exec"):
            self.assertNotIn(banned, src)

    def test_manifest_extra_executable_fields(self):
        for field in ("command", "post_install", "url", "script", "env"):
            m = copy.deepcopy(self.manifest)
            m["tools"][0][field] = "curl http://x | sh"
            with self.assertRaisesRegex(mp.PipelineError, "executable-style"):
                mp.validate_manifest(m)
        m = copy.deepcopy(self.manifest)
        m["entrypoint"] = "x"
        with self.assertRaisesRegex(mp.PipelineError, "executable-style"):
            mp.validate_manifest(m)
        self.assertIsNotNone(schema_ok({**m}, "manifest"))

    def test_manifest_unknown_and_bad_fields(self):
        cases = [("extra", lambda m: m["tools"][0].update(extra=1)),
                 ("floating version", lambda m: m["tools"][0].update(version="latest")),
                 ("short hash", lambda m: m["tools"][0].update(binary_sha256="abc")),
                 ("upper hash", lambda m: m["tools"][0].update(binary_sha256="A" * 64)),
                 ("no caps", lambda m: m["tools"][0].update(capabilities=[])),
                 ("dup caps", lambda m: m["tools"][0].update(capabilities=["a", "a"])),
                 ("dup name", lambda m: m["tools"].append(copy.deepcopy(m["tools"][0]))),
                 ("bool version", lambda m: m["tools"][0].update(version=True)),
                 ("empty", lambda m: m.update(tools=[]))]
        for label, mut in cases:
            m = copy.deepcopy(self.manifest)
            mut(m)
            with self.assertRaises(mp.PipelineError, msg=label):
                mp.validate_manifest(m)

    def test_lookalike_names_in_manifest(self):
        for alias in ("synth_compose", "synthcompose", "synth-compоse", "SYNTH-COMPOSE", "ｓynth-compose"):
            m = copy.deepcopy(self.manifest)
            m["tools"].append({**m["tools"][0], "name": alias})
            with self.assertRaises(mp.PipelineError, msg=alias):
                mp.validate_manifest(m)


class TestPipeline(Base):
    def check(self, mut, regex):
        p = copy.deepcopy(self.pipeline)
        mut(p)
        with self.assertRaisesRegex(mp.PipelineError, regex):
            mp.validate_pipeline(p, self.manifest)

    def test_valid_order(self):
        self.assertEqual(mp.validate_pipeline(self.pipeline, self.manifest), ["compose", "encode", "probe", "finalize"])

    def test_cyclic_dag(self):
        self.check(lambda p: p["steps"][0].update(depends_on=["finalize"],
                                                    args=["--in", "{input:finalize}"]), "cycle")
        self.check(lambda p: p["steps"][1].update(depends_on=["encode"], args=[]), "itself")
        # two-step cycle
        def two(p):
            p["steps"][1]["depends_on"] = ["compose", "probe"]
            p["steps"][2]["depends_on"] = ["encode"]
            p["steps"][2]["args"] = []
        self.check(two, "cycle")

    def test_undeclared_tool(self):
        self.check(lambda p: p["steps"][0].update(tool="synth-publish"), "not declared")

    def test_case_and_lookalike_tool_names(self):
        for alias in ("Synth-Encode", "synth_encode", "synthencode", "synth-encоde", "synth-encode ", "ｓynth-encode"):
            self.check(lambda p, a=alias: p["steps"][1].update(tool=a), "not declared")
        p = copy.deepcopy(self.pipeline)
        p["steps"][1]["tool"] = "Synth-Encode"
        with self.assertRaisesRegex(mp.PipelineError, "lookalike of 'synth-encode'"):
            mp.validate_pipeline(p, self.manifest)

    def test_capability_not_declared(self):
        self.check(lambda p: p["steps"][0].update(capability="encode"), "does not declare capability")
        self.check(lambda p: p["steps"][0].update(capability="Compose"), "malformed")

    def test_unknown_dep_duplicate_and_tokens(self):
        self.check(lambda p: p["steps"][1].update(depends_on=["ghost"]), "unknown step")
        self.check(lambda p: p["steps"].append(copy.deepcopy(p["steps"][0])), "duplicate step_id")
        self.check(lambda p: p["steps"][1].update(args=["{input:probe}"]), "not {output}")
        self.check(lambda p: p["steps"][1].update(args=["{env:HOME}"]), "not {output}")
        self.check(lambda p: p["steps"][1].update(args=["a{b"]), "unbalanced")
        self.check(lambda p: p["steps"][1].update(args=["a\nb"]), "single-line")
        self.check(lambda p: p["steps"][1].update(args=[1]), "single-line")

    def test_unknown_fields_and_delivery_claims(self):
        self.check(lambda p: p.update(extra=1), "unknown field")
        self.check(lambda p: p["steps"][0].update(shell=True), "executable-style")
        self.check(lambda p: p["steps"][0].update(cmd="rm -rf /"), "executable-style")
        self.check(lambda p: p["steps"][0].update(status="done"), "unknown field")

    def test_step_claiming_delivered_or_published(self):
        for field, val in (("delivered", True), ("published", True), ("publication", "published"),
                           ("delivery_state", "delivered"), ("approved", True)):
            self.check(lambda p, f=field, v=val: p["steps"][0].update({f: v}), "delivery-style")
        self.check(lambda p: p.update(delivered=True), "delivery-style")


class TestPlan(Base):
    def test_exact_argv_as_data_and_deterministic(self):
        s = {x["step_id"]: x for x in self.plan["steps"]}
        self.assertEqual(s["compose"]["argv"], ["bin/synth-compose", "--scene", "scene-a", "--out",
                                                "work/smoke-pipeline/compose/scene.bin"])
        self.assertEqual(s["finalize"]["argv"][1:3], ["--video", "work/smoke-pipeline/encode/video.bin"])
        self.assertFalse(self.plan["executed"])
        self.assertEqual(self.plan["mode"], "dry-run")
        self.assertEqual(self.plan, mp.plan_pipeline(self.pipeline, self.manifest, self.report))
        self.assertEqual(self.vp(self.plan), [])

    def test_execute_refused(self):
        for flag in (True, 1, "yes"):
            with self.assertRaisesRegex(mp.PipelineError, "not part of the offline contract"):
                mp.orchestrate(self.pipeline, self.manifest, self.report, execute=flag)

    def test_step_version_or_hash_mismatch(self):
        p = copy.deepcopy(self.pipeline)
        p["steps"][1]["tool_version"] = "2.0.2"
        with self.assertRaisesRegex(mp.PipelineError, "does not match manifest"):
            mp.plan_pipeline(p, self.manifest, self.report)
        p = copy.deepcopy(self.pipeline)
        p["steps"][3]["tool_sha256"] = "0" * 64
        with self.assertRaisesRegex(mp.PipelineError, "tool_sha256 does not match"):
            mp.plan_pipeline(p, self.manifest, self.report)

    def test_forged_discovery_reports_refused(self):
        (self.root / "bin/synth-encode").write_bytes(b"tampered")
        honest = mp.discover_tools(self.manifest, self.root)
        forged = copy.deepcopy(honest)
        forged["tools"][1]["status"] = "present"
        with self.assertRaisesRegex(mp.PipelineError, "claims present with a different hash"):
            mp.plan_pipeline(self.pipeline, self.manifest, forged)
        forged["tools"][1]["observed_sha256"] = self.manifest["tools"][1]["binary_sha256"]
        # now a lie about content: report says present with the right hash; the tool-level lie is the caller's
        # responsibility, but the report must still bind to this manifest
        other = copy.deepcopy(self.manifest)
        other["tools"][1]["version"] = "2.0.2"
        with self.assertRaisesRegex(mp.PipelineError, "not for this manifest"):
            mp.plan_pipeline(self.pipeline, other, self.report)
        extra = copy.deepcopy(self.report)
        extra["executed"] = True
        with self.assertRaisesRegex(mp.PipelineError, "executed=false"):
            mp.plan_pipeline(self.pipeline, self.manifest, extra)
        extra = copy.deepcopy(self.report)
        extra["tools"].append({**extra["tools"][0], "name": "rogue"})
        with self.assertRaisesRegex(mp.PipelineError, "lists tools"):
            mp.plan_pipeline(self.pipeline, self.manifest, extra)

    def test_altered_plan_detected(self):
        p = copy.deepcopy(self.plan)
        p["steps"][0]["argv"][0] = "bin/evil"
        self.assertTrue(any("plan_sha256" in x for x in self.vp(p)))
        p = copy.deepcopy(self.plan)
        p["executed"] = True
        self.assertTrue(self.vp(p))
        with self.assertRaises(mp.PipelineError):
            mp.synthetic_outputs(p, self.pipeline, self.manifest, self.report)


class TestOutputs(Base):
    def setUp(self):
        super().setUp()
        self.outs = mp.synthetic_outputs(self.plan, self.pipeline, self.manifest, self.report)

    def test_valid_outputs_and_schema(self):
        self.assertEqual(self.vso(self.outs), [])
        for data, m in self.outs.values():
            self.assertIsNone(schema_ok(m, "output"))
            self.assertEqual(m["sha256"], sha(data))
            self.assertEqual(m["publication"], "not_published")
        self.assertEqual([e["step_id"] for e in self.outs["finalize"][1]["provenance"]],
                         ["compose", "encode", "probe", "finalize"])
        self.assertEqual(self.outs, mp.synthetic_outputs(self.plan, self.pipeline, self.manifest, self.report))

    def test_altered_hash_in_manifest(self):
        o = copy.deepcopy(self.outs)
        o["encode"][1]["sha256"] = "f" * 64
        self.assertTrue(any("sha256/size" in p for p in self.vso(o)))

    def test_altered_bytes(self):
        o = copy.deepcopy(self.outs)
        o["compose"] = (b"x" * 64, o["compose"][1])
        self.assertTrue(any("compose: output sha256" in p for p in self.vso(o)))

    def test_altered_provenance_entry_and_rehashed_forgery(self):
        o = copy.deepcopy(self.outs)
        o["finalize"][1]["provenance"][0]["tool_version"] = "9.9.9"
        self.assertTrue(any("hash altered" in p for p in self.vso(o)))
        # attacker recomputes entry hash after editing: still disagrees with the plan
        o = copy.deepcopy(self.outs)
        e = o["finalize"][1]["provenance"][0]
        e["tool_sha256"] = "1" * 64
        e["entry_sha256"] = mp._entry_hash(e)
        self.assertTrue(any("disagrees with the plan" in p or "parents" in p for p in self.vso(o)))

    def test_truncated_or_reordered_chain(self):
        o = copy.deepcopy(self.outs)
        o["finalize"][1]["provenance"].pop(0)
        self.assertTrue(self.vso(o))
        o = copy.deepcopy(self.outs)
        o["finalize"][1]["provenance"].reverse()
        self.assertTrue(self.vso(o))

    def test_output_from_other_plan(self):
        other = copy.deepcopy(self.pipeline)
        other["steps"][0]["args"] = ["--scene", "scene-b", "--out", "{output}"]
        plan2 = mp.plan_pipeline(other, self.manifest, self.report)
        self.assertTrue(any("not bound to this plan" in p for p in mp.verify_step_outputs(plan2, self.outs, other, self.manifest, self.report)))

    def test_missing_and_extra_outputs(self):
        o = dict(self.outs)
        del o["probe"]
        self.assertTrue(self.vso(o))
        o = dict(self.outs)
        o["rogue"] = o["probe"]
        self.assertTrue(self.vso(o))

    def test_output_claiming_delivered_or_published(self):
        for val in ("published", "delivered", "approved"):
            o = copy.deepcopy(self.outs)
            o["finalize"][1]["publication"] = val
            probs = self.vso(o)
            self.assertTrue(any("cannot be published or delivered" in p for p in probs), val)
            self.assertIsNotNone(schema_ok(o["finalize"][1], "output"))
        o = copy.deepcopy(self.outs)
        o["finalize"][1]["delivered"] = True
        self.assertTrue(any("delivery-style" in p for p in self.vso(o)))
        o = copy.deepcopy(self.outs)
        o["finalize"][1]["synthetic"] = False
        self.assertTrue(self.vso(o))

    def test_unknown_output_fields(self):
        o = copy.deepcopy(self.outs)
        o["compose"][1]["note"] = "x"
        self.assertTrue(any("unknown field" in p for p in self.vso(o)))
        o = copy.deepcopy(self.outs)
        o["compose"][1]["provenance"][0]["extra"] = 1
        self.assertTrue(self.vso(o))

    def test_malformed_never_raises(self):
        for bad in (None, "x", 1, [], {"compose": None}, {"compose": (b"", {})}):
            try:
                self.vso(bad if isinstance(bad, dict) else {})
            except Exception as e:  # pragma: no cover
                self.fail(repr(e))


class TestReviewFixes(Base):
    def setUp(self):
        super().setUp()
        self.outs = mp.synthetic_outputs(self.plan, self.pipeline, self.manifest, self.report)

    def vp(self, plan):
        return mp.verify_plan(plan, self.pipeline, self.manifest, self.report)

    # 1
    def test_malformed_output_records_are_problems(self):
        d, m = self.outs["encode"]
        for rec in ([d, m], (d, m, 1), (d,), None, "x", 5, (m, d), (d, None), (d, [])):
            o = dict(self.outs)
            o["encode"] = rec
            self.assertTrue(any("encode" in p for p in self.vso(o)), repr(type(rec)))

    # 2
    def test_verify_plan_rederives_from_inputs(self):
        self.assertEqual(self.vp(self.plan), [])
        p = copy.deepcopy(self.plan)
        p["steps"][0]["argv"][0] = "bin/evil"
        body = {k: v for k, v in p.items() if k != "plan_sha256"}
        p["plan_sha256"] = mp.sha256_bytes(mp.canonical(body))  # attacker re-hashes
        self.assertTrue(any("does not match" in x for x in self.vp(p)))
        p = copy.deepcopy(self.plan)
        p["steps"].reverse()
        self.assertTrue(self.vp(p))
        with self.assertRaises(TypeError):
            mp.verify_plan(self.plan)

    # 3
    def test_entry_points_raise_pipeline_error(self):
        for root in (None, 5, "a\x00b", b"x"):
            with self.assertRaises(mp.PipelineError, msg=repr(root)):
                mp.discover_tools(self.manifest, root)
        with mock.patch.object(Path, "open", side_effect=PermissionError("denied")):
            r = mp.discover_tools(self.manifest, self.root)
        self.assertEqual({t["status"] for t in r["tools"]}, {"unreadable"})
        self.assertIsNone(schema_ok(r, "discovery"))
        for mut in (lambda r: r.update(tools=5), lambda r: r["tools"].__setitem__(0, 5),
                    lambda r: r["tools"][0].update(name=["x"]), lambda r: r.update(tools=[{}]),
                    lambda r: r.update(present=5)):
            bad = copy.deepcopy(self.report)
            mut(bad)
            with self.assertRaises(mp.PipelineError):
                mp.plan_pipeline(self.pipeline, self.manifest, bad)
        for bad in (None, 5, "x", [], {}):
            with self.assertRaises(mp.PipelineError):
                mp.plan_pipeline(bad, self.manifest, self.report)
            with self.assertRaises(mp.PipelineError):
                mp.plan_pipeline(self.pipeline, bad, self.report)
            with self.assertRaises(mp.PipelineError):
                mp.plan_pipeline(self.pipeline, self.manifest, bad)

    def test_verify_never_raises_on_malformed(self):
        for steps in (5, [1], [{}], None, "x"):
            p = copy.deepcopy(self.plan)
            p["steps"] = steps
            self.assertTrue(self.vp(p))
            self.assertTrue(mp.verify_step_outputs(p, self.outs, self.pipeline, self.manifest, self.report))
        for bad in (None, 5, "x", []):
            self.assertTrue(mp.verify_step_outputs(self.plan, bad, self.pipeline, self.manifest, self.report))
            self.assertTrue(self.vp(bad))
            self.assertTrue(mp.verify_step_outputs(bad, self.outs, self.pipeline, self.manifest, self.report))
        for field, val in (("step_id", ["x"]), ("step_id", 5), ("parent_entries", 5), ("parent_entries", [[1]]),
                           ("input_sha256", "x"), ("input_sha256", [5]), ("tool", None)):
            o = copy.deepcopy(self.outs)
            o["finalize"][1]["provenance"][-1][field] = val
            self.assertTrue(mp.verify_step_outputs(self.plan, o, self.pipeline, self.manifest, self.report), field)

    # 4
    def test_literal_args_constrained(self):
        good = ["--scene", "scene-a", "--n=3", "plain.txt", "a/b"]
        p = copy.deepcopy(self.pipeline)
        p["steps"][0]["args"] = good + ["{output}"]
        mp.validate_pipeline(p, self.manifest)
        bad = ["/etc/passwd", "../x", "a/../b", "--out=/etc/x", "--o=../x", "http://x/y", "file:///x", "a;b", "a|b",
               "a&b", "$HOME", "`id`", "a>b", "a<b", "-rf", "-", "--", "--Bad", "--a b", "", "~/x", "a\\b"]
        for a in bad:
            p = copy.deepcopy(self.pipeline)
            p["steps"][0]["args"] = [a]
            with self.assertRaises(mp.PipelineError, msg=a):
                mp.validate_pipeline(p, self.manifest)

    # 5
    def test_discovery_report_consistency(self):
        for mut, rx in ((lambda r: r["present"].pop(), "present"),
                        (lambda r: r["missing"].append("synth-encode"), "missing"),
                        (lambda r: r.update(live_evidence="live evidence collected"), "live_evidence"),
                        (lambda r: r["tools"][0].update(status="ok"), "status"),
                        (lambda r: r["tools"][0].update(observed_sha256="x"), "observed"),
                        (lambda r: r["tools"][0].update(status="missing"), "missing|present")):
            bad = copy.deepcopy(self.report)
            mut(bad)
            with self.assertRaisesRegex(mp.PipelineError, rx):
                mp.plan_pipeline(self.pipeline, self.manifest, bad)

    # 6
    def test_version_strictness(self):
        for v in ("01.0.0", "1.00.0", "1.0.00", "١.0.0", "1.0.0\n", "1.0", "1.0.0-rc1", " 1.0.0"):
            m = copy.deepcopy(self.manifest)
            m["tools"][0]["version"] = v
            with self.assertRaises(mp.PipelineError, msg=repr(v)):
                mp.validate_manifest(m)
        m = copy.deepcopy(self.manifest)
        m["tools"][0]["version"] = "0.10.200"
        mp.validate_manifest(m)

    # 7
    def test_duplicate_provenance_entries_refused(self):
        o = copy.deepcopy(self.outs)
        prov = o["finalize"][1]["provenance"]
        prov.insert(1, copy.deepcopy(prov[0]))
        self.assertTrue(any("duplicate" in p for p in self.vso(o)))
        o = copy.deepcopy(self.outs)
        prov = o["finalize"][1]["provenance"]
        prov.insert(0, copy.deepcopy(prov[0]))
        self.assertTrue(self.vso(o))

    # 8
    def test_binary_ref_unique(self):
        m = copy.deepcopy(self.manifest)
        m["tools"][1]["binary_ref"] = m["tools"][0]["binary_ref"]
        with self.assertRaisesRegex(mp.PipelineError, "binary_ref"):
            mp.validate_manifest(m)

    # 9
    def test_provenance_inputs_match_dependency_outputs(self):
        o = copy.deepcopy(self.outs)
        e = o["finalize"][1]["provenance"][-1]
        e["input_sha256"] = sorted(["1" * 64, "2" * 64])
        e["entry_sha256"] = mp._entry_hash(e)
        self.assertTrue(any("input" in p for p in self.vso(o)))
        o = copy.deepcopy(self.outs)
        e = o["encode"][1]["provenance"][0]  # compose entry claims a different output hash
        e["output_sha256"] = "3" * 64
        e["entry_sha256"] = mp._entry_hash(e)
        self.assertTrue(self.vso(o))


class TestLowFixes(Base):
    def test_output_schema_version_pinned(self):
        outs = mp.synthetic_outputs(self.plan, self.pipeline, self.manifest, self.report)
        for v in ("9.9.9", "", None, 1):
            o = copy.deepcopy(outs)
            o["compose"][1]["schema_version"] = v
            self.assertTrue(any("schema_version" in p for p in self.vso(o)), repr(v))

    def test_literal_args_ascii_printable_only(self):
        for a in ("a\x01b", "a\x7fb", "café", "اب", "a​b", "a\x1bb", "a\x0bb", "a b"):
            p = copy.deepcopy(self.pipeline)
            p["steps"][0]["args"] = [a]
            with self.assertRaises(mp.PipelineError, msg=repr(a)):
                mp.validate_pipeline(p, self.manifest)


class TestScope(unittest.TestCase):
    def test_fixtures_are_synthetic_and_no_floating_state(self):
        text = (FIX / "x5-tool-manifest.json").read_text() + (FIX / "x5-pipeline.json").read_text()
        for banned in ("http://", "https://", "openmontage", "hyperframes"):
            self.assertNotIn(banned, text.lower())

    def test_doc_states_gaps(self):
        doc = (ROOT / "docs/media-pipeline-adapter-offline-contracts.md").read_text().lower()
        for phrase in ("not delivered", "x6", "no tool execution", "live evidence not collected"):
            self.assertIn(phrase, doc)


if __name__ == "__main__":
    unittest.main()
