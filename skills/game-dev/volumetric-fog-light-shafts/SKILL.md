---
name: volumetric-fog-light-shafts
description: Use when volumetric ground fog cuts flatly through hills or valleys, or when raymarching localized headlight/spotlight shafts across the whole view ray is too expensive and you want terrain-hugging fog plus an 8-sample bounded beam march.
---

# Terrain-hugging volumetric fog and 8-sample light shafts

Doc: https://github.com/rzzo/merlin-stack/blob/master/docs/game-dev/vfx/volumetric-fog-light-shafts.md
Credit: @thelazyluigi ([X post — ground fog](https://x.com/thelazyluigi/status/2134437410213884376), [X post — 8-sample shafts](https://x.com/thelazyluigi/status/2134437417792790999), [BaroviAstra](https://github.com/LazyLuigi/BaroviAstra))

## Steps

### Terrain-hugging ground fog

1. **Bake terrain height and shelter/moisture into a 2D texture.** Precompute a top-down 2D map covering the world or corridor (e.g., RG-encoded terrain elevation + B-channel shelter or moisture).
2. **March the view ray in a low-resolution volumetric pass.** Reconstruct world rays from camera axes and focal length, clamp distance to scene depth, use nonlinear step spacing (denser near camera), and jitter the start offset per pixel.
3. **Evaluate height relative to local ground at each step.** Sample the baked map at `p.xz`, decode `localGroundY`, and compute `aboveGround = p.y - localGroundY`.
4. **Modulate density by `aboveGround`, shelter, and scrolling 3D noise.** Apply exponential height falloff above `localGroundY` boosted by the shelter channel so fog drapes naturally over hills and pools in hollows.
5. **Upscale with depth-aware compositing.** Store log depth in alpha and composite using a 4-neighbor depth-weighted upscale to keep foreground silhouettes sharp.

### Cheap 8-sample localized light shafts

1. **Intersect the view ray with the beam's bounding volume first.** Compute `[tEnter, tExit]` against a cone, frustum, or oriented bounding box enclosing the headlight or spotlight, clamped to `[near, sceneDepth]`.
2. **Early-out on misses.** If `tExit <= tEnter`, skip the march loop entirely—most screen pixels never touch the beam.
3. **Take ~8 jittered samples strictly inside `[tEnter, tExit]`.**

```glsl
if (intersectRayBeamBounds(camPos, viewRay, beamVolume, tEnter, tExit)) {
    tEnter = max(tEnter, nearPlane);
    tExit  = min(tExit, sceneDepth);
    if (tExit > tEnter) {
        float dt = (tExit - tEnter) / 8.0;
        float jitter = hash21(gl_FragCoord.xy);
        for (int i = 0; i < 8; i++) {
            vec3 p = camPos + viewRay * (tEnter + (float(i) + jitter) * dt);
            shaft += beamIntensity(p) * mistDensity(p) * shadowVisibility(p) * dt;
        }
    }
}
```

4. **Split near sun-shafts from distant valley fog.** For directional sunbeams across large terrains, clamp shadow-map shaft sampling to a dedicated fixed-step near range (e.g., ~150 m) so sparse multi-kilometer fog steps do not make distant beams flicker.

## Gotchas

- Never use a fixed world-Y fog plane on hilly terrain; it slices awkwardly through slopes.
- Without ray-vs-beam bounding intersection, localized spotlights waste almost all samples in empty air outside the cone.
