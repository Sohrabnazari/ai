# Personal Visibility schedule contract

Status: recommended operating cadence for a solo engineering professional. These are host scheduling instructions, not active cron jobs. Installing this pack does not register schedules or authorize account access.

## Time and execution policy

- Resolve execution times from the private workspace's configured IANA timezone.
- If the timezone is missing or invalid, do not schedule time-based runs; ask the user to configure it. Never silently assume UTC for a person's local schedule.
- Keep routine work on weekdays. Respect configured quiet hours, holidays, and user pause state.
- A scheduled run may research, organize, draft, validate, and report. It may not publish, schedule external posts, edit profiles, like, follow, connect, comment, reply, or message.
- Human approval is required for every external write and is bound to the exact content revision, destination, action, and time.
- A missed run is skipped or rescheduled with the user's permission; do not create a backlog burst.
- If source material, permissions, or metrics are unavailable, record the blocker. Do not fabricate a substitute.

## Recommended weekly schedule

| Routine ID | Cadence | Local window | Budget | Inputs | Output |
|---|---|---:|---:|---|---|
| pv-weekly-standup | Monday | 09:00–09:15 | 15 min | Open tasks, calendar, current strategy | Priorities and capacity for the week |
| pv-material-sweep | Tuesday and Thursday | 08:30–08:50 | 20 min | Approved project notes, public GitHub activity, published blog posts | Dated evidence ledger |
| pv-audience-research | Tuesday | 09:00–09:20 | 20 min | Public discussions and target-audience questions | Sourced topic candidates |
| pv-draft-queue | Tuesday and Thursday | 10:00–10:45 | 45 min | Approved evidence and topic backlog | Platform-specific draft revisions |
| pv-community-review | Wednesday and Friday | 15:00–15:20 | 20 min | Public, relevant conversations | Reply suggestions for human review |
| pv-weekly-performance-review | Friday | 16:00–16:30 | 30 min | Authorized published-post and channel metrics | Weekly report and proposed experiments |

## Monthly schedule

| Routine ID | Cadence | Local window | Budget | Output |
|---|---|---:|---:|---|
| pv-identity-and-voice-review | First Monday of month | 09:30–10:00 | 30 min | Proposed positioning, pillar, and voice-guide changes |

## Dependency and skip rules

1. Material sweep precedes topic ranking and drafting.
2. Drafting requires source references and an active voice profile.
3. Editor/fact-checker review precedes any approval request.
4. Community research produces drafts only; it never sends replies.
5. Weekly performance review runs only when metric provenance and reporting windows are available.
6. Monthly voice changes are proposals. User corrections and approved changes are versioned; the agent cannot silently rewrite policy.
7. Profile audit and live analytics remain blocked until the user authorizes the account scope and data source.

## Pause and recovery

- A user pause suppresses all scheduled runs immediately.
- On provider/API failure, record the failed routine, timestamp, retryability, and affected source. Do not switch to an unapproved browser or account.
- Retry read-only jobs at most once in the same window. Escalate repeated failures to the weekly report.
- Never compensate for a missed routine by increasing publishing or engagement volume.
