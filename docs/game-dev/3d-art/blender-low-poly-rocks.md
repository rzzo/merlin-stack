# Low-poly rocks in Blender

- **Source:** [Instagram post](https://www.instagram.com/renderhub3d/reel/DePjrYVgZT8/)
- **Source:** [@renderhub3d](https://www.instagram.com/renderhub3d/)
- **Author:** RenderHub (@renderhub3d); tutorial made for RenderHub by @pixlways
- **Posted:** 2026-10-08
- **Date added:** 2026-12-03

## Summary

Varied low-poly rocks from a cube: knife cut-through slices, merge each cut region into one face, bevel vertices, slide-merge vertices, then triangulate.
It's quick enough to make a whole set of rocks.

## Technique (Blender, edit mode)

1. Start with a **cube**.
2. Press **K** for the knife tool, then **C** to enable **cut through**, and make a rough cut across the rock.
3. Select the faces of the cut region: by hand, or select the cut line and use **Select > Select Loops > Loop Inner-Region**.
4. Press **F** to make them a single face.
5. Repeat from different angles to define the rock's shape.
6. Select a vertex and press **Ctrl + Shift + B** to bevel it.
7. With **Auto Merge Vertices** enabled, press **G twice** to slide vertices together and merge them instantly.
8. When happy, select everything and press **Ctrl + T** to triangulate.

## Gotchas

- The narration says "Ctrl-Shift-P", but the on-screen text shows **Ctrl + Shift + B** (Blender's vertex bevel). Use the on-screen keys.
- Without cut through (C), the knife only cuts the visible faces.
- Auto Merge must be on for the double-G slide to merge vertices.

## Related

- [Stylized trees from billboard leaf cards](billboard-card-trees.md)
- [Stylized VFX with a few Blender nodes](../vfx/blender-stylized-vfx-nodes.md)
- Skill: `blender-low-poly-rocks`
