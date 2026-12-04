# An HSL color scheme for a website or app

- **Source:** [Instagram post](https://www.instagram.com/cocreate.careers/p/CE1GYDYBRqT/)
- **Author:** @hemisphereco (posted by [@cocreate.careers](https://www.instagram.com/cocreate.careers/))
- **Posted:** 2020-09-07
- **Date added:** 2026-12-04

## Summary

Start with one color in HSL, walk lightness in steps of 10, then pick a secondary hue by adding one of a fixed set of offsets. Use the two ramps to choose primary and secondary variants, then background, surface, and error.

## Technique

The worked example starts with green **#0BF96A**.

1. **Begin with a color of your choice.** The example is **#0BF96A**.
2. **Change the fill color to HSL** (Hue, Saturation, Lightness). Color pickers often default to Hex (for example #6FFBA7). The starting green is **HSL 144 / 95 / 51**.
3. **Make variations of the L value.** Create L values with differences of 10, on a scale of 0 to 100. In the example: **{1, 11, 21, 31, 41, 51, 61, 71, 81, 91}**. 51 is the original.
4. **Replace the L values** of your color with those steps, holding H and S constant (**144** and **95** in the example). That builds a 10-step ramp.
5. **Select a secondary color** by adding any one of **{30, 120, 150, 180, 210, 240, 330}** to the H value of the original color.
6. In the example they **added 120** and kept S and L: **H 144+120 = 264**, S **95**, L **51**. Repeat steps 3 and 4 to build a second swatch (a purple ramp).
7. **Select a primary and a secondary variant from the swatches.** (The slide spells “form.”) In the example, a darker green is marked as the primary variant and a mid green as “P”; a mid purple is “S” and a lighter purple is the secondary variant.
8. **Select colors for background, surface and error.** The slide shows a light grey background, white surface, and red error, with “Standard-White & Red” and the hint: “Off Whites are perfect for backgrounds.”

The last slide shows the complete scheme as seven circles: dark green, bright green, purple, light purple, grey, white, and red.

## Settings

| Item | Value |
|---|---|
| Starting hex (example) | **#0BF96A** |
| Starting HSL | **144 / 95 / 51** |
| L steps | **1, 11, 21, 31, 41, 51, 61, 71, 81, 91** |
| Allowed H offsets | **30, 120, 150, 180, 210, 240, 330** |
| Worked secondary | **+120** → **HSL 264 / 95 / 51** |
| Background hint | off-whites; example uses light grey, white surface, red error |

## Gotchas

- Switch the picker to HSL before walking L; hex-only pickers make the steps harder to keep even.
- Secondary hue is original H plus one offset from that list, not a freely chosen complement.
- “Standard white and red” for surface and error is a hint, not a measured pair.

## Related

- [Tips for picking a UI color palette](color-palette-tips.md)
- [Better gradients](ui-gradients.md)
- Skill: `hsl-color-scheme`
