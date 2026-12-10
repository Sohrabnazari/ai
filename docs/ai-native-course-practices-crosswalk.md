# AI-native engineering practices from four course transcripts: repository crosswalk

**Status:** crosswalk and implementation contract
**Snapshot:** 2026-12-10
**Sources:** four user-supplied video transcripts: a Claude Code beginner course (CLAUDE.md, `.claude/`, subagents, plan mode, permission modes, context, skills, hooks, MCP, agent teams); a general AI agents course (agent loop, parallel agents, verification loops, prompt contracts, reverse prompting, consensus, context and cost); an AI video-editing walkthrough; and a short commentary on how one well-known engineer reportedly uses Claude Code.
**Audience:** the owner and future implementation agents. An agent can take any row marked "To build" as a task.

## 1. How to read this

The transcripts are opinion and product walkthroughs, not documentation. Claims about a named person's employer, model, settings or habits come from YouTube commentary and are **unverified**; this document uses the practices, not the claims. Product details (flags, settings keys, versions) were checked against the Claude Code docs on 2026-12-10 where this document relies on them ([memory and rules](https://code.claude.com/docs/en/memory)); anything else is marked as unverified.

Status values:

- **Done**: implemented in this repository with tests or a validator, or shipped as a registered skill or pack.
- **Done in this PR**: added by the pull request that adds this document.
- **Partial**: documented or designed, but not wired, installed or measured.
- **Blocked**: waits on H0 or a user decision.
- **Rejected**: deliberately not adopted, with the reason.

Most practices already have an owner in this kit. The earlier crosswalks cover the same ground in more depth: [32 Claude Code techniques](claude-code-32-techniques-engineering-mapping.md), [Anthropic agentic engineering guides](anthropic-agentic-engineering-practices.md), [outcome-first delivery and visual feedback](outcome-first-delivery-and-visual-feedback.md). This document only records what the four transcripts add and where each practice lives.

## 2. Crosswalk

### 2.1 Project instructions and context

| Practice | Status | Where |
|---|---|---|
| CLAUDE.md as the project's always-loaded brief, important guardrails at the top | Done (template), Done in this PR (this repo) | Template: `providers/claude/instructions/CLAUDE.md` imports `AGENTS.md`. This repo: root `CLAUDE.md` |
| Keep CLAUDE.md short (docs target: under 200 lines); move area-specific rules out | Done in this PR | Root `CLAUDE.md` is about 50 lines; area rules in `.claude/rules/` |
| Split rules by area with path-scoped `.claude/rules/*.md` (`paths:` frontmatter) | Done (template guidance), Done in this PR (this repo) | `packs/review-loop/rules/claude-review-loop.md`; `.claude/rules/hub.md`, `.claude/rules/python-tooling.md` |
| One shared rules file for all agents (AGENTS.md), provider files point to it | Done | `core/instructions/AGENTS.md`, ADR `docs/decisions/0001-shared-core-is-canonical.md` |
| Do not paste whole API docs or style guides into CLAUDE.md; link or prune | Done | `docs/claude-code-32-techniques-engineering-mapping.md` §2, `skills/claude-ultra-efficiency` |
| Prune CLAUDE.md periodically, treat it as code | Done in this PR | `tests/providers/validate.py` fails CI when an always-loaded instruction file (root `CLAUDE.md`, `AGENTS.md`, provider instructions, pack `CLAUDE*.md`, `.claude/rules/`) exceeds 200 lines |
| Auto memory and a second brain outside the session | Done (design) | `docs/claude-code-memory-and-second-brain-integration.md`, `docs/second-brain-core-architecture.md` |
| Context hygiene: fresh sessions per task, compaction, handoff files | Done | `skills/loop-harness`, `skills/codex-context-handoff`, `packs/claude-ultra-efficiency` |

### 2.2 Planning and prompting

| Practice | Status | Where |
|---|---|---|
| Plan mode before non-trivial work; plans saved to files | Done | `plansDirectory` in `providers/claude/settings/project.settings.json`; `core/workflows/planning.md`; `tools/plan_approval.py` |
| Prompt contract: goal, constraints, output, done-check | Done in this PR | `skills/prompt-contract` (registered) |
| Reverse prompting: the agent asks only the questions that change the result | Done in this PR | `skills/prompt-contract` §Reverse prompting |
| Short prompts; long requirement lists contradict themselves | Done in this PR | `skills/prompt-contract` §Keep prompts short |
| Controlled plain English (ASD-STE100) for agent-facing text | Partial | Listed as optional in `docs/skills-and-plugins-catalog.md` and `docs/outcome-first-delivery-and-visual-feedback.md`; not installed. Install only on request |
| Ask for a diagram, HTML page or short explainer instead of a wall of text | Done (design) | `docs/outcome-first-delivery-and-visual-feedback.md` |

### 2.3 Agents, delegation and verification

| Practice | Status | Where |
|---|---|---|
| Core agent loop: plan, act, observe, repeat until a check passes | Done | `skills/loop-harness`, `tools/loop_runner.py` |
| Subagents with their own context and limited tools | Done | `packs/review-loop/agents/claude/`, `packs/claude-parallel-max/agents/` |
| Strong lead delegating to cheaper workers (for example Opus lead, Sonnet or Haiku workers) | Done | `packs/claude-multi-model`, `skills/review-loop` model policy, `registry/claude-routing-policy.json` |
| Lead on medium effort instead of max | Partial | Kit defaults are `effortLevel: high` (`providers/claude/settings/user.settings.json`). To build: an A/B run with `tools/efficiency_benchmark_runner.py` before changing any default. The transcript claim is unverified |
| Verification loop: implementer, fresh-context reviewer that sees only the output, then a fix pass | Done | `skills/review-loop` (review rounds, confidence threshold, at most three rounds); this repo: `.claude/agents/fresh-reviewer.md` (Done in this PR) |
| Separate resolver agent with no context of the implementation | Partial | `review-loop` sends fixes back to the worker. A separate resolver is optional and unmeasured; evaluate with `skills/multi-agent-evaluation` before adopting |
| Stochastic consensus: several independent runs, keep what they agree on | Done in this PR | `skills/decision-consensus` (for decisions, not code) |
| Agent debate / "chat room" on disagreements | Done in this PR (skill), Blocked (runtime) | `skills/decision-consensus` step 4. A Hub-run debate needs H4 orchestration, which waits on H0 |
| Agent teams (experimental) | Done (opt-in example) | `packs/claude-parallel-max/settings/agent-teams.settings.example.json`; off by default |
| Parallel work in separate git worktrees | Done | `packs/worktree-hub`, `review-loop` parallel-safety rules |
| Security sweep with subagents ("check recent security issues and harden") | Partial | `/security-review` and `supervised-release-readiness` exist; no scheduled sweep. Hub runs wait on H0 |

### 2.4 Permissions, hooks, MCP

| Practice | Status | Where |
|---|---|---|
| Permission modes; never default to skipping permissions | Done | `providers/claude/settings/project.settings.json`, `providers/claude/profiles/supervised`; this repo's `.claude/settings.json` (Done in this PR) has no bypass |
| Hooks for guardrails (block destructive commands, protect credential files, warn on secrets) | Done | `providers/claude/settings/hooks/`; this repo now runs the same scripts from `.claude/settings.json` (Done in this PR) |
| MCP servers for external tools | Done (design and compatibility) | `docs/mcp-server-skills-and-extensions-adoption.md`, `registry/claude-mcp-compatibility.json` |
| Skills for repeatable workflows, loaded on demand | Done | `skills/` (49 registered), `docs/skill-authoring-quality-and-portability-standard.md`; this repo's own `validate-repo` and `remaining-work` skills (Done in this PR) |

### 2.5 Data, automation and deployment

| Practice | Status | Where |
|---|---|---|
| Cheap deterministic filters (regex, dedupe, spam rules) before sending data to a model | Partial | `tools/research_harvest.py` and `docs/research-ingestion-and-knowledge-harvesting.md` cover ingestion; no shared "filter first" helper. To build only when a second pipeline needs it |
| Share the data source and the prompt, not the app | Done in this PR | Source-of-truth rule in `docs/workspace-agent-brain-integration.md` |
| "Update, deploy, secure, harden" on a server the agent is given | Blocked | Deploy and secrets model is H0-03 (issue #17). Agents must not get production access before that decision |
| Run automations in production (webhooks, scheduled runs) | Blocked | Hub H4 to H6 code is merged but waits on H0 |
| Distrust public benchmarks; run your own tests | Done | `tools/agent_eval_harness.py`, `skills/multi-agent-evaluation`, golden task suite example |

### 2.6 Video editing transcript

Its reusable lesson is "turn a repeated editing style into a skill with explicit steps and checks", which this kit already does in `packs/video-editing`, `packs/media-production` and `skills/video-editing-workflow`. No change here; open PRs #343 and #362 cover further media work.


### 2.7 Claude Apps, Projects, MCP skills and Meetings transcript

| Practice | Status | Where / decision |
|---|---|---|
| Turn a reusable skill into an installable app | Partial (specification added) | `docs/claude-app-workspace-meetings-adoption.md`; app is an optional UI over the canonical skill and Hub run |
| Reuse subscription-backed model execution inside an app | Provider-specific / unverified | Requires supported provider API, entitlement and billing evidence; no credential reuse or silent API fallback |
| Use connectors and local files from an app | Contract defined; runtime deferred | Reuse existing integration scopes, workspace path allowlists and action-bound approvals |
| One manager coordinating project threads, shared context, schedules and artifacts | Done (architecture) | `docs/unified-multi-agent-conversation-orchestration.md`; no second orchestrator or scheduler |
| Project instructions and memory | Done (architecture) | `docs/claude-code-memory-and-second-brain-integration.md`; Brain remains canonical |
| Skills shipped by MCP servers | Done (architecture) | `docs/mcp-server-skills-and-extensions-adoption.md` |
| Per-session themes and context indicators | Done (adoption guidance) | `docs/claude-code-mods-engineering-adoption.md`; optional UI only |
| Meeting transcripts into reviewed decisions and action proposals | Partial (specification added) | `docs/claude-app-workspace-meetings-adoption.md`; Engineering OS task creation requires review |

No new language, skill registry, scheduler, task store, artifact service, provider runtime, connector, mod or third-party dependency is introduced. Product availability and plan claims remain subject to current provider verification.

## 3. Rejected

| Practice | Reason |
|---|---|
| `--dangerously-skip-permissions` as a default | Violates the kit's permission and approval model. Sandboxed, disposable workers only, under Hub policy |
| "Never read the code" as a team rule | Fine as a personal workflow; this kit requires human review of evidence before merge and approval of irreversible steps |
| Generic instructions such as "make no mistakes" | Cannot be checked. Replace with a done-check (`skills/prompt-contract`) |

## 4. To build (task list for an implementation agent)

Each item is small and independent. Use `skills/prompt-contract` to brief it.

1. ~~**Instruction-size check.**~~ Done in this PR (`tests/providers/validate.py`, already a `validate.yml` step).
2. **Effort A/B** (needs owner approval: spends provider quota). Run the efficiency benchmark with the lead at `high` and `medium` effort on the golden tasks. Done when results are recorded; change no default without the owner's approval.
3. **Resolver evaluation** (needs owner approval: spends provider quota). Compare `review-loop` with and without a separate resolver on the same tasks using `skills/multi-agent-evaluation`. Adopt only if accepted-outcome rate improves.
4. ~~**Data-plus-prompt rule.**~~ Done in this PR.
5. **Scheduled security sweep.** After H0: a Hub workflow template that runs a read-only security review on a schedule and opens findings as tasks.
6. **Hub debate runtime.** After H4 is live: run `decision-consensus` proposers as parallel Hub executions.
