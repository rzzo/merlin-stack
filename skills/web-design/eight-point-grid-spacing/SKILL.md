---
name: eight-point-grid-spacing
description: Use when spacing a UI or a list on an 8-point grid — gutters, keylines, padding, and stacked component heights that stay on 8 px increments.
---

# 8-point grid spacing, and lists on that grid

Doc: https://github.com/rzzo/merlin-stack/blob/master/docs/web-design/layout/eight-point-grid-spacing.md

Space and size on an **8 px** grid. Keep column counts even, gutters on 8, and list padding on 8.

## Grid

1. Use an **8 px** (8 pt) grid for components and for vertical and horizontal alignment.
2. Use **12, 8, or 4** columns (even counts). Column width can be percentage-based so it adapts; keep the count even.
3. Keep gutter width fixed. Use **32 px** gutters (**16 px** each side) to stay on the 8 pt grid, not the more common 30 px.
4. Align type to a **4 pt** baseline. Text centred in a button or list item does not have to rest on that baseline.
5. Use keylines (example insets **56 px** and **72 px**) instead of deeply nested columns when that is easier to scale.
6. Stick to **8 pt** padding. One source example uses **24 / 40 / 24 px**.
7. Stacked component heights should also land on 8 pt (one example stack: **24 / 72 / 72 / 200 px**).
8. Size specific components in 8 px increments (one example card is **384 px** wide, written as 24 × 16 px).

## Lists

Keep each row a consistent, repeatable component; keep a logical order; make rows actionable (the row can be a link; put a count or amount where it is easy to act on). Use subheaders, aligned left, with an optional right-hand counter. Show hover with a background or shadow change and a pointer cursor. On mobile, left and right swipe are the usual overflow actions.

Follow the **8 px** rule for list keylines. List rows get **16 px** vertical and horizontal padding. A subheader gets **8 px** vertical padding to the first item.

## Gotchas

- Prefer a 32 px gutter over 30 px so spacing stays on the 8 pt grid.
