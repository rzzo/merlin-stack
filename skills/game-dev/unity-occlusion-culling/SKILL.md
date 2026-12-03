---
name: unity-occlusion-culling
description: Use when a Unity scene draws too many objects (towns, interiors, dense levels) and you need to set up or debug occlusion culling on top of the automatic frustum culling: bake settings, the camera checkbox, and Smallest Occluder sizing.
---

# Unity occlusion culling

Doc: https://github.com/rzzo/merlin-stack/blob/master/docs/game-dev/optimization/unity-frustum-occlusion-culling.md

## Steps

1. Know what you already get: **frustum culling** (skip everything outside the camera view) is automatic and always on. Objects behind walls inside the view are still drawn.
2. note: mark static walls and buildings as Occluder Static, and the objects they hide as Occludee Static (not from the source).
3. Open **Window → Rendering → Occlusion Culling**, **Bake** tab.
4. Set **Smallest Occluder** close to your smallest wall (2 m in the source demo; the default 5 m makes small houses hide almost nothing). The demo also used **Smallest Hole 0.25** and **Backface Threshold 100**.
5. Press **Bake**.
6. Make sure the camera's **Occlusion Culling** checkbox is on (it is by default).
7. Measure: compare objects drawn with no culling, frustum only, and occlusion. In the source's 1,370-object town: 1,370 → about 200-650 → about 60 facing a wall.

## Gotchas

- The camera checkbox does nothing until you bake.
- Bake parameters depend on the scene's unit scale; set it correctly before using defaults.
- Rebake after moving static geometry.
