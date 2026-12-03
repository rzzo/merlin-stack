# Snow and ice on existing pixel art, by stage

- **Source:** [Instagram post](https://www.instagram.com/asynkimo/reel/DgXftYfIYy2/)
- **Source:** [@asynkimo](https://www.instagram.com/asynkimo/)
- **Source:** [Probable companion guide (SpriteCook blog)](https://www.spritecook.ai/blog/2d-pixel-art-snow-and-ice)
- **Author:** Kimo (@asynkimo)
- **Posted:** 2026-11-30 (guide: 2026-11-25)
- **Date added:** 2026-12-03

## Summary

A winter level made from the summer art: when the level loads, every pixel gets the snowfall stage at which it turns white, and each frame only checks which stage the snowfall is at. A pond freezes in from the shore the same way.
No second set of winter art is needed.

## Technique (from the post)

1. Start from the normal (summer) pixel art.
2. At load, give every pixel a hidden stage number (1 to 4): the stage at which snow lands on it. Higher, more open surfaces come first.
3. Each frame, compare the pixel's baked stage with the current snowfall stage. Snow is there, or it isn't yet.
4. Freeze water the same way: ice grows in from the shore.

The post offers the full write-up by comment, not by link.

## Details from the probable companion guide

note: the post itself doesn't link a write-up. The same creator's [tall grass post](interactive-tall-grass.md) points to the SpriteCook blog, and this guide (published 2026-11-25) describes the same clip: summer art, staged snow, a pond freezing from the shore. Everything below is copied from it.

How it works:

- Bake once at load: each pixel gets the stage at which snow lands on it and its snow tone. Per frame a shader compares the baked stage with the current one. Nothing blends in.
- Ground: clusters grow from random seeds, open ground first, sheltered ground last. A mask (from trees, paths and water) says where snow comes last, where paths are and where it never goes.
- Props: caps on the top rows of every surface. A surface starts where the sprite starts, or where a lit leaf clump starts below a darker gap.
- Ice: a layer over the water, built from a still copy of the water, closing in by distance to the shore.
- Stages switch on in one frame; ground and foliage are two groups on uneven timings.

### Numbers

Tested on a 320 x 180 scene, 3/4 top-down. Keep sizes in pixels; scale seed counts with ground area (55 per 57,600 px).

- Brightness: 30 R + 59 G + 11 B (0 to 25,500). Snow tones, dark to light: #546088, #8090ba, #b8c6e4, #e2e9f7, #f8faff. Tone = clamp((b - lo) / (hi - lo) * 5, 0, 4.999) floored, lo and hi = the 5th and 97th percentile of the ground (10th and 95th of each sprite).
- Ground stages: 1 = clusters from 55 seeds (radius 0.7 to 2.6 px, width stretch 0.55 to 1.0, height 0.85 to 1.25). 2 = those grown 1.8x, plus 90 new seeds (0.8 to 2.8 px), plus 25 under the trees (0.6 to 1.8 px). 3 = first seeds grown 2.6x, the 90 grown 1.9x, 70 under the trees (1.0 to 3.2 px), and all ground with shelter < 0.45 and path < 0.55. 4 = everything else except "never" and the trodden line. Measured shares: 1.8%, 7.2%, 48.7%, 39.1%.
- Shelter (0 to 1): tree shadow or canopy footprint x 0.7 plus how dark the ground is (0 at its 45th percentile brightness, 1 at 40 below), blurred about 2 px. Seed weight: (1 - shelter)^2 + 0.03 on ground with path < 0.3; seeds under the trees: shelter >= 0.5.
- Roughness: smooth noise (about 0.4 radius) on the distance. Loose pixels in a ring 0.9 radius wide, chance 0.32 (0.38 in stage 1) fading to 0 outward. Holes: 22% (15% in stage 3) of pixels darker than their 3 x 3 neighbours wait a stage. Lone specks: 0.4% of open ground in stage 1, 1.2% in stage 2.
- Caps: depth 4.5 rows (big trees), 3.5 (thin trees), 3 (bushes, rocks), 2 (grass). A clump starts where brightness rises more than 28 (of 255) over 2 rows. Only pixels above 10% of the sprite's brightness range; the top outline stays. Rank by 0.35 depth + 0.25 darkness + 0.40 noise: first 22% stage 1, to 58% stage 2, rest stage 3.
- Winter light, k from 0 to 1, ramping smoothly through 0.12, 0.38, 0.62, 0.86 at the four ground stages and 1 at 1.5 s after the last: c = (c (1 - 0.35 k) + grey 0.35 k) * (1 - 0.12 k, 1 - 0.05 k, 1 + 0.10 k). Sprites use 0.8 k. Shadow multiply from (0.56, 0.62, 0.74) to (0.66, 0.74, 0.92).
- Ice: tones #426280, #6890ac, #92bace, #bedce9, #eaf6fb, one step lighter than the water. Front = freeze * (max shore distance + 3). Light rim next to open water; 2 glare lines every 46 px; 5 cracks over the last 20% of the freeze; snow on ice in 3 stages, shore first.
- Snowfall: 150 flakes at 24 px/s, 105 at 34, 40 of 2 px at 48 (speed x 0.85 to 1.15, sway 1.5 to 4 px). Each starts above the screen at its own time, lands on its own row (18 px down to the bottom), rests 0.55 s, falls again from the top; one in three vanishes on landing. No new fall after its stop time.
- Timing in my clip: foliage at 4.7, 9.2, 11.6 s; ground at 5.6, 7.9, 10.6, 13.6 s; freeze 6.5 to 15 s.

### Pseudocode

```
bake_ground(ground, mask):            # mask: shelter, path, never / clusters only
    b = brightness / 100 (0 to 255);  m = mean of b over 3x3
    edge = clamp(length(central difference of m) / 2 / 20, 0, 1)
    tex = clamp((b - m) / 25 + 0.5, 0, 1) * (1 - 0.8 * edge)   # darker than neighbours: tex < 0.45
    noise = 0.28 * smooth3x3 + 0.12 * smooth5x5    # mean 0, spread 1; added before the divisions
    open = not never and path < 0.3 and edge < 0.7
    d1 = dist_to_seeds(pick(55, open_weight), r 0.7..2.6) + noise
    d2 = dist_to_seeds(pick(90, open_weight), r 0.8..2.8) + noise
    d2w = dist_to_seeds(pick(25, wood), r 0.6..1.8) + noise
    d3w = dist_to_seeds(pick(70, wood), r 1.0..3.2) + noise
    stage = NEVER
    s3, holes3 = blob(min(d1 / 2.6, d2 / 1.9, d3w)) | (shelter < 0.45 and path < 0.55)
    s2, holes2 = blob(min(d1 / 1.8, d2, d2w)) | lone_specks(1.2%)
    s1, holes1 = blob(d1) | lone_specks(0.4%)
    stage = 3 where s3; stage = 2 where s2; stage = 1 where s1
    holes of stage k move to stage k + 1
    stage = 4 where still NEVER, unless never or clusters only
    tone = snow_tone(brightness)

blob(dn):  core = dn <= 1
           ring = 1 < dn < 1.9 and random < chance * (1.9 - dn) / 0.9
           holes = core and darker_than_neighbours and random < 0.22
           return (core - holes) + ring, holes

bake_ice(still_water):
    d = distance to the nearest non-water pixel;  dj = d + 1.2 * smooth5x5 noise
    tone = clamp(floor((b - 50) / 150 * 5), 0, 4) + 1, max 4
    glare where d > 3 and ((x - 1.4 y) mod 46 < 1.5 or (x - 1.4 y + 5) mod 46 < 0.8)
    snow on ice: rank by 0.55 d / max_d + 0.40 smooth7x7 noise + 0.10 random:
        first 15% stage 1, to 42% stage 2, to 68% stage 3, rest none; color = ice tone + 1
    5 cracks from random spots with d > 5: 12 to 25 steps of (cos a, 0.5 sin a), a += +-0.6 rad
        per step, 12% chance of a 3 to 6 step side branch at +-1.1 rad; pixel i of n shows once
        (freeze - 0.8) / 0.2 >= (i + 1) / n

flakes (per layer: count, speed, size, color #cdd6e8 / #f0f4fc / #ffffff, stop 14.5 / 15.5 / 16.2 s):
    start = random * 1.1 * (screen_h + 4) / speed;  stop += random -1.5 .. +0.8 s
    sway 0.3 to 0.7 Hz, drift 4 px/s, x shifts 37 px per new fall

per frame:
    color = cool(color, winter)
    if baked_stage > 0 and baked_stage <= current_stage: color = SNOW[tone]
```

Godot: bake into an Image used as a second texture (nearest filter), compare in a `canvas_item` shader. Unity: `Texture2D.GetPixels32` at load, a point-sampled Shader Graph material. Use a seeded hash of (x, y) for all randomness.

## Gotchas (from the guide)

- Smooth fades look like a filter; same-size round clusters look fake.
- Foliage always just before the ground makes a tik-tak rhythm.
- Ice built from live water keeps moving. Rocks in the water are props, not ice.
- On a tilemap, bake in world pixels with a world-position hash, or every copy of a tile snows the same.
- Checks: with stage 0 and winter 0 every pixel equals the original art; each stage switches on in a single frame; at freeze 0.5 the middle of the pond is still open.

## Related

- [Interactive tall grass for top-down pixel art](interactive-tall-grass.md) (same creator)
- [Code-made pixel art effects (pixelfx)](pixelfx-code-pixel-effects.md) (dither instead of fades)
- Skills: `pixel-art-seasonal-snow`, `pixel-art-basics`
