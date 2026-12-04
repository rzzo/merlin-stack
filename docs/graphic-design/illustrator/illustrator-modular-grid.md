# A modular poster grid in Illustrator

- **Source:** [Instagram post](https://www.instagram.com/_themarsman/reel/DVGvobbCHDs/)
- **Author:** Farshad Hamidi (@_themarsman)
- **Posted:** 2026-02-23
- **Date added:** 2026-12-04

## Summary

A quick modular grid for a poster: inset a margin with Offset Path, split into four columns, split those into five rows, then convert the result to guides. The video ends on a magazine-style “PUNCH” layout on that grid.

## Technique

1. Draw a rectangle covering the artboard.
2. **Object > Path > Offset Path**: **Offset −30 px**, **Joins Miter** (limit **4**) to make the margin.
3. **Object > Path > Split Into Grid**: **Rows Number 1**; **Columns Number 4**, **Gutter 20 px**.
4. A horizontal line is drawn across the columns. note: its purpose is unclear in the video; it may be unnecessary for the grid itself.
5. Select all, **Split Into Grid** again: **Rows Number 5**, **Gutter 20 px**; **Columns 1**.
6. **View > Guides > Make Guides** (**Cmd/Ctrl+5**).

## Settings

| Step | Values |
|---|---|
| Offset Path (margin) | **−30 px**, Joins **Miter**, limit **4** |
| First Split Into Grid | 1 row, **4** columns, Gutter **20 px** |
| Second Split Into Grid | **5** rows, Gutter **20 px**, 1 column |

## Gotchas

- The first split is columns only (1 row, 4 columns); the second split is rows only (5 rows, 1 column). Doing both in one step would not keep the 20 px column gutters already made.
- Make Guides consumes the paths; keep a copy if you still need the rectangles.

## Related

- [Illustrator shortcuts (2026)](illustrator-shortcuts.md)
- [Liquid Bridge (morphing) effect in Illustrator](illustrator-liquid-bridge.md)
