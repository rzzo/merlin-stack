---
name: photoshop-dual-lighting
description: Use when splitting a portrait into two lighting colors in Photoshop by hiding the red channel on a duplicate layer, then masking and feathering a black-to-white gradient.
---

# Dual lighting on a face in Photoshop

Doc: https://github.com/rzzo/merlin-stack/blob/master/docs/graphic-design/photoshop/photoshop-dual-lighting.md

A duplicate layer with the red channel off, a centre lasso mask, and a feathered black-to-white gradient creates a split-color lighting look. Do not paint the gradient directly as the only mask.

## Steps

1. Duplicate the image layer.
2. Right-click the copy > **Blending Options** > **Advanced Blending** > **Channels**: **untick R**, keep **G** and **B**.
3. **Lasso (L)**: a rough selection down the vertical centre of the face.
4. **Add layer mask**.
5. **Gradient tool**, **black to white**, dragged horizontally across the centre, inside the mask.
6. Mask **Properties**: **Feather 142.6 px** (scale this if the image resolution is very different).
7. **Adjustments > Exposure**: **Exposure +0.94**, **Offset 0.0000**, **Gamma 0.90**.

## Gotchas

- Hide R before masking; a painted-only gradient is the method the source rejects.
- note: clip the Exposure adjustment to the duplicate if you do not want it on the whole file.
