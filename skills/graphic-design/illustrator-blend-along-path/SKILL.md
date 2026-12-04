---
name: illustrator-blend-along-path
description: Use when blending colored shapes along a custom curve in Adobe Illustrator (a gradient tube or similar), so the blend follows a drawn spine and stays editable.
---

# Blend shapes along a custom path in Illustrator

Doc: https://github.com/rzzo/merlin-stack/blob/master/docs/graphic-design/illustrator/illustrator-blend-along-path.md

Blend colored circles, replace the default spine with a drawn curve, and set a fixed step count.

## Steps

1. Make several colored circles.
2. **Blend tool (W)**: click each shape’s centre in order.
3. Optional: **Object > Blend > Reverse Spine**.
4. Draw a curve with the Pen or Pencil tool.
5. Select the blend and the curve; **Object > Blend > Replace Spine**.
6. **Object > Blend > Blend Options**: **Spacing: Specified Steps**, **59**.
7. Use **Direct Selection (A)** on the key shapes to change size or color; the blend updates live.

## Gotchas

- Click the centres, in order, when creating the blend.
- Edit the original key shapes, not the generated steps.
