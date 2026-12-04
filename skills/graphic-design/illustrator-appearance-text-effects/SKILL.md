---
name: illustrator-appearance-text-effects
description: Use when adding a gradient, a stepped extrusion, or an ellipse badge to live type in Adobe Illustrator, and the text must stay editable (no Create Outlines).
---

# Editable text effects in the Illustrator Appearance panel

Doc: https://github.com/rzzo/merlin-stack/blob/master/docs/graphic-design/illustrator/illustrator-appearance-text-effects.md

Build fills, strokes, offsets, a Transform extrusion, or a Convert-to-Shape ellipse in the Appearance panel. Leave the type as live text.

## Steps

Set the character fill to **None**, then open **Window > Appearance**.

### Gradient and stepped extrusion

1. **Add New Fill** and set it to a gradient.
2. **Add New Stroke**, a color, **6 pt**.
3. **Add New Fill**, a solid color, and drag it to the **bottom** of the stack.
4. On that bottom fill: **Effect > Path > Offset Path**, **2 px, Joins Round**.
5. On the same fill: **Effect > Distort & Transform > Transform**, **Move Vertical 1 px**, **Copies 60**.

### Ellipse badge

1. **Add New Fill** (a color).
2. **Add New Stroke**, a color, **25 pt**.
3. Select the stroke row; **Effect > Convert to Shape > Ellipse**: **Relative**, **Extra Width 20 px**, **Extra Height 20 px**. The ellipse resizes with the text and font.
4. If the text is not centred, add a **Transform** effect to the fill to nudge it vertically. A **Drop Shadow** on the stroke and fill is optional, for depth.

## Gotchas

- Do not outline the type.
- The extrusion fill must sit at the bottom of the Appearance stack.
