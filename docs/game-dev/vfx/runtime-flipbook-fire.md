# Runtime render-target flipbook fire (Simon Trümpler)

- **Source:** [Instagram post](https://www.instagram.com/vfx_therapy/p/Df2oc8rElqf/)
- **Source:** [@vfx_therapy](https://www.instagram.com/vfx_therapy/)
- **Source:** [Original breakdown on ArtStation](https://artstation.com/artwork/2xyxzK)
- **Source:** [@simonschreibt](https://www.instagram.com/simonschreibt/)
- **Author:** Simon Trümpler (@simonschreibt, simonschreibt.de), original breakdown; shared by @vfx_therapy
- **Posted:** 2026-11-17 (repost)
- **Date added:** 2026-12-03

## Summary

"When you only have one circle to work with, you stop texturing the fire and start modeling it with particles instead": black "negative space" particles carve flame shapes, which are recorded into a render target at runtime and built into a looping flipbook.
Materials then play and colourise the grayscale flipbook, so one particle setup gives flames in any colour.

## Technique (from the breakdown text in the clips)

1. A particle system uses **black shapes as "negative space"** and is recorded into a render target.
2. At intervals, that render target is **copied into another render target** to build a flipbook.
3. The flipbook render target **fills during runtime**.
4. **Materials play the flipbook** and colourise its grayscale values (the clips show orange, blue and green flames from the same source).
5. **Looping:** the flipbook loops by fading IN the first frames and rendering more frames than needed ON TOP of the last ones, lowering their alpha more and more. (This text is partly cut off in the clip.)

## Settings visible

- Particle editor: Unreal's Cascade, with emitters including white, gray and black layers. Modules: Required, Spawn, Lifetime, Initial Size, Initial Velocity, Color Over Life, Size By Life, Point Attractor, Sphere, Acceleration, Drag, Kill Box, Cylinder. Module values aren't shown.
- The preview background is switched from black to gray (R/G/B 0.056128) to see the black negative-space particles.

## Gotchas

- The caption tags Unreal Engine 5, but the editor on screen is Cascade (UE4-era). The technique isn't engine-specific.
- Black negative-space particles are invisible on a black preview background; use gray while authoring.
- note: the original ArtStation breakdown couldn't be fetched (the site refuses automated requests). Details here come from the clips' on-screen text only.

## Related

- [Stylized VFX with a few Blender nodes](blender-stylized-vfx-nodes.md)
- [Three stylized optimisation tricks](../optimization/stylized-optimization-tricks.md) (storing time in a texture)
