# merlin-stack

Reference docs and reusable agent skills, distilled from public sources (videos, blog posts, X posts). The skills work in any agent harness that reads `SKILL.md` files, such as Claude Code and Codex.

## Skills

| Skill | Category | What it does | Doc |
|---|---|---|---|
| illustrator-liquid-bridge | graphic-design/illustrator | Live liquid/morphing bridge between shapes: compound path plus two Offset Path effects. | [illustrator-liquid-bridge](https://github.com/rzzo/merlin-stack/blob/master/docs/graphic-design/illustrator/illustrator-liquid-bridge.md) |
| illustrator-appearance-text-effects | graphic-design/illustrator | Editable gradient, extruded, or ellipse-badge type in the Appearance panel (no outlines). | [illustrator-appearance-text-effects](https://github.com/rzzo/merlin-stack/blob/master/docs/graphic-design/illustrator/illustrator-appearance-text-effects.md) |
| illustrator-blend-along-path | graphic-design/illustrator | Blend colored shapes along a drawn curve (Replace Spine, specified steps). | [illustrator-blend-along-path](https://github.com/rzzo/merlin-stack/blob/master/docs/graphic-design/illustrator/illustrator-blend-along-path.md) |
| illustrator-shape-builder-circle-logo | graphic-design/illustrator | Circular letterform badges from a line grid, two ellipses, and Shape Builder. | [illustrator-shape-builder-circle-logo](https://github.com/rzzo/merlin-stack/blob/master/docs/graphic-design/illustrator/illustrator-shape-builder-circle-logo.md) |
| illustrator-halftone-effect | graphic-design/illustrator | Dotted halftone edge: Radial Blur, Rasterize, Color Halftone. | [illustrator-halftone-effect](https://github.com/rzzo/merlin-stack/blob/master/docs/graphic-design/illustrator/illustrator-halftone-effect.md) |
| illustrator-grain-texture | graphic-design/illustrator | Recolorable stippled grain on a shape via an opacity mask and Grain. | [illustrator-grain-texture](https://github.com/rzzo/merlin-stack/blob/master/docs/graphic-design/illustrator/illustrator-grain-texture.md) |
| photoshop-dual-lighting | graphic-design/photoshop | Split-color lighting: hide the red channel on a duplicate, mask, feather a gradient. | [photoshop-dual-lighting](https://github.com/rzzo/merlin-stack/blob/master/docs/graphic-design/photoshop/photoshop-dual-lighting.md) |
| photoshop-grass-edge-text | graphic-design/photoshop | Grassy letter edges: stroke a work path with a jittered grass brush. | [photoshop-grass-edge-text](https://github.com/rzzo/merlin-stack/blob/master/docs/graphic-design/photoshop/photoshop-grass-edge-text.md) |
| brand-nouns | graphic-design/branding | Logo workflow adapted from Allan Peters' *Logos That Last*: brand noun lists, combined sketches, grid-built marks, finalist review, identity development. | [SKILL.md](skills/graphic-design/brand-nouns/SKILL.md) |
| css-bevel-corners | web-design/css-effects | Create diagonal CSS bevels with `corner-shape`, including 3D-style edges and angled cuts. | [bevel-corners](https://github.com/rzzo/merlin-stack/blob/master/docs/web-design/css-effects/bevel-corners.md) |
| ambient-scene-motion | web-design/css-effects | Subtle living-scene ambient motion for footers, heroes, and quiet surfaces: creative motif menu, layered scenery, non-syncing micro-motion, gentle pointer parallax, legible text zones, reduced-motion fallback. | [ambient-scene-motion](https://github.com/rzzo/merlin-stack/blob/master/docs/web-design/css-effects/ambient-scene-motion.md) |
| table-row-actions | web-design/ui-patterns | Fit many table-row actions: icons, at most 3 primaries, overflow menu, tooltips. | [table-row-actions](https://github.com/rzzo/merlin-stack/blob/master/docs/web-design/ui-patterns/table-row-actions.md) |
| ui-button-design | web-design/ui-patterns | Button padding 32/18 px and 16 pt type, plus a colored shadow formula. | [ui-button-design](https://github.com/rzzo/merlin-stack/blob/master/docs/web-design/ui-patterns/ui-button-design.md) |
| soft-ui-shadows | web-design/ui-patterns | Neumorphic cards: matching fill, dark down-right shadow, white up-left highlight. | [soft-ui-shadows](https://github.com/rzzo/merlin-stack/blob/master/docs/web-design/ui-patterns/soft-ui-shadows.md) |
| date-craft | web-design/ui-patterns | Date and time input: parse what people type and echo it in words, no ambiguous 01/02, days counted in the user's zone, range preview and presets, zoned times, self-updating relative labels. | [date-craft](https://github.com/rzzo/merlin-stack/blob/master/docs/web-design/ui-patterns/date-craft.md) |
| eight-point-grid-spacing | web-design/layout | 8-point spacing system, plus list keylines and 16 px row padding. | [eight-point-grid-spacing](https://github.com/rzzo/merlin-stack/blob/master/docs/web-design/layout/eight-point-grid-spacing.md) |
| hsl-color-scheme | web-design/color | Build a palette from one color: HSL lightness steps of 10 and a fixed hue offset. | [hsl-color-scheme](https://github.com/rzzo/merlin-stack/blob/master/docs/web-design/color/hsl-color-scheme.md) |
| ui-gradients | web-design/color | Natural UI gradients: analogous/mono mixes, expanded stops, light at the top, no body-text gradients. | [ui-gradients](https://github.com/rzzo/merlin-stack/blob/master/docs/web-design/color/ui-gradients.md) |
| design-taste-frontend | web-design/ux-process | Taste Skill 2.6 method: art direction from the brief, one layout direction, plain copy, phone recomposition, local browser check. | [taste-skill-2-6](https://github.com/rzzo/merlin-stack/blob/master/docs/web-design/ux-process/taste-skill-2-6.md) |
| taste-copywriting | web-design/ux-process | Plain-language website and UI copy: clear hero, moved detail, action labels, errors, findings; no invented claims. | [taste-skill-2-6](https://github.com/rzzo/merlin-stack/blob/master/docs/web-design/ux-process/taste-skill-2-6.md) |
| layered-design-tokens | web-design/ux-process | Four-layer colour tokens (Foundations, Theme, Tokens, Layers), scoped job-based tokens, elevation styles, type scale with a trimmed set, contrast and naming rules. | [layered-design-tokens](https://github.com/rzzo/merlin-stack/blob/master/docs/web-design/ux-process/layered-design-tokens.md) |
| agent-figma-design-system | web-design/ux-process | Agent-driven product design in Figma: token-only colours, one rule file with reasons, blocks named from real screens, audit after every batch, corrections as permanent rules. | [agent-figma-design-system](https://github.com/rzzo/merlin-stack/blob/master/docs/web-design/ux-process/agent-figma-design-system.md) |
| layered-depth-controls | web-design/ui-patterns | Depth on buttons and a toggle from stacked small shadows: 1 px rings, inner highlights, low-opacity drop shadows; exact recipes and CSS. | [layered-depth-controls](https://github.com/rzzo/merlin-stack/blob/master/docs/web-design/ui-patterns/layered-depth-controls.md) |
| figma-isometric-hero-streams | web-design/css-effects | Figma hero background: blurred noisy colour blobs, isometric grid, mirrored gradient streams, isometric 3D icon. | [figma-isometric-hero-streams](https://github.com/rzzo/merlin-stack/blob/master/docs/web-design/css-effects/figma-isometric-hero-streams.md) |
| pixel-art-basics | game-dev/pixel-art | Pixel art fundamentals: 1:1 sources, whole-number nearest scaling, no mixels, palettes and dither instead of alpha, whole-pixel snapping. | [pixel-art-scaling](https://github.com/rzzo/merlin-stack/blob/master/docs/game-dev/pixel-art/pixel-art-scaling.md) |
| pixel-particle-effects | game-dev/pixel-art | Code-made pixel VFX: pixel snapping, short palettes, dither fades, additive glow layer, render-look-refine loop (pixelfx). | [pixelfx-code-pixel-effects](https://github.com/rzzo/merlin-stack/blob/master/docs/game-dev/pixel-art/pixelfx-code-pixel-effects.md) |
| sprite-stacking | game-dev/pixel-art | Fake 3D objects from stacked flat pixel slices. | [sprite-stacking](https://github.com/rzzo/merlin-stack/blob/master/docs/game-dev/pixel-art/sprite-stacking.md) |
| top-down-tall-grass | game-dev/pixel-art | Top-down grass the player wades through: y-sort, wading cut, spring lean, trample and regrow. | [interactive-tall-grass](https://github.com/rzzo/merlin-stack/blob/master/docs/game-dev/pixel-art/interactive-tall-grass.md) |
| pixel-art-seasonal-snow | game-dev/pixel-art | Winter from summer pixel art: baked per-pixel snow stages, freezing water, landing snowfall. | [seasonal-snow](https://github.com/rzzo/merlin-stack/blob/master/docs/game-dev/pixel-art/seasonal-snow.md) |
| wave-function-collapse | game-dev/procedural-generation | Tile maps from adjacency rules: lowest-options-first collapse, propagation, backtracking. | [wfc-caves-infinite-world](https://github.com/rzzo/merlin-stack/blob/master/docs/game-dev/procedural-generation/wfc-caves-infinite-world.md) |
| cellular-automata-caves | game-dev/procedural-generation | Caves from 47% noise and a 4-neighbour smoothing rule run 5 times (GDScript). | [wfc-caves-infinite-world](https://github.com/rzzo/merlin-stack/blob/master/docs/game-dev/procedural-generation/wfc-caves-infinite-world.md) |
| godot-infinite-chunk-world | game-dev/procedural-generation | Endless seeded 2D world in Godot: cut, ask, paint, forget chunks on a TileMapLayer. | [wfc-caves-infinite-world](https://github.com/rzzo/merlin-stack/blob/master/docs/game-dev/procedural-generation/wfc-caves-infinite-world.md) |
| poisson-disk-sampling | game-dev/procedural-generation | Scatter points at least r apart (Bridson, 2007) for trees, rocks, loot, or spawns. | [poisson-disk-sampling](https://github.com/rzzo/merlin-stack/blob/master/docs/game-dev/procedural-generation/poisson-disk-sampling.md) |
| platformer-jump-gravity | game-dev/game-feel | Less floaty jumps: heavier fall, early-release cut, apex hang (GDScript). | [platformer-gravity-tricks](https://github.com/rzzo/merlin-stack/blob/master/docs/game-dev/game-feel/platformer-gravity-tricks.md) |
| billboard-card-trees | game-dev/3d-art | Stylized round trees from camera-facing leaf cards, an inner blob and a gradient. | [billboard-card-trees](https://github.com/rzzo/merlin-stack/blob/master/docs/game-dev/3d-art/billboard-card-trees.md) |
| blender-low-poly-rocks | game-dev/3d-art | Low-poly rocks from a cube with knife cut-through, face fill, bevels and triangulate. | [blender-low-poly-rocks](https://github.com/rzzo/merlin-stack/blob/master/docs/game-dev/3d-art/blender-low-poly-rocks.md) |
| threejs-papercraft-diorama | game-dev/3d-art | Pop-up papercraft dioramas in three.js: matte cardstock, world-tinted soft shadows, tilt-shift macro lens. | [papercraft-diorama-threejs](https://github.com/rzzo/merlin-stack/blob/master/docs/game-dev/3d-art/papercraft-diorama-threejs.md) |
| seekable-3d-timelines | game-dev/3d-art | Scrubbable browser 3D timelines: pure playhead weather/surface curves, analytical wind integrals, separate continuous motion clock. | [seekable-3d-timelines](https://github.com/rzzo/merlin-stack/blob/master/docs/game-dev/3d-art/seekable-3d-timelines.md) |
| ai-3d-world-brief | game-dev/3d-art | Structured PROMPT.md design brief + reference-repo workflow for guiding AI agents to build playable browser 3D worlds. | [ai-3d-world-brief](https://github.com/rzzo/merlin-stack/blob/master/docs/game-dev/3d-art/ai-3d-world-brief.md) |
| nvidia-simready-assets | game-dev/3d-art | Find a prop in NVIDIA SimReady Assets (CC BY 4.0) via the folder index, download only that USD asset, convert it in Blender to GLB for Godot or Three.js, and record attribution. | [nvidia-simready-assets](https://github.com/rzzo/merlin-stack/blob/master/docs/game-dev/3d-art/nvidia-simready-assets.md) |
| 3d-model-anything | game-dev/3d-art | iPhone LiDAR room scan to an editable Three.js room: export the bundle, convert and measure, model from scan and photo evidence, compare matched-camera renders, keep scans private. | [3d-model-anything](https://github.com/rzzo/merlin-stack/blob/master/docs/game-dev/3d-art/3d-model-anything.md) |
| blender-stylized-vfx-nodes | game-dev/vfx | Stylized Blender VFX: Scene Time easing, thresholded noise masks, age attribute, swirls. | [blender-stylized-vfx-nodes](https://github.com/rzzo/merlin-stack/blob/master/docs/game-dev/vfx/blender-stylized-vfx-nodes.md) |
| volumetric-fog-light-shafts | game-dev/vfx | Terrain-hugging ground fog from a baked height/shelter map plus 8-sample ray-bounded volumetric light shafts. | [volumetric-fog-light-shafts](https://github.com/rzzo/merlin-stack/blob/master/docs/game-dev/vfx/volumetric-fog-light-shafts.md) |
| baked-flow-fire-atlas | game-dev/vfx | Offline 2D flow-sim fire baked as linear heat + signed velocity in an 8x8 atlas with dual-direction flow-advected blending. | [baked-flow-fire-atlas](https://github.com/rzzo/merlin-stack/blob/master/docs/game-dev/vfx/baked-flow-fire-atlas.md) |
| unity-occlusion-culling | game-dev/optimization | Set up and bake Unity occlusion culling on top of frustum culling. | [unity-frustum-occlusion-culling](https://github.com/rzzo/merlin-stack/blob/master/docs/game-dev/optimization/unity-frustum-occlusion-culling.md) |
| depth-aware-upscaling | game-dev/optimization | Upscale 720p/1080p fog, reflections, AO, or bloom to 4K with log depth in alpha and a 4-neighbor depth-weighted filter. | [depth-aware-upscaling](https://github.com/rzzo/merlin-stack/blob/master/docs/game-dev/optimization/depth-aware-upscaling.md) |
| godot-mixed-res-gpu-lod | game-dev/optimization | Godot RenderingDevice mixed-resolution passes, single-pass GPU compute culling into 3 LOD tiers, and 9-slab convex-hull depth impostors. | [godot-mixed-res-gpu-lod](https://github.com/rzzo/merlin-stack/blob/master/docs/game-dev/optimization/godot-mixed-res-gpu-lod.md) |
| nano-code2video | creative-coding/code2video | Lean, deterministic procedural video from code (Blender, Three.js, moderngl/GLSL, Python 2D/Manim, C++, synced audio): shot tables, shared helpers, one render path, contact-sheet look-dev and QA. | [nano-code2video](https://github.com/rzzo/merlin-stack/blob/master/docs/creative-coding/code2video/nano-code2video.md) |
| genealogy-research | research/genealogy | Unified GPS genealogy workflow: A–D grading, open archival APIs, 15 brick-wall playbooks, 4-method diplomatic handwriting reading, GEDCOM 5.5.1 validation with 110-year living redaction, and offline HTML atlas builder. | [genealogy-research](https://github.com/rzzo/merlin-stack/blob/master/docs/research/genealogy/genealogy-research.md) |

## Docs

Each doc in `docs/<category>/<topic>/` covers one source or one closely related set, and links to the originals. [INDEX.md](INDEX.md) lists them all.

Categories: creative-coding (topics: code2video), game-dev (topics: pixel-art, procedural-generation, game-feel, vfx, optimization, 3d-art), graphic-design (topics: illustrator, photoshop, branding, reference), research (topics: genealogy), web-design (topics: css-effects, ui-patterns, layout, color, typography, icons, ux-process).

## Install

```bash
git clone https://github.com/rzzo/merlin-stack
cp -R merlin-stack/skills/*/* ~/.claude/skills/   # Claude Code
cp -R merlin-stack/skills/*/* ~/.codex/skills/    # Codex
```

## Credit

All content is summarized from public sources, and each doc links to its original. Credit and rights belong to the original authors.

## License

[MIT](LICENSE)
