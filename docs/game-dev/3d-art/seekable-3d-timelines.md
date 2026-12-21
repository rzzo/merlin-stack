# Seekable cinematic timelines for browser 3D

- **Source:** [X post — Campfire Three.js scene](https://x.com/thelazyluigi/status/2134055333589131749)
- **Source:** [X post — Rubcraft FPV tour & scrubbable timeline](https://x.com/thelazyluigi/status/2132220621794718096)
- **Source:** [LazyLuigi/campfire](https://github.com/LazyLuigi/campfire) (`src/score.js`, `docs/effects.md`)
- **Source:** [LazyLuigi/BaroviAstra](https://github.com/LazyLuigi/BaroviAstra) (`src/journey.ts`, `docs/ARCHITECTURE.md`)
- **Source:** [LazyLuigi/Rubcraft](https://github.com/LazyLuigi/Rubcraft)
- **Author:** @thelazyluigi
- **License note:** No license file in upstream repos; distilled from concepts and public posts without copying code verbatim.
- **Date added:** 2026-12-20

## Summary

Drive weather, lighting, surface accumulation (snow, ice, dew, puddles), and audio cues as pure deterministic functions of playhead time `t` so scrubbing backward or jumping via URL parameters reproduces the exact world state immediately. Keep continuous ambient motion (flames, grass sway, cloud turbulence) on a separate monotonic clock or analytical time integral so loops never hitch or play in reverse.

## Technique

1. **Separate timeline state from continuous motion.** Maintain two distinct time domains:
   - **Playhead time (`t`):** Wraps over the track duration (e.g., 143.2 s for a 3-day cycle) and drives every narrative or environmental state—solar hour, storm intensity, rain, hail, snowpack, melt, fire heat, lightning cues, and color grading.
   - **Continuous running clock:** Increments monotonically across loop boundaries to drive high-frequency ambient animations (flame tongues, wind eddies, foliage sway) so the scene never snaps when the timeline loops or pauses.
2. **Compute persistent surface state directly from `t`, never by frame-to-frame integration.** Do not accumulate snow, ice, wetness, or fire recovery with `state += rate * dt`. Instead, express each state as a closed-form curve of `t` built from overlapping smoothstep rise/fall envelopes (`span(a, b, c, d) = smoothstep(a, b, t) * (1 - smoothstep(c, d, t))`). Jumping from day 3 thaw back to night 1 immediately removes snow, restores hail, and quiets the fire.
3. **Use Hermite / smoothstep keyframes for solar and weather cues.** Map playback time to solar hour using Hermite interpolation with shared tangents at keyframes so the sun naturally lingers at dawn and dusk. Drive shadows, sky tint, and dew/evaporation windows from solar hour rather than raw track time so they stay consistent across multi-day loops.
4. **Integrate variable-speed wind analytically for seekable advection.** If clouds or blowing mist scroll at a variable wind speed `w(t)`, multiplying `t * w(t)` causes clouds to run *backward* whenever a squall subsides. Instead, compute the exact analytical integral of the piecewise-smoothstep wind curve from `0` to `t` so total wind distance is order-independent when scrubbing and strictly forward-moving.
5. **Tie discrete events and audio to shared cue tables.** Store lightning strikes (time, position, intensity, acoustic thunder delay) and fire pops in static cue arrays evaluated against playhead time. Synchronize camera controls so users can pause playback and orbit freely while the playhead stays frozen.
6. **Support URL-driven seeking and deterministic export.** Read `?t=<seconds>` (and optional route/chapter parameters) at startup to jump straight to any moment for testing, stills, or offline frame-by-frame video export using the same clock for picture and sound.

## Key formulas and pseudocode

Original pseudocode for closed-form weather envelopes and exact smoothstep wind integration:

```ts
// Closed-form rise/fall envelope: 0 before a, 1 between b..c, 0 after d
function smoothstep01(a: number, b: number, t: number): number {
  const u = Math.min(1, Math.max(0, (t - a) / (b - a)));
  return u * u * (3 - 2 * u);
}

function envelope(a: number, b: number, c: number, d: number, t: number): number {
  return smoothstep01(a, b, t) * (1 - smoothstep01(c, d, t));
}

// Analytical integral of wind speed w(u) = lerp(w0, w1, 3u^2 - 2u^3) over [0, u]
// Integral of (3u^2 - 2u^3) du is u^3 - 0.5 * u^4 = u^3 * (1 - 0.5 * u)
// Over a completed segment of length span (u = 1), average speed is 0.5 * (w0 + w1).
function integrateWindDistance(keyframes: { t: number; wind: number }[], time: number): number {
  let dist = 0;
  for (let i = 0; i < keyframes.length - 1; i++) {
    const a = keyframes[i], b = keyframes[i + 1];
    const span = b.t - a.t;
    if (time >= b.t) {
      dist += span * 0.5 * (a.wind + b.wind);
    } else {
      const u = Math.min(1, Math.max(0, (time - a.t) / span));
      dist += span * (a.wind * u + (b.wind - a.wind) * (u * u * u) * (1 - 0.5 * u));
      break;
    }
  }
  return dist;
}
```

- note: For looping tracks, add `completedLoops * totalLoopWindDistance` to the cloud phase so clouds drift seamlessly across the loop wrap without jumping back.

## Gotchas

- **Multiplying `time * windSpeed` reverses motion:** When wind speed drops after a storm, the product `t * w(t)` decreases and scrolls clouds backward. Always integrate wind speed over time instead.
- **Hidden stateful accumulators break scrubbing:** Any particle spawn counter, puddle depth, or color-grading lerp that relies on the previous frame will show stale state after a jump or rewind.
- **Pausing vs. camera movement:** Freeze playhead time `t` on pause, but keep the render loop and camera orbit controls alive so users can inspect frozen scenes (like snowflakes on the lens or lightning mid-flash).

## Related

- [AI design-brief prompt and reference-repo workflow for browser 3D worlds](ai-3d-world-brief.md)
- [Baked 2D flow-sim fire atlas with flow-advected interpolation](../vfx/baked-flow-fire-atlas.md)
- [Papercraft pop-up dioramas in three.js](papercraft-diorama-threejs.md)
