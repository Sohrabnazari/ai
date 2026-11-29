# Phase 12 P8.2 — local-private provider account inventory

## Purpose

Store operator-supplied, sanitized account entitlement snapshots under a private user-data directory. Each account is identified by an opaque local alias. The inventory makes existing account tiers and evidence available to later routing work without moving identities or credentials into this public repository.

This is not a provider connector. It does not log in, inspect browser profiles, read OAuth/session stores, query account APIs, or discover a plan automatically. It stores only a snapshot the operator has already sanitized and explicitly supplied.

## Commands

Create a blank, unknown snapshot outside the repository:

~~~bash
python3 installer/accounts.py template --output ~/.local/share/ai-dev-kit/account-template.json
~~~

Edit only non-sensitive fields using the account's provider UI/CLI as the source. Keep the alias opaque (for example, claude-primary); do not use an email, username, account ID, organization ID, or credential.

Validate and add the snapshot to the local inventory:

~~~bash
python3 installer/accounts.py add ~/.local/share/ai-dev-kit/account-template.json
python3 installer/accounts.py list
python3 installer/accounts.py show claude-primary
python3 installer/accounts.py doctor
~~~

Use --data-dir /private/path before the subcommand to override the default inventory directory. The default is $XDG_DATA_HOME/ai-dev-kit/accounts, or ~/.local/share/ai-dev-kit/accounts.

## Snapshot rules

- The snapshot must match schemas/account-entitlement-snapshot.schema.json.
- The plan tier is descriptive metadata, not proof of model/tool access.
- Authentication, billing mode, plan evidence, model/tool capabilities, and usage are distinct facts.
- Non-authoritative usage cannot claim an available, near-limit, or exhausted quota state.
- Unknown or stale evidence remains unknown; no allowance is inferred from token counts.
- Credential-like keys and known token patterns are rejected, including camelCase variants.
- The alias is local-only and must not contain personal identity.

## Local storage guarantees

- Inventory directory permissions are set to 0700 on POSIX.
- Snapshot files are created exclusively with 0600 permissions on POSIX.
- Existing aliases are never overwritten; use a new alias for a new observation.
- Symlinked inventory directories and snapshot files are rejected.
- The inventory path must resolve outside the repository.
- No export, sync, provider login, API request, quota pooling, identity switching, or account rotation is implemented.

Windows relies on the current user's profile ACL; the tool does not attempt to rewrite Windows ACLs.

## Scope and remaining work

P8.2 delivers local-private storage and read-only inventory operations. Provider-specific discovery adapters and live Hub routing remain separate work. In particular, this command does not establish that an account is authenticated, that a plan is active, or that a model is available. Those facts must be independently observed and time-stamped by the operator/provider runtime.
