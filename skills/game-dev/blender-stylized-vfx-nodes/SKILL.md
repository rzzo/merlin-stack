---
name: blender-stylized-vfx-nodes
description: Use when making stylized (toon, anime-style) VFX in Blender, such as bursts, magic, swirls or energy shapes, with a small set of geometry and shader nodes: Scene Time timing with easing, thresholded noise masks, an animated age attribute, and gradient-driven swirls.
---

# Stylized VFX with Blender nodes

Doc: https://github.com/rzzo/merlin-stack/blob/master/docs/game-dev/vfx/blender-stylized-vfx-nodes.md

## Steps

1. **Timing (geometry nodes):** Scene Time (Frame) -> Map Range (Linear, Clamp; From Min 1, From Max 25, To Min 0, To Max 1) -> Float Curve (S-curve for easing) -> drive e.g. Transform Geometry Scale. To reuse on another object with a different start and end, put a Color Ramp (Linear) after the Map Range.
2. **Store the timing:** Store Named Attribute (Float, Point, Name `age`).
3. **Sharp mask (shader):** Noise Texture (3D, fBM, Normalize; Scale 5, Detail 0, Roughness 0.5, Lacunarity 2, Distortion 0), or Voronoi -> Math Greater Than (Threshold 0.5) -> Alpha.
4. **Rough edges:** Texture Coordinate (Generated) -> Mapping (Point) -> Mix Color (Linear Light, Factor 1) A; Noise Fac -> B; result -> Vector of the mask texture.
5. **Animate the mask:** Attribute (`age`) Fac -> Map Range (From Min 1.0, From Max 0.87, To Min 0.25, To Max 0.5) -> the Greater Than threshold.
6. **Swirl:** centre the mapping first (Mapping Location X -0.5, Y -0.5), then Gradient Texture (Linear) -> Math Multiply (about 3.9) -> Combine XYZ -> the Rotation of a following Mapping. On a round object, use Texture Coordinate (Generated) -> Separate XYZ Z -> Multiply (about 4.4) -> Combine XYZ Z -> Mapping Rotation.
7. **Animate the swirl:** Scene Time (Seconds) -> Combine XYZ -> Mapping Location.
8. **Material:** Base Color black with Emission colour; mask -> Alpha; Geometry Backfacing -> Mix Shader Fac to put a contrasting colour on the back faces.
9. Layer several simple effects rather than one complex material.

## Gotchas

- Animate the Mapping node's Location rather than the W of 4D noise: cheaper, and it translates to game engines.
- Un-centred mapping makes the swirl rotate around a corner.
- Getting the timing and colours right is the hard part, not the nodes.
