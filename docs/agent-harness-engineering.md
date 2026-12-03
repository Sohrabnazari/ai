# Agent Harness Engineering

**Status:** implementation specification for future coding agents
**Source:** a talk transcript (auto-subtitles) on agent harnesses. The loop technique it calls "Raw" is the publicly known "Ralph" loop; the subtitle spelling is a transcription error.
**Purpose:** define what a harness is, how it differs from prompt and context engineering, and what this repository should add, reusing existing contracts instead of building a new orchestrator.

## 1. Summary of the source material

1. **Prompt engineering** (2022 onward, ~4k-token windows): one-shot instructions. Still needed, but only to give the agent its persona and rules. It is a small part of the whole system.
2. **Context engineering**: tool calling, MCP and RAG manage a limited window, loading only relevant files, vendor features and data on demand. This enabled the first coding agents.
3. **Limit of context engineering on long tasks**: the agent shrinks its own context by summarizing as it fills. Quality is then bounded by its self-summary, which causes half-finished work, features assumed done but never verified, and skipped work (for example a cloned website with dead buttons and untested features).
4. **Harness engineering** (term coined early 2026) is the layer above: the orchestration layer, execution environment and context management around the agent. Sub-agents, swarms and loops are its building blocks.
5. **The loop pattern** is the most effective piece: run the agent repeatedly, each iteration starting with a **fresh context and fresh prompt** under strict rules for how to start and how to finish. Typical shape:
   1. Generate a large requirements document, outlined into a machine-readable task file (JSON).
   2. Each iteration selects **one** task, implements it, tests it, documents it, marks it done.
   3. The loop repeats until every task passes.
6. **Harnesses are small.** The reference implementations are tiny repositories; the value is in the rules, not in code volume.
7. **Harness does not replace prompt or context engineering.** It uses both and shifts reliance from one long, self-managed session to many short, externally managed ones.
8. **Remote/cloud and triggers**: cloud agents that continue without the developer's machine, requests started from chat tools, and scheduled automation (for example a daily check that updates a site) are the same idea applied to when and where loops run.

## 2. Key principle for this repository

State must live outside the model's context: in files, git and test results. Each iteration reads it, does one bounded unit of work, verifies it and writes it back. Completion is decided by independent verification (tests, checks), never by the agent's own summary.

## 3. Mapping to what already exists

| Harness concern | Existing repository asset | Gap |
|---|---|---|
| Requirements to task list | Task packets and the task ledger (`docs/task-ledger.md`, `docs/task-state-machine.md`), `skills/supervised-feature-development` | No documented machine-readable "one task per iteration" backlog format |
| Approval and verification gates | `packs/review-loop`, `skills/supervised-*`, hooks (`docs/claude-code-automation-and-hooks-playbook.md`) | Gates are per task, not defined for an unattended multi-iteration loop |
| Fresh context per run | Context engineering model (`docs/ai-native-context-engineering-operating-model.md`), Codex context handoff skill | No explicit "fresh session per iteration, state in files" contract |
| Sub-agents and parallel workers | `packs/multi-agent-orchestration`, `docs/ownership-concurrency-policy.md` | Covered; reuse |
| Evaluation of harness changes | Existing benchmark harness (`docs/auto-research-engineering.md`) | Covered; reuse, do not build a second one |
| Remote/scheduled runs | Hub and automation docs (`docs/claude-code-event-driven-mcp-automation.md`) | Covered at design level; loop-specific limits missing |

## 4. Loop contract (to implement)

A loop run is defined by a small, versioned file set in the target project, with no new database:

- `loop/requirements.md`: approved requirements and non-goals.
- `loop/tasks.json`: ordered tasks, each with `id`, `title`, `acceptance` (checkable commands or assertions), `status` (`todo`, `in_progress`, `done`, `blocked`), `owned_files`, `attempts`, `evidence`.
- `loop/progress.md`: append-only notes per iteration: what changed, what was learned, what failed.
- `loop/config.json`: iteration budget, per-iteration time and cost caps, allowed commands, verification commands, stop conditions.

Iteration rules:

1. Start in a fresh session. Read instructions, `tasks.json` and `progress.md` only; do not rely on prior conversation.
2. Pick exactly one `todo` task (first by order whose dependencies are `done`). Mark it `in_progress`.
3. Implement within `owned_files`; run the project's own verification commands.
4. Mark `done` only when every acceptance check passes, and store the command and exit code as `evidence`. Otherwise record the failure, increment `attempts` and leave `todo` or set `blocked`.
5. Commit on a branch (never main) with a message naming the task; append to `progress.md`.
6. Exit. The runner starts the next iteration.

Stop conditions: all tasks `done`; iteration, time or cost budget reached; a task exceeds its attempt limit; a verification command is unavailable; the working tree contains changes outside `owned_files`. On stop, produce a report: tasks done, blocked, evidence, remaining budget, human decisions needed.

## 5. Safety rules

- Unattended loops need an explicit, recorded human approval of scope, budget and allowed commands before the first iteration.
- No pushes to the default branch, no destructive commands, no secret access, no dependency or infrastructure changes unless the task and config allow them.
- Do not let the agent edit `tasks.json` acceptance criteria or `config.json`; only status, attempts and evidence fields.
- A task is never `done` on the agent's say-so: independent verification output is required. High-risk tasks require a reviewer pass (existing review-loop).
- Summaries are advisory. Anything that matters must be in files, git or test output.

## 6. Implementation plan for agents

1. Add a `loop-harness` skill (SKILL.md plus a reference with the file schemas above) under `skills/`, register it in `registry/skills.json`, and validate with `python3 tests/skills/validate_registry.py`.
2. Add JSON schemas for `tasks.json` and `config.json` under `schemas/` with a small validator test under `tests/`.
3. Add a minimal local runner script that reads `config.json`, starts one fresh agent session per iteration through the existing provider execution layer, enforces budgets and stop conditions, and never decides completion itself.
4. (Done) Extend the existing benchmark harness with one golden long-task scenario: `examples/multi-agent-benchmark/loop-vs-single-session.plan.json` and `tools/multi-agent-benchmark/loop_adapter.py`. Original goal: one golden long-task scenario comparing single-session context summarization against the loop, measuring completed-and-verified tasks, cost and false-completion rate.
5. Attach the skill to the `ai-agents` and `fullstack` action tags and update `docs/ai-os-action-tags.md`.

Each step is its own pull request. Do not create a new task store, orchestrator or evaluation system.

## 7. Evaluation questions

- Does the loop finish more of a large task set with verified acceptance than one long session?
- How often does a task get marked done without passing verification (target: zero)?
- What is the cost per verified task against the single-session baseline?
- Which tasks stall, and are they poorly specified or too large?
