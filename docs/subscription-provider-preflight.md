# Phase 3 — Claude Pro + Grok subscription provider preflight

## Purpose

Verify the local CLI installation boundary before attempting any coding-agent work. This phase is deliberately limited to the two accounts in the selected profile:

- Claude Pro ($20/month), accessed through the official Claude Code sign-in flow.
- Grok subscription ($30/month), accessed through the operator's supported Grok coding-agent client.

No GPT/Codex, Gemini, Qwen, local model, third-party model gateway, API-key billing, or extra subscription is enabled.

## What the preflight proves

The first implementation is a non-invasive CLI doctor. It:
- locates the configured CLI executable;
- runs only its `--version` command with a short timeout and no shell;
- records the CLI version and exit code;
- writes optional sanitized evidence outside the repository.

Defaults are `claude` for Claude Code and `agent` for the Grok CLI. Override with `--claude-command`, `--grok-command`, `CLAUDE_CODE_CLI`, or `GROK_CLI`.

Run:

```bash
python3 tools/subscription_provider_preflight.py doctor
python3 tools/subscription_provider_preflight.py doctor --provider claude --evidence ~/.local/state/ai-preflight/claude.json
python3 tools/subscription_provider_preflight.py doctor --provider grok --evidence ~/.local/state/ai-preflight/grok.json
```

## What it does not prove

A version response does not establish:
- that the CLI is signed in;
- that the signed-in identity has the expected paid plan;
- which models, subagents, parallel sessions, context windows, or usage allowance are available;
- that the account can perform a bounded coding task;
- that quota/usage telemetry is exposed.

These fields remain `unknown` until verified through documented provider-native UI/CLI behavior or a separately approved smoke test. The tool does not read credential stores, cookies, tokens, environment variables (other than PATH and explicit command overrides), API keys, or private account files.

## Account verification protocol

1. The operator signs in manually using the official provider client.
2. The operator checks the plan name and account identity in the provider's own account UI. Do not export credentials or account identifiers to this repository.
3. The operator records only a minimal local evidence result: plan label (operator-confirmed), CLI version, timestamp, available model aliases/features shown by the client, and whether a bounded smoke test was explicitly approved.
4. Claude and Grok capability claims remain separate. Do not infer Grok's supported agent CLI or subscription entitlement from a successful binary launch.
5. If either subscription cannot authenticate via a documented supported flow, mark that provider unavailable. Do not fall back to API billing.

## Runtime policy for this profile

- Claude remains the planning/advisor and final diff-review provider.
- Grok is the optional bounded implementation worker only after its native subscription sign-in and task execution are verified.
- Until both are verified, the scheduler must degrade to Claude-only supervised operation.
- Start with one implementation worker. Concurrency remains one until the actual client demonstrates reliable independent sessions and the account permits them.
- No automatic provider switching on auth, quota, or rate-limit failures.
- Unknown usage is not zero usage. Unknown entitlement is not an approval to execute.
- Merge, push, release, production, destructive operations, secrets, and policy changes remain human-gated.

## Reuse, not duplication

- Reuse PR #61's Claude Code preflight harness for a bounded Claude CLI smoke test; this document does not create a second Claude smoke runner.
- Reuse PR #50's provider adapter/usage/handoff contracts and PR #68's reconciliation map.
- This phase adds the missing dual-subscription profile boundary and Grok CLI discovery. It does not implement the AI Coding Hub runtime, scheduler, dashboard, or credential vault.
