# Approval boundaries

Agent workflows reference Engineering OS; they do not create a second task lifecycle.

| Action | Default policy | Required evidence |
|---|---|---|
| Repository investigation | No human approval | Read-only findings and source references |
| Draft implementation plan | No approval to prepare | Acceptance criteria, risks, exact owner files |
| Begin implementation | Human plan approval | Approved plan and task revision |
| Run declared tests | No human approval | Command, exit code, duration, artifacts |
| Request rework | No human approval | Independent findings and linked evidence |
| Push branch / publish PR | Action-bound human approval | Exact remote, branch, commit, and payload hash |
| Merge | Action-bound human approval | Exact PR and head SHA |
| Release / deploy / production access | Action-bound human approval | Immutable action payload, target, policy evaluation |
| Change permissions or budget | Separate authorized policy action | Before/after values and audit record |

Approvals are not reusable after the action payload changes. The approval record must bind to the canonical action payload hash, actor, decision, timestamp, expiry, and policy evaluation.

A coordinator can prepare an approval request. It cannot approve the request or execute the protected action.
