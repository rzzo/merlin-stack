---
name: ai-3d-world-brief
description: Use when writing a design-brief prompt (PROMPT.md) and reference-repo setup to guide an AI coding agent in building a playable, high-craft browser 3D world or interactive FPV flythrough without generic defaults or streaming hitches.
---

# AI design-brief prompt + reference-repo workflow for browser 3D worlds

Doc: https://github.com/rzzo/merlin-stack/blob/master/docs/game-dev/3d-art/ai-3d-world-brief.md
Credit: @thelazyluigi ([Rubcraft PROMPT.md](https://github.com/LazyLuigi/Rubcraft), [BaroviAstra](https://github.com/LazyLuigi/BaroviAstra), [X post 1](https://x.com/thelazyluigi/status/2132220621794718096), [X post 2](https://x.com/theLazyLuigi/status/2131795643161252294))

## Steps

1. **Lead with a concrete visual reference and opening shot.** Pair `PROMPT.md` with either a hero opening-frame reference image or a 2D top-down map. Describe every plane of the opening composition (foreground framing, midground hero landmark, ground/water detail at the viewer's feet, distant focal point) and mandate full 3D geometry that looks great from behind as well.
2. **Pin down coordinate scale and determinism.** Define exact world size (e.g., 210 km procedural world or map pixel-to-meter scale with explicit origin and axis directions) and require deterministic coordinate generation so approaching any landmark from any direction yields identical terrain.
3. **Specify concrete content budgets and player affordances.** Replace vague wishes with countable targets:
   - Movement modes (walk, swim, fly, speed boost), keyboard/mouse/touch controls, HUD-hide shortcut, local save state.
   - Named biomes, landmark count, animated wildlife species, micro-fauna (insects/critters), and discovery UI (journal, wildlife guide, map pins).
4. **Lock down the rendering stack, atmosphere, and physical rules.** Name the target engine/API and fallback (e.g., Three.js WebGPU/TSL + WebGL 2 fallback), required passes (contact shadows, light shafts, planar wave reflections, AO, subtle bloom, biome-blended 3D `.cube` LUTs), and physical invariants (e.g., roofs stop rain).
5. **State non-negotiable performance and streaming rules.** Name the visual glitches to eliminate (e.g., no terrain LOD ridge popping), require GPU batching/culling/buffer reuse and flight-path terrain preloading, and require frame-time profiling during the fastest camera crossings.
6. **Choreograph a continuous, scrubbable FPV tour.** Specify route length, duration, landmark beat sheet, camera banking/momentum feel (no cuts or teleports, depth-aware motion blur), chapters, pause/fullscreen, and a deterministic scrubbable timeline with URL seek parameters (`?t=`).
7. **Provide a working reference repo and automated checks when available.** Point to a clean reference repo for reusable infrastructure (deterministic timelines, depth-aware fog, headless screenshot/perf verification scripts, single-file offline builds) so the agent focuses effort on the new world rather than boilerplate.

## Gotchas

- Abstract adjectives ("cinematic lighting", "immersive world") produce generic results; write observable visual acceptance criteria instead.
- If working from a 2D map without elevation data, explicitly state the origin pixel, axis conventions (e.g., north = `-Z`, east = `+X`), and meters-per-pixel scale upfront so roads, rivers, and landmarks align.
- Always require automated visual still capture at key timestamps and frame-time checks on high-speed segments to catch regressions early.
