# Project technology profile

> Copy this file into the target project's existing engineering documentation location. Keep project-specific values here, not in the generic AI template repository. Never include secrets, tokens, private endpoints or customer data.

## Profile metadata

- Project:
- Repository:
- Default branch:
- Profile owner:
- Last inspected:
- Source revision / commit:
- Profile status: `draft` | `reviewed` | `verified`

## Evidence rules

Use one status per technology:

- `declared`: found in a manifest, lockfile or configuration.
- `observed-in-source`: confirmed by imports, source code or active configuration.
- `runtime-verified`: confirmed by an executable check in the target environment.
- `planned`: documented as future work.
- `unknown`: insufficient evidence.
- `not-applicable`: not part of this project.

A manifest declaration alone is not runtime verification.

## Languages and runtimes

| Technology | Version / constraint | Status | Evidence source | Notes |
|---|---|---|---|---|
| | | | | |

## Frameworks and workspace

| Technology | Version | Router / adapter / workspace role | Status | Evidence source |
|---|---|---|---|---|
| | | | | |

## Frontend libraries and architecture

| Concern | Technology | Actual usage / boundary | Status | Evidence source |
|---|---|---|---|---|
| UI and styling | | | | |
| Server state / data fetching | | | | |
| Client state | | | | |
| HTTP / API contracts | | | | |
| Forms and validation | | | | |
| Localization / RTL / dates | | | | |
| Tables / drag and drop | | | | |
| Charts / media | | | | |

## Backend and infrastructure integrations

| Concern | Technology | Ownership / integration boundary | Status | Evidence source |
|---|---|---|---|---|
| API / service framework | | | | |
| Database | | | | |
| Cache / queue | | | | |
| RPC / messaging | | | | |
| Containers / deployment | | | | |
| Observability | | | | |

## Quality and developer tooling

| Concern | Tool | Version / configuration | Status | Evidence source |
|---|---|---|---|---|
| Package manager | | | | |
| Build | | | | |
| Lint / formatting | | | | |
| Type checking | | | | |
| Unit / component tests | | | | |
| E2E tests | | | | |
| Component documentation | | | | |
| CI workflows | | | | |

## Commands verified from the project

| Purpose | Exact command | Source (script/target/workflow) | Last result / exit code |
|---|---|---|---|
| Development | | | |
| Build | | | |
| Lint | | | |
| Type check | | | |
| Unit/component tests | | | |
| E2E tests | | | |
| Storybook/docs | | | |

Do not invent commands. If a command is absent, record `not configured`.

## Architecture and compatibility findings

- Routing and rendering model:
- State ownership:
- API and error-handling conventions:
- Nx/workspace boundaries (if applicable):
- Authentication and authorization boundaries:
- Accessibility and localization requirements:
- Version compatibility risks:
- Performance constraints:
- Known limitations:

## Skill and agent mapping

| Skill / role | Why it applies | Required context | Status |
|---|---|---|---|
| | | | |

Load only skills that match the detected project. If no specialized skill exists, use generic engineering roles and document the gap.

## Unknowns and decisions required

| Question / risk | Impact | Evidence still needed | Owner / decision |
|---|---|---|---|
| | | | |

## Verification record

- [ ] Repository instructions and architecture inspected.
- [ ] Manifest and lockfile inspected.
- [ ] Framework/workspace configuration inspected.
- [ ] Representative source usage inspected.
- [ ] CI and package scripts inspected.
- [ ] Versions and compatibility concerns recorded.
- [ ] Exact quality-gate commands verified.
- [ ] Independent review completed where required.

## Change history

| Date | Revision | Change | Evidence |
|---|---|---|---|
| | | | |
