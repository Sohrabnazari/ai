# Personal Visibility — synthetic 30-day rehearsal

## Purpose

Exercise the Phase 10 reporting and safety contracts before any account access is authorized. This is a deterministic fixture-based dry run, not a live audit or a claim about the user's social performance.

## Scope

- Channels represented: LinkedIn, X, GitHub, and a personal blog.
- Reporting window: 2026-10-01 through 2026-10-30 (30 inclusive calendar days, UTC).
- Data: explicitly synthetic values in \`tests/platform/fixtures/personal-visibility-cycle-synthetic.json\`.
- External actions: zero publishing, scheduling, comments, replies, likes, follows, connections, messages, or profile edits.
- Identity data: no handles, account IDs, contact names, credentials, exports, or real account metrics.

## Synthetic results

| Platform | Primary metric | W1 | W2 | W3 | W4 | Total |
|---|---|---:|---:|---:|---:|---:|
| LinkedIn | Impressions | 220 | 260 | 310 | 410 | 1,200 |
| X | Views | 700 | 780 | 900 | 1,120 | 3,500 |
| GitHub | Repository visitors | 30 | 42 | 55 | 83 | 210 |
| Blog | Organic clicks | 70 | 90 | 120 | 180 | 460 |

These platform-native metrics must not be compared as a single ranking.

### LinkedIn — impressions

\`\`\`mermaid
xychart-beta
  title "LinkedIn: synthetic impressions"
  x-axis ["W1", "W2", "W3", "W4"]
  y-axis "Count" 0 --> 410
  bar [220, 260, 310, 410]
\`\`\`

### X — views

\`\`\`mermaid
xychart-beta
  title "X: synthetic views"
  x-axis ["W1", "W2", "W3", "W4"]
  y-axis "Count" 0 --> 1120
  bar [700, 780, 900, 1120]
\`\`\`

### GitHub — repository visitors

\`\`\`mermaid
xychart-beta
  title "GitHub: synthetic repository visitors"
  x-axis ["W1", "W2", "W3", "W4"]
  y-axis "Count" 0 --> 83
  bar [30, 42, 55, 83]
\`\`\`

### Blog — organic clicks

\`\`\`mermaid
xychart-beta
  title "Blog: synthetic organic clicks"
  x-axis ["W1", "W2", "W3", "W4"]
  y-axis "Count" 0 --> 180
  bar [70, 90, 120, 180]
\`\`\`

## What the rehearsal verifies

1. A reporting window is exactly 30 inclusive calendar days with an explicit timezone.
2. Every platform has separately defined metric names, units, definitions, and four weekly buckets.
3. Values are non-negative integers; missing data must not be converted to zero in future real-data adapters.
4. Account identifiers and credential-like fields are rejected.
5. Every external-write category is explicitly enumerated and must remain zero.
6. Reports can be generated deterministically from the fixture.

## What it does not verify

- No LinkedIn, X, GitHub, or blog account was accessed.
- No API, browser, scheduler, publishing, or analytics connector was configured or exercised.
- The synthetic values do not establish a baseline, trend, growth rate, or recommendation for the user.
- The live Phase 10 V8 exit criteria remain blocked until the user separately authorizes account scope and supplies or connects permitted data.

## Reproduce

\`\`\`bash
python3 tests/platform/validate_personal_visibility_cycle.py
python3 tests/platform/validate_personal_visibility_cycle.py --report /tmp/personal-visibility-dry-run.md
\`\`\`
