---
name: photoshop-grass-edge-text
description: Use when growing a grassy edge around a letter or shape in Photoshop by stroking a work path with a jittered grass brush.
---

# Grass-edge letter in Photoshop

Doc: https://github.com/rzzo/merlin-stack/blob/master/docs/graphic-design/photoshop/photoshop-grass-edge-text.md

Load the letter as a selection, turn it into a work path, and stroke it with a grass brush that has high size and angle jitter.

## Steps

Setup: a text or shape layer, optionally with a grass texture clipped to it.

1. **Ctrl/Cmd-click** the text (or shape) layer thumbnail to load it as a selection.
2. **Brush (B)**, a grass brush.
3. **Brush Settings > Shape Dynamics**: **Size Jitter 92%**, **Angle Jitter 95%**.
4. **Scattering**: **Both Axes** on, **Scatter 0%**, **Count 7**.
5. **Paths** panel > **Make work path from selection**.
6. With the brush still active, press **Enter/Return** to stroke the path.

## Gotchas

- Stroke with the brush active.
- Leave Scatter at **0%**; variation comes from the jitters and Count 7.
