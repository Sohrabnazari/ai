# Phase 12 P8.1 — Local account entitlement capture

## Purpose

P8 already defines provider-neutral account entitlement snapshots and a Claude-specific recommendation engine. P8.1 closes the operator workflow gap: a guided local command can turn facts checked in Claude Code and Claude Settings into a validated, private snapshot.

This is **guided evidence capture, not automatic account discovery**. The command does not authenticate, call provider account APIs, inspect browser profiles, read OAuth/session files, read API-key values, or execute /status, /usage, or /model. Provider interfaces do not expose a documented, supported machine-readable plan-and-quota API in this workflow, so the operator remains the source of the plan/seat confirmation and current usage observation.

## Capture workflow

First check the account in the provider's supported UI:

1. Confirm plan/seat in Claude Settings > Billing, or with the Team/Enterprise administrator.
2. In Claude Code, check /status for the authentication method.
3. Check /usage or Settings > Usage. Record the current state and the time checked.
4. Check /model. Record only model aliases actually listed for the authenticated account.
5. Do not copy raw terminal output, email addresses, account IDs, organization IDs, cookies, tokens, or credentials.

Run:

```bash
python3 installer/capture_account.py
```

The command asks for structured values, validates them against registry/claude-plan-entitlements.json, and prints a recommendation status. It stores the snapshot under:

```
$XDG_CONFIG_HOME/ai-dev-kit/account-entitlements/
```

When XDG_CONFIG_HOME is unset, it uses ~/.config/ai-dev-kit/account-entitlements/. A newly created snapshot directory is mode 0700; an existing directory must already be private (no group/other permissions) and is never chmodded by the tool. Snapshot files are mode 0600. Existing files and symlink outputs are refused. Explicit output paths inside the repository are rejected.

To choose an explicit private path:

```bash
python3 installer/capture_account.py --output "$HOME/.config/ai-dev-kit/account-entitlements/claude-current.json"
```

Then run the existing recommendation command:

```bash
python3 installer/account.py recommend "$HOME/.config/ai-dev-kit/account-entitlements/claude-current.json"
```

## Routing and tier rules

- A paid plan label alone does not prove that a model is available. Model aliases must be observed independently through /model.
- Current usage must be authoritative and fresh (15 minutes in the current policy) before the recommendation is eligible. Unknown, stale, estimated, or limit-reached usage stays in human review.
- Plan evidence must be verified and current. Team/Enterprise seat claims require administrator evidence.
- An ANTHROPIC_API_KEY environment variable is recorded only as a boolean presence signal; its value is never read into the snapshot. Presence blocks subscription dispatch until the environment is corrected and rechecked.
- Ultra's longer-running allowance is used only when the plan and Ultra-specific behavior are verified. An unverified Ultra label keeps the conservative five-hour guard.
- Max and Ultra do not raise the existing two-session concurrency cap. A plan tier is not evidence of safe parallel capacity.
- API PAYG, Bedrock, Vertex, and other usage-billed modes remain separate from subscription allowance.
- No quota pooling, identity switching, account rotation, automatic upgrade, or silent API/provider fallback is allowed.

## Privacy and limitations

The output is local-private and must not be committed. Only an opaque local snapshot ID, plan tier, evidence provenance, timestamps, usage state, and observed model aliases are stored. No account email, username, account/organization ID, raw command output, credential, billing detail, or payment method is accepted.

The command cannot independently prove that the operator's statements are accurate. It records provenance and freshness so the runtime can fail closed when evidence is missing or stale. Provider-specific automatic discovery adapters remain separate future runtime work.

## P8.1 progress

| Deliverable | State |
|---|---|
| Guided structured capture CLI | Implemented in this branch |
| Local-only output and restrictive permissions | Implemented in this branch |
| Fail-closed recommendation integration | Reuses P8 engine |
| Regression tests | Added; CI validation pending |
| Automatic provider account discovery | Not implemented; runtime/API support must be verified |

P8.1 artifact delivery: **1/1**. Automatic provider discovery: **0/1**. This is an artifact count, not proof of a live account check or a real account's plan.
