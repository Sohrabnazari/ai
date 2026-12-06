# Capability resolution (W9) and evaluation harness (W7)

Offline contracts for roadmap milestones W9 and W7 in
[agent-intelligence-implementation-plan.md](agent-intelligence-implementation-plan.md). Both are stdlib-only Python
with no network, model call or credential.

| Piece | Path |
|---|---|
| Resolver | `tools/capability_resolver.py` |
| Eval harness | `tools/agent_eval_harness.py` |
| Schemas | `schemas/capability-catalog.schema.json`, `capability-resolution-result.schema.json`, `agent-eval-suite.schema.json`, `agent-eval-run.schema.json` |
| Example catalog | `registry/capability-catalog.example.json` |
| Fixtures | `tests/platform/fixtures/w9-*.json`, `w7-*.json` |
| Tests | `tests/platform/test_w9_w7_capability_eval.py` |

## W9: capability resolver

`resolve(request)` maps each requirement (technology, optional version constraint, optional role, optional provider
capabilities) plus the project stack evidence to: skills, agent profiles, validation profiles and provider support.
It reuses, and does not copy, the W2 profile registry (`agent_profile_registry.check_profile_registry` must pass),
`registry/skills.json` (every catalog skill id must exist there) and the W6 provider compatibility shape.

- **Report only.** The result declares `mutations: none` and has no install or command field; `verify_result`
  refuses any result that gains one. Nothing is installed, fetched or executed.
- **Unsupported is explicit.** Each requirement is `resolved` or `unsupported` with machine-readable reason codes
  (`technology_not_in_catalog`, `not_in_project_stack`, `stack_evidence_not_adopted`, `invalid_project_version`,
  `task_constraint_unsatisfied`, `no_applicable_skill`, `no_active_agent_profile`, `no_validation_profile`, and the
  `provider_*` codes). Anything absent from the registries is unsupported, never guessed.
- **Evidence.** Only `detected` or `declared` stack evidence counts as adopted; `candidate` and `unknown` never do.
- **Skills.** Only `active` skills whose per-technology constraint the project version satisfies are selected.
  Deprecated, draft and out-of-range skills are listed under `rejected_skills` with the reason.
- **Providers.** Support needs a version-range match, `support: supported`, `documented` or `observed` evidence and a
  non-empty evidence ref. Unknown version, out-of-range version, overlapping ranges and unverified claims are unsupported.
- **Version constraints.** Versions are `X`, `X.Y` or `X.Y.Z` (missing parts are 0); prereleases and ranges such as
  `^1`, `~1`, `||` and `1.x` are rejected. Constraints are space-separated comparators (`>=`, `>`, `<=`, `<`, `==`, `=`,
  bare version) that must all hold. Comparison is numeric.
- **Strict inputs.** Ids must already be lowercase without whitespace and are rejected, not normalised. Unknown fields,
  duplicate ids and empty requirement lists are refused. An invalid input is an error; an unsupported capability is a result.
- **Determinism.** Same inputs give the same result and `result_sha256` (also pinned in `w9-golden-cases.json`).
  The result records hashes of the request, catalog, agent profiles and provider registry it used.

## W7: evaluation harness

A suite (`agent-eval-suite`) holds golden and safety tasks across areas w2 to w6 and w9. A **run** is the recorded
per-task observed values of one agent version. The harness only scores and compares recorded data.

- **Metrics are recomputed** from the raw per-task results every time (`score`). A stored `summary` is a claim and a
  mismatch refuses the run, even if the forger recomputed `run_sha256`.
- **Refused:** missing, extra or duplicate task results, a different suite hash, unknown fields, non-canonical ids,
  bad versions, a missing summary or hash.
- **Baselines** are stored by `(agent_id, agent_version, suite_sha256)`, are immutable (no overwrite) and must have no
  safety failures. `find_baseline` re-verifies the store before answering.
- **Comparison** (`compare`) re-verifies both runs, requires the same agent, and reports regressions, safety
  regressions, improvements, still-failing tasks and the pass-rate delta. Verdict is `regression` if any previously
  passing task now fails or if the candidate fails any safety task at all. `verify_report` refuses a report that is
  not exactly the recomputation from the two raw runs.
- **Probes.** A suite task may carry a probe that replays local deterministic repo code (`w9_resolve`,
  `w2_active_profile`), which makes those tasks reproducible. Tasks without a probe (w3 to w6 in the sample suite) are
  recorded-only: the observation must be supplied; none is invented.

## What is NOT delivered

- No live runner: nothing launches an agent, a CLI or a provider. Runs are supplied as data.
- No real model scoring: no model call, no LLM judge, no semantic or quality grading. A task passes only on exact
  equality of observed and expected JSON.
- No latency, token or cost metrics; no statistical treatment of nondeterministic agents (one run per version).
- Hashes give integrity, not authenticity. There is no signature, so someone who can edit a file can also recompute
  its hashes; the harness catches inconsistent and accidental edits, not a determined forger with write access to
  both a run and its baseline store. Signing or CI-held storage is future work.
- The sample suite's w3 to w6 tasks are recorded-only contract statements, not live checks of those registries; only the
  w2 and w9 tasks are replayed from code. W4 retrieval and W5 workflow metrics are not computed here.
- The sample catalog is a small example, not the full technology catalog. Project stack detection (reading manifests
  and lockfiles) is not implemented; the resolver consumes evidence it is given.
- The sample provider registry (`registry/provider-compatibility.example.json`) records almost everything as
  unverified, so most provider-dependent requirements resolve as unsupported until real evidence exists. The fixture
  `w9-provider-compat.json` uses placeholder versions and is not a compatibility claim.
- Not wired into CI or the roadmap state; those files are intentionally untouched here.

## Run

```
python3 -m unittest tests/platform/test_w9_w7_capability_eval.py
python3 tools/capability_resolver.py REQUEST.json
python3 tools/agent_eval_harness.py SUITE.json BASELINE_RUN.json CANDIDATE_RUN.json
```
