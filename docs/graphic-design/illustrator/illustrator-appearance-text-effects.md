# Editable text effects in the Illustrator Appearance panel

- **Source:** [Instagram post](https://www.instagram.com/adam_theillustrator/reel/DA02tRmxggu/) by [Adam, The Illustrator (@adam_theillustrator)](https://www.instagram.com/adam_theillustrator/)
- **Author:** Adam, The Illustrator (@adam_theillustrator)
- **Posted:** 2024-10-07
- **Source 2:** [Instagram post](https://www.instagram.com/heyadamdesign/reel/DAiVLhig1Uc/) by [A J Wright (@heyadamdesign)](https://www.instagram.com/heyadamdesign/), an editable ellipse badge around type
- **Date added:** 2026-12-04

## Summary

Keep type as live text. Turn off the character fill, then build fills, strokes, offsets, a stepped extrusion, or an ellipse badge in the Appearance panel so the font and wording stay editable.

## Technique

### Gradient fill and stepped extrusion (@adam_theillustrator)

The old approach — outlining the text, then adding a gradient — is rejected because the type is no longer editable.

1. Type the word.
2. Set its fill to **None**.
3. Open **Window > Appearance**.
4. **Add New Fill**, and set it to a gradient.
5. **Add New Stroke**, choose a color, **6 pt**.
6. **Add New Fill** again, a solid color (red in the video). Drag this fill to the **bottom** of the Appearance stack.
7. On that bottom fill: **Effect > Path > Offset Path**, **2 px, Joins Round**.
8. On the same fill: **Effect > Distort & Transform > Transform**, **Move Vertical 1 px**, **Copies 60**. That builds a stepped 3D extrusion.

The text stays editable (in the video it is retyped as “HOLY”).

### Ellipse badge around type (@heyadamdesign)

1. Type the text; set its fill to **None**.
2. Appearance: **Add New Fill** (a color).
3. **Add New Stroke**, a color, heavy weight (**25 pt** in the video).
4. Select the stroke row; **Effect > Convert to Shape > Ellipse**: **Relative**, **Extra Width 20 px**, **Extra Height 20 px**.

The ellipse resizes with the text and font.

From the caption:

- If the text is not centred in the box, add a **Transform** effect to the fill to nudge it vertically.
- Add a **Drop Shadow** to the stroke and fill for depth (aesthetic only).

## Settings

| Effect | Values |
|---|---|
| Gradient/extrusion stroke | 6 pt |
| Bottom fill Offset Path | 2 px, Joins Round |
| Transform extrusion | Move Vertical 1 px, Copies 60 |
| Badge stroke | 25 pt |
| Convert to Shape > Ellipse | Relative, Extra Width 20 px, Extra Height 20 px |

## Gotchas

- Character fill must be **None**, or the default fill will fight the Appearance fills.
- The solid extrusion fill has to sit at the **bottom** of the Appearance stack, under the gradient fill and stroke.
- Do not outline (create outlines) the type, or you lose editability.

## Related

- [Liquid Bridge (morphing) effect in Illustrator](illustrator-liquid-bridge.md)
- [Circular text logos with Shape Builder](illustrator-shape-builder-circle-logo.md)
- Skill: `illustrator-appearance-text-effects`
