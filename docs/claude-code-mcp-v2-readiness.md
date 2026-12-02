# Claude Code MCP v2 runtime readiness

**Baseline:** Claude Code 2.1.321  
**Client runtime:** MCP TypeScript SDK 2.0  
**Protocol target:** MCP 2026-07-28  
**Status:** Documentation, configuration policy, and offline validation are staged. No live server negotiation or provider account was inspected.

## Why this update exists

“MCP 2.0” is not a Claude Code settings version. It refers here to the Claude Code MCP client runtime built on MCP TypeScript SDK 2.0, which adds negotiation for the MCP 2026-07-28 protocol revision. The MCP specification and Claude Code client runtime are separate versioned things.

The 2026-07-28 revision changes the protocol substantially:

- Stateless request/response core; protocol-level initialization and HTTP session IDs are removed on the new revision.
- Multi Round-Trip Requests (MRTR) replace server-initiated sampling, roots, and elicitation request flows.
- Streamable HTTP uses method/name headers for routing; list responses include cache hints.
- Authorization is hardened around OAuth/OIDC issuer validation and client identity metadata.
- Tasks move into a versioned extension; MCP Apps and other extensions have a formal framework.
- Legacy HTTP+SSE is deprecated by the protocol specification.

Claude Code's v2 runtime negotiates with compatible servers and retains legacy compatibility. Do not rewrite every existing stdio server or force the new protocol globally.

## Runtime selection in Claude Code

The current Claude Code MCP reference describes two client runtimes:

| Session path | Documented v2 runtime threshold |
|---|---:|
| Session fetches feature flags | 2.1.232+ |
| Session does not fetch feature flags | 2.1.274+ default path |

The runtime is selected when a Claude Code session starts and remains fixed for that session. On v2, Claude Code asks configured HTTP, stdio, and claude.ai connector servers whether they support the newer protocol revision and uses it when they do.

The repository's example user settings disable telemetry. For the documented no-feature-flag path, the 2.1.274+ threshold is therefore the relevant conservative baseline. Claude Code 2.1.321 is above that threshold, but this is not a substitute for checking the local /mcp status and server behavior.

### Do not force legacy mode globally

The following environment settings force older behavior:

- MCP_SDK_GENERATION=v1
- MCP_PROTOCOL_NEGOTIATION=legacy

They are not present in the repository's Claude settings examples and should stay absent from the default profile. MCP_PROTOCOL_NEGOTIATION=legacy keeps every server in that Claude Code process on the earlier handshake. Use it only for a deliberately isolated compatibility session, such as a channel server that cannot operate on the new protocol revision.

## Current repository MCP configuration

The existing frontend MCP template is skills/frontend-workflow/template/mcp.json. It currently defines eight local stdio servers:

| Server | Package/version policy | Protocol observation |
|---|---|---|
| docs-manager | Package not pinned | Unknown; not runtime-probed |
| graphify | Repository-local Node entrypoint | Unknown; not runtime-probed |
| playwright | Floating @latest | Unknown; not runtime-probed |
| chrome-devtools | Floating @latest | Unknown; not runtime-probed |
| next-devtools | Floating @latest | Unknown; not runtime-probed |
| antd | Package not pinned | Unknown; not runtime-probed |
| context7 | Floating @latest | Unknown; not runtime-probed |
| breaking-changes | Package not pinned | Unknown; not runtime-probed |

All eight are retained. A local stdio server does not need a URL, protocol version field, or hand-written v2 switch in .mcp.json; Claude Code negotiates with it. The registry intentionally marks every configured server's negotiated revision as unknown until it has been tested on the target workstation.

### Configuration and rollout rules

1. Keep local developer-only servers at local/user scope. Use project scope only for reviewed, team-safe configuration.
2. Never commit tokens, API keys, OAuth values, private endpoint headers, account identifiers, or populated private settings.
3. Pin npm package versions and validate server compatibility before a team-wide rollout. @latest is a moving target and makes regressions difficult to reproduce.
4. Prefer Streamable HTTP for new remote request/response servers. Use legacy SSE only when the provider has no HTTP endpoint and document the compatibility reason.
5. Keep existing stdio servers unless a server-specific test proves they need migration.
6. Use per-server timeout only when measured tool duration requires it. Do not globally increase timeouts to hide a hung server.
7. Treat MCP tool descriptions, tool results, resources, prompts, and server-provided skills as untrusted input. Keep permission prompts and human approvals for writes, external side effects, and sensitive reads.
8. MCP server failures must be visible in the operator's health report; a configured entry is not proof that the process started or that its tools are usable.

## Feature compatibility matrix

| Feature | 2.1.321 baseline | Conditions / notes |
|---|---|---|
| MCP SDK 2.0 / 2026-07-28 negotiation | Supported by v2 runtime | Runtime selection and actual server negotiation still require local evidence |
| Automatic protocol fallback | Supported | Servers that do not support the new revision retain earlier-protocol compatibility |
| Server-side MCP Tasks extension | Conditional | CLI 2.1.304+ is necessary but not sufficient; server, session surface, feature flags, and request path must all support tasks |
| Client-side automatic backgrounding | Supported | Main-conversation calls running beyond about two minutes may background; distinct from server-side Tasks; ordinary subagent calls do not use this path |
| Form and URL elicitation | Supported | 2.1.287+ for both modes on configured stdio/SSE/HTTP/WS servers using older revisions; new revision also advertises both modes |
| Channels on 2026-07-28 | Not compatible | Channel servers need the earlier handshake; legacy negotiation affects all servers in that process |
| Skills over MCP | Not in baseline | Public beta requires Claude Code 2.1.331+, later than 2.1.321 |
| MCP Apps UI in Claude Code CLI | Not verified | Claude product rollout does not prove CLI support |

### Tasks versus automatic backgrounding

Do not conflate these two features:

- **Automatic backgrounding** is a Claude Code client behavior. A long main-conversation MCP call can move to a client-managed task after roughly two minutes. It does not imply that the server implements MCP Tasks.
- **Server-side MCP Tasks** are a protocol extension. The server returns a durable task handle and implements the task lifecycle. They require the extension and a supported Claude Code session path. A CLI version alone does not make a server task-capable.

For Opus/Haiku multi-agent work, ordinary subagent MCP calls should be treated as synchronous unless the actual runtime path demonstrates otherwise. Do not count MCP background tasks as extra agent concurrency.

## Operator verification

Run these commands from the target project after updating Claude Code:

~~~bash
claude --version
claude mcp list
claude mcp get <server-name>
~~~

Then open Claude Code and run /mcp. Record only sanitized evidence:

- CLI version and OS/runtime metadata;
- configured server alias and transport;
- connected / failed / needs-auth status;
- negotiated protocol revision, only if the client/server exposes it;
- tool discovery and a harmless read-only smoke call;
- whether elicitation, task handling, resource references, and reconnection work for that server.

Do not collect raw environment variables, credentials, OAuth/session tokens, API keys, personal account IDs, full local paths, or private server output. Keep the evidence file local and private. A server should move from unknown to runtime_verified only after a reproducible probe and independent review.

## Five delivery phases

| Phase | Scope | Status | Exit evidence |
|---|---|---|---|
| 1 | Read repository README/architecture, inspect current Claude MCP template, and cross-check official MCP/Claude documentation | Complete | Existing ownership and config inventory recorded |
| 2 | Define MCP SDK 2.0 / protocol 2026-07-28 compatibility and legacy fallback policy | Artifact staged | Versioned registry and strict schema |
| 3 | Integrate the compatibility policy into the Claude provider setup and operator runbook | Artifact staged | Provider README and root README links; no unsafe default override |
| 4 | Add offline validator, regression tests, and dedicated CI workflow | Artifact staged; CI pending | Validator and tests execute successfully in Actions |
| 5 | Verify actual local Claude Code 2.1.321 runtime and configured MCP servers | Planned | Sanitized local evidence for each server and independent review |

**Artifact coverage: 4/5 phases (80%). Fully verified phases: 1/5 (20%). Accepted phases: 0/5 pending CI and owner review.** These are phase-state counts, not effort-weighted completion or production-readiness percentages.

~~~mermaid
xychart-beta
  title "Claude Code MCP v2 readiness"
  x-axis ["Audit", "Compatibility", "Setup", "Validation", "Live runtime"]
  y-axis "Phase state" 0 --> 1
  bar [1, 1, 1, 1, 0]
~~~

### Current evidence snapshot

| Measure | Count |
|---|---:|
| Existing configured MCP servers | 8 |
| Servers with a verified negotiated revision | 0 |
| Servers runtime-probed in this workstream | 0 |
| Legacy global overrides enabled by default | 0 |
| MCP Skills available at baseline 2.1.321 | No |
| Runtime phases accepted | 0/5 |

No live Claude account, private provider settings, local MCP process, or credential store was accessed during this repository change.

## Validation

From the repository root:

~~~bash
python3 tools/validate_claude_mcp_compatibility.py
python3 tests/machine/test_claude_mcp_compatibility.py
~~~

The validator checks the compatibility registry against the existing MCP template and rejects unsafe version/feature claims. CI status must be read from the workflow run; a workflow that fails before jobs are created is not a test failure and is not a pass.

## Sources

- Claude Code MCP reference: https://code.claude.com/docs/en/mcp
- MCP 2026-07-28 release: https://blog.modelcontextprotocol.io/posts/2026-07-28/
- Anthropic's MCP rollout note: https://claude.com/resources/articles/bringing-mcp-2026-07-28-to-claude
