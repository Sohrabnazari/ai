# Planning workflow

## Goal

Create an executable plan before implementation.

## Steps

1. Inspect the repository, current branch, status, relevant code, and project commands.
2. Split the work into independently verifiable tasks.
3. Give each task a stable ID, outcome, acceptance criteria, dependencies, and size.
4. Name the exact `owner_files` for each task. Include generated files only when their source is also understood.
5. Identify tests, migration needs, documentation updates, and operational impacts.
6. Check whether parallel tasks have overlapping files or shared side effects.
7. Ask an advisor/reviewer to inspect the plan when the review-loop pack is enabled.
8. Revise the plan and record decisions before implementation.

## Output

A task plan with ordered tasks, dependencies, owner files, acceptance criteria, verification commands, and known risks.

Do not mark a task ready if its ownership, acceptance criteria, or critical dependency is unclear.
