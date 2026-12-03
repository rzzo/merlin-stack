---
name: cellular-automata-caves
description: Use when generating organic 2D cave or dungeon maps from random noise with a cellular automata smoothing rule (4-5 rule), e.g. for roguelikes or platformers; includes a GDScript smoothing pass.
---

# Cellular automata caves

Doc: https://github.com/rzzo/merlin-stack/blob/master/docs/game-dev/procedural-generation/wfc-caves-infinite-world.md

One rule plus random noise gives endless caves.

## Steps

1. **Fill the map with seeded random noise:** each cell is a wall with 47% chance.
2. **Smooth:** each cell counts its 8 neighbours. More than 4 walls becomes wall, fewer than 4 becomes floor, exactly 4 stays unchanged.
3. **Run the smoothing pass over the whole map 5 times.**
4. Change the seed for a new cave.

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

## Gotchas

- Read from the old map and write into a copy (`map.duplicate(true)`). Updating in place makes the rule see its own half-finished output.
- note: `count_walls` isn't shown in the source. A common choice is to count out-of-bounds neighbours as walls, which closes the map's border.
- note: the result can contain disconnected pockets. Flood-fill from one floor cell and fill or connect the rest if every area must be reachable.
