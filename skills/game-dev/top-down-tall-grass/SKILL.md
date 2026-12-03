---
name: top-down-tall-grass
description: Use when tall grass, bushes or reeds in a top-down 2D (pixel art) game look painted on and should react to the player: hide his legs, lean away on a spring, flatten when stepped on and grow back. Includes tested numbers and pseudocode; Godot and Unity notes.
---

# Interactive top-down tall grass

Doc: https://github.com/rzzo/merlin-stack/blob/master/docs/game-dev/pixel-art/interactive-tall-grass.md
Tested Godot 4.6 code: https://www.spritecook.ai/blog/interactive-tall-grass-top-down-pixel-art

## Steps

1. **Make every tuft its own sprite** with its origin at its base, sorted by y with the player and props. Use one flat dark green under the patch so gaps read as depth. Sort the player as if his feet were 1 px higher, so a tuft level with his feet is in front of him.
2. **Cut the player off under the grass in front of him** (the wading cut, per column of his frame; see the pseudocode).
3. **Let the tufts next to him lean away on a damped spring**, shifting whole rows by whole pixels, tip most, base not at all.
4. **Flatten the grass he steps on and let it grow back** in under a second. Add a short rustle and leaf specks on first push.

## Numbers

For a player about 32 px tall and 16 x 18 px tufts; scale the px values with your sprite size. 60 ticks per second, one tick per fixed update. Round the feet to whole pixels; dx = tuft.x - feet.x, dy = tuft.y - feet.y.

- Tufts: 4 sprites, each also flipped, about 13 px apart in rows 8 px apart. Fill the lower 10 rows of each tuft solid (no holes). Two extra copies of each, one and two shades darker.
- Edge tufts: tufts on the edge of the patch with open ground right behind them (above them on screen) are never flattened. Mark them when you lay out the patch.
- Spring: 2.6 Hz, damping ratio 0.22, lean clamped to +-8 px.
- Trample: press goes 0 to 1 in 0.12 s and back in 0.7 s; drawn height = round(h * (1 - 0.67 * smoothstep(press))), so 18 px becomes 6 px. Two shades darker above press 0.6, one above 0.3.
- Rustle shake: 1.3 * sin(age * 55 + phase * 6) px, fading to 0 over 0.35 s, where phase is a random 0 to 1 per tuft and age = now - tuft.touch. Use a small particle burst for the specks.
- Wading: "in front" means base y > feet.y - 1. Pieces are 8-connected pieces of his own frame after the cut (before any grass is drawn); hide those under 12 pixels. The 13 row limit is on the cut line: no column's cut is higher than his lowest opaque row + 1 - 13.

## Pseudocode

```
init: every tuft has lean = vel = press = cover = 0, side = 0, touch = -9

each tick (dt = 1/60):
    w = 2 * PI * 2.6
    for tuft in tufts:
        dx = tuft.x - feet.x;  dy = tuft.y - feet.y
        target = 0
        if abs(dx) < 12 and -4 < dy < 10:
            if tuft.side == 0: tuft.side = dx > 0 ? 1 : -1      # keep the side until it leaves the zone
            target = tuft.side * 7 * min(1, (12 - abs(dx)) / 6) * min(1, (10 - abs(dy - 3)) / 5)
            if dy > -1 and abs(dx) < 9: target = clamp(target, -2, 2)   # front tufts keep covering him
            if abs(target) > 1.5:
                if now - tuft.touch > 0.7: tuft.touch = now; spawn_leaf_specks(tuft)
                else: tuft.touch = max(tuft.touch, now - 0.5)            # no new rustle while he keeps pushing
        else:
            tuft.side = 0
        if abs(dx) < 7 and -10 < dy <= -1 and not tuft.edge: tuft.press = min(1, tuft.press + dt / 0.12)
        else: tuft.press = max(0, tuft.press - dt / 0.7)
        ddy = dy + 1
        near = ddy > 0 ? clamp((11 - abs(dx)) / 3, 0, 1) * clamp((10 - ddy) / 3, 0, 1) * min(1, ddy / 3) : 0
        tuft.cover += clamp(near - tuft.cover, -dt / 0.35, dt / 0.35)    # covering tufts ease down 10%
        acc = w * w * (target - tuft.lean) - 2 * 0.22 * w * tuft.vel
        tuft.vel += acc * dt
        tuft.lean = clamp(tuft.lean + tuft.vel * dt, -8, 8)

draw tuft:
    art = press > 0.6 ? dark2 : press > 0.3 ? dark1 : normal
    h2 = max(1, round(h * (1 - 0.67 * smoothstep(press)) * (1 - 0.1 * cover)))
    source rows: round(i * (h - 1) / (h2 - 1)) for i in 0 .. h2 - 1   (keeps the base row)
    row r slides round((lean + shake) * ((h2 - 1 - r) / (h2 - 1)) ^ 1.6) px; no shift when abs(lean + shake) < 0.5

wade(frame):     # frame drawn with its bottom center at the rounded feet
    for each column c: cut[c] = top row of tufts drawn in front of him in column c, + 2; no grass = frame height
    cut[c] = min(cut[c - 2 .. c + 2])                   # mirror the index at the frame edges
    cut[c] = max(cut[c], lowest_opaque_row + 1 - 13)
    hide rows >= cut[c]; then hide 8-connected pieces of him under 12 pixels
```

Godot: tufts and player as `Sprite2D` children of one `Node2D` with `y_sort_enabled`, the player added last so he wins a tie at his sort line; rebuild a tuft's `ImageTexture` only when its look changed. Unity: Transparency Sort Mode Custom Axis (0, 1, 0), pivots at the base, Sprite Sort Point set to Pivot. A custom engine: sort by base y each frame.

## Gotchas

- Y-sort alone shows bits of him between tufts; the wading cut makes it clean.
- A cut at a fixed height looks like the sprite was sliced in half where the grass in front is short. Follow the grass that is drawn.
- Picking the lean side every tick makes a tuft snap sides when he walks straight through it.
- A slow regrowth leaves a dark trail everywhere. Keep it under a second.
- Round every row shift to whole pixels.
