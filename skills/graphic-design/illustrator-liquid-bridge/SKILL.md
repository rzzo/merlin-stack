---
name: illustrator-liquid-bridge
description: Use when making a live liquid or morphing bridge between overlapping shapes in Adobe Illustrator, with Offset Path on a compound path so the connection updates as you move or scale the shapes.
---

# Liquid Bridge (morphing) effect in Illustrator

Doc: https://github.com/rzzo/merlin-stack/blob/master/docs/graphic-design/illustrator/illustrator-liquid-bridge.md

Two overlapping circles in a compound path, plus a positive Offset Path and a second negative one, make a live “liquid” bridge.

## Steps

1. Draw two overlapping circles (Ellipse tool).
2. Select both and press **Cmd/Ctrl+8** (Make Compound Path). Do not group them; the effects need the combined outline.
3. Open **Window > Appearance**.
4. **Effect > Path > Offset Path**: **Offset 40 px, Joins Round**.
5. Add a second Offset Path and click **Apply New Effect** in the warning. Set **Offset −30 px, Joins Round** (one source uses **−40 px** instead; either works, then tune).
6. Edit with **Direct Selection (A)**. **Option/Alt-click** a circle’s path to select that whole circle; move it, or scale with **Free Transform (E)**. **Option/Alt-drag** to duplicate a shape inside the compound path. The bridge updates live.
7. Adjust both Offset Path values in the Appearance panel to change the thickness.

## Gotchas

- A group will not do; it has to be a compound path.
- The second offset must be a new effect, not a replacement of the first.
