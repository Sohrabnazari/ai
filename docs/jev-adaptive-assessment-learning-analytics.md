# Jev-assisted adaptive assessment and learning analytics

Status: reusable architecture and implementation specification. Documentation only. No learning application, Jev runtime adapter, live provider call, or production recommendation loop is implemented by this document.

## Purpose

Define a reusable pattern for an assessment application that records practice and examination attempts, computes deterministic results, explains performance by subject/topic, and uses Jev as an optional decision-support layer for the next learning action.

The pattern is suitable for certification, university entrance, professional licensing, and other structured multiple-choice examinations. A concrete exam's subjects, coefficients, timing, scoring rules, syllabus, and content rights belong to its own project configuration and must not be hardcoded into this generic repository.

## Repository and system boundaries

| Concern | Canonical owner | Responsibility |
|---|---|---|
| Generic agent contracts, Jev integration guidance, skills and templates | This repository / Global Brain | Reusable specification and provider-neutral guidance |
| Personal learning goals, preferences, long-term preparation context | Private Brain | Personal memory and preparation planning; no public repository copies |
| Questions, answer keys, explanations, sources, syllabus and exam versions | Assessment application | Authoritative question bank and content provenance |
| Attempts, selected answers, timing, scoring and analytics facts | Assessment application | Immutable attempt history and deterministic calculations |
| Study tasks, calendar and cross-project progress | Existing personal planning / Engineering OS owners | Reuse existing task and calendar systems; do not create a second task database |
| Jev decisions and decision telemetry | Existing Jev/AvalAI integration and AI Coding Hub contracts | Advisory decision signals, versioned rubrics and trace metadata |
| UI, API, database and deployment | Separate assessment application repository | Product-specific implementation and operations |

Do not create a second Jev router, skill registry, model registry, task database, scheduler, memory store, or analytics event platform. Reuse the canonical Jev/AvalAI decision contract, model/skill routing, usage gate, and task/evidence ownership.

## Product capabilities

### Assessment application

1. **Question bank**
   - Organize by exam, exam year/version, section, subject, topic, subtopic, and difficulty.
   - Preserve original question numbering and original section boundaries.
   - Support Persian RTL text, mixed Persian/English text, mathematical notation, code snippets, tables, and image/diagram attachments.
   - Store the correct answer, answer-key provenance, explanation provenance, source URL or document reference, content rights/status, and review status.
   - Support duplicate detection without merging records automatically.
   - Preserve source and imported content separately from normalized metadata.

2. **Question ingestion**
   - Support operator-reviewed PDF/image uploads and structured CSV/JSON imports.
   - Extract text and candidate metadata using OCR/parser tools, but mark extracted answers and fields as unverified until reviewed.
   - Retain page, question number, source revision, extraction method, and content hash.
   - Do not bypass authentication, paywalls, rate limits, access controls, or website terms. Do not assume a website exposes a stable API. Prefer user-provided files, permitted exports, or explicit source permission.
   - Never silently treat an OCR guess as a verified answer key.

3. **Test modes**
   - Full historical paper with original order and section boundaries.
   - Timed mock examination using a versioned exam blueprint.
   - Subject-only and topic-only practice.
   - Mixed revision test generated from previously answered questions.
   - Custom test with explicit selection rules.
   - Review mode that reveals explanations only after the answer is committed.
   - Optional confidence marker and mistake-reason capture after each answer.

4. **Attempt lifecycle**
   - Create an immutable attempt snapshot containing the exam blueprint/version, question IDs and revisions, order, scoring policy, time limit, and start time.
   - Persist answers and timing as the attempt progresses; support safe resume after refresh or disconnect.
   - Distinguish unanswered, answered, marked-for-review, and changed answers.
   - Submit explicitly or auto-submit on a configured timer expiry.
   - Do not mutate a submitted attempt when the question bank or answer key is later corrected. Record a regrade event and preserve both original and revised results.

5. **Results and analytics**
   - Show correct, incorrect, unanswered, attempted, accuracy, raw percentage, penalty, elapsed time, and average time per question.
   - Show results by exam, section, subject, topic, subtopic, difficulty, and attempt date.
   - Compare attempts only when their syllabus, question set, and scoring policies are comparable; otherwise show a clear comparability warning.
   - Track trends, repeated mistakes, skipped questions, time pressure, confidence calibration, and question exposure.
   - Show both unweighted section performance and any coefficient-weighted composite as separate metrics.
   - Never label a raw or coefficient-weighted percentage as an official scaled score, rank, admission probability, or percentile.

### Jev and Brain integration

Jev is an optional advisory decision engine. It does not own assessment data, calculate marks, authoritatively classify answers, or control the test session.

The application should work fully when Jev is unavailable. The deterministic baseline must always be able to produce results and a reasonable next-practice queue.

Jev may help answer bounded questions such as:

- Which eligible subject/topic should be prioritized next?
- Should the next activity be concept review, targeted practice, mixed practice, or a timed mock?
- Which small set of existing learning skills or study resources is relevant?
- Is there enough evidence to change the current study priority, or should the system abstain?
- Which repeated error pattern deserves human review?

Jev must not:
- calculate or modify scores, answer keys, penalties, official coefficients, or exam outcomes;
- invent syllabus facts, question explanations, source content, or official examination rules;
- make admission or rank guarantees;
- silently schedule, purchase, publish, message, or alter user data;
- select arbitrary tools, skills, providers, models, or permissions;
- access raw personal answer history or question content beyond the authorized, minimized evidence envelope.

### Decision lifecycle

1. The application calculates results and aggregates performance deterministically.
2. The application creates a minimized, versioned learning-evidence snapshot, including source IDs/revisions and an explicit time window.
3. Authorization and data minimization happen before any retrieval or external provider call.
4. Existing Brain retrieval returns a small, authorized candidate set of study skills/resources; Jev does not search the entire Brain.
5. Existing Jev System One contract evaluates a versioned, bounded rubric over the supplied state.
6. The existing deterministic policy validates the response, checks allowed choices, confidence/abstention, policy, budget, provider eligibility and user settings.
7. The application presents a recommendation with its evidence and reason; the user remains in control.
8. User acceptance, rejection, completion and subsequent outcome are recorded for evaluation.
9. Jev outage, invalid output, stale evidence, low confidence, quota exhaustion or policy rejection falls back to the deterministic baseline.

System One questions in one request evaluate the same state independently. If a later decision depends on an earlier decision or newly assembled evidence, make a new request with that evidence explicitly included. Do not assume question-to-question chaining inside one request.

## Canonical data contracts

The assessment application owns its database schema. The following are conceptual contracts, not a mandate to introduce a second platform-wide event store.

### Assessment entities

- `ExamDefinition`: exam family, jurisdiction/provider, exam code, target year, version, official source, publication date and lifecycle state.
- `ExamBlueprint`: ordered sections, subject mappings, coefficients, question counts, duration, negative-marking policy and source revision.
- `SyllabusVersion`: effective date, subject/topic tree, inclusion/exclusion status and official source.
- `Question`: stable ID, original source identity, original year/number, content blocks, options, media references, current verification state and revision.
- `QuestionClassification`: subject/topic/subtopic, difficulty, cognitive skill and classification provenance.
- `AnswerKey`: correct option(s), source, reviewer, verification state and revision.
- `Attempt`: user, exam blueprint snapshot, mode, state, timing and scoring-policy version.
- `AttemptQuestion`: ordered question snapshot and question revision used by the attempt.
- `AnswerResponse`: selected answer, status, timestamps, elapsed time, confidence and optional mistake reason.
- `AttemptResult`: deterministic section and overall metrics, scoring version and calculation trace.
- `RegradeEvent`: old/new answer key or scoring policy, affected attempts, reason and recomputed result references.
- `LearningRecommendation`: evidence window, policy/rubric version, deterministic baseline, optional Jev proposal, final policy decision and user response.

Keep original source identity and normalized identity distinct. A question may have multiple source appearances or translations; deduplication must preserve provenance.

### Event envelope

Where events are needed, use the existing platform event conventions and include:
- event ID, event type and schema version;
- user/project/assessment scope identifiers;
- source entity ID and revision;
- occurred-at and recorded-at timestamps;
- correlation/trace ID and idempotency key;
- data classification and retention policy.

Do not put full question text, selected answers, private notes, or secrets in generic operational logs. Store sensitive detail in the assessment application's authorized data store and pass only the minimum summary needed for a decision.

### Learning evidence envelope

A Jev request should use bounded, typed fields such as:
- target exam and syllabus version;
- evidence time window and number of comparable attempts;
- per-subject and per-topic aggregates (attempted, correct, incorrect, blank, score, elapsed time);
- trend direction with sample count and calculation method;
- recurring error categories and confidence calibration where available;
- question exposure/repeat indicators;
- eligible next actions and candidate skill/resource IDs;
- missing-data indicators and explicit uncertainty.

Avoid sending raw answers or full question content by default. Include them only for a separately authorized explanation workflow with a clear need, provider-policy check, and retention decision.

## Scoring and estimation rules

Scoring is deterministic and versioned by examination policy. Never assume every examination uses the same marking rule.

For a common four-option, one-third negative-marking policy:

`raw points = correct - incorrect / 3`

`raw percentage = 100 * raw points / total scored questions`

Unanswered questions contribute zero. The denominator, option count, penalty, rounding rule, and treatment of invalid/cancelled questions must come from the applicable exam policy. Do not clamp intermediate values in a way that hides negative raw scores; display and aggregate according to the policy.

For coefficient-weighted raw estimation:

`weighted raw estimate = sum(section percentage × section coefficient) / sum(included section coefficients)`

This is an indicative application metric only. Official normalized/scaled scores may depend on candidate population distributions, standardized scoring, academic records, quotas or other official rules. The application must show the exact formula and call the metric an estimate, not an official score.

Keep at least these values separate:
1. per-section raw percentage;
2. coefficient-weighted raw estimate;
3. official normalized score, only when an official source/result provides it;
4. admission/rank estimate, only if a separately validated model and suitable cohort data exist.

A trend or readiness estimate must disclose sample size, exam comparability, uncertainty and freshness. Do not infer rank from a handful of practice attempts.

## Adaptive learning policy

Start with transparent deterministic rules before using Jev to influence recommendations.

Candidate signals:
- low performance with sufficient attempts;
- repeated errors on the same topic;
- high accuracy but unusually long response time;
- low confidence despite correct answers;
- high confidence on incorrect answers;
- improvement or regression across comparable attempts;
- stale topic coverage or insufficient question exposure.

The baseline should generate a ranked queue with explicit reasons, for example: prerequisite gap, repeated misconception, time-management issue, insufficient evidence, or revision due. Jev may choose or rerank only among this bounded candidate set. The deterministic policy rechecks syllabus relevance, prerequisites, user goals, available content and time constraints before displaying a recommendation.

Do not optimize only for percentage. Track coverage, retention, speed, confidence calibration, error recurrence and performance under timed conditions. A repeated question can inflate accuracy; distinguish first-seen performance from repeat-practice performance.

## Application architecture guidance

The concrete application is a separate repository and should be designed after inspecting the chosen target environment.

A simple initial modular architecture is sufficient:

- Web client: RTL-first responsive examination UI, accessible controls, timer, navigation, review flags and result dashboards.
- Application API: authentication, exam catalog, question-bank operations, attempt lifecycle, scoring, analytics and recommendation endpoints.
- Domain modules: Exam Catalog, Question Bank, Assessment Session, Scoring, Analytics and Learning Recommendations.
- Persistence: relational database for structured records and attempt history; object storage for permitted source PDFs and media.
- Background processing: import/OCR/review jobs and aggregate recomputation where necessary.
- Integration adapter: a narrow Brain/Jev client that uses existing identity, authorization, event, usage and provider contracts.
- Observability: structured logs, traces and metrics without sensitive question/answer payloads.

Do not add microservices, a vector database, a second scheduler, a workflow engine or an agent framework for the first release. Use modular boundaries in one deployable application until measured scale or independent ownership justifies separation.

## Implementation phases

| Phase | Scope | Required evidence / exit criteria |
|---|---|---|
| 0. Target and exam audit | Confirm exact exam code/year, official booklet, syllabus changes, scoring policy, source permissions and target repository | Approved exam configuration; source/provenance inventory; unresolved assumptions listed |
| 1. Content foundation | Question/answer schema, syllabus taxonomy, reviewed import pipeline, media handling | Representative papers imported; every answer key has provenance and review status; duplicate and OCR checks |
| 2. Test engine | Practice modes, timed sessions, persistence, resume, submit and review | Unit/integration/E2E coverage for attempt lifecycle, timer edge cases and answer persistence |
| 3. Scoring and results | Versioned scoring policies, section/overall results, weighted estimate and regrade support | Golden fixtures match independently calculated results; historical policy regression tests |
| 4. Analytics | Subject/topic breakdowns, trends, time analysis, error patterns and comparability labels | Aggregates reconcile to attempt responses; insufficient-sample and non-comparable cases are explicit |
| 5. Brain/Jev advisory | Evidence minimization, deterministic baseline, optional Jev shadow decisions and user feedback | Jev outage-safe behavior; schema validation; no score authority; shadow benchmark and human review |
| 6. Adaptive preparation | Recommendation queue, study-plan handoff and outcome evaluation | Measured improvement against baseline; explainable recommendations; opt-in rollout and rollback |
| 7. Production hardening | Security, privacy, backup/restore, performance, accessibility and operational runbooks | Independent security review, restore test, performance evidence and release approval |

Implement one vertical slice at a time. Do not build an agent swarm or autonomous study scheduler before reliable question data, scoring and analytics exist.

## Evaluation and acceptance criteria

### Correctness gates
- Scoring matches independently computed golden fixtures for every configured policy.
- Question/answer provenance and review status are visible to administrators.
- An attempt is reproducible from its stored blueprint and question revisions.
- Regrading is explicit, traceable and does not erase original results.
- Aggregates reconcile with underlying attempts and exclude invalid/non-comparable data according to documented rules.
- Timer expiry, reconnect, duplicate submissions and concurrent updates are idempotent and tested.

### Product gates
- User can take a full test and a section/topic test.
- User can see per-question feedback after submission.
- User can inspect subject, topic and overall results over time.
- User can distinguish raw percentages from weighted estimates and official normalized results.
- RTL, keyboard navigation, accessible labels, mathematical notation and responsive layouts are verified.
- User can export their own attempts/results and request deletion under the application's privacy policy.

### Jev gates
- Deterministic recommendations work with Jev disabled.
- Jev can only select from authorized candidate IDs and allowlisted actions.
- Invalid, missing, stale or low-confidence decisions fail closed.
- No Jev response can modify answers, answer keys, scores or exam configuration.
- Shadow-mode evaluation reports recommendation quality, abstention, latency, cost/usage completeness, overrides and downstream learning outcomes.
- User approval is required before external side effects or material changes to a study plan.

### Independent verification
- Use a separate reviewer for scoring formulas, content provenance, authorization and data privacy.
- Test the scoring engine against hand-calculated fixtures rather than relying on UI snapshots alone.
- Run schema migrations and backup/restore tests on disposable data.
- Keep CI tests offline; live Jev/API tests are opt-in and use operator-provided secrets outside ordinary CI.
- Record actual commands, test counts, failures and environment. Do not claim a phase complete based only on documentation or agent self-report.

## Risks and rollback

| Risk | Mitigation |
|---|---|
| Wrong OCR or answer key | Review workflow, provenance, immutable revisions and regrade events |
| Old exam format misapplied to new syllabus | Versioned exam blueprint and explicit syllabus mapping |
| Misleading score/rank estimate | Separate raw, weighted and official metrics; show sample size and uncertainty |
| Unauthorized scraping or copyright issues | User-provided/authorized sources, source records and no access-control bypass |
| Private learning data exposed to provider | Minimized summaries, scope authorization, redaction and opt-in provider policy |
| Jev outage or bad recommendation | Deterministic baseline, abstention, shadow mode and user override |
| Repeated questions inflate performance | First-seen/repeat metrics and question exposure tracking |
| Accidental data loss or score mutation | Immutable attempts/results, migrations, backups and regrade audit trail |

Rollback the Jev integration by disabling the optional adapter/feature flag and returning to the deterministic recommendation baseline. The assessment application must continue to support tests, scoring and analytics without Jev. Roll back application releases through the normal deployment process; do not delete attempt history or rewrite submitted results.

## Reusable implementation guidance for future agents

Before implementation:
1. Confirm the target exam, code, year, official booklet and exact scoring policy with the user.
2. Inspect the target application's README, architecture, instructions, package manifests, migrations, tests, Git state, branches and PRs.
3. Inspect source-site access rules and content rights; prefer user-supplied source files.
4. Produce a question taxonomy and exam-version mapping before importing a large archive.
5. Define golden scoring fixtures and independently verify formulas before implementing UI analytics.
6. Write acceptance criteria and lock file ownership before parallel work.

During implementation:
- Reuse the target's stack, design system, auth, database and test conventions.
- Keep scoring pure, deterministic, versioned and independent from LLM calls.
- Keep the question importer idempotent and review-gated.
- Keep the test-taking path fast and resilient; do not call Jev synchronously during an active test.
- Use isolated worktrees only for disjoint modules with explicit owners.
- Preserve source references, question revisions and calculation traces.

Before completion:
- Run formatting, lint, type checks, unit/integration/E2E tests, build and security checks supported by the target.
- Independently inspect scoring, permissions, privacy and data integrity.
- Report actual changed files, commands/results, unresolved content, risks and remaining phases.
- Open a PR; do not merge or deploy without explicit authorization.

## Current state

- Generic architecture and contracts: documented by this specification.
- Target exam configuration: not established in this generic repository.
- Assessment web application: not implemented.
- Question bank import: not implemented or permission-verified.
- Jev learning adapter: not implemented.
- Live Jev decisions or measured learning improvement: none.
