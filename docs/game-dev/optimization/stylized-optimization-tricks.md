# Three stylized optimisation tricks (Unreal)

- **Source:** [Instagram post](https://www.instagram.com/beakman.studios/reel/DezJsUWuQqo/)
- **Source:** [@beakman.studios](https://www.instagram.com/beakman.studios/)
- **Author:** Beakman Studios (@beakman.studios), team of two making Barrow and Blade
- **Posted:** 2026-10-22
- **Date added:** 2026-12-03

## Summary

Three less common ways to cut rendering cost in Unreal that also push a stylized art direction: painted 2D art on simple 3D shapes, fake shadows from a flattened mesh, and ground effects stored as time in a texture.
They come on top of the usual occlusion culling, baked lighting and object pooling. The aim is to run on Steam Deck class hardware.

## Technique

1. **2D art in a 3D world.** Instead of complex 3D models, an artist illustrates the environment assets, which are projected onto simple boxes and cylinders. This drastically reduces the polycount and makes varied stylized environments quick to build.
2. **Build your own shadows.** Instead of Unreal's built-in shadow system, use a second, simplified mesh of the character with a material that flattens it onto the floor. It saves lighting calculation and gives punchy stylized shadows that match the art.
3. **Store time inside a texture.** Instead of spawning many decals or actors for a ground effect (e.g. a frost trail), store time and location in a texture and read it in a material to control how the effect appears and disappears. A separate data-driven grid detects when a character enters or leaves each area. This avoids tracking the lifetimes and overlaps of many ground effects, which gets expensive fast.

The video is conceptual: no code, nodes or values are shown.

## Gotchas

- These replace engine features (the shadow system, decals), so they need to fit the art style. The post presents them as both an optimisation and an art direction choice.
- note: flattened-mesh shadows only fall in one fixed direction onto flat ground; slopes and walls need extra handling.

## Related

- [Frustum vs occlusion culling in Unity](unity-frustum-occlusion-culling.md)
- [Stylized trees from billboard leaf cards](../3d-art/billboard-card-trees.md)
- [Runtime render-target flipbook fire](../vfx/runtime-flipbook-fire.md)
