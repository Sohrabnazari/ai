# Phase 12 P6 — Claude Code runtime compatibility evidence

P6 records what the **installed Claude Code CLI version on one machine** can actually do. It separates documentation/flag availability from successful runtime tests. A capability is never marked passed because a flag appears in help or an upstream document.

## Reuse existing work

- [PR #61 — Claude Code Haiku preflight](https://github.com/Sohrabnazari/ai/pull/61) already checks executable/version discovery and a bounded Haiku task returning JSON in a disposable workspace. Do not duplicate that smoke test.
- [Provider execution matrix](provider-execution-matrix.md) is documentation-based, not runtime evidence.
- [Claude Code CLI reference](https://code.claude.com/docs/en/cli-reference) is the source for the current documented command surface. The CLI reference explicitly notes that \`claude --help\` does not list every flag; a live test is still required.

## Five required capabilities

| Capability | Test objective | Evidence required |
|---|---|---|
| Sessions | Create a session with a known UUID, resume it in the same disposable project, and verify continuity | Both exit codes, same session identity, expected marker response |
| Subagents | Define a temporary Haiku subagent using \`--agents\`, invoke it, and observe the subagent event in stream JSON | CLI version, command scenario, parent/subagent event evidence |
| Worktrees | Start Claude with \`--worktree\` in a disposable Git repository and verify isolated path and branch | Worktree path containment, branch name, clean-up/preservation result |
| Cancellation | Interrupt a bounded long-running CLI process and verify process termination and workspace preservation | Signal, exit status, elapsed time, child-process check, preserved workspace |
| Structured output | Request schema-validated JSON using \`--json-schema\` and validate the returned object | Exit code, schema-validation result, output digest |

The snapshot also records the exact CLI version, operating system, and architecture. A pass is specific to that tuple; it is not transferable proof for another host or version.

## Capture a private snapshot

Requirements: Python 3.10+ and a locally installed Claude Code CLI. This command runs only \`claude --version\`; it does not inspect authentication or account usage.

\`\`\`bash
python3 tools/claude_cli_compatibility.py init
\`\`\`

The default output is under \`$XDG_DATA_HOME/ai-dev-kit/runtime-evidence/\` or \`~/.local/share/ai-dev-kit/runtime-evidence/\`, outside the repository. It creates all five capabilities as \`not_run\`.

## Run the manual capability checks

Use a disposable Git repository with no private source files. Do not run the worktree or cancellation checks in a real project checkout.

### 1. Session continuity

\`\`\`bash
SESSION_ID="$(python3 -c 'import uuid; print(uuid.uuid4())')"
claude -p --session-id "$SESSION_ID" --output-format json --max-turns 1 "Reply with SESSION_START_OK"
claude -p --resume "$SESSION_ID" --output-format json --max-turns 1 "Reply with SESSION_RESUME_OK"
\`\`\`

Verify both calls succeed and the second invocation resumes the same session. Do not store transcript text or the session ID in the public repository.

### 2. Subagent execution

\`\`\`bash
claude -p \\
  --agents '{"smoke-worker":{"description":"Returns a fixed smoke-test marker","prompt":"Return exactly SUBAGENT_OK","model":"haiku"}}' \\
  --output-format stream-json --verbose --forward-subagent-text --max-turns 3 \\
  "Use the smoke-worker subagent and report its marker."
\`\`\`

Verify the worker was actually invoked; merely accepting the \`--agents\` flag is not a pass. The CLI reference documents \`--agents\` (validation requires v2.1.242+) and \`--forward-subagent-text\` (requires v2.1.211+ with print/stream-json).

### 3. Worktree isolation

In a disposable Git repository:

\`\`\`bash
claude --worktree p6-compatibility-smoke
\`\`\`

Verify Claude starts in \`.claude/worktrees/p6-compatibility-smoke\`, the expected branch is checked out, and the original checkout remains unchanged. Exit the session and record whether the worktree is retained or removed. The \`--worktree\` / \`-w\` flag starts Claude in an isolated Git worktree.

### 4. Cancellation

Start a bounded long-running task in the disposable repository, then press Ctrl+C once. Verify the process exits, no child Claude process remains, and the workspace is preserved for inspection. Do not use a destructive task. Record the actual signal/exit behavior; do not assume a particular exit code means success without checking process termination.

### 5. Structured output

\`\`\`bash
claude -p --max-turns 1 \\
  --json-schema '{"type":"object","properties":{"status":{"const":"ok"}},"required":["status"],"additionalProperties":false}' \\
  "Return a JSON object with status set to ok."
\`\`\`

Verify the CLI returns a schema-valid structured result and exits successfully. PR #61's existing Haiku preflight covers JSON output; this P6 scenario specifically checks schema-constrained output.

## Record evidence without storing raw output

For each capability, create a small sanitized evidence file outside the repository containing only the test ID, result, CLI version, timestamps, exit status and non-sensitive verification facts. Then record its digest:

\`\`\`bash
python3 tools/claude_cli_compatibility.py record \\
  ~/.local/share/ai-dev-kit/runtime-evidence/claude-code-capabilities.json \\
  sessions --status passed --evidence-file /private/path/sessions-evidence.json

python3 tools/claude_cli_compatibility.py validate \\
  ~/.local/share/ai-dev-kit/runtime-evidence/claude-code-capabilities.json

python3 tools/claude_cli_compatibility.py report \\
  ~/.local/share/ai-dev-kit/runtime-evidence/claude-code-capabilities.json
\`\`\`

Allowed statuses are \`passed\`, \`failed\`, and \`unsupported\`. A record stores only the evidence file's SHA-256 digest and test timestamp; the file contents and path are not copied. Unrun capabilities remain \`not_run\`. Snapshot writes use mode 0600 on POSIX systems where file-descriptor permissions are supported; Windows uses the current user's profile ACL. Writes use atomic replacement. Writing evidence inside this repository is refused unless \`--allow-repo-output\` is explicitly passed.

## Evidence semantics and exit gate

- \`not_run\`: no live test has been performed.
- \`passed\`: the capability was exercised successfully and has a digest-backed evidence record.
- \`failed\`: a real test ran and failed; retain the failure as evidence.
- \`unsupported\`: the exact CLI version was tested and does not support the capability.
- Documentation and flag presence alone never produce \`passed\`.
- The overall matrix is runtime-verified only when all five capabilities pass for the same CLI version and host snapshot.
- No account identifier, auth status, API key, session transcript, prompt, raw output, private path, or usage/quota data is collected.

## Validation

\`\`\`bash
python3 tests/machine/test_claude_cli_compatibility.py
python3 tools/claude_cli_compatibility.py validate registry/claude-cli-compatibility.example.json
\`\`\`

The committed example deliberately has **0/5 runtime capabilities verified**. CI validates the contract and evidence ledger; it cannot replace the operator's authenticated live CLI tests.
