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
| Q5 capacity sub-items with artifacts | 7/7 | 8/8 |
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
- [ ] Integrate the new contract into the P13 capacity adapter after a separate review; do not silently reinterpret existing Claude P7 decisions.
- [ ] Verify real accounts locally with operator authorization; keep all real snapshots outside Git.
- [ ] Live dispatch, concurrency canaries and scale-up require explicit operator approval.

No credentials, cookies, account IDs, emails, private account HTML, raw usage exports, account switching, quota pooling, API fallback or automatic upgrades are implemented.
