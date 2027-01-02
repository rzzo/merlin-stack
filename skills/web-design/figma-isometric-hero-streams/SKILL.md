---
name: figma-isometric-hero-streams
description: Use when making a colourful landing-page hero background or illustration in Figma with blurred colour blobs, noise, a faint isometric grid, and mirrored bundles of gradient curved lines ("streams") crossing behind a small isometric 3D icon.
---

# Isometric gradient hero streams in Figma

Build a hero background from a blurred, noisy colour field, an isometric grid, and two mirrored bundles of gradient curves, with an isometric icon at the crossing.

Credit: [@marcelkargul, hero illustration thread, 100% done in Figma](https://x.com/marcelkargul/status/2116933228481433739) (Kargul Studio).
Reference doc: https://github.com/rzzo/merlin-stack/blob/master/docs/web-design/css-effects/figma-isometric-hero-streams.md

## 1. Colour background

Draw shapes inside the hero frame in the desired colours. Set them to Plus Darker. Blur the shapes and apply a noise effect on the whole frame.
Example values: Layer blur uniform 220; Noise mono, noise size 1 × 1, density 80%, colour #FFFFFF 25%.

## 2. Isometric grid and first stream

1. Draw and multiply rectangles to build a grid; use an isometric tool to turn them to a 45° isometric angle.
2. Mask the grid to fade out its top and bottom (example mask: linear gradient 0% black 0%, 45% black 100%, 100% black 0%).
3. Draw a curved line with the Pen Tool, stroke 10 px.
4. Apply a linear gradient to the stroke and adjust the angle. Example stops: 4% #154940, 13% #31BA77, 30% #ECF9AA, 35% #F4E68C, 41% #C26465, 49% #C86B54, 67% #3565A4, 76% #287171.
5. Multiply the same line on the sides to create a stream; group them and mask to fade out the top and bottom.

## 3. Mirror the stream

Duplicate the whole stream group and flip it horizontally. Change the gradient colours in the second group. Center the streams so they cross in the middle.

## 4. Light, particles, icon

1. Draw ovals centered on the frame for lighting: opacity 10%, Overlay blend, plus a blur effect.
2. Draw small circles in different colours, apply the 45° isometric angle, and place them randomly.
3. Draw a rounded square with a linear gradient (example: #F4088A → #416DDB → #8DA830) and put the chosen icon in the middle.
4. Use a 3D vector plugin to apply an isometric effect with depth (example depth 10). Place it above the streams.

## Checks

- Grid and streams fade out at top and bottom rather than ending in hard lines.
- The two streams use different gradient colours and cross near the center, under the icon.
