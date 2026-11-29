# Upgrade policy

An install must not replace a target file the project already owns.

Today, `installer/copy-into.sh` skips an existing `AGENTS.md` and writes `@AGENTS.md` into `CLAUDE.md` only when that import is absent. A second run does not duplicate the review-loop markers.

Pack-owned agent and prompt files are still copied over on each install. A diff, a backup, and a lockfile are not implemented. Do not add a second copy command that skips those checks.
