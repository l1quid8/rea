# Clay: mock vs. real app, structural differences

Mock: `clay-mockup.html` + `shots/`. Real: the Vite build of `feat/clay-theme` (demo backend) under Clay,
captured in Electron at 1280×820 → `real-before/`. "Fix" says how it's built; everything is scoped to
`:root[data-deck-theme="clay"]` so Classic, Glass and Flat don't change.

| # | Area | Real app today | Mock | Fix |
|---|------|----------------|------|-----|
| 1 | Shell frame | Rail, pane and Details float as bordered rounded cards with an 8px gutter (`--deck-gap`) | Flush columns split by hairlines; no outer cards | CSS: `--deck-gap: 0`, rail/details square with one side border, single pane borderless |
| 2 | Canvas surface | Chat pane paints the darker rail color; canvas only shows in gutters | Chat sits on the lighter canvas; rail and title bar share the darker surface | CSS: pane = `--deck-bg`, title bar = rail panel |
| 3 | Focused pane | Classic mint border `#3d695c` on the focused pane | None | CSS (token leak) |
| 4 | Section switcher | Bordered pill group; selected = solid accent fill | Quiet text tabs; selected = neutral filled chip | CSS |
| 5 | Rail headers | `PROJECTS` / `RECENTS` uppercase, tracked | Sentence-case 12px muted | CSS |
| 6 | Project rows | Active project is a raised bordered tile | Plain row; only the selected thread is filled | CSS |
| 7 | Status color | Done dots, "Ready" flags, unread counts, links and plan mode are Classic cyan `#1ed7ee` via `--brand-cyan` | Success green for done; accent for links | CSS: remap `--brand-cyan`, links → accent |
| 8 | Status shape | All states are round dots, color only | Shape + color: diamond = waiting, square = failed, ring = idle | CSS on `.dot.<state>` |
| 9 | Reading column | Rows left-aligned in the pane; your message pinned to the far right of the pane | One centered 44rem column; your message right-aligned inside it | CSS |
| 10 | Sender | 36px identicon in a left gutter; reply indented 48px | 20px identicon inline before the name; reply flush with the column | CSS (identicon positioned over the speaker line) |
| 11 | Composer layout | One row: + · field · TL;DR · send | Two rows: field on top, tools row below (+ left; TL;DR, send right) | CSS: reuse the existing `.composer-box.stacked` layout always |
| 12 | Composer width | Full pane width, bot chips left-aligned | Same 44rem column as the transcript, chips under it | CSS |
| 13 | Empty thread | Uppercase accent eyebrow; examples as full-width stacked boxes; emblem tile | Sentence-case muted eyebrow; examples as wrapping pill chips | CSS |
| 14 | Welcome (no workspace) | Classic sans "One deck. Every perspective.", uppercase eyebrow, mono 01/02/03 | Not in mock; aligned to the empty-thread style | CSS: serif heading, sentence-case eyebrow |
| 15 | Right panel tabs | Pill tabs, selected filled | Text tabs, selected underlined | CSS |
| 16 | Right panel filters/groups | Unbordered chips; `IDLE 1` uppercase | Bordered pills; sentence-case groups | CSS |
| 17 | Title bar New | Quiet text button | Bordered secondary button | CSS |
| 18 | Apex orb | Mint glow halo | Not in mock | Leave (product feature), tint halo to accent |

Not built in this pass, by earlier decision or separate plan:
- Approval cards keep the shared amber safety block (mock's left-border card was never meant to ship).
- Serif/sans, sender style, high-contrast and reduced-motion toggles are not saved settings in v1.
- The Environment / Context / Connectors / Outputs session rail is its own plan.
- The mock's "3 steps" disclosure for tool steps: Apex's WorkSteps already behaves this way; only colors follow tokens.

Correction to an earlier claim: the composer (#11–12) and sender layout (#10) turned out to be CSS-only;
no TSX change is needed for this pass.
