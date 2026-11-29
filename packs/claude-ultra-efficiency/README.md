# Claude Ultra Engineering Efficiency pack

This pack installs reusable Claude Code efficiency and release-capability policies. It does not install a daemon, usage collector, API client, dashboard, or account credentials. Plan/model/usage access is determined from the selected account's fresh P8/P9 evidence, never from a tier label alone.

## Install

1. Run the installer plan for the target project and claude-ultra-efficiency pack.
2. Review the proposed file operations.
3. Apply only after confirming that destination ownership and contents are correct.

## Contents

- policies/model-routing.md: task classification and Claude model selection.
- policies/context-efficiency.md: context reuse, prompt-cache and session handoff rules.
- policies/release-capabilities.md: account-aware Fable 5.2 routing, cloud setup, storage, usage fixes, session recovery, ultrathink, and auto-mode trust boundaries.

The separate claude-ultra-efficiency skill provides the operator workflow. The AI Coding Hub runtime is responsible for telemetry collection and orchestration.
