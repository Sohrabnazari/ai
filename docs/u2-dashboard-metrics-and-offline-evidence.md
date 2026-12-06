# U2 dashboard metrics and offline M4, P6, D2 evidence

Offline only. No network, no credentials, no real account, session or server.

## U2: dashboard data contract and metrics generator (no UI)

- `tools/dashboard_metrics.py`: `build_dashboard(data, generated_at, scope)` and `validate_dashboard`. CLI: `python3 tools/dashboard_metrics.py input.json --generated-at <iso> [--project p] [--area a]`.
- `schemas/dashboard-metrics.schema.json`: the output contract.
- Progress, status counts and area progress come from `tools/derive_progress.py` and `registry/progress-weights.json`; done gates come from `tools/verification_gate.py`. Nothing is reimplemented.
- Metrics: `progress.overall`, `status.counts`, `progress.areas`, `verification.health`, `agent.activity`, `approval.queue`, `cost.usd`.
- Every metric exposes `timestamp`, `scope`, `formula_version` and `denominator` (value plus description), per the dashboard metric contract in `docs/platform-api-and-storage-contracts.md`.
- Invariants (tested, with negative cases): progress is derived and agent-written percentages (`reported_percent`, `progress`, `percent_complete`) are ignored and listed; failed and cancelled tasks stay in the denominator unless an audited scope change removes them; the timestamp is an input, so the same input (in any task order) gives identical output; input is not mutated.
- Scope: `project` and `area` filter tasks, executions, approvals and usage events; a record lacking the filtered key is excluded (usage events without an `area` never count toward an area scope). `cost.usd` de-duplicates by provider request id taking the maximum cost, so it does not depend on input order.
- `progress.overall` weights a done/accepted task that fails the verification gate as `verification`; `progress.status_weighted` is the same formula on recorded statuses only. Status counts show recorded statuses.
- Not delivered: any UI, live data source, persistence, or the authoritative project/task store. The milestone "dashboard renders authoritative data" stays open until a renderer reads this document.

## M4, P6, D2: evidence schema, validators, adapter interfaces

Shared pieces: `schemas/offline-evidence-report.schema.json`, `tools/offline_evidence.py`, fixtures `tests/platform/fixtures/evidence-{m4,p6,d2}.synthetic.json`.

Rules enforced by `validate_report` (and the schema): every fixture carries `live evidence: not collected` and `synthetic: true`; a report claiming `live_evidence.status = collected` must carry `capture_ref`, `capture_sha256` and `captured_at` and must not be synthetic; without live evidence every result must stay `not_run`, quota values must be null, and import status must be `not_run`; credential-like keys (case and separator insensitive) and credential-shaped values are rejected; for non-live reports every quota field (remaining, used, limit, percent_remaining, reset) must be null; malformed input raises `EvidenceError`; D2 `dsl_path` must be under `packs/dify-workflows/workflows/` and end in `.dsl.json`, and the placeholder `dify_version` 1.0.0 is an error on any collected report.

| Milestone | Delivered here | Already in the repository | Not delivered (stays open) |
|---|---|---|---|
| M4 official provider account and quota sources | `QuotaSourceAdapter` interface, recorded adapter, `m4_quota_source` report rules (a plan label is never quota; only official API or CLI status may carry a value, and only with live evidence) | Account probes (`tools/provider_account_probes.py`), usage and capacity join (`tools/provider_usage_capacity_adapter.py`) are untouched | Real official adapters, real account or quota capture |
| P6 Claude Code runtime compatibility and session evidence | `SessionEvidenceCollector` interface, `p6_session_evidence` report with per-capability results | CLI compatibility snapshot (`tools/claude_cli_compatibility.py`, `schemas/claude-cli-compatibility-evidence.schema.json`) and runtime evidence schemas | Any real Claude Code session run or captured transcript evidence |
| D2 version-pinned Dify workflow prototypes | `DifyPrototypeRunner` interface, `d2_dify_prototype` report: exact pinned Dify semver (no floating tags), DSL version and sha256 checked against `packs/dify-workflows/workflows/*.dsl.json` | The four DSL workflows and `schemas/dify-workflows.schema.json` | Import or run on a real Dify server. The fixture's `dify_version` `1.0.0` is a placeholder to be replaced by the operator's real pin |

Live adapters (`OfficialQuotaAdapter`, `LiveSessionCollector`, `LiveDifyRunner`) raise `LiveEvidenceUnavailable`; they are the seam where a later operator-run collection plugs in.
