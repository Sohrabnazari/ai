# Shared engineering core

The core is the provider-neutral source of engineering policy and workflow.

- `instructions/AGENTS.md` is the canonical instruction entrypoint. Keep provider mechanics out of it.
- `instructions/` contains the shared principles and standards referenced by that entrypoint.
- `workflows/` defines the lifecycle steps agents follow.
- `contracts/` defines the required shape and ownership rules for agents, tasks, and evidence.

Provider files should point to the core rather than copy its rules. Packs may specialize a workflow, but must not silently redefine core safety or evidence requirements.

## Change policy

1. Make shared policy changes here once.
2. Update provider pointers only when the provider's loading mechanism changes.
3. Keep project-specific commands and architecture in the target project.
4. Keep pack-specific behavior in the relevant pack.
5. Update the changelog when a change affects users or installed behavior.
