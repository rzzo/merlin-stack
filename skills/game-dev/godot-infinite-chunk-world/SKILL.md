---
name: godot-infinite-chunk-world
description: Use when building an endless procedurally generated 2D top-down world in Godot (TileMapLayer) that loads and unloads chunks around the player from seeded noise, with no saved map data.
---

# Infinite chunked 2D world in Godot

Doc: https://github.com/rzzo/merlin-stack/blob/master/docs/game-dev/procedural-generation/wfc-caves-infinite-world.md

Four words: CUT, ASK, PAINT, FORGET. Same seed, same noise, same world; nothing is saved.

## Steps

1. **CUT** the world into chunks. One chunk = 16 tiles x 16 px = 256 px.

```gdscript
func world_to_chunk(pos: Vector2) -> Vector2i:
	var size = float(TILE * CHUNK) # 256 px
	return Vector2i(floori(pos.x / size),
					floori(pos.y / size))
```

2. **ASK** the noise for a number per cell and map it to a ground type: low is water, a thin band just above water is sand (beach), very high is rock, the rest is a biome.

```gdscript
var h = height.get_noise_2d(cell.x, cell.y)
if h < -0.35: return DEEP_WATER
if h < -0.12: return WATER
if h < -0.07: return SAND
if h > 0.45: return ROCK
return biome(t, m)      # part 2!
```

3. **PAINT** each cell of a newly needed chunk on the TileMapLayer.

```gdscript
for y in CHUNK:
	for x in CHUNK:
		var cell = c * CHUNK + Vector2i(x, y)
		var g = terrain.ground_at(cell)
		ground.set_cell(cell, 0, Vector2i(g, 0))
```

4. **FORGET** chunks that are too far away: erase their cells. Only 25 chunks exist at once.

```gdscript
for c in _loaded.keys():
	if absi(c.x - center.x) > LOAD_RADIUS + 1 \
	or absi(c.y - center.y) > LOAD_RADIUS + 1:
		unload_chunk(c) # erase its cells
```

5. Each time the player's chunk changes, load the missing chunks within `LOAD_RADIUS` and run FORGET.

## Gotchas

- Unload at `LOAD_RADIUS + 1`, one chunk wider than you load, so the edge doesn't flicker.
- Use `floori` on the division, not truncation, or negative positions map to the wrong chunk.
- note: 25 chunks is 5 x 5, i.e. `LOAD_RADIUS = 2`; the source doesn't show the constant.
- note: `biome(t, m)` is left for a part 2 (presumably temperature and moisture noise); return a default tile until you add biomes.
