# Subscription orchestration: Claude + Grok

This opt-in pack describes a subscription-only engineering workflow for a developer who has:
- Claude Pro ($20/month), used through Claude Code.
- Grok subscription ($30/month), used through a supported interactive coding-agent integration when the account and plan permit it.

The fixed subscription budget is $50/month. This is a budget assumption, not a claim that either subscription provides unlimited usage or unrestricted API access.

## Provider boundary

| Responsibility | Provider | Runtime |
| --- | --- | --- |
| Requirements, architecture, task decomposition | Claude | Claude Code |
| Implementation, routine debugging, test authoring | Grok | Supported Grok coding-agent integration |
| Independent second-pass review | Grok | Fresh read-only context |
| Final acceptance review | Claude | Claude Code |
| Merge and production release | Human | Git hosting / deployment workflow |

No GPT, Codex, Gemini, Qwen, local inference, API-key billing, or additional model provider is part of this profile. Existing repository provider packs remain untouched; this pack is explicitly opt-in.

## Operating rules

1. Claude reads the project instructions and current repository state before planning.
2. Claude creates a task contract with acceptance criteria and an explicit `owner_files` allowlist.
3. Grok receives only the task contract and relevant context, then works in its assigned checkout/worktree.
4. Parallel tasks are allowed only when their `owner_files` sets do not overlap.
5. Automated checks run from the target project's declared commands.
6. Grok can provide a fresh-context read-only review, but cannot approve its own work.
7. Claude reviews the actual diff, test output and evidence—not only the worker's summary.
8. The human approves merge, release, destructive actions and policy exceptions.

## Subscription and authentication safety

Use the official sign-in or subscription authentication flow exposed by the chosen coding-agent client. Do not scrape browser cookies, extract private session tokens, reverse engineer undocumented endpoints, or convert subscription credentials into API credentials. The runtime must stop and ask for setup if the user's account cannot authenticate through a supported flow.

Do not promise a fixed request quota, concurrency, model selection, or remaining-usage telemetry unless the provider exposes it to the authenticated client. Record unavailable values as `unknown`, not zero.

## Install

This pack is distributed by the repository's generic installer/skill mechanisms. It does not write to a user's home directory automatically and does not overwrite existing project instructions or settings.

See [workflow.md](workflow.md), [autonomy-modes.md](autonomy-modes.md), and [dashboard/README.md](dashboard/README.md).
