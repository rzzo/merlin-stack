# Baked 2D flow-sim fire atlas with flow-advected frame interpolation

- **Source:** [X post — Campfire Three.js scene](https://x.com/thelazyluigi/status/2134055333589131749)
- **Source:** [LazyLuigi/campfire](https://github.com/LazyLuigi/campfire) (`docs/effects.md`, `scripts/bake.mjs`)
- **Author:** @thelazyluigi
- **License note:** No license file in upstream repos; distilled from concepts and public posts without copying code verbatim.
- **Date added:** 2026-12-20

## Summary

Bake an offline 2D fluid-style fire simulation into a seamless looping 8 × 8 flipbook atlas (64 frames) that stores *heat* and *signed 2D velocity* in RGB instead of final flame color. At runtime, sample the atlas as linear data and advect UVs backward through the current frame and forward through the next frame before blending, producing smooth, ghost-free flame filaments at any playback speed.

## Technique

1. **Build a periodic 2D stream-function velocity field offline.** On a 2D grid (e.g., 192 × 320), superpose a set of periodic swirling eddies (e.g., ~139 vortices of mixed sizes whose vertical wrap period divides the loop period cleanly) into a scalar stream function `psi`. Take finite differences along X and Y (curl of `psi`) to get a divergence-free swirling velocity field, then add rising buoyancy (proportional to local heat plus a centerline updraft) and horizontal wind sway.
2. **Advect and cool heat at each substep.** Using semi-Lagrangian backward advection, trace backward from each cell `(i, j)` by its local velocity `(vx, vy)` and bilinearly sample the previous heat grid. Apply multiplicative decay and linear cooling, then inject pulsating fuel heat at the base of the flame.
3. **Warm up before recording a seamless loop.** Run two full loop cycles as warm-up so transient startup artifacts vanish, then record the third cycle—saving one frame every `N` substeps (e.g., 64 frames × 6 substeps = 384 substeps per period) into an 8 × 8 tile atlas.
4. **Pack heat and signed velocity into linear RGB.** Instead of baking color, encode raw simulation fields into the PNG channels:
   - **Red:** `sqrt(normalizedHeat)` (square-root compression gives extra precision to dim embers and wispy tips)
   - **Green:** Horizontal velocity `vx` in texels/substep, bias-encoded as `128 + 16 * vx` (clamped to `[0, 255]`)
   - **Blue:** Vertical velocity `vy` in texels/substep, bias-encoded as `128 + 16 * vy` (clamped to `[0, 255]`)
5. **Load the atlas with NO color-space conversion.** Set the texture color space to linear / none (e.g., `THREE.NoColorSpace`). Allowing sRGB decoding warps the midpoint `128/255` and corrupts the decoded velocity vectors.
6. **Interpolate between frames using dual-direction flow advection.** Sample the atlas at a base rate (e.g., 24 fps of continuous local time, with per-tongue phase and speed offsets). For fractional frame progress `f ∈ [0, 1)`:
   - Read velocity `vA` at frame `F` and sample heat at `uv - f * vA * flowScale`
   - Read velocity `vB` at frame `F + 1` and sample heat at `uv + (1 - f) * vB * flowScale`
   - Blend the two advected heat values by `mix(heatA, heatB, f)`
   - Square the blended red value to recover linear heat, then map heat through a blackbody/art-directed fire ramp in HDR.
7. **Layer depth-staggered base-pivoting flame cards.** Place multiple flame tongues on planes that pivot around their base to face the camera, staggered at different depths among the logs so logs naturally occlude individual flames as the user orbits. Add subtle post-process heat shimmer in the compositing pass.

## Key formulas and pseudocode

Original pseudocode for linear decoding and flow-advected flipbook blending:

```glsl
// Decode bias-encoded velocity from GB channels (linear texture, no sRGB!)
vec2 decodeFlow(vec2 gb) {
    // 128/255 is zero velocity; scale matches offline packing (16 units per texel/substep)
    return (gb * 255.0 - 128.0) / 16.0 * texelSizePerFrame;
}

// Flow-advected blend between frameA and frameB at fraction f in [0, 1)
vec4 dataA = sampleAtlasFrame(frameA, uv);
vec4 dataB = sampleAtlasFrame(frameB, uv);

vec2 flowA = decodeFlow(dataA.gb);
vec2 flowB = decodeFlow(dataB.gb);

// Trace backward through earlier frame, forward through later frame
float sqrtHeatA = sampleAtlasFrame(frameA, uv - f * flowA).r;
float sqrtHeatB = sampleAtlasFrame(frameB, uv + (1.0 - f) * flowB).r;

float heat = mix(sqrtHeatA, sqrtHeatB, f);
heat = heat * heat; // undo sqrt encoding -> linear heat for HDR color ramp
```

## Gotchas

- **Loading as sRGB destroys motion:** An sRGB transfer curve shifts `0.5` to `~0.214`, making every flame drift violently in one direction instead of staying centered. Always load flow/heat atlases as raw linear data.
- **Standard cross-fade creates ghosting:** Blending two flipbook frames without flow advection causes fast-rising flame tips to fade out in one spot while fading in above, creating visible double-vision at slow playback speeds.
- **Atlas tile bleeding:** Clamp advected UVs inside the active tile's inner bounds (with a 1–2 texel margin) so velocity offsets never sample into an adjacent frame in the 8 × 8 grid.
- **Skipping warm-up causes a loop pop:** Recording from frame 0 of an empty grid makes the loop jump abruptly from full flame back to ignition; always discard 1–2 full warm-up cycles first.

## Related

- [Runtime flipbook fire](runtime-flipbook-fire.md)
- [Seekable cinematic timelines for browser 3D](../3d-art/seekable-3d-timelines.md)
- [Stylized VFX nodes in Blender](blender-stylized-vfx-nodes.md)
