# Poisson disk sampling (Bridson, 2007)

- **Source:** [Instagram post](https://www.instagram.com/kordgamedev/reel/DgGgwgDDg7W/)
- **Source:** [@kordgamedev](https://www.instagram.com/kordgamedev/)
- **Author:** kord game dev (@kordgamedev)
- **Posted:** 2026-11-23
- **Date added:** 2026-12-04

## Summary

Pure random placement clumps and leaves gaps; a regular grid looks fake. Poisson disk sampling keeps every point at least `r` apart, which is why games use it for trees, rocks, loot, and spawns. Bridson’s 2007 algorithm “runs in linear time” by checking only nearby grid cells.

## Technique

**Poisson recipe** (as shown):

1. Grid cell = `r / √2`
2. Pick a random active point
3. Try 30 spots between `r` and `2r`
4. Too close to anyone? Reject
5. Nothing fits? Retire the point

“The grid makes the check instant: only look at nearby cells.” Each cell holds at most one point.

## On-screen code (`poisson.gd`)

```gdscript
cell = r / sqrt(2) # max 1 point per cell
while active:
  p = active.pick_random()
  for i in 30:
    c = p + random_dir() * randf_range(r, 2*r)
    if far_from_all(c, r): add(c); break
  else: active.erase(p)
```

note: GDScript has no `for`/`else`. The `else: active.erase(p)` is Python-style “ran the loop without breaking.” The snippet is a recipe, not a runnable script: `random_dir()`, `far_from_all`, and `add` are not defined on screen.

## A small working version

note: this is not from the video. It is a compact Bridson implementation that follows the recipe and avoids `for`/`else`. `far_from_all` only walks neighbouring grid cells.

```gdscript
# note: working GDScript, not the on-screen snippet
func poisson_disk(r: float, area: Rect2, k: int = 30) -> PackedVector2Array:
	var cell := r / sqrt(2.0)
	var cols := max(int(ceil(area.size.x / cell)), 1)
	var rows := max(int(ceil(area.size.y / cell)), 1)
	var grid: Array = []  # 0 = empty, else point index + 1
	grid.resize(cols * rows)
	grid.fill(0)
	var points := PackedVector2Array()
	var active: Array[int] = []

	var p0 := Vector2(
		area.position.x + randf() * area.size.x,
		area.position.y + randf() * area.size.y
	)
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

func _cell_i(p: Vector2, area: Rect2, cell: float, cols: int) -> int:
	var x := clampi(int(floor((p.x - area.position.x) / cell)), 0, cols - 1)
	var y := int(floor((p.y - area.position.y) / cell))
	return y * cols + x

func _far(c: Vector2, r: float, area: Rect2, cell: float, cols: int, rows: int, grid: Array, points: PackedVector2Array) -> bool:
	var gx := int(floor((c.x - area.position.x) / cell))
	var gy := int(floor((c.y - area.position.y) / cell))
	for y in range(maxi(gy - 2, 0), mini(gy + 3, rows)):
		for x in range(maxi(gx - 2, 0), mini(gx + 3, cols)):
			var id: int = grid[y * cols + x]
			if id != 0 and c.distance_to(points[id - 1]) < r:
				return false
	return true
```

## Gotchas

- The on-screen `for`/`else` will not run in GDScript; use a `found` flag (as above) or check whether the loop broke.
- `far_from_all` should use the background grid and only nearby cells; a scan of every existing point still works for small counts but is not the linear-time method described.
- Samples must also stay in bounds; the on-screen snippet does not show that check.
- Start the `active` list with at least one point (usually a random point in the area); the snippet starts from an already-populated `active` list.

## Related

- [Grid procedural generation: WFC, cellular automata caves, infinite chunked world](wfc-caves-infinite-world.md) (same creator)
- Skill: `poisson-disk-sampling`
