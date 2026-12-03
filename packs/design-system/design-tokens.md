# Design tokens

## Tiers

1. **Primitive**: raw values (`color.blue.600`, `space.4`). Never used directly in components.
2. **Semantic**: purpose (`color.text.default`, `color.surface.raised`, `space.gap.md`). Components use these.
3. **Component**: optional, only when a component needs a value its semantics do not cover (`button.padding.x`).

## Rules

- One source file (`design-tokens.json`); CSS variables, Tailwind theme, and native values are generated from it, never edited by hand.
- Names describe purpose, not appearance: `color.text.danger`, not `color.text.red`.
- Every semantic color has a light and a dark value, or states that it is mode-independent.
- Text and interactive colors must meet the contrast ratios in `accessibility-audit.md`.
- No raw hex, pixel, or font values in component code. A literal is a defect unless a token is added.
- Changing a primitive value is a visual change: attach visual regression evidence.

## Required categories

color, typography (family, size, weight, line-height), space, radius, border, shadow, motion (duration, easing), z-index, breakpoint.

## Review

List added, changed, and removed tokens in the ticket. Removed tokens need a migration note.
