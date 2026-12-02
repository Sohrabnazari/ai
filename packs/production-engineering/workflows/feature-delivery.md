# Workflow: feature delivery

1. Product Manager confirms outcome and acceptance criteria.
2. Explorer maps relevant code, dependencies, tests, and conventions.
3. Architects review contracts when changes cross boundaries.
4. Luna decomposes work into tasks with dependencies and non-overlapping `owner_files`.
5. Frontend, Backend, Database, and QA prepare work in parallel only where dependencies permit.
6. Builders implement in isolated branches/worktrees and add tests.
7. Integrator validates API compatibility, migrations, and cross-module behavior.
8. Verifier runs required commands and records exit codes and artifacts.
9. Independent Code Reviewer performs read-only review; findings return to builder.
10. Security and QA review risk-appropriate requirements.
11. Human approves protected-branch merge.
12. Update docs, evidence, and release notes.

Exit: acceptance evidence exists, mandatory checks pass, findings are resolved or explicitly accepted, and approvals are recorded.
