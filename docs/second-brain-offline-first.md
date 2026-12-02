# Second Brain: offline-first local capture and synchronization

Status: reusable contract and local reference tool. This does not deploy the private Second Brain runtime or connect to any provider account.

## Decision

**Offline capture is the primary operating mode. Online services are optional accelerators, never prerequisites for capture, browsing, search, or editing.**

The local vault is the usable workspace. Markdown and JSON files are canonical, portable records. Obsidian is the primary local UI; it reads and writes those files directly. The SQLite outbox is operational delivery state only, not a competing knowledge database.

- Local capture, edit, organization, and search continue without internet.
- Local files remain readable and editable even if the sync database, central service, or provider is unavailable.
- A sync outage never blocks capture and never causes local changes to be discarded.
- Cloud processing and publishing are opt-in operations, not background defaults.
- Indexes, embeddings, generated summaries, and dashboards are derived and rebuildable.
- No local LLM/GPU is required for offline mode. Offline means local data operations, not local model inference.

## Data layout and source of truth

Use three physically distinct roots inside the private local vault; paths are examples and belong in untracked local configuration:

    <PRIVATE_VAULT>/
      private/       # personal notes, journal, health/finance, raw conversations; local-only
      shared/        # explicitly shareable project/engineering knowledge
      published/     # reviewed, sanitized copies approved for external services
      .system/
        outbox/      # SQLite queue and encrypted payload staging
        manifests/   # sync cursors, receipts, schema versions
        indexes/     # disposable local indexes

Rules:
- Markdown/JSON in the three roots are canonical. Never make PostgreSQL, a vector DB, AgentMemory, or a cloud notebook the only copy of a note.
- The .system directory is operational metadata. It can be rebuilt from canonical files and sync receipts where possible.
- Raw personal conversations and sensitive notes remain under private/.
- shared/ contains only material explicitly approved for sharing with a named project/workspace.
- published/ contains reviewed copies, not symlinks to private originals. Publishing is an explicit copy/export with provenance.
- Never mount or sync the private root into a coding-agent project workspace by default.
- Obsidian should open the local vault directly; no network dependency is part of normal note operations.

## Offline capture and sync flow

    Obsidian / local agents
             |
             v
    Markdown and JSON canonical files
             |
             v
    Local validation and deterministic indexing
             |
             v
    Encrypted SQLite outbox
             |
             v
    Network and sync policy available?
       | No                 | Yes
       v                    v
    Keep pending       Check scope and publishing allowlist
                            |
                     private/restricted?
                       | Yes       | No
                       v           v
                  Remain local   Upload ciphertext
                                    |
                              Durable central receipt
                                    |
                              Acknowledge event

The central service may be unavailable indefinitely without affecting local capture. Sync is at-least-once delivery with idempotent server receipts; the local event is acknowledged only after the central receipt is durably returned.

## Local encrypted outbox

The reference helper at examples/second-brain-offline-outbox.py uses only Python's standard library and SQLite. It is a local queue/reference implementation, not a production sync daemon.

Properties:
- Stores opaque age-v1 ciphertext only; plaintext payloads are rejected. The helper checks the age envelope header, not cryptographic authenticity; the producer must encrypt with age and the receiving side must verify decryption/authentication before accepting the payload.
- Stores a ciphertext SHA-256 digest and a non-secret key reference, never the encryption identity/passphrase.
- Uses SQLite transactions with synchronous=FULL, a unique idempotency key, and restrictive local file permissions. Queue metadata (stable references, scope, timestamps, and digests) is not encrypted by the helper; protect the database and its backups with full-disk/filesystem encryption and keep the DB inside the private local data root.
- Supports pending → leased → acknowledged/retry_wait/dead_letter transitions.
- Expired leases can be reclaimed after process/worker crashes.
- Acknowledgement requires a durable server receipt ID and is idempotent.
- Retry is bounded; exhausted attempts move to dead letter for operator review.
- The tool performs no network I/O. A separate sync adapter is responsible for connectivity, TLS, authorization, and receipt verification.

The helper requires payloads encrypted with age before enqueue. Example:

    age -r "$SBC_AGE_RECIPIENT" -o /tmp/event.age /path/to/event.json
    python3 examples/second-brain-offline-outbox.py init --db "$HOME/.local/share/second-brain/outbox.sqlite3"
    python3 examples/second-brain-offline-outbox.py enqueue \
      --db "$HOME/.local/share/second-brain/outbox.sqlite3" \
      --payload /tmp/event.age \
      --event-type source.captured \
      --source-id src_example-001 \
      --scope private --classification private \
      --canonical-ref vault://private/notes/example.md \
      --idempotency-key "sha256:stable-source-revision" \
      --key-ref local:age/second-brain
    python3 examples/second-brain-offline-outbox.py list --db "$HOME/.local/share/second-brain/outbox.sqlite3"

A sync worker claims due events only when online, uploads ciphertext, verifies the receipt, then calls ack. It must not acknowledge on HTTP 202/queued status unless the server contract explicitly guarantees durable receipt semantics. Network errors call retry; schema/scope/secret-policy errors are blocked or dead-lettered, not retried forever.

## Privacy and provider account policy

Offline mode does not require a premium AI account, API key, local model, or GPU. PR #96 already defines offline-safe versus network-required AI operations and local-model readiness checks; this branch does not duplicate that operation classifier. The current owner environment has no local inference/GPU capability, so the local inference fallback remains disabled.

The current online expansion profile is constrained by the owner's confirmed subscriptions (user-reported on 2026-11-28; account authentication and entitlement have not been independently inspected):
- Claude Pro: USD 20/month.
- Grok subscription: USD 30/month.
- Combined subscription budget: USD 50/month.

These subscriptions are not API credits. The local-first runtime must:
- Use native subscription sign-in only where the provider officially supports the relevant coding-agent workflow.
- Keep API-key billing disabled; never silently switch from subscription auth to API billing.
- Check provider CLI version, authenticated account status, plan/feature availability, and runtime capability before enabling an online action.
- Treat account plan names as eligibility hints, not guaranteed quota. Use authoritative provider-reported limits only; token estimates are not subscription allowance.
- Never scrape, export, or store session cookies, OAuth tokens, browser profiles, or provider credentials in the vault/outbox.
- If a subscription or capability is unavailable, remain in offline mode; do not substitute an unapproved provider.
- Route Claude/Grok work through the existing subscription orchestration profile (PR #27) and provider preflight (PR #85), instead of creating another model router. Offline operation classification is already proposed in PR #96; do not copy its Claude Max example profile because the currently confirmed user profile is Claude Pro plus Grok subscription. Account-entitlement work is active in PRs #89, #90, #91, #92, #93, #97, #98, and #100–#103; PR #88 was closed as a duplicate of #93. These remain unmerged proposals and need consolidation. This outbox branch does not duplicate account discovery; reuse the selected, reviewed implementation when online mode is integrated.
- Do not enable ChatGPT/Codex/Gemini, API providers, local inference, or GPU-dependent features in this initial offline-first slice.

Cloud processing is separate from capture:
- private and restricted records remain local by default.
- shared records require an explicit workspace/project grant.
- published records require a reviewed, sanitized copy and a named destination allowlist (for example, NotebookLM via an approved Drive export).
- NotebookLM is a consumer of approved published material, not the canonical vault or a sync target for private originals.
- No content is sent to Claude/Grok merely because the network becomes available. A user or explicitly approved workflow must request that operation.

## Validation and acceptance

The offline reference tests must cover:
1. Enqueue succeeds without any network dependency.
2. Plaintext payloads are rejected.
3. Replaying the same idempotency key and digest returns the original event.
4. Reusing a key with a different digest fails closed.
5. A worker crash/expired lease permits safe reclaim.
6. Retry backoff and max-attempt dead-letter behavior are deterministic.
7. Acknowledgement requires a receipt and is idempotent.
8. Project scope requires a project ID.
9. Queue metadata contains no raw payload, credential, absolute host path, or secret value.
10. Local Markdown/JSON files remain canonical and editable when sync is unavailable.

The public repository tests validate the reference queue only. Real vault integration, age key provisioning, Obsidian plugin behavior, provider authentication, server receipt durability, and cross-device sync remain runtime acceptance work in the private deployment.

## Delivery phases

The parent Second Brain Core plan remains 7 phases (SBC-0 through SBC-6). This work advances the existing Phase 1 / P1.7 local outbox slice; it does not add another top-level phase.

| Work package | Scope | State |
|---|---|---|
| P1.1 | Read-only storage discovery | Tooling delivered; host evidence pending |
| P1.2 | Stable UUID mount and reboot check | Planned |
| P1.3 | SSD/HDD layout and ownership | Planned |
| P1.4 | Fail-closed mount/link guard | Generic tooling delivered; host evidence pending |
| P1.5 | Non-destructive copy/verify/switch migration | Planned |
| P1.6 | AgentMemory and agent capture compatibility | Planned |
| P1.7 | Encrypted durable offline outbox and replay | Reference tool/tests added; private runtime integration pending |

Phase accounting remains honest:
- Design baseline: 1/1 delivered.
- Private runtime phases complete: 0/6 (0%).
- Phase 1 P1.7 reference implementation: delivered in this PR; real sync runtime: not implemented.
