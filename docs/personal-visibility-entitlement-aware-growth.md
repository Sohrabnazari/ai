# Account-entitlement-aware growth planning (Phase 10 / V10)

## Purpose

Build a growth plan from the capabilities the user's existing accounts can actually use. Subscription tier, account eligibility, API authorization, and third-party adapter support are separate facts and must never be conflated.

This repository contains only a schema and synthetic fixture. Real account references, plan details, OAuth scopes, analytics, and evidence belong in the user's private Personal Visibility workspace.

## Required discovery order

1. Inventory only platforms/accounts the user explicitly places in scope.
2. Determine connection state and granted scopes using an authorized integration or user-provided account settings evidence.
3. Read the subscription/plan label from the official account UI or official API. Record the evidence source and capture time.
4. Verify each relevant capability independently: profile analytics, audience insights, search/discovery, scheduling, publishing/API access, profile CTA/features, and available history/usage limits.
5. Cross-check whether the selected adapter supports that capability for that platform and account. A paid platform tier does not grant an API scope, and an adapter's marketing claim does not prove account eligibility.
6. Mark anything not directly evidenced as unknown, not available and not unavailable.

## Evidence and confidence rules

- Verified requires evidence from the official account UI or official API, a capture timestamp, and a private evidence reference.
- User-attested is useful context but is not equivalent to independently verified entitlement.
- Provider documentation describes general product capability, not the user's account entitlement.
- Expired evidence must be refreshed before it drives a recommendation.
- A plan tier is descriptive only. Never infer a feature from labels such as Premium, Business, or Enterprise.
- Unknown limits are not zero. Do not estimate quotas, reach, or history retention without evidence.
- Keep access scopes distinct from subscription entitlements. Read-only access never authorizes a write.

## Growth planning rules

1. Start from the user's objective and an evidence-backed baseline, not a platform's upsell prompts.
2. Generate actions only from verified capabilities and granted scopes.
3. Prefer the lowest-cost available path that can test the growth hypothesis.
4. If a capability is unavailable, propose a supported fallback (manual workflow, native feature, or another already-authorized channel).
5. If a capability is unknown, request evidence or leave the action out of the executable plan.
6. Recommend a paid upgrade only when a specific verified blocker exists, a cheaper alternative is insufficient, and expected value can be tested against a defined metric and time window. Never recommend an upgrade solely because the plan name sounds more capable.
7. Separate recommendations from actions. Publishing, scheduling, profile edits, comments, replies, follows, connection requests, and messages still require exact-payload human approval.

## Growth-plan output

Every plan should include:

- opaque account reference and platform;
- plan tier, verification state, evidence source, and capture time;
- granted access scopes;
- available, unavailable, and unknown capabilities;
- objective, baseline source, metric definition, and reporting window;
- proposed experiment, expected effort/cost, fallback, and success threshold;
- explicit human approval state for any external write.

## Current account-access status

No live social account or subscription tier was available to this repository task. The synthetic fixture deliberately records an unconnected account with unknown plan, capabilities, and limits. This is not a statement about the user's actual LinkedIn, X, GitHub, or blog accounts.

## Phase 10 acceptance gates

- schema and synthetic fixture validate;
- unknown, expired, or user-attested evidence cannot unlock paid-only or write actions;
- account plan tier does not implicitly grant a capability;
- adapter support and account entitlement are checked independently;
- growth plan generation fails closed when required evidence or read scopes are absent;
- a separate user authorization is required before any live account connection or external write.
