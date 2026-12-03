---
name: ambition-driven-engineering
description: Turn task-shaped requests into bounded, verifiable engineering outcomes using altitude, professional depth, cross-disciplinary range, and independent verification. Use during discovery and planning when the user wants a better outcome, expert-quality work, or a complex task may benefit from multiple perspectives.
---

# Ambition-driven engineering

Read `docs/ambition-driven-agent-execution.md` from the Sohrabnazari/ai template when available. This skill is a decision procedure, not an orchestrator or permission grant.

## Rules

- Preserve the user's intent. Never silently replace the requested outcome or expand scope.
- Reuse the target project's instructions, Engineering OS, Agent Intelligence, skills, task contracts, worktree manager, and Review Loop.
- Inspect before proposing changes. Do not assume a skill, language, tool, provider, or runtime is installed because it appears in a catalog.
- Be ambitious about outcomes and rigor, conservative about permissions, irreversible actions, and unsupported claims.
- Do not insist an infeasible target is solvable. State evidence, constraints, alternatives, and what remains unknown.
- The builder must not be the sole judge of consequential work.
- Use the smallest sufficient agent crew. More agents are not automatically better.
- Require explicit approval for consequential architecture, security, data, billing, permission, push, merge, release, and deployment actions.

## Procedure

1. **Altitude — clarify the outcome.**
   - Translate the requested action into the immediate result and the broader user/operational outcome.
   - State the beneficiary, measurable success signals, baseline, constraints, non-goals, budget, and stop conditions.
   - If the outcome is subjective or unclear, use the existing design interview process; do not invent acceptance criteria.

2. **Depth — choose professional methods.**
   - Ask what a competent specialist would inspect, what raw evidence they would use, which domain tools/methods are appropriate, and what independent judge can validate the result.
   - Inspect the real codebase, configuration, versions, interfaces, data, and tests.
   - Set stretch targets as hypotheses, not promises. Measure changes and explain infeasibility honestly.

3. **Range — select perspectives.**
   - Convert artifact nouns into the user action or decision they serve.
   - Identify only the specialist perspectives likely to reveal important alternatives or risks.
   - Use parallel read-only exploration where independent; use isolated worktrees and disjoint file ownership for parallel writers.
   - Include a skeptical/red-team reviewer for high-impact work and reconcile dissent explicitly.

4. **Calibrate and authorize.**
   - Choose the least complex execution pattern that can achieve the outcome.
   - Bound experiments by time, cost, scope, and reversibility.
   - Separate permitted local work from actions requiring owner approval.
   - If ambiguity, risk, or budget exceeds the approved boundary, stop and ask.

5. **Execute and verify.**
   - Produce or update the approved plan using existing task contracts.
   - Delegate bounded tasks to existing specialist skills/roles; do not create duplicate registries, task stores, or orchestration.
   - Verify with objective tools and an independent reviewer. Record actual commands, exit codes, versions, evidence, failures, and limitations.
   - Mark work complete only when the existing acceptance/evidence contract is satisfied.

6. **Learn without unsafe promotion.**
   - Record reusable lessons with provenance.
   - Keep project-specific details in the Project Brain.
   - Propose generalizable skill or template changes for owner review; never automatically promote private or unverified content.

## Output

For non-trivial work, report:

- Approved outcome and measurable acceptance criteria.
- Altitude/depth/range decisions and assumptions.
- Selected specialists/tools and why they are necessary.
- Execution pattern, ownership boundaries, budget, and stop conditions.
- Independent verification method and evidence.
- Risks, unresolved dissent, human decisions, and rollback.

For small tasks, use the procedure internally and keep the response concise.

## Existing skill composition

Invoke only when justified:

- `design-first` / design interview guidance for ambiguous product or architecture decisions.
- `technology-stack-discovery` before selecting or changing technology.
- `supervised-feature-development` for approval-gated implementation.
- `architecture-deepening` for evidence-based architecture seam analysis.
- `agent-software-factory` for approved, sandboxed backlog execution.
- `loop-harness` for long-running work with fresh-context iterations.
- `multi-agent-evaluation` when comparing single-agent and multi-agent configurations.
- `review-loop` for independent review and verification.

These skills retain their own responsibilities. Do not duplicate their workflows inside this skill.
