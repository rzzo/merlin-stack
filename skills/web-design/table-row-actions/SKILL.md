---
name: table-row-actions
description: Use when a data-table row has too many action buttons, and you need to keep actions visible without pushing other columns off-screen.
---

# Fitting many actions into a table row

Doc: https://github.com/rzzo/merlin-stack/blob/master/docs/web-design/ui-patterns/table-row-actions.md

Replace per-row text buttons with familiar icons, show at most three primary actions, put the rest in an overflow menu, and add tooltip labels.

## Steps

1. Replace filled text labels with **familiar icons**. Icons are narrower, but a long row of them is still overwhelming.
2. Keep at most **3 primary actions** as icons in the row. Put the rest in a **“…” overflow menu** as text items. In the source the primaries are View (eye), Delete (trash), and Edit (pencil); Copy, Export, Share, Message, and Archive go in the menu.
3. Add **tooltip labels** on the icons so the meaning is clear without taking extra column width.

## Gotchas

- More than three visible icon actions still crowds the row; use the overflow menu.
- Unfamiliar icons need tooltips even more than familiar ones.
