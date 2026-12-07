# Job discovery and application pipeline: offline contracts (V8, V9)

Status: offline contracts only. Synthetic fixtures, no network, no live evidence.

## What is delivered

| Roadmap | Module | Schema | Fixtures (`tests/platform/fixtures/`) |
|---|---|---|---|
| V8 | `tools/company_research.py` | `schemas/company-research.schema.json` | `company-research`, `company-observations`, `fit-rubric`, `fit-score` (`*.synthetic.json`) |
| V9 | `tools/application_pipeline.py` | `schemas/application-pipeline.schema.json` | `verified-profile`, `cv-tailoring`, `application`, `story-bank`, `interview-prep` (`*.synthetic.json`) |

Tests: `python3 -m unittest tests/platform/test_v8_v9_pipeline_contracts.py -v`.
CLI: `python3 tools/company_research.py <file> [--rubric r.json] [--now ts]` and
`python3 tools/application_pipeline.py <file> [--profile p.json] [--story-bank s.json] [--now ts]`.

Reused, not duplicated: the V5 evidence model, canonical ids, strict timestamps and
freshness window (`tools/content_proposal.py`); strict keys and forbidden-state words
(`tools/personal_visibility_v4_v11_v14.py`); story bank drafts, hash and approval checks
(`tools/career_content.py`). Job URL and content-hash import and dedup stay in N3
(`tools/career_jobs.py`); V8 adds company-level identity on top and does not replace it.

### V8 rules

- Company research: only these fields exist: `legal_name`, `website`, `industry`,
  `headcount_band`, `headquarters`, `funding_stage`, `tech_stack`, `recent_news`. Any other
  field is refused. Every fact cites at least one evidence item (id, source, `retrieved_at`,
  `sha256`); dangling refs, uncited evidence, conflicting single-valued facts and evidence
  older than 90 days (or future-dated) are refused.
- Company dedup: two observations merge only when the normalised name and the domain are both
  present and equal. Same name with a different or missing domain, same domain with a different
  name, and lookalike names (confusable or mixed-script letters) are reported as explicit
  ambiguities and never merged. Names are normalised for comparison only (NFKC, casefold,
  punctuation, trailing legal suffixes); identifiers are never normalised, so case, whitespace
  and unicode-lookalike ids are refused.
- Fit score: scored against one rubric whose weights sum to 100, bound by `rubric_sha256`. A score
  may not add, drop or reweight criteria, a positive score needs evidence, the total must equal
  the weighted sum, and `decision_authority` must be `human`. It is a suggestion, not a decision.

### V9 rules

- States: `draft -> ready -> submitted_by_human -> interview -> closed` (closed is reachable from
  any open state; no skipping, no going back). `submitted_by_human` is the only submission wording
  allowed anywhere; `submitted`, `sent`, `published`, `submitted_by_tool` and similar are rejected at
  any depth, in keys and state-like values.
- `ready`, `submitted_by_human` and `interview` need a human actor. `submitted_by_human` also needs
  a `human_attestation` by the application owner. `ready` needs an approval bound to the hash of the
  exact CV tailoring; editing the tailoring afterwards breaks the binding.
- CV tailoring is a proposal over a verified profile (bound by `profile_sha256`). It may select and
  reorder skills, roles and bullets by id, keep a bullet verbatim, or reword it using only words and
  figures of the same source bullet plus a short function-word list. Unknown skills, roles, bullets,
  changed dates, titles or employers, new or altered figures and new words are rejected.
- Interview prep: every item cites approved story bank entries, every talking point cites one of the
  item's stories, and figures in talking points must appear in the cited story.

### Binding and identity rules (review fixes)

- Company facts must cite url evidence whose host is the company's website domain (or a subdomain);
  anything else is refused as unsupported, so third-party sources (news, registries) are not yet
  accepted. A website fact is therefore required. A fit score's `company_id` is checked against the
  research record when one is supplied.
- Fit scores need a rubric `owner`, a named `decider` and a decider approval bound to the score's hash.
  `rubric_sha256` only proves the score was computed against the rubric supplied at validation time;
  it cannot prove that rubric is the owner's genuine one.
- Dedup: same normalised name and domain still need equal legal forms (Ltd, Inc, AG, SA, Co ...) to
  merge; a missing suffix versus a present one is also an ambiguity. TLDs must be alphabetic.
- The ready approval binds application, job, profile and tailoring (hash, creation time, no future
  timestamps) and its reviewer must differ from the owner. The attestation carries the application id
  and must fall between the ready approval and the submission event. Validating an application that
  is past draft needs `--tailoring` and `--profile` on the CLI.
- Reserved tool ids (tool, pipeline-tool, pipelinetool, service-account, svc-account, github-actions, ci-runner, bots, agents, tool2, new_application) are matched as whole ids after case and separator folding, and refused as human actor, reviewer, owner, decider or story approver. Ids that only contain such a word (travel-agent) are allowed. This is a denylist, not identity: an unlisted id can still be a tool.
- The ready approval carries the application id and must not be later than the ready event.
- Rewording must keep each figure paired, in order, with the same following word. Talking points may
  only reuse words from their cited story, and spelled-out numbers are refused.

## What is NOT delivered

- No live job boards, no scraping, no network access of any kind, no AIHawk run.
- No submission of any application. The tool cannot submit; it can only record that a human says
  they did. It cannot authenticate that human: it refuses tool-labelled actors and requires an
  attestation, nothing stronger.
- No real profile audit and no real company research. R8 and V8 live evidence remains open: no
  real source, profile, story or job has been exercised, and every fixture is synthetic.
- No semantic check of rewordings. The reword rule is a conservative lexical subset test: it
  rejects any new word, so it also rejects harmless synonyms, and it cannot detect a meaning change
  made only by omitting words or reordering clauses (dropped figures are caught).
- The dedup name suffix list and confusable table are small and English/Latin-centred; other
  scripts and legal forms are not covered and fall back to "ambiguous" rather than "merged".
- Fit scoring quality is not evaluated; only its structure and traceability are enforced.
- The V9 state machine is a document validator and a pure transition function. There is no
  storage, no ledger and no UI, and the new tests are not yet wired into `validate.yml`.
