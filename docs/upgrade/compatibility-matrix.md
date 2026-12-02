# ANSE-UPGRADE-001 compatibility matrix

Snapshot date: 2026-12-02. Latest versions come from the npm registry on that date, not from release notes. "Not verified" means no source was checked.

Classification terms: Current (keep), Upgrade recommended (a newer release exists and is safe to schedule), Duplicate (the same tool is installed more than once), Unverified (latest version not checked).

## Agent CLIs

| Component | Installed | Latest | Classification | Note |
| --- | --- | --- | --- | --- |
| Claude Code | 2.1.331 | 2.1.334 | Upgrade recommended | Read the changelog for the three releases before upgrading |
| Codex CLI | 0.169.0 (first on `PATH`) | 0.173.0 | Upgrade recommended, Duplicate | Three installs: standalone 0.169.0 and nvm copies at 0.167.0 |
| OpenCode | 2.4.1 | 2.4.3 | Upgrade recommended | Package is `@opencode/cli`. `opencode-ai` on npm is the 1.x line (1.19.6). One install, reached through a symlink |
| Cursor Agent | 2026.11.05-86047df | not verified | Unverified | `agent` also resolves to this build, see the `PATH` finding |
| Grok Build | 1.0.97 | not verified | Unverified | Installs a second `agent` executable |
| Gemini CLI | not installed | not applicable | Unnecessary unless a Gemini worker is wanted | Provider files exist in this repository |
| T3 Code CLI | v0.1.9 | v0.1.13 stable (26 Nov 2026, [releases](https://github.com/pingdotgg/t3code/releases)). Nightly builds such as 0.1.14 are pre-releases | Upgrade recommended | Update with `t3 update`. The official pages read state no OpenCode version requirement. A minimum of 2.0.18 was claimed elsewhere and is unconfirmed |
| T3 Code desktop app | version not read | v0.1.13 stable | Unverified | Updates itself or through its sidebar Update button. Providers, including OpenCode, update under Settings, Providers |

## Runtimes

| Component | Installed | Latest | Classification | Note |
| --- | --- | --- | --- | --- |
| Node.js | v26.13.1 (also v24.22.2) | 26.14.0 (`latest` tag) | Upgrade recommended | Check which line your applications support before changing the default |
| pnpm | 12.23.0 (also 12.18.0 global) | 12.25.1 | Upgrade recommended, Duplicate | Remove the global npm copy so one `pnpm` remains |
| Corepack | 0.36.0 | 0.36.0 | Current | |
| npm | 12.2.2 | not verified | Unverified | |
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

| Component | Baseline in the plan | Latest | Note |
| --- | --- | --- | --- |
| Next.js | 15.5.19 | 15.5.29 is the latest 15.5.x. The newest major is 16.4.6 | Not part of the AI tooling upgrade |
| Nx | 20.8.4 | 20.8.4 is the latest 20.8.x. The newest major is 24.1.0 | Not part of the AI tooling upgrade |

The baseline Node.js 24.15.0, pnpm 12.6.0 and Corepack 0.34.6 in the plan are stale against the installed versions above.

## Open questions

1. Which OpenCode version does T3 Code expect? The official OpenCode guide page could not be read (HTTP 503), and no other official page states one.
2. Which MCP servers are configured in each agent, and which protocol revision does each negotiate?
3. Which of the duplicate Codex and OpenCode installs is intended?
4. What are the latest versions of Cursor Agent, Grok Build, Git and Docker?
