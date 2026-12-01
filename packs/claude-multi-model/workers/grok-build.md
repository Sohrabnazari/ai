# Grok Build worker profile

Use this worker only when the subscription router selects `grok-build`.

## Subscription and billing gate

- Authenticate with browser OAuth using `grok login`; verify the model catalog with `grok models`.
- Do not set `XAI_API_KEY` for this subscription route.
- Gemini 4 Neon and Gemini 4 Carbon are third-party models in Grok Build. They draw from the Other Models pool on eligible legacy Cursor plans (Pro, Pro+, Ultra, and Teams). They are not included in the newer X Subscription pool; on Premium and above they are billed at API list price from prepaid credit.
- Keep this worker disabled unless the owner confirms an eligible legacy Other Models pool, sets `subscriptionVerified=true`, sets `billingMode=legacy-other-models`, and records a fresh quota snapshot.
- Never top up prepaid credit or switch to API-key billing as an automatic fallback.

## Model selection

| Alias | Model ID | Intended work |
|---|---|---|
| Neon High | `gemini-4-neon` | Fast everyday agentic coding, repository exploration, tool-heavy execution |
| Carbon High | `gemini-4-carbon` with `--effort high` | Hard debugging, architectural reasoning, and complex multi-file implementation |

Neon is documented as high-intelligence and does not expose a separate effort level. Carbon supports high, medium, and low effort; use high for the Carbon High profile.

## Review

Use headless mode with only read/search tools exposed:

```bash
grok -p "<bounded review prompt>" \
  --cwd "<worktree>" \
  --model gemini-4-carbon \
  --effort high \
  --sandbox read-only --tools "Read,Grep" \
  --output-format json
```

For Neon, omit `--effort`.

## Implementation

Use the interactive TUI in the assigned worktree:

```bash
grok --cwd "<worktree>" --sandbox workspace --model gemini-4-neon
```

For Carbon High:

```bash
grok --cwd "<worktree>" --sandbox workspace --model gemini-4-carbon --effort high
```

Paste the approved task prompt from the prompt file. Keep normal permission prompts enabled. Never use `--always-approve` or `--yolo`.

## Required handoff

Return:

1. Summary of the implementation or review.
2. Changed file paths.
3. Tests run and exact outcomes.
4. Remaining risks or unresolved questions.

Do not commit, push, merge, or deploy. Claude remains the orchestrator and final integrator.
