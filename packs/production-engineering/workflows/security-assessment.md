# Workflow: security assessment

1. Define system boundary, assets, data classes, trust boundaries, and threat actors.
2. Review authentication, authorization, sessions, validation, secrets, dependencies, storage, logging, and network exposure.
3. Build a threat model and map relevant OWASP risks.
4. Run approved SAST, dependency, secret, container, and configuration scans.
5. Validate findings without unauthorized systems or real user data.
6. Classify findings by severity, exploitability, exposure, and impact.
7. Create remediation tasks with acceptance criteria and owner files.
8. Have an independent reviewer verify fixes.
9. Require human approval for risk acceptance and security exceptions.

Outputs: threat model, findings register, evidence, remediation backlog, and explicit limitations. Automated scans alone do not establish security.
