# Security requirements

Security requirements apply to every task, including prototypes and tests.

## Data handling

- Never read, print, copy, commit, or transmit secrets unless the task explicitly requires an authorized secret-handling operation.
- Do not inspect `.env`, `.env.*`, credential stores, private keys, or secret directories. Ask for a safe, scoped alternative when necessary.
- Do not place tokens, passwords, personal data, or production records in logs, fixtures, screenshots, tickets, or evidence.
- Use synthetic data for tests and examples.

## Input and authorization

- Treat user-controlled input as untrusted.
- Validate and normalize input at trust boundaries.
- Enforce authorization on the server or trusted backend, not only in the UI.
- Apply least privilege to identities, tools, permissions, and service accounts.
- Avoid dynamic code execution, unsafe deserialization, and injection-prone query construction.

## Dependencies and infrastructure

- Review new dependencies and scripts for provenance and lifecycle risk.
- Do not weaken authentication, authorization, TLS, security headers, or validation to make a test pass.
- Ask before changing production deployment configuration, access policies, firewall rules, or secret management.
- Do not run destructive or externally visible commands without explicit approval.

## Reporting

- Report security-relevant changes and unresolved findings.
- Do not claim a system is secure based only on a passing test or a superficial review.
- Do not hide, downgrade, or silently dismiss a security finding.
