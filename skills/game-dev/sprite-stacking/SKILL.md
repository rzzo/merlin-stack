---
name: sprite-stacking
description: Use when you want pixel art objects (vehicles, buildings, props) that look 3D and can rotate in a 2D top-down or three-quarter game without 3D models, by stacking flat 2D slices.
---

# Sprite stacking

Doc: https://github.com/rzzo/merlin-stack/blob/master/docs/game-dev/pixel-art/sprite-stacking.md

Objects that look 3D are flat 2D pixel slices stacked on top of each other with small vertical offsets. Rotating the stack sells the illusion.

## Steps

1. **Slice the object like a loaf of bread.** Draw each horizontal slice as a flat top-down drawing, bottom to top, with shading baked into the pixels.
2. **Draw the slices bottom to top, each 1 pixel higher than the last.** At 1 px the stack reads as solid; bigger gaps show the layers.
3. **Turn the object by rotating every slice by the same angle.**
4. **Make the whole scene out of stacks** (props, characters, vehicles). Rotate the ground plane by the same angle so the scene can face any direction.
5. **Depth-sort the stacks on the ground plane** so objects pass behind each other correctly, and give each one a flat drop shadow that turns with the scene.

note: steps 6 and 7 are the usual implementation; the sources don't show code.

6. Each frame, draw slice `i` at `(x, y - i * spacing)` with `spacing = 1` at the art's 1:1 scale, rotated by the shared angle around its own centre, and sort the stacks by base screen y.
7. Snap positions to whole pixels before the whole-number scene upscale (see `pixel-art-basics`).

## Gotchas

- note: the illusion holds only for one fixed view pitch (top-down or three-quarter). A different pitch needs new slices.
- note: cost grows with slices times objects; draw all slices from one texture strip.
