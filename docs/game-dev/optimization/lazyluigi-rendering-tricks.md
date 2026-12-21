# LazyLuigi rendering tricks (BLACK SAND, BaroviAstra, Rubcraft)

- **Source (Per-object motion blur):** [X post](https://x.com/thelazyluigi/status/2134437437934010796)
- **Source (Angle-doubling direction averaging):** [X post](https://x.com/thelazyluigi/status/2134437398834823278)
- **Source (Staggered 3-frame strip sky updates):** [X post](https://x.com/thelazyluigi/status/2134437394367861132)
- **Source (Half-res mirrored-camera water reflections):** [X post](https://x.com/thelazyluigi/status/2134437421127475250)
- **Source (One-draw-call vertex animation with delayed joints):** [X post](https://x.com/thelazyluigi/status/2134437402865209494)
- **Source (Suspension-driven secondary motion):** [X post](https://x.com/thelazyluigi/status/2134437434251472949)
- **Source (HDR compression + 33³ LUT + film grain):** [X post](https://x.com/thelazyluigi/status/2134437441734054382)
- **Source (Tree LOD, auto quality hysteresis, flight-path streaming):** [LazyLuigi/BaroviAstra](https://github.com/LazyLuigi/BaroviAstra) (`docs/ARCHITECTURE.md`), [LazyLuigi/Rubcraft](https://github.com/LazyLuigi/Rubcraft)
- **Author:** @thelazyluigi
- **License note:** No license file in upstream repos; distilled from concepts and public posts without copying code verbatim.
- **Date added:** 2026-12-20

## Summary

A bundled reference of eight compact real-time graphics and simulation tricks from @thelazyluigi's BLACK SAND (Godot), BaroviAstra (Three.js), and Rubcraft (Three.js) projects. Each solves a specific visual artifact or frame-time hitch—motion blur on moving subjects, opposing river-bank vectors, sky-pass hitches, cheap water reflections, single-draw wildlife animation, physical rider inertia, warm-in-cool grading, and smooth LOD/streaming/quality control.

## Techniques

### 1. Per-object motion blur with rider blur clamping
- **Problem:** Reconstructing screen-space velocity from depth and the previous camera pose alone smears moving subjects (like spinning wheels or a tracked motorcycle) incorrectly because it ignores object motion.
- **Technique:** Start with camera-reprojection velocity from depth + previous camera matrix, then subtract the tracked vehicle's rigid-body motion (and add partial wheel rotation) on pixels belonging to the bike. Clamp maximum blur magnitude on the rider so the ground can streak past at high speed while keeping the subject legible.
- **Gotcha:** Without depth gating, background streak samples bleed across foreground silhouettes.

### 2. Angle-doubling direction averaging (orientation / nematic averaging)
- **Problem:** Generating a river flow map from a top-down texture projected onto 3D terrain runs into opposing bank vectors (180° apart). Averaging opposite vectors cancels them to zero.
- **Technique:** Treat bank directions as undirected axes (180°-periodic): double each vector's angle (`2θ`), average the resulting unit vectors `(cos 2θ, sin 2θ)`, then halve the averaged angle (`0.5 * atan2(y, x)`) to recover a clean, cancellation-free axis.
- **Key formula:**
  ```glsl
  // Double-angle representation of unit 2D vector v = (cos θ, sin θ):
  vec2 doubleAngle(vec2 v) { return vec2(v.x * v.x - v.y * v.y, 2.0 * v.x * v.y); }
  // Average double-angle vectors across neighbors, then halve:
  float avgTheta = 0.5 * atan(avgDouble.y, avgDouble.x);
  ```
- **Gotcha:** Halving the angle gives an undirected axis (up to ±180°); disambiguate downstream sign afterward using terrain slope or river-spine tangent.

### 3. Staggered 3-frame strip sky updates
- **Problem:** Re-rendering an expensive volumetric sky over an ocean at 8 Hz (every 125 ms) in a single frame causes an obvious frame-time hitch, even though the ocean itself renders every frame.
- **Technique:** Maintain a ring of **three** sky render targets. Each frame, blend smoothly between the two most recently completed sky textures while the GPU renders the third texture incrementally in horizontal/vertical strips across several frames.
- **Gotcha:** Keep strip count matched to the update cadence so the third buffer always finishes before the blend target rolls over.

### 4. Half-res mirrored-camera water reflections
- **Problem:** Drawing the entire high-detail world twice for planar river reflections is too expensive, especially during dramatic lighting events (e.g., lightning illuminating a valley).
- **Technique:** Render only the key hero subjects—the bike, the rider, and the lightning bolt—from a vertically mirrored camera into a **half-width × half-height** reflection buffer. In the water shader, perturb the reflection UV using the water surface slope/normal and composite the sky reflection analytically on top.
- **Gotcha:** Clip geometry below the water plane (oblique near plane or clip-plane discard) so submerged parts of the subject do not leak into the reflection.

### 5. One-draw-call vertex animation with delayed joints
- **Problem:** Animated background wildlife (like a soaring eagle) wastes draw calls and CPU skinning overhead if driven by a full skeletal rig.
- **Technique:** Bake the creature's flight path at 120 Hz and assign each vertex a joint ID (e.g., shoulder, elbow, wrist, feather). Evaluate the wing-beat cycle in the vertex shader with a phase delay per joint—the elbow leads, the wrist lags slightly behind, and feather flex increases with distance from the wrist—drawing the entire creature in a single draw call.
- **Gotcha:** Vertex-baked motion needs consistent local-space vertex attributes (joint ID + distance from joint) authored once at export time.

### 6. Suspension-driven secondary motion (240 Hz)
- **Problem:** Parenting a rider rigidly to a moving vehicle makes them look glued to the seat.
- **Technique:** Simulate the vehicle suspension at **240 Hz** and feed the resulting vertical/angular seat acceleration into independent spring-damper responses for the rider's hips, spine, and neck—plus a separate inertia model for loose gear like a backpack.
- **Gotcha:** Running suspension physics at display framerate (e.g., 60 Hz) can make stiff springs unstable; fixed high-rate substeps (240 Hz) keep impulses crisp and stable.

### 7. HDR compression + 33³ LUT + film grain
- **Problem:** Applying a heavy cool/blue color grade to a scene can drain warmth from key accent colors (like an orange jacket).
- **Technique:** Order the final grading stack carefully:
  1. Compress HDR highlights into display range first so bright details don't clip into the LUT ceiling.
  2. Apply a **33³ 3D color LUT** crafted to cool shadows while preserving warm hue regions (such as orange skin/jacket tones).
  3. Apply film grain *last*, after tone mapping and LUT grading, so grain is uniform and un-crushed.
- **Gotcha:** Applying grain before tone mapping or the LUT distorts grain contrast in shadows and highlights.

### 8. Dithered tree LOD, auto quality scaling with hysteresis, and 600 ms-ahead terrain streaming
- **Dithered tree LOD to atlas impostor (BaroviAstra):** Each tree family has two 3D meshes (detailed and simplified, sharing trunk origin/scale/rotation) plus a dual-view (side-to-top blending) texture atlas impostor. Distance is measured to the vertical trunk segment with ±5.5% deterministic per-tree stagger and up to +16% extension when zooming in. In overlap bands, a fixed screen-space dithering pattern assigns each pixel cleanly to one LOD level—eliminating alpha-blending sort issues and pop-in.
- **Auto quality scaling with hysteresis (BaroviAstra):** Track user preference, quality tier, and relative resolution (68%–100%) independently. Measure frame rate in ≥1.1 s windows (discarding the single slowest frame per window, and pausing measurement on tab-switch, resize, or loading). Drop resolution before quality after two windows below 86% of target FPS (or drop quality immediately after one window below 56%). Require four consecutive windows above 96.4% plus an 8 s cooldown after any drop before stepping back up, and lock out any failed upgrade step for 35 s to prevent oscillation.
- **600 ms-ahead flight-path terrain streaming (Rubcraft):** During high-speed camera flights, evaluate the camera spline 600 ms ahead (`flightAt(time + 0.6)`) and prioritize streaming/building terrain chunks within the combined radius of the current position and the future position, giving flight-ahead frames a slightly higher per-frame build budget (e.g., 5 ms vs. 3.1 ms) and warming GPU meshlet pools ahead of arrival.

## Related

- [Depth-aware upscaling for low-res effects](depth-aware-upscaling.md)
- [Mixed-resolution RenderingDevice pipeline and GPU-driven LOD in Godot](godot-mixed-res-gpu-lod.md)
- [Terrain-hugging volumetric fog and 8-sample light shafts](../vfx/volumetric-fog-light-shafts.md)
- [Three stylized optimisation tricks (Unreal)](stylized-optimization-tricks.md)
