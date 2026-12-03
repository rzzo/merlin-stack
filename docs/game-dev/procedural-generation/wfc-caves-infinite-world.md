# Grid procedural generation: Wave Function Collapse, cellular automata caves, infinite chunked world (Godot)

- **Source:** [Instagram post: Wave Function Collapse](https://www.instagram.com/kordgamedev/reel/Dfsw0GJkehp/)
- **Source:** [Instagram post: procedural cave](https://www.instagram.com/kordgamedev/reel/DeiFsG6GH4f/)
- **Source:** [Instagram post: infinite 2D top-down world](https://www.instagram.com/kordgamedev/reel/DgLqV2tFCR0/)
- **Source:** [@kordgamedev](https://www.instagram.com/kordgamedev/)
- **Author:** kord game dev (@kordgamedev)
- **Posted:** 2026-11-13 (WFC), 2026-10-15 (cave), 2026-11-25 (infinite world)
- **Date added:** 2026-12-03

## Summary

Three short Godot lessons on making grid maps from rules and noise: Wave Function Collapse solves a tile map like a sudoku, cellular automata smooth random noise into caves, and a chunk system builds an endless world from seeded noise.
Nothing is hand-designed or saved; the same seed always gives the same map.

## 1. Wave Function Collapse

From the WFC video (concept only, no code shown):

1. Every tile starts with every option. The demo has 4: water, sand, grass, forest.
2. Adjacency rules: water touches sand, sand touches grass, never water and forest.
3. Pick (collapse) a tile; its neighbours instantly lose the options the rules no longer allow.
4. Always solve the tile with the fewest options left next.
5. If a tile reaches 0 options (a contradiction), undo a few steps and try again.
6. A new seed gives a new map (seeds 9, 15 and 1 shown).

On screen: "THIS MAP SOLVES ITSELF LIKE A SUDOKU" and "New seed, new map. Bad North and Townscaper use this idea."

## 2. Cellular automata caves

1. Fill the map with random noise: walls 47% random (seeds 11, 42, 77, 1337, 2024 shown).
2. Each cell counts its 8 neighbours. More than 4 walls: wall. Fewer than 4: floor. Exactly 4: unchanged.
3. Run the rule over the whole map 5 times. The noise melts into caves.

"It's called cellular automata. About ten lines of code." `cave.gd`:

```gdscript
func smooth(map):
	var new_map = map.duplicate(true)
	for x in W:
		for y in H:
			var n = count_walls(map, x, y)
			if n > 4: new_map[x][y] = WALL
			elif n < 4: new_map[x][y] = FLOOR
	return new_map
```

## 3. Infinite 2D top-down world (Godot)

Four words: **CUT, ASK, PAINT, FORGET.** One chunk = 16 tiles x 16 px = 256 px. Only 25 chunks exist at once. Same seed, same noise, same world; nothing is saved.

**CUT**: world position to chunk (`world.gd`):

```gdscript
func world_to_chunk(pos: Vector2) -> Vector2i:
	var size = float(TILE * CHUNK) # 256 px
	return Vector2i(floori(pos.x / size),
					floori(pos.y / size))
```

**ASK**: cell to noise number to ground type (`terrain.gd`). Low numbers are water, a thin band right above water is beach, very high is mountain, everything else is a biome (part 2, not covered):

```gdscript
var h = height.get_noise_2d(cell.x, cell.y)
if h < -0.35: return DEEP_WATER
if h < -0.12: return WATER
if h < -0.07: return SAND
if h > 0.45: return ROCK
return biome(t, m)      # part 2!
```

**PAINT**: write the chunk's cells to a TileMapLayer (`world.gd`):

```gdscript
for y in CHUNK:
	for x in CHUNK:
		var cell = c * CHUNK + Vector2i(x, y)
		var g = terrain.ground_at(cell)
		ground.set_cell(cell, 0, Vector2i(g, 0))
```

**FORGET**: erase chunks that are too far away (`world.gd`). The `+ 1` keeps the edge from flickering:

```gdscript
for c in _loaded.keys():
	if absi(c.x - center.x) > LOAD_RADIUS + 1 \
	or absi(c.y - center.y) > LOAD_RADIUS + 1:
		unload_chunk(c) # erase its cells
```

On-screen summary: "1 CUT: floor(pos / 256) = chunk / 2 ASK: noise.get_noise_2d(x, y) / 3 PAINT: layer.set_cell(cell, 0, tile) / 4 FORGET: erase chunks too far / 5 same seed = same world".

## Gotchas

- WFC: pick the lowest-option tile next, or contradictions pile up. Keep an undo history to back out of 0-option states.
- Caves: write into a copy of the map (`map.duplicate(true)`), not the map you're reading, or the rule feeds on its own output mid-pass.
- Chunks: unload with a margin (`LOAD_RADIUS + 1`) wider than the load radius, so chunks at the edge don't load and unload every frame.
- note: 25 chunks at once is a 5 x 5 square, i.e. `LOAD_RADIUS` of 2 around the player's chunk. The constant's value isn't shown.
- note: `count_walls`, `TILE`, `CHUNK`, `LOAD_RADIUS`, `unload_chunk` and the noise setup are referenced but not shown. The creator offers the full project by comment.

## Related

- [Platformer jump gravity tricks](../game-feel/platformer-gravity-tricks.md) (same creator)
- Skills: `wave-function-collapse`, `cellular-automata-caves`, `godot-infinite-chunk-world`
