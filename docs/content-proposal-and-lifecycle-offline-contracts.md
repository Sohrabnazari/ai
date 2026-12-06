# Content proposal and lifecycle offline contracts (V5, V6)

Offline, synthetic, draft-first contracts for evidence-backed content proposals
(V5) and the content lifecycle with channel rules (V6). They build on the V4/V11/V14
contracts in `docs/personal-visibility-v4-v11-v14-offline-contracts.md` and reuse
`tools/personal_visibility_v4_v11_v14.py` (draft-first scanner, strict key checks,
timestamp rules).

## Files

| Item | Path |
| --- | --- |
| V5 validator and approval | `tools/content_proposal.py` |
| V5 schema | `schemas/content-proposal.schema.json` |
| V6 lifecycle and channel rules | `tools/content_lifecycle.py` |
| V6 schema | `schemas/content-lifecycle.schema.json` |
| Fixtures (synthetic) | `tests/platform/fixtures/content-proposal.synthetic.json`, `content-lifecycle.synthetic.json` |
| Tests | `tests/platform/test_v5_v6_content_contracts.py` |

CLI: `python3 tools/content_proposal.py <file> [--now ISO]` and
`python3 tools/content_lifecycle.py <file> [--now ISO]`.

## V5: proposal and editorial approval

- A proposal cites evidence items (`evidence_id`, `source` url or user_provided,
  `retrieved_at`, `sha256`). Every claim lists `evidence_refs`, each must name an
  existing evidence item, and the claim text must appear verbatim in the body.
  Claims with no evidence, or citing missing evidence, are rejected.
- Evidence older than 90 days or dated in the future blocks approval.
- The content hash is SHA-256 over canonical JSON of the content fields
  (proposal id, channel, author, title, body, claims, evidence, disclosures).
  Approvals are excluded. Any edit changes the hash.
- An approval needs a reviewer id distinct from the author, a decision, a
  timestamp, an expiry (at most 30 days, default 7) and the exact content hash.
  It is valid only while hash matches and it has not expired. A rejection on the
  current hash blocks approval.
- Identifiers (author, reviewer, actor, ids) must already be lowercase ASCII
  `[a-z0-9][a-z0-9._-]{1,63}`. They are never normalised, so case, whitespace and
  unicode-lookalike variants fail instead of being matched or bypassing the
  self-approval check.
- Unknown keys are rejected at every level. Any published/sent/scheduled key or
  value anywhere in a document is rejected (case and whitespace varied too).

## V6: lifecycle and channel rules

States: `draft` -> `in_review` -> `approved` -> `ready_to_publish`. Backward move
to `draft` is allowed from `in_review`, `approved` and `ready_to_publish`. No other
transition exists, and skipped moves are refused. No state means published, sent or
scheduled; `ready_to_publish` only means a human may publish by hand elsewhere.

- `approved` and `ready_to_publish` need a valid, unexpired approval for the
  current content hash. The `approved` transition must be recorded by the
  approving reviewer, never the author.
- `edit_proposal` returns the record to `draft` when content changes, so the old
  approval no longer matches.
- Channel rules (`CHANNEL_RULES` in `tools/content_lifecycle.py`) apply from
  `in_review` onward; drafts may violate them:

| Channel | Body max | Title | Required disclosures |
| --- | --- | --- | --- |
| linkedin | 3000 | optional | ai_assistance |
| blog | 20000 | required, max 120 | ai_assistance, affiliation |
| newsletter | 10000 | required, max 150 | ai_assistance, sender_identity, unsubscribe_footer_text |

The limits are illustrative synthetic values, not verified platform limits.

## Not delivered

- No real publishing, sending or scheduling, and no channel APIs or accounts.
- No V8 audit evidence: approvals, hashes and history are self-asserted JSON in
  caller-supplied files. There is no signature, identity proof, tamper-evident log
  or proof that the reviewer is a real distinct human. Distinctness is an id
  comparison only.
- Claim coverage is limited: it checks listed claims map to evidence and appear in
  the body. It cannot detect factual claims in the body that nobody listed, nor
  whether the evidence really supports the claim. That stays a human reviewer duty.
- Evidence hashes are not checked against any real content; sources are not fetched.
- A lifecycle record in `approved` or `ready_to_publish` becomes invalid once its
  approval expires; there is no scheduler that notices this.
- The lifecycle schema checks the envelope only; the embedded proposal is
  deep-validated by the tool. Only the last history entry's hash is compared with
  the current content.
- Channel limits and disclosure fields are not checked against current platform
  or legal requirements.
