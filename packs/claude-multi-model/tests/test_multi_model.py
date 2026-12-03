#!/usr/bin/env python3
import hashlib
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).parents[1] / "tools" / "multi_model.py"
CONFIG = {
    "version": 1,
    "routing": {"mode": "subscription-only", "apiBillingFallback": False, "fallbackOrder": ["grok-build", "cursor", "gemini", "zai", "codex", "zai-manual"], "quotaSnapshotMaxAgeMinutes": 360},
    "providers": {
        "claude": {"enabled": True, "adapter": "native"},
        "grok-build": {"enabled": False, "adapter": "grok-cli", "command": "grok", "subscriptionVerified": False, "billingMode": "legacy-other-models", "allowedBillingModes": ["legacy-other-models"], "modelAliases": {"Neon High": {"verified": True, "modelId": "gemini-4-neon"}, "Carbon High": {"verified": True, "modelId": "gemini-4-carbon", "effort": "high"}}, "capabilities": ["implementation", "review", "debugging"]},
        "gemini": {"enabled": True, "adapter": "gemini-cli", "command": "gemini", "model": "auto", "subscriptionVerified": True, "billingMode": "google-ai-pro", "allowedBillingModes": ["google-ai-pro", "google-ai-ultra"]},
        "zai-manual": {"enabled": False, "adapter": "manual-zcode-handoff"},
        "codex": {"enabled": False, "adapter": "codex-cli", "command": "codex"},
        "deepseek": {"enabled": False, "adapter": "unsupported-subscription"}
    },
    "worktrees": {"directory": ".claude/worktrees", "branchPrefix": "ai/"}
}


class MultiModelCliTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        subprocess.run(["git", "init", "-q"], cwd=self.root, check=True)
        subprocess.run(["git", "config", "user.email", "test@example.invalid"], cwd=self.root, check=True)
        subprocess.run(["git", "config", "user.name", "Test"], cwd=self.root, check=True)
        (self.root / "README.md").write_text("fixture\n")
        (self.root / ".gitignore").write_text(".claude/worktrees/\n*.secret\n")
        subprocess.run(["git", "add", "README.md", ".gitignore"], cwd=self.root, check=True)
        subprocess.run(["git", "commit", "-qm", "fixture"], cwd=self.root, check=True)
        config_dir = self.root / ".ai"
        config_dir.mkdir()
        (config_dir / "multi-model.json").write_text(json.dumps(CONFIG))
        subprocess.run(["git", "add", ".ai/multi-model.json"], cwd=self.root, check=True)
        subprocess.run(["git", "commit", "-qm", "test config"], cwd=self.root, check=True)
        self.state_temp = tempfile.TemporaryDirectory()
        self.state = Path(self.state_temp.name)
        self.home_temp = tempfile.TemporaryDirectory()
        self.home = Path(self.home_temp.name)
        self.fake_bin = self.home / "bin"
        self.fake_bin.mkdir()
        fake_gemini = self.fake_bin / "gemini"
        fake_gemini.write_text("#!/usr/bin/env python3\nimport json\nprint(json.dumps({\"response\": \"review ok\", \"stats\": {\"total_tokens\": 12}}))\n")
        fake_gemini.chmod(0o755)
        self.env = {**os.environ, "HOME": str(self.home), "XDG_STATE_HOME": str(self.state), "PATH": str(self.fake_bin) + os.pathsep + os.environ.get("PATH", "")}
        for name in ("GEMINI_API_KEY", "GOOGLE_API_KEY", "GOOGLE_APPLICATION_CREDENTIALS", "GOOGLE_GENAI_USE_VERTEXAI", "XAI_API_KEY"):
            self.env.pop(name, None)

    def tearDown(self):
        self.temp.cleanup()
        self.state_temp.cleanup()
        self.home_temp.cleanup()

    def cli(self, *args, check=True):
        return subprocess.run(
            [sys.executable, str(SCRIPT), *args],
            cwd=self.root,
            env=self.env,
            text=True,
            capture_output=True,
            check=check,
        )

    def test_worktree_create_and_clean_remove(self):
        created = self.cli("worktree", "create", "--task", "task-one")
        payload = json.loads(created.stdout)
        self.assertEqual(payload["status"], "created")
        self.assertTrue(Path(payload["worktree"]).is_dir())
        removed = self.cli("worktree", "remove", "--task", "task-one")
        self.assertEqual(json.loads(removed.stdout)["status"], "removed")

    def test_worktree_create_refuses_dirty_parent_checkout(self):
        (self.root / "README.md").write_text("uncommitted change")
        result = self.cli("worktree", "create", "--task", "dirty-parent", check=False)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("dirty checkout", result.stderr)

    def test_parallel_writer_limit_is_enforced(self):
        config_path = self.root / ".ai/multi-model.json"
        config = json.loads(config_path.read_text())
        config["routing"]["maxParallelWriters"] = 1
        config_path.write_text(json.dumps(config))
        subprocess.run(["git", "add", ".ai/multi-model.json"], cwd=self.root, check=True)
        subprocess.run(["git", "commit", "-qm", "set writer limit"], cwd=self.root, check=True)
        self.cli("worktree", "create", "--task", "writer-one")
        blocked = self.cli("worktree", "create", "--task", "writer-two", check=False)
        self.assertNotEqual(blocked.returncode, 0)
        self.assertIn("Parallel writer limit reached", blocked.stderr)
        self.cli("worktree", "remove", "--task", "writer-one")

    def test_dirty_worktree_is_not_removed(self):
        created = json.loads(self.cli("worktree", "create", "--task", "dirty-task").stdout)
        (Path(created["worktree"]) / "uncommitted.txt").write_text("keep me")
        result = self.cli("worktree", "remove", "--task", "dirty-task", check=False)
        self.assertNotEqual(result.returncode, 0)
        self.assertTrue(Path(created["worktree"]).is_dir())

    def test_ignored_worktree_data_is_not_removed(self):
        created = json.loads(self.cli("worktree", "create", "--task", "ignored-task").stdout)
        (Path(created["worktree"]) / "private.secret").write_text("preserve")
        result = self.cli("worktree", "remove", "--task", "ignored-task", check=False)
        self.assertNotEqual(result.returncode, 0)
        self.assertTrue((Path(created["worktree"]) / "private.secret").exists())

    def test_usage_ledger_stays_outside_repository_and_excludes_prompt(self):
        self.cli("quota", "record", "--provider", "gemini", "--model", "auto",
                 "--task", "task-one", "--status", "available",
                 "--remaining", "72 percent", "--source", "manual UI observation")
        report = json.loads(self.cli("quota", "report").stdout)
        self.assertEqual(report["providers"]["gemini"]["quota_snapshots"], 1)
        self.assertFalse(str(report["ledger"]).startswith(str(self.root)))
        ledger = Path(report["ledger"]).read_text()
        event = json.loads(ledger.splitlines()[0])
        self.assertFalse(event["prompt_recorded"])
        self.assertFalse(event["credentials_recorded"])

    def test_pack_configuration_is_subscription_only(self):
        pack_config = json.loads((SCRIPT.parents[1] / "config" / "multi-model.example.json").read_text())
        self.assertEqual(pack_config["routing"]["mode"], "subscription-only")
        self.assertFalse(pack_config["routing"]["apiBillingFallback"])
        self.assertFalse(pack_config["providers"]["deepseek"]["enabled"])
        self.assertFalse(pack_config["providers"]["zai-manual"]["enabled"])

    def test_gemini_headless_review_records_usage_without_prompt(self):
        created = json.loads(self.cli("worktree", "create", "--task", "review-test").stdout)
        prompt_file = self.home / "review-prompt.txt"
        prompt_file.write_text("Do not leak this prompt.")
        env = dict(self.env)
        self.cli("quota", "record", "--provider", "gemini", "--model", "auto", "--task", "review-test", "--status", "available", "--remaining", "test quota", "--source", "test fixture")
        result = subprocess.run(
            [sys.executable, str(SCRIPT), "run", "gemini", "--mode", "review",
             "--worktree", ".claude/worktrees/review-test", "--prompt-file", str(prompt_file)],
            cwd=self.root, env=env, text=True, capture_output=True, check=True
        )
        self.assertIn("review ok", result.stdout)
        report = json.loads(self.cli("quota", "report").stdout)
        self.assertEqual(report["providers"]["gemini"]["invocations"], 1)
        self.assertEqual(report["providers"]["gemini"]["reported_tokens"], 12)
        ledger = Path(report["ledger"]).read_text()
        self.assertNotIn("Do not leak this prompt.", ledger)
        self.cli("worktree", "remove", "--task", "review-test")

    def test_grok_build_carbon_high_uses_model_id_and_effort_flag(self):
        config_path = self.root / ".ai/multi-model.json"
        config = json.loads(config_path.read_text())
        config["providers"]["grok-build"].update({
            "enabled": True,
            "subscriptionVerified": True,
            "billingMode": "legacy-other-models"
        })
        config_path.write_text(json.dumps(config))
        subprocess.run(["git", "add", ".ai/multi-model.json"], cwd=self.root, check=True)
        subprocess.run(["git", "commit", "-qm", "enable Grok Build test adapter"], cwd=self.root, check=True)
        fake_grok = self.fake_bin / "grok"
        fake_grok.write_text(
            "#!/usr/bin/env python3\n"
            "import json, sys\n"
            "if len(sys.argv) > 1 and sys.argv[1] == 'models':\n"
            "    print('gemini-4-neon\\ngemini-4-carbon')\n"
            "    raise SystemExit(0)\n"
            "if '--model' not in sys.argv or sys.argv[sys.argv.index('--model') + 1] != 'gemini-4-carbon':\n"
            "    raise SystemExit(8)\n"
            "if '--sandbox' not in sys.argv or sys.argv[sys.argv.index('--sandbox') + 1] != 'read-only' or '--tools' not in sys.argv or sys.argv[sys.argv.index('--tools') + 1] != 'Read,Grep':\n"
            "    raise SystemExit(10)\n"
            "if '--effort' not in sys.argv or sys.argv[sys.argv.index('--effort') + 1] != 'high':\n"
            "    raise SystemExit(9)\n"
            "print(json.dumps({'result': 'Carbon review complete', 'usage': {'input_tokens': 11, 'output_tokens': 22}}))\n"
        )
        fake_grok.chmod(0o755)
        self.cli("quota", "record", "--provider", "grok-build", "--model", "gemini-4-carbon",
                 "--task", "grok-test", "--status", "available",
                 "--remaining", "legacy Other Models available", "--source", "test fixture")
        self.cli("worktree", "create", "--task", "grok-test")
        prompt_file = self.home / "grok-prompt.md"
        prompt_file.write_text("Review this isolated task.")
        result = self.cli("run", "grok-build", "--mode", "review",
                          "--model-alias", "Carbon High",
                          "--worktree", ".claude/worktrees/grok-test",
                          "--prompt-file", str(prompt_file))
        self.assertIn("Carbon review complete", result.stdout)
        self.cli("worktree", "remove", "--task", "grok-test")

    def test_grok_build_rejects_api_key_billing(self):
        config_path = self.root / ".ai/multi-model.json"
        config = json.loads(config_path.read_text())
        config["providers"]["grok-build"].update({
            "enabled": True,
            "subscriptionVerified": True,
            "billingMode": "legacy-other-models"
        })
        config_path.write_text(json.dumps(config))
        subprocess.run(["git", "add", ".ai/multi-model.json"], cwd=self.root, check=True)
        subprocess.run(["git", "commit", "-qm", "enable Grok Build API guard test"], cwd=self.root, check=True)
        fake_grok = self.fake_bin / "grok"
        fake_grok.write_text("#!/usr/bin/env python3\nraise SystemExit(0)\n")
        fake_grok.chmod(0o755)
        self.cli("quota", "record", "--provider", "grok-build", "--model", "gemini-4-neon",
                 "--task", "grok-api-block", "--status", "available",
                 "--remaining", "legacy Other Models available", "--source", "test fixture")
        self.env["XAI_API_KEY"] = "must-not-be-used"
        route = self.cli("route", "--task-type", "review", check=False)
        self.assertNotEqual(route.returncode, 0)
        payload = json.loads(route.stdout)
        self.assertEqual(payload["status"], "blocked")
        self.assertEqual(payload["fallback_order_checked"][0]["reason"], "non-subscription-auth-source")

    def test_zai_coding_plan_adapter_uses_plan_endpoint_and_does_not_log_key(self):
        config_path = self.root / ".ai/multi-model.json"
        config = json.loads(config_path.read_text())
        config["providers"]["zai"] = {
            "enabled": True,
            "adapter": "claude-code-zai",
            "command": "claude",
            "keyEnv": "ZAI_CODING_PLAN_API_KEY",
            "baseUrl": "https://api.z.ai/api/anthropic",
            "model": "glm-5.4[1m]",
            "subscriptionVerified": True,
            "billingMode": "coding-plan",
            "allowedBillingModes": ["coding-plan"],
            "capabilities": ["implementation", "review", "debugging"]
        }
        config_path.write_text(json.dumps(config))
        subprocess.run(["git", "add", ".ai/multi-model.json"], cwd=self.root, check=True)
        subprocess.run(["git", "commit", "-qm", "enable Z.ai test adapter"], cwd=self.root, check=True)
        fake_claude = self.fake_bin / "claude"
        fake_claude.write_text(
            "#!/usr/bin/env python3\n"
            "import json, os\n"
            "assert os.environ.get('ANTHROPIC_BASE_URL') == 'https://api.z.ai/api/anthropic'\n"
            "assert os.environ.get('ANTHROPIC_AUTH_TOKEN') == 'test-subscription-key'\n"
            "assert os.environ.get('API_TIMEOUT_MS') == '3000000'\n"
            "assert 'ANTHROPIC_API_KEY' not in os.environ\n"
            "assert 'ZAI_CODING_PLAN_API_KEY' not in os.environ\n"
            "print(json.dumps({'result': 'GLM review completed', 'usage': {'input_tokens': 5, 'output_tokens': 7}}))\n"
        )
        fake_claude.chmod(0o755)
        self.env["ZAI_CODING_PLAN_API_KEY"] = "test-subscription-key"
        self.cli("quota", "record", "--provider", "zai", "--model", "glm-5.4[1m]",
                 "--task", "zai-test", "--status", "available",
                 "--remaining", "test quota", "--source", "test fixture")
        self.cli("worktree", "create", "--task", "zai-test")
        prompt_file = self.home / "zai-prompt.md"
        prompt_file.write_text("Review this isolated task.")
        result = self.cli("run", "zai", "--mode", "review",
                          "--worktree", ".claude/worktrees/zai-test",
                          "--prompt-file", str(prompt_file))
        self.assertIn("GLM review completed", result.stdout)
        ledger = Path(json.loads(self.cli("quota", "report").stdout)["ledger"]).read_text()
        self.assertNotIn("test-subscription-key", ledger)
        self.assertNotIn("Review this isolated task.", ledger)
        self.cli("worktree", "remove", "--task", "zai-test")

    def test_failed_gemini_invocation_routes_to_manual_fallback(self):
        config_path = self.root / ".ai/multi-model.json"
        config = json.loads(config_path.read_text())
        config["providers"]["zai-manual"].update({
            "enabled": True,
            "subscriptionVerified": True,
            "billingMode": "coding-plan",
            "allowedBillingModes": ["coding-plan"],
            "capabilities": ["implementation", "review", "debugging"]
        })
        config_path.write_text(json.dumps(config))
        subprocess.run(["git", "add", ".ai/multi-model.json"], cwd=self.root, check=True)
        subprocess.run(["git", "commit", "-qm", "enable test fallback"], cwd=self.root, check=True)
        self.cli("quota", "record", "--provider", "gemini", "--model", "auto",
                 "--task", "failure-test", "--status", "available",
                 "--remaining", "test quota", "--source", "test fixture")
        self.cli("quota", "record", "--provider", "zai-manual", "--model", "GLM-5.4",
                 "--task", "failure-test", "--status", "available",
                 "--remaining", "test quota", "--source", "test fixture")
        self.cli("worktree", "create", "--task", "failure-test")
        prompt_file = self.home / "failure-prompt.md"
        prompt_file.write_text("Review this isolated task.")
        fake_gemini = self.fake_bin / "gemini"
        fake_gemini.write_text("#!/usr/bin/env python3\nimport sys\nprint('simulated provider failure')\nsys.exit(1)\n")
        fake_gemini.chmod(0o755)
        result = self.cli("run", "gemini", "--mode", "review",
                          "--worktree", ".claude/worktrees/failure-test",
                          "--prompt-file", str(prompt_file), check=False)
        self.assertEqual(result.returncode, 1)
        route = json.loads(self.cli("route", "--task-type", "review").stdout)
        self.assertEqual(route["provider"], "zai-manual")
        self.assertEqual(route["mode"], "manual-confirmation")
        self.cli("worktree", "remove", "--task", "failure-test")

    def test_interactive_implementation_requires_terminal_and_uses_guarded_wrapper(self):
        self.cli("worktree", "create", "--task", "interactive-test")
        self.cli("quota", "record", "--provider", "gemini", "--model", "auto",
                 "--task", "interactive-test", "--status", "available",
                 "--remaining", "test quota", "--source", "test fixture")
        prompt_file = self.home / "implementation-prompt.md"
        prompt_file.write_text("Implement only this bounded task.")
        result = self.cli("run", "gemini", "--mode", "implement",
                          "--worktree", ".claude/worktrees/interactive-test",
                          "--prompt-file", str(prompt_file), check=False)
        self.assertEqual(result.returncode, 3)
        self.assertIn("python3 tools/ai/multi_model.py run gemini --mode implement", result.stdout)
        self.cli("worktree", "remove", "--task", "interactive-test")

    def test_route_blocks_without_fresh_quota_then_selects_gemini(self):
        blocked = self.cli("route", "--task-type", "review", check=False)
        self.assertEqual(blocked.returncode, 2)
        self.assertEqual(json.loads(blocked.stdout)["status"], "blocked")
        self.cli("quota", "record", "--provider", "gemini", "--model", "auto",
                 "--task", "route-test", "--status", "available",
                 "--remaining", "test quota", "--source", "test fixture")
        selected = json.loads(self.cli("route", "--task-type", "review").stdout)
        self.assertEqual(selected["status"], "selected")
        self.assertEqual(selected["provider"], "gemini")
        self.assertFalse(selected["api_billing_fallback"])

    def test_route_falls_back_to_verified_manual_zcode_subscription(self):
        config_path = self.root / ".ai/multi-model.json"
        config = json.loads(config_path.read_text())
        config["providers"]["zai-manual"].update({
            "enabled": True,
            "subscriptionVerified": True,
            "billingMode": "coding-plan",
            "allowedBillingModes": ["coding-plan"],
            "capabilities": ["implementation", "review", "debugging"]
        })
        config_path.write_text(json.dumps(config))
        subprocess.run(["git", "add", ".ai/multi-model.json"], cwd=self.root, check=True)
        subprocess.run(["git", "commit", "-qm", "update test config"], cwd=self.root, check=True)
        self.cli("quota", "record", "--provider", "gemini", "--model", "auto",
                 "--task", "fallback-test", "--status", "exhausted",
                 "--remaining", "0", "--source", "test fixture")
        self.cli("quota", "record", "--provider", "zai-manual", "--model", "GLM-5.4",
                 "--task", "fallback-test", "--status", "available",
                 "--remaining", "test quota", "--source", "test fixture")
        selected = json.loads(self.cli("route", "--task-type", "implementation").stdout)
        self.assertEqual(selected["provider"], "zai-manual")
        self.assertEqual(selected["mode"], "manual-confirmation")

    def test_codex_chatgpt_plan_worker_uses_safe_sandbox_and_records_usage(self):
        config_path = self.root / ".ai/multi-model.json"
        config = json.loads(config_path.read_text())
        config["routing"]["fallbackOrder"] = ["codex", "gemini", "zai-manual"]
        config["providers"]["codex"] = {
            "enabled": True,
            "adapter": "codex-cli",
            "command": "codex",
            "model": "auto",
            "subscriptionVerified": True,
            "billingMode": "chatgpt-plan",
            "allowedBillingModes": ["chatgpt-plan"],
            "capabilities": ["implementation", "review", "debugging"]
        }
        config_path.write_text(json.dumps(config))
        subprocess.run(["git", "add", ".ai/multi-model.json"], cwd=self.root, check=True)
        subprocess.run(["git", "commit", "-qm", "update test config"], cwd=self.root, check=True)
        fake_codex = self.fake_bin / "codex"
        fake_codex.write_text(
            "#!/usr/bin/env python3\n"
            "import json, os, sys\n"
            "if sys.argv[1:] == ['login', 'status']:\n"
            "    raise SystemExit(0)\n"
            "open(os.environ['FAKE_CODEX_LOG'], 'w').write(' '.join(sys.argv[1:]))\n"
            "print(json.dumps({'type': 'turn.completed'}))\n"
        )
        fake_codex.chmod(0o755)
        self.env["FAKE_CODEX_LOG"] = str(self.home / "codex-args.log")
        self.cli("account", "attest", "--provider", "codex", "--plan-tier", "free", "--source", "chatgpt-settings-plan")
        attestation = json.loads(self.cli("account", "report", "--provider", "codex").stdout)
        self.assertEqual(attestation["plan_tier"], "free")
        self.assertTrue(attestation["entitlements"]["codex_cli"])
        self.assertFalse(attestation["entitlements"]["codex_cloud"])
        self.cli("quota", "record", "--provider", "codex", "--model", "auto",
                 "--task", "codex-test", "--status", "available",
                 "--remaining", "test quota", "--source", "test fixture")
        self.cli("worktree", "create", "--task", "codex-test")
        prompt_file = self.home / "codex-prompt.md"
        prompt_file.write_text("Implement only this bounded task.")
        result = self.cli("run", "codex", "--mode", "implement",
                          "--worktree", ".claude/worktrees/codex-test",
                          "--prompt-file", str(prompt_file))
        self.assertEqual(result.returncode, 0)
        args = (self.home / "codex-args.log").read_text()
        self.assertIn("--sandbox workspace-write", args)
        self.assertIn("--ask-for-approval on-request", args)
        report = json.loads(self.cli("quota", "report").stdout)
        self.assertEqual(report["providers"]["codex"]["invocations"], 1)
        self.cli("worktree", "remove", "--task", "codex-test")

    def test_codex_rejects_api_key_environment_override(self):
        config_path = self.root / ".ai/multi-model.json"
        config = json.loads(config_path.read_text())
        config["routing"]["fallbackOrder"] = ["codex", "gemini", "zai-manual"]
        config["providers"]["codex"] = {
            "enabled": True,
            "adapter": "codex-cli",
            "command": "codex",
            "subscriptionVerified": True,
            "billingMode": "chatgpt-plan",
            "allowedBillingModes": ["chatgpt-plan"],
            "capabilities": ["review"]
        }
        config_path.write_text(json.dumps(config))
        subprocess.run(["git", "add", ".ai/multi-model.json"], cwd=self.root, check=True)
        subprocess.run(["git", "commit", "-qm", "update test config"], cwd=self.root, check=True)
        fake_codex = self.fake_bin / "codex"
        fake_codex.write_text("#!/usr/bin/env python3\nraise SystemExit(0)\n")
        fake_codex.chmod(0o755)
        self.env["OPENAI_API_KEY"] = "must-not-be-used"
        self.cli("account", "attest", "--provider", "codex", "--plan-tier", "free", "--source", "chatgpt-settings-plan")
        self.cli("quota", "record", "--provider", "codex", "--model", "auto",
                 "--task", "codex-api-block", "--status", "available",
                 "--remaining", "test quota", "--source", "test fixture")
        result = self.cli("route", "--task-type", "review", check=False)
        self.assertNotEqual(result.returncode, 0)
        route = json.loads(result.stdout)
        self.assertEqual(route["status"], "blocked")
        self.assertEqual(route["fallback_order_checked"][0]["reason"], "non-subscription-auth-source")

    def test_codex_free_attestation_does_not_imply_login_or_quota(self):
        config_path = self.root / ".ai/multi-model.json"
        config = json.loads(config_path.read_text())
        config["routing"]["fallbackOrder"] = ["codex"]
        config["providers"]["codex"] = {
            "enabled": True, "adapter": "codex-cli", "command": "codex",
            "subscriptionVerified": False, "billingMode": "chatgpt-plan",
            "allowedBillingModes": ["chatgpt-plan"], "capabilities": ["review"]
        }
        config_path.write_text(json.dumps(config))
        subprocess.run(["git", "add", ".ai/multi-model.json"], cwd=self.root, check=True)
        subprocess.run(["git", "commit", "-qm", "update test config"], cwd=self.root, check=True)
        self.cli("account", "attest", "--provider", "codex", "--plan-tier", "free", "--source", "chatgpt-settings-plan")
        doctor = json.loads(self.cli("doctor").stdout)
        codex = next(item for item in doctor["providers"] if item["provider"] == "codex")
        self.assertEqual(codex["account"]["plan_tier"], "free")
        self.assertTrue(codex["account"]["entitlements"]["codex_cli"])
        self.assertFalse(codex["account"]["entitlements"]["codex_cloud"])
        self.assertEqual(codex["subscription_entitlement"], "unverified")
        ledger_report = json.loads(self.cli("quota", "report").stdout)
        self.assertEqual(ledger_report["providers"]["codex"]["account_attestations"], 1)
        route = self.cli("route", "--task-type", "review", check=False)
        self.assertEqual(route.returncode, 2)
        self.assertEqual(json.loads(route.stdout)["fallback_order_checked"][0]["reason"], "unverified-subscription")

    def test_codex_route_requires_plan_attestation_before_dispatch(self):
        config_path = self.root / ".ai/multi-model.json"
        config = json.loads(config_path.read_text())
        config["routing"]["fallbackOrder"] = ["codex"]
        config["providers"]["codex"] = {
            "enabled": True, "adapter": "codex-cli", "command": "codex",
            "subscriptionVerified": True, "billingMode": "chatgpt-plan",
            "allowedBillingModes": ["chatgpt-plan"], "capabilities": ["review"]
        }
        config_path.write_text(json.dumps(config))
        subprocess.run(["git", "add", ".ai/multi-model.json"], cwd=self.root, check=True)
        subprocess.run(["git", "commit", "-qm", "update test config"], cwd=self.root, check=True)
        self.cli("quota", "record", "--provider", "codex", "--model", "auto",
                 "--task", "unknown-plan", "--status", "available",
                 "--remaining", "test fixture", "--source", "test fixture")
        route = self.cli("route", "--task-type", "review", check=False)
        self.assertEqual(route.returncode, 2)
        self.assertEqual(json.loads(route.stdout)["fallback_order_checked"][0]["reason"], "plan-tier-unknown-or-stale")

    def test_codex_plan_attestation_expires_after_30_days(self):
        self.cli("account", "attest", "--provider", "codex", "--plan-tier", "free", "--source", "chatgpt-settings-plan")
        repo_key = hashlib.sha256(str(self.root.resolve()).encode("utf-8")).hexdigest()[:16]
        ledger = self.state / "ai-multi-model" / repo_key / "usage.jsonl"
        event = json.loads(ledger.read_text().splitlines()[0])
        event["timestamp"] = "2000-01-01T00:00:00+00:00"
        ledger.write_text(json.dumps(event) + "\n")
        report = json.loads(self.cli("account", "report", "--provider", "codex").stdout)
        self.assertFalse(report["fresh"])
        self.assertIsNone(report["entitlements"])

    def test_cursor_browser_subscription_worker_uses_read_only_ask_mode(self):
        config_path = self.root / ".ai/multi-model.json"
        config = json.loads(config_path.read_text())
        config["routing"]["fallbackOrder"] = ["cursor", "gemini", "zai-manual"]
        config["providers"]["cursor"] = {
            "enabled": True,
            "adapter": "cursor-cli",
            "command": "cursor-agent",
            "model": "auto",
            "subscriptionVerified": True,
            "billingMode": "legacy-other-models",
            "allowedBillingModes": ["legacy-other-models"],
            "capabilities": ["implementation", "review", "debugging"]
        }
        config_path.write_text(json.dumps(config))
        subprocess.run(["git", "add", ".ai/multi-model.json"], cwd=self.root, check=True)
        subprocess.run(["git", "commit", "-qm", "update test config"], cwd=self.root, check=True)
        fake_cursor = self.fake_bin / "cursor-agent"
        fake_cursor.write_text(
            "#!/usr/bin/env python3\n"
            "import os, sys\n"
            "if sys.argv[1:] == ['status']:\n"
            "    raise SystemExit(0)\n"
            "open(os.environ['FAKE_CURSOR_LOG'], 'w').write(' '.join(sys.argv[1:]))\n"
            "print('review ok')\n"
        )
        fake_cursor.chmod(0o755)
        self.env["FAKE_CURSOR_LOG"] = str(self.home / "cursor-args.log")
        self.cli("quota", "record", "--provider", "cursor", "--model", "auto",
                 "--task", "cursor-test", "--status", "available",
                 "--remaining", "test quota", "--source", "test fixture")
        self.cli("worktree", "create", "--task", "cursor-test")
        prompt_file = self.home / "cursor-prompt.md"
        prompt_file.write_text("Review this isolated task.")
        result = self.cli("run", "cursor", "--mode", "review",
                          "--worktree", ".claude/worktrees/cursor-test",
                          "--prompt-file", str(prompt_file))
        self.assertEqual(result.returncode, 0)
        args = (self.home / "cursor-args.log").read_text()
        self.assertIn("-p", args)
        self.assertIn("--mode ask", args)
        self.assertIn("--output-format text", args)
        self.cli("worktree", "remove", "--task", "cursor-test")

    def test_cursor_carbon_high_alias_requires_manual_effort_selection(self):
        config_path = self.root / ".ai/multi-model.json"
        config = json.loads(config_path.read_text())
        config["routing"]["fallbackOrder"] = ["cursor", "gemini", "zai-manual"]
        config["providers"]["cursor"] = {
            "enabled": True,
            "adapter": "cursor-cli",
            "command": "cursor-agent",
            "model": "auto",
            "subscriptionVerified": True,
            "billingMode": "legacy-other-models",
            "allowedBillingModes": ["legacy-other-models"],
            "capabilities": ["implementation", "review", "debugging"],
            "modelAliases": {
                "Carbon High": {
                    "verified": True,
                    "modelId": "gemini-4-carbon",
                    "requestedEffort": "high",
                    "effortAppliedByCli": False,
                    "requiresUiSelection": True
                }
            }
        }
        config_path.write_text(json.dumps(config))
        subprocess.run(["git", "add", ".ai/multi-model.json"], cwd=self.root, check=True)
        subprocess.run(["git", "commit", "-qm", "update test config"], cwd=self.root, check=True)
        fake_cursor = self.fake_bin / "cursor-agent"
        fake_cursor.write_text("#!/usr/bin/env python3\nraise SystemExit(0)\n")
        fake_cursor.chmod(0o755)
        self.cli("quota", "record", "--provider", "cursor", "--model", "gemini-4-carbon",
                 "--task", "carbon-test", "--status", "available",
                 "--remaining", "test quota", "--source", "test fixture")
        self.cli("worktree", "create", "--task", "carbon-test")
        prompt_file = self.home / "carbon-prompt.md"
        prompt_file.write_text("Implement this task with high effort.")
        result = self.cli("run", "cursor", "--mode", "implement",
                          "--model-alias", "Carbon High",
                          "--worktree", ".claude/worktrees/carbon-test",
                          "--prompt-file", str(prompt_file), check=False)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("UI-only effort setting", result.stderr)
        self.cli("worktree", "remove", "--task", "carbon-test")

    def test_second_worker_cannot_enter_an_already_locked_worktree(self):
        config_path = self.root / ".ai/multi-model.json"
        config = json.loads(config_path.read_text())
        config["routing"]["fallbackOrder"] = ["codex", "gemini", "zai-manual"]
        config["providers"]["codex"] = {
            "enabled": True,
            "adapter": "codex-cli",
            "command": "codex",
            "model": "auto",
            "subscriptionVerified": True,
            "billingMode": "chatgpt-plan",
            "allowedBillingModes": ["chatgpt-plan"],
            "capabilities": ["implementation", "review", "debugging"]
        }
        config_path.write_text(json.dumps(config))
        subprocess.run(["git", "add", ".ai/multi-model.json"], cwd=self.root, check=True)
        subprocess.run(["git", "commit", "-qm", "update test config"], cwd=self.root, check=True)
        fake_codex = self.fake_bin / "codex"
        fake_codex.write_text("#!/usr/bin/env python3\nraise SystemExit(0)\n")
        fake_codex.chmod(0o755)
        self.cli("account", "attest", "--provider", "codex", "--plan-tier", "free", "--source", "chatgpt-settings-plan")
        self.cli("quota", "record", "--provider", "codex", "--model", "auto",
                 "--task", "locked-task", "--status", "available",
                 "--remaining", "test quota", "--source", "test fixture")
        self.cli("worktree", "create", "--task", "locked-task")
        worktree = (self.root / ".claude/worktrees/locked-task").resolve()
        repo_key = hashlib.sha256(str(self.root.resolve()).encode("utf-8")).hexdigest()[:16]
        worktree_key = hashlib.sha256(str(worktree).encode("utf-8")).hexdigest()[:20]
        lock_dir = self.state / "ai-multi-model" / repo_key / "worktree-locks"
        lock_dir.mkdir(parents=True, exist_ok=True)
        lock = lock_dir / (worktree_key + ".lock")
        lock.write_text("pid=999999\n")
        remove = self.cli("worktree", "remove", "--task", "locked-task", check=False)
        self.assertNotEqual(remove.returncode, 0)
        self.assertIn("active worker lock", remove.stderr)
        prompt_file = self.home / "locked-prompt.md"
        prompt_file.write_text("Review this task.")
        result = self.cli("run", "codex", "--mode", "review",
                          "--worktree", ".claude/worktrees/locked-task",
                          "--prompt-file", str(prompt_file), check=False)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("active worker lock", result.stderr)
        lock.unlink()
        self.cli("worktree", "remove", "--task", "locked-task")

    def test_doctor_does_not_claim_authentication(self):
        result = json.loads(self.cli("doctor").stdout)
        gemini = next(item for item in result["providers"] if item["provider"] == "gemini")
        self.assertEqual(gemini["authentication"], "unknown-not-inspected")
        self.assertEqual(gemini["subscription_entitlement"], "verified-by-user")


if __name__ == "__main__":
    unittest.main()
