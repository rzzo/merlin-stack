# Terrain-hugging volumetric fog and 8-sample light shafts

- **Source:** [X post — Terrain-hugging ground fog with height/shelter map](https://x.com/thelazyluigi/status/2134437410213884376)
- **Source:** [X post — 8-sample volumetric headlight shaft](https://x.com/thelazyluigi/status/2134437417792790999)
- **Source:** [LazyLuigi/BaroviAstra](https://github.com/LazyLuigi/BaroviAstra) (`src/air.ts`, `docs/ARCHITECTURE.md`)
- **Author:** @thelazyluigi
- **License note:** No license file in upstream repos; distilled from concepts and public posts without copying code verbatim.
- **Date added:** 2026-12-20

## Summary

Keep volumetric ground fog hugging hills and valleys by baking terrain elevation and shelter/moisture into a 2D lookup texture and measuring each raymarch step's height *above local ground* rather than world Y. For localized light shafts (such as a vehicle headlight or spotlight), intersect the view ray with the light volume's bounding shape first and take only ~8 samples strictly inside the entry–exit interval, skipping the loop entirely on rays that miss.

## Technique

### Part A — Terrain-hugging volumetric ground fog

1. **Bake a 2D terrain height + shelter map.** Pre-bake world terrain elevation and a local shelter/moisture factor into a 2D texture covering the playable area (e.g., 192 × 1,200 along a track corridor, or an RG-encoded elevation + B-channel moisture/shelter map across a full valley).
2. **March the view ray in a low-resolution volumetric pass.** Reconstruct the world ray from camera axes and focal length, clamp march distance to the scene depth, and step along the ray (nonlinear step spacing concentrates detail near the camera while still reaching distant valleys; jitter the starting offset per pixel to break banding).
3. **Measure height above local terrain at every step.** Project the sample point's `(x, z)` into the baked heightmap UV, decode local ground elevation, and compute `heightAboveGround = samplePos.y - groundHeight`.
4. **Shape fog density relative to ground and shelter.** Apply an exponential or smoothstep falloff to `heightAboveGround` modulated by the baked shelter/moisture channel and scrolling 3D noise. Fog naturally drapes over rolling hills and pools in sheltered depressions instead of slicing flatly through hillsides.
5. **Composite with depth-aware upscaling.** Write log depth into the low-res fog buffer's alpha channel and use a 4-neighbor depth-weighted upscale so foreground silhouettes stay crisp.

### Part B — Cheap 8-sample volumetric light shafts

1. **Bound the light beam analytically.** Represent the headlight or spotlight beam with a simple bounding volume (cone, frustum, or oriented box/capsule).
2. **Intersect the view ray with the beam bounds.** For each pixel, compute the entry distance `tEnter` and exit distance `tExit` where the view ray intersects the beam's bounding volume, clamped to `[near, sceneDepth]`.
3. **Early-out when the ray misses.** Most screen pixels do not intersect a localized headlight beam. If `tExit <= tEnter`, skip the volumetric loop completely.
4. **Take ~8 jittered samples strictly inside `[tEnter, tExit]`.** Divide the active segment `tExit - tEnter` into 8 evenly spaced steps (with per-pixel hash jitter), evaluate beam attenuation, radial/angular falloff, local mist density, and shadow visibility at each point, and accumulate in-scattered light.
5. **Split local shafts from distant valley fog when rendering sunbeams.** In large outdoor scenes (as in BaroviAstra's `air.ts`), integrate local shadow-mapped sun shafts in a separate bounded near-range pass (e.g., clamped to ~150 m with fixed dense steps) rather than relying on sparse multi-kilometer fog steps, which would otherwise flicker on and off against the sky as the camera moves.

## Key formulas and pseudocode

Original pseudocode for terrain-hugging density and bounded 8-sample beam marching:

```glsl
// Terrain-hugging ground fog sample at world point p:
vec2 mapUV = (p.xz - worldMinXZ) / worldSizeXZ;
vec3 terrainInfo = texture(heightShelterMap, mapUV).rgb;
float localGroundY = decodeHeight(terrainInfo.rg);
float shelter = terrainInfo.b;
float aboveGround = p.y - localGroundY;

// Fog clings to a band above local terrain, thicker in sheltered hollows
float groundBand = exp(-max(0.0, aboveGround) * falloffRate);
float density = baseDensity * groundBand * (0.5 + shelter) * noise3D(p * freq + windOffset);

// Bounded 8-sample headlight shaft:
float tEnter, tExit;
if (intersectRayBeamBounds(camPos, viewRay, beamVolume, tEnter, tExit)) {
    tEnter = max(tEnter, nearPlane);
    tExit  = min(tExit, sceneDepth);
    if (tExit > tEnter) {
        const int SAMPLES = 8;
        float dt = (tExit - tEnter) / float(SAMPLES);
        float jitter = hash21(gl_FragCoord.xy);
        float accum = 0.0;
        for (int i = 0; i < SAMPLES; i++) {
            float t = tEnter + (float(i) + jitter) * dt;
            vec3 p = camPos + viewRay * t;
            accum += beamIntensity(p) * mistDensity(p) * shadowVisibility(p) * dt;
        }
        shaftLight += accum;
    }
}
```

## Gotchas

- **Flat world-Y fog cuts through hills:** Using a constant world height makes elevated roads pop out of the fog abruptly and leaves valleys either flooded or bare. Always evaluate height relative to a baked local terrain heightmap.
- **Sampling empty air wastes GPU time:** Marching a spotlight across the entire camera-to-surface ray puts most samples outside the beam, forcing high sample counts for worse quality. Intersecting the beam bounds first makes 8 samples look dense and clean.
- **Flickering distant sunbeams:** When marching fog out to several kilometers, sparse steps miss thin shadow-map occluders. Clamp local volumetric shadow-map shafts to a dedicated near range with fixed step spacing.

## Related

- [Depth-aware upscaling for low-res effects](../optimization/depth-aware-upscaling.md)
- [Mixed-resolution RenderingDevice pipeline and GPU-driven LOD in Godot](../optimization/godot-mixed-res-gpu-lod.md)
- [Seekable cinematic timelines for browser 3D](../3d-art/seekable-3d-timelines.md)
