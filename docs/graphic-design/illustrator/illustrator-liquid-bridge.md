# Liquid Bridge (morphing) effect in Illustrator

- **Source:** [Instagram post](https://www.instagram.com/barnardco/reel/DFesPBvgVYH/) by [James Barnard (@barnardco)](https://www.instagram.com/barnardco/)
- **Author:** James Barnard (@barnardco)
- **Posted:** 2025-01-31
- **Source 2:** [Instagram post](https://www.instagram.com/hazem.malkawi1/reel/C291jLoIkEm/) by [Hazem Malkawi (@hazem.malkawi1)](https://www.instagram.com/hazem.malkawi1/), titled as a Morphing Effect
- **Date added:** 2026-12-04

## Summary

Two overlapping circles in a compound path get a positive Offset Path, then a second negative Offset Path (Apply New Effect). The overlap becomes a live “liquid” bridge that updates as you move or scale the circles.

## Technique

1. Draw two overlapping circles (Ellipse tool).
2. Select both and **Cmd/Ctrl+8** (Object > Compound Path > Make). A group is not enough: the effects need to act on the combined shape.
3. Open **Window > Appearance**.
4. **Effect > Path > Offset Path**. Barnard uses **Offset 40 px, Joins Round**. Malkawi uses **Offset 40 px, Joins Round**, with the miter limit shown as **4**.
5. Add a second Offset Path. When Illustrator warns, click **Apply New Effect** (do not replace the first). Barnard uses **Offset −30 px, Joins Round**. Malkawi uses **Offset −40 px, Joins Round**.
6. Edit live with **Direct Selection (A)**: **Option/Alt-click** a circle’s path to select that whole circle, then move it, or scale it with **Free Transform (E)**. **Option/Alt-drag** to duplicate a shape inside the compound path. The bridge updates as you edit.
7. Tune thickness by editing the two Offset Path values in the Appearance panel.

## Settings

| Source | First offset | Second offset (Apply New Effect) |
|---|---|---|
| @barnardco | 40 px, Joins Round | −30 px, Joins Round |
| @hazem.malkawi1 | 40 px, Joins Round (miter 4 shown) | −40 px, Joins Round |

## Gotchas

- Use a **compound path**, not a group, or the offsets will not treat the shapes as one outline.
- The second Offset Path must be a **new** effect (Apply New Effect). Replacing the first one will not build the bridge.
- The two sources use different negative offsets (−30 px vs −40 px); start with either and adjust in Appearance.

## Related

- [Editable text effects in the Illustrator Appearance panel](illustrator-appearance-text-effects.md)
- [A modular poster grid in Illustrator](illustrator-modular-grid.md)
- Skill: `illustrator-liquid-bridge`
