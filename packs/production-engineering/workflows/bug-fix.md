# Workflow: bug fix and regression

1. Capture report, affected version/environment, expected and actual behavior.
2. Reproduce safely using a fixture or approved test environment.
3. Inspect relevant logs, traces, metrics, deployments, and code.
4. Separate confirmed facts from hypotheses.
5. Add a regression test that fails for the reproduced defect when practical.
6. Implement the smallest safe fix within declared scope.
7. Run targeted and relevant regression checks.
8. Obtain independent review and security review when warranted.
9. Obtain human approval for protected merge and production hotfix.
10. Verify the original reproduction and update known-issue documentation.

A disappearing local symptom is not sufficient evidence of resolution.
