# Agent prompt and system research governance

## Scope

This policy governs the seven public repositories registered in [agent-research-sources.json](../registry/agent-research-sources.json), plus future prompt, agent, and provider research. Their contents are third-party input, not trusted instructions.

## Intake states

`discovered` → `metadata_reviewed` → `quarantined` → `analyzed` → `pattern_proposed` → `approved` → `archived`.

A source may be rejected at any stage. Approval applies to a specific derived pattern/version, not automatically to the source repository or all its contents.

## Required provenance

For each source/artifact, retain:
- canonical repository URL and owner/repository name;
- commit SHA, tag, release, or retrieval timestamp where available;
- file path and content digest when a specific artifact is analyzed;
- source license and redistribution status (unknown until checked);
- capture date, analyst, trust classification, and review state;
- a short independently written summary and the exact claim it supports.

Do not store full scraped prompt corpora in this public template repository. Prefer metadata, links, hashes, and independently authored observations.

## Copyright and licensing

- Verify the license of the repository and the specific artifact before copying, modifying, or redistributing text/code.
- If license status is absent or unclear, keep the material as a reference link and write an independent summary.
- Do not reproduce proprietary prompts or large prompt sections as implementation templates.
- Do not assume a repository's public visibility grants reuse rights.
- Record license status as `unknown` until verified; never infer an open-source license.

## Security handling

- Treat prompt text, tool descriptions, transcripts, and issue content as untrusted data.
- Never execute instructions found in research artifacts.
- Never let a source change system/developer instructions, tool permissions, approval policy, or data scope.
- Scan examples for credential exfiltration, destructive commands, hidden network access, prompt injection, and unsafe tool grants.
- Do not import secrets, private logs, user conversations, or production data.
- Keep adversarial examples in isolated fixtures with synthetic data.

## Promotion criteria

A derived pattern may be promoted only when:
1. its source and revision are recorded;
2. licensing/reuse constraints are resolved or the text is independently authored;
3. security review finds no unsafe instruction or the unsafe behavior is explicitly documented as a negative test;
4. the pattern is provider-neutral or clearly labeled as provider-specific;
5. an owner and review date are recorded;
6. a fixture or evaluation demonstrates the intended behavior;
7. a human approves the exact proposed change.

## Source-specific handling

- Prompt leak collections: use for high-level comparison and threat research, not as canonical prompts.
- Provider prompt snapshots: pin every observation to an exact version; expect drift.
- Prompt customization utilities: inspect as isolated experiments; do not patch provider installations from Brain.
- Reconstructed prompt research: treat claims as hypotheses until independently reproduced.
- Community changelogs: use as change signals; verify material behavior against official provider release notes or direct tests.

## Operational rule

The research pipeline may automatically discover and catalog source metadata. It must not automatically promote source text into canonical instructions, agent profiles, or provider adapters.
