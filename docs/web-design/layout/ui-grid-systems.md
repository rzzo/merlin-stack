# UI grid systems

- **Source:** [Instagram post](https://www.instagram.com/twineuidesign/p/B5hq31Mgi54/) — “How to master the design grid?” by [@uxgiotto](https://www.instagram.com/uxgiotto/) (posted by [@twineuidesign](https://www.instagram.com/twineuidesign/), 2019-12-01)
- **Source:** [Instagram post](https://www.instagram.com/twineuidesign/p/B1_fQMaA2uQ/) — “Grid systems For UI Designers,” Post Credit [@a99studio](https://www.instagram.com/a99studio/) / Agency99 (posted 2019-09-04)
- **Source:** [Instagram post](https://www.instagram.com/maven.logix/p/B5IjwFDgoeT/) — “Tips On Grids in Interface Design,” © Luboš Volkov ([@lubosvolkov](https://www.instagram.com/lubosvolkov/)); the caption notes a repost by @osmuidesign (posted by [@maven.logix](https://www.instagram.com/maven.logix/), 2019-11-21)
- **Date added:** 2026-12-04

## Summary

These three posts cover why UI grids exist, 12-column terminology, and a worked desktop/tablet/mobile example with column, gutter, and margin sizes. They are a layout reference; the 8-point spacing system is in [8-point grid spacing](eight-point-grid-spacing.md).

## Why use a grid

From @uxgiotto: grids give order to layout and make information easier to find; they bring consistency and structure across pages; they give a common baseline for designers working together.

From Agency99: a grid is “a structure of invisible lines and columns that hold elements of a design or a webpage together,” used as a structural foundation so the layout stays consistent across devices.

From Luboš Volkov: faster workflow (“pixel perfect layouts way faster”), easier team collaboration, and visual guidance for where to place elements. (The slide spells “fundations.”)

## 12-column grids

@uxgiotto: “The best number of columns for a perfect grid system is: **12**, because it's divisible by 2, 3, 4 and 6 and so it's more flexible.” Objects sit on the columns and avoid the gutters. Add a baseline so “font line-height must be a multiple of the baseline.” “Grid is not a cage, it should not limit your creativity.”

Agency99: 12 is “the most easily divisible among reasonable small numbers; it's possible to have 12, 6, 4, 3, 2 or 1 evenly spaced columns.” Breaking the grid is fine for visual interest, “but just make sure it doesn't break the visual hierarchy.”

Volkov: “Many popular design frameworks use grid system of 12 equal width columns. You can not be wrong with this grid.”

## Terminology and a numeric example (Luboš Volkov)

Labeled on the diagram: **Columns**, **Gutters**, **Side margins**. “Columns are blocks that make up the content width. Gutters are the space between the columns.”

| Token | Value |
|---|---|
| Content width | **1148 px** |
| Column | **60 px** |
| Gutter | **20 px** |
| Side margin | **105 px** |

### Responsive column counts (Volkov)

| Device | Width | Columns |
|---|---|---|
| Desktop | **1148 px** | **12** |
| Tablet | **768 px** | **8** |
| Mobile | **360 px** | **4** |

“Grids should be responsive just like the design. Common approach is to adjust amount of columns based of the screen size.”

## Placement and alignment (Volkov)

- Position elements on the grid, “without any unintentional overlaps.” Watch both vertical and horizontal position.
- “Elements inside one container do not need to be aligned to the actual grid. That applies only to main parent container.”
- Grids are there to help: if a system is not working, break it and try another. For simple projects you can align by eye. Test the grid on common screen sizes.

## Tools and further reading

Agency99 lists: Bulma, Bootstrap, Masonry.js, Foundation (ZURB), plus CSS Flexbox and CSS Grids.

Volkov’s “Valuable resources”:

- *Grid Systems in Graphic Design* — book, Josef Müller-Brockmann
- “Building Better Designs With Grids” — Smashing Magazine, Nick Babich
- “How to Work with Grids” — YouTube, UXClub.com
- “Grid System in Web Design” — YouTube, Kayung Caleb Lai

## Gotchas

- 12-column flexibility comes from even divisors (2, 3, 4, 6); odd column counts are less flexible in these write-ups.
- Parent containers align to the grid; items inside a container do not each have to hit a column edge.
- These widths (1148 / 768 / 360) are one worked example, not a universal breakpoint set. Compare [13 steps toward a responsive website](responsive-website-tips.md) (1600 / 768 / 320) and [8-point grid spacing](eight-point-grid-spacing.md) (32 px gutters).

## Related

- [8-point grid spacing, and lists on that grid](eight-point-grid-spacing.md)
- [13 steps toward a responsive website](responsive-website-tips.md)
- Skill: `eight-point-grid-spacing`
