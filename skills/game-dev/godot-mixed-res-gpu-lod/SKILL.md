---
name: godot-mixed-res-gpu-lod
description: Use when building a high-density 3D scene in Godot with RenderingDevice that needs mixed-resolution passes (4K scene, 1080p reflections, 720p fog), single-pass GPU compute culling into 3 LOD tiers, and flat impostor quads that write accurate 3D depth via 9-slab convex-hull ray intersection.
---

# Mixed-resolution RenderingDevice pipeline and GPU-driven LOD / depth impostors in Godot

Doc: https://github.com/rzzo/merlin-stack/blob/master/docs/game-dev/optimization/godot-mixed-res-gpu-lod.md
Credit: @thelazyluigi ([X post — RenderingDevice](https://x.com/thelazyluigi/status/2134437379163201818), [X post — GPU culling/LOD](https://x.com/thelazyluigi/status/2134437382556442858), [X post — 9-slab depth impostors](https://x.com/thelazyluigi/status/2134437386033451170))

## Steps

1. **Schedule passes at mixed resolutions via `RenderingDevice`.** Keep primary scene geometry and the authoritative depth buffer at full resolution (e.g., 2160p), run reflections at half resolution (1080p), and run volumetric fog at lower resolution (720p), compositing low-res buffers back using the full-res depth buffer.
2. **Pack static scatter props into a GPU storage buffer.** Store transforms, bounding spheres, and asset IDs for all instances (tens or hundreds of thousands of rocks/props) in an SSBO.
3. **Run one compute shader per frame for culling and 3-tier LOD bucketing.** For each instance:
   - Frustum-cull against the camera planes.
   - Compute projected screen-space size.
   - Append surviving instance IDs into one of three buffers and atomically increment its GPU indirect draw count: **Tier 0** (full mesh), **Tier 1** (simplified mesh), or **Tier 2** (depth impostor quad).
   - Issue indirect draws directly from the compute-written counts with zero CPU readback.
4. **Represent distant Tier 2 impostors as 9-slab convex hulls on flat quads.** Precompute 9 pairs of parallel planes (9 normals + min/max offsets) tightly enclosing each prop. Render a bounding billboard quad and intersect the camera ray against all 9 slabs in the fragment shader:

```glsl
float tNear = -1e20, tFar = 1e20;
for (int i = 0; i < 9; i++) {
    float d = dot(rayDirLocal, slabNormal[i]);
    float o = dot(rayOriginLocal, slabNormal[i]);
    if (abs(d) < 1e-6) {
        if (o < slabMin[i] || o > slabMax[i]) discard;
        continue;
    }
    float t0 = (slabMin[i] - o) / d;
    float t1 = (slabMax[i] - o) / d;
    tNear = max(tNear, min(t0, t1));
    tFar  = min(tFar,  max(t0, t1));
    if (tNear > tFar) discard;
}
if (tFar < 0.0) discard;
vec3 hitWorld = worldFromLocal(rayOriginLocal + rayDirLocal * max(tNear, 0.0));
vec4 clip = viewProj * vec4(hitWorld, 1.0);
gl_FragDepth = clip.z / clip.w;
```

## Gotchas

- Godot 4 Vulkan / `RenderingDevice` uses reversed-Z depth (`1.0` near, `0.0` far); verify clip-space Z conversion when writing `gl_FragDepth`.
- Writing `gl_FragDepth` disables early-Z unless you declare a conservative depth layout (`depth_less` / `depth_greater` matching your Z direction and quad placement); keep depth impostors on the distant tier where quads cover small screen areas.
- Always insert proper compute-to-indirect-draw memory barriers between the culling dispatch and indirect draw calls.
