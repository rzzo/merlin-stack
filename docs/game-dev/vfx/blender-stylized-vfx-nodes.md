# Stylized VFX with a few Blender nodes

- **Source:** [Instagram post](https://www.instagram.com/goodgood3d/reel/DdevHBXtAE7/)
- **Source:** [@goodgood3d](https://www.instagram.com/goodgood3d/)
- **Author:** Good Good 3D (@goodgood3d)
- **Posted:** 2026-09-19
- **Date added:** 2026-12-03

## Summary

The creator uses the same handful of nodes for most stylized effects: Scene Time into Map Range and Float Curve for timing, a thresholded noise or Voronoi texture for a sharp animated mask, and a centred, gradient-driven Mapping rotation for swirls.
The shader itself stays simple; layering effects makes the difference.

## Technique

1. **Timing (geometry nodes):** Scene Time into Map Range turns a frame range into a 0 to 1 float. A Float Curve adjusts the easing. To reuse the same combo on another object, add a Color Ramp to shift its start and end timing within the same range.
2. **Sharp mask (shader):** a Noise or Voronoi texture into a Math node set to Greater Than or Less Than.
3. **Rough edges:** mix Noise into the texture mapping with a Mix Color node set to Linear Light.
4. **Animate the mask:** store the timing from geometry nodes as an attribute called `age`, and read it in the material to drive the threshold.
5. **Swirls:** centre the texture mapping so it rotates around the texture's centre, then multiply a gradient to drive more rotation towards the middle. On a round object, a cheap gradient comes from splitting its Generated coordinates with Separate XYZ. Feed the shader Scene Time into a Combine XYZ to animate the swirl.
6. **Material:** keep it simple. Start with emission, use the mask for Alpha, and mix a contrasting colour into the back faces.

## Node settings (as seen on screen)

- **Geo nodes easing:** Scene Time (Frame) -> Map Range (Linear, Clamp; From Min 1.000, From Max 25.000, To Min 0.000, To Max 1.000) -> Float Curve (S-curve) -> Transform Geometry (Scale).
- **Timing offset:** the same Map Range -> Color Ramp (Linear).
- **Sharp mask:** Noise Texture (3D, fBM, Normalize; Scale 5.000, Detail 0.000, Roughness 0.500, Lacunarity 2.000, Distortion 0.000) -> Math Greater Than (Threshold 0.500) -> Principled BSDF Alpha.
- **Rough edges:** Texture Coordinate (Generated) -> Mapping (Point) -> Mix (Color, Linear Light, Factor 1.000) input A; Noise Texture Fac -> input B; Mix Result -> Vector of the mask Noise Texture.
- **Store timing:** Store Named Attribute (Float, Point, Name `age`).
- **Animate mask:** Attribute (Geometry, `age`) Fac -> Map Range (From Min 1.000, From Max 0.870, To Min 0.250, To Max 0.500) -> Threshold of Greater Than.
- **Swirl, flat:** Texture Coordinate (Generated) -> Mapping (Point; Location X -0.5 m, Y -0.5 m; Rotation Z 259°) -> Gradient Texture (Linear) -> Math Multiply 3.890 -> Combine XYZ -> Rotation of a following Mapping node.
- **Swirl, round object:** Texture Coordinate (Generated) -> Separate XYZ, Z -> Math Multiply 4.430 -> Combine XYZ Z -> Mapping Rotation.
- **Animated swirl:** Scene Time (Seconds) -> Combine XYZ (Y, later Z) -> Mapping Location.
- **Material:** Principled BSDF (Base Color black, Emission cyan/blue); mask -> Alpha; Geometry Backfacing -> Mix Shader Fac, mixing in a second, contrasting Principled BSDF on the back faces.

## Gotchas

- From the caption: animate the Mapping node (Location especially) instead of the W input of 4D textures. It's cheaper and translates better to game engines.
- Centre the mapping before rotating, or the swirl orbits a corner.
- Prefer "less is more" per material; layer several simple effects instead.
- The node values are read off the video; a longer tutorial is behind the creator's Patreon (not used here).

## Related

- [Runtime render-target flipbook fire](runtime-flipbook-fire.md)
- [Low-poly rocks in Blender](../3d-art/blender-low-poly-rocks.md)
- Skill: `blender-stylized-vfx-nodes`
