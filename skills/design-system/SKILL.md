---
name: design-system
description: Deliver UI and web design work with design tokens, an accessibility audit, a responsive audit, visual regression evidence, and a design handoff contract. Use when building or changing a design system, theming, or any UI that must match a design.
---

# Design system

The source files live in `packs/design-system/` of `Sohrabnazari/ai`, installed under `.ai/vendor/packs/design-system/`. Work through the `frontend` pack ticket flow, and add this evidence to each UI ticket.

1. **Handoff**: confirm the design link, states, and breakpoints against `design-handoff-contract.md`. Ask when a state is missing; do not invent it.
2. **Tokens**: use semantic tokens only; add or change tokens per `design-tokens.md` and list them in the ticket.
3. **Build**: implement every listed state and breakpoint.
4. **Audit**: run `accessibility-audit.md` and `responsive-audit.md`. Mark each item pass, fail, or not applicable, and say which were checked manually.
5. **Visual regression**: follow `visual-regression.md`. Review every diff.
6. **Evidence**: fill `templates/design-evidence.template.md` and attach it to the pull request. Record deviations with an approver.

Never claim an audit passed without running it. Report items you could not check.
