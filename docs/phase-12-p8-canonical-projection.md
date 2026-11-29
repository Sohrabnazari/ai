# Phase 12 P8 — canonical account entitlement projection

This is the Phase 3 implementation follow-up to the P8 workstream reconciliation in PR #109. It composes the selected sources without creating another account store:

| Responsibility | Canonical source | Projection role |
|---|---|---|
| Private provider-account inventory | PR #98 — Phase 11 R3 | Owns opaque account aliases, provider, auth state/evidence, plan tier/billing evidence, capability observations and a non-authoritative usage summary |
| Provider-neutral entitlement contract and evaluator | PR #93 — P8 | Owns the normalized account snapshot, capability vocabulary, freshness rules and subscription/API eligibility decisions |
| Claude-specific feature evidence | PR #97 — P8 | Adds explicit Claude feature names/states and account-mode evidence; does not replace the canonical inventory |
| Usage and recovery authority | PR #81 — P7 | Sole authority for usage/recovery decisions; P8 projection never copies inventory usage into the P8 snapshot |

The projection is deliberately one-way and non-destructive. It reads private JSON evidence and emits one private P8 snapshot. It does not modify the inventory or feature evidence, authenticate to a provider, call a provider API, inspect a browser profile, run a model, or authorize dispatch.

## Commands

Generate the deterministic digest for an opaque local alias:

~~~bash
python3 tools/p8_entitlement_projection.py hash-ref \
  --account-ref acct_claude-primary
~~~

Put that digest in the Claude evidence record's account_ref_sha256 field. This hashes the local alias, not a provider account ID or email. The projection refuses a missing or mismatched digest so feature evidence cannot be joined to the wrong inventory row.

Project one account:

~~~bash
python3 tools/p8_entitlement_projection.py project \
  --inventory "$HOME/.local/share/ai-dev-kit/provider-account-inventory.json" \
  --account-ref acct_claude-primary \
  --claude-evidence "$HOME/.local/share/ai-dev-kit/claude-account-entitlements.json" \
  --output "$HOME/.local/share/ai-dev-kit/p8/claude-primary.json"
~~~

The Claude evidence input is optional for non-Anthropic accounts. The output is exclusive-create, mode 0600, in a mode-0700 parent directory, and must be outside the Git repository. Existing output files are never overwritten. Only the selected account is projected; labels, notes, other account rows, raw identifiers and digest fields are not copied.

## Evidence mapping and fail-closed rules

| Source evidence | P8 output | Rule |
|---|---|---|
| Inventory provider_id + client_id | provider | Explicit provider map; unknown providers become other |
| Inventory auth_state + auth_evidence | account_state, authentication.state/confidence/verified_at | No auth state is inferred from plan tier |
| Claude account_mode | authentication.method | Explicit mapping only; missing/unknown mode stays unknown |
| Inventory plan.billing_mode | billing_mode | free remains free; API-metered remains api; enterprise contract becomes managed_workspace |
| Inventory plan tier/evidence | plan.tier/label/confidence/evidence_source/verified_at | plan.status stays unknown because the selected source contracts do not prove active/trial status |
| Inventory capability records | P8 generic capability keys | Only explicit known mappings are projected; unknown future keys are ignored |
| Claude feature evidence | P8 generic capability keys | Requires the matching alias digest; unverified or expired evidence becomes unknown |
| Inventory usage summary | P8 usage | Never copied; output is always unknown until P7 supplies authoritative usage evidence |

Billing mode and authentication method are separate facts. A free plan is represented as billing_mode=free, not disguised as a paid subscription. An unknown authentication method cannot authorize subscription or API dispatch. Subscription dispatch requires native subscription authentication; API candidates require provider API authentication and still need explicit human approval.

The bridge does not infer plan.status=active from a connected login, a premium tier label, or a feature flag. It also does not infer model access from plan tier: a requested model still needs a fresh, explicit model_access capability. P7 usage remains an independent gate.

## Local privacy and execution boundary

- Input inventory and Claude evidence are read-only.
- The output path must be outside the repository; output is created with owner-only permissions and cannot overwrite an existing file.
- The join uses SHA-256 of the opaque local alias; no provider account ID is required or emitted.
- Inventory usage, raw account labels/notes, credentials, email addresses, tokens, cookies and raw CLI output are not copied.
- No network, subprocess, login, account switching, quota pooling, automatic rotation, paid API fallback or model execution occurs.
- CI uses synthetic fixtures only. No real account or premium tier is inspected by CI.

## Phase 12 P8 reconciliation progress

The reconciliation plan has **5 phases**. Phases 1–2 are complete; Phase 3 is now in progress; Phases 4–5 remain planned.

| Phase | Scope | State |
|---|---|---|
| 1 | Branch/PR audit and duplicate inventory | Complete |
| 2 | Source-of-truth ownership proposal | Complete |
| 3 | Canonical inventory + P8 contract + Claude feature projection | Implementation artifacts staged; CI/review pending |
| 4 | Consolidated CI, regression and branch-conflict verification | Planned |
| 5 | Operator-run private account verification and supervised runtime tests | Planned |

Phase-count progress: 2/5 complete (40%); 1/5 in progress (20%); 2/5 planned (40%). Phase 3 has 3/3 source components connected in code, but 0/3 are accepted until CI and owner review succeed.

~~~mermaid
xychart-beta
  title "Phase 12 P8 reconciliation progress"
  x-axis ["Complete", "In progress", "Planned"]
  y-axis "Phases" 0 --> 5
  bar [2, 1, 2]
~~~

~~~mermaid
xychart-beta
  title "Phase 3 source integration"
  x-axis ["Private inventory", "P8 contract", "Claude mapping"]
  y-axis "Integrated components" 0 --> 1
  bar [1, 1, 1]
~~~

