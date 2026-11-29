<!-- frontend-dev:start -->
## Frontend

Before writing Next.js code, read the guide in `node_modules/next/dist/docs/` for the version this repo has installed.

When an antislop skill is installed, follow the one that matches the task for UI, copy, people, mobile layout, or code comments. Apply it while building.

Use `ai.config.example.json` while a ticket is in review, test, or pull-request steps. Use `ai.config.json` while exploring or implementing, so lint, test, build, and typecheck stay off until the test step. `allowAutoFix` stays false in both files. The no-storybook filenames are those same two files.

Fill `applications` from `apps/*/project.json` names, or from the package name when the repo is one app. Disable `antd` when the repo does not use Ant Design. Disable `nx-mcp` when the repo has no `nx.json`. Disable `graphify` when `tools/ai/run-graphify-mcp.mjs` is missing.

After a change a person can see, run the affected flow in the browser with the Playwright or Chrome DevTools server. Confirm the action, not only that the page renders.
<!-- frontend-dev:end -->
