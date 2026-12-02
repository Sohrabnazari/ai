# Workflow: production incident response

1. Receive alert/report and create incident record.
2. Assign a human incident owner and classify severity.
3. Collect correlated logs, metrics, traces, recent changes, and dependency status.
4. Establish a timeline and distinguish facts from hypotheses.
5. Generate recovery proposal with impact, blast radius, reversibility, and verification.
6. Evaluate action against pre-approved recovery policy.
7. Pause for human approval unless exact bounded action is pre-authorized.
8. Execute approved action and capture tool results.
9. Verify recovery using user-impact signals and SLOs.
10. Communicate status and residual risks.
11. Write a blameless postmortem and create follow-up tasks.

No agent may hide, delete, or rewrite incident evidence.
