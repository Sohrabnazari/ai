# Offline-first operation and entitlement-aware capabilities

Status: contract and local-readiness tooling. This is not an offline LLM runtime or a production scheduler.

## Operating modes

- **offline_preferred** (default): continue local repository work; remote operations require connectivity.
- **offline_only**: reject operations that need network access.
- **online**: allow network-required operations, still subject to provider authentication, approvals, and account limits.

The offline boundary is explicit. Local inspection, local search, Git status/diff/log, local tests, manifest validation, planning from checked-out registries, installation from the local checkout, and reading a local Brain can continue without network access. Claude subscription inference, provider login, Git fetch/push, PR creation, web search, remote MCP calls, and remote Brain sync require a network.

Claude Code subscription inference is **not offline**. A Claude Max/Pro/Team/Enterprise plan does not make cloud inference available without connectivity. If the network drops, pause remote inference and continue only with approved local operations.

## Local model fallback

The inspector detects local Ollama, llama.cpp, and LM Studio executables and shallow local model-store markers. Detection is intentionally read-only: it does not start a server, download a model, invoke an arbitrary binary, or make an HTTP request.

A local model is eligible for fallback only when all of these are true:

1. The selected runtime executable is present.
2. A local model artifact/store is present.
3. The operator has recorded a successful local inference smoke test, its timestamp, model identifier, and evidence SHA-256 digest.

A binary or model file alone is not proof that inference works, fits available memory, or is fast enough. The current tool does not execute the smoke test; it reports the evidence gate. Local fallback remains unavailable until that test is performed and recorded.

## Plan and entitlement handling

The profile can record a plan label (free, pro, max, team, enterprise, or unknown) and whether it is unknown, operator-declared, or backed by authoritative evidence. The example says max only as an operator-declared profile value; it does not verify a signed-in account.

Plan labels are descriptive. They do not imply:
- model aliases or model IDs are available;
- subagents, Agent Teams, or concurrency are enabled;
- a particular quota, rate limit, or remaining allowance;
- permission to use API billing or another provider.

Capabilities are enabled only from runtime-discovered capability evidence and authoritative entitlement evidence where the provider exposes it. Unknown evidence fails closed. The tool never inspects OAuth/session files, API keys, cookies, shell secrets, or private account pages.

No API-key billing fallback, external-provider fallback, or subscription identity switching is allowed by this profile.

## Commands

Run from a checkout of this repository:

\`\`\`bash
python3 tools/offline_readiness.py status
python3 tools/offline_readiness.py validate
python3 tools/offline_readiness.py classify git_status --mode offline_only
python3 tools/offline_readiness.py classify claude_subscription_inference --mode offline_only
python3 tests/machine/test_offline_readiness.py
\`\`\`

The status command makes no network calls and does not print full local model paths. The classify command is a policy decision helper; callers must enforce its result before starting the operation.

## Security and data boundaries

- No network calls, credential reads, login, or authentication export.
- No remote provider/API fallback.
- No model downloads or server startup.
- No raw prompts, model outputs, tokens, session IDs, or local paths in the portable profile.
- Local inference evidence must be sanitized and represented by a digest.
- Account tier and entitlement are separate fields; a declared plan is never treated as authoritative allowance.

## Phase 12 P8 plan

| Sub-phase | Deliverable | State |
|---|---|---|
| P8.1 | Offline/online operation taxonomy and policy | Implemented |
| P8.2 | Read-only local runtime/model-store discovery | Implemented |
| P8.3 | Plan evidence and entitlement profile schema | Implemented |
| P8.4 | Fail-closed operation classification and local fallback gate | Implemented |
| P8.5 | Validator, synthetic fixtures, regression tests and CI | Implemented; CI pending |
| P8.6 | Real-host offline acceptance and local-model smoke test | Planned |

**P8 contract/tooling: 5/6 sub-phases implemented (83.3%).** Live offline acceptance and successful local inference evidence: 0/2. This is not a claim that a local model is installed or that offline inference is working on a user's machine.

Phase 12 now has eight milestones (P1–P8). P1–P7 remain in progress on their existing branches/PRs; P8 is in progress on this branch. None is marked accepted complete until the relevant integration and runtime gates pass.
