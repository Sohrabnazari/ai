---
id: TICKET-000
title:
type: task # initiative, project, epic, story, task, subtask, bug, spike, test, chore
parent:
project:
phase:
epic:
story:
category:
priority: medium
risk: low
size: 1 # relative effort: 1, 2, 3, 5, 8
status: backlog
assignee:
provider: claude
model: haiku
base:
base_sha:
branch: agent/TICKET-000-short-slug
worktree:
owner_files: []
prohibited_paths: []
depends_on: []
blocked_by: []
verification_profile:
evidence: tickets/TICKET-000.evidence.json
pull_request:
approval: human_before_merge
---

## Outcome

State the observable result in one or two sentences.

## Context and constraints

Relevant project architecture, conventions, user/business rules, and non-goals.

## Acceptance criteria

- [ ] AC-01: observable and testable condition

## Dependencies

- Depends on:
- Blocked by:
- Shared contracts or side effects:

## Plan and ownership

- [ ] Opus approved plan
- [ ] `owner_files` locked
- [ ] Concurrency conflicts checked

## Execution

- [ ] Haiku worker launched in isolated worktree
- [ ] Implementation complete
- [ ] Local targeted tests complete
- Worktree path:
- Base SHA:
- Commit SHA:
- Changed files:

## Independent verification

| Check | Command | Exit code | Result |
|---|---|---:|---|
| Unit | | | |
| Integration/contract | | | |
| Lint | | | |
| Typecheck | | | |
| Build | | | |

## Review

- Findings:
- Resolutions:
- Accepted risks:

## Evidence and PR

- Evidence file:
- PR title:
- PR URL:
- CI status:
- Human approval / merge status:

## Completion

A task is `done` only after required checks pass on the reviewed commit, evidence is recorded, Opus reviews it, and the human approval/merge policy is satisfied.
