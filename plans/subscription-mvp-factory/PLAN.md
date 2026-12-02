# Subscription-Only Multi-Agent MVP Factory

**Status:** Phase 0 in progress — partial preflight tooling exists in `packs/claude-multi-model`; this roadmap is not complete  
**Owner:** AI Native Software Engineering  
**Orchestrator:** Claude Code  
**Goal:** Produce a client-reviewable MVP every working day using authenticated coding subscriptions, parallel agents, isolated worktrees, and a repeatable delivery pipeline.

## 1. Purpose and non-goals

This is a separate plan from the existing `packs/claude-multi-model` implementation in PR #148.

The earlier pack focuses on general multi-provider coding delegation. This plan focuses on a fast product-delivery factory: take a client request, turn it into a narrowly scoped MVP, implement it in parallel, run it locally, and prepare a daily client demo.

Hard requirements:

- Use official browser/OAuth or account login flows for subscription access.
- Do not use provider API keys, API billing, prepaid API credit, custom API base URLs, or hidden API fallbacks.
- Claude Code is the only top-level orchestrator and final integrator.
- Use multiple agents concurrently when tasks are independent.
- Every writing agent gets a separate Git worktree and an explicit file/task boundary.
- Keep a working application running throughout the day where practical.
- Produce evidence: working URL or local run instructions, screenshots, test results, known limitations, and next-day backlog.
- Never claim subscription usage is unlimited. Respect each provider's account limits and concurrency rules.

Non-goals:

- No automatic account rotation, shared credentials, quota evasion, or bypass of provider restrictions.
- No API-key fallback if a subscription CLI is unavailable or exhausted.
- No autonomous production deployment, paid cloud resource creation, domain purchase, or destructive database migration.
- No six-agent swarm for every task. Parallelism is based on useful independent work and actual quota headroom.

## 2. Core architecture

```text
Client request / brief / screenshots / reference links
                         |
                         v
             Claude Code — Opus lead
        Product owner + architect + integrator
                         |
             MVP brief + acceptance criteria
                         |
                         v
                 Work coordinator
       task DAG / file ownership / quota ledger
                         |
        +----------------+------------------+
        |                |                  |
        v                v                  v
   Product/UX        Frontend           Backend
   discovery         implementation     implementation
        |                |                  |
        +----------------+------------------+
                         |
                  isolated worktrees
                         |
              integration worktree / branch
                         |
               QA + security + review
                         |
             running MVP / demo evidence
                         |
               client feedback + backlog
```

Claude uses native subagents for bounded analysis, product decomposition, codebase exploration, and review. External subscription CLIs are optional worker runtimes for independent implementation/review tasks. They do not become orchestrators and do not coordinate directly with one another.

## 3. Subscription-only provider compatibility

The provider adapter must verify the active authentication mode before dispatch. A provider is eligible only when its official CLI reports an account/session login and the configured billing policy says subscription entitlement is being used.

| Provider | Subscription login | Approved role | Policy |
|---|---|---|---|
| Claude Code | Existing Claude account login | Orchestrator, product, architecture, integration, native subagents | Required primary account; subagents share Claude usage/rate limits. |
| Cursor Agent CLI | `agent login` browser authentication | Parallel implementation, UI work, independent review | Eligible subscription models only; reject API-key auth and API billing. |
| Codex CLI | `codex login` ChatGPT OAuth | Independent implementation, test repair, code review | Require ChatGPT account auth; reject API-key auth. |
| Gemini CLI | Google account login | UI research, implementation, test generation, independent review | Require an eligible Google AI plan/account entitlement; reject API-key and Vertex billing. |
| Grok Build CLI | Grok account login | Additional coding/review worker | Use only models included in the signed-in subscription's included pool. Reject third-party model routes and prepaid/on-demand billing. |

### Explicit exclusions

- Z.ai Coding Plan API-compatible endpoint: excluded from this strict no-API plan, even if a plan-specific key is used. It is still an API endpoint/key integration.
- OpenCode with arbitrary provider keys/custom endpoints: excluded unless a documented first-party subscription OAuth flow is verified and the provider's terms permit the intended use.
- Gemini third-party models routed through Grok Build: excluded when they bill from prepaid credit or API list price.
- DeepSeek or any other model without a verified official subscription-authenticated CLI: disabled until verified.
- Any CLI configured with `*_API_KEY`, `--api-key`, custom base URL, provider proxy, or usage-based billing: fail closed.

The plan does not assume all products offer equivalent models, quotas, or non-interactive modes. Each adapter must declare: auth method, subscription entitlement, models available, interactive/headless support, usage visibility, concurrency guidance, and known restrictions.

## 4. Agent roster

Start with four concurrent workstreams. Expand to six only when the task graph, quota headroom, and file ownership justify it.

| Agent | Responsibility | Typical output | Default runtime |
|---|---|---|---|
| Lead / Orchestrator | Understand client needs, choose MVP scope, assign tasks, resolve conflicts, integrate, approve demo | MVP brief, task DAG, release decision | Claude Code Opus |
| Product Analyst | Requirements, user journeys, acceptance criteria, assumptions | `product/brief.md`, `product/acceptance.md` | Claude native subagent |
| UX/UI Designer | Information architecture, page states, responsive layout, visual system | Screens, tokens, component spec | Claude subagent or Cursor/Gemini subscription |
| Frontend Builder | UI, routing, forms, state, responsive behavior | Frontend worktree changes | Cursor / Codex / Claude |
| Backend Builder | Schema, auth, business logic, APIs, seed data | Backend worktree changes | Codex / Cursor / Claude |
| QA / Browser Tester | Smoke tests, happy paths, edge cases, browser evidence | Test report, screenshots, bug tickets | Gemini / Codex / Claude |
| Independent Reviewer | Security, regressions, maintainability, accessibility | Prioritized findings | Fresh Claude/Codex session, read-only |

Role assignment is capability-based, not hardcoded to one vendor. The coordinator selects only from authenticated, subscription-eligible providers.

## 5. Routing policy

1. Claude Opus decomposes the client request into a small, dependency-aware task graph.
2. Claude native Explore/Plan subagents perform read-only discovery in parallel.
3. Claude produces the shared contract before code changes: route map, data model, API contracts, design tokens, acceptance criteria, and file ownership.
4. The coordinator assigns independent implementation tasks to available subscription CLIs.
5. Each writer operates in its own worktree and receives a concise task packet plus the shared contract.
6. Claude integrates completed branches in dependency order.
7. QA and reviewer agents run after integration, using fresh read-only sessions.
8. Claude fixes high-confidence issues, reruns checks, and prepares the demo.

### Task routing examples

- UI prototype / visual polish: Cursor or Gemini CLI, with Claude reviewing.
- React/Next.js vertical slice: Cursor or Codex, depending on available quota and repo fit.
- Laravel API / database slice: Codex or Cursor; Claude owns integration.
- Product decomposition and architecture: Claude Opus native subagents.
- Browser testing: Gemini/Codex/Claude based on installed browser tooling.
- Security review: independent read-only Claude or Codex session.
- Provider quota exhausted: pause that provider and route to another eligible subscription. Do not switch to API billing.

No worker is allowed to change shared contracts without asking the orchestrator. If two tasks need the same files, serialize them or split the ownership boundary first.

## 6. Worktree and integration model

Use one clean worktree per writer:

```text
project/
  .ai-mvp/
    brief/
    contracts/
    board/
    quota/
    evidence/
  .worktrees/
    product-ui/
    frontend-shell/
    backend-core/
    qa-automation/
  main checkout = integration and demo
```

Rules:

- Main checkout is reserved for Claude integration and the running demo.
- Each writer receives a named branch and worktree.
- Task packets list allowed paths, forbidden paths, dependencies, commands, and acceptance criteria.
- Do not allow two active writers to own the same file.
- Shared contracts are read-only after approval unless Claude explicitly versions them.
- Merge one completed vertical slice at a time; run targeted checks after each integration.
- Never auto-delete a dirty worktree. Preserve untracked, ignored, and uncommitted work.
- Do not allow agents to push, merge PRs, deploy, or modify production data without explicit human approval.

## 7. Quota and subscription control

There is no universal quota API shared by these providers. Use official CLI status commands and account dashboards where available, plus a local manual snapshot. Do not scrape private dashboards or infer reset times.

Track per provider/account label:

- auth mode: subscription OAuth / browser login / API key / unknown
- subscription eligibility: verified / unknown / rejected
- model and task type
- observed quota or status text
- observation time and provider-displayed reset time
- active sessions and local concurrency
- last known failure: rate limit, usage exhausted, auth expired, unsupported model, CLI error

Routing rules:

- Unknown auth or unknown billing mode means ineligible.
- API key or custom endpoint detected means ineligible.
- A rate-limit response pauses that provider until the displayed reset or user re-check.
- Do not retry the same blocked provider repeatedly.
- Do not rotate accounts to evade limits.
- Keep a configurable per-provider concurrency cap; default one external writer per provider until account-specific testing confirms safe parallel use.
- Claude native subagents use a separate concurrency cap because they consume the same Claude subscription allowance.
- Prefer small, focused tasks and concise context packets over duplicating the full repository context into every worker.
- Reserve enough Claude capacity for integration, review, and client changes; don't spend the entire allowance on parallel implementation.

### Reality check

Subscription access removes separate API-key billing for eligible clients; it does not create unlimited inference. Claude subagents share account limits and parallel tasks consume usage faster. Codex usage is plan-limited and can be shared with other ChatGPT agentic features. Gemini CLI quotas depend on the signed-in Google account/plan. Grok subscription pools are distinct from third-party model charges. The system must display these constraints instead of hiding them.

## 8. Daily MVP delivery workflow

### 09:00 — Client intake (30–45 minutes)

- Collect client brief, screenshots, brand assets, examples, and must-have workflows.
- Ask Claude to identify the user, problem, core workflow, and success criteria.
- Produce a one-page MVP brief.
- Explicitly list out-of-scope items and assumptions.
- Confirm the demo scenario with the client or internal owner.

### 09:45 — Plan and contract (30 minutes)

- Claude creates a 4–8 task DAG.
- Product agent writes acceptance criteria.
- UX agent drafts page map and component states.
- Claude defines data model/API contracts and file ownership.
- Human approves scope before parallel implementation.

### 10:15 — Parallel build (2–3 hours)

- Frontend builds the shell and primary workflow.
- Backend builds only the APIs/data needed for the agreed demo.
- UX agent supplies component specs and reviews visual consistency.
- Claude handles integration blockers and keeps the demo branch runnable.
- Prefer vertical slices over large isolated layers.

### 13:00 — Integration checkpoint (30–45 minutes)

- Merge completed worktrees one by one.
- Run type-check, lint, unit tests, and smoke tests.
- Keep a known-issues list.
- Stop adding features when the critical demo path is complete.

### 14:00 — QA and polish (60–90 minutes)

- QA agent executes acceptance scenarios in a real browser.
- Reviewer checks auth boundaries, data exposure, validation, and obvious regressions.
- Fix only demo-blocking and high-confidence issues.
- Seed realistic but synthetic data.

### 15:30 — Demo preparation (30 minutes)

- Start the application locally or on an already-approved preview environment.
- Prepare a stable demo account and seed data.
- Capture screenshots or a short walkthrough.
- Prepare a 3–5 minute demo script.
- Record limitations, risks, and next-day backlog.

### 16:00 — Client demo and feedback

- Demonstrate the agreed workflow, not unfinished internal tooling.
- Record feedback as prioritized tickets.
- Convert accepted feedback into the next day's brief.
- Do not silently expand scope during the demo.

Times are a suggested daily cadence, not a delivery guarantee. Scope and integration risk determine the actual schedule.

## 9. MVP definition and scope control

Every daily MVP must have:

- One primary user persona.
- One primary end-to-end workflow.
- No more than three supporting workflows unless approved.
- A working UI with realistic states: loading, empty, success, validation, and error.
- Persistence only where the demo requires it.
- Authentication only when required by the use case; otherwise use a clearly labeled demo mode.
- Synthetic demo data, never copied client production data unless authorized.
- A clear known-limitations section.

A feature is not done because an agent says it is done. It is done when the integrated application demonstrates the acceptance scenario and the evidence is recorded.

## 10. Delivery artifacts

Each client/day gets a self-contained folder:

```text
.ai-mvp/
  clients/<client-slug>/<yyyy-mm-dd>/
    brief.md
    acceptance.md
    task-board.md
    architecture.md
    demo-script.md
    screenshots/
    test-report.md
    known-limitations.md
    feedback.md
    next-day-backlog.md
```

Never store credentials, raw prompts containing secrets, client personal data, or production dumps in these artifacts.

## 11. Implementation phases

### Phase 0 — Provider and environment preflight

- Detect installed CLIs and versions.
- Verify official browser/OAuth subscription login for Claude, Cursor, Codex, Gemini, and Grok.
- Reject API-key mode, custom endpoints, and usage-based billing.
- Record available model names and account-visible quota status.
- Verify which CLIs support non-interactive execution and which require a TUI.
- Add an explicit provider capability matrix; no guessed command flags.

**Exit criteria:** Every enabled provider has a verified subscription-only login path and a safe smoke test.

**Current Phase 0 implementation status (after the account-attestation slice):**

| Check | Current evidence | State |
|---|---|---|
| Installed CLI discovery | Existing `doctor` checks configured executable presence; it does not yet capture every CLI version | Partial |
| Subscription authentication | Existing adapters check selected CLI login surfaces; no live provider account probes were run for this PR | Partial |
| Plan-tier evidence | New local `account attest` supports a manual Codex/ChatGPT plan observation, with a 30-day freshness window | Implemented for Codex only |
| Quota evidence | Existing `quota record` stores a manual, timestamped snapshot outside the repository; freshness is enforced before routing | Implemented |
| Live provider smoke tests | No live provider session was invoked or account quota inspected | Not run |

Codex entitlement interpretation is plan-aware: Free and Go allow limited local Codex CLI use but not Codex Cloud; Plus, Pro, Business, Enterprise, Healthcare, and Education may be Cloud-eligible subject to rollout/workspace settings. The pack's current worker adapter is local Codex CLI only. A plan attestation does not prove OAuth login or remaining quota.



### Phase 1 — Claude MVP orchestration

- Add Claude command/skill for client intake, MVP brief, task DAG, contracts, and demo checklist.
- Add specialist Claude subagents for product, UX critique, architecture, QA, and review.
- Add hooks to run checks/review at the end of implementation tasks.
- Keep Claude as sole integrator and release approver.

**Exit criteria:** Claude can take a brief and produce an approved, bounded implementation plan.

### Phase 2 — Parallel worker runtime

- Implement task packets and a lightweight local task board.
- Create isolated worktrees and path ownership locks.
- Add provider adapters for subscription-authenticated CLIs.
- Add safe dispatch, cancellation, timeout, and failure reporting.
- Require explicit approval for write-capable external workers until sandbox behavior is verified.

**Exit criteria:** Two independent tasks can run concurrently without editing the same checkout or shared files.

### Phase 3 — Quota-aware scheduler

- Add provider status checks and manual quota snapshots.
- Add per-provider concurrency caps and pause/cooldown behavior.
- Add fallback only to another verified subscription.
- Add local usage and task-duration reporting.
- Never scrape dashboards, store credentials, or rotate accounts.

**Exit criteria:** When one subscription is limited, the scheduler stops using it and safely routes eligible work elsewhere.

### Phase 4 — MVP delivery pipeline

- Add integration queue and sequential merge gates.
- Add commands for type-check, lint, tests, and browser smoke tests based on the target repository.
- Generate screenshots, demo script, known limitations, and next-day backlog.
- Add a reusable client/day artifact template.

**Exit criteria:** A representative project can produce a working demo and evidence bundle from a client brief.

### Phase 5 — Pilot and tuning

- Pilot on one small, real project with a fixed daily scope.
- Measure time to first working screen, time to end-to-end workflow, integration rework, test pass rate, and provider quota consumption.
- Adjust agent count and task size based on measured results.
- Only then enable more parallel workers by default.

**Exit criteria:** Three consecutive daily MVP cycles complete with a demonstrable workflow, recorded evidence, and no unsafe worktree or billing behavior.

### Roadmap progress accounting

The roadmap has **6 phases (0–5)**. Existing PR #148 supplies reusable pack primitives, but those artifacts do not satisfy every exit criterion in this client-delivery plan.

| Phase | Scope | Current state |
|---|---|---|
| 0 | Provider and environment preflight | In progress — partial CLI/auth/quota tooling; Codex plan-tier attestation added |
| 1 | Claude MVP orchestration | Partial — shared multi-model command and reviewer/auditor agents exist; client brief-to-approved-plan flow remains |
| 2 | Parallel worker runtime | Partial — isolated worktrees and guarded dispatch exist; plan-specific task packets, cancellation and concurrency proof remain |
| 3 | Quota-aware scheduler | Partial — manual snapshots, freshness and fail-closed fallback exist; live provider evidence and broader adapter coverage remain |
| 4 | MVP delivery pipeline | Planned |
| 5 | Pilot and tuning | Planned |

**Accepted phase completion: 0/6 (0%).** Phases 0–3 have partial reusable artifacts, but none has met all exit criteria for this factory. Phase 4 and Phase 5 have not started. No live account probes, client pilots, or measured delivery outcomes are claimed.

~~~mermaid
xychart-beta
  title "Subscription MVP factory — accepted phase completion"
  x-axis ["P0", "P1", "P2", "P3", "P4", "P5"]
  y-axis "Accepted phases" 0 --> 1
  bar [0, 0, 0, 0, 0, 0]
~~~

~~~mermaid
xychart-beta
  title "Phase 0 preflight evidence"
  x-axis ["CLI discovery", "Auth checks", "Plan tier", "Quota snapshot", "Live smoke"]
  y-axis "Coverage state (0–2)" 0 --> 2
  bar [1, 1, 2, 2, 0]
~~~

Coverage values are artifact status indicators (0 absent, 1 partial, 2 implemented), not verified account access or quota percentages.

## 12. Safety and approval gates

Human approval is required for:

- Final MVP scope and acceptance criteria.
- Production credentials, production database access, or real customer data.
- New paid services, cloud resources, or billing.
- External network exposure or public deployment.
- Database migrations that can destroy or irreversibly alter data.
- Git push, PR merge, release, and deployment.

Workers must not read secrets, alter provider auth settings, create API keys, or bypass subscription limits.

## 13. Acceptance checklist

- [ ] Claude is the only orchestrator and final integrator.
- [ ] Subscription OAuth/login works for every enabled provider.
- [ ] API keys, API billing, prepaid API credit, and custom endpoints are rejected.
- [ ] Claude native subagents and external CLI workers are clearly distinguished.
- [ ] Multiple independent tasks run concurrently in isolated worktrees.
- [ ] File ownership and worktree locks prevent write collisions.
- [ ] Quota exhaustion pauses a provider without retry storms or account rotation.
- [ ] Fallback uses another verified subscription only.
- [ ] The main checkout remains runnable as the demo integration target.
- [ ] A daily brief, acceptance criteria, screenshots, test report, limitations, and backlog are produced.
- [ ] A three-day pilot demonstrates repeatability before wider rollout.

## 14. Official references

- Claude Code parallel agents and subagents: https://code.claude.com/docs/en/overview
- Claude Code subagent patterns: https://claude.com/resources/articles/subagents-in-claude-code
- Codex subscription access and CLI: https://help.openai.com/en/articles/11369540-using-codex-with-your-chatgpt-plan
- Codex authentication modes: https://learn.chatgpt.com/docs/auth
- Cursor CLI authentication: https://prod.cursor.com/docs/cli/reference/authentication
- Cursor CLI capabilities: https://cursor.com/docs/cli/overview
- Gemini CLI quota and authentication model: https://github.com/google-gemini/gemini-cli/blob/main/docs/resources/quota-and-pricing.md
- Grok Build usage pools and limits: https://grok.com/help/models-and-usage/usage-limits

---

**Decision requested:** Approve this plan as a separate workstream. Implementation should start only after the provider preflight confirms which subscription CLIs are actually available on the target machine and which accounts have usable quota.
