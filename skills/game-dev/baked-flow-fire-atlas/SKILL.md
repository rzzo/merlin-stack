---
name: baked-flow-fire-atlas
description: Use when building real-time stylized or realistic fire/flames in WebGL, Three.js, or a game engine where a standard flipbook ghosts at slow speeds and live 2D fluid simulation is too heavy: bake heat and signed velocity into a linear 8x8 atlas and interpolate with dual-direction flow advection.
---

# Baked 2D flow-sim fire atlas with flow-advected frame interpolation

Doc: https://github.com/rzzo/merlin-stack/blob/master/docs/game-dev/vfx/baked-flow-fire-atlas.md
Credit: @thelazyluigi ([Campfire](https://github.com/LazyLuigi/campfire), `docs/effects.md`, `scripts/bake.mjs`, [X post](https://x.com/thelazyluigi/status/2134055333589131749))

## Steps

1. **Simulate a periodic 2D flow field offline.** On a 2D grid (e.g., 192 × 320), sum periodic vortices into a stream function `psi`, take its curl via finite differences for a divergence-free swirling velocity field, and add rising buoyancy plus horizontal wind sway.
2. **Advect heat and inject fuel at the base.** Each substep, perform semi-Lagrangian backward advection of the heat grid, apply cooling/decay, and feed pulsating fuel heat into the bottom emitter region.
3. **Warm up, then bake a seamless 8 × 8 atlas.** Run 2 full loop cycles to clear startup transients, then record the 3rd cycle—saving 1 frame every `N` substeps (e.g., 64 frames × 6 substeps) into an 8 × 8 tile PNG.
4. **Pack heat and velocity into linear RGB (not final fire color):**
   - **R:** `sqrt(normalizedHeat)` (extra precision for low embers and wispy tips)
   - **G:** Horizontal velocity encoded as `128 + 16 * vx`
   - **B:** Vertical velocity encoded as `128 + 16 * vy`
5. **Load the texture with NO color-space conversion.** In Three.js, set `texture.colorSpace = THREE.NoColorSpace` (linear data in any engine).
6. **Blend adjacent frames using dual-direction flow advection.** For fractional frame `f ∈ [0, 1)` at a base playback rate (e.g., 24 fps with per-flame phase/speed offsets):

```glsl
vec2 decodeFlow(vec2 gb) {
    return (gb * 255.0 - 128.0) / 16.0 * texelSizePerFrame;
}
vec2 flowA = decodeFlow(sampleAtlasFrame(frameA, uv).gb);
vec2 flowB = decodeFlow(sampleAtlasFrame(frameB, uv).gb);

// Trace backward through earlier frame, forward through later frame
float hA = sampleAtlasFrame(frameA, uv - f * flowA).r;
float hB = sampleAtlasFrame(frameB, uv + (1.0 - f) * flowB).r;
float heat = mix(hA, hB, f);
heat = heat * heat; // recover linear heat -> map to HDR fire palette
```

7. **Place flame tongues on base-pivoting cards at staggered depths.** Pivot each plane around its base to face the camera and nest bases among the logs so logs occlude individual flames naturally; add subtle heat shimmer in post-processing.

## Gotchas

- Loading the atlas as sRGB shifts the zero-velocity midpoint (`128/255`) and breaks advection completely.
- Clamp advected UVs inside each tile's inner margin (1–2 texels) so velocity offsets never bleed across adjacent cells in the 8 × 8 atlas.
- Always discard 1–2 warm-up cycles before baking so the loop boundary has zero pop.
