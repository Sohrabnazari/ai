# Task ledger follow-up plan

Goal: close the gaps left after PR #224 that can be closed from this repository, and say plainly what cannot.

## Gaps and decisions

| Gap | Can this repo fix it? | Decision |
|---|---|---|
| Pane tests are not in CI | Yes | Add a Node step to `validate.yml` (Node 24 strips TypeScript types without a flag) |
| Plugin validator warns about a missing icon | Yes | Generate a small square PNG and reference it in `plugin.json`; the validator asks for 512 to 2048 px |
| Validator warns about the `.ts` import extension | Not safely | Keep `./view.ts`. Both `./view` and `./view.js` pass the validator, but only `./view.ts` is proven at runtime by the stack-viewer mod this was modeled on |
| Pane never opened in a live session | No, needs an interactive Claude Code window | Document the manual check; do not claim it works |
| Board is not live | No, the artifact page cannot read a local file | Keep the export recipe; refresh the board once after the merge |
| Hook fields are from docs, not a capture | Partly | Add a recorder mode to the hook (`--capture FILE`, off by default) so one live session can produce the real payloads without storing prompts |

## Steps

1. Add the Node test step to CI.
2. Add the icon and reference it in the manifest.
3. Add `hook --capture FILE`: appends the payload's key names and the event name only (no values) to FILE, so a live run proves which fields arrive. Test that values are never written.
4. Document the live check in `docs/task-ledger.md`: install, run one subagent, read the capture file, open `/ledger`.
5. Run every check, push, then merge #224 (the workflow edit needs the browser merge).
6. Refresh the board from the synced ledger and open it.

## Done when

All checks pass, #224 is merged, the board shows the post-merge state, and the doc lists what is still unverified.
