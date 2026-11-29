# Grok

Grok is one model family in this kit. The model id is `grok`. The same model may build and review. The review still runs as a separate read-only pass with a fresh context, using `.cursor/agents/code-reviewer.md` or the Claude reviewer when the session is Claude.

Grok does not read Claude's `advisorModel`. Call the advisor pass before the plan is locked and again before `done`, and give it the evidence file rather than the builder's summary.

Agent files are the same Cursor and Claude files this template copies. Set the session model to Grok in the tool that is running. The workflow file is `providers/grok/instructions/workflow.md`. The shared steps are in `CONTEXT.md`. Do not send a private repository to a hosted model until that tool's data policy allows it.
