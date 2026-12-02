# Claude Pro profile for subscription orchestration

## Responsibility

Claude Code is the engineering lead:
- inspect project instructions and repository state;
- define architecture, task boundaries and acceptance criteria;
- decompose work into bounded tasks;
- review actual diffs and verification evidence;
- request corrections and decide whether work meets acceptance criteria.

Grok is the implementation provider in this profile. Claude remains the final AI reviewer; the human remains the merge/release approver.

## Subscription constraints

Use Claude Code through the supported Claude Pro sign-in. Do not configure Anthropic API keys, API billing, undocumented session-token reuse or token extraction as part of this profile.

Subscription usage limits are not equivalent to an unlimited API. The scheduler must treat quota/rate-limit errors as a pause/queue condition, not as a reason to silently switch providers.

## Settings guidance

The global and project settings templates remain owned by `providers/claude/settings/`. This profile must be additive and opt-in:
- back up existing settings before any user-approved change;
- validate keys against the official Claude Code settings schema/reference before writing;
- keep project-shared guardrails in project scope and personal preferences in user scope;
- never overwrite an existing `~/.claude/settings.json` automatically;
- never enable bypass-permissions mode for unattended work;
- keep secrets denied and require approval for push, merge, deployment, destructive commands and permission changes.

Do not copy community-only or undocumented settings keys into a managed template without schema and runtime verification.
