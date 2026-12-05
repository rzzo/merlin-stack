---
name: threejs-papercraft-diorama
description: Use when building a three.js game, scene, web page or video in a pop-up papercraft diorama style — matte cardstock pieces with thin cut edges, world-tinted soft shadows, and a tilt-shift macro lens.
---

# Papercraft pop-up dioramas in three.js

Doc: https://github.com/rzzo/merlin-stack/blob/master/docs/game-dev/3d-art/papercraft-diorama-threejs.md

Source (MIT): [xikhar/papercraft](https://github.com/xikhar/papercraft) by Shikhar. That repo is the full agent skill, kit, templates and numbers. Prefer installing it when the whole method is needed:

```bash
npx skills add xikhar/papercraft
```

Or copy `skills/papercraft/` into the agent's skills folder. Serve `assets/` over http; start from `templates/popup-3d/` (or `popup-2d/` for Canvas). Keep the harness, write your own `scene.js`, and point `"papercraft/"` in the import map at the folder that holds `lib/`. Templates use three.js r187. This skill is a short look recipe, not a replacement for that kit.

## The look

Form comes only from cutting, folding, layering and slotting flat sheets with thickness (1.5–3 % of hero height). Dead matte: diffuse only, wrap ~0.3, no specular. One low key from the side (45–65 deg off the camera axis, 45–55 deg up; 20–35 at golden hour and dusk) plus a frontal fill at about 1/4–1/3 of the key. Shadows leak a world colour, never grey or black, and widen with the gap (penumbra ~0.2–0.3 × gap). Every print is a layered collage (3–5 inks, 3+ value steps, a contrasting ornament, a short soft shadow and a pale lit-side lip). The cut edge is a thin dark-brown silhouette line plus a pale highlight on the lit side only — never an even pale halo, and no edge on folds. The camera looks down 40–55 deg with a 24–32 deg vertical FOV; the printed ground runs past every edge. One sharp band (~36–45 % of the frame) on the subject; blur 12–18 px radius at 1080p above and below, from depth as well as screen height. Paper moves by rotating about creases (8–15 % overshoot, still by ~1 s). Derive the palette from this subject, not the example scene.

## Starting values (3D template)

Day light: key `#ffdcb2` at 3.0, `keyDir` `[-0.8, 0.95, 0.55]`; fill `#f2dcc2` at 0.8, `fillDir` `[0.45, 0.5, 1.0]`; sky `#fff0da` over `#b39a78` at 0.42; leak `#a0602c`. Softness 0.26, `maxPenumbra` 1.4. Other moods: `assets/lights.json`.

Wrap and leak (from the source's `look.md`):

```glsl
float front = clamp((nl + wrap) / (1.0 + wrap), 0.0, 1.0);   // wrap 0.30 day, 0.38-0.42 night
vec3 irradiance = front * keyColor * mix(leakColor, vec3(1.0), shadowLit);
```

Tilt-shift: mix screen height and depth (`depthWeight` ~0.8). The template reaches the sharp band with `focusBand` 0.3 and `ramp` 0.3, `maxBlur` 18, `nearGain` 1.6. Grade: ACES, exposure ~0.82, contrast ~1.18, tint (1.03, 0.985, 0.98), saturation ~0.96, green pull 0.3. Grain ~1 %. Far haze only, from ~34 to ~95 units, amount ~0.3. Hero 3.6 units (1 unit = 1 cm); scale thickness, edges, penumbra, AO and haze by hero height / 4 if units differ. Set `post.focus` every frame; `post.view = 1` shows the CoC (red far, green near).

## Structure types

- Low, seen from the front: a facing card (camera within ±14 deg).
- A little depth (bush, hedge): a layered fan.
- Hills and dunes: 3–5 stacked sails, stepped ~10–15 % in value. Keep the ground flat; do not raise a terrain block.
- Upright and round (tree, post, tent): a slotted cross, ~24 deg off the camera. Never leave a card edge-on.
- Buildings: a box fold or a prism fold, never a flat standee.
- Walked on, under or into: an open construction (deck, stairs, ramp), wired into the walk field.
- Water, paths, fields: printed into the page.

Write your own outlines and prints. Do not assemble a new subject from the countryside example.

## Workflow

1. Write the paper spec (palette, light, lens, layout, types, banned tells).
2. Prove one test card under the final light and lens (`?test`).
3. Design 15–25 kinds of piece, then landmarks and the leading line, then the fill (groups of 4–8 different pieces; open ground mostly outside the sharp band).
4. Hinge motion on a fixed-step clock, seeded randomness. Capture settled, mid-rise and wide frames (`scripts/capture.py`; needs Playwright with Chrome, and ffmpeg for video).
5. Measure, then fix the top three problems for at most three rounds.

## Gotchas

- Ban list (full table in the source's `look.md` section 12): glossy PBR, grey shadows, zero-thickness or edge-on cards, a sticker halo, flat fills, a one-card hero, a standing-card bridge or stair, a noise overlay as paper, everything sharp, neon greens, fade-ins, an empty plain, a horizon or table in frame.
- Use the paper material on every lit surface. PCSS is patched once, after the shadow camera is final. Small floaters must not cast shadows.
- Folds get no cut edge. Do not add a second rim on top of the printed one.
- Clamp the frame step to [0, 0.05] s. Judge cut edges on a supersampled capture, not a 1x headless still.
- When in doubt, take motion and sound away; the brief still sets how full and cinematic the scene should be.
