---
name: depth-aware-upscaling
description: Use when rendering expensive screen-space effects (volumetric fog, reflections, AO, bloom) at a lower resolution (e.g., 720p/1080p) over a full-res scene (e.g., 4K) and you need a 4-neighbor log-depth bilateral upscale so effects do not bleed across foreground silhouettes.
---

# Depth-aware upscaling for low-res effects

Doc: https://github.com/rzzo/merlin-stack/blob/master/docs/game-dev/optimization/depth-aware-upscaling.md
Credit: @thelazyluigi ([X post 1](https://x.com/thelazyluigi/status/2134437413783240800), [X post 2](https://x.com/thelazyluigi/status/2134437379163201818), [BaroviAstra](https://github.com/LazyLuigi/BaroviAstra))

## Steps

1. **Split resolutions by visual frequency.** Keep primary geometry and the authoritative depth buffer at full resolution (e.g., 2160p), and render smooth volumetric or screen-space effects at a lower target resolution (e.g., 1080p reflections, 720p fog).
2. **Store logarithmic depth in the low-res alpha channel.** In the low-resolution pass, pack `logDepth = scale * log(1.0 + viewDist)` into the alpha channel of a linear (non-sRGB, preferably `RGBA16F`) render target alongside the effect channels.
3. **Read full-res depth and four low-res neighbors in the composite pass.** Convert the full-resolution hardware depth to linear view distance and the exact same `logDepth` scale, then fetch the 2 × 2 surrounding low-resolution texels.
4. **Weight neighbors by depth agreement.** Combine each neighbor's bilinear weight with a sharp depth-difference penalty so samples across a silhouette edge contribute near-zero weight:

```glsl
float fullLogDepth = scale * log(1.0 + fullResViewDist);
vec3 accum = vec3(0.0);
float weightSum = 0.0;

for (int i = 0; i < 4; i++) {
    vec4 s = texelFetch(lowResEffect, neighborCoord[i], 0);
    float diff = abs(s.a - fullLogDepth);
    float w = bilinearWeight[i] / (epsilon + diff * sharpness);
    accum += s.rgb * w;
    weightSum += w;
}
vec3 effect = accum / max(weightSum, 1e-5);
```

5. **Composite over the full-resolution scene.** Blend `effect` into the full-res color buffer using the reconstructed opacity/scatter values.

## Gotchas

- Always match the exact depth linearization and log-depth scale between the low-res writer and full-res reader.
- Never use an sRGB texture format for the low-res buffer; gamma encoding corrupts stored depth in alpha.
- Include a small `epsilon` (or nearest-depth fallback) so sub-pixel thin geometry (branches, wires, spires) that disagrees with all four low-res texels never divides by zero or produces dark halos.
