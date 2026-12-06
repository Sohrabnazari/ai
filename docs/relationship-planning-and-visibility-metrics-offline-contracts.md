# Relationship, planning and visibility metrics: offline contracts (V12, V15, V16, V17)

Offline, synthetic-only contracts. Stdlib Python, no network, nothing is sent, posted, scheduled or registered. They reuse `tools/personal_visibility_v4_v11_v14.py` (strict keys, draft-first state scan, safety block), `tools/content_proposal.py` (strict timestamps, canonical ids, hash-bound approvals) and follow the recompute-from-raw-records pattern of `tools/dashboard_metrics.py`. Roadmap context: `docs/personal-visibility-v4-v11-v14-offline-contracts.md`.

| Item | Tool | Schemas | Fixture |
| --- | --- | --- | --- |
| V12 follow-up | `tools/relationship_followup.py` | `relationship-followup` | `relationship-followup.synthetic.json` |
| V15 plan and journal | `tools/weekly_planning.py` | `weekly-plan` | `weekly-plan.synthetic.json` |
| V16 metrics | `tools/visibility_metrics.py` | `visibility-metrics-records`, `visibility-metrics-report` | `visibility-metrics-records.synthetic.json` |
| V17 inbox and report | `tools/opportunity_inbox.py` | `opportunity-inbox`, `weekly-intelligence-report` | `opportunity-inbox.synthetic.json` |

Tests: `python3 -m unittest tests/platform/test_v12_v15_v16_v17_contracts.py -v`.

## V12 consent-aware follow-up

- A follow-up draft exists only for a relationship whose consent is current at the check: `granted`, with `evidence_ref`, `recorded_at` not in the future and `expires_at` in the future. `withdrawn`, `declined`, `requested`, `none` and expired consent all block.
- Consent is re-evaluated on every call. A follow-up marked `ready_for_human_send` earlier shows `effective_state: blocked` with `stale_stored_state: true` once consent is withdrawn or expires (checked at the exact expiry instant and after it).
- Approval is a human approval bound to a SHA-256 over contact, follow-up id, author and body. Editing any of them, or an expired, future-dated or rejected approval, invalidates it. The reviewer must differ from the author.
- A rejection bound to the current hash is sticky: it blocks readiness even after its own expiry, and a later or sibling approval does not restore it. Approvals dated before the consent `recorded_at` are invalid, and `recorded_at` must not be in the future at all.
- `ready_for_human_send` means a human may send by hand elsewhere. There is no sent state; any key or value naming sent, published, scheduled, posted and similar is rejected at any depth.

## V15 weekly plan and journal

- A plan item must name a source item (exact canonical id) whose `human_approval` is `approved` with `approved_by` and a non-future `approved_at`. Pending, rejected, missing, unknown, wrong-case and lookalike references are refused. `add_plan_item` refuses before returning anything.
- Plan days must fall in the Monday-start week. Journal entries need a plain ISO date (not after the current UTC date; `now` is required, and without it validation fails) and a source (an existing plan item, or an approved source item). An entry may not be dated before its source was retrieved or approved (the later of the two).

## V16 metrics

- Four rates (content approval, follow-up approval, event attendance, career draft) are recomputed from raw records `{record_id, family, date, outcome}`. Dropped records are excluded from the denominator and the description says so.
- Each metric has numerator, denominator with description, scope (`from`, `to`, `families`), formula version `v16-metrics-1.0.0` and the caller-supplied timestamp. Zero denominator gives `value: null`, `status: not_applicable`.
- `verify_report` recomputes at the stored timestamp and scope and refuses any difference (totals, status, scope, version, extra keys, missing metrics). Records dated after the timestamp are refused.

## V17 inbox and weekly report

- Sources of kind `v8`, `v14`, `n3` are merged. Ids are NFKC-normalised, case-folded, separator runs collapsed; non-ascii ids (Cyrillic, zero-width, look-alike dashes) are refused, not guessed.
- Same normalised id with same title and url merges and keeps every provenance entry. Same id with different content, or same url under different ids, is an explicit ambiguity (`needs_human_resolution`), excluded from items and report. Stale and future-dated items go to `excluded` with a reason.
- URL comparison folds scheme/host case, default ports, repeated and trailing slashes, but keeps query and fragment. Stale or future-dated items still take part in ambiguity detection against fresh ones; they are only listed under `excluded` when nothing fresh shares their id or url. Output does not depend on source order.
- `week_start` must be a plain `YYYY-MM-DD` Monday. The report's metrics use the scope passed in (all-time by default); the week is a label, not a metric filter.
- The weekly report contains only the recomputed inbox, recomputed V16 metrics, the list of sources read, ambiguities and exclusions; no narrative text. `verify_weekly_report` refuses a stored report that differs from a rebuild.

## Not delivered

- No contact sync, address-book or CRM import. Contacts are opaque synthetic references.
- No messaging or sending of any kind, no scheduling, no calendar or event registration.
- No live discovery, scraping or API calls. Source items are caller-supplied synthetic documents; the V8, V14 and N3 mapping is a shared minimal item shape, not their native adapters.
- No real journal data and no real consent records. Fixtures are invented; `synthetic: true` and `live_evidence: false` are enforced.
- No engagement, follower or reach metrics; only counts of human decisions and activities.
- Journal and future-date checks compare UTC calendar dates on purpose: a caller whose local date is ahead of UTC cannot date an entry with its local "today" until UTC reaches that date. This is a deliberate trade-off for a deterministic rule, not a bug to work around.
- Consent, approval and freshness checks compare instants (timezone-aware), while journal dates are calendar dates; the two rules are intentionally different.
- V18 provider integration stays open. Consent expiry and approval checks trust the caller-supplied clock; a hostile clock is out of scope.
