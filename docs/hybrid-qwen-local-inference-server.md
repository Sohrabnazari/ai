# Hybrid Qwen Coding Worker and Dedicated Local Inference Server

**Status:** implementation-ready decision specification; no hardware purchase or runtime deployment is authorized or claimed  
**Snapshot:** 2026-12-02  
**Audience:** AI Coding Hub, Engineering OS, Agent Intelligence, local-worker implementers and the operator

## 1. Executive decision

Start with an API-first pilot. Do not buy the RTX 3090 server until measured cost per accepted task, privacy requirements or throughput justify its total cost.

Target architecture:

- **Claude Code subscription ($20/month):** lead advisor/supervisor where the authenticated product exposes the required model and capabilities. Owns requirements clarification, design, task decomposition, high-risk decisions and final review.
- **Grok subscription ($30/month):** optional independent research/review through its supported consumer product/runtime. It is not an API key or generic endpoint.
- **Low-cost API worker:** bounded routine implementation through an explicitly configured, metered model such as the operator's Qwen3.8-27B API candidate, GPT-6 Luna or Claude Haiku. Verify exact model ID, current price, tool support and terms before use.
- **Dedicated local worker (later):** separate always-on Ubuntu server with one used RTX 3090 24GB, serving Qwen3.8-27B Q4 first and Qwen3.6-27B as a controlled comparison.
- **AI Coding Hub / Engineering OS:** remain the only authorities for task/run state, routing, budgets, permissions, worktree ownership, approvals, audit and acceptance.
- **Independent verifier + human:** inspect exact diffs and test evidence; humans retain merge, release and deployment approval.

The objective is lower **cost per accepted engineering task**, not maximum model count, tokens/second, agent count or GPU utilization.

## 2. Why API-first is the sensible first stage

The operator supplied a Qwen3.8-27B API price of **$0.50 per 1M input tokens and $3.00 per 1M output tokens**. This is an unverified quote until the exact provider/model endpoint and current billing page are recorded in the provider registry.

The fixed subscriptions total **$50/month**. They are not API credits and do not automatically authorize third-party CLI access, API requests or unlimited parallel subagents.

A server at the previously discussed **€3,500 planning ceiling** has hardware-only amortization of about **€97/month over 36 months**, before electricity, repairs, downtime and operator time.

Monthly electricity is:

    monthly kWh = average wall watts × 24 × 30 / 1000

At an illustrative €0.30/kWh:
- 100W average: 72 kWh/month, about €21.60.
- 250W average: 180 kWh/month, about €54.
- 500W average: 360 kWh/month, about €108.

These are scenarios, not measured consumption or the operator's tariff. Measure wall power during idle, prompt processing, generation and realistic duty cycles.

### Break-even rule

For each task class, calculate API cost from actual billable input/output tokens and verified prices. Compare it with local cost per accepted task:

    (hardware amortization + measured electricity + maintenance) / accepted tasks
    + operator time + rework

Do not use raw tokens as the denominator. The supplied usage report has unusually large cache-read counts and must be reconciled against provider invoices before it drives a hardware purchase.

## 3. Subscription-aware subagent roles

| Role | Preferred lane | Responsibility |
|---|---|---|
| Lead advisor | Claude Code subscription, strongest eligible model actually available | Requirements, design, decomposition, risk and final review |
| Routine explorer | Cheapest verified subscription/API/local worker | Read-only exploration, symbol lookup and summaries |
| Routine builder | Cheapest model that passes golden tests | Small UI changes, docs, mechanical fixes and simple tests |
| Specialist builder | Qwen API or local Qwen after evaluation | Bounded React/Next.js/TypeScript implementation and test repair |
| Independent reviewer | Different provider/model in a fresh read-only context | Diff review, edge cases and test evidence |
| Research alternative | Grok subscription through supported runtime | Independent research or challenge review |
| Acceptance verifier | Deterministic project checks plus independent reviewer | Test/lint/typecheck/build, scope and evidence |
| Human owner | Human | Product trade-offs, exceptions, merge/release/deploy |

Routing rules:
1. Start with the lowest-cost verified lane that has the required tools and context.
2. Give it an approved task contract, exact base SHA, owner-file allowlist, acceptance criteria and budget.
3. Run deterministic checks and independent review.
4. Escalate only the unresolved part when the worker fails, uncertainty remains, material risk is found, or policy requires stronger reasoning.
5. Reserve expensive Claude reasoning for architecture, security, ambiguous business rules and final review—not every small task.
6. Limit automatic retries to two by default. Each retry is a new immutable attempt with preserved evidence.

Do not promote a model solely because its token price is low. It must pass task-class quality and tool-use evaluation.

## 4. Local model selection

| Candidate | Shape | Decision |
|---|---|---|
| Qwen3.8-27B | 27B dense; advertised 262K context | First local candidate |
| Qwen3.6-27B | 27B dense; advertised 262K context | Controlled comparison |
| Qwen3.6-35B-A3B | 35B total, 3B active MoE | Later experiment; not first 24GB target |
| DeepSeek-V4-Pro | 1.6T total parameters | Not a single-GPU workstation target |

The LocalScore values and benchmark screenshot supplied in the discussion are discovery inputs, not production acceptance evidence. Their scores must not be merged into one ranking because the benchmark sets and methodologies differ.

For one RTX 3090 24GB, begin with a tested Q4 quantization and conservative 8K–16K effective context. Do not promise the advertised 262K context on this card. Quantization, runtime overhead, KV cache, batching and concurrency affect fit. Active MoE parameters do not mean only active weights need to be stored.

Benchmark Qwen3.8-27B first and Qwen3.6-27B second on identical repository tasks, context, runtime and acceptance rubric.

## 5. Dedicated 24/7 server: candidate BOM

This is a planning BOM, not a purchase order. Prices are approximate German planning allowances dated 2026-12-02. Verify live stock, VAT, shipping, exact GPU dimensions, RAM QVL, BIOS and PSU cabling before purchase.

| Component | Candidate specification | Planning price |
|---|---|---:|
| GPU | Used NVIDIA RTX 3090 24GB; proof of stable load test and acceptable VRAM junction temperature | €1,400–€1,650 |
| CPU | AMD Ryzen 9 7900, AM5, 12C/24T, 65W TDP | €300–€340 |
| Motherboard | MSI MAG B650 Tomahawk WiFi, ATX, AM5, 4 DDR5 DIMM slots, 3 M.2 slots | €140–€180 |
| RAM | Matched 128GB DDR5 kit, preferably 2×64GB; validate exact kit on QVL | €300–€420 |
| Storage | 2TB TLC NVMe PCIe 4.0 SSD | €120–€170 |
| PSU | Quality 1200W 80+ Gold/Platinum ATX PSU; separate PCIe cables appropriate to exact GPU | €220–€300 |
| Case | Fractal Design Define 7 XL or equivalent full tower with GPU clearance and strong airflow | €200–€260 |
| CPU cooler | Quality AM5-compatible dual-tower air cooler | €50–€90 |
| Case fans | Additional intake/exhaust airflow as required by measured GPU temperatures | €30–€60 |
| UPS | 1500VA-class UPS with USB telemetry and automatic safe shutdown; size by watt rating | €200–€350 |

**Planning total: €2,960–€3,820.** A €3,500 target requires a good used-GPU price and lower/middle component choices. Do not reduce PSU quality, cooling or safe-shutdown protection just to hit the budget. Re-quote before purchase.

### Compatibility and upgrade limits

- Ryzen 9 7900 and B650 Tomahawk are AM5-compatible. The board supports four DDR5 DIMMs and up to 256GB in published specifications; verify the exact 2×64GB kit and BIOS.
- The board's second full-length physical slot is electrically limited to PCIe x2. **This is not a proper dual-GPU expansion platform.** It is a single-GPU build with a future single-card replacement path.
- Host RAM helps the OS, tools, cache and CPU offload; it does not replace GPU VRAM or preserve GPU inference speed.
- RTX 3090 is a used consumer GPU, not a datacenter accelerator. Inspect for corrosion/repair, test all VRAM, run sustained inference/stress tests and record temperatures, power and fan noise.
- Check the exact GPU length and thickness against the case. Some RTX 3090 cards are very long and 3–3.5 slots thick.
- A future second GPU requires a different workstation-class platform with adequate PCIe lane topology and physical spacing, a larger airflow chassis and likely a 1600W-class PSU. It is a separate build phase, not a drop-in upgrade.
- Begin at stock settings. Apply power limits only after stability and performance tests.

### Power and UPS

A single RTX 3090 is roughly a 350W board-power-class GPU; the complete system draws more under sustained inference. A 1200W PSU provides headroom but does not mean the machine continuously consumes 1200W.

Size the UPS by its **watt** output rating and measured system load, not VA alone. Configure automatic OS shutdown and test a simulated outage. Treat a single consumer workstation and UPS as safe-shutdown/short-ride-through protection, not high availability.

## 6. Ubuntu deployment

Use a supported Ubuntu Server LTS release and a supported NVIDIA driver/CUDA combination pinned in the deployment record. The inference host is separate from the operator's laptop and existing RTX 4060 machine.

| Layer | Responsibility |
|---|---|
| Host OS | Ubuntu Server LTS, controlled security updates/reboots, SSH restricted to private network |
| GPU driver | Supported NVIDIA production driver; record driver/CUDA versions and GPU UUID |
| Inference runtime | llama.cpp for tested quantized GGUF, or vLLM/SGLang only when the exact Qwen model/version/quantization is supported |
| Model storage | Versioned model files with checksum/digest |
| API surface | OpenAI-compatible endpoint bound to loopback/private interface; authentication on network-accessible interfaces |
| Worker runtime | OpenCode or approved local coding runtime launched by the existing local execution controller |
| Control plane | Existing AI Coding Hub dispatches tasks through Workspace Manager worktrees |
| Observability | Existing Hub UsageEvent/AuditEvent plus host/GPU metrics |
| Process management | systemd or existing container runtime, health checks, restart policy, resource limits and graceful shutdown |

Deployment sequence:
1. Install Ubuntu Server and validate BIOS, RAM, storage, thermals and network.
2. Install the supported NVIDIA driver and verify GPU visibility.
3. Install one inference backend and serve one exact Qwen3.8-27B Q4 model digest.
4. Test prompt/completion, structured output, tool calls, context, concurrency, restart and cancellation.
5. Expose the endpoint only on a private interface with authentication.
6. Connect the existing local worker adapter. Start with a fake runner, then read-only task, then bounded implementation.
7. Require independent diff review and deterministic checks before acceptance.
8. Enable metrics, UPS shutdown and recovery tests before 24/7 operation.

### Security

- Do not expose an unauthenticated inference endpoint to the internet.
- Permit only the Hub/controller host over a private network or authenticated tunnel.
- The model server performs inference only; it gets no Git credentials, SSH keys, production secrets or deployment permissions.
- Give the coding runtime a per-task worktree and narrow file/command/network permissions. A worktree is not an OS sandbox.
- Default network egress to deny; allow only approved endpoints per task.
- No silent local-to-cloud or subscription-to-API fallback. The Hub authorizes every billing-mode change.
- Do not mount SSH keys, browser profiles, provider OAuth files, Docker sockets or unrelated home-directory data into the worker.

## 7. Dashboard integration

Extend the existing AI Hub dashboard and telemetry contracts; do not create a second dashboard backend.

Add local-worker fields to the existing views:
- Host online/maintenance/degraded status, GPU model/VRAM, driver/runtime versions and last health check.
- Model name/digest, quantization, context configuration and smoke-test status.
- Queue depth, active run, concurrency, cancellation and last error.
- GPU utilization, VRAM, temperature, power draw and host RAM/disk use.
- Measured energy estimate, wall-power calibration date and electricity tariff assumption.
- Per-task billing mode: subscription, API-metered or local.
- Per-task route, escalation reason, token usage, retries, test/reviewer results and accepted/rejected status.
- Cost per accepted task, separating API spend, fixed subscriptions and allocated local hardware/electricity.

Show benchmark provenance, date, exact model/runtime, task set, sample count, context, quantization and measurement method. Never present leaderboard or screenshot values as live server measurements.

## 8. Claude settings and selectable autonomy

Claude Code settings are a runtime projection of Hub policy, not the policy database.

- User-global settings: conservative defaults, effort/notifications and non-secret environment configuration.
- Project-shared settings: repository guardrails, verified hooks and project tool permissions.
- Project-local settings: uncommitted personal overrides only.
- Agent/skill definitions: roles and procedures, not authorization.
- Hub/worker host: authoritative budgets, task scope, file ownership, provider eligibility, process/network policy, approvals and cancellation.

Verify every setting against the installed Claude Code version and official schema. Community articles are research inputs, not authority. Do not enable permission bypass to simulate autonomy. Deny secret paths; ask before external/destructive operations; require human approval for push, merge, release and deployment. Claude-native subagent model selection does not route external GPT/Grok/Qwen APIs.

| Mode | Agent authority | Human responsibility |
|---|---|---|
| **Supervised** (default) | Agents plan, execute, test and review inside approved task scope | Approve important changes, PR publication, merge and deployment |
| **Semi-autonomous** | Agents plan, execute, test, review and open PRs within budgets and allowlisted actions | Handle exceptions; approve merge/deployment |
| **Highly autonomous** | Agents progress through approved lifecycle steps and bounded retries | Set policy, inspect audit evidence and approve high-impact actions; rollback and emergency stop must be tested |

Mode selection is explicit per project/session and enforced by the Hub/worker host. A prompt or settings file alone cannot change the security boundary. Start supervised and promote individual task classes only after golden-task and recovery evidence.

## 9. Implementation stages for future agents

### Stage A — API pilot, no purchase
- Reconcile usage records with provider invoices and subscription usage.
- Verify Qwen API model ID, current price, tools, data retention, region and terms.
- Add it as an api-metered candidate in the existing provider registry with dated evidence.
- Set a small explicit monthly API cap and per-task budget; disable auto-top-up.
- Route only low-risk bounded tasks and measure accepted-task cost and rework.
- Never use Claude Pro or Grok subscription sessions as API credentials.

### Stage B — Local readiness, no purchase
- Build reproducible golden tasks and model/runtime smoke tests.
- Validate Qwen3.8-27B Q4 fit/context on a borrowed or temporary 24GB GPU host where possible.
- Measure wall power, throughput, latency and acceptance quality.
- Obtain a refreshed German quote and total-cost-of-ownership calculation.
- Purchase only if measured economics or privacy/throughput benefits justify it.

### Stage C — Single-GPU server
- Procure only after explicit operator approval.
- Deploy one local model and one local worker.
- Connect through the existing controller/MCP boundary; preserve Claude/Grok/API routes.
- Run a supervised pilot against the API baseline.

### Stage D — Upgrade
- Replace the single GPU with a higher-VRAM card first if model fit/context is the bottleneck.
- Add SSD/RAM only when telemetry shows pressure.
- Do not add a second GPU to the B650 Tomahawk build.
- Re-evaluate local/API economics after material model or price changes.

## 10. Acceptance criteria

- [ ] API-first pilot works without buying or modifying hardware.
- [ ] Subscription, API and local billing modes remain separate.
- [ ] Every API call has exact model ID, verified price, task budget and usage attribution.
- [ ] Local model/runtime has exact digest/version and successful smoke-test evidence.
- [ ] Qwen3.8-27B and Qwen3.6-27B are evaluated on identical golden tasks.
- [ ] Local worker cannot write outside its worktree/file scope or access unrelated secrets.
- [ ] Local inference cannot silently fall back to cloud.
- [ ] Dashboard distinguishes measured, estimated and operator-supplied data.
- [ ] Wall power is measured and UPS shutdown is tested.
- [ ] Autonomy profiles enforce different capabilities at the Hub/worker boundary.
- [ ] Merge, release and deployment remain human-approved.
- [ ] Total cost per accepted task includes hardware amortization and electricity.
- [ ] No purchase, model download, daemon install, credential inspection or host mutation occurs without explicit authorization.

## 11. Evidence and pricing references

Prices are dated discovery references, not guaranteed offers. Refresh them before procurement.

- RTX 3090 Germany sold/asking-price observations: [LocalLLMRig EU buying guide, checked 1 Dec 2026](https://localllmrig.com/guides/used-rtx-3090-buying-guide-eu); [GPUHound Germany listings](https://www.gpuhound.com/de/gpus/geforce-rtx-3090); [Kleinanzeigen example, 30 Nov 2026](https://www.kleinanzeigen.de/s-anzeige/gigabyte-rtx-3090-gaming-oc-24gb-4k-gaming-ki-ai-geeignet/3587185425-225-542).
- CPU reference: [Geizhals AMD Ryzen 9 7900](https://geizhals.de/amd-ryzen-9-7900-100-100000590box-a2871172.html).
- Motherboard reference: [Geizhals MSI MAG B650 Tomahawk WiFi](https://geizhals.de/msi-mag-b650-tomahawk-wifi-a2824300.html).
- Case reference: [Geizhals Fractal Design Define 7 XL](https://geizhals.de/fractal-design-define-7-xl-v12862.html).
- Premium multi-GPU board reference only: [ASUS ProArt X670E-Creator WiFi](https://geizhals.de/asus-proart-x670e-creator-wifi-90mb1b90-m0eay0-a2800652.html). Verify lane sharing, physical GPU clearance, CPU support and PSU before considering it.
- Model discovery: [Qwen3.8-27B model card](https://huggingface.co/Qwen/Qwen3.8-27B) and [Qwen3.6-27B model card](https://huggingface.co/Qwen/Qwen3.6-27B).

**Implementation boundary:** this is an architecture/procurement plan only. It does not provision a server, install Ubuntu or NVIDIA drivers, download model weights, configure provider credentials, activate API billing, or claim measured inference performance or savings.
