---
description: Resolve, register, create, or reuse the GitHub repository for an application or subproject.
---

# /project-repo

Run this command for an application, service, or independently deployable subproject when its owning GitHub repository is unknown or ambiguous.

## Usage

- `/project-repo resolve <path-or-project>` — inspect the target, search accessible GitHub repositories, verify candidates, then reuse one or propose creation.
- `/project-repo audit <root>` — inventory application/subproject boundaries and report missing, duplicate, or ambiguous mappings without writes.

## Procedure

1. Inspect root and nested instructions, manifests, workspace configuration, deployment/build definitions, Git remotes, and existing `.ai/repositories.json`.
2. Identify independently deployable application/service roots. In Nx or another monorepo, inspect project metadata and dependency boundaries; do not treat every library/package as a separate repository.
3. Search all accessible repositories under configured owners. Match exact/normalized names, known remote URLs, descriptions, and project identity. Inspect README, default branch, activity, and source identity where possible. A name match alone is insufficient.
4. Reuse a verified match. If none exists, confirm owner and visibility and obtain explicit approval before creating it. Never default to public. If candidates are ambiguous, ask rather than creating a duplicate.
5. Record verified mappings in the project-local `.ai/repositories.json`: schema version, project path/name, relationship, canonical `owner/name`, URL, default branch, visibility, and resolution status. Preserve existing entries. Never store credentials, tokens, account identifiers, or private runtime data.
6. Before changing remotes, inspect current remotes, history, and working-tree state. Never overwrite a remote, rewrite history, or force-push. Preserve local code and use a reviewed import strategy.
7. Application code, tests, issues, branches, and PRs belong in the owning application repository. Cross-repository changes must be coordinated and linked. Generic reusable instructions, skills, contracts, templates, and provider adapters belong in `Sohrabnazari/ai`; personal Brain data stays separate.
8. Report whether the repository was reused or created, why, canonical URL, local path, default branch, manifest changes, and remaining operator actions. Do not claim success until GitHub confirms it.

## Approval and safety

- Search and inspection are read-only.
- Creating repositories, choosing visibility, changing remotes, importing/pushing history, changing permissions, deleting, or archiving requires explicit user approval.
- Never create a repository merely because a folder, package, or Nx library exists.
- Use authenticated GitHub CLI/integration without exposing credentials in commands, files, logs, or prompts.
- If GitHub access is unavailable, report the proposed owner/name and stop short of claiming the repository exists.

## Examples

```text
/project-repo resolve ./apps/customer-portal
/project-repo resolve ./services/billing
/project-repo audit .
```