# Agent Router contract

## Responsibility

Resolve a task role to an allowed provider and exact model. The router is deterministic policy, not an LLM that invents model choices.

## Default profile

| Role | Provider | Model |
|---|---|---|
| Advisor / primary planner | Claude Code | `opus` |
| Implementer | Claude Code | `haiku` |
| Explorer | Claude Code | `haiku` |
| Reviewer | Claude Code | `haiku` |
| Verifier / test worker | Claude Code | `haiku` |
| Documentation worker | Claude Code | `haiku` |

Every delegated task uses Haiku. The primary Opus session remains the advisor and decision owner.

## Input

- Task ID and project policy.
- Requested role.
- Configured provider/model profile.
- Provider capability and availability information.
- Allowed tools and execution mode.

## Output

- Resolved provider and model ID.
- Role and routing policy version.
- Allowed tools/capabilities.
- Routing reason or a blocking reason.

## Rules

1. Do not infer model IDs from display names.
2. Do not silently fall back from Opus or Haiku to another model.
3. If the required model or provider is unavailable, return a blocked route with a reason.
4. A worker cannot promote itself to advisor or change its model.
5. Keep role names independent from provider/model identifiers.
6. Record the resolved provider/model on every run attempt.
7. Model routing does not grant tools or expand task write scope.

## Acceptance

- Advisor routes to Opus.
- All delegated task roles route to Haiku.
- Unavailable required models produce a blocked result.
- Provider capability gaps are explicit and testable.
