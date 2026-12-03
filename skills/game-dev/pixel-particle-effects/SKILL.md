---
name: pixel-particle-effects
description: Use when making pixel art VFX in code (fire, explosions, magic, hits, pickups, UI pops) for a browser game or as sprite sheets for an engine, or when code-made pixel effects look soft, blobby or not hand-drawn. Covers whole-pixel snapping, short palettes, dither fades, an additive glow layer, the render-look-refine loop, and the open-source pixelfx library.
---

# Pixel particle effects in code

Doc: https://github.com/rzzo/merlin-stack/blob/master/docs/game-dev/pixel-art/pixelfx-code-pixel-effects.md

## Steps

1. **Move particles in code.** Seed every random number from the effect's seed, so the same frame always looks the same. Simulated effects step at a fixed rate (pixelfx uses 120 Hz) so they behave the same at any frame rate. Loops can instead be a pure function of `t`, which tiles with no seam.
2. **Snap every particle to a whole pixel, every frame.**
3. **Colour each pixel from a short palette**, a dark-to-bright ramp of hex colours. Recolour by swapping the ramp.
4. **Fade out with dither, not alpha.** Drop pixels away in a pattern instead of turning them see-through.
5. **Draw glow on a second, additive layer** on top of the colour layer. Keep white or full glow for peak frames only; for example, "white only on the burst frame" so a shape never blooms into a blob.
6. **Render, look, refine.** Render the effect, look at the frames (a contact sheet and the motion), fix the worst thing, render again. Check for spills, seams, unseeded randomness and slow frames.
7. **Sell hits with the body.** A wind-up before the effect, a freeze on contact, a target reacting, then recovery. Store that timing as data (e.g. `windup`, `hits[].t`, `hits[].freeze`).

## Using the pixelfx library (MIT)

Repo: https://github.com/patch-gg/pixelfx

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

Install: `npm i github:patch-gg/pixelfx`

Sprite sheet for any engine (PNG plus Aseprite-style JSON with `meta.pixelfx`):

```bash
node tools/render.mjs ice/frost-nova --sheet
```

Recolour:

```bash
node tools/render.mjs fire/torch --gif --opts '{"palette": ["#102","#215","#43a","#8cf","#cff","#fff"]}'
```

New effect loop:

```bash
node tools/new.mjs arcane/my-spell       # a working starting point (add --loop for a loop)
node tools/render.mjs arcane/my-spell    # records/arcane/my-spell/contact.png: look at it
node tools/check.mjs arcane/my-spell     # spills, seams, unseeded randomness, slow frames
```

## Gotchas

- Alpha fades and soft glow make pixel effects look like filters. Use dither and a separate light layer.
- Unseeded randomness makes frames impossible to compare or reproduce.
- Motion bugs don't show in single frames; look at consecutive steps (character poses hold on 12 fps steps while particles run at full rate).
- Scale the final frame by a whole number with nearest filtering (see `pixel-art-basics`).
