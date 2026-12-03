# Visual regression evidence

1. Capture baselines from the base branch for each affected page or component state (default, hover, focus, error, empty, loading), at the viewports in `responsive-audit.md`, in light and dark modes.
2. Capture the same set on the change branch with identical fonts, data, and viewport.
3. Mask or freeze dynamic content (dates, animations, random data) before comparing.
4. Review every diff. Each one is either an intended change (explain it) or a defect (fix it).
5. Store images under the ticket's evidence folder and list them in the evidence template.

Update baselines only in the same change that intends the visual difference, never to silence a failure.
