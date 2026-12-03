# Codebase Entropy and the Architecture-Deepening Loop

**Status:** implementation-agent guidance; a repeatable review loop, not a runtime
**Source:** a video transcript on rescuing AI-degraded codebases (deep modules, seams, adapters), reduced to rules this repository can apply
**Audience:** engineering owner, architecture advisor, coordinator, implementation agents and reviewers
**Related:** [Design-first playbook](design-first-ai-native-engineering-playbook.md), [Discussion-to-implementation map](ai-native-discussion-to-implementation-map.md), [Architecture learning lab](architecture-learning-lab.md)

This document adds the *cure* to the playbook's *prevention* ("Deep modules, simple interfaces", test seams in section 14.5). It does not add an orchestrator, task store or runtime. Reuse the existing ticket, worktree, verifier and review-loop contracts.

## 1. The problem: AI accelerates software entropy

Agents are strong tactical programmers: they change code quickly. Each change made without the whole codebase in view can add small inconsistencies that make the next change harder. These compound into a "ball of mud".

Typical symptoms:

- The same rule is implemented twice (for example front end and back end) with no shared module, so the copies drift.
- Many shallow modules: wrappers whose interface is as complex as their body.
- A change to one concept touches many files (low locality).
- Behaviour that cannot be tested at a stable boundary because no clean seam exists.

Fast generation raises the rate of entropy. The countermeasure is a scheduled, human-judged improvement loop, not more generation.

## 2. Shared vocabulary

Use these terms exactly in specs, tickets, reviews and prompts so agents and humans mean the same thing.

| Term | Meaning |
| --- | --- |
| Module | A unit of the application: a set of components forming a page, the functions responsible for authentication, the chosen logger |
| Interface | Everything a caller must know to use the module correctly: signatures, ordering rules, errors, invariants, documentation |
| Implementation | What is inside the module and runs when the interface is called |
| Deep module | Hides a lot of implementation behind a small interface |
| Shallow module | Complex interface, little implementation behind it |
| Depth | Behaviour a caller can exercise per unit of interface it must learn |
| Seam | The place where a module's interface lives and where it can be tested or substituted |
| Adapter | A concrete implementation that satisfies the interface at a seam (real clock, fake clock for tests) |
| Locality | Changes, bugs and fixes for a concept concentrate in one place; co-locate what changes together |
| Leverage | Capability a caller gains per unit of interface learned; deeper modules give more |

Deep modules are better because callers learn less and maintainers change less. Aim at two outcomes: **locality for maintainers** and **leverage for callers**.

## 3. The deepening loop

Run this loop on a schedule (every few days on a fast-moving codebase) and before introducing agents into a legacy codebase. It is a human-in-the-loop process: **it must not run unattended or auto-merge**.

1. **Explore (agent, read-only).** Survey the codebase and list candidate deepening opportunities. For each candidate record: the concept, the files involved, the symptom (duplication, shallow wrapper, scattered change, missing seam), and the expected gain in locality or leverage.
2. **Choose (human).** The owner picks one candidate. Judgment about long-term health stays with the human; the agent does not self-select.
3. **Grill (human and advisor).** Using the interview step from playbook 14.2, resolve open questions with concrete code from both sides of the seam. Record the decisions.
4. **Propose a shape.** Sketch the target interface (signatures only), which functions become the module's public surface, which become internal, and where the seam sits. Name the adapters needed (real and test).
5. **Specify tests at the seam.** Agree the smallest useful seam per the playbook section 14.5 and state what it proves and what it does not.
6. **Issue.** Write the result as a ticket using the existing ticket template, with disjoint file ownership, so a bounded worker implements it in its own worktree.
7. **Verify and review.** The independent verifier runs the seam tests; the reviewer checks that depth increased (smaller interface per behaviour) and no second copy of the rule remains.

Exit criteria per candidate: one module owns the concept, callers use only its interface, a test exists at the seam, and duplicate implementations are removed.

## 4. Candidate checklist for the explore step

Report a candidate only with evidence (file paths and a one-line reason):

- Two or more implementations of one rule with no shared seam.
- A wrapper whose interface mirrors the thing it wraps.
- A concept whose change set repeatedly spans many directories (check `git log` co-change).
- Logic reachable only through UI or network because no module boundary exists.
- A dependency that cannot be replaced in tests (clock, network, filesystem, model provider) because there is no adapter seam.

Rank by expected locality and leverage gain per unit of work. Do not report style issues.

## 5. Legacy codebases: tests first, at the seams

A legacy codebase is a codebase that is hard to change. Before agents change it:

1. Find or create seams around the riskiest concepts (deepening loop steps 1 to 5).
2. Add tests at those seams, using fake adapters for slow or nondeterministic dependencies.
3. Only then let agents make changes behind the seams.

Better seams give better tests, and better tests give better agent output. This is the harness the verifier depends on.

## 6. Mapping to this repository

| Need | Existing artifact to reuse |
| --- | --- |
| Design interview and test-seam agreement | [Playbook sections 14.2 (interview) and 14.5 (test seams)](design-first-ai-native-engineering-playbook.md) |
| Ticket and evidence templates | [Design-first artifact templates](design-first-workflow-artifact-templates.md), `packs/review-loop` |
| Parallel bounded implementation | `packs/frontend` ticket worker, one worktree per ticket |
| Independent verification and review | `skills/review-loop`, `skills/supervised-code-review` |
| Hexagonal and boundary study | [Architecture learning lab](architecture-learning-lab.md) |

## 7. Agent implementation guide

Do **not** add a new orchestrator. The following are implemented in `skills/architecture-deepening/` (skill and `templates/candidate-report.template.md`):

1. A skill `skills/architecture-deepening/SKILL.md` that runs steps 1 to 4 above, registered in `registry/skills.json`, read-only until the owner approves a candidate.
2. A candidate-report template (concept, files, symptom, gain, evidence) beside the existing ticket templates.
3. A review-loop checklist line: "interface smaller per behaviour; no duplicate rule remains".

Acceptance: the skill refuses to edit files before an owner-approved candidate, every reported candidate cites file evidence, and `python3 tests/skills/validate_registry.py` passes.

## 8. Benefits

- Slows entropy that fast generation creates.
- Makes agent work safer: bounded modules with testable seams.
- Keeps strategy with the human and tactics with agents.
- Produces tickets an unattended worker can implement without guessing the design.
