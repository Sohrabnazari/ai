# Agent role contract

A role describes responsibility, inputs/outputs, operating mode, and authority boundaries. It is not a provider, model, or permanently running process.

Every role follows the shared core agent contract, declares capabilities through the host runtime, uses on-demand execution by default, operates within a task contract and exact write scope, returns evidence and unresolved risks, and pauses when scope or privilege must expand.

A manifest or prompt cannot grant permissions. Effective permissions are the intersection of user authorization, organization policy, project policy, task scope, runtime capability, and environment policy.
