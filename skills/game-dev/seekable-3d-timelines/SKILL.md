---
name: seekable-3d-timelines
description: Use when building a browser 3D scene, cinematic flythrough, or interactive weather/day-night cycle with a scrubbable timeline, pause/rewind controls, URL timestamp links, or deterministic offline video export.
---

# Seekable cinematic timelines for browser 3D

Doc: https://github.com/rzzo/merlin-stack/blob/master/docs/game-dev/3d-art/seekable-3d-timelines.md
Credit: @thelazyluigi ([Campfire](https://github.com/LazyLuigi/campfire), [BaroviAstra](https://github.com/LazyLuigi/BaroviAstra), [Rubcraft](https://github.com/LazyLuigi/Rubcraft), [X post](https://x.com/thelazyluigi/status/2134055333589131749))

## Steps

1. **Split time into two clocks.**
   - **Playhead time (`t`):** Scrubbable, loop-wrapped timeline position that drives all world state (sun angle, weather, snow/ice/wetness accumulation, color grading, audio cues).
   - **Continuous running clock:** Monotonic elapsed time that never jumps on loop wrap, driving ambient high-frequency motion (flames, grass sway, turbulence).
2. **Express all persistent surface states as closed-form functions of `t`.** Never accumulate snow, puddles, hail, or fire heat with `state += rate * dt`. Use overlapping smoothstep envelopes so scrubbing backward or jumping to any timestamp restores the exact ground state immediately:

```ts
function smoothstep01(a: number, b: number, t: number): number {
  const u = Math.min(1, Math.max(0, (t - a) / (b - a)));
  return u * u * (3 - 2 * u);
}
function envelope(a: number, b: number, c: number, d: number, t: number): number {
  return smoothstep01(a, b, t) * (1 - smoothstep01(c, d, t));
}
```

3. **Drive lighting and diurnal effects from a Hermite-interpolated solar clock.** Map `t` to solar hour with shared tangents at keyframes so dawn and dusk linger naturally, and derive shadow direction, sky tint, and dew/evaporation windows from solar hour.
4. **Integrate variable wind speed analytically instead of multiplying `t * wind`.** For piecewise-smoothstep wind keyframes `(t_i, w_i)`, integrate each completed segment as `span * 0.5 * (w0 + w1)` and the active segment as `span * (w0 * u + (w1 - w0) * u^3 * (1 - 0.5 * u))`. For loops, add `completedLoops * loopWindTotal` so clouds never rewind when gusts subside or snap at loop end.
5. **Put discrete events and audio cues in static tables.** Store lightning strikes (timestamp, position, intensity, acoustic delay) and sound pops in deterministic arrays evaluated from `t`.
6. **Keep camera controls live while paused and wire URL seek params.** Freeze `t` on pause without stopping rendering or orbit controls, and support `?t=<seconds>` (and optional `?route=`) so any moment can be bookmarked, tested, or exported frame-by-frame deterministically.

## Gotchas

- Multiplying `time * windSpeed` makes clouds and mist scroll backward whenever wind speed decreases; always integrate wind speed analytically.
- Any stateful per-frame lerp (exposure, color grading, particle counts) will show stale visuals after a timeline jump; compute them directly from `t` or reset them on seek.
