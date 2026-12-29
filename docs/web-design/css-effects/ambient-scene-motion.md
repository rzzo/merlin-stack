# Ambient scene motion: subtle living footers, heroes, and quiet surfaces

- **Source:** [@hussain_mu20778, "Stop designing static screens"](https://x.com/hussain_mu20778/status/2116410662742360226) (2026-10-31), quoting [@hussain_mu20778, "Footer design"](https://x.com/hussain_mu20778/status/2115291798390350262) (2026-10-28)
- **Also inspired by:** [@daman76752, animated footers](https://x.com/daman76752/status/2137175619108471293) (2026-12-27), [@colton__tollett, scroll-reveal footer](https://x.com/colton__tollett/status/2062519748865241535) (2026-06-04), [MengTo/Skills: animation-systems](https://github.com/MengTo/Skills/blob/main/agent-skills/web-design/animation-systems/SKILL.md) and [cinematic-scroll-storytelling](https://github.com/MengTo/Skills/blob/main/agent-skills/web-design/cinematic-scroll-storytelling/SKILL.md) (MIT), [mblode/agent-skills: ui-animation](https://github.com/mblode/agent-skills/blob/main/skills/ui-animation/SKILL.md) (MIT), [jakubantalik/transitions.dev](https://github.com/jakubantalik/transitions.dev) (custom license: use allowed, no redistribution of the library; concepts only)
- **Author:** @hussain_mu20778 (primary); @daman76752 and @colton__tollett (inspiration)
- **Date added:** 2026-12-27

## Summary

A footer (or hero) drawn as a layered scene with slow, small ambient motion, so the page feels alive while the typography and links stay the focus.
The X posts show the look; the CSS/SVG patterns, motion budgets, creative menu, and legibility layouts below are implementation notes added for reuse (marked "note:").

## What the sources show

### @hussain_mu20778

- Quoted post, "Footer design": three tall crops of one footer. Top: brand, blurb, social icons, copyright on pale paper. Bottom: a painted lakeside landscape (mountains, village, cypress trees, a sailboat, foreground foliage). The link columns sit on the plain paper above the scene.
- Main post: "🔥 Stop designing static screens. \"Motion is the new first impression\"", with an ~8 s video of the same footer as a desktop layout.
- In the video the sailboat drifts slowly across the lake from left to right, and the water reflections shift. The text, links, and icons do not move. The scene sits in the lower band; the text sits on flat paper above it.
- No implementation, code, or timing is given in either post. Search returned no replies in either thread.

### @daman76752

- Post: "many of you were asking to add animation to these footers. so there we go", with four animated footer clips (8-10 s each).
- Clip 1: a pale paper footer with a newsletter form on the left and a painted cherry-blossom, pagoda, and bridge scene on the right. Frame comparison shows the movement stays in the right-hand scene; the left text and form area stays still.
- Clip 2: a flat blue sky over illustrated clouds, a tree, and fields. Brand and link columns sit on the plain sky at the top. Clouds drift, and small birds cross the open sky.
- Clip 3: a plain light wall with link columns in the middle-left, a blossom branch at the left edge, and a hanging lantern at the right edge. The center stays still; the lantern's glow changes and the branch moves at the edges.
- Clip 4: a flat purple upper area holding the newsletter form and link columns, with a painted cloud bank along the bottom and tiny star-like specks.
- A reply calls "the lantern one" calm; the author replies only with emoji.

### @colton__tollett

- Post: "Scroll-reveal footer. Page overlay lifts to expose footer info layer underneath. Subtle chevron morph made with custom SVG tool."
- The video shows a beige page panel with rounded bottom corners sliding up to uncover a dark navy footer with a large wordmark and small link columns. A different idea from ambient loops: the footer is revealed by scroll, not kept moving.

### Motion skills (concepts)

- MengTo `animation-systems` (MIT): animate for hierarchy, feedback, attention, continuity, or polish, otherwise delete it; restraint (one strong moment, the rest supporting); prefer `transform`/`opacity`, avoid width/height/top/left and expensive filters on large areas; always support `prefers-reduced-motion`, keep content visible.
- MengTo `cinematic-scroll-storytelling` (MIT): footer parallax reveal (footer moves from `yPercent: -12` and `autoAlpha: 0.85` to rest, scrubbed to scroll), parallax kept subtle so it does not harm readability, reduced-motion users get static content, build the static page first.
- mblode `ui-animation` (MIT), including its `svg-animation` reference: "ambient life" is for illustration (empty-state art, hero scenes), never interface icons; barely perceptible looping motion with non-syncing durations so layers never line up, which is what makes it read organic; example amplitudes of 1.5 px float and 2° rotate; pause loops off-screen; `transform` and `opacity` only; SVG transforms on a wrapper with `transform-box: fill-box`; gate hover behind `@media (hover: hover) and (pointer: fine)`; under reduced motion pause looping decorations with `animation-play-state: paused` rather than removing them.
- transitions.dev (custom license): each transition ships a `@media (prefers-reduced-motion: reduce)` guard and shared motion tokens; its library is UI-state transitions, so only the reduced-motion and restraint ideas carry over. No code copied.

## Technique (note: implementation added for reuse)

### 1. Art direction

- Living scene over a static illustration: slow ambient motion, never competing with type or CTAs.
- At least three depth layers: background, midground, foreground (SVG groups or stacked elements).
- Footer as a closing scene: the scenery can be anything that fits the brand (see the creative menu), and links stay crisp.
- Build the static composition first; add motion after it reads well still.

### 2. Creative menu (genre-agnostic)

Pick one motif that fits the brand. Works for footers, heroes, empty states, section dividers, and cards.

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

### 3. Compositional legibility patterns (from @daman76752's four clips)

1. **Motion-zone isolation.** Keep drifting particles or scenery in one edge or corner (for example the right side), so motion never passes behind forms, inputs, or link columns.
2. **Flat calm text beds.** Moving details (tiny silhouettes, particles, faint drift) stay small and peripheral; flat, uncluttered bands hold the navigation and type.
3. **Single-focal-point peripheral physics.** Generous quiet space in the center, one slow physical accent at the far edge (a hanging lantern or tassel, one mechanical part).
4. **Calm-top / animated-base split.** Crisp high-contrast links on a flat upper canvas; a slow horizontal layer (cloud bank, waves, horizon glow) anchors the bottom; a few sparse accents pulse gently in opacity.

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

/* 1. Motion zone on the right only, fading out toward the text */
.scene__art--right {
  left: 45%;
  -webkit-mask-image: linear-gradient(to right, transparent, #000 18%);
  mask-image: linear-gradient(to right, transparent, #000 18%);
}

/* 4. Animated base band; text lives above it */
.scene { --base: clamp(8rem, 18vw, 16rem); } /* one height for both: a % padding follows the width */
.scene__art--base { top: auto; height: var(--base); }
.scene__content--top { padding-bottom: var(--base); }
```

For pattern 2, give the text block its own flat background (solid color or a scrim gradient) rather than relying on the art being quiet there.

### 4. GPU-composited motion only

Animate `transform` and `opacity`. Do not animate `top`, `left`, `width`, `height`, or `filter: blur()`.

**Measure the cost.** `transform` and `opacity` are cheap per layer, not free: a full-page scene can hold a quarter of a fast laptop core for as long as the page is open. Check the browser's task manager with the scene moving and still. If moving costs more than a few percent on a page people leave open, cut layers, shrink the moving area, or shorten the idle rest.

note: one full-page scene measured about 26% of one core on an M4 Max in Chromium while moving, and 2 to 3% while resting.

### 5. Non-syncing durations and negative delays

Use different prime-ish durations (`7s`, `11s`, `13s`, `19s`, `23s`) and negative `animation-delay` so layers start mid-cycle and never line up into a visible loop.

```css
.cloud  { animation: drift 23s ease-in-out infinite alternate; animation-delay: -5s; }
.boat   { animation: drift 19s ease-in-out infinite alternate; animation-delay: -11s; }
.leaves { animation: sway  11s ease-in-out infinite alternate; animation-delay: -3s;
          transform-box: fill-box; transform-origin: 50% 100%; }
.traveler { animation: cross 90s linear infinite; animation-delay: -40s; }
.glint  { animation: pulse 7s  ease-in-out infinite alternate; animation-delay: -2s; }
.accent { animation: sway  13s ease-in-out infinite alternate; animation-delay: -7s;
          transform-box: fill-box; transform-origin: 50% 0%; } /* hanging lantern */

@keyframes drift { from { transform: translate3d(-3px, 0, 0); } to { transform: translate3d(3px, -1px, 0); } }
@keyframes sway  { from { transform: rotate(-1.5deg); }        to { transform: rotate(1.5deg); } }
@keyframes pulse { from { opacity: 0.55; }                    to { opacity: 0.9; } }
@keyframes cross { from { opacity: 0; transform: translateX(0); } 5%, 95% { opacity: 1; } to { opacity: 0; transform: translateX(var(--span, 800px)); } }
```

### 6. Small-amplitude budget

- In place: drift 1-4 px, sway 1-3°, opacity pulse about 0.55 to 0.9.
- Travelers (the source's sailboat, @daman76752's birds and clouds) may cross the whole scene if they are small, one or two at a time, clear of text, slow (a minute or more for a boat, several for clouds), and fade in and out at the ends.
- If the motion is noticeable at a glance while reading, reduce it.

### 7. Gentle pointer parallax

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

note: the `translate` property is used so parallax does not overwrite the `transform` used by the keyframe loops. Offsets stay within a few pixels and grow with layer depth.

### 8. Pause control and resting (mandatory)

Motion that starts by itself, lasts over 5 seconds and shares the page with other content needs a way to pause it ([WCAG 2.2.2](https://www.w3.org/WAI/WCAG22/Understanding/pause-stop-hide.html), Level A). `prefers-reduced-motion` does not replace it. Remember the choice, and use the same switch to rest the scene while it is off-screen and after two minutes without input.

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

### 9. Reduced motion (mandatory)

```css
@media (prefers-reduced-motion: reduce) {
  .scene *, .scene *::before, .scene *::after {
    animation-play-state: paused !important;
  }
  .scene .layer { translate: none !important; transition: none !important; }
}
```

The composed static scene stays visible.

## Gotchas

- Contrast: check text and links over the busiest frame of the art, not the still. Add a scrim or keep text on a flat band.
- Decorative layers: `aria-hidden="true"` and `pointer-events: none`, so they never block links or reach screen readers.
- Clip the scene with `overflow: hidden` (and `contain: paint`) so drifting layers do not cause horizontal scroll.
- Reserve the scene's height so nothing shifts when art loads.
- Reduced motion alone does not meet WCAG 2.2.2. The scene also needs a pause control (section 8).
- `padding-bottom` in % is a share of the container's width, not its height. Give the base band and the text above it one shared length.
- `content-visibility: auto` does not reliably pause an off-screen scene. Use the IntersectionObserver in section 8.
- SVG rotation needs `transform-box: fill-box` or it pivots around the SVG origin.
- Parallax only on fine pointers; touch devices get the plain loop or the still scene.
- Scroll-reveal footers (overlay lifting away) are a separate pattern; keep the revealed footer links reachable by keyboard.

## Related

- [Taste Skill 2.6: frontend art direction](../ux-process/taste-skill-2-6.md)
- [Better gradients](../color/ui-gradients.md)
- [Creating beveled corners with corner-shape](bevel-corners.md)
- [Soft UI (neumorphic) shadows](../ui-patterns/soft-ui-shadows.md)
- [Button size and shadow](../ui-patterns/ui-button-design.md)
