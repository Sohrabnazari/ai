# Media production integration contract

Status: provider-neutral contract. Executable adapters are not included.

## Lifecycle

| Operation | Contract |
|---|---|
| preflight | Detect tool, version, dependencies, disk/GPU needs, and credentials without exposing secrets |
| estimate | Return cost, duration, resource needs, and uncertainty |
| plan | Produce stage plan, assets, permissions, and approval points |
| execute | Run only approved stages; capture command, version, timestamps, logs, and outputs |
| checkpoint | Persist state; support safe resume and cancellation |
| verify | Probe media; record machine checks and human review |
| cleanup | Remove declared temporary files only; preserve sources and evidence |

## Tool-specific requirements

### OpenMontage
- Use as a pipeline/stage provider, not the Engineering OS task ledger.
- Discover current tools from its registry; do not hard-code advertised counts.
- Read the current pipeline manifest and stage skills before execution.
- Preserve its checkpoint and review gates.
- Verify whether HyperFrames is actually supported before claiming a direct integration.

### HyperFrames
- Optional renderer for HTML/CSS/JS composition.
- Pin CLI/package and FFmpeg versions; record dimensions, FPS, inputs, and render profile.
- Verify deterministic seeking, frame count, duration, audio sync, and captions.
- Test RTL/Persian captions and font shaping before claiming Persian support.
- Treat distributed/AWS rendering as a separate deployment choice.

### VoiceStudio
- Optional local voice/dubbing/transcription provider.
- Preflight model engine, model weights, API/MCP availability, hardware path, and language quality.
- Record model/weight license separately from application license.
- No voice cloning without explicit owner consent.
- Persian quality remains unverified until native-speaker listening tests pass.
- Do not rely on hosted Cloud API until availability and contract are verified.

## Evidence and approval
Each run writes `run-evidence.json`. Completion requires tool smoke tests, output hashes, media probe, visual/audio/caption/rights review, cost reconciliation, and recorded human decisions. Publishing is a separate approval-gated action.
