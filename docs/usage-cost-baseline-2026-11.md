# CLI usage and cost baseline

Snapshot period: 2026-07-06 through 2026-11-23  
Prepared: 2026-11-29  
Source: user-provided CLI usage export discussed during model-routing analysis. Values are historical observations, not a provider invoice audit.

## Aggregate usage

| Metric | Total |
|---|---:|
| Input tokens | 173,169,092 |
| Output tokens | 36,940,913 |
| Cache-create tokens | 87,304,072 |
| Cache-read tokens | 9,973,078,977 |
| **Total reported tokens** | **10,270,645,412** |
| **Reported cost** | **$1,826.55** |

Cache-read tokens represent approximately **97.1%** of the reported token volume. Cache reads are not universally free; their billing rate depends on provider, model, cache policy, and transport.

## Reported cost by provider group

The export aggregates models within each provider group. It does not provide a reliable per-model cost allocation.

| Provider group | Reported cost | Share |
|---|---:|---:|
| Claude | $784.24 | 42.9% |
| Grok | $621.81 | 34.0% |
| Codex | $420.50 | 23.0% |
| OpenCode (big-pickle) | $0.00 | 0.0% |
| **Total** | **$1,826.55** | **100.0%** |

```mermaid
xychart-beta
  title "Reported cost by provider group (USD)"
  x-axis ["Claude", "Grok", "Codex", "OpenCode"]
  y-axis "USD" 0 --> 850
  bar [784.24, 621.81, 420.50, 0]
```

Do not attribute Claude group cost to Haiku, Sonnet, or Opus individually. The same restriction applies to the Grok and Codex groups.

## Recent weekly trend

The last four reported weeks (2026-11-02 through 2026-11-23) total **$1,016.16**, averaging **$254.04/week**.

| Reported week | Cost |
|---|---:|
| 2026-11-02 | $389.00 |
| 2026-11-09 | $360.61 |
| 2026-11-16 | $143.41 |
| 2026-11-23 | $123.14 |
| **Four-week total** | **$1,016.16** |

```mermaid
xychart-beta
  title "Last four reported weekly costs (USD)"
  x-axis ["Nov 02", "Nov 09", "Nov 16", "Nov 23"]
  y-axis "USD" 0 --> 400
  bar [389.00, 360.61, 143.41, 123.14]
```

The last seven reported weeks (2026-10-12 through 2026-11-23) total $1,620.45. The four-week figure is a historical window, not a normalized monthly forecast.

## Interpretation and limits

1. Provider-level totals combine multiple model IDs. Model-level spend cannot be reconstructed from this export.
2. The 9.97B cache-read tokens indicate repeated large context. They do not prove that cache reads caused the full reported cost.
3. The export does not establish invoice reconciliation, currency conversion, taxes, subscription fees, or credits.
4. A provider's $0.00 row is the export's reported value, not proof that the execution had no infrastructure or subscription cost.
5. Do not extrapolate a model-level saving from these aggregates. First capture one usage event per model request and subagent where the provider exposes that detail.

## Instrumentation required next

Every run must capture task_id, run_id, parent_run_id, agent_id, role, provider, exact model ID/version, transport, request/session ID, input/output/cache-read/cache-write tokens, provider-reported cost, estimated cost, currency, pricing snapshot, duration, retries, status, and final task outcome.

The purpose of this baseline is to establish a measurement starting point. It is not a benchmark proving that one provider or model is cheaper or better.
