---
paths:
  - "tools/**/*.py"
  - "tests/**/*.py"
  - "packs/**/*.py"
  - "installer/**"
---

# Python tooling rules

- Standard library only. CI installs nothing with pip.
- Tools are offline by default: no network, no credentials, no provider calls unless the tool is a probe the user approved.
- Every new test file needs a step in `.github/workflows/validate.yml`, or it never runs in CI. `ci_steps.py` only sees what that workflow lists.
- Example data uses `.example.json` names and fake values. Never commit real account, quota or customer data.
- The installer never overwrites a project-owned file silently; keep the create-if-missing and replace-if-unmodified strategies.
