# Design handoff contract

Design source (Figma or equivalent) is a link, not a copy. The ticket carries what engineering needs.

## Design provides

- Link to the frames and the version or date reviewed.
- Tokens used, and any new or changed tokens (see `design-tokens.md`).
- States per component: default, hover, focus, active, disabled, error, empty, loading.
- Behaviour at each breakpoint, and which element grows, wraps, or hides.
- Accessibility notes: focus order, accessible names, reading order, motion.
- Content rules: min and max text lengths, truncation, localisation and RTL expectations.
- Assets with export formats and licences.

## Engineering confirms

- Every provided state is implemented, or listed as a deferred gap.
- No literal values bypass tokens.
- Accessibility and responsive audits are attached.
- Visual regression evidence compares the build to the design frames.
- Deviations from the design are listed with the reason and the approver.

## Done

Design owner signs off on the evidence, or deviations are recorded as accepted.
