# Claude Code Agent Runtime preflight

Status: reusable local smoke-test harness. This is an H0/Phase 3 preflight, not a running AI Coding Hub service and not proof that the user's Claude account or remote worker has passed runtime validation.

## Why this is the next task

The repository already contains the Opus-led / Haiku-worker workflow in PR #52. That workflow provides the operating policy, task worktrees, bounded parallelism, independent verification, and human PR gate. The four-module contracts in this workstream define the runtime boundary.

The missing next piece is evidence that the first provider adapter can execute a bounded task and return structured output. Start with Claude Code because it is the selected first adapter and the desired worker model is Haiku.

## Run locally

Requirements: Python 3.10+ and an authenticated Claude Code CLI available as `claude`.

```bash
# Check the executable and version; no prompts or account data are collected.
python3 tools/claude_code_preflight.py doctor

# Execute one bounded Haiku task inside a temporary directory.
python3 tools/claude_code_preflight.py smoke

# Optionally save sanitized evidence outside the repository.
python3 tools/claude_code_preflight.py smoke --evidence /tmp/claude-haiku-preflight.json
```

The smoke test creates a disposable directory containing two fixture files. It invokes `claude -p` with model `haiku`, JSON output, `acceptEdits` permission mode, and a three-turn limit. The prompt permits one edit to `RESULT.txt`; no shell command is needed. The temporary directory is removed after the run.

The harness does not invoke `--dangerously-skip-permissions`, does not push or create a PR, does not inspect the user's home directory, and does not serialize environment variables or raw model output. It records version, exit code, elapsed time, session ID when present, changed-file digest, and output digests.

## What it proves — and what it does not

| Check | Covered |
|---|---|
| Claude Code executable and version | Yes |
| Haiku model selection in the invocation | Yes |
| Headless JSON response | Yes, required for pass |
| Bounded write in disposable workspace | Yes |
| Exit status and elapsed time | Yes |
| Sanitized evidence output | Yes |
| Actual authentication/account eligibility | No; local CLI auth must already work |
| Opus advisor session | No; this checks the delegated Haiku worker |
| Cancellation and resume | No |
| Permission-denial behavior | No |
| Credential isolation against adversarial project code | No |
| Docker/remote worker isolation | No |
| Parallel execution and DAG scheduling | No |

Do not mark Agent Runtime complete from this smoke test alone. The remaining H0 scenarios are still required before selecting production execution semantics.

## Offline regression tests

```bash
python3 -m unittest tests.platform.test_claude_code_preflight -v
```

Tests use a fake CLI and do not require Claude Code, a network connection, or credentials.

## Evidence handling

The optional evidence JSON is intended for a private operator evidence directory. Do not commit real account identifiers, prompts containing private project data, raw output, environment variables, tokens, or credentials. A successful local run is evidence for the exact CLI version and machine used; it is not transferable proof for another host.
