# Learning and correction policy

## Purpose

Turn explicit user feedback and sufficiently supported performance observations into controlled, reviewable improvements to voice and workflow instructions. This is file-based policy maintenance, not model fine-tuning.

## Correction record

Every correction is append-only and records:
- Stable correction ID and UTC creation timestamp.
- Exact user instruction or observation; distinguish direct user feedback from agent inference.
- Scope: platform, format, pillar, voice, factuality, workflow, or schedule.
- Before/after example where useful, with private or confidential material removed.
- Source/evidence references and confidence.
- Affected guide or role contract, proposed change, owner, approval state, and superseded correction ID.
- Review date and outcome.

Use the correction-record template. Never overwrite the original correction; append a superseding record when the user changes direction.

## Precedence

1. Privacy, safety, platform-policy, and human approval controls are immutable to agent self-editing.
2. Explicit, current user corrections.
3. User-approved positioning and voice guide.
4. Verified examples from the user's own published writing.
5. Role defaults and model preferences.

A correction cannot authorize a new account, destination, action, credential, or publishing permission.

## Learning loop

1. Capture feedback or an observable drafting defect.
2. Classify it as fact, voice, audience, platform fit, privacy, or workflow.
3. Link the exact draft revision and evidence.
4. Propose a narrow correction; do not rewrite unrelated instructions.
5. Ask the user to approve changes to canonical voice/positioning guidance.
6. Version the approved guide and retain the prior version.
7. Apply the correction to future drafts and record whether the defect recurs.
8. Review the correction at the next monthly voice review; keep, amend, or supersede it.

## Performance-derived learning

- Use only authorized, source-backed metrics with a named definition, unit, capture time, timezone, and reporting window.
- Keep metrics platform-native. Do not rank LinkedIn impressions against X views, GitHub visitors, or blog search clicks.
- Missing values are unknown, never zero.
- Directional analysis requires a configurable minimum sample. Defaults: 8 posts per social platform, 3 blog articles, or 3 GitHub project milestones within comparable windows. Below the floor, report descriptive observations only.
- These floors are operational safeguards, not claims of statistical significance.
- A performance correlation is a hypothesis, not proof of causation. Recommend one small experiment at a time.
- Analytics may suggest a correction; only the user can approve changes to canonical voice, strategy, or policy.

## Forbidden self-modification

Agents must not independently alter privacy rules, approval requirements, source trust, retention, account scopes, schedules that trigger external actions, or credential handling. Do not delete negative feedback or weak-performing examples to improve reported results.
