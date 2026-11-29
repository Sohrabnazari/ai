# R3 — Subscription-aware account entitlements, usage and budgets

## Purpose and ownership

R3 fills the subscription-aware eligibility gap between the provider-neutral R1 contracts and the AI Coding Hub runtime. This repository owns the portable snapshot/policy contracts, synthetic fixtures, offline-first local tooling, docs and validators. The Hub runtime owns live authentication, provider adapters, secure local account access, usage ingestion, budget enforcement and dispatch.

The tool in this repository does **not** log in, call provider APIs, inspect OAuth/session files, read shell environments, or discover account identity. It accepts an operator-sanitized snapshot exported from a provider's supported account/status surface. If a provider does not expose plan or allowance information, that field remains unknown.

## Account discovery model

An account is represented by an explicit local alias such as `claude-primary`; no email, provider account ID, token, cookie, session ID or credential reference is serialized. A snapshot records:

- provider and explicit account-slot alias;
- active/expired/suspended/unknown account state;
- authentication state and method, without credential material;
- provider-reported plan label plus a normalized tier (`free`, `standard`, `premium`, `pro`, `max`, `enterprise`, or `unknown`);
- confidence and provenance for the tier observation;
- model-tier availability as a separate evidence dimension;
- usage windows with used/limit/remaining values only when a provider reports them, including authority, source, observation time and reset time;
- a redaction marker and optional digest of the sanitized evidence.

The normalized tier is descriptive, not a cross-provider equivalence. A provider's `premium` label does not imply access to a particular model, feature, quota size, or another provider's tier. Model access and remaining usage are evaluated independently.

## Offline-first workflow

Create a private template:

```bash
python3 installer/entitlements.py init \
  --provider-id claude-code \
  --account-slot-id claude-primary \
  --output ./account-entitlement.json
```

Fill it from the provider's supported local account/status interface. Do not paste raw terminal output into a public issue or repository. Record only the plan label/tier, verified model access, and provider-reported usage fields that are explicitly available. Omit account identity and credential material.

Validate and inspect the redacted snapshot:

```bash
python3 installer/entitlements.py validate ./account-entitlement.json
python3 installer/entitlements.py inspect ./account-entitlement.json
python3 installer/entitlements.py evaluate ./account-entitlement.json --required-model-tier standard
```

The template is created with owner-only permissions and refuses to overwrite an existing file. The tool is standard-library-only and performs no network or subprocess calls. It reads only the exact file passed by the operator.

## Eligibility rules

An account preflight is eligible only when all required evidence is current and authoritative:

1. The provider is enabled by policy and the account slot is explicitly selected for the task.
2. Account status is active and native authentication is verified.
3. Plan tier is provider-reported and authoritative; manual labels remain advisory.
4. The required model tier is independently verified as available.
5. Every relevant usage window is current, authoritative and has remaining allowance.
6. Billing mode is allowed by the selected policy.

Stale, missing, manual-only or unsupported evidence yields `needs_human`; an expired account, reached limit, or disallowed API billing yields `ineligible`. This preflight never dispatches a model or changes account identity.

## Premium-tier and growth policy

The system grows by discovering actual entitlements, not by assuming that a subscription name unlocks a fixed model catalogue:

- Preserve the provider's original plan label and map it to a normalized tier only with documented provenance.
- Treat tier rank/order as provider-specific; never compare Claude Max numerically with Grok Premium or Cursor Ultra.
- Enable a model/feature only when its own capability evidence says it is available.
- Do not infer quota from plan tier, token telemetry, API-equivalent cost, historical usage, or a subscription price.
- Do not pool allowances, rotate accounts after limits, or switch identities mid-run to bypass a limit.
- Keep optional providers disabled until their CLI authentication, plan evidence, model capabilities, usage semantics, and explicit budget approval are reviewed.
- API billing and external-provider fallback remain disabled in the initial policy.

The policy is currently Claude Code subscription-only. Grok, Codex, Gemini and Cursor can be represented in future sanitized snapshots, but are not enabled for routing by this change.

## Evidence and limits

The two committed fixtures are synthetic: one unknown account that must require human review, and one fabricated authoritative example used only to exercise the positive path. They are not a report about the user's actual accounts.

This repository cannot see the user's locally authenticated accounts. Actual account tier, available model set and allowance remain **not checked** until the local toolchain captures provider-supported evidence on the user's machine. No account count, premium plan or remaining quota is claimed by this PR.

## R3 implementation slices

| Slice | Deliverable | State |
|---|---|---|
| R3.1 | Account entitlement snapshot schema and provenance | Added |
| R3.2 | Explicit-slot, no-pooling/no-switching policy | Added |
| R3.3 | Offline-first template, validation, inspect and eligibility CLI | Added |
| R3.4 | Synthetic fixtures and fail-closed regression tests | Added |
| R3.5 | Hub runtime adapters and secure local evidence capture | Planned |
| R3.6 | Live account/usage verification and budget enforcement | Planned |

**R3 contract/tooling: 4/6 slices added; runtime and live account verification: 0/2.** The phase remains in progress until the Hub implementation and actual provider evidence are reviewed.

## Security boundary

No credentials, OAuth/session data, account identifiers, raw provider output, private Brain data, personal usage exports, or project source belong in this public repository. Snapshot files containing real plan/usage details should remain local unless explicitly sanitized and approved for publication.
