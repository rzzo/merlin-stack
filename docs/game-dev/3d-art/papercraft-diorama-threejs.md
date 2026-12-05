# Papercraft pop-up dioramas in three.js

- **Source:** [xikhar/papercraft](https://github.com/xikhar/papercraft)
- **Author:** Shikhar ([xikhar](https://github.com/xikhar))
- **License:** MIT
- **Date added:** 2026-12-04

note: the repo was created 2026-11-21. The bundled skill's metadata was version 0.7.0 when this was filed. Numbers below are the source's starting points, not decoration; the brief wins over the defaults.

## Summary

An MIT agent skill and three.js kit for games, interactive scenes, web pages, animations and videos in one pop-up papercraft style: printed cardstock pieces with thin cut edges that fold up on hinges from a printed ground, soft shadows coloured by the world, and a tilt-shift macro lens looking down into the world.
The prompt and references decide the subject. The bundled code is plumbing (paper, cards, layered prints, hinges, light, lens, walking, life) plus worked examples from one countryside world to read, not a catalogue of parts to reuse.

## Technique (from the skill)

1. **Install, then keep the harness.** `npx skills add xikhar/papercraft`, or copy `skills/papercraft/` into the agent's skills folder. Serve `assets/` over http and open `templates/popup-3d/` (or `popup-2d/` for Canvas 2D). In a project, copy `assets/lib/` and the template's harness, write your own `scene.js`, and point the page's `"papercraft/"` import map at the folder that holds `lib/`. Templates target three.js r187 via CDN.
2. **Write a paper spec before code.** Fill brief, palette (8–12 hexes derived from this subject, never the example or gallery), light, lens, format, ground, layout, motion, life, structure types, sound, banned tells, and QA frames. Laws 1–12 stay fixed; everything else changes with the subject.
3. **Prove the material on one test card** (`?test` in the 3D harness) under the final light and lens: dead matte, a contact shadow in the world's colour, the cut edge (dark line plus a pale highlight on the lit side only), quiet fibre, and the sharp band. Fix here; later assets inherit it.
4. **Build pieces from structure types, then the world.** Every piece is a flat sheet with thickness (1.5–3 % of hero height), cut, folded, layered or slotted — never sculpted volume. Upright round things (trees, palms, posts) are two printed planes slotted at 90 deg; buildings are folded boxes or prisms; low things are single or layered cards facing the camera. What is walked on, under or into is built open (decks, stairs, ramps), never a standing flat. Design 15–25 kinds for this subject; prove two or three on the test card, then landmarks and the leading line, then the fill.
5. **Light from the side; colour the shadows.** One low key, 45–65 deg off the camera axis and 45–55 deg up (20–35 only at golden hour and dusk), plus a frontal fill at about 1/4–1/3 of the key. Shadows leak a world colour (warm amber on warm ground by day, lilac-blue on snow, teal under water, navy at night), never grey or black. Softness is about 0.2–0.3 times the caster–receiver gap (PCSS).
6. **Frame with a macro lens looking down.** Vertical FOV 24–32 deg, camera 40–55 deg down, printed ground past every edge (no horizon, sky, table or book edge unless the brief is a book or a page UI). One sharp band across the subject (~36–45 % of the frame looks crisp); blur grows above and below to 12–18 px radius at 1080p, driven by depth as well as screen height. The lens stays on the frame's short side; other aspects are reframed by the harness (`?size=`, `?aspect=`).
7. **Paper moves by rotating about creases.** Rise in 0.2–0.3 s with 8–15 % overshoot and a short quiver, still by about 1 s; fall softer with one small slap. Stagger parts 0.05–0.1 s. Nothing scales, stretches or fades in. Seed randomness and drive motion from a fixed-step clock.
8. **Measure, then critique.** Capture settled, mid-rise and wide frames with `scripts/capture.py` (Playwright with Chrome; ffmpeg for video). `measure.py` is a gate, not proof. Fix the top three problems for at most three rounds. Refine rather than add.

Every print is a small layered collage: 3–5 inks in 3+ value steps plus one contrasting ornament, a short soft shadow on the layer below, and a thin pale lip on lit edges. The ground is paler and less saturated than the cards (~0.16–0.22 brighter, ~0.16–0.25 less saturated), with muted paper greens, cream instead of white, and a dark ink instead of black.

## Key settings (from `references/look.md` and the 3D template)

Day light in the 3D template (`paperLights`, colours also in `assets/lights.json`):

| Part | Template |
|---|---|
| Key | `#ffdcb2` intensity 3.0, `keyDir` `[-0.8, 0.95, 0.55]` |
| Fill | `#f2dcc2` 0.8, `fillDir` `[0.45, 0.5, 1.0]` (no shadow) |
| Sky / hemisphere | `#fff0da` over `#b39a78`, 0.42 |
| Shadow leak | `#a0602c` (warm ground, day) |
| Soft shadows | softness 0.26, `maxPenumbra` 1.4 |

Wrap lighting and a coloured shadow leak, from `references/look.md`:

```glsl
float nl = dot(N, L);
float front = clamp((nl + wrap) / (1.0 + wrap), 0.0, 1.0);   // wrap 0.30 day, 0.38-0.42 night
vec3 irradiance = front * keyColor * mix(leakColor, vec3(1.0), shadowLit);   // leak #a0602c by day
```

Tilt-shift mix (screen height and depth), from `references/look.md`. The 3D template reaches a visibly sharp band of ~36–45 % of frame height with `focusBand` 0.3 and `ramp` 0.3 (`PaperPost` kit defaults are a little softer: band 0.26, ramp 0.34, blur 14):

```glsl
float sY = uv.y - focusY;
float sD = (z - focusZ) / focusZ * kD;
float c  = mix(sY, sD, depthWeight);               // depthWeight ~0.8
float a  = clamp((abs(c) - band * 0.5) / ramp, 0.0, 1.0);
a = a * a * (3.0 - 2.0 * a) * 0.35 + a * 0.65;
float cocPx = min(a * (c < 0.0 ? nearGain : 1.0), 1.0) * maxBlurPx;
// kD = 1 / (fovY_radians * cot(pitch))
```

Other starting values that held up (3D template; hero 3.6 units, 1 unit = 1 cm):

| Thing | Value |
|---|---|
| Card thickness | 1.5–3 % of hero height |
| Cut edge | thin dark-brown silhouette line (~1.5–2.5 px) + pale highlight on the lit side only |
| Grade | ACES, exposure ~0.82, contrast ~1.18, tint (1.03, 0.985, 0.98), saturation ~0.96, green pull 0.3 |
| Grain / vignette | ~1 % grain; vignette 0.03 by day to ~0.12 at dusk and night |
| Far haze | start ~34 units from the focus, end ~95, amount ~0.3; mid-tone colour, never a frame-wide fog |
| Flap rise / fall | still by 0.6–1.1 s / 0.5–0.8 s; idle sway 0.5–2.5 deg if any |
| Density | 100–250 pieces of ~20 kinds in frame; groups of 4–8 different pieces; hero ~6–10 % of a 16:9 frame's height |

`PaperPost` also takes `nearGain` 1.6, `farGain` 1.0, contact occlusion (`ao` 1.2, `aoRadius` 1.6, `aoTint` `#5a3214` on a warm ground), and `post.view = 1` to show the circle of confusion (red far, green near). If the world uses other units, scale thickness, edge width, contact, penumbra, AO and haze by hero height / 4.

## Structure types (from `references/structures.md`)

| Thing | Type |
|---|---|
| Low and seen from the front (tuft, rock, crate) | facing card (camera within ±14 deg) |
| A little depth from one side (bush, hedge) | layered fan pair |
| Hills, dunes, banks | stacked sails, 3–5 cards stepped ~10–15 % in value |
| Upright and round, walked around (tree, post, tent) | full slotted cross (~24 deg off camera) |
| Building on a rectangular plan | box fold |
| Volume on any other plan | prism fold |
| Walked on, under or into | built ground (open construction) |
| Water, path, field | printed into the page |

## Gotchas

- A cheap passive look fails in predictable ways. The source's ban list is in `references/look.md` section 12: glossy PBR, grey or black shadows, zero-thickness planes, cards seen edge-on, an even pale sticker halo around every silhouette, flat vector fills, a hero that is one flat card, walkable structures made of a standing card, raised terrain blocks, a full-screen noise overlay, everything sharp or everything blurred, neon greens and pure white or black, scale-pop or fade-ins, a few props on an empty plain, and a horizon or table in frame.
- Do not copy the countryside example's colours, river, path or pieces into a new subject. Blind tests in the source copied the example's roofs and greens into a space station.
- Folds are not cuts: hinge bases and panel joins get no edge. Never add a second shader or post rim on top of the printed cut edge (that reads as a white sticker halo).
- Clamp the real-time step to [0, 0.05] s (a negative step runs every spring backwards). Measure fps in the live loop, not by timing `step()`.
- PCSS constants are baked at patch time: call `enableSoftShadows` after the key's shadow camera is final and before the first render; re-patching needs a reload. A moving camera should refit and texel-snap the shadow frustum or shadows shimmer.
- Use the paper material on every lit surface. A stray `MeshStandardMaterial` sits next to the cards like plastic.
- Small floating pieces (bubbles, flakes) must not cast shadows: through the soft-shadow filter they print as speckled dirt.
- Headless 1x captures alias cut edges into stairs the player never sees on a DPR-2 screen; judge edges on a supersampled capture (`?ss=2`).
- `capture.py` needs Playwright with Chrome, and ffmpeg for video. Image generation is optional and only when asked; everything in the skill is reachable without it.
- When in doubt, the source project's owner asked for calmer, quieter motion and sound, then rejected a film that was too small, sparse and slow. The brief sets the level.

## Related

- [Pixel art dioramas in three.js (Diorama playbook)](../pixel-art/threejs-pixel-dioramas.md) (a different three.js diorama look: slab, 64-colour palette, dither, inked outlines)
- [Stylized trees from billboard leaf cards](billboard-card-trees.md)
- Skill: `threejs-papercraft-diorama`
- Upstream skill (install for the full kit and references): [xikhar/papercraft](https://github.com/xikhar/papercraft)
