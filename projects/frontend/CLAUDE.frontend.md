<!-- frontend-dev:start -->
## Frontend

This project uses the combined frontend template.

Before writing Next.js code, read the guide in `node_modules/next/dist/docs/` for this installed version.

For UI, copy, people, mobile layout, or code comments, follow the antislop skill that matches the task. Apply those rules while building.

When `nx.json` exists, run test, lint, and typecheck through the scripts named in `tickets/PROJECT.md`.

After a change the user can see, check the affected flow in the browser with the Playwright or Chrome DevTools MCP server. Confirm the action, not only that the page renders.

Set `applications` in `ai.config.json` from `apps/*/project.json`, or from the package name when the repo is one Next app. Disable `antd` in `ai.config.json` and `.mcp.json` when the project does not use Ant Design. Disable `nx-mcp` when there is no `nx.json`. Disable `storybook` when nothing serves `http://localhost:6006/mcp`.
<!-- frontend-dev:end -->
