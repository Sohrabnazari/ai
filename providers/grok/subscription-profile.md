# Grok subscription profile for coding tasks

## Responsibility

Grok is the bounded implementation worker:
- implement assigned files only;
- write and repair tests;
- investigate bounded defects;
- provide a fresh-context read-only review when requested.

It does not approve its own work, expand task scope, access secrets, merge, or deploy.

## Runtime and authentication

Use only an official or supported interactive subscription sign-in exposed by the selected coding-agent client. Kilo Code may be evaluated as a client integration, but compatibility with the user's exact Grok subscription tier must be verified before runtime support is declared.

Do not scrape browser cookies, extract session tokens, call undocumented private endpoints, or treat a consumer subscription as an API key. Do not assume API endpoints, unlimited usage, model selection, concurrency or quota telemetry are included.

If subscription authentication is unsupported or unavailable, mark the provider `unavailable`, queue the task and request user intervention. Do not silently fall back to another model/provider.

## Worker output

Return changed paths, concise summary, test commands and exit codes, known limitations, and any scope exception. The orchestrator verifies Git diff and evidence independently.
