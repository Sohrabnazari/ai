# Agentic development pack

Install this into a checkout when agents should swarm through T3 Code.

```bash
./copy-into.sh /absolute/path/to/the/project agentic-dev
```

A second run replaces this pack's files and its `AGENTS.md` block. It does not replace an existing `AGENTS.md` body outside that block, and it does not change `ai.config.json`.

The install writes:

- `docs/ai/agentic-dev/` — architecture, patterns, sessions, GitHub rules, and routing
- `prompts/agentic-orchestrator.md` — the lead brief
- `.claude/agents/capability-scout.md` and `independent-reviewer.md`
- `tools/ai/discover-capabilities.sh` — installed commands only, no tokens

Run the probe from the target:

```bash
tools/ai/discover-capabilities.sh
```

`authenticated` is `yes` or `no` only for the GitHub CLI. Other agents stay `unknown` so the probe does not open a login or read a credential file. `unknown` still allows that provider. `no` and `absent` do not.

cmux, Docker, and a premium subscription are optional. The pack works with the providers the probe marks installed.
