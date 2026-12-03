# Plan: real-time progress for every agent

Goal: see task and subagent progress as it happens, in Claude Code, T3 Code, Cursor or any browser, for every agent that can run a command or send an HTTP request.

## Design

1. **Source of truth stays the ledger** (`.ai/tasks.json`). Nothing else owns task data.
2. **One writer path for all agents.** `task_ledger.py event` (CLI) and `POST /event` (HTTP) take the same small, validated event: `agent`, `kind` (`subagent_start`, `subagent_stop`, `task_start`, `task_done`, `step`), `id`, `text` (80 characters at most). Claude Code keeps its hooks (`task_ledger.py hook`); other agents call `event` from their own hook or wrapper. No prompts or tool output are ever stored.
3. **A local server pushes changes.** `tools/ledger_server.py` (standard library only, loopback only) serves `/state` (JSON), `/events` (server-sent events, pushes on every ledger change) and `/` (a live page). Any browser pane shows it: the Claude desktop browser, T3 Code's browser, Cursor's Simple Browser.
4. **Safe by default.** It refuses to bind anything but loopback, checks the `Host` and `Origin` headers, caps request bodies, and takes an optional token for `POST /event`. Concurrent writers (hooks and server) are serialised with a lock file.
5. **The hosted board stays a snapshot.** A page on claude.ai cannot open a connection to `localhost`, so the Platform Progress Board artifact is refreshed by `sync`, `export`, upload; the live page is the real-time view.

## Not claimed

Per-agent hook wiring for Codex, Cursor and Gemini is documented as a recipe, not verified against those tools. Claude Code's hook fields were checked against its documentation only. The live page has been exercised in tests, not in each agent's browser pane.

## Steps

1. Lock file around ledger read-modify-write.
2. `apply_event` plus the `event` CLI action, with tests.
3. `ledger_server.py` with SSE, POST and the page, with tests (stream, token, origin, size, loopback).
4. Docs with per-agent recipes.
5. Refresh the hosted board once.
