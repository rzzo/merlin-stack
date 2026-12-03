# Sprite stacking: flat pixel slices that look 3D

- **Source:** [Instagram post](https://www.instagram.com/nazim.builds/reel/Df-gXLZBDx1/)
- **Source:** [@nazim.builds](https://www.instagram.com/nazim.builds/)
- **Author:** Nazim Rahman (@nazim.builds)
- **Posted:** 2026-11-20
- **Date added:** 2026-12-03

## Summary

Objects that look like 3D models are flat 2D pixel slices stacked on top of each other with small vertical offsets.
Rotating the stack sells the 3D illusion. The author built 27 of them (mech, torii gate, hot air balloon, submarine, tank, castle, windmill, haunted house).

## Technique (from the video)

1. Draw the object as a set of horizontal 2D cross-sections (slices), bottom to top.
2. Stack the slices with a small vertical offset between each.
3. Rotate the whole stack together. The offsets make it read as a solid 3D object.

The video and caption show the concept and results only, with no code; the demos are shared by DM.

## Implementation notes

note: none of this is in the post; it is the usual way to build the effect.

- Keep the slices in one horizontal strip, all the same size, bottom slice first.
- Each frame, draw slice `i` at `(x, y - i * spacing)`, rotated by the same angle around its own centre, bottom slice first so higher slices cover lower ones.
- A `spacing` of 1 screen pixel per slice (at the art's 1:1 scale) reads as solid; larger gaps show the layers.
- Camera rotation is just a shared angle added to every stack, and depth sorting is by each stack's base y.
- Snap the drawn positions to whole pixels and scale the final scene by a whole number (see `pixel-art-basics`).

## Gotchas

- note: the illusion only holds for a fixed top-down or three-quarter view. Changing the pitch means redrawing slices.
- note: draw cost scales with slice count times object count; batch the slices from one texture.

## Related

- [Pixel art dioramas in three.js](threejs-pixel-dioramas.md)
- [Pixel art scaling: 3 mistakes, 1 fix](pixel-art-scaling.md)
- Skills: `sprite-stacking`, `pixel-art-basics`
