# Phase 12 P8 — account entitlement discovery

## Goal

Select a safe Claude Code operating profile from the subscription tier the operator can actually confirm, while keeping plan eligibility, CLI availability, model capability, and remaining usage as separate facts.

This is an offline-first discovery contract for the reusable kit. It is not a Claude account connector and does not scrape account pages or inspect OAuth/browser state.

## What the snapshot means

- `plan_tier` is manually confirmed by the operator (or an account administrator). Supported values: unknown, free, pro, max, team, enterprise.
- `subscription_status` is an operator-attested active/inactive/unknown value.
- `cli.version` is optional evidence copied from `claude --version`; it proves only that a CLI version was observed.
- `assessment` is eligible only when a paid plan tier, active status, and installed CLI are all present. Free/inactive is blocked. Missing evidence remains unknown.
- Model aliases and Agent Teams are not inferred from the subscription tier. They still require P6 runtime compatibility evidence.
- Remaining quota is always unknown in this snapshot. Plan tier is not a usage meter and does not authorize a run past a usage limit.

## Capture and validate

Confirm the tier in the provider's account/billing UI yourself. Do not copy account email, account IDs, billing identifiers, cookies, tokens, or screenshots into this repository.

```bash
python3 tools/claude_entitlement.py capture \
  --plan-tier max \
  --plan-source operator_attested \
  --subscription-status active \
  --cli-version "$(claude --version)" \
  --output "$HOME/.config/ai-dev-kit/private/claude-entitlement.json"

python3 tools/claude_entitlement.py validate \
  "$HOME/.config/ai-dev-kit/private/claude-entitlement.json"
```

If the plan cannot be confirmed, omit the arguments and retain the unknown result. The file is written locally; do not commit a real account snapshot.

## Fail-closed execution policy

- One concurrent session until P6 compatibility and authoritative P7 usage evidence justify a reviewed policy change.
- Supervised mode only; an unknown or blocked assessment requires human review.
- No API-key billing fallback, external-provider fallback, account switching, or quota inference.
- No automatic model availability claims based on plan tier.
- No private account identifiers, credentials, raw usage exports, prompts, or session IDs are stored.

## Phase 12 progress

Phase 12 now has **8 milestones (P1–P8)**. P8's reusable snapshot schema, offline capture/validator, synthetic fixture, tests, and documentation are the deliverables in this branch.

| Measure | Status |
|---|---:|
| Milestones with implementation artifacts | 8/8 |
| Milestones accepted/merged | 0/8 |
| P8 contract and offline tool | Added; CI pending |
| Real account plan independently verified | 0 |
| Authoritative subscription usage source connected | 0 |
| Live model/runtime capabilities verified by this P8 tool | 0 |

The 8/8 figure is artifact coverage, not accepted completion or runtime readiness. P1–P7 remain review/merge-gated, with competing P5/P6 drafts to reconcile. P8 does not claim that a real account has been inspected. A private local capture is still required from the operator.

```mermaid
xychart-beta
  title "Phase 12 milestone artifact coverage"
  x-axis ["P1", "P2", "P3", "P4", "P5", "P6", "P7", "P8"]
  y-axis "Artifact coverage (%)" 0 --> 100
  bar [100, 100, 100, 100, 100, 100, 100, 100]
```

Artifact presence is deliberately separated from acceptance and live account evidence.
