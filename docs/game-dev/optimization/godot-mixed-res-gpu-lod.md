# Mixed-resolution RenderingDevice pipeline and GPU-driven LOD / depth impostors in Godot

- **Source:** [X post — Mixed-resolution RenderingDevice pipeline](https://x.com/thelazyluigi/status/2134437379163201818)
- **Source:** [X post — GPU-driven compute culling & 3-tier rock LOD](https://x.com/thelazyluigi/status/2134437382556442858)
- **Source:** [X post — Convex-hull ray-intersected depth impostors](https://x.com/thelazyluigi/status/2134437386033451170)
- **Author:** @thelazyluigi
- **License note:** No license file in upstream repos; distilled from concepts and public posts without copying code verbatim.
- **Date added:** 2026-12-20

## Summary

Use Godot's low-level `RenderingDevice` API to schedule a custom mixed-resolution frame graph (4K scene, 1080p reflections, 720p fog) alongside GPU compute shaders that cull hundreds of thousands of instances and emit indirect draw counts across three LOD tiers. For the farthest tier, render flat billboard quads that intersect the camera ray against a 9-slab (nine pairs of parallel planes) convex hull in the fragment shader and write exact hit depth to `gl_FragDepth`, allowing flat impostors to occlude foreground characters cleanly.

## Technique

### Part A — Mixed-resolution RenderingDevice scheduling

1. **Audit what truly needs full resolution.** Instead of running every post-process and atmospheric pass at 4K, use Godot's `RenderingDevice` to orchestrate graphics pipelines and compute passes (e.g., 34 graphics programs and 5 compute shaders in BLACK SAND) with per-pass target sizes:
   - Primary scene geometry + depth buffer: **2160p (4K)**
   - Water / environment reflections: **1080p**
   - Volumetric fog / atmospheric scattering: **720p**
2. **Use the full-res depth buffer as the authority.** Pass the 4K depth buffer to compositing passes so low-resolution effects stop cleanly at foreground silhouettes via depth-aware upscaling.

### Part B — Single-pass GPU-driven culling and LOD selection

1. **Store instance descriptors in a GPU storage buffer.** Pack world transforms, bounding radii, and mesh/impostor metadata for all static scatter props (e.g., 150,698 rocks per chase frame) into an SSBO.
2. **Dispatch one compute shader per frame.** Each invocation tests one instance against the camera frustum and computes its projected screen-space size.
3. **Bucket surviving instances into three LOD tiers on the GPU.** Append each visible instance index into one of three output buffers and atomically increment the corresponding indirect draw count:
   - **Tier 0 (near):** Full-detail 3D mesh
   - **Tier 1 (mid):** Simplified 3D mesh
   - **Tier 2 (far):** Depth-writing flat impostor quad
4. **Draw with indirect draw calls.** Issue GPU indirect draws reading the compute-written instance counts—zero CPU-side per-instance culling or GPU-to-CPU readback.

### Part C — 9-slab convex-hull depth impostors

1. **Precompute a tight convex hull per rock/prop.** Enclose each object's 3D shape in **9 pairs of parallel planes** (9 slabs, i.e., 18 planes—such as discrete oriented polytope / k-DOP normals with min/max offsets).
2. **Render a flat camera-facing quad for Tier 2 instances.** Project a screen-aligned or billboard quad that conservatively bounds the hull.
3. **Ray-intersect the 9 slabs in the fragment shader.** Transform the camera ray into the impostor's local space and run a standard slab-intersection test across all 9 plane pairs, tracking `tNear = max(tNear, tMin)` and `tFar = min(tFar, tMax)`.
4. **Discard misses and write exact depth on hits.** If `tNear > tFar` or `tFar < 0`, `discard`. Otherwise, compute the 3D hit position `rayOrigin + rayDir * tNear`, project it through the view-projection matrix, and write the resulting clip-space depth to `gl_FragDepth`.
5. **Result:** A single 2-triangle quad intersects and occludes foreground objects (like a passing rider) at true 3D depth instead of sorting as a flat card.

## Key formulas and pseudocode

Original pseudocode for the 9-slab ray-hull intersection and `gl_FragDepth` write:

```glsl
// Local-space ray vs. 9-slab convex hull (9 unit normals, min/max plane offsets)
float tNear = -1e20;
float tFar  =  1e20;

for (int i = 0; i < 9; i++) {
    float denom = dot(rayDirLocal, slabNormal[i]);
    float originProj = dot(rayOriginLocal, slabNormal[i]);
    // Parallel ray check
    if (abs(denom) < 1e-6) {
        if (originProj < slabMin[i] || originProj > slabMax[i]) discard;
        continue;
    }
    float t0 = (slabMin[i] - originProj) / denom;
    float t1 = (slabMax[i] - originProj) / denom;
    tNear = max(tNear, min(t0, t1));
    tFar  = min(tFar,  max(t0, t1));
    if (tNear > tFar) discard;
}
if (tFar < 0.0) discard;

float tHit = max(tNear, 0.0);
vec3 hitWorld = worldFromLocal(rayOriginLocal + rayDirLocal * tHit);
vec4 clipPos = viewProj * vec4(hitWorld, 1.0);
gl_FragDepth = clipPos.z / clipPos.w; // adjust to [0,1] or [-1,1] per API convention
```

- note: Writing `gl_FragDepth` disables early-Z rejection for that shader; use conservative depth layouts (e.g., `layout(depth_greater)` or `layout(depth_less)` depending on whether you use reversed-Z in Godot/Vulkan) when the quad sits on the front face of the bounding volume so early-Z can still cull occluded impostors.

## Gotchas

- **Reversed-Z depth conventions:** Godot 4's Vulkan/RenderingDevice uses reversed-Z (`1.0` near, `0.0` far); make sure your clip-space Z conversion and depth comparison match the active render pass.
- **Early-Z cost of `gl_FragDepth`:** Keep depth impostors for the distant tier where quads cover relatively few pixels, so fragment-level ray-slab tests remain cheaper than rasterizing thousands of tiny sub-pixel triangles.
- **Synchronization barriers:** When using `RenderingDevice` directly, insert proper compute-to-indirect-draw memory barriers between the culling shader and the indirect draw commands.

## Related

- [Depth-aware upscaling for low-res effects](depth-aware-upscaling.md)
- [Unity frustum and occlusion culling](unity-frustum-occlusion-culling.md)
- [Stylized trees from billboard leaf cards](../3d-art/billboard-card-trees.md)
- [LazyLuigi rendering tricks (BLACK SAND, BaroviAstra, Rubcraft)](lazyluigi-rendering-tricks.md)
