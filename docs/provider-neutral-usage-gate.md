# Phase 13 Q5 follow-up — provider-neutral usage gate

**Status:** Contract, offline evaluator, synthetic fixture and regression suite proposed in this branch. No live provider account or quota was queried.

## Why this is the next task

The Phase 13 account inventory, local discovery/capture, official source matrix and capacity calculator are already implemented. The current P8/P7 capacity adapter is deliberately Claude Code-only because its P7 input is the Claude-specific usage-gate schema. Its documentation explicitly blocks Grok, OpenAI, Cursor and Google until a provider-neutral usage-gate contract exists.

This follow-up closes that contract gap without creating another account inventory, plan catalog, usage ledger, provider router or quota adapter. P8 remains the source of account identity, plan and authentication. The usage gate is run-scoped. P13 remains the capacity authority.

## Scope

- Normalize provider usage observations for ChatGPT, Codex, Claude/Claude Code, Grok, Cursor and Gemini Apps.
- Preserve the provider's native window (five-hour, weekly, monthly, daily, feature-specific, or unknown); never compare raw units across providers.
- Preserve source and confidence separately. A manually transcribed account UI observation is operator-attested or observed, not authoritative.
- Permit continue only for a fresh, authoritative available signal from a documented provider API or provider CLI and subscription/included billing.
- Treat unknown, unavailable, stale, future-dated, estimated or operator-attested availability as needs-human.
- Pause on near-limit or limit-reached observations; no automatic resume.
- Keep API-metered, managed workspace and local execution separate from subscription allowance.
- Represent a shared pool by an opaque shared_pool_ref only. In particular, Grok and Cursor on the current X Subscription can point to the same weekly pool. The reference does not authorize aggregation, pooling, parallel dispatch or quota transfer.

## Provider source reality

The official-source register in registry/account-entitlement-source-matrix.json reviewed five consumer products and found no documented public consumer account API for reading all plan and usage fields. Consequently, the synthetic fixture demonstrates the contract only; it does not claim that Grok has a supported provider CLI usage source. Production evidence remains blocked until the source matrix is updated with a documented interface and terms. The default for ChatGPT, Grok, Cursor and Gemini remains manual UI observation with non-authoritative confidence; Claude Code /status is an owner-run local observation and must be assessed against its exact documented fields.

## Data contract and policy

The JSON Schema is schemas/provider-usage-gate-decision.schema.json. The standard-library evaluator is tools/provider_usage_gate.py.

Input contains:
- provider/product and opaque local account alias;
- billing mode;
- run/task/attempt identifiers;
- usage state, source, confidence, availability, native window and observation timestamp;
- optional remaining ratio/reset time and an opaque shared-pool reference;
- explicit fail-closed policy and privacy assertions.

The evaluator does not accept plan tier as evidence of remaining usage. A premium plan may choose a workload band in the capacity layer, but it does not make usage available or increase concurrency. API credits, token counts, model prices and CLI installation are not subscription quota.

Example:

```bash
python3 tools/provider_usage_gate.py tests/platform/fixtures/provider-usage-gate.synthetic.json --now 2026-12-02T12:15:00Z
python3 tests/platform/test_provider_usage_gate.py
```

The sample is synthetic. It uses a fictional authoritative Grok CLI signal solely to exercise the schema/evaluator path; it is not a claim about xAI's currently documented interfaces. Replace it with unknown until an official supported source is established.

## Phase and progress

Phase 13 retains **6 canonical work packages (Q1–Q6)**. This is a Q5 capacity/usage-gate follow-up, not a seventh top-level work package.

| Measure | Before this branch | Proposed after this branch |
|---|---:|---:|
| Q1–Q6 work packages with artifacts | 6/6 | 6/6 |
| Q1–Q6 accepted complete | 0/6 | 0/6 |
| Q5 capacity sub-items with artifacts | 8/8 | 9/9 |
| Q5 P8 + usage + capacity integration adapter | 0/1 | 1/1 |
| Q5 provider-neutral usage-gate contract | 0/1 | 1/1 |
| Live provider account verifications | 0 | 0 |
| Verified provider-neutral usage adapters | 0/5 | 0/5 |
| Live capacity/concurrency verifications | 0/7 | 0/7 |

Artifact coverage is not production completion. The new contract is implemented offline; live account, usage-source and dispatch verification remain zero.

```mermaid
xychart-beta
  title "Phase 13 Q5 follow-up delivery"
  x-axis ["Q5 artifacts before", "Q5 artifacts after", "Live provider adapters"]
  y-axis "Items / providers" 0 --> 8
  bar [7, 8, 0]
```

```mermaid
xychart-beta
  title "Phase 13 runtime evidence remains pending"
  x-axis ["Account verified", "Usage adapter verified", "Capacity verified"]
  y-axis "Verified providers / checks" 0 --> 7
  bar [0, 0, 0]
```

## Safety and acceptance criteria

- [x] Provider-neutral, run-scoped usage decision contract.
- [x] Explicit source/confidence/freshness distinctions.
- [x] API billing separated from subscription/included allowance.
- [x] Shared X pool represented once by reference; no aggregation semantics.
- [x] Unknown, stale and non-authoritative evidence fails closed.
- [x] Synthetic fixture and regression coverage.
- [ ] Update source register only after a provider documents a supported read-only interface and terms.
- [x] Integrate the provider-neutral contract into a separate P8 + Q5 + P13 adapter; preserve the Claude-specific P7 compatibility path.
- [ ] Verify real accounts locally with operator authorization; keep all real snapshots outside Git.
- [ ] Live dispatch, concurrency canaries and scale-up require explicit operator approval.

No credentials, cookies, account IDs, emails, private account HTML, raw usage exports, account switching, quota pooling, API fallback or automatic upgrades are implemented.


## P8 + Q5 + P13 integration

The follow-up adapter is `tools/provider_usage_capacity_adapter.py`. It joins, for one account and one task attempt:

1. P8 account snapshot — account alias, authentication, subscription, verified plan, and separately evidenced `parallel_sessions` capability.
2. Q5 usage evidence — provider/product, account alias, run/task/attempt, billing mode, native usage window, source, confidence and freshness.
3. P13 capacity evidence — provider-specific runtime probe, published concurrency limit when documented, operator enablement and operator cap.

The adapter creates an ephemeral P13 evaluation view; it does not persist another account inventory or usage ledger. It calls the existing provider-neutral Q5 evaluator and P13 capacity calculator. Every result remains `dispatch_authorized=false`; P9 remains the dispatch authority.

**Premium-tier rule:** plan tier is displayed and can select an existing provider-specific workload band, but it does not establish remaining quota, parallel-session entitlement, or concurrency. Scaling requires a separately verified P8 `parallel_sessions` capability, current authentication/subscription, a source-matrix-approved authoritative usage source, a passed runtime probe, and P13 operator/policy gates. Free, unknown, generic-paid and unverified plan records cannot scale.

### Provider-source gate

The adapter reads `registry/account-entitlement-source-matrix.json`. A provider is not treated as automated merely because an input claims `provider_cli` or `official_account_api`. The matrix must explicitly graduate that product to `provider_cli_verified` or `official_api_verified`, with matching method and authoritative confidence.

At this branch's starting point, all five consumer products are `manual_capture_only`. Therefore **all real-provider capacity decisions remain blocked** until a supported source is documented, terms are reviewed, and the registry is deliberately updated. The test suite uses an in-memory, test-only source-matrix promotion to exercise the positive path; it does not change the checked-in source registry or claim a real adapter.

### Integration acceptance state

| Gate | State |
|---|---|
| P8 + Q5 + P13 join contract | Implemented in this branch |
| Explicit parallel-session entitlement required | Implemented |
| Source registry required before automated usage trust | Implemented |
| Provider-native windows preserved in Q5 decision | Reused |
| Free/unknown/unverified plan cannot scale | Implemented |
| API-metered usage cannot consume subscription capacity | Implemented |
| Dispatch remains P9-owned | Enforced |
| Live provider usage adapters verified | 0 / 5 |
| Real account snapshots inspected | 0 |
| Live capacity canaries | 0 |

This is offline integration coverage, not evidence that an account is connected or has a premium entitlement.
