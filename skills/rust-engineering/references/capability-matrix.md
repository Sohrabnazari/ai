# Rust Engineering Capability Matrix

Use only rows matching the discovered stack. Verification columns are candidates when configured: run the project's existing command, never invent one.

| Capability | Repository/runtime evidence | Engineering concerns | Candidate verification when configured |
|---|---|---|---|
| Cargo workspaces and features | Cargo.toml, Cargo.lock, workspace members, feature flags, .cargo/config.toml | Crate boundaries, feature unification, edition and MSRV, dependency hygiene, build profiles | Existing cargo check/build, cargo test --workspace, feature-matrix CI jobs |
| Lints and formatting | clippy.toml, rustfmt.toml, #![deny(...)] attributes, CI | Lint level already enforced, no blanket #[allow], consistent formatting | Existing cargo fmt --check, cargo clippy with the project's flags |
| Ownership and API design | Public modules, traits, lifetimes, generics | Borrowing vs cloning, trait object vs generic, newtypes, builder patterns, semver of public API | Unit and doc tests, cargo semver-checks when configured |
| Error handling | thiserror, anyhow, eyre, custom error enums | Typed errors for libraries, context for binaries, no panics on external input, error mapping at boundaries | Tests for error paths |
| Async (Tokio/async-std) | tokio, futures, async-trait, runtime config | Blocking in async, locks across await, cancellation safety, bounded channels, timeouts, graceful shutdown | Tokio tests, loom or deterministic tests where configured |
| Web and RPC | axum, actix-web, tonic, hyper, tower | Extractors and validation at the boundary, middleware ordering, state sharing, error responses, protobuf compatibility | Existing integration tests with in-process servers |
| Persistence | sqlx, diesel, sea-orm, migrations | Compile-time query checks and offline data, transactions, pool sizing, migration safety | Existing migration check and tests on a disposable database |
| Unsafe and FFI | unsafe blocks, extern "C", bindgen, cbindgen, build.rs | Safety invariants, aliasing, lifetimes across FFI, ABI stability, panics across FFI | Miri, sanitizers or cargo-geiger when configured |
| Concurrency | std::thread, rayon, crossbeam, Arc/Mutex, atomics | Data races prevented by types but not deadlocks or ordering bugs, lock ordering, memory ordering | Stress tests, loom/shuttle when configured |
| Testing | tests/, #[cfg(test)], proptest, criterion, nextest | Deterministic tests, integration tests under tests/, property tests where used, benchmark baselines | Existing cargo test/nextest, coverage and bench targets |
| Supply chain and security | deny.toml, audit config, Cargo.lock | Advisories, licences, duplicate versions, build scripts and proc-macros as trusted code | Existing cargo deny/audit when configured |
| Container and release | Dockerfile, cross-compile config, release profile, CI | Static vs dynamic linking, musl vs glibc, strip/LTO choices, reproducible builds, minimal runtime image, non-root | Existing image build and smoke-test commands |

## Rules by area

### Errors and panics
A panic is a bug, not control flow. Convert external input failures to typed errors and surface them at the boundary with context. In libraries do not log and return the same error.

### Async
Use one runtime per binary. Prefer bounded channels and explicit backpressure. For CPU-bound or blocking work use `spawn_blocking` or a dedicated pool.

### Unsafe
Document the invariant, test the safe wrapper, and run Miri or sanitizers where the project has them. New `unsafe` needs reviewer sign-off.
