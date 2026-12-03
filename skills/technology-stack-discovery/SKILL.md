---
name: technology-stack-discovery
description: Inspect and classify languages, frameworks, libraries, tooling, and engineering practices in a target repository. Use before technology selection, frontend/backend implementation planning, framework upgrades, or stack compatibility reviews.
---

# Technology stack discovery

Use this skill to understand the target project's actual technology stack and select only relevant engineering guidance. This is a discovery and decision procedure, not a command to install every technology in the catalog.

## Read first

1. Read applicable project instructions and the repository README.
2. Read `docs/frontend-engineering/technology-capability-catalog.md` from this kit when available.
3. Read relevant architecture decisions, manifests, lockfiles, compiler/build/test configuration, and CI workflows.
4. Load a framework-specific skill only when the task and project evidence require it.

## Required behavior

- Inspect before changing. Never infer adoption from a suggested technology list.
- Separate detected, declared, used, configured, tested, runtime-verified, candidate, and unknown states.
- Separate catalog presence, agent/tool runtime availability, project adoption, and demonstrated task performance. Never infer human or agent proficiency, years of experience, or production use from a title, degree, course, résumé/profile keyword list, or technology catalog.
- Treat profile screenshots and skill lists as discovery inputs only. Preserve only visible evidence; never guess hidden or omitted skills.
- Record exact versions only when observed.
- Distinguish direct dependencies from transitive dependencies and project-local dependencies from globally installed tools.
- Preserve the project's package manager, framework, architecture, and established conventions unless a concrete need justifies change.
- Use official documentation for the exact installed version before relying on version-sensitive APIs.
- Do not install, upgrade, migrate, or replace technologies merely because they appear in the catalog.
- Explain the problem, alternatives, compatibility, maintenance/security impact, acceptance criteria, and rollback before proposing adoption.
- Ask for human approval before consequential architecture or production changes.
- Never expose secrets, environment values, tokens, or private machine state while inventorying.

## Output

For a focused task, provide only a concise relevant inventory:

- language/framework/runtime and observed versions;
- relevant libraries and tooling;
- evidence state and source paths;
- project conventions to preserve;
- relevant skill(s) and validation commands;
- unknowns, risks, and any justified technology proposal.

Do not generate a full stack report for a trivial change. Do not describe a candidate as installed, supported in production, or verified without evidence.

## Agent boundaries

This skill does not own dependency manifests, project architecture, task state, provider routing, or deployment. The target repository remains authoritative for project adoption. This skill provides discovery and decision guidance only.
