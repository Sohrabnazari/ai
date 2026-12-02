# ANSE-UPGRADE-001 compatibility matrix

Snapshot date: 2026-12-02, updated the same day after the first upgrade run. Latest versions come from the npm registry on that date, not from release notes. "Not verified" means no source was checked.

Classification terms: Current (keep), Upgrade recommended (a newer release exists and is safe to schedule), Duplicate (the same tool is installed more than once), Unverified (latest version not checked).

## Agent CLIs

| Component | Installed | Latest | Classification | Note |
| --- | --- | --- | --- | --- |
| Claude Code | 2.1.331 | 2.1.334 | Upgrade recommended | Update failed twice on a network timeout. Retry with `claude update` on a faster connection. Read the changelog for the three releases first |
| Codex CLI | 0.169.0 | 0.173.0 | Upgrade recommended | Standalone install only; the npm duplicates are gone. The update timed out and was skipped |
| OpenCode | 2.4.3 | 2.4.3 | Current | Package is `@opencode/cli`. `opencode-ai` on npm is the 1.x line (1.19.6). One install, reached through a symlink |
| Cursor Agent | 2026.12.02-5c6ebdc | 2026.12.02-5c6ebdc (reported by its own updater) | Current | `agent` also resolves to this build, see the `PATH` finding |
| Grok Build | 1.0.97 | not verified | Unverified | Installs a second `agent` executable |
| Herdr | app 0.1.18, `hc` 0.1.23 | installed from the project's installer today, so treated as current | Current | No registry version to compare. Re-run its installer to update |
| Gemini CLI | not installed | not applicable | Unnecessary unless a Gemini worker is wanted | Provider files exist in this repository |
| T3 Code (desktop app and bundled `t3`) | v0.1.9 | v0.1.13 stable (26 Nov 2026, [releases](https://github.com/pingdotgg/t3code/releases)). Nightly builds such as 0.1.14 are pre-releases | Upgrade recommended | Update the desktop app with its sidebar Update button. `t3 update` only downloads a runtime into the T3 data directory and did not change what `t3` or the app run on this machine |
| T3 Code runtime copies | 0.1.7 active, 0.1.13 downloaded | | Duplicate | `t3 update 0.1.13` on 2026-12-02 fetched 0.1.13 but the recorded active version stayed 0.1.7. Providers, including OpenCode, update under Settings, Providers |

## Runtimes

| Component | Installed | Latest | Classification | Note |
| --- | --- | --- | --- | --- |
| Node.js | v26.13.1 (also v24.22.2) | 26.14.0 (`latest` tag) | Upgrade recommended | Check which line your applications support before changing the default |
| pnpm | 12.25.1 | 12.25.1 | Current | One install; the duplicate global npm copies were removed |
| Corepack | 0.36.0 | 0.36.0 | Current | |
| npm | 12.2.3 | 12.2.3 (reported by `ncu`) | Current | |
| Git | 2.53.0 | not verified | Unverified | Worktree support is present |
| Docker | CLI 29.10.1 | not verified | Unverified | Daemon health not checked |

## MCP

| Item | State |
| --- | --- |
| Specification | Revision 2026-07-28 is published. It makes the core stateless, adds an extensions framework and Tasks, and deprecates Roots, Sampling and Logging. Some guides were written against the release candidate, so check the final changelog |
| This repository | No document or test mentions the 2026-07-28 revision, Tasks, elicitation or Streamable HTTP |
| TypeScript SDK | `@modelcontextprotocol/sdk` latest on npm is 1.32.2. Whether Claude Code's v2 MCP runtime uses a separate 2.x SDK is not verified |
| Installed servers | Not enumerated. Connectivity and negotiated protocol version are not tested |

Do not upgrade MCP servers or enable Tasks and elicitation until the negotiated protocol version of each client and server is recorded.

## Application stack (separate decision)

The core banking portal is the reference application. Versions below are the project's `package.json` as of 2026-12-02 against the npm registry. All target versions were checked against the registry the same day: 118 of 120 packages matched the latest release when first checked, and the two timeouts (`@nx/eslint-plugin` 24.1.0, `@typescript-eslint/eslint-plugin` 8.74.0) matched on a second check.

| Component | Project now | Latest | Note |
| --- | --- | --- | --- |
| Next.js | 16.4.6 | 16.4.6 | Current |
| React and React DOM | 19.3.1 | 19.3.1 | Current |
| Ant Design | ^6.7.2 | 6.7.2 | Current |
| Nx and all `@nx/*` packages | 24.0.6 | 24.1.0 | Minor upgrade |
| Storybook and its addons | 10.6.8 | 11.0.0 (released 1 Dec 2026, [releases](https://github.com/storybookjs/storybook/releases)) | **Major.** The stack already meets the 11 minimums (Node 22.12, TypeScript 5.9, Vite 6.3, Vitest 4, Next.js 15, React 18, `@chromatic-com/storybook` 5.5.0). See the Storybook 11 notes below |
| TypeScript | `@typescript/typescript6` ^6.0.2, plus `typescript` 7.0.2 as `@typescript/native` | 6.0.2 and 7.0.2 | Current. The alias setup is deliberate |
| Vite | ^8.3.8 | 8.4.1 | Minor upgrade |
| Vitest | ^5.1.1 | 5.1.2 | Patch |
| Playwright | 1.65.1 | 1.65.2 | Patch |
| Biome, ESLint, oxlint | 2.6.8, 10.15.0, 1.94.0 | 2.6.9, 10.16.0, 1.96.0 | Minor upgrades |
| Node.js | v26 (see audit finding 5) | 26.14.0 | Decided |
| pnpm | 12.25.1 | 12.25.1 | Done in the 2026-12-02 run |

Source of the "project now" column: the output of `ncu` in the portal workspace. Its install step failed with an unhandled error, so confirm the actual `package.json` before relying on it. These upgrades are application work, not part of the AI tooling plan, and each needs the project's own tests.

The Node.js 24.15.0, pnpm 12.6.0, Corepack 0.34.6, Next.js 15.5.19 and Nx 20.8.4 values in the original plan text were stale and are replaced by the table above and the installed versions in the inventory.

### Storybook 11 notes

From the official [migration guide](https://storybook.js.org/docs/releases/migration-guide) and [upgrading page](https://storybook.js.org/docs/releases/upgrading), read on 2026-12-02. Not applied to any project.

- Upgrade from the repository root with `npx storybook@latest upgrade`. It runs automigrations, and it works one major at a time, so the project must already be on 10.x (it is, at 10.6.8).
- **TypeScript:** the React renderer now requires `typescript` as a peer dependency, and Storybook 11 docgen does not support TypeScript 7.0. It supports 5.9 and 6.x. The portal's `typescript` entry is the 6.x alias, which fits. The separate `@typescript/native` 7.0.2 entry must not be what Storybook resolves as `typescript`.
- **Packages:** upgrade `storybook`, every `@storybook/*` package, `@chromatic-com/storybook` and `eslint-plugin-storybook` together. The docs state no 11.x version for `eslint-plugin-storybook` and do not mention it, so check it after the upgrade.
- **Addons:** `@storybook/addon-vitest` needs Vitest 4 or newer and 11.0.0 adds Vitest 5 browser test support. `@storybook/addon-mcp` drops its `toolsets` option and header, and `storybook ai setup` becomes `storybook skills setup`.
- **Removed:** the Create React App preset, Yarn Plug'n'Play and `@storybook/test-runner`. `@storybook/nextjs` (Webpack) is deprecated in favor of `@storybook/nextjs-vite`, which the portal already uses.
- **Manual changes to look for:** remove `--preview-url` and `--force-build-preview`, replace `parameters.viewport.defaultViewport` with `initialGlobals.viewport.value`, and read `args` instead of `argTypes` from the story context.
- **Defaults that change:** `storybook dev` no longer opens a browser, and server-side docgen, change detection and the Code panel are on by default.

### Global npm tools

| Package | Installed (nvm Node 26) | Latest | Note |
| --- | --- | --- | --- |
| `@openai/codex` | removed | 0.173.0 | The npm copies were duplicates of the standalone install and are gone. Update Codex with `codex update`, not npm |
| `pnpm` | removed | 12.25.1 | The npm copies were duplicates of the standalone install and are gone. Update pnpm with `pnpm self-update` |
| `ccusage` | 20.1.2 | 20.1.2 | Current |
| `cf` | 1.0.0-rc.7 | 1.0.0-rc.7 | Prerelease line, installed by an interrupted bulk update; the plan had held it back |
| `npkill` | 1.0.0 | 1.0.0 | **Major**, installed by an interrupted bulk update; the plan had held it back. `npkill --version` prints v0.12.2, so check it |
| `npm` | 12.2.3 | 12.2.3 | Current. Its command links were repaired after the interrupted update |

## Open questions

1. Which OpenCode version does T3 Code expect? The official OpenCode guide page could not be read (HTTP 503), and no other official page states one.
2. Which MCP servers are configured in each agent, and which protocol revision does each negotiate?
3. Which of the duplicate Codex and OpenCode installs is intended?
4. What are the latest versions of Cursor Agent, Grok Build, Git and Docker?
