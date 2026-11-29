# Phase 12 P8 — Account entitlement and premium-tier discovery

## Purpose

Identify which provider subscription is actually available to the local runtime, record the plan tier with evidence, and choose only work that the authenticated account can currently execute. This is an entitlement and routing layer, not an account-login or credential-management system.

P8 currently ships a **guided local Claude Code capture**. It does not enumerate browser profiles, inspect OAuth/session files, call undocumented provider endpoints, or query a real account automatically. Provider-specific discovery adapters and Hub-side multi-account inventory remain runtime work.

## Local workflow

Run the doctor first:

```bash
python3 installer/account.py doctor
```

Inside the Claude Code session you intend to use:

1. Run `/status`; record only the authentication state/method and current usage state.
2. Open Claude Settings → Billing and confirm the active plan/seat tier.
3. Open Settings → Usage for the current session and weekly limits/reset times.
4. Run `/model`; record only the aliases actually offered to that account.
5. Do not copy raw terminal output, account emails, IDs, tokens, cookies, or billing details.

Capture the answers locally:

```bash
python3 installer/account.py capture \
  --output "$HOME/.local/state/ai-dev-kit/accounts/primary.json"
```

The guided command stores one snapshot under an opaque local alias. It reads only whether `ANTHROPIC_API_KEY` is present in the current process environment; it never reads or prints the key value. The output file is created with mode `0600`, its parent directory is created with mode `0700`, and an existing file is not overwritten unless `--overwrite` is supplied. Snapshot paths inside this public repository checkout are rejected.

Validate and request a workload recommendation:

```bash
python3 installer/account.py validate \
  "$HOME/.local/state/ai-dev-kit/accounts/primary.json"
python3 installer/account.py recommend \
  "$HOME/.local/state/ai-dev-kit/accounts/primary.json"
```

Recommendation exit codes:
- `0`: evidence is fresh and the subscription route is eligible.
- `1`: blocked or requires human review; do not dispatch automatically.
- `2`: invalid or unreadable evidence.

## Evidence and freshness gates

| Signal | Evidence source | Maximum age | Fail-closed behavior |
|---|---|---:|---|
| Authentication | Claude Code `/status` | 60 minutes | Unknown/stale → human review; unauthenticated → blocked |
| Plan/seat tier | Settings → Billing or Team/Enterprise admin | 7 days | Unknown/stale → human review |
| Usage | `/status`, Settings → Usage, or authorized admin view | 15 minutes | Unknown, stale, near-limit, or limit-reached → pause/review |
| Model aliases | Claude Code `/model` | 24 hours | Missing/stale → human review |

The snapshot stores timestamps and normalized states, not raw source output. A successful recommendation is still only a preflight decision: the Hub must re-check authoritative usage before every run.

## Plan tier is not model capability

The tier selects a conservative workload band only. Exact model/task eligibility comes from runtime-observed aliases:

- `haiku` → small tasks.
- `sonnet` → standard tasks.
- `opus` → advanced tasks.
- Verified Ultra entitlement may add the long-running workload class because the published Ultra plan has no five-hour limit for verified accounts.

A Max or Ultra label does not create an Opus alias if `/model` does not show it. Conversely, a verified Pro account is not denied a runtime-observed model merely because its plan label is lower. Tier never raises the concurrency cap: the current policy remains two concurrent sessions.

The published individual-plan baseline in the registry is Pro 1x, Max 5x Pro, and Ultra 10x Pro weekly. Ultra's no-five-hour-limit behavior is only enabled when the account is explicitly verified. These are plan baselines, not remaining quota or a promise of uninterrupted capacity. Team and Enterprise entitlements require organization-admin evidence.

## Billing and account safety

- Prefer an already connected eligible subscription before separately billed API usage.
- Subscription allowance, monthly API credits, usage credits, and API pay-as-you-go spend are separate budgets.
- No quota pooling, identity switching, automatic account rotation, automatic plan upgrades, or silent API fallback.
- API/cloud/usage-billed authentication is not treated as a subscription entitlement.
- A present `ANTHROPIC_API_KEY` blocks this subscription-only route until the environment is corrected and evidence is refreshed.
- Unknown plan, authentication, usage, or model capability is never inferred from token counts or API-equivalent estimates.

## Data boundary

Snapshots are local-private runtime data. Never commit them or upload them to this public repository. The schema and fixtures in Git are synthetic only. The capture tool excludes account identifiers, email addresses, credentials, cookies, raw session IDs, billing details, and raw command output. It does not read provider credential stores or browser profiles.

The public repository contains only the reusable schema, policy, example fixtures, validator, and local capture/recommendation utility. Live multi-account enumeration, provider API adapters, and AI Coding Hub dispatch integration are not implemented here.

## P8 progress

Phase 12 has **8 milestones (P1–P8)**. All 8 have implementation tracks in progress; **0/8 are accepted complete**. P8 has 4/6 delivery areas with staged contract/local-tool artifacts (schema, guided capture, policy, fixtures/tests/CI); provider-specific discovery adapters and live Hub onboarding remain planned. Runtime account discovery and live routing verification remain **0/6**.

```mermaid
xychart-beta
  title "Phase 12 P8 delivery areas"
  x-axis ["Schema", "Guided capture", "Provider adapters", "Routing policy", "Tests and CI", "Live Hub"]
  y-axis "Areas with artifacts" 0 --> 1
  bar [1, 1, 0, 1, 1, 0]
```

## Official plan and usage references

- [Claude plans and pricing](https://claude.com/pricing)
- [Use Claude Code with a Pro, Max, or Ultra plan](https://support.claude.com/en/articles/11145838-use-claude-code-with-your-pro-max-or-ultra-plan)
- [How usage and length limits work](https://support.claude.com/en/articles/11647753-how-do-usage-and-length-limits-work)
- [What is the Max plan?](https://support.claude.com/en/articles/11049741-what-is-the-max-plan)
