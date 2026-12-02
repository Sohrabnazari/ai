# Workflow contract

Every shared workflow definition should state:

- Stable workflow ID and human-readable purpose.
- Preconditions and required inputs.
- Ordered steps with clear stop/approval gates.
- Expected outputs and evidence.
- Role permissions and read/write boundaries.
- Failure, retry, and escalation behavior where applicable.

Workflows must not imply capabilities a provider does not have. Provider adapters may change invocation syntax, but must preserve shared safety, ownership, and evidence requirements.
