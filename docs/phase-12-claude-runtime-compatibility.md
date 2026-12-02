# Phase 12 P6 — Claude Code runtime compatibility and session evidence

P6 records version-pinned, capability-specific evidence for the locally installed Claude Code CLI. It is an evidence contract and importer, not a remote worker runtime or subscription quota monitor.

## Reuse existing preflight work

[PR #61](https://github.com/Sohrabnazari/ai/pull/61) already adds the bounded Haiku preflight harness and offline fake-CLI tests. Reuse that harness; do not create a second generic Claude smoke runner. The command below is run from PR #61's branch until that work is merged.

    python3 tools/claude_code_preflight.py doctor
    python3 tools/claude_code_preflight.py smoke --evidence /tmp/claude-haiku-preflight.json
    python3 installer/runtime.py init --output /tmp/claude-runtime.json
    python3 installer/runtime.py record-preflight --snapshot /tmp/claude-runtime.json --evidence /tmp/claude-haiku-preflight.json --output /tmp/claude-runtime-with-evidence.json
    python3 installer/runtime.py validate /tmp/claude-runtime-with-evidence.json

The evidence importer records only the CLI version, scenario, exit code, duration, boolean session observation, and SHA-256 digests. It does not copy the session identifier, raw prompt/output, environment variables, account data, or credentials.

## Capability matrix

| Capability | Existing preflight coverage | Evidence interpretation |
|---|---|---|
| Requested model alias | Haiku alias passed to CLI | Requested alias accepted; resolved model is not attested |
| Headless JSON response | Yes | Passed when smoke returns a valid JSON object |
| Bounded workspace edit | Yes | Passed only when the exact expected file content is verified |
| Session identifier returned | Optional in output | Passed only when observed; otherwise not_run |
| Structured output | Yes | JSON object parsing passed |
| Subagent launch and delegation | No | Not run |
| Worktree isolation | No | Not run |
| Cancellation and timeout recovery | Timeout only; cancellation not verified | Not run |
| Session resume | No | Not run |
| Permission-denial behavior | No | Not run |

A passing Haiku preflight must not mark subagents, worktrees, cancellation, resume, or permission-denial behavior as supported. Those capabilities require separate isolated scenarios and evidence.

## Commands

Create a blank, unverified snapshot:

    python3 installer/runtime.py init --output ./claude-runtime.json

Import sanitized output from the existing local preflight harness:

    python3 installer/runtime.py record-preflight --snapshot ./claude-runtime.json --evidence /tmp/claude-haiku-preflight.json --output ./claude-runtime-evidence.json
    python3 installer/runtime.py validate ./claude-runtime-evidence.json

The output file is a local operator artifact. Keep real snapshots outside this public repository unless fully sanitized and explicitly approved.

## Safety and evidence rules

- The only execution/billing mode represented is the Claude Code subscription profile. API-key fallback is prohibited by policy.
- A local smoke test does not prove which authentication method was used; authentication remains not_tested unless independently confirmed by the operator.
- CLI version is part of every evidence snapshot. A result is not transferable to another CLI version or host.
- Capability status is per capability: passed, failed, not_run, or unsupported.
- CI fixtures are synthetic and never count as real runtime evidence.
- Token counts, API-equivalent cost, and actual subscription allowance remain separate. This P6 contract does not infer quota or remaining allowance.
- P6 cannot be marked complete until the remaining required scenarios have real evidence on the target CLI version.

## P6 exit criteria

- [x] Versioned compatibility snapshot schema and unverified example.
- [x] Importer for the existing bounded Haiku preflight evidence.
- [x] Explicit distinction between measured and untested runtime capabilities.
- [ ] Real authenticated local preflight evidence from the target workstation.
- [ ] Subagent, worktree, cancellation, session-resume, and permission-denial scenarios.
- [ ] Independent review of evidence and pinned CLI compatibility matrix.
