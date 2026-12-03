# Routing and efficiency contracts (R19, C12-C15)

Status: offline contract layer. Pure Python standard library, no network, no credentials, no provider call.
Source of the milestone titles: `registry/platform-roadmap.json` (R19, C12, C13, C14, C15). The narrative docs
(`cost-aware-multi-provider-agent-routing.md`, `claude-ultra-efficiency-architecture.md`,
`claude-ultra-efficiency-implementation-plan.md`, `ownership-concurrency-policy.md`) define the behaviour
used here. Where those docs are silent, the contract is kept minimal and the gap is stated below.

Module: `tools/routing_efficiency_contracts.py`. Policy: `registry/routing-efficiency.example.json`.

## Reuse

Nothing existing was edited. The module loads these at runtime:

- `tools/provider_usage_gate.py`: billing mode, usage source and confidence vocabularies, `parse_time`
  (timezone required), and `reject_private` (credential-like fields).
- `core/contracts/ownership.py`: `normalize_repo_path` and `claims_conflict`, segment-aware, so `src/ui`
  overlaps `src/ui/Button.tsx` and not `src/uikit`.
- `registry/claude-routing-policy.json`: risk floors (high and critical resolve to `advanced`) and the default
  worker cap (`max_concurrent_workers`, 2).

## Deliverables

### R19: task classification and provider/model routing

`classify_task` maps `kind`, `size`, `risk`, `needs_write` and `context_size` to a tier (`lightweight`,
`standard`, `advanced`). The kind table, the size and context bumps, and the risk floor are applied and each
step is recorded in `matched_rules`. Unknown kinds, sizes, risks or fields raise. Nothing is defaulted.

`route_task` evaluates every provider and model in the registry against ordered gates. The first failing gate is
the rejection reason. Among the candidates that pass, the cheapest by `cost_rank` wins. The result is always
returned: `routed` or `blocked`, the rejected candidates with reasons, and an explanation. A `blocked` result
is returned rather than raised.

Rejection reasons: `billing_unknown`, `api_billing_not_allowed`, `entitlement_unknown`, `entitlement_denied`,
`capability_unverified`, `tier_below_required`, `context_too_small`, `write_not_supported`.

### C12: usage ingestion and allowance reconciliation

`reconcile_usage` ingests events (`event_id`, `provider`, `model`, `billing_mode`, `timestamp`, `input_tokens`,
`output_tokens`, `cache_read_tokens`, `cache_write_tokens`) and gates them against one allowance window.

- A bad event is rejected alone: missing, negative, boolean, float or non-finite numbers, unknown or content
  fields (prompt, response, transcript and similar), credential-like fields, or a naive timestamp. The batch
  continues.
- `event_id` must have no leading or trailing whitespace, and event keys must be strings. Deduplication is
  case-insensitive (casefold).
- The first valid occurrence of an `event_id` counts. Later repeats are ignored and counted. A repeat whose
  content differs is also counted as a conflict.
- Only events matching the allowance provider and `billing_mode`, inside `[window_start, window_end)`, count.
  API-metered events never count toward a subscription allowance.
- Output: remaining units, utilization, burn rate per hour, projected exhaustion time, and a decision of
  `allow`, `warn` or `block`. Warn is at `warn_utilization` (inclusive). Block is at `block_utilization`
  (inclusive). A projection that exhausts before the window ends warns.
- When remaining units reach zero or below, the reason `allowance_exhausted` is added and the decision is
  `block`. `remaining_units` can be negative when usage is over the limit.
- Fail closed. A missing allowance, a missing total, an `unknown` source or confidence, a stale or future
  observation, a window that has not started, or a closed window each blocks.

Units are weighted token workload. They are not a provider quota measurement. The allowance must come from a
declared source with provenance. Token counts are never used to infer remaining quota.

### C13: explainable Claude routing

`route_claude` returns an alias (`haiku`, `sonnet`, `opus`), an effort level (`low`, `medium`, `high`), and an
explanation. Aliases come from the `claude-code` provider in the registry. No model ID is hardcoded, and
`resolved_model_id` is always null until runtime verification.

- An unsupported requested alias, or an unsupported current alias, returns `blocked`. There is no provider
  switch.
- A requested alias whose tier is below the risk floor (high and critical resolve to `advanced`, from
  `claude-routing-policy.json`) returns `blocked`, with the reason in the explanation. This matches `route_task`.
- Mid-session upgrade guard: if the session is mid-session and the prompt cache is warm, an upgrade to a higher
  tier is `refused` and the current alias is kept. The exception is an explicit `saving_claim`
  (`estimated_saving_usd`, `cache_rebuild_cost_usd`, `justification`) whose saving is strictly above the rebuild
  cost.
- Downgrades are not gated. The docs speak only to upgrades.

### C14: prompt-cache optimization advice

`analyze_prompt_cache` takes turns (`timestamp`, `prefix_id`, `prefix_tokens`, `context_tokens`) and a TTL that
is an input, not a constant. It reports, per turn, `cold_write`, `hit`, `miss_idle_gap` or
`miss_prefix_changed`, plus the expected hits and misses, the expected cache read and write tokens, and every
idle gap.

- A gap exactly equal to the TTL is a hit. A longer gap is an idle gap and a miss.
- A changed `prefix_id` is a miss, even within the TTL.
- Recommendation: `clear` at or above `clear_at_tokens`, `compact` at or above `compact_at_tokens`, else `none`.
  Only the final turn's context is compared.
- Advice only. Nothing is compacted, cleared or sent.

### C15: subagent orchestration batch plan

`plan_subagent_batches` groups tasks (`id`, `owner_files`, `access`, `side_effects`) into batches of at most
`max_concurrency`, which defaults to 2 and must lie between 1 and the registry `hard_max` (3).

- Tasks in one batch never conflict. Conflicts are: owner paths that overlap under their access modes
  (`exclusive_write` conflicts with any overlap, `shared_read` with another `shared_read` does not), a shared
  side-effect key (lockfile, migration, port), or unknown ownership.
- Owner paths must have no leading or trailing whitespace, in the path or any segment. Comparison is
  case-insensitive (casefold). Side-effect keys are trimmed and casefolded before comparison.
- Unknown ownership is an empty or null `owner_files`. Such a task runs alone and is never grouped.
- `depends_on` is rejected, not ordered, unless it is absent, null, or an empty list. A sequence must be laid out by the caller.
- Ordering is deterministic (input order, first fit per round). Each round places at least one task, so the
  plan terminates. Every deferral records its reason and what it was blocked by.

## Schemas

- `schemas/task-classification.schema.json`: the R19 route decision.
- `schemas/usage-reconciliation.schema.json`: the C12 reconciliation report.
- `schemas/subagent-batch-plan.schema.json`: the C15 batch plan.

C13 and C14 outputs have no schema because the milestone text does not require one. Their shape is covered by
tests.

## Invariants

1. An unverified provider or model is never chosen, even when API billing is allowed.
2. Unknown or denied entitlement excludes the candidate. Unknown billing excludes the candidate.
3. API-metered routing needs an explicit `allow_api_billing=True`. There is no silent subscription-to-API
   fallback.
4. Unknown enum values and unknown fields raise. Nothing is defaulted.
5. Usage: duplicate event IDs are ignored; negative, missing or non-numeric values are rejected per event;
   API-metered events are excluded from the subscription allowance.
6. Missing or unverified allowance blocks. Token counts never infer remaining quota.
7. Model aliases only. `resolved_model_id` stays null.
8. Mid-session upgrades into a warm cache are refused unless an explicit saving exceeds the rebuild cost.
9. Cache advice is pure. Inputs are not mutated.
10. Batches never place overlapping owners, shared side-effect keys or unknown owners together. The
    concurrency cap is respected.

## Tests

`tests/platform/test_routing_efficiency_contracts.py`: 103 unittest tests covering the invariants above and the
failure paths. The schema-validation tests run when `jsonschema` is importable and are skipped otherwise.

Run: `python3 -m unittest tests/platform/test_routing_efficiency_contracts.py`

## Not included

- No live provider call, no model invocation, and no credential handling.
- No real usage ingestion. There is no transcript, hook or export reader, and no usage data is read or
  committed. Events are supplied by the caller.
- No dashboard, analytics or benchmark runner (C16 and C17 are separate milestones).
- No subagent process, scheduler, lease service or worktree creation. The batch plan is advisory. Enforcement
  stays in the ownership contract.
- No escalation policy, retry classification, or downgrade gating.
- No validated provider prices. `cost_rank` is an ordinal, not a price.
- No CI wiring. `.github/**` was not edited, so the new test file is not in the workflow. Adding it is a
  follow-up.

## Gaps and open questions

- `docs/platform-roadmap.md` has no R19 or C12-C15 detail rows. Only the titles exist in
  `registry/platform-roadmap.json`. The contract is minimal where the docs are silent.
- The cache TTL, the cache thresholds, the allowance total, the weights and the thresholds in the example
  registry are synthetic or operator assumptions. They are not verified provider facts.
- Whether cache reads count against the subscription allowance is unknown. The example weights count them in
  full, which is conservative. Operators should set this from the native source.
- Symlink escapes are not rejected by the pure path normaliser. Paths are checked lexically only. A caller that
  needs filesystem safety must resolve paths itself.
- Case-insensitive filesystems are handled by casefold comparison of the strings. The filesystem itself is
  never read.
- Depends-on ordering, provider-side model IDs, and the native allowance source are not defined here.
