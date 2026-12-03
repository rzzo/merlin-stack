# Code-made pixel art effects (pixelfx)

- **Source:** [Instagram post (@patch_gg)](https://www.instagram.com/patch_gg/reel/DgTtfWuB5-a/)
- **Source:** [@patch_gg](https://www.instagram.com/patch_gg/)
- **Source:** [Instagram post (@ekimakes)](https://www.instagram.com/ekimakes/reel/DfSZuNNoIpN/)
- **Source:** [@ekimakes](https://www.instagram.com/ekimakes/)
- **Source:** [Repo: patch-gg/pixelfx (MIT)](https://github.com/patch-gg/pixelfx)
- **Author:** patch games (@patch_gg), maker of pixelfx; library tour by eki (@ekimakes). The pixelfx README credits the method to Hugo Duprez ([How to make (good) pixel art effects with Claude](https://www.spritefusion.com/blog/how-to-make-good-pixel-art-effects-with-claude)).
- **Posted:** 2026-11-29 (@patch_gg), 2026-11-03 (@ekimakes)
- **Date added:** 2026-12-03

## Summary

Pixel effects that look hand-drawn can be small pieces of code. Particles snap to whole pixels, take colours from a short palette, fade by dropping pixels in a dither pattern instead of alpha, and glow on a separate additive layer.
pixelfx is an MIT library of 244 such effects, plus an agent skill that makes new ones in a draft, render, look, refine loop.

## Technique (from the @patch_gg video)

1. Code moves the particles.
2. Every frame, snap each particle to a whole pixel.
3. Colour each pixel from a short palette.
4. To fade out, drop pixels away in a pattern (dither) instead of making them see-through.
5. Add the glow as a second layer on top.
6. Iterate: the agent writes an effect, renders it, looks at the frames, and fixes what's wrong until it holds up.

A legible code comment in the video shows the kind of fix that loop makes:
`white only on the burst frame: the glow comes in as the stars spread, so the heart never blooms into a blob`

## How the library works (from the README)

- **Two kinds of effect, no images.** Pure effects export `draw(p, t, o)`, the frame at `t` seconds computed from `t` alone, so loops tile with no seam. Simulated effects export `create(o)` and step real particles, debris and lights at 120 Hz.
- **Two buffers.** `color` takes opaque, dithered or truly translucent pixels. `light` takes additive glow on top ("hot things look hot because of the light buffer").
- **Seeded everything.** Every random number comes from the effect's seed, so frame 40 is the same every time.
- **Local space.** Effects draw around their own origin; directional effects face right.
- **Palette recolour.** Any effect takes a `palette` (a dark-to-bright ramp of hex colours), so a fire can burn blue without code changes.
- **Acting.** 61 effects come with a character who acts them out (wind-up, freeze on contact, a target that takes the hit), and 12 moves chain them into attacks. Timing is plain data in `meta.pixelfx.act` (`windup`, `recovery`, `hits` with `t` and `freeze`, `poses`). The @ekimakes video shows `windup 0.42`, `hits[0].t 1.41`, `hits[0].freeze 0.18`.
- **Poses hold on 12 fps steps** while particles run at full rate.

## Key code (from the README)

Use in a browser game (canvas, Phaser, PixiJS, Kaplay, three.js), no dependencies:

```js
import { createFrame, clearFrame, createFx, composite } from "pixelfx";
import * as frostNova from "pixelfx/fx/ice/frost-nova";

const frame = createFrame(320, 180);                   // your game's pixel resolution
const img = new ImageData(320, 180);
const fx = createFx(frostNova, { x: 160, y: 140 });   // also: flip, angle, seed, palette, light...

function tick(dt) {
  fx.update(dt);
  clearFrame(frame);
  fx.draw(frame, "back");                              // behind characters
  drawCharacters();
  fx.draw(frame, "front");
  composite(frame, img.data, backgroundColor);         // color, then light added on top
  ctx.putImageData(img, 0, 0);                         // scale up with image-rendering: pixelated
}
```

Install: `npm i github:patch-gg/pixelfx`, or copy `src/core` and the effects you want.

Sprite sheets for any engine (PNG grid plus Aseprite-style JSON):

```bash
node tools/render.mjs ice/frost-nova --sheet
```

Recolour from the command line:

```bash
node tools/render.mjs fire/torch --gif --opts '{"palette": ["#102","#215","#43a","#8cf","#cff","#fff"]}'
```

Make your own (the render, look, fix loop):

```bash
node tools/new.mjs arcane/my-spell       # a working starting point (add --loop for a loop)
node tools/render.mjs arcane/my-spell    # records/arcane/my-spell/contact.png: look at it
node tools/check.mjs arcane/my-spell     # spills, seams, unseeded randomness, slow frames
```

Claude Code plugin:

```
/plugin marketplace add patch-gg/pixelfx
/plugin install pixelfx@pixelfx
```

## Gotchas

- The effect counts differ between sources: 232 in 20 categories (@patch_gg, Nov 29) vs 244 in 21 categories (@ekimakes, Nov 3, and the README). The README is the current number.
- Fade with dither, not alpha. Translucent pixels read as a filter, not pixel art.
- Keep glow on its own additive layer; otherwise bright frames bloom into a blob.
- Motion bugs don't show in single frames. The README renders acts as consecutive 12 fps steps (`node tools/act.mjs <id>`).
- The Patch Pixel font in `gallery/fonts` is not MIT (see the repo's NOTICE.md).
- Gallery: https://patch-gg.github.io/pixelfx/

## Related

- [Pixel art scaling: 3 mistakes, 1 fix](pixel-art-scaling.md)
- [Snow and ice on existing pixel art](seasonal-snow.md)
- Skills: `pixel-particle-effects`, `pixel-art-basics`
