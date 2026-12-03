# Sprite stacking: flat pixel slices that look 3D

- **Source:** [Instagram post](https://www.instagram.com/nazim.builds/reel/Df-gXLZBDx1/)
- **Source:** [@nazim.builds](https://www.instagram.com/nazim.builds/)
- **Author:** Nazim Rahman (@nazim.builds)
- **Posted:** 2026-11-20
- **Source 2:** [Instagram post](https://www.instagram.com/patch_gg/reel/DgOE-fJJ6Bp/) by [@patch_gg](https://www.instagram.com/patch_gg/): "Moon Stack" by @rehan, playable at [patch.gg/rehan/moon-stack](https://patch.gg/rehan/moon-stack)
- **Date added:** 2026-12-03 (source 2 added 2026-12-03)

## Summary

Objects that look like 3D models are flat 2D pixel slices stacked on top of each other with small vertical offsets.
Rotating the stack sells the 3D illusion. The author built 27 of them (mech, torii gate, hot air balloon, submarine, tank, castle, windmill, haunted house).

## Technique (from the video)

1. Draw the object as a set of horizontal 2D cross-sections (slices), bottom to top.
2. Stack the slices with a small vertical offset between each.
3. Rotate the whole stack together. The offsets make it read as a solid 3D object.

The video and caption show the concept and results only, with no code; the demos are shared by DM.

## Details from the Moon Stack explainer (@patch_gg)

The second source spells out the specifics, with no code or numbers beyond these:

- Cut the model into thin horizontal slices "like a loaf of bread". Each slice is a flat drawing seen from above.
- Draw the slices bottom to top, **each one 1 pixel higher than the last**. Larger gaps show every layer; 1 px reads as solid.
- To turn the object, **rotate every slice by the same angle**.
- A whole scene works the same way: the lander, the astronaut, the flag and the rover are all stacks. The ground plane turns with them, so the scene can face any angle.
- The video also shows (but doesn't narrate) these details:
  - objects are depth-sorted on the ground plane, so the rover passes behind the lander
  - each object casts a flat dark drop shadow that turns with the scene
  - shading is baked into the slice pixels, with no dynamic lighting
  - the palette is limited

## Implementation notes

note: unless it's marked as from the Moon Stack explainer above, none of this comes from the sources; it's the usual way to build the effect.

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
