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

## Reverse prompting

Before starting, the agent asks the requester the questions whose answers would change the work, and nothing else.

1. Read the request and the relevant code or docs first. Do not ask what the repository already answers.
2. List the unknowns. Drop any whose answer would not change the plan, the files touched, or the done-check.
3. Ask the rest at once, at most three, each with a recommended default. If the requester is away, proceed on the defaults and state them.

## Delegating

When a lead hands work to a subagent or another provider, the contract is the whole brief: goal, constraints, output, done-check, plus the file paths to read. Do not pass the lead's chat history or reasoning; a fresh context works better without it. The subagent reports against the done-check, with evidence.

## Keep prompts short

- One goal per contract. Split a request with several goals into several contracts.
- State each constraint once. If two constraints conflict, ask which wins instead of keeping both.
- Do not add generic instructions such as "be careful" or "make no mistakes"; they cannot be checked. Put the check in the done-check.

## Done means

The done-check ran and passed, and its output is in the report. A summary that says the work is done is not the done-check.
