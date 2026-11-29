# Account entitlement preflight

**Status:** local, read-only preflight contract and utility. It does not sign in, switch accounts, inspect credential files, query private billing APIs, or start a model task.

## Why this exists

The personal toolchain profile already declares provider account slots, but a slot is not proof of an active subscription, a particular plan tier, usable model access, or remaining quota. The preflight separates four facts:

1. **Authentication transport:** subscription/OAuth/API-key/third-party/none.
2. **Plan tier:** manually verified from the provider's own account or usage settings.
3. **Capability evidence:** whether a specific feature is documented and enabled for that tier and current auth transport.
4. **Live allowance:** remaining usage and reset timing, which remain unknown unless a supported provider source explicitly supplies them.

A plan name alone must never be used to infer API credits, remaining quota, model availability, concurrent-session capacity, or the ability to automate a web account.

## Current account-aware operating policy

- Start with the provider accounts already present on the machine. Do not assume another paid subscription exists.
- Record the provider and plan tier only after checking that provider's own account page.
- If the plan is unknown, keep paid capabilities unverified and do not route work to them.
- If the current CLI is authenticated with an API key, classify the transport as API billing; do not treat it as subscription usage.
- Never rotate accounts, pool quotas, extract OAuth/session tokens, or fall back to API billing automatically.
- The available ChatGPT Free account can be used for its interactive Free-plan features. It is not API credit and does not prove Codex CLI access. The public example intentionally does not contain personal account data.
- Claude Code's official `claude auth status --json` exposes authentication status and an `authMethod`, not the user's Pro/Max/Ultra tier or remaining allowance. The plan tier must therefore be verified manually in Claude Settings > Usage; do not infer it from the auth method.

## Claude Code probe

The utility can optionally execute the documented, read-only command:

    python3 tools/account_entitlement_preflight.py \
      --provider claude-code \
      --probe-claude-auth \
      --plan-tier unknown \
      --output ~/.local/share/ai-dev-kit/account-entitlements/claude.json

It invokes `claude auth status --json` with a minimal environment and a short timeout. Only the exit status and allowlisted `authMethod` value are retained. The raw command output, configuration directory, account email, account identifiers, tokens, environment values, and filesystem paths are not written to the report.

Supported auth-method interpretation:
- `claude.ai`: current CLI session uses Claude subscription authentication.
- `api_key` / `api_key_helper`: current CLI session uses API billing credentials.
- `third_party`: current session uses a third-party provider route.
- `oauth_token`: OAuth token detected; subscription-vs-other entitlement remains unclassified.
- `none` or a failed probe: no authenticated subscription capability is established.

The probe is not a plan-tier or quota API. It deliberately does not read `~/.claude` files directly or inspect environment secrets. The CLI itself may read its own local authentication store to answer the status command.

## Manually verify a plan tier

Check the provider's account/usage page and then explicitly attest the tier. Example for a Claude account after checking Settings > Usage:

    python3 tools/account_entitlement_preflight.py \
      --provider claude-code \
      --probe-claude-auth \
      --plan-tier max \
      --plan-source provider-usage-settings \
      --confirm-plan \
      --output ~/.local/share/ai-dev-kit/account-entitlements/claude.json

Example for a ChatGPT Free account (manual declaration; no credential probe):

    python3 tools/account_entitlement_preflight.py \
      --provider chatgpt \
      --plan-tier free \
      --plan-source provider-account-settings \
      --confirm-plan \
      --output ~/.local/share/ai-dev-kit/account-entitlements/chatgpt.json

Do not put account emails, names, subscription IDs, billing details, screenshots, usage exports, tokens, or private paths in the report. The output is created exclusively with mode 0600; existing files are never overwritten.

## Capability resolution

The initial resolver is intentionally conservative:

| Provider / evidence | Subscription coding access | API billing | Remaining quota | Model/parallel capability |
|---|---|---|---|---|
| Claude Free + `claude.ai` | Unavailable | Off | Unknown | Unverified |
| Claude Pro/Max/Ultra + `claude.ai` | Available for Claude Code | Off | Unknown until usage source is read | Unverified per model/session |
| Claude paid tier + API key auth | Unavailable on this CLI session | Off by default | Unknown | Unverified |
| Claude `oauth_token` / third-party | Unverified | Off | Unknown | Unverified |
| ChatGPT Free | Interactive Free features only | Off | Unknown | Codex CLI access unverified |
| Grok / Cursor / Codex without provider-specific live evidence | Unverified | Off | Unknown | Unverified |
| Any provider with unknown tier | Unverified | Off | Unknown | Unverified |

The resolver never treats subscription plan pricing or a token-equivalent estimate as remaining quota. Claude's published plan comparison currently describes Pro, Max, and Ultra usage in relative terms; usage limits are variable and shared between Claude and Claude Code. Verify the live account usage screen before scheduling against it.

## Rollout gates

1. **P1 — local preflight:** run the tool on the workstation, inspect the sanitized JSON, and compare the auth method with the provider UI.
2. **P2 — profile reconciliation:** update only the matching symbolic account slot in the private local profile. Keep unknown accounts disabled.
3. **P3 — policy evaluation:** derive eligible roles/features from verified entitlements. No account switching, quota pooling, or API fallback.
4. **P4 — live capability checks:** separately test model availability, session continuity, usage visibility, and concurrency on a disposable workspace.
5. **P5 — controlled routing:** enable only capabilities with fresh evidence and human-approved budgets.

The public template repository stores schemas, generic examples, and validation only. Real account reports belong outside Git, in private local storage.

## Sources

- Claude CLI reference: https://code.claude.com/docs/en/cli-reference (documents `claude auth status` and the `authMethod` field).
- Claude subscription access for Claude Code: https://support.claude.com/en/articles/11145838-use-claude-code-with-your-pro-max-or-ultra-plan
- Claude plan comparison: https://claude.com/pricing

Recheck official documentation before changing the auth parser or plan-capability mapping.
