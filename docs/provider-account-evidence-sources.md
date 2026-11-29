# Provider account and usage evidence sources

## Purpose and boundary

This catalog identifies the official account surfaces an operator can use to confirm a provider plan and current usage. It is a source map, not a live account connector.

The public repository does not log in, scrape billing pages, read browser profiles, inspect credential stores, call undocumented endpoints, or collect real account data. The AI Coding Hub runtime may add an adapter only after the provider documents a supported interface and its terms, scopes, freshness, and returned fields have been reviewed.

A plan label is not an entitlement decision. Keep these facts separate:

1. **Plan evidence:** the provider's displayed subscription or seat label.
2. **Authentication evidence:** whether the supported provider login is active.
3. **Capability evidence:** whether the exact model, tool, or feature is enabled and runtime-tested.
4. **Usage evidence:** the provider's current allowance, usage window, and reset.
5. **Billing mode:** included subscription usage, credits/top-ups, API-metered usage, or local execution.

Never infer remaining allowance, model access, or concurrency from a premium plan name. Unknown or stale usage blocks dispatch under the existing Phase 11/Phase 12 policies.

## Reviewed source matrix

| Provider | Plan evidence | Usage evidence | Machine-readable status |
|---|---|---|---|
| OpenAI / ChatGPT / Codex | ChatGPT Settings → Billing | Settings → Usage; Desktop may show Usage & billing | No supported consumer account/usage API documented in this catalog |
| Anthropic / Claude | Claude account plan/billing settings | Settings → Usage; session and weekly limits | claude auth status is auth-only; it does not prove plan or quota |
| xAI / Grok | Grok billing settings | Settings → Usage; shared weekly pool and reset | No supported consumer account/usage API documented in this catalog |
| Cursor | Cursor billing dashboard or X Subscription billing | Legacy Spending tab, or grok.com/dashboard for X Subscription | No supported consumer account/usage API documented in this catalog |
| Google / Gemini | Gemini Apps / Google One plan management | Gemini Apps Settings → Usage limits | No supported consumer account/usage API documented in this catalog |

The machine-readable source of truth is [provider-account-evidence-sources.json](../registry/provider-account-evidence-sources.json). The registry records source locations and limitations, not any user's plan.

## Provider-specific interpretation

### OpenAI

Use the ChatGPT billing surface to record the plan label and subscription status. Use the Work/Codex usage surface for remaining allowance and reset information. ChatGPT subscription billing and API platform billing are separate; API credits must not be counted as ChatGPT or Codex plan allowance.

Official sources:
- [Manage ChatGPT and API billing](https://help.openai.com/en/articles/9039756-managing-billing-for-chatgpt-and-the-api-platform)
- [Review Work and Codex usage](https://help.openai.com/en/articles/20001478-reviewing-work-and-codex-usage-and-using-personal-analytics-in-chatgpt-desktop)
- [Understand ChatGPT and Codex usage limits](https://help.openai.com/en/articles/20001625-understanding-chatgpt-and-codex-usage-limits)

### Anthropic

Use the account plan/billing surface for the plan label and Settings → Usage for the current session and weekly usage windows. Claude, Claude Code, and Claude Desktop can draw from the same usage limits. Usage credits are not Anthropic API credits.

The documented command claude auth status returns JSON by default. Retain only the authentication method and coarse exit status; discard the configDirectory field and all raw output. It is not evidence of the subscription plan, model entitlements, remaining quota, or reset time.

Official sources:
- [Claude usage and length limits](https://support.claude.com/en/articles/11647753-how-do-usage-and-length-limits-work)
- [Claude Max plan](https://support.claude.com/en/articles/11049741-what-is-the-max-plan)
- [Claude Code CLI reference](https://code.claude.com/docs/en/cli-reference)
- [Claude usage credits](https://support.claude.com/en/articles/12429409-manage-usage-credits-for-paid-claude-plans)

### xAI / Grok

Use Grok billing settings to record the exact product/plan label. Settings → Usage displays the weekly usage pool, product breakdown, and reset. Extra usage credits/top-ups must remain a separate billing field from included subscription usage.

Official sources:
- [Grok consumer FAQ](https://docs.x.ai/grok/faq)
- [Grok plans and pricing](https://x.ai/pricing)

### Cursor

Record whether the account is on a legacy Cursor plan or The X Subscription; their usage models differ. The X Subscription shares included weekly usage across supported Grok and Cursor surfaces. Legacy Cursor plans use separate usage pools. Third-party models in Cursor are not included in the X Subscription pool and may be billed separately at API list prices.

Official sources:
- [Cursor usage and limits](https://prod.cursor.com/help/models-and-usage/usage-limits)
- [Cursor billing and overages](https://prod.cursor.com/help/account-and-billing/overages)
- [Cursor pricing](https://cursor.com/pricing)

### Google / Gemini

Use the account's Google AI plan management surface for the plan label and Gemini Apps Settings → Usage limits for account-specific usage. Purchased AI credits are a separate extra-usage mechanism and must not be added to included plan allowance.

Official sources:
- [Manage a Google AI plan and AI credits](https://support.google.com/gemini/answer/14517446?hl=en-Documentation)
- [Gemini Apps limits and feature availability](https://support.google.com/gemini/answer/16275805?hl=en-MP)

## Evidence capture rules

For each observation, store only:
- A user-defined opaque account alias.
- Provider and product surface.
- Provider-displayed plan label, normalized tier, and evidence source/confidence.
- Authentication state and timestamp, without account email or identifier.
- Exact model/feature evidence, separate from plan tier.
- Usage window, observed remaining percentage/state, reset timestamp, and source.
- Observation timestamp and a local evidence reference/digest if needed.

Do not store account emails, provider account IDs, cookies, OAuth/session tokens, API keys, raw browser data, raw usage exports, or unredacted CLI output. Populated account inventories remain local-private.

## Adapter gate

A provider-specific machine adapter may be implemented only when all of the following are true:

1. The provider documents the exact CLI/API interface for the consumer subscription product.
2. The interface exposes the specific fields needed; authentication status alone is not enough.
3. The provider's terms permit the intended access and polling frequency.
4. Returned data can be reduced to the schema without persisting account identifiers or credentials.
5. Freshness and failure behavior are explicit; missing or stale data maps to unknown.
6. Contract tests use synthetic responses, and live tests require explicit user authorization.

No undocumented/private endpoint, browser-cookie scraping, credential extraction, or account switching is permitted.

## R3.4 progress

| Deliverable | State |
|---|---|
| Official UI source catalog for five providers | Added in this PR |
| Auth-only Claude CLI probe boundary | Documented; reuses existing preflight contract |
| Supported consumer account/usage APIs | None documented in this catalog |
| Provider-specific machine adapters | Planned; do not infer support from UI availability |
| Live account checks | Not run |

R3.4 is **in progress**: source discovery is documented for 5/5 providers; machine adapter verification is 0/5. R3.5 runtime refresh/integration and R3.6 live smoke/evaluation remain planned.

## Validation

Run:

~~~bash
python3 tools/validate_account_evidence_sources.py
python3 -m unittest discover -s tests/platform -p 'test_account_evidence_sources.py' -v
~~~

The validator checks only the committed public source catalog. It never connects to a provider account.
