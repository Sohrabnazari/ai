# Closed pull request archive

This directory preserves the design history of closed pull requests that materially overlap the Remote AI Hub H0 provider, worker, workspace, deployment, identity, or evidence work.

Each entry uses the original PR number and a normalized title slug:

`plan/pr/<number>-<pr-title-slug>/README.md`

The archive is explanatory documentation, not a source of truth for current runtime behavior. A closed PR may have been superseded, duplicated, or retained as a historical reference. Always follow the canonical successor links and inspect the current branch/PR state before implementing anything.

## Archived PRs

| Pull request | Original scope | Closure outcome | Canonical continuation |
|---|---|---|---|
| [#18](./18-h0-add-provider-and-worker-spike-evidence-contracts/) | Initial provider/worker spike evidence contracts | Closed as duplicate; schema/protocol work moved to the canonical H0 protocol | [PR #24](https://github.com/Sohrabnazari/ai/pull/24) |
| [#65](./65-test-workspace-add-workspace-manager-conformance-suite/) | Workspace Manager conformance evidence | Closed historical conformance artifact; runtime remains separate and was not implemented by the PR | [PR #53](https://github.com/Sohrabnazari/ai/pull/53) architecture; see also H0-02 plan |
| [#94](./94-h0-03-record-deployment-decisions-and-approval-boundaries/) | H0-03 deployment decision record | Closed as duplicate; owner-confirmed constraints transferred to canonical proposal | [PR #84](https://github.com/Sohrabnazari/ai/pull/84) |
| [#124](./124-h0-add-redacted-evidence-bundle-validator-and-gate-reporting/) | H0 evidence bundle validator | Closed as superseded; rebased implementation continued in the successor | [PR #132](https://github.com/Sohrabnazari/ai/pull/132) |

## Archive rules

- Add an entry when a relevant PR is closed, whether merged, superseded, duplicate, or closed without merge.
- Preserve the original title, URL, intent, files/areas changed, validation claims, explicit non-goals, closure reason, and successor relationship.
- Distinguish what the PR actually changed from what it proposed or merely documented.
- Never convert a closed PR's synthetic tests, failed CI startup, or proposed configuration into live verification.
- Link the current canonical plan and successor PR; do not copy old implementation into new projects without a fresh audit.
- Keep secrets, raw logs, account data, private host inventory, and other sensitive evidence out of this archive.
- Do not delete or rewrite historical entries to make superseded work appear current. Append a correction with provenance if new facts emerge.
