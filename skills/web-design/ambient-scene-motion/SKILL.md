---
name: ambient-scene-motion
description: Use when adding subtle living-scene ambient animation to a footer, hero, empty state, section divider, or card for any brand, with layered SVG/CSS scenery, non-syncing micro-motion, gentle pointer parallax, legible text zones, a pause control, and a reduced-motion fallback.
---

# Ambient scene motion

Make a surface feel quietly alive with slow, small ambient motion while typography, links, and CTAs stay primary. Works for any brand or domain; landscapes are only one option.

Inspiration: [@hussain_mu20778 living footer](https://x.com/hussain_mu20778/status/2116410662742360226) and its quoted [Footer design](https://x.com/hussain_mu20778/status/2115291798390350262); [@daman76752 animated footers](https://x.com/daman76752/status/2137175619108471293); [@colton__tollett scroll-reveal footer](https://x.com/colton__tollett/status/2062519748865241535). Motion principles from [MengTo/Skills animation-systems](https://github.com/MengTo/Skills/blob/main/agent-skills/web-design/animation-systems/SKILL.md) and [cinematic-scroll-storytelling](https://github.com/MengTo/Skills/blob/main/agent-skills/web-design/cinematic-scroll-storytelling/SKILL.md), [mblode/agent-skills ui-animation](https://github.com/mblode/agent-skills/blob/main/skills/ui-animation/SKILL.md), and [transitions.dev](https://github.com/jakubantalik/transitions.dev).

Reference doc: https://github.com/rzzo/merlin-stack/blob/master/docs/web-design/css-effects/ambient-scene-motion.md

## 1. Art direction

- Prefer a living scene over a static illustration: ambient, unhurried micro-motion that never competes with type or CTAs.
- Use at least three distinct depth layers (background, midground, foreground) as SVG groups or stacked elements.
- Treat the footer as an atmospheric closing scene; keep links crisp and legible.
- Build and approve the static composition first, then add motion.
- Ambient loops belong to illustration and scenery, never to interface icons or controls.

## 2. Creative menu (pick one motif that fits the brand)

| Motif | Ambient ideas |
|---|---|
| Editorial / paper | ink grain drift, margin ticks, quiet print or halftone shift |
| Hardware / industrial | indicator LED blink, brushed-metal specular glint, small vent or mechanical motion |
| Botanical / weather / sky and water | drifting clouds, foliage sway, water glints, distant silhouettes |
| Architectural / isometric | slow sun-angle shadow sweep, windows warming up, skyline haze |
| Mascot / character | rare blink, quiet breathing sway, long-interval idle twitch |
| Minimal geometric / grid | grid shimmer, hairline beam sweep, restrained kinetic type |
| Retro / instrument | dial or needle drift, oscilloscope trace, subtle CRT or radar sweep |
| Archival / map / heritage | compass drift, dotted route trace, warm paper light |

Apply the same motif logic to heroes, empty states, section dividers, and cards, scaled down for smaller areas.

## 3. Compositional legibility patterns

1. **Motion-zone isolation.** Keep drifting particles or scenery in one edge or corner (for example the right side), never behind forms, inputs, or link columns.
2. **Flat calm text beds.** Moving details stay small and peripheral; flat, uncluttered bands hold navigation and type.
3. **Single-focal-point peripheral physics.** Quiet center, one slow physical accent at the far edge (hanging lantern or tassel, one mechanical part).
4. **Calm-top / animated-base split.** Crisp links on a flat upper canvas; a slow horizontal layer (cloud bank, waves, horizon glow) at the bottom; a few sparse accents pulse gently in opacity.

```html
<footer class="scene">
  <div class="scene__art scene__art--right" aria-hidden="true">
    <svg viewBox="0 0 800 400" preserveAspectRatio="xMaxYMax slice">…</svg>
  </div>
  <div class="scene__content"><!-- links, form --></div>
</footer>
```

```css
.scene { position: relative; overflow: hidden; contain: paint; isolation: isolate; }
.scene__art { position: absolute; inset: 0; pointer-events: none; z-index: 0; }
.scene__content { position: relative; z-index: 1; }

/* 1. Motion only on the right, fading toward the text */
.scene__art--right {
  left: 45%;
  -webkit-mask-image: linear-gradient(to right, transparent, #000 18%);
  mask-image: linear-gradient(to right, transparent, #000 18%);
}

/* 4. Animated base band below the text */
.scene { --base: clamp(8rem, 18vw, 16rem); } /* one height for both: a % padding follows the width */
.scene__art--base { top: auto; height: var(--base); }
.scene__content--top { padding-bottom: var(--base); }
```

For pattern 2, give text its own flat background or scrim instead of trusting the art to stay quiet behind it.

## 4. Motion rules

**GPU-composited only.** Animate `transform` and `opacity`. Never animate `top`, `left`, `width`, `height`, or `filter: blur()`.

**Measure the cost.** `transform` and `opacity` are cheap per layer, not free: a full-page scene can hold a quarter of a fast laptop core for as long as the page is open. Check the browser's task manager with the scene moving and still. If moving costs more than a few percent on a page people leave open, cut layers, shrink the moving area, or shorten the idle rest.

**Non-syncing timing.** Give each layer a different duration from `7s`, `11s`, `13s`, `19s`, `23s`, plus a negative `animation-delay`, so layers start mid-cycle and never line up.

**Small amplitudes.** In place: drift 1-4 px, sway 1-3°, opacity pulse about 0.55 to 0.9. Travelers (a boat, birds, a cloud) may cross the whole scene if they are small, one or two at a time, clear of text, slow (a minute or more for a boat, several for clouds), and fade in and out at the ends.

```css
.cloud  { animation: drift 23s ease-in-out infinite alternate; animation-delay: -5s; }
.boat   { animation: drift 19s ease-in-out infinite alternate; animation-delay: -11s; }
.leaves { animation: sway  11s ease-in-out infinite alternate; animation-delay: -3s;
          transform-box: fill-box; transform-origin: 50% 100%; }
.traveler { animation: cross 90s linear infinite; animation-delay: -40s; }
.glint  { animation: pulse 7s  ease-in-out infinite alternate; animation-delay: -2s; }
.accent { animation: sway  13s ease-in-out infinite alternate; animation-delay: -7s;
          transform-box: fill-box; transform-origin: 50% 0%; } /* hanging accent */

@keyframes drift { from { transform: translate3d(-3px, 0, 0); } to { transform: translate3d(3px, -1px, 0); } }
@keyframes sway  { from { transform: rotate(-1.5deg); }        to { transform: rotate(1.5deg); } }
@keyframes pulse { from { opacity: 0.55; }                    to { opacity: 0.9; } }
@keyframes cross { from { opacity: 0; transform: translateX(0); } 5%, 95% { opacity: 1; } to { opacity: 0; transform: translateX(var(--span, 800px)); } }
```

**Gentle pointer parallax.** Normalize the pointer to `--px`, `--py` in -1..1, clamp, offset by a few pixels scaled by depth, ease smoothly, and enable only for fine hover pointers. Use the `translate` property so parallax does not overwrite keyframe `transform`.

```js
const scene = document.querySelector(".scene");
const fine = matchMedia("(hover: hover) and (pointer: fine)");
const reduce = matchMedia("(prefers-reduced-motion: reduce)");
if (scene && fine.matches && !reduce.matches) {
  scene.addEventListener("pointermove", (e) => {
    const r = scene.getBoundingClientRect();
    const px = Math.max(-1, Math.min(1, ((e.clientX - r.left) / r.width) * 2 - 1));
    const py = Math.max(-1, Math.min(1, ((e.clientY - r.top) / r.height) * 2 - 1));
    scene.style.setProperty("--px", px.toFixed(3));
    scene.style.setProperty("--py", py.toFixed(3));
  });
  scene.addEventListener("pointerleave", () => {
    scene.style.setProperty("--px", "0");
    scene.style.setProperty("--py", "0");
  });
}
```

```css
@media (hover: hover) and (pointer: fine) {
  .layer { transition: translate 600ms ease-out; }
  .layer--back { translate: calc(var(--px, 0) * 2px) calc(var(--py, 0) * 1px); }
  .layer--mid  { translate: calc(var(--px, 0) * 4px) calc(var(--py, 0) * 2px); }
  .layer--fore { translate: calc(var(--px, 0) * 6px) calc(var(--py, 0) * 3px); }
}
```

**Pause control (mandatory).** Motion that starts by itself, lasts over 5 seconds and shares the page with other content needs a way to pause it ([WCAG 2.2.2](https://www.w3.org/WAI/WCAG22/Understanding/pause-stop-hide.html), Level A). `prefers-reduced-motion` does not replace it. Remember the choice, and use the same switch to rest the scene while it is off-screen and after two minutes without input.

```html
<button type="button" data-pause aria-pressed="false">Pause motion</button>
```

```js
const scene = document.querySelector(".scene");
const button = scene.querySelector("[data-pause]");
let paused = localStorage.getItem("scene-paused") === "1";
let onScreen = true, idle = false, timer;
const update = () => {
  scene.toggleAttribute("data-still", paused || idle || !onScreen);
  button.setAttribute("aria-pressed", String(paused));
};
button.addEventListener("click", () => {
  paused = !paused;
  localStorage.setItem("scene-paused", paused ? "1" : "0");
  update();
});
new IntersectionObserver(([entry]) => { onScreen = entry.isIntersecting; update(); }).observe(scene);
const wake = () => {
  clearTimeout(timer);
  timer = setTimeout(() => { idle = true; update(); }, 120_000);
  if (idle) { idle = false; update(); }
};
for (const type of ["pointermove", "pointerdown", "keydown", "scroll"]) addEventListener(type, wake, { passive: true });
wake();
update();
```

```css
.scene[data-still] .scene__art, .scene[data-still] .scene__art * { animation-play-state: paused !important; }
.scene[data-still] .layer { translate: none; }
/* The button needs JavaScript, so without it nothing moves. */
@media (scripting: none) {
  [data-pause] { display: none; }
  .scene__art, .scene__art * { animation: none !important; }
}
```

**Reduced motion (mandatory).** Stop loops and reset parallax, keep the composed static scene.

```css
@media (prefers-reduced-motion: reduce) {
  .scene *, .scene *::before, .scene *::after { animation-play-state: paused !important; }
  .scene .layer { translate: none !important; transition: none !important; }
}
```

## 5. Gotchas and checklist

- [ ] Text and links pass contrast over the busiest frame of the art (scrim or flat text band if not).
- [ ] Motion stays out of the text, form, and link zones (one of the four legibility patterns).
- [ ] Decorative layers have `aria-hidden="true"` and `pointer-events: none`.
- [ ] Scene is clipped (`overflow: hidden`, `contain: paint`); no horizontal scroll.
- [ ] Scene height is reserved, and the text's bottom padding uses the same length as the base band, never a %; no layout shift when art loads.
- [ ] Only `transform`, `translate`, and `opacity` animate.
- [ ] Durations differ and delays are negative; no visible shared loop.
- [ ] Amplitudes within budget, travelers slow and faded at both ends; motion is not noticeable while reading.
- [ ] Parallax runs only under `(hover: hover) and (pointer: fine)`.
- [ ] `prefers-reduced-motion: reduce` leaves a clean static scene.
- [ ] A visible, keyboard-reachable pause control stops everything and is remembered.
- [ ] Loops pause while off-screen and after two minutes without input.
- [ ] Processor use measured with the scene moving and still.
- [ ] SVG rotations set `transform-box: fill-box` and a sensible `transform-origin`.
