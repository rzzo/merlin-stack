# 8-point grid spacing, and lists on that grid

- **Source:** [Instagram post](https://www.instagram.com/uibucket/p/B1L_rpjAVYu/) — “8 rules to grid spacing,” by [@zanderwhitehurst](https://www.instagram.com/zanderwhitehurst/) (posted by [@uibucket](https://www.instagram.com/uibucket/))
- **Author:** Zander Whitehurst (@zanderwhitehurst)
- **Posted:** 2019-08-15
- **Source 2:** [Instagram post](https://www.instagram.com/uibucket/p/BznbzEaFly_/) — “8 tips to designing lists,” also by @zanderwhitehurst (posted by @uibucket, 2019-07-07)
- **Date added:** 2026-12-04

## Summary

Space and size UI on an 8-point (8 px) grid: even column counts, 32 px gutters, a 4 pt baseline, 56/72 px keylines, and 8 pt padding and heights. Lists follow the same 8 px rule, with 16 px row padding and 8 px between a subheader and the first item.

## Technique

### 8 rules to grid spacing

1. **8 pt.** The 8-point grid is used across components and for vertical and horizontal alignment. The example is an 8 px × 8 px grid under a nav (“Ohm,” “Refer friends,” and an ENGAGE sidebar).
2. **Column count.** Use **12, 8 or 4** columns — keep the count even. “From a development perspective, these are calculated in percentage to allow content to adapt to any screen.”
3. **Gutter width.** Gutter width stays fixed; column width flexes. “Typically 30 px is the gutter width across libraries, but to stay with the 8 pt system I like to use 32 px. That is 16 px for each gutter!”
4. **Baseline.** Use a **4 pt baseline** for vertical alignment. “All text can align with this. When centered in a button or list, it doesn't need to rest on this baseline.”
5. **Keyline.** Establish keylines as an alternative to nesting columns. Two “Sessions” list examples use a left inset of **56 px** and **72 px**.
6. **Padding.** “Stick to 8 pt padding along with your grid.” On a “Today” screen: **24 px** between two icons, **40 px** from the icons down to the image, **24 px** from the right edge to an icon.
7. **Vertical.** Component heights, stacked, should follow the 8 pt system. On the same screen the right-edge stack is **24 px**, **72 px**, **72 px**, **200 px**.
8. **Increment.** “To create a card 16 increments wide multiply the number of increments by the increment. In this example the card is 384 px wide (24×16 px).” note: the slide says both “16 increments wide” and “24×16 px = 384 px”; both are transcribed as shown.

For 12-column layout widths, gutters, and breakpoint column counts from a different source, see [UI grid systems](ui-grid-systems.md).

### 8 tips to designing lists (same 8 px system)

1. **Consistent.** A list, horizontal or vertical, is a repeatable component with the same elements in each item. The values differ; the design must remain consistent.
2. **Logical.** Lists should maintain order (the example is ordered by most recent time of completion). “When designing lists keep a variable of order.”
3. **Actionable.** “The item itself can be a link, but the values should be ordered to make it easy for users to act. Spending count in the metadata is a great example.”
4. **Subheader.** “Lists without subheaders are abstract. Subheaders should align with left content, and copy should summarise the list. A right subheader can act as a counter.”
5. **Hover.** Hover states show that a row is actionable: change the background color or drop shadow, and use a pointer cursor.
6. **Overflow.** On mobile and tablet, explore row overflow: “Left and right are the go-to actions here” (a swipe revealing a check on the left and a panel on the right).
7. **Keylines.** “Every list should have keylines defining the spacing and alignment of each element. Follow the 8 px rule for keylines, and these should flow right down your list.”
8. **Padding.** “Padding wise follow the 8 px rule. List rows should have a **16 px** vertical and horizontal padding. Subheader has an **8 px** vertical padding to the item.”

## Settings

| Token | Value |
|---|---|
| Base grid | **8 px** (8 pt) |
| Columns | **12, 8 or 4** (even counts) |
| Gutter | **32 px** total (**16 px** each side), not the typical 30 px |
| Baseline | **4 pt** |
| Example keylines | **56 px**, **72 px** |
| Example padding | **24 / 40 / 24 px** |
| Example vertical stack | **24 / 72 / 72 / 200 px** |
| Example card width | **384 px** (written as 24×16 px) |
| List row padding | **16 px** vertical and horizontal |
| Subheader-to-item | **8 px** vertical |
| List keylines | **8 px** rule |

## Gotchas

- A 30 px gutter leaves the 8 pt grid; use 32 px.
- Text centred in a button or list item does not have to sit on the 4 pt baseline.
- The increment slide’s “16 increments” vs “24×16 px = 384 px” wording is inconsistent; 24 × 16 px is 384 px.

## Related

- [UI grid systems](ui-grid-systems.md)
- [13 steps toward a responsive website](responsive-website-tips.md)
- [Fitting many actions into a table row](../ui-patterns/table-row-actions.md)
- Skill: `eight-point-grid-spacing`
