# Design system pack

Contracts and evidence templates for UI and web design delivery. Extends the `frontend` pack. The `web-design` action tag installs it.

| File | Purpose |
| --- | --- |
| `design-tokens.md` | Token naming, tiers, and a token file contract |
| `accessibility-audit.md` | WCAG 2.2 AA audit checklist |
| `responsive-audit.md` | Breakpoint and viewport audit checklist |
| `visual-regression.md` | Visual regression evidence procedure |
| `design-handoff-contract.md` | What design hands to engineering, and what engineering confirms back |
| `templates/design-tokens.template.json` | Starter token file |
| `templates/design-evidence.template.md` | Evidence block to attach to a ticket or PR |

The pack ships no tool dependencies. Use the project's own test runner, Storybook, or Playwright for captures.
