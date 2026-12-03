# AFK agents and the software factory pattern

**Status:** implementation guidance derived from two videos (Sandcastle walkthrough; "building a software factory with Claude Code"). Not a runtime specification. No new orchestrator is introduced: this maps the pattern onto existing components. See [the single implementation guide](ai-native-implementation-guide.md).

## 1. What the videos say (condensed)

**Video A: Sandcastle (orchestrating AFK coding agents in sandboxes).**
- Goal: agents that run away-from-keyboard, pick backlog tickets, implement, do QA, and run in parallel.
- Problem: permission prompts block AFK runs; bypass-all ("YOLO") mode risks destructive actions and data exfiltration. The answer is a sandbox, not blanket permission.
- Primitive: one function, `run(agent, sandbox, prompt)`. Agent (Claude Code, Codex, ...) and sandbox provider (Docker first) are swappable.
- Backlog: GitHub issues filtered by a label; only labelled issues are picked up.
- Pipeline: **planner** (lists open, unblocked issues, emits a JSON plan) then one **implementer per issue** in its own sandbox/branch (test-first), then a **reviewer** when there is more than one commit (can be a different agent for adversarial review), then a **merger** agent that merges the branches, resolves conflicts, runs type checks and closes the issues.
- Prompts are markdown files with placeholders and shell expansion so they can inject live data such as `git diff`. Project coding standards go in the review prompt.
- Sandbox image is a Dockerfile (system deps, GitHub CLI, agent CLI, non-root user). Secrets come from an untracked `.env`.
- Caveat raised: using a subscription instead of an API key for automation has terms-of-use implications; check current provider terms.

**Video B: software factory with Claude Code.**
- Loop: feature request -> **spec writer** -> **builder** -> parallel **reviewers** (security, UX, UI design, code) -> rework loop (max 2 rounds) -> **approver** that either merges or escalates to a human.
- Implemented as one orchestrator skill, several sub-agents, and markdown files holding job state (backlog, spec, build and review notes). A small dashboard reads those files.
- Preconditions: clean working tree; builder works on a dedicated branch; git worktrees allow several jobs in parallel.
- Lessons: bookkeeping files must not block merges; escalate by risk (billing, access control, cache invalidation); orchestrator should be the strongest model, sub-agents may be cheaper; state files are better kept out of Git but backed up; cost rises with sub-agents and must be measured.
- Roadmap ideas: GitHub issues as intake, production signals (error monitoring) as intake, infrastructure metrics and post-deploy watch with automatic rollback.
- Message: own a simple factory you understand instead of adopting large frameworks.

## 2. Gap check against this repository

| Practice | Coverage | Owner / action |
| --- | --- | --- |
| Isolated worktrees, one writer per file | covered | [ownership and concurrency policy](ownership-concurrency-policy.md), [agent architecture](ai-native-agent-architecture-and-safe-operations.md) |
| Sandbox rather than bypass-all permissions | partly (policy, no runnable recipe) | new skill `agent-software-factory`, sandbox section |
| Planner, implementer, reviewer, merger pipeline | partly (roles exist; no end-to-end recipe) | new skill, pipeline section |
| Spec writer, builder, parallel review, approver with escalation rules | partly | new skill, factory section and job-state templates |
| Backlog by issue label | missing | new skill; intake via GitHub issues |
| Independent adversarial reviewer on another model | covered in principle | [design-first playbook](design-first-ai-native-engineering-playbook.md) |
| Production signals and post-deploy rollback as intake | missing, future | listed as later step, needs owner approval and measured need |
| Cost per accepted task | covered by routing docs | [provider routing](provider-routing-architecture.md); add to pilot measures |

Open PRs on agent harness and autonomous execution safety (#257, #258, #269, #272, #274) overlap the safety and loop topics; the skill links to their concepts and does not duplicate them. Reconcile before extending.

## 3. Benefit to an AI-native engineering setup

- Throughput: tickets move in parallel while the human reviews only escalations.
- Safety: sandbox plus deterministic preconditions replace per-command approval; blast radius is the container and branch.
- Quality: separate reviewers with narrow remits and a bounded rework loop catch builder mistakes.
- Control: the process is a few prompts and files you own, not a vendor workflow.
- Measure: accepted tasks per day, rework rounds, escalation rate and reasons, cost per accepted task, defects escaped.

## 4. Implementation plan (one bounded PR each)

1. **Skill and templates (this PR):** `skills/agent-software-factory` with the pipeline, sandbox rules, job-state templates and escalation policy.
2. **Pilot (single-ticket local run done 2026-12-03, see guide section 7; two-ticket parallel run done; escalation, rejection of a bad build and intake still open):** run the pipeline in a throwaway repo with a synthetic issue, Docker sandbox, API key in an untracked `.env`. Exit evidence: accepted task, logs, rework count, cost, rollback.
3. **Intake:** label-filtered GitHub issues, read-only first.
4. **Dashboard:** read-only view of the job-state files; reuse existing observability docs before building anything new.
5. **Production signals and rollback:** only after 2 to 4 are measured and the owner approves.

## 5. Rules for the implementing agent

- Never run AFK agents with permissions bypassed outside a sandbox. Mount only the repository; no home directory, no credentials beyond a scoped token.
- Keep secrets, raw transcripts and job logs with private data out of Git.
- Merging to the default branch, spending on paid APIs, publishing and enabling subscription-based automation need explicit owner approval; the approver agent escalates, it does not override policy.
- Escalate always: auth and access control, billing, data migrations, cache or index invalidation, dependency or CI changes, anything the reviewers disagree on.
- Do not add a second task store, router or orchestrator; use Engineering OS task state and existing agent contracts as owners.
