---
name: billboard-card-trees
description: Use when making stylized, round-looking trees or bushes for a 3D game without sculpting: leaf clumps as camera-facing billboard cards, an inner blob to block see-through, a bottom-to-top gradient, and ground details.
---

# Billboard card trees

Doc: https://github.com/rzzo/merlin-stack/blob/master/docs/game-dev/3d-art/billboard-card-trees.md

## Steps

1. Build the trunk and branches, then place **flat leaf cards** where the clumps go (the source generates trees procedurally).
2. **Billboard each card** so it always faces the camera. The canopy then looks round from any angle.
3. **Add a solid inner shape** inside the canopy so you can't see through gaps between cards.
4. **Shade with a vertical gradient:** dark at the bottom, bright on top.
5. **Dress the base:** fallen leaves and a shadow on the ground.

## Gotchas

- Skipping the inner blob makes the canopy look like loose paper.
- note: do the billboarding in the vertex shader, rotating each card around its own pivot, so dense forests stay cheap.
- note: drive the gradient by height within each tree (object or per-tree space) so every tree is dark at its own base.
