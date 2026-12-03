# Frustum vs occlusion culling in Unity

- **Source:** [Instagram post](https://www.instagram.com/anima_proxima/reel/DgFdvvmh2QE/)
- **Source:** [@anima_proxima](https://www.instagram.com/anima_proxima/)
- **Author:** Mari (@anima_proxima), solo dev of Fishing Factory
- **Posted:** 2026-11-23
- **Date added:** 2026-12-03

## Summary

Frustum culling skips what is outside the camera view and is automatic in Unity. Occlusion culling also skips what is hidden behind walls, but only after you bake it.
In a demo town of 1,370 objects, culling cuts the draw count from 1,370 to about 200-650 (frustum) and about 60 (occlusion, facing a wall).

## Technique

1. **No culling:** everything is drawn, even behind the camera (1,370 / 1,370).
2. **Frustum culling:** objects outside the camera view are not drawn. Automatic and always on in Unity. About 200-650 / 1,370 depending on where you look, but objects behind walls inside the view are still drawn.
3. **Occlusion culling:** objects hidden behind solid occluders are not drawn. About 60 / 1,370 facing the wall. It needs baked data: **Window → Rendering → Occlusion Culling → Bake**.

## Settings (as shown)

- **Camera:** Occlusion Culling [checked]. It is on by default but does nothing until you bake. Other camera values in the shot: Render Type Base, FOV Axis Vertical, FOV 60, Clipping Near 0.3 / Far 1000, Culling Mask Everything.
- **Occlusion window, Bake tab:** Smallest Occluder **2**, Smallest Hole **0.25**, Backface Threshold **100**, then **Bake**.

## Gotchas

- "This checkbox does nothing until you Bake."
- With the default Smallest Occluder (5 m), small houses hide almost nothing. Set it close to your smallest wall (2 m in the demo).
- Unity's dialog notes that the parameters depend on the scene's unit scale, so set the unit scale right before relying on defaults.
- note: only objects marked Occluder Static / Occludee Static take part in the bake; moving objects can be occludees, not occluders.

## Related

- [Three stylized optimisation tricks](stylized-optimization-tricks.md)
- Skill: `unity-occlusion-culling`
