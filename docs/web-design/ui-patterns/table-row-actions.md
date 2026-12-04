# Fitting many actions into a table row

- **Source:** [Instagram post](https://www.instagram.com/ux_movement/reel/DggE2EKtjI0/)
- **Author:** Anthony (@ux_movement)
- **Posted:** 2026-12-03
- **Date added:** 2026-12-04

## Summary

Eight labeled, filled buttons in a data-table row crowd the other columns. Replace labels with familiar icons, keep at most three primary actions visible, put the rest in an overflow menu, and add tooltip labels so the icons stay readable.

## Technique

**Problem (as shown):** eight filled text buttons per row — View, Delete, Edit, Copy, Export, Share, Message, Archive. “Every label has to be read. Other columns get pushed out of view.”

**Fix 1 of 3 — Use icons over labels.** Icons take far less width, and should be familiar icons users already know. Eight icons are still overwhelming.

**Fix 2 of 3 — Use an overflow menu.** Three primary actions, five secondary actions. Icons for primary actions, a menu for secondary actions. In the video the primary icons are an eye (View), a trash can (Delete), and a pencil (Edit). The “…” menu holds text items: Copy, Export, Share, Message, Archive.

**Fix 3 of 3 — Use tooltip labels on icons.** “Remove the guesswork… Clear labels. No extra width.”

**Before and after (as shown):** eight filled buttons and a crowded column, versus three primary icons, five actions in a menu, and tooltip labels.

## Settings

- At most **3** primary icon actions in the row
- Remaining actions (5 in the example) go in an overflow menu
- Tooltip labels on the icons

## Gotchas

- Eight icons without a menu are still too many; the overflow step is required once you have more than three primaries.
- Use familiar icons; unfamiliar ones need the tooltips even more.

## Related

- [Button size and shadow](ui-button-design.md)
- [8 tips for designing lists](../layout/eight-point-grid-spacing.md)
- Skill: `table-row-actions`
