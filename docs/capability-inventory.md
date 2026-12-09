# Capability inventory

Assessed 2026-12-09 from this repository. The machine-readable record is [`registry/capability-inventory.json`](../registry/capability-inventory.json). Status means the artifact in this distribution repository: **complete** is a validated contract or catalog, **partial** is present but not the runtime exit, **missing** is not implemented here.

Open pull requests #343, #344, and #345 cover video editing and gaming content. This inventory does not change those areas.

## Existing and missing

| ID | Area | Status | Roadmap | Evidence |
|---|---|---|---|---|
| `b3-ingestion-contracts` | Brain ingestion | partial | B3 | `docs/brain-ingestion-contract.md`, ingestion event and receipt schemas |
| `b3-live-ingestion-service` | Brain ingestion | missing | B3 | Proposal. The live service stays outside this repository. |
| `e3-ownership-leases` | Agent workflows | partial | E3 | `docs/engineering-ownership-contract.md` |
| `e3-distributed-scheduler` | Agent workflows | missing | E3 | Proposal. Lease enforcement belongs to the Engineering OS runtime. |
| `h0-experiment-protocol` | Agent workflows | partial | H0 | `docs/h0-validation-plan.md` |
| `h0-live-experiments` | Agent workflows | missing | H0 | Proposal. Needs a real provider and worker host. |
| `w5-feature-delivery` | Agent workflows | complete | W5 | `packs/agent-intelligence/workflows/feature-delivery.json` |
| `w5-incident-triage` | Agent workflows | complete | W5 | `packs/agent-intelligence/workflows/incident-triage.json` |
| `w5-memory-promotion-workflow` | Agent workflows | missing | W8, E9 | Proposal. Must reuse Brain ingestion and reviewed promotion. |
| `w9-capability-resolver` | Agent workflows | partial | W9 | `tools/capability_resolver.py` and its golden tests. Roadmap text still says Planned. |
| `w9-language-support-matrix` | Multi-language | complete | W9 | `registry/language-support-matrix.json` |
| `language-service-starters` | Multi-language | missing | W9 | Proposal. Starters need the template availability gate. |
| `w7-evaluation-harness` | Agent workflows | partial | W7 | `tools/agent_eval_harness.py` |
| `pack-catalog-doc` | Documentation | complete | B7 | `packs/README.md` matches `registry/packs.json` |

## What this pass changed

- Language support is a registry, not only a prose table. C#, Swift/iOS, Dart/Flutter, data/ML and DevOps are `skill_available`. Kotlin, Rust, Ruby and Elixir stay candidates. See [the support matrix](application-technology-support-matrix.md).
- Agent workflows gain a read-only incident triage DAG. It observes, explores, plans, and hands off. It does not implement.
- The pack catalog lists every registered pack. Production engineering is registered.

## Proposals left unimplemented

1. **Live Brain ingestion (B3).** Keep using the immutable event and receipt contracts. Build the service in the Brain runtime with private storage and scope checks before deduplication.
2. **Distributed ownership scheduler (E3).** The lease contract is enough here. Enforcement needs worker fencing in the Engineering OS.
3. **Live H0 experiments.** Run the existing protocol on a host and record the decision. Do not infer provider compatibility from documentation.
4. **Language service starters (W9).** A Go, Laravel, Python, Java, C#, or mobile starter is justified only with a version baseline, generated project, contract tests, installer dry-run, and review. The matrix must not be promoted to target-verified by the starter's existence alone.
5. **Memory promotion workflow (W8, E9).** Add it only as a consumer of B3 ingestion and B6 review. Do not create a second memory store.

Validators: `python3 tests/platform/validate_language_support.py`, `python3 tests/platform/validate_agent_workflows.py`, and `python3 tests/platform/validate_capability_inventory.py`.
