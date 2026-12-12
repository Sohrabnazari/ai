---
name: supervised-feature-development
description: Plan and implement a feature through approval-gated, evidence-backed engineering. Use when the user asks to build or change a feature and wants a reviewed plan before code is edited.
---
# Supervised feature development
Use the canonical `core/workflows/` and `packs/review-loop/` contracts; do not create a competing task database.
1. Inspect Git status, project instructions, architecture, scripts, and nearby implementations.
2. Clarify acceptance criteria, constraints, non-goals, and affected projects.
3. Identify files/dependencies and assign disjoint write ownership before parallel work.
4. Produce the plan and wait for explicit human approval before editing.
5. Implement the smallest coherent change; add a failing regression test first when practical.
6. Run repository-defined lint, typecheck, test, and build checks as appropriate.
7. Request independent read-only review and address material findings.
8. Record evidence from actual command outputs and exit codes.
9. Ask before commit, push, PR creation, merge, release, or deployment.
10. Report files, verification, risks, and rollback.
