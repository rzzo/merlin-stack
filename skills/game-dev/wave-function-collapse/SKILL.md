---
name: wave-function-collapse
description: Use when generating a tile map, level or layout from adjacency rules (which tiles may touch which), e.g. terrain like water, sand, grass, forest, or towns and dungeons, with Wave Function Collapse: lowest-options-first collapse, propagation, and backtracking on contradictions.
---

# Wave Function Collapse

Doc: https://github.com/rzzo/merlin-stack/blob/master/docs/game-dev/procedural-generation/wfc-caves-infinite-world.md

The map solves itself like a sudoku.

## Steps

1. **Every tile starts with every option** (e.g. water, sand, grass, forest).
2. **Write adjacency rules**, e.g. water touches sand, sand touches grass, never water and forest.
3. **Collapse one tile** to a single option, picked with the seeded random generator.
4. **Propagate:** its neighbours instantly lose every option the rules no longer allow, and so on outward while anything changes.
5. **Always solve the tile with the fewest options left next.**
6. **On a contradiction** (a tile with 0 options), undo a few steps and try again.
7. Repeat until every tile has one option. A new seed gives a new map.

note: steps 8 to 10 are implementation advice, not from the source.

8. Store each cell's options as a bitmask; propagation is an AND with the union of what each neighbour allows.
9. Break ties among lowest-option cells randomly (seeded), or maps get a directional bias.
10. Keep an undo stack of (cell, previous masks) snapshots per collapse so backtracking is cheap.

## Gotchas

- Not picking the lowest-option tile first leads to many more contradictions.
- Without backtracking, a contradiction leaves holes in the map.
- Bad North and Townscaper use this idea.
