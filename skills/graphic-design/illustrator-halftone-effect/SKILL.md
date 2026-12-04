---
name: illustrator-halftone-effect
description: Use when adding a dotted halftone edge to a shape or text in Adobe Illustrator with Radial Blur, Rasterize, and Color Halftone.
---

# Halftone edge effect in Illustrator

Doc: https://github.com/rzzo/merlin-stack/blob/master/docs/graphic-design/illustrator/illustrator-halftone-effect.md

Radial Blur, Rasterize, then Color Halftone, applied to a selected shape or text.

## Steps

1. Select the shape or text.
2. **Effect > Blur > Radial Blur**: **Amount 10**, **Method Spin**, **Quality Good**.
3. **Effect > Rasterize**: **RGB**, **High (300 ppi)**, **Background White**, **Anti-aliasing None**.
4. **Effect > Pixelate > Color Halftone**: **Max. Radius 15 px**, **Channels 1–4 all 100**.

## Gotchas

- Rasterize bakes a bitmap into the effect stack; keep a clean vector copy if you still need the outlines.
- Leave Anti-aliasing on **None**, or the dots will soften.
