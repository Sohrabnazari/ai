# Phase 13 U4 — provider account and usage source availability

**Review date:** 2026-11-29

## Decision

The reviewed official documentation provides account UI paths for recording consumer plan tiers and, for several providers, usage/reset information. It does not document a supported public consumer-account API for reading all of those fields. U4 therefore advances to source research, but **automatic provider account/quota adapters remain blocked**.

This is a source register, not a live account inventory. No account was logged into or queried. The checked-in data contains public documentation references only.

## Provider source matrix

| Provider/product | Plan evidence | Usage evidence | Public account API in reviewed docs | Current adapter mode |
|---|---|---|---|---|
| OpenAI ChatGPT | Settings → Billing | No consumer quota API documented in the reviewed billing page; keep unknown unless the account UI explicitly exposes it | Not documented | Manual UI |
| Anthropic Claude / Claude Code | Claude account billing settings | Settings → Usage; account owner may run Claude Code `/status` locally | Not documented | Manual UI / user-run CLI |
| xAI Grok | Grok billing/settings | Settings → Usage; weekly pool, reset and product breakdown | Not documented | Manual UI |
| Cursor | Cursor billing dashboard; distinguish current X Subscription from legacy plans | X Subscription Usage dashboard or legacy Spending dashboard | Not documented | Manual UI |
| Google Gemini Apps | Google One membership / Gemini subscription settings | Gemini Settings → Usage limits; plan/model limits and optional AI credits | Not documented | Manual UI |

The machine-readable evidence and exact official references are in `registry/account-entitlement-source-matrix.json`.

## Important account and billing distinctions

### OpenAI

ChatGPT billing and API billing are separate. A ChatGPT Free/paid plan must not be inferred from an API organization or API credits. The reviewed billing documentation provides a user-facing Billing settings path, not a documented public consumer plan/usage API.

### Anthropic

The account owner can inspect Claude plan/usage information in the official account UI and use Claude Code's local `/status` command. This is an operator-run local observation, not a remote account API. Anthropic's legal guidance restricts third parties from collecting or intermediating Claude subscription credentials. Do not inspect OAuth stores, browser cookies, or session tokens, and do not proxy subscription authentication.

### xAI and Cursor

The current X Subscription shares a weekly included usage pool across Grok and Cursor. Cursor also documents legacy plan pools with different accounting windows. Do not create two independent balances for one shared pool. Extra Usage Credits, prepaid credits, and third-party model API charges must remain separate from included subscription usage.

### Google

Gemini Apps exposes usage limits in its own Settings UI. Limits vary by plan, model and feature and may change. Google AI credits can provide additional usage after the base limit; they must be represented separately from included subscription allowance. Gemini Developer API pricing is a separate product and is not proof of Gemini Apps plan entitlement.

## Adapter eligibility

A provider-specific adapter may be implemented only after all of the following are established:

1. The provider documents a supported account/usage interface for the exact consumer product.
2. Provider terms permit the intended read-only use.
3. The account owner explicitly authorizes the connection.
4. Freshness, reset windows, source provenance and confidence are defined.
5. Raw identity and credentials remain in the provider's native local authentication flow.
6. Local-private storage, redaction and provider-specific tests exist.

Until then:
- U6 may record plan details the account owner manually observes in the official UI.
- Quota remains `unknown` unless the owner supplies a clearly sourced observation accepted by the existing policy.
- Unknown/stale quota continues to block dispatch and requires human review.
- No undocumented endpoint, private-page scraping, credential extraction, account switching, quota pooling, API fallback, or automatic upgrade is allowed.

## Phase 13 progress

Phase 13 has **6 work packages (U1–U6)**. U1–U3 and U5–U6 have contract/tooling artifacts. U4's source-review subphase now covers **5/5 provider products**, but supported automatic account APIs/adapters remain **0/5** and live account verification remains **0**. U4 is not complete.

~~~mermaid
xychart-beta
  title "U4 source research and adapter evidence"
  x-axis ["Official source reviews", "Supported API adapters", "Live account verification"]
  y-axis "Providers" 0 --> 5
  bar [5, 0, 0]
~~~

The chart counts reviewed provider products, not connected accounts, runtime readiness, or successful dispatches.
