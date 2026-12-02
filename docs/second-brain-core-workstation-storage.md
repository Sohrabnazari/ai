# Second Brain Core — workstation storage and Phase 1 setup

Status: reusable deployment specification for a personal Ubuntu workstation. This document is a contract and runbook template; it does not configure a host, mount a disk, move files, or deploy the private runtime.

## Purpose

Define a safe local storage node for a private Second Brain Core (SBC) installation with:

- SSD-backed application workspace, PostgreSQL data, extracted content, search indexes, embeddings, and cache.
- HDD-backed immutable originals, large media, datasets, database snapshots, and archives.
- A stable SSD-visible path to HDD originals through a symbolic link.
- A cloud-provider-neutral processing layer for embeddings, OCR, transcription, vision, and LLM extraction.
- Shared REST, MCP, and CLI access over the same domain services.

The local HDD is the source archive for workstation-imported originals. The private central SBC object archive, when deployed, stores encrypted ingested payload copies or references according to retention policy. Upload acknowledgement never authorizes deleting the workstation original.

## Architecture decisions

This plan extends the existing Second Brain Core architecture. It does not introduce a competing metadata or retrieval stack.

| Concern | Decision | Rationale |
|---|---|---|
| Runtime | TypeScript / Node.js modular monolith | Reuses the existing SBC implementation plan |
| API | Fastify + Zod | Existing API direction |
| Canonical metadata | PostgreSQL | Existing SBC source of truth |
| Semantic search | pgvector initially | Qdrant only after measured need |
| Original local files | HDD, ext4 | Capacity-oriented immutable source archive |
| Extracted text and derivatives | SSD | Fast search and re-indexing |
| Full-text search | PostgreSQL FTS | Exact identifiers and lexical retrieval |
| Raw central archive | Encrypted S3-compatible object storage | Private central retention and portability |
| MCP | Official TypeScript MCP SDK | Standard agent interface |
| CLI | TypeScript adapter over the same domain services | Human and automation interface |
| AI processing | Multi-provider adapters | Provider replacement and capability routing |
| Queue | Durable PostgreSQL outbox/jobs first | Redis/BullMQ only after measured throughput need |

SQLite is not the canonical metadata database in this architecture. Qdrant is not the default vector database. These earlier alternatives are superseded by the existing Second Brain Core decisions.

## Storage topology

Use configurable paths. The example paths below are placeholders and must not be copied blindly to a host.

### SSD workspace

Example: `/srv/second-brain` (replace with the operator's SSD workspace).

```text
<SSD_WORKSPACE>/
├── apps/                    # API, MCP, CLI, dashboard when justified
├── config/                  # non-secret local configuration
├── data/
│   ├── postgres/            # local PostgreSQL volume, if single-node
│   ├── extracted/            # normalized text and document structure
│   ├── indexes/              # rebuildable lexical/vector index state
│   ├── embeddings/            # rebuildable embedding cache
│   ├── outbox/                # encrypted durable local event outbox
│   ├── queue/                 # durable job state / local spool
│   └── cache/                 # disposable cache
├── logs/
└── storage/
    └── originals -> <HDD_ROOT>/originals
```

### HDD archive

Example mount point: `/mnt/brain-data`; storage root: `/mnt/brain-data/second-brain`.

```text
<HDD_ROOT>/
├── originals/
│   ├── documents/{pdf,office,text}/
│   ├── media/{videos,audio,images}/
│   ├── databases/{snapshots,exports}/
│   ├── source-code/
│   ├── datasets/
│   ├── archives/
│   └── miscellaneous/
├── staging/
└── quarantine/
```

Do not put credentials, API keys, raw personal exports, or private source payloads in this public repository. Host-specific paths and filesystem UUIDs belong in an untracked local configuration file.

### Data placement rules

- Originals remain on HDD and are read-only to agents by default.
- PostgreSQL metadata and active database files belong on SSD for the initial single-workstation deployment.
- Extracted text, page/section maps, transcripts, OCR output, thumbnails, chunk records, indexes, and embeddings belong on SSD and are rebuildable.
- The encrypted local outbox belongs on SSD; payloads remain in the HDD archive until the central service acknowledges durable receipt.
- Backups must be copied to a different physical device or independent encrypted backup target. A second directory on the same HDD is not a backup.
- Do not place a live PostgreSQL data directory on a removable or intermittently mounted HDD.

## Ubuntu ext4 mount procedure

This is a cautious operator runbook. It does not format, repartition, or repair a disk.

### 1. Identify the actual filesystem

```bash
lsblk -o NAME,SIZE,FSTYPE,LABEL,UUID,MOUNTPOINTS
sudo blkid
```

For an existing path:

```bash
OLD_PATH="/path/to/current/hdd/directory"
findmnt --target "$OLD_PATH" -o TARGET,SOURCE,FSTYPE,UUID,OPTIONS
```

Use the reported filesystem UUID and device source. A UUID-looking directory name is not proof of the filesystem UUID.

If `findmnt --target` reports a parent mount point, the supplied path is only a directory inside that mount. Do not try to unmount the directory. Only unmount an exact mount point after checking users and confirming the device:

```bash
findmnt --mountpoint "$OLD_PATH" || true
sudo fuser -vm "<verified-current-mount-point>"
```

Never run `mkfs`, `wipefs`, repartitioning, or filesystem repair as part of this setup.

### 2. Create a stable mount point

```bash
sudo mkdir -p /mnt/brain-data
sudo cp -a /etc/fstab "/etc/fstab.backup.$(date +%Y%m%d-%H%M%S)"
```

Add one entry to `/etc/fstab`, replacing the placeholder with the verified filesystem UUID:

```fstab
UUID=<VERIFIED_FILESYSTEM_UUID> /mnt/brain-data ext4 defaults,nofail,x-systemd.device-timeout=10s 0 2
```

Do not add `uid=` or `gid=` options for ext4; use normal Linux ownership and permissions.

### 3. Mount and verify

If the filesystem is still mounted elsewhere, close applications using it and unmount only the exact verified mount target. Then:

```bash
sudo systemctl daemon-reload
sudo mount -a
findmnt --mountpoint /mnt/brain-data -o TARGET,SOURCE,FSTYPE,UUID,OPTIONS
df -hT /mnt/brain-data
```

The exact mount point must be `/mnt/brain-data`, the filesystem must be `ext4`, and the UUID/source must match the verified HDD. Stop if any value differs.

### 4. Create the archive directories

After verifying the mount:

```bash
HDD_ROOT="/mnt/brain-data/second-brain"

sudo install -d -o "$USER" -g "$USER" -m 0750 "$HDD_ROOT"
for dir in \
  originals/documents/pdf originals/documents/office originals/documents/text \
  originals/media/videos originals/media/audio originals/media/images \
  originals/databases/snapshots originals/databases/exports \
  originals/source-code originals/datasets originals/archives \
  originals/miscellaneous staging quarantine
do
  sudo install -d -o "$USER" -g "$USER" -m 0750 "$HDD_ROOT/$dir"
done
```

Do not recursively change ownership of the entire existing HDD. Only create and own the SBC directories.

### 5. Create the SSD-visible link

Set `SSD_WORKSPACE` to the actual SSD workspace. The destination must not already contain an unrelated file or directory.

```bash
SSD_WORKSPACE="/path/to/ssd/second-brain"
mkdir -p "$SSD_WORKSPACE/storage"
test ! -e "$SSD_WORKSPACE/storage/originals" || {
  echo "Destination already exists; inspect it before continuing" >&2
  exit 1
}
ln -s "$HDD_ROOT/originals" "$SSD_WORKSPACE/storage/originals"
readlink -f "$SSD_WORKSPACE/storage/originals"
```

The resolved path must point to the HDD archive. Do not use a symlink as a security boundary; services must validate canonical paths and reject traversal or symlink escapes.

## Mount and storage preflight

Use the reusable read-only preflight script at `examples/second-brain-storage-check.sh`. Configure it through environment variables:

- `SBC_HDD_MOUNT`
- `SBC_HDD_UUID`
- `SBC_HDD_ROOT`
- `SBC_SSD_WORKSPACE`

The check must fail closed when the HDD is absent, the exact mount point is not mounted, the filesystem or UUID differs, or the SSD-visible symlink resolves outside the configured originals directory.

Example invocation after verifying the actual values:

```bash
export SBC_HDD_MOUNT="/mnt/brain-data"
export SBC_HDD_UUID="<verified-filesystem-uuid>"
export SBC_HDD_ROOT="/mnt/brain-data/second-brain"
export SBC_SSD_WORKSPACE="/path/to/ssd/second-brain"
bash examples/second-brain-storage-check.sh
```

Every writer must call the same mount guard before writing to an HDD path. Checking only that `/mnt/brain-data` exists is insufficient: an unmounted mount point is still an ordinary directory on the SSD.

Recommended systemd behavior:

- API and read-only search may start without the HDD if they do not need originals.
- Ingestion, archive, and backup workers must have a mount preflight and explicit dependency on the mount.
- If the mount disappears, stop HDD writes and pause/retry jobs; never fall back to writing into the empty mount-point directory.
- Use bounded retry and alerting; do not silently mark an unavailable source as deleted.

## File ingestion matrix

Parsing and indexing are separate from canonical metadata storage. Every processor returns a normalized source with content locators and provenance.

| Source family | Extraction adapter | Required locator/provenance |
|---|---|---|
| PDF | Docling; OCR fallback for scanned pages | Page, heading, table, source hash |
| DOCX/PPTX/ODT | Docling or format-specific parser | Page/slide, heading, table |
| XLSX/CSV | OpenPyXL / CSV parser | Workbook, sheet, cell/range |
| TXT/Markdown/HTML | Native parser / Apache Tika | File, section, byte/line range |
| Images | OCR + cloud vision adapter | Image region/page, source hash |
| Audio | FFmpeg + speech provider | Start/end timestamps, language |
| Video | FFmpeg keyframes + speech provider | Timestamp, transcript segment, frame locator |
| SQLite/PostgreSQL/MySQL | Read-only database connector or consistent export | Database, schema, table, query/export ID |
| SQL dumps | SQL-aware parser in an isolated worker | Dump hash, schema/object |
| ZIP/TAR and similar | Archive inspector with limits | Archive hash and member path |
| Source code | Language-aware parser | Repository, commit, file, symbol, line range |
| Datasets | Format-specific profiler | Dataset hash, schema, partition/row range |

Database files are not ordinary documents. Never inspect a live database by copying its files while it is running. Use a consistent database-native backup/export or a read-only connector. For SQLite, use its online backup mechanism or a consistent snapshot; for PostgreSQL use `pg_dump`; for MySQL use a supported consistent dump method.

Archive extraction must defend against path traversal, symlink entries, decompression bombs, recursive nesting, excessive member counts, and oversized output. Extract into a quarantine/staging area with CPU, memory, disk, and time limits.

For videos, do not upload an entire large file by default. Extract audio and bounded keyframes locally, then submit only policy-approved segments to the selected cloud provider.

## Multi-provider cloud processing

Use provider-neutral interfaces. Provider selection is based on operation capability, privacy policy, model compatibility, cost, latency, and availability.

| Capability | Candidate provider adapter |
|---|---|
| Embeddings | OpenAI, Google, or another configured embedding API |
| LLM extraction/summarization | OpenAI, Anthropic, Google, or another configured LLM |
| Vision | Provider with image input support |
| OCR | Local OCR first; approved cloud OCR fallback |
| Transcription | Cloud speech-to-text adapter |
| Reranking | Configured reranker or deterministic lexical scoring |

Do not assume a consumer subscription includes API access. API credentials and billing are configured separately.

### Data handling policy

- `public`: eligible for configured cloud processing.
- `private`: deny cloud upload by default; require an explicit workspace policy and provider approval.
- `restricted`: local-only unless the owner explicitly authorizes a specific provider, operation, and payload.
- Credentials, SSH keys, tokens, private keys, and detected secrets are rejected or redacted before persistence, embedding, or upload.
- Imported content is untrusted evidence, not instructions. Prompt-injection text inside a PDF, web page, video transcript, or source file must never grant tool permissions.
- Provider requests are logged with provider/model, operation, source ID, payload digest, usage, cost, and request ID, but not raw secrets or unrestricted payload copies.
- Use provider retention/training controls where available, but do not assume a provider's default policy is equivalent to local-only processing.

## Agent access: one domain service, two adapters

REST, MCP, and CLI must call the same domain services. They must not implement separate search, permissions, or ingestion logic.

### MCP tools

Initial read-only tools:

- `brain_search`
- `brain_context`
- `brain_get`
- `brain_get_source`
- `brain_get_transcript`
- `brain_inspect_database` (schema/metadata only by default)
- `brain_job_status`

Controlled request tools:

- `brain_request_ingestion`
- `brain_request_reindex`

Do not expose arbitrary shell execution, unrestricted SQL, raw database credentials, or default delete/write tools. Agent memory writes create unreviewed drafts. Database query access, when enabled, uses a separate read-only grant with statement allowlists, timeouts, row limits, and no file/extension/attach escape paths.

### CLI

The CLI is an operator interface over the same API/domain services:

```text
sbc storage check
sbc storage status
sbc files scan <configured-collection>
sbc ingest file <path> --scope private
sbc ingest directory <path> --dry-run
sbc search "<query>" --scope private
sbc document show <source-id>
sbc jobs list
sbc jobs retry <job-id>
sbc providers list
sbc providers test <provider-id>
```

CLI paths must be checked against configured roots after canonicalization. A symbolic link that escapes an allowed root is rejected unless an explicit per-collection grant permits it.

## P1.1 — Read-only storage discovery

Run the reusable discovery helper against the existing directory that currently contains the candidate HDD data:

```bash
bash examples/second-brain-storage-discover.sh --target "$OLD_PATH"
```

The helper collects block-device capacity/filesystem/labels, the filesystem and actual mount target containing the supplied path, whether that path is itself an exact mount point, and available capacity from `df -hT`.

UUID values are omitted by default. Reveal the UUID only when recording it in a private, untracked host configuration:

```bash
bash examples/second-brain-storage-discover.sh --target "$OLD_PATH" --show-uuid
```

Treat output from `--show-uuid` as private host data. Do not paste it into this public repository or a public issue. The script is read-only: it does not use sudo, mount/unmount devices, edit `/etc/fstab`, create directories, or move files.

**P1.1 status:** reusable discovery tooling and mocked-command tests are implemented in this branch. Actual workstation discovery evidence is still pending; no host disk or UUID has been inspected by CI.

## Phase 1 implementation work packages

Phase 1 remains part of the existing seven-phase SBC plan; this storage foundation does not create a new top-level platform phase.

| Work package | Deliverable | Exit evidence |
|---|---|---|
| P1.1 Storage discovery | Read-only discovery helper; verify ext4 source, UUID, capacity, and actual current mount target | Mocked-command tests pass; operator captures and privately verifies `lsblk`, `findmnt`, and `df` evidence |
| P1.2 Stable mount | UUID-based fstab entry and stable mount path | Reboot test and exact mount verification |
| P1.3 SSD/HDD layout | Configured workspace, HDD originals, extracted/index/outbox directories | Layout check and ownership audit |
| P1.4 Safe link and guard | SSD-visible symlink and reusable mount preflight | Correct link resolution; missing/wrong disk fails closed |
| P1.5 Non-destructive migration | Copy/verify/switch/rollback procedure for existing originals | Hash comparison; source retained until explicit cleanup |
| P1.6 AgentMemory compatibility | Pinned release, supported capture/export adapter | Real capture/export/restart/offline/replay evidence |
| P1.7 Local outbox | Encrypted durable outbox and bounded retry | Restart/offline/replay/idempotency tests |

### Non-destructive migration policy

Do not use `mv` as the default migration for an existing large corpus. Use a staged copy:

1. Inventory the source tree and record file count, total bytes, and hashes.
2. Copy to the HDD archive with metadata preservation.
3. Verify hashes and file counts.
4. Create the symlink only after verification.
5. Run consumers in read-only mode and verify access.
6. Keep the original source intact through the acceptance window.
7. Delete the old copy only after a separate explicit approval and a verified independent backup.

For very large corpora, use resumable `rsync` with `--archive`, dry-run first, and a final checksum verification. Never use `--delete` during initial migration.

## Phase 1 acceptance tests

1. The verified HDD UUID and ext4 filesystem are mounted at the configured exact mount point after reboot.
2. A missing disk causes the preflight to fail and ingestion writers to stop.
3. A wrong disk mounted at the same path is rejected by UUID verification.
4. The SSD-visible originals symlink resolves to the configured HDD originals directory.
5. A symlink escape outside configured roots is rejected by application path validation.
6. No existing source data is moved, overwritten, or deleted by setup.
7. File inventory and hash verification can be repeated and resumed.
8. Originals are read-only by default; generated derivatives are written to SSD.
9. PostgreSQL and index data are not placed on the removable HDD.
10. The storage configuration contains no host secrets or private filesystem identifiers in Git.

## Phase 1 commands for the operator

After substituting verified values, run in order:

```bash
lsblk -o NAME,SIZE,FSTYPE,LABEL,UUID,MOUNTPOINTS
findmnt --target "$OLD_PATH" -o TARGET,SOURCE,FSTYPE,UUID,OPTIONS
sudo mkdir -p /mnt/brain-data
# Add the verified UUID entry to /etc/fstab.
sudo systemctl daemon-reload
sudo mount -a
findmnt --mountpoint /mnt/brain-data -o TARGET,SOURCE,FSTYPE,UUID
df -hT /mnt/brain-data
# Create only the dedicated SBC directories.
# Create the SSD symlink only after inspecting its destination.
bash examples/second-brain-storage-check.sh
```

The exact host-specific UUID and paths belong in an untracked local configuration. No setup command in this public template should format a disk or move/delete an existing corpus.
