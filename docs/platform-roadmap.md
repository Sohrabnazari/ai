# AI Native Software Engineering — integrated roadmap

## Delivery tracks
| Track | Milestones | Purpose |
|---|---:|---|
| Template engineering | F1–F7 (7) | Reusable provider-neutral AI engineering kit |
| Global Brain | B1–B8 (8) | Durable, scoped, provenance-aware knowledge |
| Engineering OS | E1–E9 (9) | Project/task lifecycle, ownership, approvals and evidence |
| Remote AI Hub | H0–H6 (7) | Persistent execution, providers, workers and orchestration |
| **Total** | **49** | |

## Current delivery state
The machine-readable source is [registry/platform-roadmap.json](../registry/platform-roadmap.json).

| State | Count | Share |
|---|---:|---:|
| Merged | 1 | 3.2% |
| Open draft PR milestones | 9 | 18.4% |
| In progress (contract work in PR #13) | 6 | 19.4% |
| Planned | 33 | 67.3% |
| **Total** | **49** | **100%** |

```mermaid
xychart-beta
  title "AI Native roadmap milestones by state"
  x-axis ["Merged", "Draft PR", "In progress", "Planned"]
  y-axis "Milestones" 0 --> 33
  bar [1, 9, 6, 33]
```

These are milestone counts, not effort-weighted completion percentages. B1/B2/E1/E2/B3/E3 are contract-level work on PR #13. B3 ingestion service and E3 distributed scheduler are not implemented. H0 remains planned until real provider and worker runs produce evidence. Phases 2–7 remain six open stacked draft PRs.

## Work added in PR #13
- B1/B2: taxonomy, provenance, source record and knowledge item contracts.
- E1/E2: project, initiative, task and transition contracts.
- B3: immutable ingestion event, idempotency/deduplication and scope-isolation contract.
- E3: ownership claim schema, conflict matrix, lease/fencing and atomic acquisition policy, plus pure path-conflict helper.
- H0: repeatable provider/worker spike protocol and evidence schema; no execution results are fabricated.

## Recommended execution order
1. Review/merge template PRs #1–#6 in dependency order after CI and review.
2. Complete contract review on PR #13.
3. Implement B3 in the Global Brain runtime with storage-adapter and race-condition tests.
4. Implement E3 in Engineering OS with transactional claims and fencing enforcement.
5. Run H0 provider and worker spikes in a real disposable environment.
6. Start H1 control-plane implementation only after H0 yields a defensible provider/worker decision.
7. Keep Hub runtime code and secrets in a separate runtime repository; pin this template kit as a dependency.

## Personal Visibility OS — Phase 10

A new independent capability track is proposed in this review branch. It adds six delivery phases and 18 milestones (V1–V18), covering identity/brand, content, international career opportunities, relationship intelligence, social discovery, and analytics/integration.

The initial draft covers V1–V3 (product/privacy boundary, identity profile contract, and privacy/approval rules). V4–V18 remain planned. This is reusable pack/specification work, not a hosted runtime implementation. See [Phase 10 roadmap](personal-visibility-os-roadmap.md).

The updated machine-readable registry counts 49 milestones across the existing platform tracks and Phase 10. It reports milestone states, not effort-weighted or runtime completion percentages.
