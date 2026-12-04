---
name: illustrator-grain-texture
description: Use when adding a recolorable stippled grain texture to a shape in Adobe Illustrator with an opacity mask and the Grain effect.
---

# Grain texture on a shape in Illustrator

Doc: https://github.com/rzzo/merlin-stack/blob/master/docs/graphic-design/illustrator/illustrator-grain-texture.md

A front copy of the shape becomes an opacity mask. A black-to-white gradient in that mask gets a Stippled Grain effect; changing the object fill recolors the grain.

## Steps

1. Select the shape; **Edit > Copy**, **Edit > Paste in Front**.
2. Recolor the copy darker (the video uses **#323a75**).
3. **Transparency** panel > **Make Mask**. Select the mask thumbnail and **untick Clip**.
4. Draw a rectangle over the shape and fill it with a **black-to-white linear gradient**.
5. **Effect > Texture > Grain** (Photoshop Effects): **Intensity 91**, **Contrast 9**, **Grain Type Stippled**.
6. Click the object thumbnail to leave mask editing.
7. Change the fill to recolor the grain (the video uses **#955ca6**).

## Gotchas

- Leave **Clip** off on the mask.
- Apply Grain to the gradient inside the mask, not to the object fill.
