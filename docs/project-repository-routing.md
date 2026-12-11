# Project repository routing and ownership

## Purpose

Give each independently deployable application or service a clear GitHub repository owner without fragmenting cohesive monorepos or creating duplicate repositories. This is a repository-boundary policy, not a new runtime service.

## Ownership model

- **Global AI kit (`Sohrabnazari/ai`):** shared instructions, skills, provider adapters, schemas, templates, reusable workflows, and installers.
- **Application repository:** application source, tests, deployment configuration, project-specific instructions, Project Brain, and application issues/PRs.
- **Project registry:** a project-local `.ai/repositories.json` maps application roots/subprojects to canonical GitHub repositories.
- **Brain:** personal knowledge and planning; keep private Brain data out of the public kit and application source.

An independently deployable application, service, or subproject gets its own related repository by default. A package or library does not automatically qualify. Keep shared code together when it is released, deployed, secured, or versioned atomically with its host application. Respect intentional existing monorepo boundaries.

## Command

The provider-neutral `/project-repo` procedure lives in [`commands/project-repo.md`](../commands/project-repo.md). Agents must run it when an application's repository is unknown or ambiguous. Providers without slash commands follow the same procedure directly.

| Invocation | Behavior |
|---|---|
| `/project-repo resolve <path-or-project>` | Inspect project identity, search accessible repositories, verify candidates, then reuse or propose creation |
| `/project-repo audit <root>` | Inventory app/subproject boundaries and report mapping gaps without writes |

## Resolution algorithm

1. Read instructions, manifests, workspace configuration, build/deployment definitions, Git remotes, and existing mappings.
2. Discover deployable application/service roots using workspace metadata and dependency graphs, not directory names alone.
3. Search accessible repositories under configured owners by exact/normalized name, remote URL, description, and project identity.
4. Inspect candidate README, default branch, activity, and source identity where possible.
5. Reuse a verified match. If none exists, confirm owner/visibility and obtain approval before creation. If ambiguous, ask rather than creating another repository.
6. Record the result in `.ai/repositories.json`; preserve existing mappings and validate unique project paths.
7. Inspect local history/remotes/worktree before connecting. Never overwrite remotes, rewrite history, or force-push.
8. Perform application work and create issues/branches/PRs in the mapped application repository. Link coordinated PRs across repositories.

## Mapping manifest

The project-local `.ai/repositories.json` should contain a schema version and repository entries with project path/name, relationship (`application`, `service`, `subproject`, `shared-library`, or `monorepo`), canonical `owner/name`, URL, default branch, visibility, and resolution status.

Example (illustrative only; it does not assert that this repository exists):

```json
{
  "schema_version": 1,
  "repositories": [{
    "project_path": "apps/customer-portal",
    "project_name": "customer-portal",
    "relationship": "application",
    "repository": "Sohrabnazari/customer-portal",
    "url": "https://github.com/Sohrabnazari/customer-portal",
    "default_branch": "main",
    "visibility": "private",
    "resolution_status": "verified"
  }]
}
```

Never store tokens, credentials, account identifiers, private runtime records, or personal Brain content in this manifest.

## Approval and safety

- Searching and inspecting are read-only.
- Repository creation, visibility selection, remote changes, history import, pushes, permission changes, deletion, and archival require explicit approval.
- Never create a public repository by default or create one merely because a folder/package exists.
- Use authenticated GitHub CLI/integration without exposing credentials.
- If GitHub access is unavailable, report the proposed owner/name and do not claim creation.

## Implementation phases

1. Adopt shared instructions and the command procedure.
2. Add/validate the project-local repository mapping contract without breaking projects that have no manifest.
3. Optionally implement a read-only inventory/search helper; keep create/remote changes as explicit approved operations.
4. Integrate repository resolution into project bootstrap and agent task routing so branches, worktrees, issues, PRs, and evidence go to the owning repository.
5. Test exact matches, existing remotes, ambiguous/no matches, unavailable access, monorepo libraries, nested deployable apps, empty repositories, and dirty worktrees.

## Acceptance criteria

- [ ] Shared instructions define `/project-repo resolve` and `/project-repo audit`.
- [ ] Provider-neutral procedure works even without slash-command support.
- [ ] Existing repositories are searched and verified before creation is proposed.
- [ ] Each independently deployable app/service/subproject maps to one canonical repository.
- [ ] Shared libraries and atomic monorepo packages are not split automatically.
- [ ] Ambiguity requires human selection; visibility is never guessed.
- [ ] Mappings exclude credentials and private runtime data.
- [ ] Creation and remote/history changes require approval and preserve existing work.
- [ ] Application PRs go to the owning repository; generic kit changes remain in this kit.

## Status and validation

**Status: instruction/specification only.** This change does not implement an automated resolver, create any application repository, change any remote, or migrate application code. Validate Markdown links and review approval boundaries before treating the command as adopted.