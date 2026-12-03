---
name: platformer-jump-gravity
description: Use when a platformer jump feels floaty or unresponsive: apply heavier gravity when falling, cut the jump short on early button release, and lower gravity near the apex for hang time. Godot GDScript example.
---

# Platformer jump gravity

Doc: https://github.com/rzzo/merlin-stack/blob/master/docs/game-dev/game-feel/platformer-gravity-tricks.md

A mathematically correct jump feels floaty because up and down take the same time. Bend gravity in three ways.

## Steps

1. **Heavy fall:** double gravity while falling (`2.0`).
2. **Variable height:** when the jump button is released early while rising, cut the jump short.
3. **Apex hang:** lower gravity (about `0.5`) when vertical speed is near zero at the top.
4. Everything else uses normal gravity (`1.0`).

Source code (Godot, `player.gd`; the last line was cut off in the source):

```gdscript
func gravity_mult():
	if velocity.y > 0:
		return 2.0  # falling
	if abs(velocity.y) < 120:
		return 0.5  # apex hang
	return 1.0

	if Input.is_action_just_r
```

note: a typical way to apply it and finish the cut-off early-release line; this is not from the source:

```gdscript
velocity.y += GRAVITY * gravity_mult() * delta
if Input.is_action_just_released("jump") and velocity.y < 0:
	velocity.y *= 0.5
```

## Gotchas

- Godot 2D: positive `velocity.y` is down. Check falling first, so the apex hang only applies near the top on the way up.
- The source overlay showed `0.45x` at the apex while the code returned `0.5`. Tune by feel.
- The `120` apex threshold is in px/s; scale it with your jump velocity.
