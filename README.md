# merlin-stack

Reference docs and reusable agent skills, distilled from public sources (videos, blog posts, X posts). The skills work in any agent harness that reads `SKILL.md` files, such as Claude Code and Codex.

## Skills

| Skill | Category | What it does | Doc |
|---|---|---|---|
| css-bevel-corners | web-design | Create diagonal CSS bevels with `corner-shape`, including 3D-style edges and angled cuts. | [bevel-corners](https://github.com/rzzo/merlin-stack/blob/master/docs/web-design/css-effects/bevel-corners.md) |
| pixel-art-basics | game-dev/pixel-art | Pixel art fundamentals: 1:1 sources, whole-number nearest scaling, no mixels, palettes and dither instead of alpha, whole-pixel snapping. | [pixel-art-scaling](https://github.com/rzzo/merlin-stack/blob/master/docs/game-dev/pixel-art/pixel-art-scaling.md) |
| pixel-particle-effects | game-dev/pixel-art | Code-made pixel VFX: pixel snapping, short palettes, dither fades, additive glow layer, render-look-refine loop (pixelfx). | [pixelfx-code-pixel-effects](https://github.com/rzzo/merlin-stack/blob/master/docs/game-dev/pixel-art/pixelfx-code-pixel-effects.md) |
| sprite-stacking | game-dev/pixel-art | Fake 3D objects from stacked flat pixel slices. | [sprite-stacking](https://github.com/rzzo/merlin-stack/blob/master/docs/game-dev/pixel-art/sprite-stacking.md) |
| top-down-tall-grass | game-dev/pixel-art | Top-down grass the player wades through: y-sort, wading cut, spring lean, trample and regrow. | [interactive-tall-grass](https://github.com/rzzo/merlin-stack/blob/master/docs/game-dev/pixel-art/interactive-tall-grass.md) |
| pixel-art-seasonal-snow | game-dev/pixel-art | Winter from summer pixel art: baked per-pixel snow stages, freezing water, landing snowfall. | [seasonal-snow](https://github.com/rzzo/merlin-stack/blob/master/docs/game-dev/pixel-art/seasonal-snow.md) |
| wave-function-collapse | game-dev/procedural-generation | Tile maps from adjacency rules: lowest-options-first collapse, propagation, backtracking. | [wfc-caves-infinite-world](https://github.com/rzzo/merlin-stack/blob/master/docs/game-dev/procedural-generation/wfc-caves-infinite-world.md) |
| cellular-automata-caves | game-dev/procedural-generation | Caves from 47% noise and a 4-neighbour smoothing rule run 5 times (GDScript). | [wfc-caves-infinite-world](https://github.com/rzzo/merlin-stack/blob/master/docs/game-dev/procedural-generation/wfc-caves-infinite-world.md) |
| godot-infinite-chunk-world | game-dev/procedural-generation | Endless seeded 2D world in Godot: cut, ask, paint, forget chunks on a TileMapLayer. | [wfc-caves-infinite-world](https://github.com/rzzo/merlin-stack/blob/master/docs/game-dev/procedural-generation/wfc-caves-infinite-world.md) |
| platformer-jump-gravity | game-dev/game-feel | Less floaty jumps: heavier fall, early-release cut, apex hang (GDScript). | [platformer-gravity-tricks](https://github.com/rzzo/merlin-stack/blob/master/docs/game-dev/game-feel/platformer-gravity-tricks.md) |
| billboard-card-trees | game-dev/3d-art | Stylized round trees from camera-facing leaf cards, an inner blob and a gradient. | [billboard-card-trees](https://github.com/rzzo/merlin-stack/blob/master/docs/game-dev/3d-art/billboard-card-trees.md) |
| blender-low-poly-rocks | game-dev/3d-art | Low-poly rocks from a cube with knife cut-through, face fill, bevels and triangulate. | [blender-low-poly-rocks](https://github.com/rzzo/merlin-stack/blob/master/docs/game-dev/3d-art/blender-low-poly-rocks.md) |
| blender-stylized-vfx-nodes | game-dev/vfx | Stylized Blender VFX: Scene Time easing, thresholded noise masks, age attribute, swirls. | [blender-stylized-vfx-nodes](https://github.com/rzzo/merlin-stack/blob/master/docs/game-dev/vfx/blender-stylized-vfx-nodes.md) |
| unity-occlusion-culling | game-dev/optimization | Set up and bake Unity occlusion culling on top of frustum culling. | [unity-frustum-occlusion-culling](https://github.com/rzzo/merlin-stack/blob/master/docs/game-dev/optimization/unity-frustum-occlusion-culling.md) |

## Docs

Each doc in `docs/<category>/` (game-dev docs in `docs/game-dev/<topic>/`) covers one source or one closely related set, and links to the originals. [INDEX.md](INDEX.md) lists them all.

Categories: game-dev (topics: pixel-art, procedural-generation, game-feel, vfx, optimization, 3d-art), web-design.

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
