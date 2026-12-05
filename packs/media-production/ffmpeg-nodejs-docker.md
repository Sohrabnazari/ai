# Node.js + FFmpeg Docker execution profile

**Status:** implementation specification; documentation only  
**Capability owner:** `media-production` pack  
**Runtime status:** no Docker image, Node adapter, or live media-processing integration is implemented by this document.

## 1. Purpose

Provide a reusable, provider-neutral execution profile for deterministic video inspection and frame extraction. Node.js owns orchestration, validation, process lifecycle, and evidence. FFmpeg/ffprobe own media decoding, filtering, encoding, and probing. Docker supplies a reproducible runtime boundary.

This is a low-level media utility consumed by the existing media-production workflow. It is not a second orchestrator, renderer framework, task ledger, or provider integration.

## 2. Ownership and boundaries

| Component | Responsibility | Must not own |
|---|---|---|
| Media-production skill | Select workflow, require approvals, request evidence | Runtime task state or credentials |
| Node.js adapter | Validate requests, build argument arrays, start/stop FFmpeg, collect exit status and evidence | Reimplement codecs or accept arbitrary shell commands |
| FFmpeg | Decode, filter, extract frames, transcode | Task state, approvals, asset rights |
| ffprobe | Inspect input/output streams, duration, dimensions, frame rate and codec | Human quality or rights decisions |
| Docker image | Pin the Node/OS/FFmpeg runtime and provide a non-root execution environment | Project assets, secrets or persistent task state |
| Project media workspace | Own source files, extracted frames, temporary files and outputs | Shared template-repository data |

Keep the execution boundary file/CLI based initially. Add an API, MCP server, queue, or remote worker only when a real integration requirement and separate design justify it.

## 3. Runtime baseline

- Use the target repository's supported Node.js LTS version. The reference baseline for this specification is Node.js 24.
- Prefer an official Debian slim Node image (for example, a Node 24 Bookworm slim variant) over Alpine for the first implementation. Alpine is acceptable only after the required codec and library matrix passes in CI.
- Install FFmpeg from the image distribution's package manager with noninteractive, minimal packages. Install `ffmpeg` (which supplies `ffprobe`) and CA certificates only when needed.
- Record Node, OS, FFmpeg and ffprobe versions in run evidence.
- Pin the base image by digest for release builds. For stronger reproducibility, use a controlled package snapshot or record and verify the installed FFmpeg package version.
- Do not assume that installing FFmpeg enables every codec, hardware accelerator, or proprietary format. Verify the exact input/output codec matrix with `ffmpeg -codecs`, `ffmpeg -encoders`, and representative fixtures.
- Prefer Node's built-in `node:child_process` APIs. Do not add `fluent-ffmpeg` or another wrapper unless a concrete capability justifies the dependency and its maintenance/security status is reviewed.

## 4. Container design requirements

A future implementation should:

1. Start from an official Node Debian slim image and install FFmpeg/ffprobe using the package manager.
2. Use `--no-install-recommends`, remove package lists after installation, and keep the runtime dependency set small.
3. Set an explicit working directory and copy dependency manifests before application source to preserve build caching.
4. Use the repository's package manager and lockfile. Do not assume npm when the target project uses pnpm.
5. Run as a dedicated non-root user. Ensure mounted input/output directories have deliberate ownership and permissions.
6. Keep source media and generated frames outside the image. Use bind mounts or the platform's artifact workspace.
7. Support read-only root filesystems where practical; make temporary and output paths explicit and writable.
8. Set CPU, memory, process, disk and execution-time limits at the container/worker boundary.
9. Avoid privileged mode, host networking, Docker socket mounts, unnecessary Linux capabilities and host filesystem mounts.
10. Pin image digests for production execution and scan the resulting image for vulnerabilities.
11. Keep credentials out of build arguments, image layers, environment dumps and run evidence.
12. Treat FFmpeg and its codec libraries as attack surface: keep them patched and process untrusted media in an isolated, resource-limited environment.

Do not claim hardware acceleration merely because the host has a GPU. NVENC, VAAPI and other accelerators require explicit device/runtime configuration and a separate smoke test.

## 5. Node.js process contract

Use `spawn` or `execFile` with a fixed executable and an argument array. Never concatenate user input into a shell command, use `shell: true`, or accept arbitrary FFmpeg flags from an untrusted caller.

The adapter should:

- Validate the input path, output directory, frame rate, output format and any requested time range.
- Resolve paths and ensure inputs/outputs remain inside the approved project workspace.
- Create the output directory before starting FFmpeg.
- Construct arguments as individual array elements.
- Use `-nostdin` and a controlled log level for non-interactive execution.
- Stream or bound stderr rather than buffering unlimited process output.
- Handle process `error`, `close`, non-zero exit codes, timeout, cancellation and parent shutdown.
- Propagate cancellation to the child process and wait for it to exit.
- Return a structured result with command identity (not secrets), exit code, duration, output paths and verification status.
- Never treat process startup or a zero exit code alone as proof that valid frames were produced.

A minimal extraction argument profile is:

```text
-hide_banner
-nostdin
-i <validated-input>
-vf fps=<validated-positive-rate>
-start_number 1
<validated-output-directory>/frame_%06d.jpg
```

Use PNG when lossless output is required. For JPEG, select and document quality settings. Keep user-controlled values validated and represented as separate arguments. Do not expose an unrestricted filtergraph or arbitrary protocol option through a public API.

### Input safety

FFmpeg accepts many protocols and complex media containers. For untrusted inputs, use an isolated worker with network egress disabled, strict workspace path checks, protocol restrictions appropriate to the selected formats, patched libraries, timeouts, and resource quotas. Do not rely on filename extensions or MIME headers as proof of file type. Do not allow arbitrary remote URLs or caller-supplied FFmpeg arguments by default.

### Output contract

- Output naming is deterministic and collision-safe.
- The frame rate and extraction semantics are explicit (for example, one frame per second).
- The caller can distinguish no frames, invalid media, unsupported codecs, timeout, cancellation and process failure.
- Partial outputs from failed runs are marked incomplete and are not published as successful artifacts.
- Cleanup only removes temporary files owned by the current run. Preserve original source media and evidence.

## 6. Verification with ffprobe

After extraction, use ffprobe to inspect the input and representative outputs. Record:

- Input container and stream metadata.
- Video codec, dimensions, pixel format, frame rate and duration when available.
- Audio stream presence when relevant.
- Number of generated frames and their file sizes.
- Output format and image dimensions.
- SHA-256 hashes for accepted outputs.
- FFmpeg/ffprobe versions and the exact profile used.

Use structured ffprobe output (JSON) and parse it in Node.js. Avoid parsing human-readable console output as a stable API. A valid process exit code with zero output files is a failed extraction.

## 7. Test strategy

Tests should be deterministic, local and independent of copyrighted media or external services.

### Unit tests

- Request validation: missing input, invalid frame rate, unsupported format and invalid paths.
- Argument construction: spaces and shell metacharacters remain single literal arguments.
- Output path confinement and collision handling.
- Process lifecycle: spawn failure, non-zero exit, timeout, cancellation and shutdown.
- Evidence generation and failure-state mapping.

### Container integration tests

Build the image in CI and verify:

1. `node --version`, `ffmpeg -version`, and `ffprobe -version` return successfully.
2. The process runs as non-root.
3. A synthetic short video can be generated and decoded.
4. A known extraction profile produces the expected frame count (allowing documented boundary semantics).
5. ffprobe confirms image outputs and expected dimensions.
6. A deliberately invalid input returns a non-zero/structured failure and is not marked complete.
7. Output can be written to the mounted workspace with expected permissions.
8. Timeouts and cancellation terminate the FFmpeg process.
9. The container cannot access the Docker socket or unrelated host paths.

Use FFmpeg's synthetic sources (for example, a generated test pattern and tone) instead of committing binary video fixtures. Keep integration tests bounded by duration, frame size and disk usage.

### Repository smoke baseline

The repository includes [tests/media/ffmpeg-smoke.mjs](../../tests/media/ffmpeg-smoke.mjs), a CI-only image definition at [tests/media/Dockerfile.smoke](../../tests/media/Dockerfile.smoke), the [Media FFmpeg smoke workflow](../../.github/workflows/media-ffmpeg-smoke.yml), and the existing [media schema/fixture validator](../../tests/media/validate.py), now wired into the main template validation workflow. The harness creates a short synthetic video/audio file, probes it, extracts three frames, verifies dimensions and a SHA-256 hash, rejects invalid media, and checks timeout termination. It also exercises paths containing spaces and Node spawn with shell disabled.

The CI workflow runs this harness as the non-root node user in a container with network disabled, a read-only root filesystem, a bounded writable /tmp, dropped capabilities, and CPU/memory/process limits. The workflow passed on PR head 0e4dedf19b17ede50be9d4223fb7a16f570b4d44, including the image build and container execution. The smoke Dockerfile is deliberately a CI fixture using a floating Node 22 Trixie base; it is not the production image and does not satisfy the production digest-pinning requirement.

This baseline does not implement the production Node adapter, prove arbitrary workspace path confinement, test the full codec matrix, or execute the third-party ffmpeg-skill package. The package comparison and independent security review remain separate gates.


### Independent verification

The implementing agent must not be the sole verifier. A separate read-only reviewer should inspect the Dockerfile, process invocation, path validation, failure handling, test evidence and final diff. Report exact commands, exit codes and skipped checks. Image build success is not evidence of media correctness or container security.

## 8. AI-agent implementation workflow

1. Inspect the target repository's Node version, package manager, lockfile, Docker conventions, CI, media formats and deployment environment.
2. Read this specification and the installed media-production pack. Reuse the existing orchestration, task, approval and evidence contracts.
3. Produce a short design brief covering input trust, codec requirements, frame extraction semantics, resource limits, output ownership and acceptance tests.
4. Confirm the target Node version and codec matrix before pinning image dependencies.
5. Implement a thin CLI/library vertical slice using Node's built-in process APIs.
6. Add Docker build and synthetic-media integration tests.
7. Run lint, type checks, unit tests, container tests and image scanning where supported.
8. Have an independent reviewer inspect the security and failure paths.
9. Record exact tool versions, image digest, commands, exit codes, output hashes and media-probe evidence.
10. Open a reviewable PR. Do not publish, upload, deploy or run costly GPU workloads without explicit approval.

Parallel tasks are allowed only when their file ownership is disjoint (for example, container build versus Node process adapter versus tests). Agree on the CLI contract and output schema before delegation.

## 9. Acceptance criteria

- [ ] A digest-pinned, non-root Node/FFmpeg image builds reproducibly in the target CI.
- [ ] The required codec and library matrix is documented and smoke-tested.
- [ ] Node invokes FFmpeg without a shell and validates workspace paths and parameters.
- [ ] Extraction produces deterministic, probe-verified image outputs from a synthetic video.
- [ ] Invalid media, unsupported codecs, no-frame output, timeout and cancellation are handled explicitly.
- [ ] CPU, memory, disk, process and time limits are configured at the execution boundary.
- [ ] Untrusted media is processed without network egress in an isolated worker.
- [ ] Tests and independent review evidence are recorded.
- [ ] The existing media-production task, approval and evidence ownership is reused; no duplicate orchestrator is introduced.

## 10. Current state and non-goals

This document remains an implementation specification. The repository now has a disposable CI smoke image and test harness, but it does not add a production Docker image, Node.js adapter, API/MCP integration, GPU configuration, or production deployment. Those require implementation and runtime evidence in a target repository.

Out of scope: building a full video editor, replacing OpenMontage/HyperFrames, inventing a second job queue, automatic uploads/publishing, or storing project media in this public template repository.
