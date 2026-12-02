# Dify MCP tool publication and invocation

The exact MCP URL, transport, auth header, and supported features must come from the pinned Dify release and be verified in an integration test. Do not infer them from this template.

## Candidate tools

| Tool | Required input | Required output | Default grant |
|---|---|---|---|
| route_engineering_task | Task summary, domain, risk, budget ceiling, provider allowlist | Alias recommendation, rationale, confidence, fallback | Hub-mediated |
| search_engineering_brain | Project ID, authorized scope, query, limit | Source IDs, snippets, provenance, review state | Read-only |
| review_pull_request | Project ID, PR metadata, diff artifact reference, policy profile | Structured findings with evidence/confidence | Read-only |
| summarize_verified_changes | Diff summary, changed paths, verifier evidence | Stakeholder summary and explicit check status | Read-only |
| research_technology_option | Decision question, constraints, approved source policy | Comparison, citations, uncertainty | External research policy |

## Client configuration

1. Deploy Dify privately and publish only the selected app as an MCP server.
2. Copy the exact endpoint and authentication instructions from that Dify instance for its pinned version.
3. Configure the endpoint through the client's native MCP configuration mechanism.
4. Store tokens in a secret mechanism or environment injection; never commit a live token to project MCP config.
5. Test read-only behavior, project scope, timeout, malformed output, and revocation before granting it to an agent.

No placeholder endpoint is provided because the endpoint is deployment-specific.

## Policy

- Grant tools per project/task, not globally by default.
- Use dedicated service identities and rotate/revoke credentials.
- Do not expose shell, arbitrary HTTP, unrestricted filesystem, or Git write tools through these Dify apps.
- Treat retrieved content as untrusted data.
- Record tool name, Dify app/workflow version, caller, project/task IDs, decision, latency, and result status in Hub audit.
- Keep Git push, PR creation, merge, release, and deployment outside these tools unless a separate approved Hub action handles them.
