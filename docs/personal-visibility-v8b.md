# Phase 10 V8b — read-only profile audit and 30-day experiment planning

## Purpose

V8b is the next step after V10's account-aware planner and V10.5 private inventory capture. It connects an opaque account reference to a manually reviewed profile-audit snapshot, checks current read-only access and any specifically required plan entitlement, then creates a 30-day experiment proposal with weekly checkpoints.

It is an offline evidence workflow, not a live social connector. It does not log in, scrape profiles, read browser cookies, call platform APIs, publish, schedule, message, follow, comment, change profiles, or buy upgrades. No real account is inspected by this PR.

## Account and plan gates

The planner consumes the private inventory created by PV-30. It checks:

- The account reference exists exactly once and its platform matches the audit.
- The account is connected or explicitly available through a manual-only workflow.
- Profile-read and analytics-read access are granted or manual-only; unknown and denied access block the experiment.
- If a premium feature is required, that exact entitlement must be verified in the account's own Billing/Plan UI and remain within the 30-day freshness window. Stale or future-dated evidence is not available.
- The operator has locally confirmed a manual read-only scope for profile and analytics review.
- The audit baseline is captured and contains a platform-native metric whose reporting period ends before the experiment starts.

The tier is included as descriptive evidence only. It is not a direct growth score factor. The existing weighted fit score remains unchanged.

## Local workflow

Capture the social-account inventory first using the V10.5 workflow. Then create a private audit session from one of its opaque account references:

~~~bash
python3 tools/personal_visibility_v8b.py template \
  --inventory "$HOME/.local/state/ai-dev-kit/social-accounts.json" \
  --account-ref acct_linkedin-primary
~~~

After manually reviewing the account's own profile and analytics UI, fill the local session's audit section with a sanitized baseline. Then record the local read-only attestation:

~~~bash
python3 tools/personal_visibility_v8b.py attest \
  --inventory "$HOME/.local/state/ai-dev-kit/social-accounts.json" \
  --session "$HOME/.local/state/ai-dev-kit/profile-audits/acct_linkedin-primary.json" \
  --confirm-manual-read-only-scope \
  --scope profile_read --scope analytics_read
~~~

Validate the evidence, then create one 30-day proposal:

~~~bash
python3 tools/personal_visibility_v8b.py validate \
  --inventory "$HOME/.local/state/ai-dev-kit/social-accounts.json" \
  --session "$HOME/.local/state/ai-dev-kit/profile-audits/acct_linkedin-primary.json"

python3 tools/personal_visibility_v8b.py plan \
  --inventory "$HOME/.local/state/ai-dev-kit/social-accounts.json" \
  --session "$HOME/.local/state/ai-dev-kit/profile-audits/acct_linkedin-primary.json" \
  --objective professional_visibility \
  --metric profile_views \
  --start-date 2026-12-01 \
  --target-growth-percent 10 \
  --stop-decline-percent 20 \
  --require-capability profile_read \
  --require-capability analytics_read \
  --require-entitlement advanced_audience_insights
~~~

The local attestation records the operator's declared read-only scope; it does not authenticate with the provider or grant platform permissions. The account inventory must independently show the relevant access as granted or manual-only.

## 30-day plan contract

Each proposal is scoped to one account, one platform, one objective, and one primary metric. It includes:

- Baseline value, unit, source, and reporting period.
- A target derived from the baseline and a bounded growth percentage.
- A 30-calendar-day window.
- Checkpoints on days 7, 14, 21, 28, and 30.
- Stop conditions for material metric decline, stale/unknown access, platform warnings, or any action requiring external writes.
- Pending human approval and an explicit external-writes-disabled flag.

Metrics remain platform-native. Do not aggregate or compare raw views, impressions, or engagement counts across platforms as if they were equivalent. The plan is a proposal, not a growth guarantee.

## Privacy and safety

- Real inventories, audit sessions, and experiment plans stay outside Git with POSIX mode 0600; newly created parent directories use mode 0700.
- The CLI rejects repository-local private files, symlinked inputs, unverified account references, unknown/denied access, missing baseline metrics, and stale or unverified required entitlements.
- Reports and generated plans contain only opaque account references and selected metric evidence; profile URLs, account labels, handles, credentials, cookies, raw exports, and screenshots are not copied into experiment plans.
- Publishing and engagement remain outside V8b and require a separate exact-payload human approval flow.

Synthetic CI fixture validation is not evidence that a real account has been connected or audited. Real profile audits and measured growth remain 0/1 until the user separately authorizes and supplies the read-only evidence.
