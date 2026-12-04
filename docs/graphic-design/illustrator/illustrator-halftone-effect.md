# Halftone edge effect in Illustrator

- **Source:** [Instagram post](https://www.instagram.com/sami.a.creative/reel/C2msEKoMneR/)
- **Author:** Sami A creative (@sami.a.creative)
- **Posted:** 2024-01-27
- **Date added:** 2026-12-04

## Summary

A Radial Blur, a rasterize step, and Color Halftone turn a selected shape or text into a dotted halftone edge in Illustrator.

## Technique

1. Select the shape or text.
2. **Effect > Blur > Radial Blur**: **Amount 10**, **Method Spin**, **Quality Good**.
3. **Effect > Rasterize**: **Color Mode RGB**, **Resolution High (300 ppi)**, **Background White**, **Anti-aliasing None**.
4. **Effect > Pixelate > Color Halftone**: **Max. Radius 15 px**, **Channels 1–4 all 100**.

## Settings

| Step | Values |
|---|---|
| Radial Blur | Amount **10**, Method **Spin**, Quality **Good** |
| Rasterize | RGB, **High (300 ppi)**, Background **White**, Anti-aliasing **None** |
| Color Halftone | Max. Radius **15 px**, Channel 1–4 **100** |

## Gotchas

- The Rasterize step bakes a raster into the effect stack; keep a clean copy of the vector if you still need the original outlines.
- Anti-aliasing is **None** in the source; turning it on will soften the dots.

## Related

- [Grain texture on a shape in Illustrator](illustrator-grain-texture.md)
- Skill: `illustrator-halftone-effect`
