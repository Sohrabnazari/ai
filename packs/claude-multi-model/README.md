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
| Grok Build CLI | Browser OAuth via `grok login`; verify with `grok models` | Headless read-only review and interactive TUI implementation | Neon/Carbon only on an eligible legacy Other Models pool |
| Cursor CLI | Browser login with Cursor account; API-key routes rejected | Ask-mode review and interactive implementation | Optional compatibility adapter for legacy installations |
| Gemini CLI | Google account sign-in | Headless review and interactive coding | Google AI Pro / Ultra attestation |
| Z.ai GLM-5.4 | Coding Plan-specific key via Anthropic-compatible endpoint, or manual ZCode sign-in | Automated Claude Code worker or manual ZCode handoff | Coding Plan attestation required |
| Codex CLI | ChatGPT account sign-in | Read-only review and workspace-write implementation | Optional fallback; API-key and custom-base overrides rejected |
| OpenCode | Provider-specific OAuth | Optional interactive provider interface | Not auto-routed or treated as an independent subscription pool |
| DeepSeek 4.1 Pro (post label) | No verified subscription-authenticated coding CLI in this pack | API-key integrations are not subscription routing | Disabled |

Grok Build is the preferred execution route for the post's Neon/Carbon pair. The official CLI is `grok`: authenticate with browser OAuth using `grok login`, inspect account-visible models with `grok models`, and select models using `--model`. It supports `--effort high` for Gemini 4 Carbon and headless review with `-p`, `--output-format json`, and restricted `--tools`. This pack rejects `XAI_API_KEY` for the subscription route.

**Billing warning:** Gemini 4 Neon and Gemini 4 Carbon are third-party models. On eligible legacy Cursor plans (Pro, Pro+, Ultra, and Teams), they draw from the included Other Models pool. On the newer X Subscription, third-party models are not part of the included weekly pool; on Premium and above they are billed at API list price from prepaid credit. As of December 1, 2026, the published rates are $3 input / $15 output per million tokens for Neon and $4 input / $20 output for Carbon. This pack only routes Grok Build when `billingMode=legacy-other-models` is explicitly verified. Do not enable this route on the newer X Subscription if you want subscription-only usage.

The optional legacy Cursor CLI adapter uses `cursor-agent login` and `cursor-agent status`. It rejects Cursor API-key, auth-token, and custom-endpoint environment variables. Its Ask-mode review is read-only. The CLI does not apply Carbon's High effort setting; use the Grok Build CLI for Carbon High.

Codex CLI accepts ChatGPT-account sign-in as well as API-key authentication. This pack accepts only the ChatGPT-plan route: it rejects `OPENAI_API_KEY` and `OPENAI_BASE_URL`, requires a successful `codex login status`, explicit owner attestation, and a fresh quota snapshot. Codex is available across ChatGPT plans with plan-dependent usage limits; this is plan access, not a separate API credit pool. Run `codex login` and choose ChatGPT sign-in. Review uses `--sandbox read-only`; implementation uses `--sandbox workspace-write --ask-for-approval on-request`.

Gemini CLI supports Google-account sign-in for Google AI Pro and Ultra subscribers. Headless mode can reuse cached credentials, but otherwise requires an API key or Vertex AI configuration. This pack does not create an API key or silently switch billing modes.

Z.ai's GLM Coding Plan provides an Anthropic-compatible endpoint at `https://api.z.ai/api/anthropic`. The automated adapter takes a plan-specific key from `ZAI_CODING_PLAN_API_KEY`, removes that raw variable before launching Claude Code, passes it through `ANTHROPIC_AUTH_TOKEN`, and never stores or logs it. Do not substitute a general prepaid-balance API key. The ZCode desktop UI remains a manual fallback.

OpenCode can use several OAuth integrations, but its ChatGPT sign-in documentation specifies Plus/Pro, and its Claude Agent reuses the existing Claude Code login. This pack does not treat OpenCode as an independent subscription pool or auto-route through it.

The post's DeepSeek 4.1 Pro label does not identify a verifiable subscription-authenticated coding CLI/model ID. DeepSeek's documented coding integration uses the DeepSeek API, which is not treated as an included subscription. This route stays disabled unless a genuine subscription adapter is verified.

## Model names and aliases

The Grok Build catalog publishes `gemini-4-neon` (Gemini 4 Neon) and `gemini-4-carbon` (Gemini 4 Carbon). The post's “Neon High” and “Carbon High” labels are model/effort aliases, not Gemini CLI model IDs.

- **Neon High:** selects `gemini-4-neon`. The catalog describes Neon as high-intelligence; it does not expose a separate effort setting.
- **Carbon High:** selects `gemini-4-carbon` and passes `--effort high`. Carbon supports high, medium, and low effort.
- The Grok Build CLI checks that the signed-in account lists the selected model before dispatch. Model availability can vary by account and region.
- The legacy Cursor CLI compatibility adapter deliberately blocks the Carbon High alias because it cannot apply the high-effort setting. Use Grok Build for that exact profile.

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

## ChatGPT plan attestation (Codex)

The pack distinguishes ChatGPT plan access from local CLI authentication and current quota. Record the tier you see in ChatGPT Settings > Plan:

~~~bash
python3 tools/ai/multi_model.py account attest --provider codex --plan-tier free --source chatgpt-settings-plan
python3 tools/ai/multi_model.py account report --provider codex
python3 tools/ai/multi_model.py doctor
~~~

The attestation is a manual owner observation stored in the private XDG state ledger outside the repository. It records no email, account ID, token, cookie, or credential. It expires after 30 days by default. It does not mark the subscription as verified, authenticate Codex CLI, or record remaining quota; those remain independent gates.

For Codex, Free and Go include limited local Codex CLI use but do not include Codex Cloud. Plus, Pro, Business, Enterprise, Healthcare, and Education may be Codex Cloud-eligible subject to rollout and workspace settings. The pack currently dispatches only the local CLI adapter; it never treats a Free account as Cloud eligible. Check the provider's current account UI and usage page before routing.

## Quota tracking

The route command uses the latest manually recorded quota snapshot and a six-hour freshness window by default; change routing.quotaSnapshotMaxAgeMinutes for a different window. The tool records invocation counts, provider/model, task, timestamps, exit status, and provider usage statistics when returned. It stores the ledger under XDG_STATE_HOME/ai-multi-model/ (or ~/.local/state/ai-multi-model/), outside the repository.

Subscription balances and reset times are not scraped or inferred. Record snapshots manually from the provider's own usage screen:

~~~bash
python3 tools/ai/multi_model.py quota record --provider gemini --model auto --task fix-auth-flow --status available --remaining "account UI says 72%" --source "Google AI plan usage page"
python3 tools/ai/multi_model.py quota report
~~~

Never put access tokens, API keys, cookies, account identifiers, or raw provider credential files in the ledger.

## Setup

1. Start Claude Code with the Opus model, for example: `claude --model opus`. The installer deliberately does not overwrite existing Claude settings.
2. Install Codex CLI and run `codex login`; choose ChatGPT sign-in. Confirm Codex is available under the account's ChatGPT plan, then set `providers.codex.subscriptionVerified=true` and `billingMode=chatgpt-plan` in `.ai/multi-model.json`. Record a fresh quota snapshot before routing.
3. Install Grok Build CLI using the official installer, run `grok login`, and confirm `grok models` lists `gemini-4-neon` and `gemini-4-carbon`. Only enable this route if the account is on an eligible legacy Cursor plan with an included Other Models pool. Set `providers.grok-build.subscriptionVerified=true` and `billingMode=legacy-other-models` in `.ai/multi-model.json`; record a fresh quota snapshot. Do not use this route on the newer X Subscription, where third-party models consume prepaid credit.
4. If you still use the legacy Cursor CLI, run `cursor-agent login` and confirm its status. Enable `providers.cursor` only for an eligible legacy Other Models pool.
5. Install Gemini CLI and sign in interactively with the Google account that owns Google AI Pro or Ultra.
6. Run `python3 tools/ai/multi_model.py doctor`. Authentication remains unknown until a smoke test is run; the tool never reads credential stores.
7. For GLM, confirm a Z.ai Coding Plan is active and create a Coding Plan-specific key. Export it as `ZAI_CODING_PLAN_API_KEY`, then set `providers.zai.subscriptionVerified=true` and `billingMode=coding-plan`. Record a fresh quota snapshot. Never use a general pay-as-you-go Z.ai API key. For browser-only access, enable `zai-manual` after verifying ZCode.
8. In `.ai/multi-model.json`, leave `providers.gemini.subscriptionVerified=false` until you have verified Google AI Pro or Ultra in the account UI. Then set it to true and set `billingMode` to `google-ai-pro` or `google-ai-ultra`. The Gemini adapter refuses API-key, Vertex, and Gemini `.env` authentication paths.
9. Run `/multi-model` in Claude Code.

## Safety boundaries

- No API-billing fallback.
- No credential-store inspection or token extraction.
- No automatic --yolo, force push, merge, or deployment.
- No concurrent writers in one worktree.
- No worker can mark a task complete; Claude requires tests, independent review, and human approval.
- Subscription quotas are provider-owned; local counts are telemetry, not authoritative balance data.
