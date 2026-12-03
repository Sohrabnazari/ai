# Debugging Claude Code hooks

Use this when a hook seems not to run, runs and changes nothing, or blocks the wrong thing. It comes from the [automation and hooks playbook](claude-code-automation-and-hooks-playbook.md). The facts about events, exit codes and matchers are from the official [hooks reference](https://code.claude.com/docs/en/hooks) and [hooks guide](https://code.claude.com/docs/en/hooks-guide), read on 2026-12-02.

## Two different questions

A hook can fail in two separate places. Check them in this order.

1. **Does Claude Code run it?** This depends on the settings file, the event and the matcher.
2. **Does the script do the right thing when it runs?** This depends only on the script.

The self-test answers the second question without starting Claude Code. `/hooks` answers the first.

## Test the script by itself

    python3 tools/hook_selftest.py

Runs every bundled case against the hooks in `providers/claude/settings/hooks/`. Each case sends a sample JSON payload on stdin and checks the exit code and message. It uses a minimal environment and a temporary directory, so it never touches your real project or tools. A case that should block must exit 2. A case that should allow must exit 0.

To try one payload by hand:

    echo '{"tool_name":"Bash","tool_input":{"command":"sudo ls"}}' \
      | python3 tools/hook_selftest.py --run block-destructive.sh

It prints the exit code, stdout and stderr. Use it before you register a new script.

To add a case, append a `Case(...)` to `CASES` in `tools/hook_selftest.py`. Every hook registered in `providers/claude/settings/hooks.fragment.json` must have at least one case, or the self-test fails.

## Confirm Claude Code runs it

1. Open `/hooks` in a session. It is read-only and lists hooks by event and source. If the hook is missing, the settings file is wrong, in the wrong scope, or the JSON is invalid.
2. Check the scope. User settings (`~/.claude/settings.json`), project settings (`.claude/settings.json`), local settings (`.claude/settings.local.json`) and plugins are separate. Editing one while the session loads another is the most common mistake.
3. Check the event name. It must be one of the documented events, and the spelling is exact.
4. Check the matcher against the tool that actually runs. A `Bash` matcher never fires for a file read, which is a `Read` call. Matching is case-sensitive. Letters, digits, `_`, `-`, spaces, commas and `|` are exact names. Anything else is an unanchored JavaScript regex. An event without matcher support ignores the matcher silently.
5. Edits to settings files are normally picked up by a file watcher. If a change does not appear in `/hooks`, restart the session as a last resort.
6. For detail, start with `claude --debug-file <path>` or run `/debug`, then look at that file. The default debug file is `~/.claude/debug/<session-id>.txt`. It is noisy. Search for the event name.

## If it runs but nothing happens

- **It allowed the action.** A hook that only logs when it blocks looks dead when it allows. Make a hook log every decision. The playbook's lab lost an hour to a secrets hook that was running and allowing.
- **Exit codes mean different things per event.** Exit 2 blocks a PreToolUse call or a prompt, and stops Claude from stopping on Stop. On PostToolUse the tool has already run, so exit 2 only reports. On Notification the exit code is ignored. Any other non-zero code is a non-blocking error.
- **JSON must be exact.** For PreToolUse the decision is `hookSpecificOutput.permissionDecision` (`allow`, `deny`, `ask` or `defer`). `additionalContext` at the top level is silently ignored, and belongs inside `hookSpecificOutput`.
- **Several hooks on one event** all run. If they disagree the order is deny, then defer, then ask, then allow.
- **`--bare` skips hooks.** A headless run started with `claude -p --bare` ignores every hook.

## Known behavior of the bundled hooks

- Both bundled hooks **fail open**. Unreadable or empty input exits 0 and the action is allowed. This is covered by self-test cases so a change to it is deliberate.
- `block-destructive.sh` covers `Bash` only. `protect-paths.sh` covers `Read`, `Edit`, `Write` and `MultiEdit` for credential files. It matches file names, so a `Bash` `cat .env` is still allowed; `secret-scan.sh` only warns after the output exists, and does not redact.
- It was observed to allow a few risky commands. The self-test prints them as informational lines: split flags (`rm -r -f`), a force flag combined with another flag (`git push -fu`), and piping a download into a shell. Treat these as candidates for a stricter rule, not as supported behavior.

## Checklist for a new hook

- [ ] The script exits 2 on a bad payload and 0 on a good one, proven with the self-test.
- [ ] It handles empty and malformed stdin on purpose, and you know whether it fails open or closed.
- [ ] It logs each decision, allow and deny.
- [ ] It is registered for the right event and matcher, and `/hooks` shows it.
- [ ] One blocked case and one allowed case were seen in a real session.
- [ ] It does not depend on `--bare` being off for anything it must enforce in CI.
