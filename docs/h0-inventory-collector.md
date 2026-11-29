# H0 redacted host inventory collector

Status: implemented as a read-only operator utility. This is an input to H0-03, not proof that H0 has passed.

## Run

From a checkout on the machine being evaluated:

    python3 tools/h0_inventory.py
    python3 tools/h0_inventory.py --output ./h0-inventory.json

The output file is created with owner-only permissions (0600). Existing files are never overwritten. Store the output privately and review it before sharing any excerpt.

## Collected

- OS name/version, kernel, architecture, logical CPU count, and physical memory.
- Capacity and filesystem for a small allowlist of standard mount points.
- Docker CLI version only; Docker daemon health is deliberately not queried because the CLI may read the user's Docker context/config.
- Presence and version output for Claude Code, Codex CLI, Cursor Agent (cursor-agent), Gemini CLI, and Grok Build.

The Cursor probe intentionally uses cursor-agent, not the ambiguous agent alias, which may resolve to another tool on a developer PATH.

## Explicit exclusions

- No environment dump, hostname, username, IP address, disk serial, filesystem UUID, process list, SSH material, cloud metadata, API key, OAuth/session file, cookie, or provider account/billing data.
- No provider authentication check, model invocation, test task, worker launch, Docker container creation, network request, service change, or package installation. The optional output file is a new owner-only file.
- Child version probes receive only a minimal environment allowlist (PATH, locale, and Windows system roots); secrets and proxy variables are not forwarded.
- Docker probing is limited to docker --version with a three-second timeout; daemon status must be checked separately by the operator.

The inventory reports command availability/version only. It does not prove provider authentication, permission enforcement, session resume, usage accounting, credential isolation, Docker worker isolation, or host security.

## H0-03 mapping

Use the collected facts to populate docs/hub-h0-decision-record.md. Mark each value verified only after the operator checks the host and confirms the observation. The tool does not decide topology, identity, secret storage, ingress, retention, concurrency, RPO, or RTO.

The output contract is schemas/h0-inventory.schema.json. A synthetic example is tests/platform/fixtures/h0-inventory.example.json.

## Acceptance boundary

- Standard-library-only Python; no shell invocation.
- Child processes receive no credential or proxy environment variables.
- Output creation is exclusive and uses mode 0600.
- Missing commands and unavailable version probes are explicit statuses, never success; Docker daemon health is not checked.
- Provider execution, worker isolation, and H0 exit criteria still require real tests and owner review.
