---
name: hsl-color-scheme
description: Use when building a website or app color scheme from one starting color, by walking HSL lightness in steps of 10 and picking a secondary hue from a fixed set of offsets.
---

# An HSL color scheme for a website or app

Doc: https://github.com/rzzo/merlin-stack/blob/master/docs/web-design/color/hsl-color-scheme.md

Start with one color in HSL, build a lightness ramp, then a second ramp from a shifted hue. Pick primary and secondary variants, then background, surface, and error.

## Steps

1. Choose a starting color. The source example is **#0BF96A**, which is **HSL 144 / 95 / 51**.
2. Switch the fill to **HSL** (not Hex).
3. Build L values in steps of 10 from 0–100. The example set is **{1, 11, 21, 31, 41, 51, 61, 71, 81, 91}**.
4. Hold H and S constant and replace L with each of those values to make a 10-step ramp.
5. Make a secondary hue by adding one of **{30, 120, 150, 180, 210, 240, 330}** to H. The example adds **120**, giving **HSL 264 / 95 / 51**, then repeats the L ramp.
6. From the two ramps, pick a primary variant and a secondary variant.
7. Pick background, surface, and error. Hint from the source: off-whites work well for backgrounds; the example uses light grey, white, and red.

## Gotchas

- Work in HSL so the L steps stay even.
- Choose the secondary hue from that offset list.
