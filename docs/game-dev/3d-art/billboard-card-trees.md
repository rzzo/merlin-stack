# Stylized trees from billboard leaf cards

- **Source:** [Instagram post](https://www.instagram.com/daddudev/reel/DegifnjthAL/)
- **Source:** [@daddudev](https://www.instagram.com/daddudev/)
- **Author:** Daddu Dev (@daddudev)
- **Posted:** 2026-10-15
- **Date added:** 2026-12-03

## Summary

Every clump of leaves is a flat card that turns to face the camera, so the tree reads as round from every side.
A solid blob inside, a vertical gradient, and ground details finish the look, with no 3D modelling skill needed.

## Technique (from the video)

1. **Make each leaf clump a flat card** ("paper").
2. **Billboard every card** so it turns to face the camera. From the side the tree still looks round.
3. **Put a solid shape inside** the canopy so you can't see straight through the cards.
4. **Shade with a vertical gradient:** dark at the bottom, bright on top.
5. **Add ground details** at the base (fallen leaves, a shadow). The video calls this "the last trick nobody notices".

The caption says the trees are procedurally generated and rely on shaders. The video shows no engine or code, and the narration is cut off at the end.

## Gotchas

- Without the inner blob, billboarded cards show the background through gaps.
- note: billboard in the vertex shader (per card, around its own centre) rather than rotating nodes on the CPU, so thousands of cards stay cheap.
- note: compute the gradient in object space (height within the tree), not world space, so every tree is dark at its own base.

## Related

- [Low-poly rocks in Blender](blender-low-poly-rocks.md)
- [Three stylized optimisation tricks](../optimization/stylized-optimization-tricks.md) (2D art on simple 3D shapes)
- Skill: `billboard-card-trees`
