---
name: blender-low-poly-rocks
description: Use when modelling low-poly rocks, boulders or stones in Blender quickly from a cube with knife cut-through, face merging, vertex bevels and auto-merge.
---

# Low-poly rocks in Blender

Doc: https://github.com/rzzo/merlin-stack/blob/master/docs/game-dev/3d-art/blender-low-poly-rocks.md

## Steps (edit mode)

1. Add a **cube**.
2. **K** (knife), then **C** (cut through). Make a rough cut across a corner or side.
3. Select the cut region's faces: by hand, or select the cut line and use **Select > Select Loops > Loop Inner-Region**.
4. **F** to fill them as one face.
5. Repeat from different angles until the silhouette reads as a rock.
6. Optional: select a vertex and press **Ctrl + Shift + B** to bevel it.
7. Optional: enable **Auto Merge Vertices**, then **G G** to slide a vertex onto another and merge it.
8. Select all and press **Ctrl + T** to triangulate.

## Gotchas

- Cut through (C) must be on, or the knife skips hidden faces.
- Auto Merge Vertices must be on for the G G slide to merge.
- Vary the cut angles per rock so a set doesn't look like copies.
