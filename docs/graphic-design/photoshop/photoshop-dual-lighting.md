# Dual lighting on a face in Photoshop

- **Source:** [Instagram post](https://www.instagram.com/kubpixel/reel/C7kcLtNIZ8l/)
- **Author:** PixelKub (@kubpixel)
- **Posted:** 2024-05-29
- **Date added:** 2026-12-04

## Summary

A split-color lighting look is built by hiding the red channel on a duplicate layer, masking a vertical half of the face, and feathering a black-to-white gradient. Painting a gradient directly on a mask is the method the video rejects.

## Technique

The rejected approach: painting a gradient directly on a mask.

1. Duplicate the image layer (**Layer 0 copy** in the video).
2. Right-click the copy > **Blending Options** > **Advanced Blending** > **Channels**: **untick R**, keep **G** and **B**.
3. **Lasso (L)**: a rough selection down the vertical centre of the face.
4. **Add layer mask**.
5. **Gradient tool**, **black to white**, dragged horizontally across the centre, inside the mask.
6. Mask **Properties**: **Feather 142.6 px**.
7. **Adjustments > Exposure**: **Exposure +0.94**, **Offset 0.0000**, **Gamma 0.90**.

## Settings

| Item | Value |
|---|---|
| Advanced Blending Channels | R off, G and B on |
| Mask Feather | **142.6 px** |
| Exposure | **+0.94** |
| Offset | **0.0000** |
| Gamma | **0.90** |

## Gotchas

- Do not paint the gradient as a standalone mask fill; put it on the masked duplicate after the red channel is turned off.
- The Feather value (142.6 px) is what the video used on that image; scale it if the resolution is very different.
- note: an Exposure adjustment on top of the stack will affect the whole image unless it is clipped to the duplicate.

## Related

- [Grass-edge letter in Photoshop](photoshop-grass-edge-text.md)
- Skill: `photoshop-dual-lighting`
