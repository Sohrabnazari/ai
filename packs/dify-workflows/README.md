# Dify workflows capability pack

This pack defines reusable contracts and operator guidance for using Dify as an optional workflow runtime alongside the AI Coding Hub.

## Scope

- Workflow patterns for routing, review, Brain retrieval, and verified-change summaries.
- MCP publication and tool-grant guidance.
- Provider-neutral Hub correlation and audit contracts.

## Non-goals

- Does not install or deploy Dify.
- Contains no credentials, private workflow exports, database state, or runtime code.
- Does not replace the Hub orchestrator, model gateway, Engineering OS, or coding-agent workers.
- Does not transparently route requests made by Claude Code, Codex, Cursor, or OpenCode.

## Install

    python3 installer/manage.py install /path/to/project dify-workflows --apply

The pack is additive under .ai/vendor/packs/dify-workflows/. Review generated content before enabling an MCP endpoint. A project must separately deploy and configure its Dify instance.

## Contents

- workflow-catalog.md: workflow boundaries and input/output contracts.
- mcp-tools.md: proposed tools, authorization, and invocation rules.

See the [architecture decision](https://github.com/Sohrabnazari/ai/blob/main/docs/dify-workflow-orchestration.md) and [five-phase plan](https://github.com/Sohrabnazari/ai/blob/main/docs/dify-implementation-plan.md).
