---
name: architecture-deepening
description: Find and shape architecture-deepening opportunities (duplicated rules, shallow modules, missing seams) in a codebase, with the owner choosing each candidate. Read-only until the owner approves a candidate. Use for periodic codebase health reviews and before introducing agents into a legacy codebase.
---

# Architecture deepening

Follow `docs/codebase-entropy-and-architecture-deepening.md` of `Sohrabnazari/ai`. Use its vocabulary exactly: module, interface, implementation, depth, seam, adapter, locality, leverage.

## Rules

- Read-only until the owner approves one candidate. Do not edit files, create branches, or open pull requests before that.
- The owner chooses the candidate. Never self-select or batch several candidates into one change.
- Report only candidates with file evidence. No style findings.
- Never run unattended or auto-merge.

## Steps

1. **Explore.** Survey the codebase read-only. For each candidate fill `templates/candidate-report.template.md`: concept, files, symptom, evidence, expected locality or leverage gain, effort. Symptoms to look for: one rule implemented twice with no shared seam; wrappers whose interface mirrors what they wrap; a concept whose changes span many directories (check `git log` co-change); logic reachable only through UI or network; dependencies with no adapter seam (clock, network, filesystem, model provider).
2. **Rank and present.** Rank by expected gain per unit of work. Stop and ask the owner to choose one.
3. **Grill.** For the chosen candidate, ask focused questions grounded in concrete code from both sides of the seam. Record decisions. Offer a recommended answer for each question; the owner decides.
4. **Propose a shape.** Give the target interface as signatures only: public surface, internal parts, seam location, real and test adapters.
5. **Specify seam tests.** State the smallest useful seam, what a test there proves, and what it does not.
6. **Ticket.** Write the result with the project's ticket template, with disjoint file ownership, so a bounded worker can implement it in its own worktree.

## Done

The candidate is a ticket the owner approved. Exit criteria for the later implementation: one module owns the concept, callers use only its interface, a seam test exists, no duplicate implementation remains.
