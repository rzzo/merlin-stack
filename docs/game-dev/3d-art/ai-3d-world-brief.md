# AI design-brief prompt and reference-repo workflow for browser 3D worlds

- **Source:** [X post — Rubcraft FPV voxel world & prompt](https://x.com/thelazyluigi/status/2132220621794718096)
- **Source:** [X post — BaroviAstra from a D&D map](https://x.com/theLazyLuigi/status/2131795643161252294)
- **Source:** [LazyLuigi/Rubcraft](https://github.com/LazyLuigi/Rubcraft) (`PROMPT.md`, `README.md`)
- **Source:** [LazyLuigi/BaroviAstra](https://github.com/LazyLuigi/BaroviAstra) (`README.md`, `docs/ARCHITECTURE.md`)
- **Author:** @thelazyluigi
- **License note:** No license file in upstream repos; distilled from concepts and public posts without copying code verbatim.
- **Date added:** 2026-12-20

## Summary

Direct AI coding agents to build rich, playable browser 3D worlds by writing a structured, sensory-first design brief (`PROMPT.md`) paired with concrete visual references (an opening-frame composition image or a 2D map) and explicit technical, performance, and camera constraints. Ground world scale, landmark coordinates, rendering stack, and automated visual/frame-time checks upfront so the agent builds a cohesive interactive world rather than a disconnected tech demo.

## Technique

1. **Anchor with a visual reference and a hero opening shot.** Supply either a reference image of the opening frame (composition, foreground framing, midground landmark, background focal point) or a 2D top-down map with pixel-to-meter coordinate mapping. Describe the opening shot concretely—what frames each corner, what sits at the viewer's feet, what sits across the water, and what beckons in the distance—and specify that it must be real 3D geometry you can walk behind.
2. **Define world scale, determinism, and exploration affordances.** State exact physical dimensions (e.g., 210 km × 210 km procedural world or a 13 km × 8.4 km mapped valley), require deterministic coordinate-based generation (approaching a landmark from any direction produces the same terrain), and list concrete player capabilities: movement modes (walk, swim, fly, speed boost), controls (keyboard, mouse, touch, HUD hide shortcut), local persistence, and discovery tools (Travel Journal, Wildlife Guide, map pins).
3. **Specify biome variety and concrete content counts.** Avoid vague requests like "make it feel alive." Name the distinct biomes (orchards, marshes, dunes, canyons, alpine peaks) and give concrete budgets—number of landmarks, animated animal species, ambient micro-fauna (bees, dragonflies, lizards), and region-specific skylines and color palettes.
4. **Lock down the rendering stack and visual invariants.** Explicitly name the engine version and APIs (e.g., Three.js WebGPU/TSL with WebGL 2 fallback), key visual effects (contact shadows, light shafts, planar wave-distorted reflections, GTAO, subtle bloom, crisp AA), physical rules (roofs block rain), and color grading (biome-blended 3D `.cube` LUTs).
5. **State performance and motion constraints explicitly.** Call out visual artifacts you refuse to accept (e.g., single-LOD terrain so ridgelines never pop or flicker), name required GPU strategies (meshlet/instanced batching, hidden-geometry culling, buffer reuse, flight-path terrain preloading), and mandate frame-time verification during the fastest camera crossings.
6. **Choreograph a continuous, scrubbable cinematic route.** Describe a single-shot FPV tour with exact distance, duration, landmark sequence, and flight feel (stay low, accelerate over terrain, bank into turns, steady horizon on dive pull-out, no cuts or teleports, depth-aware motion blur). Require a scrubbable real-time player with chapters, pause, fullscreen, and deterministic weather at every timestamp, plus URL query parameters (`?t=`, `?route=`) for reproducible inspection.
7. **Ship reproducible verification and standalone builds.** Structure the repo with headless browser checks (capturing reference timestamps/stills, measuring frame intervals, validating offline single-file builds) and a reference architecture doc so subsequent iterations or agents can extend the world without regressions.

## Brief structure template

Original template distilling the pattern for `PROMPT.md`:

```markdown
# <Project Name> — Design Brief

## Goal & Hero Hook
- Genre, browser target, and dual mode (free exploration + cinematic FPV tour).
- Core promise: if you can see a distant peak or landmark, you can fly there and interact with it.

## 1. Opening Shot (with Reference Image or Map)
- Foreground framing, midground hero subject, background focal point, water/ground detail.
- Coordinate system & map-to-meter scale (if working from a 2D map).
- Rule: full 3D geometry that holds up from every angle.

## 2. World Scale, Biomes & Content Budgets
- World bounds and deterministic coordinate generation.
- Player controls (keyboard, mouse, touch, HUD toggle) and persistence.
- Named biomes, landmark count, wildlife/ambient creature budgets, discovery UI.

## 3. Rendering Stack, Lighting & Weather
- Engine/API target and fallback.
- Required passes (shadows, volumetric shafts, reflections, AO, bloom, LUTs).
- Weather transitions, physical occlusion rules (e.g., roofs stop rain).

## 4. Performance & Streaming Constraints
- Anti-popping rules, culling/pooling strategies, flight-path preloading.
- Profiling requirement on worst-case high-speed crossings.

## 5. Continuous FPV Tour & Scrubbable Player
- Route distance, duration, landmark beat sheet, camera banking/momentum feel.
- Chapters, pause/resume, scrubbable deterministic timeline, URL seek params.
```

- note: Providing a working reference repo alongside `PROMPT.md` lets an AI agent reuse proven modules (such as deterministic timelines, depth-aware fog, audio synthesis, or headless still-capture scripts) instead of reinventing infrastructure from scratch.

## Gotchas

- **Vague atmosphere prompts yield generic output:** Saying "good lighting and weather" produces flat defaults; specifying concrete visual beats ("sunlight filters through cherry blossoms onto waterfall mist", "rain stops under player-built roofs") gives the agent testable acceptance criteria.
- **Missing performance guardrails:** Without explicit frame-time checks and preloading rules, AI-generated 3D worlds often stutter during fast camera flights or pop geometry at chunk boundaries.
- **Unanchored map proportions:** When building from a 2D map without elevation data, explicitly define the origin pixel, axis directions (e.g., north = `-Z`, east = `+X`), and meters-per-pixel scale so landmarks, rivers, and roads stay aligned.

## Related

- [Seekable cinematic timelines for browser 3D](seekable-3d-timelines.md)
- [Papercraft pop-up dioramas in three.js](papercraft-diorama-threejs.md)
- [LazyLuigi rendering tricks (BLACK SAND, BaroviAstra, Rubcraft)](../optimization/lazyluigi-rendering-tricks.md)
