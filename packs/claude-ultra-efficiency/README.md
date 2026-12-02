# Claude Ultra Engineering Efficiency pack

This pack installs reusable policies for one Claude Ultra subscription. It does not install a daemon, usage collector, API client, dashboard, or account credentials.

## Install

1. Run the installer plan for the target project and claude-ultra-efficiency pack.
2. Review the proposed file operations.
3. Apply only after confirming that destination ownership and contents are correct.

## Contents

- policies/model-routing.md: task classification and Claude model selection.
- policies/context-efficiency.md: context reuse, prompt-cache and session handoff rules.

The separate claude-ultra-efficiency skill provides the operator workflow. The AI Coding Hub runtime is responsible for telemetry collection and orchestration.
