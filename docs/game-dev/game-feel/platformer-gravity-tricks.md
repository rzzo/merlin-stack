# Platformer jump gravity tricks

- **Source:** [Instagram post](https://www.instagram.com/kordgamedev/reel/DfqL8QsIcuo/)
- **Source:** [@kordgamedev](https://www.instagram.com/kordgamedev/)
- **Author:** kord game dev (@kordgamedev)
- **Posted:** 2026-11-12
- **Date added:** 2026-12-03

## Summary

A physically correct jump feels floaty: up and down take the same time, "like a balloon".
Platformers cheat gravity in three ways: heavier falling, a short jump when the button is released early, and lower gravity at the apex. "Three ifs on gravity. That's the whole secret."

## Technique

1. **Baseline:** `gravity_up = 1.0`, `gravity_down = 1.0`. Real physics; floaty.
2. **Cheat 1, heavy fall:** double gravity on the way down (`gravity_down = 2.0`) for a heavy, snappy landing.
3. **Cheat 2, variable height:** let go of jump early and the jump is cut short (the video compares JUMP TAP and JUMP HOLD).
4. **Cheat 3, apex hang:** lower gravity at the very top of the jump for a tiny hang time.

"Super Mario Bros. and Celeste both bend gravity to feel better."

## Key code (`player.gd`, Godot, as shown)

```gdscript
func gravity_mult():
	if velocity.y > 0:
		return 2.0  # falling
	if abs(velocity.y) < 120:
		return 0.5  # apex hang
	return 1.0

	if Input.is_action_just_r
```

The last line is cut off on screen.

## Gotchas

- **Mismatch:** the overlay shows the apex multiplier as `0.45x`, but the code returns `0.5`. Tune to taste.
- **Cut-off line:** the line starting `if Input.is_action_just_r` is cut off. note: it is probably `Input.is_action_just_released(...)` for the early-release cut (cheat 2), but the rest isn't shown.
- note: in Godot 2D, positive `velocity.y` is downward, so `velocity.y > 0` means falling. The falling check comes first, so the apex hang only applies while rising slowly (`-120 < velocity.y <= 0`).
- note: the 120 threshold is in px/s and depends on your jump speed and gravity; scale it with them.
- note: multiply your base gravity by `gravity_mult()` each physics frame, e.g. `velocity.y += GRAVITY * gravity_mult() * delta`.

## Related

- [Grid procedural generation (WFC, caves, infinite world)](../procedural-generation/wfc-caves-infinite-world.md) (same creator)
- Skill: `platformer-jump-gravity`
