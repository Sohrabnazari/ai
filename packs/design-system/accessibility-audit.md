# Accessibility audit (WCAG 2.2 AA)

Record pass, fail, or not-applicable per item with the page or component and evidence.

- Contrast: body text 4.5:1, large text and UI components 3:1, in light and dark modes.
- Keyboard: every interactive element reachable and operable; logical tab order; no keyboard trap.
- Focus: visible indicator on every focusable element; focus not hidden by sticky UI; focus moves into and returns from dialogs.
- Semantics: landmarks, one `h1`, ordered headings, native elements before ARIA, correct roles and names.
- Names: every control, icon button, and input has an accessible name; images have meaningful `alt` or empty `alt`.
- Forms: visible labels, errors tied to fields and announced, required state not conveyed by colour alone.
- Targets: pointer targets at least 24x24 CSS px; touch actions at least 44x44 where possible.
- Motion: respects `prefers-reduced-motion`; no content flashes more than three times per second.
- Zoom and reflow: usable at 200% zoom and 320 px width without horizontal scroll.
- Content: language set, link text meaningful out of context, no information conveyed by colour alone.

Automated scans (axe, Lighthouse) find part of this list. State which items were checked manually.
