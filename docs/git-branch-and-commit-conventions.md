# Git branch and commit conventions for AI-native engineering

## Purpose

Branch names and commit messages are small, structured interfaces between developers, coding agents, reviewers, CI, release automation, and repository history. A consistent convention makes intent machine-readable without requiring an agent to infer what a change means.

This document turns the supplied Commitlint configuration and branch-naming discussion into an implementation-ready policy. It is a specification, not a claim that branch validation or hooks are already installed in every target project.

## Policy

### Branch names

Use:

```text
<type>/<short-kebab-case-description>
```

Examples:

```text
feat/auth-login
fix/payment-timeout
refactor/user-service
perf/dashboard-rendering
docs/commit-policy
test/api-contracts
chore/update-dependencies
```

The branch type should normally match the commit type. Use lowercase ASCII, digits and single hyphens in the description. Keep names short, descriptive and stable. Do not put spaces, underscores, issue-title prose or temporary agent names in the description.

Recommended branch types:

- `feat`, `fix`, `refactor`, `perf`, `style`, `test`, `docs`
- `build`, `ci`, `chore`, `revert`, `security`, `translation`
- `changeset`, `conflict`, `deploy`

A repository may narrow or extend this list to match its release process. Do not force-renaming existing branches as part of an unrelated change.

Protected and automation-owned names need explicit treatment. At minimum, preserve the repository's default branch and any existing long-lived integration branches. Decide whether to allow release branches and bot namespaces such as `dependabot/**`, `renovate/**`, and GitHub merge-queue refs before enforcing a strict pattern. Do not accidentally block automation-created branches.

### Commit messages

Use Conventional Commits:

```text
<type>(<optional-scope>): <imperative, lowercase subject>

<optional body explaining context and trade-offs>

<optional footers, including issue references or BREAKING CHANGE>
```

Examples:

```text
feat(auth): add refresh-token rotation
fix(payment): handle gateway timeouts
refactor(user): isolate profile mapping
perf(table): avoid redundant row calculations
docs(git): explain branch and commit policy
test(api): cover invalid pagination input
```

The commit type describes the semantic intent:

| Type | Use |
| --- | --- |
| `feat` | Adds user-visible or developer-facing functionality |
| `fix` | Corrects a defect |
| `refactor` | Changes internal structure without changing behavior |
| `perf` | Improves measured or reasoned performance |
| `style` | Formatting-only changes with no behavior change |
| `build` | Build system or dependency changes |
| `docs` | Documentation changes |
| `test` | Adds or corrects tests |
| `ci` | CI configuration and automation |
| `revert` | Reverts an earlier commit |
| `chore` | Maintenance not covered by a more precise type |
| `security` | Security hardening or vulnerability remediation |
| `translation` | Translation/localization changes |
| `changeset` | Changeset/release metadata |
| `conflict` | Conflict-resolution-only changes, where the repository uses this type |
| `deploy` | Deployment configuration or deployment workflow changes |

Use `feat` for a new feature. It is already present in the supplied `type-enum`; adding it again is unnecessary. A scope is optional and should be lowercase when present. The subject should describe the change, not repeat the type. Avoid a trailing full stop.

For breaking changes, use the Conventional Commits `!` marker and a `BREAKING CHANGE:` footer when the repository's release tooling expects both.

## Validation architecture

Commitlint validates commit messages. It does not validate the current Git branch name by itself.

Do not add a made-up Commitlint rule such as `branch-name-pattern` unless a real installed plugin explicitly documents that exact rule. Commitlint plugins add namespaced rules; a plugin must actually export the rule before it can be configured. The previous example using `commitlint-plugin-branch-names` and an unverified `branch-name-pattern` rule should therefore not be copied as a working configuration.

Use separate checks with one policy source:

1. **Commit message:** Commitlint, invoked by a `commit-msg` hook.
2. **Local branch name:** a small repository-owned validator, invoked by a `pre-push` hook (or a branch-creation helper).
3. **CI enforcement:** run the same validator on pull-request head branches and lint the commits in the PR range.
4. **Server enforcement:** where appropriate, use GitHub repository rulesets or equivalent server-side controls. Local hooks can be skipped; CI and server controls are the authoritative enforcement layers.

Avoid validating the branch in `pre-commit`: that hook runs for every commit and is not the right lifecycle point for a push-time branch policy. A command such as `commitlint --from=HEAD~1` checks commit history, not the branch name, and is not a substitute for a branch validator.

## Commitlint configuration guidance

Keep the repository's existing configuration and extend it deliberately. The supplied configuration already has:

- lowercase commit types and scopes;
- a custom allowed type list that includes `feat`;
- lowercase-oriented subject rules;
- body and footer line limits of 100 characters;
- a header limit of 150 characters.

The 150-character header limit is a project choice, not the Conventional Commits default. Retain it if it is intentional; otherwise agree on a shorter limit before changing it. Keep the existing `type-enum` list as the single allowlist and do not maintain a second, drifting type list in scripts without a shared source or parity tests.

A project config can continue to extend `@commitlint/config-conventional` and override the relevant rules. For example, the `type-enum` should include the repository-approved types, including `feat`. Do not add an empty-scope prohibition unless the team explicitly wants every commit to have a scope.

## Hook and CI lifecycle

### Local hooks

Use the hook manager already present in the target repository (for example, the installed Husky version, Lefthook, or a native Git hook). Do not install a second hook manager.

Expected behavior:

- `commit-msg`: pass the commit message file to Commitlint.
- `pre-push`: validate the branch being pushed; account for detached HEAD and multiple ref updates safely.
- Hooks should fail with an actionable error showing the accepted format and examples.
- Hooks must not rewrite commits, rename branches, push automatically, or modify the working tree.

For Husky, inspect the installed major version before writing setup instructions. Do not copy legacy `husky add` commands into a project using a newer Husky release without checking its documented setup.

### CI

Run the same branch validator on pull requests and relevant branch pushes. For commit linting, validate the commits introduced by the pull request relative to its actual base SHA, not an arbitrary `HEAD~1` range. Fetch enough history for the comparison and handle shallow clones explicitly.

CI should:

- use the event's base/head SHAs where available;
- lint every commit in the PR range;
- validate the PR head branch;
- allow explicitly documented bot, release, and merge-queue namespaces;
- report a clear failure without auto-renaming the branch or rewriting history.

Branch protection or a ruleset should require the relevant check only after the check has been observed working on representative human and automation branches.

## AI-agent operating contract

Before creating a branch or commit, an agent must:

1. Read the target repository's contribution guide, Git workflow instructions, package manager, hook manager, CI workflows and existing branch/commit conventions.
2. Inspect the current branch, remotes, default branch, working tree and uncommitted changes. Preserve user work.
3. Reuse existing validation scripts and hooks. Do not add a competing validator or hook manager.
4. Select a branch type and commit type that accurately describe the semantic change.
5. Create a short branch name using the approved grammar.
6. Make focused commits with Conventional Commit messages when commits are requested.
7. Run local checks and record their actual exit codes.
8. Never bypass hooks, rewrite another owner's commits, force-push, or rename a branch without explicit authorization.
9. If an existing branch or automation name conflicts with the proposed policy, report the conflict and request or follow an approved exception; do not silently weaken enforcement.

The agent should treat branch and commit conventions as repository policy, not as permission to commit or push. Existing authorization rules for commits, pushes and pull requests remain in force.

## Benefits

- **Reliable intent signals:** agents, reviewers and automation can classify changes from branch and commit metadata.
- **Safer parallel work:** branch names make independently owned tasks easier to identify and audit.
- **Review efficiency:** reviewers can understand the purpose and scope before opening a diff.
- **Release automation:** conventional commit types can support changelog generation and semantic versioning when the project opts into those tools.
- **Better traceability:** searchable history improves regression investigation, blame and incident review.
- **Consistent agent behavior:** a shared policy reduces prompt-specific naming drift across Claude, Codex, Cursor, Gemini, Grok and other agents.
- **Layered enforcement:** local feedback is fast while CI and repository rules provide checks that cannot be bypassed merely by skipping a local hook.

These are expected engineering benefits; measure them through policy violations, review rework, failed CI checks and release-note quality rather than assuming that naming conventions alone improve delivery.

## Implementation plan for a future agent

Implement in small, reviewable steps:

1. **Discovery:** identify existing commitlint config, installed Commitlint version, package manager, hook manager/version, CI provider, protected branches, bot branch patterns and release automation.
2. **Policy alignment:** confirm the allowed type list, branch grammar, scope optionality, header limit and exemptions with repository owners.
3. **Commit validation:** configure or preserve Commitlint and add a `commit-msg` hook using the installed toolchain.
4. **Branch validation:** implement a dependency-free validator where practical, with unit tests for valid names, invalid names, protected branches, bot branches, detached HEAD and malformed input.
5. **Push validation:** wire the validator into the existing `pre-push` mechanism without disrupting existing hooks.
6. **CI validation:** add PR branch and commit-range checks using actual base/head SHAs; make the check required only after a successful pilot.
7. **Agent guidance:** link this policy from the canonical shared Git workflow instructions and ensure provider-specific files point to the shared source rather than duplicating it.
8. **Rollout:** begin in report/warn mode if existing branches or bots would be blocked, fix exceptions deliberately, then enforce.
9. **Evidence:** test positive and negative cases, verify bot/release workflows, record commands and exit codes, and document rollback.

### Acceptance criteria

- One documented branch grammar and one approved commit-type allowlist exist.
- `feat` is accepted as a commit type.
- Commitlint runs against the commit message file at commit time.
- Branch validation runs at push time and in CI.
- CI checks all commits in the PR range and the PR head branch.
- Protected, release, bot and merge-queue branch behavior is explicit and tested.
- Existing hooks and automation remain intact.
- No local hook is treated as the sole enforcement boundary.
- The implementation does not rewrite history, auto-rename branches, or bypass repository authorization.
- Tests and CI evidence are recorded; no passing result is claimed without execution.

## References

- [Commitlint configuration](https://commitlint.js.org/reference/configuration.html)
- [Commitlint plugin model](https://commitlint.js.org/reference/plugins.html)
- [Commitlint rules](https://commitlint.js.org/reference/rules.html)
- [GitHub repository rulesets](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/about-rulesets)

## Release tags

Never move an existing tag or rewrite published history. If a fix must reach a release branch, make a new commit and a new tag, and state what the old tag now misses. Source: the aitmpl release-manager agent; see [aitmpl-component-review.md](aitmpl-component-review.md).
