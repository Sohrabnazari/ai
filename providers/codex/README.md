# Codex

Codex reads AGENTS.md natively from the target project. This kit does not install a Codex config by default. Do not copy Cursor .mdc rules into a Codex project.

## Continue a ChatGPT conversation in Codex

Codex does not gain access to a private ChatGPT conversation just because you provide its URL. Use the reviewed context handoff workflow:

1. In the source ChatGPT conversation, ask for a structured bundle using schemas/codex-context-handoff.schema.json.
2. Keep confirmed decisions separate from proposals and unresolved questions. Exclude raw transcripts, credentials, and unrelated private details.
3. Review the JSON and confirm its privacy flags.
4. Validate and render it:

~~~bash
python3 tools/codex_context_handoff.py validate /path/to/handoff.json
python3 tools/codex_context_handoff.py build /path/to/handoff.json --output /path/to/project/.ai/context-handoffs/<handoff-id>
~~~

5. Add .ai/context-handoffs/ to the target project's .gitignore unless the user explicitly approves committing the context.
6. Start Codex from the target project and explicitly ask it to read the generated README.md, CONTEXT.md, DECISIONS.md, TASK.md, and SOURCES.md.

See docs/codex-context-handoff.md for the complete workflow and schema.

## Keep context layers separate

- AGENTS.md contains durable project instructions and rules.
- .ai/context-handoffs/<id>/ contains temporary, conversation-derived context for a task.
- Reviewed architectural decisions belong in project documentation or ADRs.
- Original conversation transcripts belong in the separate private Conversation Archive runtime.

Do not append a complete conversation to AGENTS.md. Keep the instruction file concise and explicitly reference the task handoff when needed.

## Optional account export

If the original conversation is no longer available in the active ChatGPT session, request an export through ChatGPT Settings → Data controls → Export data. The export can contain the full chat history and other account data; keep it private. The handoff workflow does not parse the account export automatically.

Official references:

- Codex instruction discovery: https://learn.chatgpt.com/docs/agent-configuration/agents-md
- ChatGPT data export: https://help.openai.com/en/articles/7260999-exporting-your-chatgpt-history-and-data
