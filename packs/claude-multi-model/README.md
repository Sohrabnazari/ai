# Claude-led subscription multi-model workflow

Claude Code is the only orchestrator. External providers are workers, not peers with authority to redefine the plan or merge changes. Claude native subagents still consume the same Claude account usage pool as the parent session; splitting work into subagents does not create a separate subscription allowance.

## Install

From this repository:

~~~bash
./copy-into.sh /absolute/path/to/target claude-multi-model
~~~

The installer creates:
- .claude/commands/multi-model.md — the /multi-model workflow.
- .claude/agents/subscription-auditor.md — read-only capability and account-evidence auditor.
- .claude/agents/independent-reviewer.md — read-only implementation reviewer.
- tools/ai/multi_model.py — provider probe, quota-aware routing, worktree lifecycle, provider dispatch, and usage ledger.
- .ai/multi-model.json — local routing configuration, created only when absent.
- .claude/worktrees/ — isolated worker checkouts, added to .gitignore.
- .ai/worker-profiles/ — provider-specific Codex, Cursor, Gemini, and GLM Coding Plan / ZCode handoff instructions.

It adds one managed block to CLAUDE.md. Existing project-owned files and existing settings are preserved. Re-running the installer replaces only pack-owned files and the managed block.

## Provider compatibility

| Provider | Subscription route | Automation | Status |
|---|---|---|---|
| Claude Code / Opus | Native Claude account session | Native orchestrator and subagents | Primary |
| Codex CLI | ChatGPT account sign-in; plan-dependent Codex allowance | Automated read-only review and guarded workspace-write implementation | Supported after local sign-in and plan attestation |
| Cursor CLI | Browser login with Cursor account; API-key routes are rejected | Ask-mode read-only review and interactive implementation | Legacy plans only, after Other Models pool attestation |
| Gemini CLI | Sign in with Google account that owns Google AI Pro / Ultra | Headless review and interactive coding | Supported after local sign-in |
| OpenCode | Provider-specific OAuth; ChatGPT sign-in documented for Plus/Pro and Claude Agent reuses Claude Code login | Optional interactive provider interface | Not auto-routed; requires a separately verified eligible provider entitlement |
| GLM-5.4 | Z.ai GLM Coding Plan | Claude Code-compatible Anthropic endpoint using a plan-specific Coding Plan key, plus manual ZCode handoff | Automated adapter or manual fallback after plan attestation |
| DeepSeek 4.1 Pro (post label) | No verified subscription-authenticated coding CLI in this pack | API-key integrations are not subscription routing | Disabled |

Cursor CLI supports browser-based account login (`cursor-agent login`) and a status check (`cursor-agent status`). This pack rejects Cursor API-key, auth-token, and custom-endpoint environment variables. Read-only review uses Ask mode; implementation is interactive so the CLI's normal approval prompts remain active.

Important billing distinction: Gemini 4 Neon and Gemini 4 Carbon are third-party models in Cursor. They draw from the Other Models pool on legacy Cursor plans. On the newer X Subscription, third-party models are not part of the included weekly Cursor-model pool; they are charged at API list price from prepaid credit. This pack therefore allows Cursor's Neon/Carbon route only when `billingMode=legacy-other-models` is explicitly verified. Do not enable it as a subscription route on the newer plan.

OpenCode can use several OAuth integrations, but its ChatGPT sign-in documentation specifies Plus/Pro, and its Claude Agent uses the existing Claude Code login. This pack does not treat OpenCode as an independent subscription pool or auto-route through it.

Codex CLI supports ChatGPT-account sign-in as well as API-key authentication. This pack accepts only the ChatGPT-plan route: it rejects OPENAI_API_KEY and OPENAI_BASE_URL overrides, requires a successful `codex login status`, an explicit owner attestation, and a fresh quota snapshot. Codex is included on ChatGPT Free and Go with plan-dependent usage limits; this is plan access, not a separate API credit pool. Run `codex login` and choose ChatGPT sign-in. For review the adapter uses `--sandbox read-only`; for implementation it uses `--sandbox workspace-write --ask-for-approval on-request`.

Gemini CLI supports Google-account sign-in for Google AI Pro and Ultra subscribers. Headless mode can reuse cached credentials, but otherwise requires an API key or Vertex AI configuration. This pack does not create an API key or silently switch billing modes.

Z.ai documents GLM Coding Plan access through ZCode account sign-in and a plan-specific Anthropic-compatible endpoint. The automated adapter uses `https://api.z.ai/api/anthropic` with a key from the Coding Plan stored only in `ZAI_CODING_PLAN_API_KEY`; it removes that raw variable before launching Claude Code, passes it through `ANTHROPIC_AUTH_TOKEN`, and never stores or logs it. Do not substitute a general prepaid-balance API key. The ZCode desktop UI remains a manual fallback.

The post's DeepSeek 4.1 Pro label does not identify a verifiable subscription-authenticated coding CLI/model ID. DeepSeek's documented Codex integration uses the DeepSeek API, which is not treated as an included subscription. This route stays disabled unless a genuine subscription adapter is verified.

## Model names and aliases

The Cursor model catalog publishes `gemini-4-neon` (Gemini 4 Neon) and `gemini-4-carbon` (Gemini 4 Carbon). The post's “Neon High” and “Carbon High” labels are Cursor aliases, not Gemini CLI model IDs. Neon is described as high-intelligence, so `--model-alias "Neon High"` is safe to dispatch by exact model ID. Carbon exposes high/medium/low effort, but this CLI adapter cannot set that effort level. The adapter deliberately blocks `--model-alias "Carbon High"` rather than silently running at the default effort. Use the manual Cursor UI handoff, select Gemini 4 Carbon, and set effort to High. Model visibility can still vary by account and region.

GLM model availability is account/plan-dependent. The default profile is GLM-5.4 only when the connected Z.ai Coding Plan exposes it.

## Routing

- Architecture, task decomposition, cross-agent decisions, integration, and final approval stay with Claude Opus.
- Grok Build is the first external worker for Neon/Carbon when a legacy Other Models pool and quota are verified; Carbon High uses the CLI's `--effort high`.
- Cursor is an optional legacy CLI compatibility route when its browser-login entitlement and quota are verified.
- Gemini is the next worker for bounded implementation or independent review when Google AI Pro / Ultra quota is verified.
- GLM-5.4 is the next automated subscription worker through Z.ai's Coding Plan Anthropic-compatible endpoint when a plan-specific key is configured; ZCode remains the manual fallback.
- Codex is an optional later worker when ChatGPT-plan access and quota are verified.
- DeepSeek is not an automatic fallback because its available integration path is API billing.
- The route command selects the first provider in fallbackOrder whose subscription is owner-attested, whose latest available quota snapshot is no older than quotaSnapshotMaxAgeMinutes, and whose task capability and adapter checks pass. Gemini additionally requires its CLI and refuses API-key / Vertex environment credentials and Gemini .env files. Cursor requires browser-login status and the legacy Other Models billing mode. Z.ai requires a Coding Plan key in `ZAI_CODING_PLAN_API_KEY` and the Z.ai Anthropic endpoint.
- A quota/authentication failure causes a blocked route or a same-subscription fallback. A failed worker invocation blocks that provider until a newer available quota snapshot is recorded. It never switches to API billing.

## Worktree isolation

One writer per worktree. The dispatch helper takes an exclusive local lock keyed to the canonical worktree path and refuses a second concurrent provider process. Locks are stored outside the repository under the XDG state directory and are removed when the worker process exits. If a process is killed uncleanly and leaves a stale lock, verify no worker is running before removing that lock file. The orchestrator creates a named worktree before dispatch. Creation requires a clean checkout: commit or stash tracked changes and commit required untracked project files first, because a new worktree starts from HEAD. The helper enforces routing.maxParallelWriters. Workers may edit only their assigned worktree. Reviewers receive a read-only task and must not edit. Integration happens in the parent checkout after tests and review. Worktree removal refuses tracked, untracked, or ignored data so it cannot silently discard local files.

~~~bash
python3 tools/ai/multi_model.py doctor
python3 tools/ai/multi_model.py quota record --provider codex --model auto --task fix-auth-flow --status available --remaining "account UI says available" --source "ChatGPT Codex usage page"
python3 tools/ai/multi_model.py quota record --provider grok-build --model gemini-4-carbon --task fix-auth-flow --status available --remaining legacy-other-models-available --source Cursor-Spending-tab
python3 tools/ai/multi_model.py quota record --provider gemini --model auto --task fix-auth-flow --status available --remaining 72-percent --source Google-AI-plan-usage-page
python3 tools/ai/multi_model.py route --task-type review
python3 tools/ai/multi_model.py worktree create --task fix-auth-flow
# Use the provider selected by `route`; this example assumes Grok Build was selected.
python3 tools/ai/multi_model.py run grok-build --mode review --model-alias "Carbon High" --worktree .claude/worktrees/fix-auth-flow --prompt-file /tmp/review-prompt.md
python3 tools/ai/multi_model.py quota report
python3 tools/ai/multi_model.py worktree remove --task fix-auth-flow
~~~

For implementation, run the guarded wrapper from an interactive terminal in the project root:

~~~bash
python3 tools/ai/multi_model.py run grok-build --mode implement --model-alias "Neon High" --worktree .claude/worktrees/fix-auth-flow --prompt-file /tmp/implementation-prompt.md
~~~

The wrapper repeats the subscription, quota-freshness, worktree, and billing checks before opening Grok Build's interactive TUI. Paste the approved prompt file when the TUI starts. The example assumes Grok Build was the provider selected by `route`.

For automated GLM-5.4, enable providers.zai only after confirming a Z.ai Coding Plan key, set subscriptionVerified=true and billingMode=coding-plan, export ZAI_CODING_PLAN_API_KEY from the Coding Plan (not the general pay-as-you-go API product), and record a fresh quota snapshot for zai. The adapter overrides the Claude Code base URL with https://api.z.ai/api/anthropic and does not store or log the key. GLM-5.4 is therefore billed against the Z.ai Coding Plan quota, not the general prepaid API balance. If you prefer ZCode browser sign-in, enable zai-manual instead and use the same worktree folder.

## Quota tracking

The route command uses the latest manually recorded quota snapshot and a six-hour freshness window by default; change routing.quotaSnapshotMaxAgeMinutes for a different window. The tool records invocation counts, provider/model, task, timestamps, exit status, and provider usage statistics when returned. It stores the ledger under XDG_STATE_HOME/ai-multi-model/ (or ~/.local/state/ai-multi-model/), outside the repository.

Subscription balances and reset times are not scraped or inferred. Record snapshots manually from the provider's own usage screen:

~~~bash
python3 tools/ai/multi_model.py quota record --provider gemini --model auto --task fix-auth-flow --status available --remaining "account UI says 72%" --source "Google AI plan usage page"
python3 tools/ai/multi_model.py quota report
~~~

Never put access tokens, API keys, cookies, account identifiers, or raw provider credential files in the ledger.

## Setup

1. Start Claude Code with the Opus model, for example: claude --model opus. The installer deliberately does not overwrite existing Claude settings.
2. Install Codex CLI and run `codex login`; choose ChatGPT sign-in. Confirm Codex is available under the account's ChatGPT plan, then set `providers.codex.subscriptionVerified=true` and `billingMode=chatgpt-plan` in `.ai/multi-model.json`. Record a fresh quota snapshot before routing.
3. Install Grok Build CLI using the official installer, run `grok login`, and confirm `grok models` lists `gemini-4-neon` and `gemini-4-carbon`. Only enable this route if the account is on an eligible legacy Cursor plan with an included Other Models pool. Set `providers.grok-build.subscriptionVerified=true` and `billingMode=legacy-other-models` in `.ai/multi-model.json`; record a fresh quota snapshot. Do not use this route on the newer X Subscription, where third-party models consume prepaid credit.
4. Install Gemini CLI and sign in interactively with the Google account that owns the subscription: run gemini.
5. Run python3 tools/ai/multi_model.py doctor. Authentication remains unknown until a smoke test is run; the tool never reads credential stores.
7. For GLM, confirm a Z.ai Coding Plan is active and create a Coding Plan-specific key. Export it as `ZAI_CODING_PLAN_API_KEY`, then set `providers.zai.subscriptionVerified=true` and `billingMode=coding-plan`. Record a fresh quota snapshot. Never use a general pay-as-you-go Z.ai API key. For browser-only access, enable `zai-manual` after verifying ZCode.
8. In .ai/multi-model.json, leave providers.gemini.subscriptionVerified set to false until you have verified the Google AI Pro or Ultra plan in the account UI. Then set it to true and billingMode to google-ai-pro or google-ai-ultra. The Gemini adapter refuses API-key, Vertex, and Gemini .env authentication paths.
8. Run /multi-model in Claude Code.

## Safety boundaries

- No API-billing fallback.
- No credential-store inspection or token extraction.
- No automatic --yolo, force push, merge, or deployment.
- No concurrent writers in one worktree.
- No worker can mark a task complete; Claude requires tests, independent review, and human approval.
- Subscription quotas are provider-owned; local counts are telemetry, not authoritative balance data.
