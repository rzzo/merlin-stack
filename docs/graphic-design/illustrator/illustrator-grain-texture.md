# Grain texture on a shape in Illustrator

- **Source:** [Instagram post](https://www.instagram.com/ollies_doodles/reel/C2fL6d1NEeS/)
- **Author:** Ollie (@ollies_doodles)
- **Posted:** 2024-01-24
- **Date added:** 2026-12-04

## Summary

A front copy of a shape, used as an opacity mask with a stippled Grain effect on a black-to-white gradient, adds a recolorable grain texture without leaving Illustrator.

## Technique

1. Select the shape; **Edit > Copy**, **Edit > Paste in Front**.
2. Recolor the copy darker (**#323a75** in the video).
3. In the **Transparency** panel, **Make Mask**. Select the mask thumbnail and **untick Clip**.
4. Draw a rectangle covering the shape and fill it with a **black-to-white linear gradient**.
5. **Effect > Texture > Grain** (under Photoshop Effects): **Intensity 91**, **Contrast 9**, **Grain Type Stippled**.
6. Click the object thumbnail to leave mask editing.
7. Change the object’s fill to recolor the grain (**#955ca6** in the video).

## Settings

| Item | Value |
|---|---|
| Dark fill (under the mask) in the video | **#323a75** |
| Grain | Intensity **91**, Contrast **9**, Grain Type **Stippled** |
| Recolor fill in the video | **#955ca6** |
| Mask | **Clip** off |

## Gotchas

- Untick **Clip** on the opacity mask, or the grain will be cropped tightly instead of covering the shape.
- Apply Grain to the **gradient rectangle inside the mask**, not to the object fill you want to recolor.
- The two hex values are the colors used in the video, not a required palette.

## Related

- [Halftone edge effect in Illustrator](illustrator-halftone-effect.md)
- Skill: `illustrator-grain-texture`
