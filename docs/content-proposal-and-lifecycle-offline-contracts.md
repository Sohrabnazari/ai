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
- Identifiers (author, reviewer, actor, ids) must already be lowercase ASCII,
  2 to 64 characters, starting and ending with a letter or digit, with `.`, `_`
  and `-` allowed inside. They are never normalised for storage, so case,
  whitespace and unicode-lookalike variants fail. Self-approval is compared on an
  alias key (case-folded, runs of `.`/`_`/`-` collapsed), so `synthetic_author` and
  `synthetic.author` are refused as aliases of `synthetic-author`.
- Unknown keys are rejected at every level. The draft-first scan rejects any
  published/sent/scheduled key and any whole string value naming such a state
  (whole values and all keys, case and whitespace varied). In state-like fields
  (disclosures values, channel, values under keys containing "status") it also
  rejects those words, and "publish", as a word inside the text, which can
  false-positive on honest disclosure wording. Free text in body and title is not
  word-scanned.
- Timestamps must be full ISO form with `Z` or `+hh:mm` (optional fraction up to 6
  digits). Lowercase `z`, compact forms and offsets without a colon are rejected,
  matching the schema.
- Approval selection: an unexpired rejection of the current hash blocks; an
  expired rejection is ignored; expired approvals never mask a valid one; the
  earliest valid approval is the deterministic choice. `approve()` refuses to add
  an approval while an unexpired rejection of the same content exists.
- Wrong-typed `now`, `ttl` or document passed to `approve`, `transition` or
  `edit_proposal` raises `ProposalError`/`LifecycleError`; a naive `now` says it
  must be timezone-aware. `check_approval` raises for a bad `now` and returns
  reasons for an invalid document.

## V6: lifecycle and channel rules

States: `draft` -> `in_review` -> `approved` -> `ready_to_publish`. Backward move
to `draft` is allowed from `in_review`, `approved` and `ready_to_publish`. No other
transition exists, and skipped moves are refused. No state means published, sent or
scheduled; `ready_to_publish` only means a human may publish by hand elsewhere.

- `approved` and `ready_to_publish` need a valid, unexpired approval for the
  current content hash. Both transitions must be recorded by one of the approving
  reviewers (any valid approval's reviewer), never the author or an alias of the
  author. Authors may only perform `draft` -> `in_review` and moves back to `draft`.
- `validate_lifecycle` also checks the history: every entry has a well-formed
  hash, entries chain from the previous `to_state`, the hash does not change
  across forward moves (a content change must go through `draft`), timestamps do
  not go backwards or into the future, and the `approved`/`ready_to_publish`
  entries are by an approving reviewer of that hash and not before the approval
  time.
- `edit_proposal` validates the record, returns it to `draft` with a history entry
  when content changes, when the approvals block changes, or when an approval-gated
  record no longer has a valid approval.
- Channel rules (`CHANNEL_RULES` in `tools/content_lifecycle.py`) apply from
  `in_review` onward; drafts may violate them:

| Channel | Body max | Title | Required disclosures |
| --- | --- | --- | --- |
| linkedin | 3000 | optional | ai_assistance |
| blog | 20000 | required, max 120 | ai_assistance, affiliation |
| newsletter | 10000 | required, max 150 | ai_assistance, sender_identity, unsubscribe_footer_text |

The limits are illustrative synthetic values, not verified platform limits.

## Not delivered

- `now` (and `--now`) is caller-supplied, so none of the expiry, freshness or
  future-dating checks defend against a hostile or wrong clock.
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
  deep-validated by the tool. History hashes are checked for chain consistency and
  against the current content for the last entry, but nothing proves earlier
  entries were ever real.
- The schema pattern for ids and timestamps uses `$`, which some engines let match
  before a trailing newline; the Python tools are authoritative.
- Channel limits and disclosure fields are not checked against current platform
  or legal requirements.
