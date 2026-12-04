---
name: poisson-disk-sampling
description: Use when scattering points (trees, rocks, loot, spawns) so each one stays at least r apart, without the clumps of pure random or the regularity of a grid, via Bridson’s Poisson disk algorithm.
---

# Poisson disk sampling (Bridson, 2007)

Doc: https://github.com/rzzo/merlin-stack/blob/master/docs/game-dev/procedural-generation/poisson-disk-sampling.md

Every point stays at least `r` from the others. A background grid with cell size `r / √2` (at most one point per cell) makes the neighbor check cheap.

## Recipe (from the source)

1. Grid cell = `r / √2`
2. Pick a random active point
3. Try 30 spots between `r` and `2r`
4. Too close to anyone? Reject
5. Nothing fits? Retire the point

On-screen snippet (`poisson.gd`):

```gdscript
cell = r / sqrt(2) # max 1 point per cell
while active:
  p = active.pick_random()
  for i in 30:
    c = p + random_dir() * randf_range(r, 2*r)
    if far_from_all(c, r): add(c); break
  else: active.erase(p)
```

note: GDScript has no `for`/`else`. That `else` means “the loop never broke” (Python style). `random_dir()`, `far_from_all`, and `add` are not defined on screen.

## A small working version

note: not from the video. Same recipe, with a `found` flag and a neighbour-cell check.

```gdscript
# note: working GDScript, not the on-screen snippet
func poisson_disk(r: float, area: Rect2, k: int = 30) -> PackedVector2Array:
	var cell := r / sqrt(2.0)
	var cols := max(int(ceil(area.size.x / cell)), 1)
	var rows := max(int(ceil(area.size.y / cell)), 1)
	var grid: Array = []
	grid.resize(cols * rows)
	grid.fill(0)
	var points := PackedVector2Array()
	var active: Array[int] = []
	var p0 := Vector2(area.position.x + randf() * area.size.x, area.position.y + randf() * area.size.y)
	points.append(p0)
	active.append(0)
	grid[_cell_i(p0, area, cell, cols)] = 1
	while not active.is_empty():
		var ai := randi() % active.size()
		var p: Vector2 = points[active[ai]]
		var found := false
		for _i in k:
			var c: Vector2 = p + Vector2.from_angle(randf() * TAU) * randf_range(r, 2.0 * r)
			if not area.has_point(c):
				continue
			if _far(c, r, area, cell, cols, rows, grid, points):
				points.append(c)
				active.append(points.size() - 1)
				grid[_cell_i(c, area, cell, cols)] = points.size()
				found = true
				break
		if not found:
			active.remove_at(ai)
	return points
```

`_cell_i` and `_far` (a 5×5 neighbour walk, reject if `distance < r`) are in the doc.

## Gotchas

- Do not paste the `for`/`else` snippet into a Godot script as-is.
- `far_from_all` should look at nearby grid cells, not every point, if you want the linear-time behaviour described.
- Seed `active` with at least one in-bounds point.
