---
name: rust-engineering
description: Design, implement and verify Rust services, libraries and CLIs: Cargo workspaces, ownership and error handling, async with Tokio, unsafe and FFI boundaries, testing, security and deployment, driven by the target repository's own tooling.
---

# Rust Engineering

Use this skill **after technology discovery** when an approved task changes Rust code. It complements `polyglot-application-engineering` (cross-language, messaging, DevOps) and `backend-stack-engineering`; it does not replace repository discovery.

## Required workflow

1. Read the project's README, architecture notes and approved scope.
2. Detect the toolchain from evidence: `Cargo.toml`, `Cargo.lock`, `rust-toolchain(.toml)`, workspace members, `.cargo/config.toml`, `deny.toml`, `clippy.toml`, `rustfmt.toml`, CI config, `build.rs`.
3. Select only the applicable sections of `references/capability-matrix.md`.
4. State edition, MSRV, crate boundaries, feature flags, data contracts and failure modes before changing code.
5. Reuse the existing workspace layout and conventions. Do not bump the toolchain/edition/MSRV, add crates or enable features solely because this skill mentions them.
6. Verify with the repository's own commands. Record exact commands, versions and exit codes. Mark unavailable tools as not configured, never as passed.

## Guardrails

- Model errors with the project's convention (`thiserror` for libraries, `anyhow`/`eyre` for binaries); no `unwrap`/`expect` on fallible input outside tests and proven invariants.
- Every `unsafe` block has a `// SAFETY:` justification, stays minimal and is wrapped by a safe API; prefer a safe alternative first.
- Never hold a `std::sync` lock or a `RefCell` borrow across `.await`; never block the async runtime (use `spawn_blocking`); make cancellation safety explicit for futures used in `select!`.
- Keep public APIs stable: check semver impact of changing public types, features or MSRV.
- Avoid needless `clone`, allocation in hot paths and over-generic code; measure before optimizing.
- Add dependencies deliberately: check maintenance, licence, `cargo deny`/`audit` policy and feature flags; keep `Cargo.lock` committed for binaries.
- Do not read or commit secrets, credentials or production data.

## Completion report

Report evidence, design decisions, files changed, exact verification commands/results, MSRV or compatibility questions, unsafe/FFI changes, risks and rollback. A successful `cargo check` is not proof of readiness.
