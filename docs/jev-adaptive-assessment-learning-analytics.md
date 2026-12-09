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

## Product-specific implementation plan: Iranian MSc Computer Engineering (1277)

This section translates the supplied references into a concrete application backlog. It is an application specification, not an implementation. The actual web application and personal question/attempt data must live in the user's private Brain project checkout, not in this generic public repository.

### Product intent and scope

Primary user: one candidate preparing for the Iranian MSc Computer Engineering entrance examination, with particular focus on the Artificial Intelligence (هوش مصنوعی) specialization.

The application must support both:
- AI-focused practice and analysis, including AI questions extracted from historical combined examination papers.
- Full examination preparation, because estimating overall performance requires English, mathematics and all applicable specialized subjects, not AI questions alone.

The product has three core experiences:
1. **Tests** — discover, configure, take, resume and submit tests.
2. **Results** — inspect each completed test and each question, especially incorrect and unanswered questions.
3. **Performance** — compare attempts, subjects and topics, and estimate weighted raw performance with transparent limitations.

The first release is single-user/private. Do not build public registration, social features, payment, coaching marketplace, multi-tenant administration or a public question-sharing network unless a later requirement justifies them.

### Exam configuration: versioned, never hardcoded

Initial configuration target: examination code 1277, target year 1406, with the AI specialization selected as the user's intended admission interest. Verify the exact target and the latest official registration booklet before treating this configuration as final.

The supplied 1406 material describes the exam as three weighted groups:
- General and specialized English — coefficient 1.
- Mathematics (discrete mathematics, engineering probability/statistics, linear algebra) — coefficient 2.
- Specialized subjects (computer fundamentals and programming, logic circuits, computer architecture, data structures and algorithms, automata and formal languages, operating systems, artificial intelligence) — coefficient 4.

The supplied official-booklet mirror identifies the 1406 examination code as 1277 and shows the three groups and their contents. A secondary preparation source reports a single coefficient group shared by the listed specializations. Keep the official PDF/booklet as the source of truth and retain the exact document revision and page reference in the configuration record.

**Do not hardcode a 1406 question count or duration from estimates.** The current sources do not consistently establish those values as official. Load the final question count, duration, penalty and any exceptions from the applicable official registration/exam booklet when available.

Historical formats must remain separate:
- 1405 code 1277: the supplied historical paper page reports 115 questions and 250 minutes, arranged into six sections; it also records deleted questions and answer-key exceptions.
- 1400–1405: historical specialized subjects were grouped differently from the 1406 structure.
- 1381–1396, 1397–1399 and 1400 onward used materially different paper layouts.
- The AI-specific question page shows an example set from 1403, with AI questions identified among questions 68–75; do not assume those exact question numbers or counts apply to other years.

Build a mapping table from historical source questions to the current syllabus. Mark each mapping as confirmed, probable or unclassified. Historical topics that are removed from the target syllabus may remain available in an archive, but must be excluded from target-year readiness calculations unless explicitly included by an administrator.

### Source inventory and ingestion rules

Use the following as source leads, not as permission to scrape or republish protected content:

| Source | Intended use | Ingestion approach |
|---|---|---|
| https://www.konkurcomputer.ir/computer-booklet.html | Historical official-paper PDFs and final answer-key references; exam-format history | User/operator supplies or downloads permitted PDFs; record year, code, source, version and pages |
| https://www.konkurcomputer.ir/تست-های-درس-هوش-مصنوعی.html | AI-specific examples, topic context and pointers to explanations | Use as a discovery/classification source; retain source links and only ingest content with appropriate permission |
| https://azmoon.konkurcomputer.ir/ | Reference for test filters, chapter tests, simulated papers and explanatory feedback | Do not assume a public API or copy proprietary question/explanation content; use user-provided licensed exports or independently authored material |
| https://www.konkurcomputer.ir/computer-karname.html | Historical candidate result fields, raw percentages and rank outcomes | Use aggregate or authorized records for calibration; preserve year, quota, coefficient group, score context and data provenance |
| https://www.konkurcomputer.ir/محاسبه-تراز-کنکور-ارشد.html | Secondary explanation of raw percentages, score scaling and rank uncertainty | Treat as commentary, not an official scoring specification; preserve uncertainty |
| https://www.hamrahmoshaver.com/اعلام-نتایج-کنکور-سراسری | Example of staged result communication and candidate guidance | This page concerns the national undergraduate entrance exam; use only as a UX pattern, not as authoritative MSc Computer Engineering policy |
| Official Sanjesh booklet and result portal | Exam rules, answer key, official report and final admission outcome | Highest-priority authority; record exact exam year, document version and publication date |

Never automate sign-in to Sanjesh using stored credentials, bypass CAPTCHA, or collect identity credentials. For the private MVP, let the user manually enter or upload their own official report, with sensitive identifiers redacted or excluded where possible.

For every imported question, retain:
- source and canonical URL or uploaded-file reference;
- exam code, exam year, original paper/section/question number;
- source page/image coordinates where available;
- original text/media and normalized rendering;
- options and option ordering;
- official final answer key, if available, with publication/revision;
- explanation source and its verification state;
- topic classification and classification confidence;
- rights/permission status and ingestion method;
- content hash and duplicate candidates.

An LLM may propose OCR cleanup, topic tags or an explanation draft, but must not silently approve any of them. A question with no verified key remains unavailable in scored mode or is explicitly labelled unverified in a separate practice mode.

### Navigation and page-level UX

Required routes (adapt route syntax to the selected application framework):

- /tests — test catalogue and filters.
- /tests/:testId — test details and launch configuration.
- /attempts/:attemptId — active test session.
- /results — completed-attempt history.
- /results/:attemptId — result overview and per-question review.
- /analytics — overall, subject and topic performance.
- /questions — searchable question bank and practice entry point.
- /settings/exam — selected exam year, code, syllabus and intended specialization.
- /admin/import — private operator-only content import, classification and answer-key review.

#### Tests page

The default Tests page must make it possible to start a useful test in a few clicks.

Filters:
- exam family/code and year;
- full paper, section, subject, topic or custom test;
- subject (AI must be directly discoverable);
- topic/subtopic;
- source and question year;
- difficulty;
- new / previously seen / incorrect before / unanswered;
- timed / untimed;
- question count and estimated duration.

Test catalogue cards/rows show title, year, scope, number of verified questions, time limit (if configured), source, completion status, last attempt and best/most recent score. Clearly distinguish a complete historical paper from an extracted subject-only set.

Initial test modes:
1. Full historical paper, preserving original order and section boundaries.
2. AI-only historical practice, extracting AI questions while retaining original year and question number.
3. Subject practice for any configured syllabus subject.
4. Topic/subtopic practice.
5. Incorrect-question revision.
6. Previously unseen questions.
7. Mixed test with configurable subject weights.
8. Timed mock based on a versioned target-year blueprint.

Test generation must store its selection criteria and exact question revisions. Repeating a test creates a new attempt; it never overwrites an earlier result.

#### Active test page

Desktop layout:
- Header: exam/test title, section/subject, remaining time, answered count and total count.
- Main area: question number, question content, diagrams/formulas/code if present, and answer options.
- Side panel: question palette with unanswered, answered, marked-for-review and current states.
- Footer/navigation: previous, next, mark/unmark for review, clear answer and submit.

Mobile layout must keep the timer and navigation accessible without obscuring question content. Support Persian RTL and mixed English/code/math directionality.

Behavior:
- Autosave every answer and relevant state change.
- Persist elapsed time and last active question.
- Resume safely after refresh, tab close or network interruption.
- Prevent accidental duplicate submission; make submission idempotent.
- Warn before submission if questions remain unanswered or marked.
- Keep answer keys and explanations hidden until submission in exam mode.
- Record per-question time and optional confidence ("sure / unsure / guess") without blocking the flow.
- Timer expiry follows the versioned exam policy and submits or locks the attempt deterministically.

#### Result page — highest-priority requirement

The result page must answer two questions immediately: **How did I perform?** and **Which questions did I get wrong, and why?**

Top summary:
- test name, year, mode and completion date;
- total questions, correct, incorrect, unanswered and invalid/removed;
- attempted count and accuracy;
- raw score/percentage and negative-mark penalty;
- elapsed time and average time per question;
- section/subject percentages;
- coefficient-weighted estimate only when the configured exam blueprint supports it.

Question review list:
- Show every question in original test order.
- Default filter should make incorrect and unanswered questions easy to inspect.
- Filters: all, incorrect, unanswered, correct, marked, low-confidence, slow responses and flagged answer-key issues.
- Each row displays original question number, subject/topic, chosen option, correct option and status.
- Selecting a row opens the complete question, all options, the user's answer, the verified answer, explanation, time spent, confidence and source reference.
- Highlight exactly why the selected option is wrong only when the explanation supports that conclusion.
- Provide previous/next question navigation without returning to the list.
- Let the user flag a suspected wrong key or unclear explanation; do not allow personal flags to mutate official keys.
- Provide "add to revision" and "practice this topic" actions that create links/tasks through the existing planning contract, not a second task system.

Explanation trust labels:
- official/verified explanation;
- independently reviewed explanation;
- imported third-party explanation with attribution;
- AI-generated draft, not independently verified;
- no explanation available.

Never invent a definitive explanation when the key is disputed or the evidence is insufficient. Show the key source/revision and permit an explicit challenge/report workflow.

#### Results history page

Show one row/card per attempt with date, test, source/year, mode, duration, correct/incorrect/unanswered, raw percentage and weighted estimate where applicable.

Allow filtering by date, subject, test mode, exam year and score range. Allow comparing two or more attempts only with clear warnings when question sets, policies or syllabus versions differ. Retakes create independent records. A "review mistakes" action opens the saved result, not a newly generated test.

#### Analytics page

Provide:
- overall performance trend across attempts;
- per-subject and per-topic accuracy and raw score;
- first-seen versus repeated-question performance;
- error recurrence and unanswered rate;
- time-per-question distribution and slow-topic indicators;
- confidence calibration when confidence data exists;
- target-syllabus coverage and untested topics;
- historical-paper coverage by year;
- weighted raw estimate for the selected target blueprint;
- explicit data sufficiency and comparability labels.

The AI subject view should drill down from AI overall performance into the actual topic taxonomy approved for the target syllabus. Do not invent an authoritative AI topic list from a single web page; derive it from official/approved syllabus material and reviewed question classification.

### Result and rank estimation

Implement the following as separate products/metrics:

1. **Question-level correctness:** deterministic comparison with the verified answer key.
2. **Raw subject/group percentage:** computed from the exact policy and question set.
3. **Coefficient-weighted raw estimate:** calculated from the active exam blueprint and labelled as an estimate.
4. **Official scaled score/rank:** imported from an official candidate report when available.
5. **Historical rank comparison:** optional statistical comparison with historical candidate records.
6. **Admission outcome:** record only an official final result or a clearly labelled scenario estimate.

The supplied rank/score pages explicitly acknowledge uncertainty about how the official score is standardized and that exam difficulty and cohort performance affect comparisons. Historical records are incomplete and may have quota, effective GPA, exam-version and selection differences. Therefore:
- Do not convert a practice percentage directly into a claimed rank.
- Do not train a rank predictor from a small or self-selected sample.
- Show a range, confidence level, sample size, year coverage and cohort limitations if a calibrated model is later justified.
- Keep historical rank comparison disabled until the dataset passes a documented quality review.
- Store official preliminary score report and final admission result as distinct records; they are not interchangeable.
- Never call an unofficial estimate an official score or guarantee admission.

### 1406 scoring configuration

The published 1406 structure supplied for code 1277 gives coefficients of 1 (English), 2 (mathematics) and 4 (specialized subjects). If and only if the official final booklet confirms those coefficients, the application's coefficient-weighted raw percentage can be calculated as:

(English raw percentage × 1 + Mathematics raw percentage × 2 + Specialized raw percentage × 4) / 7

This is not an official normalized score. The official process may normalize scores against the cohort and combine other inputs. The official registration booklet and result report govern actual rules.

For a common four-option one-third negative-marking policy, the raw percentage formula is:

100 × (correct − incorrect / 3) / valid scored questions

Use the actual configured penalty, option count, deleted-question treatment, multiple-correct-answer rules and denominator for each historical exam. Example: the 1405 source reports deleted questions and answer-key exceptions, so the question set and policy must be versioned rather than applying one universal formula.

### Brain AI / Jev integration for this product

Brain is the private preparation workspace and orchestrates the project through its existing task/knowledge conventions. The public generic AI repository contains reusable architecture and agent guidance only. The actual application repository is a separate project under the user's private code workspace and owns all application code, database migrations, imported questions, answers, attempts and result reports.

Jev receives only aggregated learning evidence and proposes one of a bounded set of actions:
- revise a topic;
- solve a targeted set;
- review incorrect questions;
- take a mixed test;
- take a timed mock;
- continue current plan because evidence is insufficient.

The application computes all scores and owns the test flow. Jev cannot edit the question key, change scoring, rewrite a submitted attempt, infer an official rank, or trigger external side effects without approval. Use existing Brain/Engineering OS task ownership and the established Jev/AvalAI decision route. Do not create a new planner or agent framework.

### MVP acceptance criteria

MVP is complete only when all of the following work end-to-end:

1. User can open the Tests page and filter to AI questions from a selected historical year.
2. User can launch a timed or untimed test and answer questions in a Persian RTL interface.
3. Answers, review flags, current question and remaining time survive refresh/reconnect.
4. User can submit and receives a deterministic result based on a versioned scoring policy.
5. Result page shows correct, incorrect, unanswered and invalid counts, raw percentage and time metrics.
6. User can inspect every question, chosen option, correct option, explanation and source/provenance.
7. Incorrect and unanswered questions can be filtered and added to a revision queue.
8. Results history stores each attempt separately and can reopen any prior result.
9. Analytics aggregates reconcile exactly with stored answer responses.
10. A full mock can be configured from an approved target-year blueprint; historical exam formats remain intact.
11. Jev is not required for testing, submission, scoring or results.
12. No unverified answer key or AI-generated explanation is presented as official/verified.

### Delivery sequence for the private application

| Milestone | Deliverable | Exit evidence |
|---|---|---|
| A. Project bootstrap and exam audit | Inspect target stack, private Brain conventions, official 1277 booklet, source rights and initial syllabus configuration | Approved architecture decision record, source inventory and versioned exam blueprint |
| B. Question-bank foundation | Admin import, source provenance, question/option/media model, topic classification, key verification | Sample AI set from at least two historical years reviewed and searchable |
| C. Tests page and session | Filters, test setup, question runner, palette, timer, autosave, resume, submit | E2E test from launch through submit, including reload and timer expiry |
| D. Result/review page | Summary metrics, every question, wrong-answer filters, verified explanations, source links, flagging | Golden scoring fixtures and E2E verification that each response is reviewable |
| E. History and analytics | Attempts list, comparisons, subject/topic trends, time and repeat metrics | Aggregates reconcile to attempt records and comparisons warn on incompatible formats |
| F. Full mock and 1406 mapping | All applicable target subjects, official coefficients and exam timing/policy | Blueprint checked against the official booklet; no unsupported question count/duration |
| G. Jev and adaptive workflow | Evidence adapter, deterministic baseline, shadow decisions and revision handoff | Jev-off fallback, schema/policy tests and human-reviewed recommendation evaluation |
| H. Official result and readiness | Manual official-report import, historical cohort analysis if data quality allows | Source-verified fields, calibrated uncertainty or rank-estimation feature remains disabled |

### Independent verification for the MVP

- Build hand-calculated golden fixtures for correct, wrong, blank, deleted, multiple-answer and answer-key-correction cases.
- Verify that the result review page shows the exact answer snapshot used at submission, even after a later key revision.
- Verify reload, offline/online recovery, multiple tabs, double-submit and timer-boundary behavior.
- Verify Persian RTL, English/code/math rendering, keyboard navigation and mobile layout.
- Verify that a user cannot access another user's private attempts if multi-user auth is later introduced.
- Verify import rights, source provenance, and that logs/telemetry do not leak personal answers or identity data.
- Have an independent reviewer audit scoring, question-key integrity and rank-estimation claims.

### Research references and evidence notes

- Historical papers, answer keys and year-by-year structure: https://www.konkurcomputer.ir/computer-booklet.html
- AI test examples, AI-specific question context and links to the question platform: https://www.konkurcomputer.ir/تست-های-درس-هوش-مصنوعی.html
- Candidate report fields and historical records: https://www.konkurcomputer.ir/computer-karname.html
- Secondary score/standardization explanation and uncertainty: https://www.konkurcomputer.ir/محاسبه-تراز-کنکور-ارشد.html
- Test-platform feature reference: https://azmoon.konkurcomputer.ir/
- Official 1406 booklet mirror for code 1277, page 32: https://setareganevekalat.com/wp-content/uploads/2026/06/karshnasi-1406.pdf#page=32
- General result-page UX reference only (undergraduate national exam, not authoritative MSc policy): https://www.hamrahmoshaver.com/اعلام-نتایج-کنکور-سراسری

Source facts are snapshots and can change. On implementation, re-open the official registration booklet and current Sanjesh notices and record their exact revisions. If a third-party page conflicts with an official source, the official source wins.

## Updated current state

- Generic Jev-assisted assessment architecture: documented.
- Product-specific Tests / active attempt / Result review / Results history / Analytics specification: documented in this revision.
- 1277 target-year syllabus and coefficient inputs: secondary-source reviewed; official registration booklet must be checked before activation.
- Historical question content and answer keys: not imported or rights-verified.
- Private application repository: not selected or inspected.
- Assessment web application: not implemented.
- Question bank import and verified AI question set: not implemented.
- Jev learning adapter: not implemented.
- Rank predictor: intentionally disabled pending representative, validated data.
- No live Jev decisions or measured learning improvement.
