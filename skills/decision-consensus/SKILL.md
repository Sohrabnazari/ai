---
name: decision-consensus
description: Improve a hard design or research decision by running several independent fresh-context proposals, comparing where they agree, and holding a short structured debate on where they differ, before a human decides. Use for architecture choices, ambiguous requirements and plans with high cost of error; not for routine code changes.
---

# Decision consensus

One agent run is one sample. For decisions where a wrong answer is expensive, several independent samples show which parts of an answer are stable and which are noise. This skill is for decisions and plans. Code changes go through `review-loop` instead.

## When to use

- An architecture, data-model, vendor or migration choice that is costly to reverse.
- A requirement that can be read several ways.
- A plan whose first version came out of one long session.

Do not use it for small or easily reversed changes; it multiplies cost by the number of runs.

## Steps

1. **Contract.** Write the question as a prompt contract (`prompt-contract` skill): the decision, constraints, the options already known, and what a good answer must include (trade-offs, risks, a recommendation).
2. **Independent proposals.** Start N proposers, usually 3, each with a fresh context and only the contract and the files it names. They must not see each other's output. Use cheaper models for proposers when the question is well bounded; use different providers when model bias is the concern.
3. **Compare.** One fresh synthesizer reads only the proposals and produces: points all proposals share (stable), points where they differ (contested), and anything only one raised that changes the decision.
4. **Debate the contested points.** For each contested point, give the proposers each other's arguments for one round and ask for a rebuttal or a concession with reasons. Stop after two rounds; more rounds converge on agreement, not on truth.
5. **Decide.** Present the stable points, the remaining disagreements with each side's best argument, and a recommendation. A human owner makes the decision and records it (for example as an ADR under `docs/decisions/` or the project's equivalent).

## Guardrails

- Proposers and the synthesizer are read-only. None of them edits files or runs side-effecting commands.
- Agreement is evidence of stability, not of correctness. Verify factual claims (versions, limits, prices) against primary sources before the decision.
- Record N, the models used and the cost, so the team can judge whether the extra runs paid off. The `multi-agent-evaluation` skill covers measuring that properly.
