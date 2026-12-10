---
name: prompt-contract
description: Turn a short or vague request into a prompt contract (goal, constraints, output, done-check) before an agent starts work, using reverse prompting to ask only the questions that change the result. Use before non-trivial tasks, when delegating to a subagent or another provider, and when a task keeps coming back wrong.
---

# Prompt contract

A prompt contract is the smallest agreement that lets an agent finish a task without guessing and lets anyone check the result. It replaces long requirement lists, which often contradict themselves, with four fields.

## The four fields

| Field | Holds | Example |
|---|---|---|
| Goal | The outcome, in one or two sentences, in the requester's words | "Users can export the report as CSV from the report page." |
| Constraints | Only the limits that matter: scope, files, stack, things not to touch, budget | "No new dependencies. Do not change the API contract." |
| Output | What is handed back and where | "A PR with the change, a test, and the commands run." |
| Done-check | The command, test, or observation that proves the goal | "`pnpm test report-export` passes; a 10k-row export opens in a spreadsheet." |

If a field cannot be filled, that is the question to ask.

## Choose the instruction mode

Choose the mode that matches how much of the procedure is already known:

- **Outcome brief:** use when the requester knows the result but expects the agent to discover the best path. State the outcome, why it matters, constraints, and the evidence that will prove success. Allow the agent to propose and revise its plan within the approved scope.
- **SOP:** use when the procedure is already known, repeatable, and important to follow exactly. Give the ordered steps, required inputs, exception handling, and a check for each consequential step. Do not force an SOP onto exploratory work.

A task may combine both: a fixed safety/release SOP around an outcome-oriented implementation.

## Expanded brief for consequential or ambiguous work

The four-field contract remains the minimum. Expand it only when the task's risk, ambiguity, or external impact warrants it:

1. **Outcome and reason:** what must change, why, and any verified baseline or target numbers.
2. **Quality bar:** observable characteristics of an excellent result, with examples or references where available.
3. **Tools and sources:** approved tools, authoritative data, and whether discovery of additional tools is permitted. Tool discovery does not grant permission to use them.
4. **Plan autonomy:** what the agent may decide or change, what requires a proposal, and what must remain untouched. Permit plan revision within the approved boundary.
5. **Verification:** executable tests or binary acceptance checks, expected result, and required evidence.
6. **Delivery destination:** required files, branch/PR, report, or other output location.
7. **One-sentence goal:** a concise statement used to keep the work aligned.

Do not fill every field mechanically. Omit irrelevant fields, label assumptions, and ask only questions whose answers change the result.

## Verification design

Prefer checks that return an observable pass/fail result:

- For software: focused tests, type checks, lint, builds, schema validation, browser tests, security checks, or reproducible commands.
- For non-code outputs: a finite checklist with binary criteria and a source/evidence reference for each item.
- Avoid subjective criteria such as "looks professional" unless decomposed into observable properties.
- Report each criterion as PASS, FAIL, or NOT RUN, with evidence. Never convert NOT RUN into PASS.
- Keep hard safety, security, compatibility, and approval gates separate from quality scores.

For consequential changes, use a second read-only reviewer with a fresh context. Give it the approved contract, relevant source files, diff and test evidence—not the implementer's private reasoning. Independent review complements executable checks; it does not replace them.

## Reverse prompting

Before starting, the agent asks the requester the questions whose answers would change the work, and nothing else.

1. Read the request and the relevant code or docs first. Do not ask what the repository already answers.
2. List the unknowns. Drop any whose answer would not change the plan, the files touched, or the done-check.
3. Ask the rest at once, at most three, each with a recommended default. If the requester is away, proceed on the defaults and state them.

## Delegating

When a lead hands work to a subagent or another provider, the contract is the whole brief: goal, constraints, output, done-check, plus the file paths to read. Do not pass the lead's chat history or reasoning; a fresh context works better without it. The subagent reports against the done-check, with evidence.

## Effort and context budget

Select reasoning effort and model capability according to task complexity, uncertainty, impact, and required autonomy—not habit or a fixed provider-specific label. Use a lower-cost suitable route for bounded, observable work; escalate when evidence shows the current route cannot meet the quality bar. High effort is not a substitute for missing requirements, permissions, tests, or human decisions. Record the route and rationale when the runtime supports it.

Keep context task-scoped. Start a fresh session when the task changes or accumulated history is no longer useful, but carry forward the approved contract, decisions, relevant source references, current diff, and verification evidence. Do not discard necessary context merely to reduce tokens. Preserve stable, reusable instructions and avoid duplicating large source documents in every prompt. Treat token counts and cache metrics as telemetry, not as direct proof of subscription allowance or total cost.

## Keep prompts short

- One goal per contract. Split a request with several goals into several contracts.
- State each constraint once. If two constraints conflict, ask which wins instead of keeping both.
- Do not add generic instructions such as "be careful" or "make no mistakes"; they cannot be checked. Put the check in the done-check.

## Done means

The done-check ran and passed, and its output is in the report. A summary that says the work is done is not the done-check.
