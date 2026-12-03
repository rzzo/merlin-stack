# Pixel art scaling: 3 mistakes, 1 fix

- **Source:** [Instagram post](https://www.instagram.com/ludo.ai/reel/DexAyTcAGNy/)
- **Source:** [@ludo.ai](https://www.instagram.com/ludo.ai/)
- **Author:** Ludo AI (@ludo.ai)
- **Posted:** 2026-10-21
- **Date added:** 2026-12-03

## Summary

Fractional scale factors, smooth filtering and mixed pixel sizes all break pixel art.
The fix: bring every asset to 1:1, build the scene at 1:1, then scale the whole scene by one whole number with nearest filtering.

## The three mistakes

1. **Scale that is not a whole number** (150%, 175%; the video shows x1.13, x1.19, x1.50). Even with nearest neighbour, pixels stop being one size: at 150% some come out 1x1, some 2x1 or 1x2, some 2x2.
2. **Smooth (linear) filter.** Hard pixel edges blur.
3. **Two pixel sizes in one scene** (a 2x sprite next to a 1x one, e.g. Knight 1x and Slime 2x). The result is called mixels.

## The fix

1. Shrink every file to 1:1, so one art pixel is one image pixel. Count the block size and divide: a 768 px file with 6 px blocks is 128 px art.
2. Build the scene at 1:1.
3. Scale the whole scene by one whole number (x2, x3, x4).
4. Use the nearest filter (Point in Unity). On screen: `filter: nearest (point)`.

The assets in the video were generated in Ludo, but the post says the habit applies to any asset pack.

## Gotchas

- Nearest filtering alone doesn't fix a fractional scale. You need both a whole-number scale and nearest filtering.
- Scale the scene once, not sprites one by one, or sizes drift apart (mixels).
- note: in a browser canvas, `image-rendering: pixelated` does the nearest upscale (from the pixelfx README; see [pixelfx](pixelfx-code-pixel-effects.md)).

## Related

- [Code-made pixel art effects (pixelfx)](pixelfx-code-pixel-effects.md)
- [Pixel art dioramas in three.js](threejs-pixel-dioramas.md) (renders into a small buffer, then nearest-neighbour upscale)
- Skill: `pixel-art-basics`
