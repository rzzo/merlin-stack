---
name: sprite-stacking
description: Use when you want pixel art objects (vehicles, buildings, props) that look 3D and can rotate in a 2D top-down or three-quarter game without 3D models, by stacking flat 2D slices.
---

# Sprite stacking

Doc: https://github.com/rzzo/merlin-stack/blob/master/docs/game-dev/pixel-art/sprite-stacking.md

Objects that look 3D are flat 2D pixel slices stacked on top of each other with small vertical offsets. Rotating the stack sells the illusion.

## Steps

1. **Draw the object as horizontal cross-sections** (slices), bottom to top, all the same canvas size.
2. **Stack the slices** with a small vertical offset between each.
3. **Rotate the whole stack together.** The offsets make it read as a solid object.

note: steps 4 to 6 are the usual implementation; the source shows only the concept.

4. Each frame, draw slice `i` at `(x, y - i * spacing)`, rotated by the same angle around its own centre, bottom slice first.
5. Use about 1 screen pixel of spacing per slice at the art's 1:1 scale for a solid look; larger gaps show the layers.
6. Sort stacks by their base y, and snap positions to whole pixels before the whole-number scene upscale (see `pixel-art-basics`).

## Gotchas

- note: the illusion holds only for one fixed view pitch (top-down or three-quarter). A different pitch needs new slices.
- note: cost grows with slices times objects; draw all slices from one texture strip.
