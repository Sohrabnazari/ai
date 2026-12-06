# R21 context routing and C16 benchmarking

Status: offline contract layer. Pure Python standard library, no network, no credentials, no model call.
Sources: `docs/provider-routing-implementation-plan.md` (R21), `docs/claude-ultra-efficiency-implementation-plan.md`
and `docs/claude-ultra-efficiency-architecture.md` (C16). Where those are silent the assumption is stated below.

## R21: skill retrieval and scope-safe context routing

Tool: `tools/skill_context_router.py`. Fixture: `registry/skill-context-routing.example.json` (synthetic).
Schemas: `skill-context-routing-fixture`, `skill-context-routing-result`.
Run: `python3 tools/skill_context_router.py [fixture.json]`.

Pipeline, in order:

1. Safety filter. Secret, quarantined, other-project and out-of-scope sources are dropped first. Their ids are
   reported; secret and quarantined ids are redacted to a hash.
2. Retrieval. Integer keyword overlap between the query and each source's keywords, id and description. Score 0
   is `not_relevant`; sources past `top_k` are `top_k`.
3. Compilation. Selected sources go through the existing W4 `compile_context`
   (`tools/agent_intelligence_contracts.py`), which re-checks scope, drops duplicate content and fills the token
   budget. Relevance outranks base priority; ties break on `source_id`.
4. Measurement. Every omission carries its reason and token size. `totals` give candidates, included, omitted,
   tokens included and omitted, and omissions by reason. `context_sha256` hashes the request, ordered included
   items with content hashes, omissions and the W4 package hash.

Invariants (each has a negative test): nothing outside the requested scope or project is included; the token
budget holds; every candidate is included or omitted exactly once; every included item has provenance (kind,
trust, revision, content hash, score, matched terms, tokens); output does not depend on input order; any content,
scope or budget change changes the hash. `check_routing_result` re-verifies a result and rejects tampering.

Reuse: W4 `compile_context`, `check_compile_result`, scope exclusion and token estimate. The result embeds a W4
`compile_result`, which still validates against `schemas/context-compile-result.schema.json`. The older
`schemas/skill-routing-decision.schema.json` is not used or changed.

## C16: controlled benchmark over recorded runs

Tool: `tools/efficiency_benchmark_runner.py`. Fixtures: `registry/golden-task-suite.example.json`,
`registry/efficiency-benchmark-runs.example.json` (synthetic). Schemas: `golden-task-suite`,
`efficiency-benchmark-runs`, `efficiency-benchmark-report`.
Run: `python3 tools/efficiency_benchmark_runner.py [suite.json runs.json]`.

- Input is a golden suite plus already recorded runs (`source` is `recorded` or `synthetic-fixture`; anything
  else is rejected). The tool never calls a model.
- Equivalence is enforced: baseline and optimized must cover the same task ids, the whole suite, with the same
  run count per task, against the same suite id and revision. Unequal sets or sizes raise `BenchmarkError`.
- Quality is integer milli-points (0 to 1000) from weighted checks. Assumption: a run that did not succeed or
  did not verify scores 0.
- Usage aggregation is integer-only and exact (floats, booleans and negatives are rejected). Tokens are summed
  per dimension and in total; duration, rework and human interventions are summed.
- Saving is in basis points of total tokens (integer, floor). It is reported as a win (`claimed_token_saving_bp`)
  only when the optimized arm passes the quality gate: mean quality at or above the threshold, regression against
  baseline within the margin, and every task at or above the per-task minimum. Otherwise the verdict is
  `quality_gate_failed` or `no_saving` and the claimed saving is null; the observed value is still shown.
- The report carries sample size, rework, latency, chart-ready series with fixed ordering, limitations and
  `report_sha256`. `check_report` rejects forged wins and inexact totals. `to_efficiency_benchmark` converts the
  runs into the existing `schemas/efficiency-benchmark.schema.json` shape.

## Checker rules and gate range

- `check_routing_result` with candidates requires every candidate to be included or omitted exactly once,
  secret and quarantined omissions to carry a hashed id, and the result to equal a re-run of the router.
  Duplicates are dropped before `top_k`, so a copy never takes a slot.
- `check_report(report, suite)` recomputes the whole report from the runs embedded in it and the suite, so a
  re-hashed forged report fails.
- Gate range: `min_mean_quality_milli` and `min_task_quality_milli` 500..1000, `max_regression_milli` 0..200.
- Model equivalence: if `model_alias` differs between arms for any task the verdict is `not_attributable` and no
  saving is claimed. The example fixture therefore uses the same model in both arms and varies the context policy.

## Not delivered

- No live retrieval, embeddings or semantic ranking; retrieval is keyword overlap only.
- No real skill index or file reader; candidates are supplied in the fixture.
- No live benchmark runner, effort-level or time-budget experiments, API-adapter versus CLI metrics split, or
  time-to-first-token (the C16 plan rows beyond the recorded-run comparison).
- No dashboard or rendering; chart data only. No statistical significance test.
- Token totals are not prices or allowance units. Fixture values are synthetic and prove nothing about real
  savings or runtime behaviour.
- Registry, roadmap, CI workflow and README wiring are left to the maintainer.
