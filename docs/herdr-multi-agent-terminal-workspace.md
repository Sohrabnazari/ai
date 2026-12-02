# Herdr as the Human-Facing Multi-Agent Terminal Workspace

**Status:** optional operator guide; no runtime integration is claimed  
**Audience:** engineering owner, coordinator, coding-agent operators and future implementation agents  
**Purpose:** define how Herdr can be used as the visible terminal workspace for the existing AI-native engineering platform without becoming another orchestrator, task database, scheduler or permission authority.

## 1. Position in the architecture

Herdr is a terminal workspace and agent multiplexer. It provides persistent terminal panes, workspaces/tabs, agent-state visibility, mouse and keyboard interaction, SSH-connected machines, a CLI/socket API and an executable plugin surface. It runs existing coding agents; it does not replace Claude Code, Codex, Cursor, OpenCode, Grok or the platform's orchestration contracts.

Use the existing architecture as the authority chain:

1. **Human owner:** owns product intent, architecture decisions, approvals, Git publication and delivery accountability.
2. **Advisor (Sol / configured lead model):** challenges the design, prepares the implementation plan and reviews results.
3. **Engineering OS / AI Coding Hub:** owns canonical task state, dependencies, task contracts, policy, budgets, assignment and acceptance.
4. **Coordinator (Luna / configured execution coordinator):** schedules approved work, assigns isolated worktrees and integrates worker results.
5. **Specialist agents:** execute only their assigned task and declared write scope.
6. **Herdr:** presents the running terminal sessions and makes agent activity visible to the operator.
7. **Independent verifier:** evaluates acceptance criteria using actual command output and test evidence.
8. **Human owner:** approves commits, pushes, PR publication, merge, release and deployment.

Herdr is therefore an **operator experience and terminal control surface**, not the source of truth for task state or permission decisions.

## 2. Responsibility mapping

| Existing platform concept | Herdr representation | Authority / limitation |
|---|---|---|
| Project or repository | Workspace | Visual grouping only; Engineering OS owns project identity |
| Task or investigation | Dedicated worktree and task-labelled tab/pane | Task contract and state remain in Engineering OS |
| Coding worker | Agent process in a pane | Herdr's detected status is observational, not proof of completion |
| Test/build process | Ordinary terminal pane | Exit code and captured report are verification evidence |
| Coordinator | Human or approved coordinator process using Herdr | Must use canonical task and ownership contracts |
| Agent handoff | Explicit prompt/message plus recorded task handoff | Herdr messages do not replace task events or acceptance |
| Remote worker host | Saved SSH machine / remote attach | Only approved company-managed hosts |
| Reusable terminal workflow | Herdr plugin | Third-party code runs with the user's permissions; review and pin it |

Do not create a second task board, agent registry, run ledger, scheduler, provider router or memory store in Herdr plugins. A Herdr workspace or pane ID is a UI/runtime locator, not a durable Engineering OS task identifier.

## 3. Suggested operator layout

Use one Herdr workspace per active repository/project. Keep the layout deliberately small and recognizable:

| Tab | Pane | Purpose |
|---|---|---|
| `control` | coordinator / lead session | Current approved plan, task IDs, blockers and integration decisions |
| `implementation` | one pane per active task worktree | Specialist worker sessions; each pane starts in its task's isolated worktree |
| `verification` | focused tests, type-check, lint, build, browser checks | Independent verification commands and reports |
| `review` | read-only reviewer session and diff inspection | Findings against acceptance criteria; no self-approval |
| `logs` (optional) | service, CI or agent logs | Observability only; avoid duplicating canonical task state |

The layout is a suggested view, not a mandatory plugin or checked-in Herdr configuration. Begin with a single repository workspace and add panes only when there is real independent work.

### Parallel work rules

- One implementation task per worktree and one active writer per file.
- The task contract must declare repository, base SHA, branch, worktree path, `owner_files`, dependencies, allowed commands, budget, timeout and acceptance criteria before a worker starts.
- Concurrent tasks must have satisfied dependencies and disjoint write scopes. Shared contract files have one designated owner.
- The repository worktree guard is mandatory. Never point two agents at the same writable checkout.
- Agents do not commit, push, create/merge PRs, release or deploy. They return diffs, changed-file lists, command results and a concise handoff; the human performs Git publication.
- No permission bypass, blanket trust mode or broad allow-all configuration. Permission prompts remain explicit human decisions.
- Never delete, reset, clean or overwrite a worktree containing user changes. Preserve interrupted work for inspection.
- Herdr's pane/agent status cannot mark an Engineering OS task complete. The canonical verifier and acceptance gate do that.

## 4. Safe onboarding and basic operation

Use the official installation guide for the current OS and installation method. The official project currently documents the install script and package-manager alternatives; review the script and installation source before running it on a managed machine.

Start Herdr from the repository directory:

```bash
cd /path/to/company/repository
herdr
```

Useful read-only checks:

```bash
herdr --version
herdr status
herdr agent list
```

Start the project's normal coding agent in a pane only after selecting its task worktree and confirming its permission profile. Herdr supports a range of terminal agents, including Claude Code, Codex, Cursor Agent CLI, OpenCode, Hermes Agent and Grok CLI; the current support matrix is maintained in the official docs.

Herdr is mouse-first. Use the UI to select workspaces, tabs and panes, drag split borders, and open context menus. The default keyboard prefix is `Ctrl+B`; `Ctrl+B q` detaches the client while the background server keeps panes running, and running `herdr` again reattaches. `Ctrl+B ?` displays active keybindings. Verify the current keyboard guide before teaching additional shortcuts; do not copy shortcuts from unrelated Herdr forks or third-party pages.

For agent visibility:

```bash
herdr agent list
herdr agent get <agent-name-or-pane-id>
herdr agent read <agent-name-or-pane-id> --source recent-unwrapped --lines 80
```

Herdr's recognized states include working, blocked, done, idle and unknown. Treat them as terminal observations only. In particular:
- `unknown` is not success.
- `idle` is not proof that a task passed its acceptance checks.
- A detected `blocked` state should trigger operator inspection, not automatic approval.
- Herdr documents that screen-based blocked detection is deliberately conservative and can miss unfamiliar approval/question prompts. Inspect the actual pane before sending input.
- A timeout does not prove that a prompt was not sent. Read the pane before retrying to avoid duplicate instructions.

## 5. Remote development boundary

Herdr supports SSH-based remote attachment and saved SSH machines. Use this only for company-managed machines that are explicitly approved for the repository and its data classification.

Examples from the official CLI documentation:

```bash
# Attach to an approved SSH alias
herdr --remote workbox

# List saved machine profiles
herdr machine list

# Check remote connectivity/status
herdr machine status workbox
```

The remote machine owns the running panes and agent processes. Follow the company's SSH, device, source-code residency and access policies. Do not use personal machines, personal SSH identities or unapproved remote hosts for company repositories. Do not copy credentials into workspace files or plugin configuration.

Remote attachment is a terminal transport, not a remote worker security boundary. The Hub/worker runtime must still enforce worktree isolation, file ownership, tool permissions, budgets and execution policy.

## 6. Agent automation and plugins

Herdr exposes CLI and local socket APIs that scripts and agents can use to create workspaces, panes, start supported agents, prompt them, read output and wait for observed state changes. This is useful for operator convenience and bounded experiments, but it must not bypass the canonical Hub/Engineering OS lifecycle.

Before any automation is enabled:
1. Read the official CLI and agent-automation docs for the installed Herdr version.
2. Discover the exact CLI/API schema from the installed binary (`herdr api schema --json`) rather than guessing command payloads.
3. Keep all worktree paths and task IDs supplied by the canonical coordinator.
4. Restrict commands to the current task contract and preserve human approval for permissions and Git publication.
5. Record command results as observations; only the verifier may turn required checks into acceptance evidence.

Herdr plugins are executable code, not sandboxed extensions. Their build and runtime commands execute as the user and can invoke the full Herdr CLI. Review the manifest and scripts, pin a trusted Git revision with `--ref`, and do not install unknown marketplace/community plugins on company machines. A plugin must not gain credentials, expand task permissions, modify unrelated worktrees, commit/push, approve its own actions or change canonical task state.

No custom Herdr plugin is proposed by this guide. First validate the manual operator workflow; only build a plugin if repeated, measured friction remains and its permissions can be constrained by the existing platform.

## 7. Personal Herdr skill boundary

Herdr publishes its own agent skill for controlling Herdr from inside an agent pane. Keep that skill in the user's personal/global agent configuration. Do not vendor it into this public repository, copy it into every project, or install it into company-wide agent configuration without a separate security and ownership review.

When a user chooses to install it, the official agent guide documents: `npx skills add herdrdev/herdr --skill herdr -g`. Ask before writing to personal configuration locations. Do not make the skill a prerequisite for the AI-native platform; agents without it can use the documented CLI through an explicitly approved workflow.

## 8. Adoption plan

| Step | Work | Exit criteria |
|---|---|---|
| H1 | Manual local operator setup on one approved company machine | Version, status, basic workspace/pane operations and detach/reattach verified |
| H2 | One-repository layout | Control, implementation, verification and review roles are visually clear |
| H3 | Isolated parallel task pilot | Each task has its own worktree, disjoint owner files and a recorded base SHA |
| H4 | Human-supervised agent visibility | Operator can inspect blocked/unknown states without treating them as approvals or completion |
| H5 | Approved remote-host pilot | SSH policy, host identity, data classification and reconnection behavior verified |
| H6 | Automation/plugin decision | Keep manual workflow unless a measured use case justifies a reviewed, pinned, least-privilege plugin |

All steps remain planned until the operator records host/version, exact commands, outcomes and review evidence. This document does not claim that Herdr is installed, that a remote host is configured, or that any plugin/automation is running.

## 9. Benefits and success measures

Expected benefits:
- A single visual surface for multiple agent sessions and projects.
- Faster detection of blocked or idle agent panes without manual terminal hunting.
- Less accidental context mixing through workspace and task-worktree separation.
- Easier human supervision of parallel implementation and verification.
- Persistent terminal sessions and an optional SSH workflow for approved company machines.
- A replaceable operator UI that does not couple the platform to one agent provider.

Measure the pilot using accepted task completion, defect/rework rate, task lead time, time-to-detect blocked work, worktree/file conflicts, operator interventions, cost and policy violations. Do not use pane count, agent count or raw token throughput as success metrics.

## 10. Non-goals and explicit exclusions

- Herdr does not replace Agent Router, DAG Scheduler, Agent Runtime, Workspace Manager, Engineering OS or AI Coding Hub.
- Herdr status is not canonical task state, test evidence or approval.
- No personal-machine or unapproved remote execution for company work.
- No shared writable checkout between agents.
- No agent commits, pushes, PR merges, releases or deployments.
- No permission bypass or automatic approval of blocked prompts.
- No unreviewed plugin installation, no implicit plugin execution and no secret access.
- No personal Herdr skill or private configuration committed to this repository.
- No new scheduler, task database, dashboard, agent registry or memory system.

## 11. Official references

- [Herdr official documentation](https://herdr.dev/tui/docs/)
- [Quick start](https://herdr.dev/tui/docs/quick-start/)
- [Supported agents and status behavior](https://herdr.dev/tui/docs/agents/)
- [Agent automation and CLI patterns](https://herdr.dev/tui/docs/agent-automation/)
- [CLI reference](https://herdr.dev/tui/docs/cli-reference/)
- [Keyboard guide](https://herdr.dev/tui/docs/keyboard/)
- [Persistence and remote access](https://herdr.dev/tui/docs/persistence-remote/)
- [Plugins and plugin security](https://herdr.dev/tui/docs/plugins/)
- [Official Herdr agent guide](https://herdr.dev/agent-guide.md)
- [Official Herdr skill](https://github.com/herdrdev/herdr/tree/master/skills/herdr)

Verify version-specific commands and keybindings against the official documentation for the installed release before operational rollout.
