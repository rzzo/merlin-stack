# Depth-aware upscaling for low-res effects

- **Source:** [X post — 720p fog upscaling to 4K](https://x.com/thelazyluigi/status/2134437413783240800)
- **Source:** [X post — Mixed-resolution RenderingDevice pipeline](https://x.com/thelazyluigi/status/2134437379163201818)
- **Source:** [LazyLuigi/BaroviAstra](https://github.com/LazyLuigi/BaroviAstra)
- **Author:** @thelazyluigi
- **License note:** No license file in upstream repos; distilled from concepts and public posts without copying code verbatim.
- **Date added:** 2026-12-20

## Summary

Render expensive screen-space effects such as volumetric fog, reflections, ambient occlusion, or bloom at a lower resolution (e.g., 720p or 1080p) while keeping the main scene at 4K. Store logarithmic depth in the low-res effect's alpha channel and composite using a 4-neighbor depth-weighted upscale so foreground silhouettes stay sharp without fog or glow bleeding across edges.

## Technique

1. **Separate effect resolution from scene resolution.** Run the primary geometry pass at full resolution (e.g., 2160p) with a full-resolution depth buffer, while rendering smooth atmospheric effects at a fraction of that size (e.g., reflections at 1080p, volumetric fog at 720p).
2. **Pack log depth into the low-res alpha channel.** When writing the low-resolution effect texture, store the ray or view distance encoded logarithmically (for example, `k * log(1 + dist)`) in the alpha channel alongside the effect's color/density/shaft channels. Logarithmic encoding preserves precision near the camera while covering multi-kilometer draw distances without saturating.
3. **Sample four low-res neighbors during full-res compositing.** For each full-resolution pixel, read its exact full-resolution depth (converted to the same logarithmic depth scale) and fetch the four surrounding texels in the low-resolution effect buffer.
4. **Weight each neighbor by depth agreement.** Compute the absolute difference between the full-resolution pixel's log depth and each neighbor's stored alpha log depth. Assign high weight to neighbors whose depth closely matches the full-resolution pixel and sharply lower weight to neighbors across a depth discontinuity (such as a foreground character against a distant valley).
5. **Normalize and composite.** Divide the weighted sum of the four effect samples by the sum of their weights (with a small epsilon or fallback to the nearest-depth sample so weights never divide by zero), then blend the reconstructed effect over the full-resolution scene.

## Key formulas and pseudocode

Original pseudocode illustrating the 4-neighbor bilateral (depth-aware) upscale:

```glsl
// During low-res effect pass:
float logDepth = scale * log(1.0 + viewDist);
outEffect = vec4(effectRGB, logDepth);

// During full-res composite pass:
float fullLogDepth = scale * log(1.0 + fullResViewDist);
vec3 accum = vec3(0.0);
float weightSum = 0.0;

// Sample the 2x2 low-res texel neighborhood around the full-res UV
for (int i = 0; i < 4; i++) {
    vec4 s = texelFetch(lowResEffect, neighborCoord[i], 0);
    float depthDiff = abs(s.a - fullLogDepth);
    // Exponential or inverse falloff penalizes depth disagreement
    float w = bilinearWeight[i] / (epsilon + depthDiff * sharpness);
    accum += s.rgb * w;
    weightSum += w;
}
vec3 reconstructed = accum / max(weightSum, 1e-5);
```

- note: `bilinearWeight[i]` keeps smooth sub-pixel interpolation across flat surfaces where all four neighbors agree on depth, while the depth penalty cleanly breaks the filter across foreground/background silhouettes.
- note: Use linear (non-sRGB) texture formats—ideally half-float (`RGBA16F`)—for the low-res effect buffer so the stored log depth is not gamma-distorted or quantized to 8 bits.

## Gotchas

- **Naïve bilinear upscaling bleeds across silhouettes:** Without depth weighting, a 720p fog or bloom buffer wraps bright background haze onto a dark foreground character or thin spire.
- **Depth scale mismatch:** The low-res pass and full-res composite pass must convert hardware depth to linear view distance and log depth using the exact same formula and near/far planes.
- **Sub-pixel thin geometry:** Very thin silhouettes (branches, wires, spires) that fall between low-res texel centers can disagree with all four neighbors; include a small epsilon or fall back to the single closest-depth neighbor to prevent black halos or NaNs.

## Related

- [Mixed-resolution RenderingDevice pipeline and GPU-driven LOD in Godot](godot-mixed-res-gpu-lod.md)
- [Terrain-hugging volumetric fog and 8-sample light shafts](../vfx/volumetric-fog-light-shafts.md)
- [Three stylized optimisation tricks (Unreal)](stylized-optimization-tricks.md)
