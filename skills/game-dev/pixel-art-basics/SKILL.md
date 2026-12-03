---
name: pixel-art-basics
description: Use when making, importing, scaling, animating or rendering pixel art for a game (sprites, effects, scenes), or when pixel art looks blurry, uneven or mixed-resolution. Covers 1:1 sources, whole-number scaling, nearest filtering, limited palettes with dither instead of alpha fades, and whole-pixel snapping, and points to the focused pixel art skills.
---

# Pixel art basics

Rules that keep pixel art crisp and consistent, from several sources. Each rule links to the doc it comes from.

## 1. Scale correctly

Doc: https://github.com/rzzo/merlin-stack/blob/master/docs/game-dev/pixel-art/pixel-art-scaling.md

1. **Shrink every source file to 1:1**, so one art pixel is one image pixel. Count the block size and divide: a 768 px file with 6 px blocks is 128 px art.
2. **Build the scene at 1:1.**
3. **Scale the whole scene by one whole number** (x2, x3, x4). A fractional scale (150%, 175%) gives uneven pixels even with nearest filtering: some 1x1, some 2x1 or 1x2, some 2x2.
4. **Use the nearest filter** (Point in Unity). A smooth (linear) filter blurs the edges. In a browser canvas, scale up with `image-rendering: pixelated`.
5. **Never mix pixel sizes** (a 2x sprite next to a 1x one). Two pixel sizes in one scene are mixels.

## 2. Limited palettes and dither, not alpha

Docs: https://github.com/rzzo/merlin-stack/blob/master/docs/game-dev/pixel-art/pixelfx-code-pixel-effects.md and https://github.com/rzzo/merlin-stack/blob/master/docs/game-dev/pixel-art/threejs-pixel-dioramas.md

- Colour every pixel from a short palette. Effects can take a dark-to-bright ramp of hex colours, so recolouring is a palette swap, not a redraw.
- To fade something out, drop pixels away in a pattern (dither) instead of making them see-through.
- Put glow on a separate additive layer on top of the colour pixels.
- For a 3D scene rendered as pixel art: draw into a small buffer, then gamma, grade, a 64-entry palette snap, ordered dither, an ink contour, and a nearest-neighbour upscale, in that order.

## 3. Snap to whole pixels

- Every frame, snap each moving particle or sprite to a whole pixel.
- When bending a sprite (grass leaning, a sway), shift whole rows by whole pixels, rounded, so the art never blurs.
- Changes that are switches (a pixel becomes snow at stage 2) read as pixel art; smooth blends read as a filter.

## 4. Check by looking

Render the frames and look at them, fix the worst problem, render again. Motion bugs don't show in single frames, so also look at consecutive steps.

## Focused skills

- `pixel-particle-effects`: code-made pixel effects (snap, palette, dither fade, glow layer, render-look-refine loop).
- `sprite-stacking`: flat pixel slices stacked to look 3D.
- `top-down-tall-grass`: grass the player wades through (y-sort, wading cut, spring lean, trample).
- `pixel-art-seasonal-snow`: winter from the summer art, baked per-pixel snow stages and freezing water.

note: the three.js diorama approach has no separate skill; see the diorama doc above.
