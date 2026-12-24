# nano-code2video: lean, deterministic code for procedural videos

- **Source:** [NVlabs/nanolize `nano-skill/nano-code2video`](https://github.com/NVlabs/nanolize/tree/main/nano-skill/nano-code2video) (`SKILL.md`, `references/`, `assets/capture.cjs`)
- **Source:** [NVlabs/nanolize README](https://github.com/NVlabs/nanolize) (install notes, Code2Video averages, film list)
- **Source:** [nanolize/code2video-nano](https://github.com/nanolize/code2video-nano) (benchmark source: 21 briefs, 23 no-skill vs with-skill pairs)
- **Source:** [Code2Video showcase page](https://nanolize.github.io/nanolize-code2video-page/) (side-by-side videos and metrics)
- **Source:** [Relay Station film, `code2video-relay-station` branch](https://github.com/NVlabs/nanolize/tree/code2video-relay-station)
- **Author:** NVIDIA Research (NVlabs)
- **License:** Apache-2.0 (`Copyright (c) 2026 NVIDIA CORPORATION & AFFILIATES`), so redistribution with the license and attribution is allowed. The library copy keeps `references/`, `assets/` and the upstream `LICENSE` intact. The benchmark repo and the Relay Station branch have no license file of their own, so this doc only summarizes them.
- **Date added:** 2026-12-23

## Summary

An agent skill for writing the code behind a procedural video ("code2video"): animations, explainers, shader films, Blender/Three.js/C++/2D renders, and synced procedural audio. It aims for the smallest code (counted in `cl100k_base` tokens) that renders exactly the declared video, reached in few agent turns, without lowering quality or cutting anything the brief asks for.
The method: a flat 1–4 file deliverable, one shot table, shared helpers, one direct render path with no CLI or config scaffolding, fixed seeds, 1–2 contact-sheet look-dev passes, and one final QA pass.

## Pipeline, step by step

1. **Plan in scratch first** (never commit planning notes). Hard-code `W, H, FPS, DUR` (and `SR = 44100` for audio) as literals, with `N_FRAMES = int(round(DUR * FPS))` and `N_SAMPLES = int(round(DUR * SR))`.
2. **Read only your stack's reference** (table below), plus `references/audio.md` if audio is needed. Never load unrelated stacks.
3. **Keep a flat 1–4 file deliverable** (`depth <= 1`): "Everything `bash render.sh` does not read does not exist in the repo." Keep a separate driver apart from the scene so look-dev edits never touch it.
4. **Put the shot list in one table**: acts, shots, camera moves, palettes, captions and audio cues as one tuple/struct table (`SHOTS = [(t0, t1, ...), ...]`) or relative durations driven by one loop. Never write one scene script or shader per act.
5. **Define shared primitives first**: `ease`, `lerp`, `TAU`, camera/projection, shader builders (`fsq`, `U`), geometry/material factories, a cached font loader, and audio helpers (`span`, `filt`, `put`). Extract a helper on the 2nd repetition.
6. **Size guide:** typical 24–60 s single-stack pieces, audio included, land around 150–600 lines, not counting a driver copied from `assets/`. Longer or more complex films scale up. Never drop required details to hit a line count.
7. **Leave out outer scaffolding** unless the prompt asks for it:
   - No CLI, env switches or config layers (`argparse`, `${W:-960}`, `FULL`/`DRAFT`/`--preview`, JSON config, checkpoint/resume logs). Smoke-test shorter runs with temporary shell overrides in `/tmp`.
   - Exceptions: a driver copied from `assets/` stays byte-identical except its spec line (timestamp preview included), and a full render prints one `stderr` progress line per ~180 frames.
   - No README, `.gitignore`, `requirements.txt`, lockfiles, `docs/`, contact-sheet or probe scripts, preview UIs, or ports. A 2–3 line header comment in `render.sh` is enough.
   - Use engines from the installed environment. Never vendor `node_modules/`, library copies, stubs or lockfiles.
   - No scratch residue: previews, frame dumps and debug scripts stay in `/tmp` or get deleted, along with unused imports, dead functions and unreferenced constants.
8. **Write compact code:**
   - Module-level execution and flat functions instead of single-caller `main()`, `Renderer`, `Scene` or `Film` classes.
   - No docstrings, section banners, commented-out code or prose comments (a rare 1-line note for a non-obvious constant, unit or seed is fine).
   - Destructured imports (`const {sin,cos,PI}=Math`), `1` over `1.0`, MIDI/Hz literals with `bar % n` chord tables, struct-of-arrays field loops, terse helper names.
   - One shader with `#define SCENE` variants. Generate curves, meshes, terrains and audio from formulas with fixed, component-isolated PRNG seeds instead of big literal arrays. Use vectorized blocks.
9. **Keep a safety floor:**
   - Skip unreachable internal checks, except for audio bounds and exact A/V parity: `put()` stays within `[0, N_SAMPLES)`, frame and sample counts match `DUR` exactly with no muxer stream-truncation flags, and audio is finite, non-clipping and non-silent before muxing.
   - Keep `set -euo pipefail` in `render.sh` and surface shader, subprocess and render failures immediately.
10. **Polish floor ("Compact Is Not Plain"):** at 720p, titles/captions >= 40 px with high contrast, clear title and end cards, persistent beat/section cues, and smooth camera motion, grading, AA or glow.
11. **Low-turn workflow.** The skill says 95%+ of tokens in multi-turn runs come from `turns × context_size`, not code output.
    1. Fix all PRNG seeds (`np.random.default_rng(7)`) and the RNG draw order. Never use wall-clock time or set order.
    2. Check GPU, tools and paths in one shell call, then write code.
    3. Copy or adapt the stack's capture/pipe skeleton as-is.
    4. Look-dev: render 6–8 keyframes across all acts into `/tmp`, tile them into ONE contact-sheet JPEG (`tile=3x2` or `4x2`, ~1440 px wide, `-q:v 2`), inspect it in one image view, fix defects, and verify with one updated sheet. Never view 10+ single frames. In the last fix, remove unrequested switches and dead code.
    5. Run `bash render.sh` once end-to-end from a clean output directory, polling every 90–120 s or waiting once, and read the `stderr` progress lines.
    6. Final QA in one shell command: `ffprobe` (resolution, FPS, frame count, matching A/V duration, audio peak/RMS, optional stream SHA-256) plus ONE contact sheet of the check timestamps (title at peak brightness, mid-act shots, end card). If the film has text, add a 1:1 crop of a title frame. Delete `/tmp` scratch and confirm only `render.sh` plus the required sources and assets remain.

## Per stack

| Stack | Reference | Deliverable |
|---|---|---|
| Python 2D (`numpy` / `PIL` / `cairo`), Matplotlib / Manim | `references/python2d.md` | `render.py`, `render.sh` (+`audio.py` only if audio > ~120 lines) |
| `moderngl` / OpenGL + GLSL | `references/moderngl.md` | `render.py` (+`scene.frag` with `#define SCENE` variants), `render.sh` |
| Blender (`bpy`) | `references/blender.md` | `scene.py` (all shots and cameras), `render.sh` |
| Browser / JS (Three.js / Canvas) | `references/threejs.md` | `render.sh`, `capture.cjs`, `scene.js`, `audio.py` |
| Pure C++17 + `ffmpeg` | `references/cpp.md` | `render.cpp`, `render.sh` |
| Procedural audio (`numpy` / `scipy`) | `references/audio.md` | inline, `audio.py`, or inside `render.cpp` |

**Python 2D.** `render.py` pipes raw `rgb24` frames to `ffmpeg` on stdout. `SHOTS` maps time ranges to draw functions, and `frame(t)` picks the active shot. Fonts are cached with `functools.lru_cache`. Parallel CPU segments: `for i in {0..7}; do python3 render.py "$i" 8 & done; wait`, then a deterministic concat. Matplotlib/Manim: create the figure and artists once and update with `set_data`; use one Manim `Scene` iterating a beat table.

```bash
python3 render.py | ffmpeg -y -f rawvideo -pix_fmt rgb24 -s 1280x720 -r 30 -i - \
  -i build/audio.wav -c:v libx264 -preset fast -crf 18 -pix_fmt yuv420p -c:a aac -b:a 192k out/final.mp4
```

**moderngl.** A standalone context renders into an FBO with a fullscreen quad. `fsq(**defs)` compiles the shared `scene.frag` with `#define` variants, `PASSES = [fsq(SCENE=i) for i in range(1, 4)]` builds the passes, and `U(pr, **kw)` sets only the uniforms a program has. Pipe `fbo.read(components=3)` to stdout. The `ffmpeg` line adds `-vf vflip`.

**Blender.** `blender -b -P scene.py -a` writes `build/f####.png`, then `ffmpeg -framerate 30 -i build/f%04d.png` encodes. One factory per primitive family plus a shared node helper. Camera moves come from a `SHOTS = [(f0, f1, cam_pos, cam_target), ...]` loop, and repeated geometry from a `PROPS` tuple table. For look-dev keyframes, replace `-a` with `-f 30 -f 150 ...` in a one-off command.

**Three.js.** Copy `assets/capture.cjs` and never retype it. Change only line 4 to the brief's numbers:
`cp <skill folder>/assets/capture.cjs . && sed -i '4s/.*/const W=1920,H=1080,FPS=60,DUR=24,N=Math.round(FPS*DUR)/' capture.cjs`
- `capture.cjs` serves `scene.js`, `three` and `three/addons/` through an importmap on loopback, and launches headless Chromium/Chrome/Edge with Vulkan ANGLE.
- It calls `window.initFilm(W,H)`, then per frame `draw(t)` + `gl.readPixels`, and POSTs each frame as a `Blob` from 2 ping-pong buffers, with `gc()` every 16 frames (~25 ms/frame at 1080p on a GPU).
- It pipes straight into `ffmpeg` (`libx264 -preset fast -crf 15`, BT.709) and stops with a non-zero exit on any short frame, WebGL, page, console or `ffmpeg` error.
- Preview: `node capture.cjs DIR 1 7 13 19 23` writes half-size JPEGs at those seconds.
- `scene.js` exports `window.initFilm = async (W, H) => ({ draw(t){...}, gl })`. `draw(t)` depends on `t` alone and is built from the `SHOTS` table.
- Set `postQuad.frustumCulled = false` on fullscreen post-process planes to avoid black frames on camera turns.
- Mux: `ffmpeg -i build/silent.mp4 -i build/audio.wav -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac ...`.
- A 2D-canvas film writes its own driver with the same transport.

**C++17.** `g++ -O3 -std=c++17 render.cpp -o build/render`. `render.cpp` writes `build/audio.wav` first, then streams raw `rgb24` frames to stdout.

**Audio.** Put it inline in the Python main script (2D, moderngl), or in `audio.py` if > ~120 lines. Browser/JS and Blender use `audio.py` (runs in < 1 s, decoupled from scene edits, with its own cue table). C++ synthesizes inside `render.cpp`. Helpers: `span(d)`, `filt(x, fc, btype)` (one filter instead of separate lp/hp/bp), `note(m, d)` from a MIDI number, and `put(x, t0, g, pan)` bounded to `[0, N_SAMPLES)`. An `assert` fails loudly on NaN/Inf, silent audio, or a wrong length. The mix is normalized to a 0.88 peak and written as 16-bit stereo WAV.

## Benchmarks and film example

- **Averages** (README): across 23 side-by-side comparisons, runs with nano-skill average **51.4% smaller code, 68.7% fewer session tokens, and 53.2% lower cost**.
- **Setup:** 21 briefs across Blender Cycles, ModernGL + GLSL, Three.js + WebGL and a pure C++17 ray tracer. Abyssal Bloom and Cyber Harbor Bridge each have two pairs, one per model. Models: GPT-6.3 Astra (xhigh) and Claude Fable 5.2 (xhigh). Each pair is the model alone vs the same model with nano-skills on the same brief.
- **Range:** code size fell 30.6% (Samurai Storm) to 88.4% (Alpine River Flyover). Session tokens fell 1.0% (Neon City) to 86.7% (Black Hole Horizon). Cost fell 15.5% (Neon City) to 76.3% (Concorde Chasing the Sun).
- **File counts** (`sources.csv`): with-skill versions list 2–4 source files. For example, Wandering Earth Elevator went from 26 files to 3, Three Horizons from 12 to 3, and Concorde from 27 to 4.
- **Caveats from the sources:**
  - Alpine River Flyover "was part of the development set used while designing nano-skills, so its figures may be optimistic."
  - Several comparisons note that both videos "passed a media-spec check; no blind visual review or independent image score was performed."
  - The benchmark repo says "Full renders were not verified for this release."
  - Many costs are marked estimated.
- **Relay Station film:** a 15 s 4K film (3 shots, 360 frames, 3840 × 2160 at 24 fps, with sound). Every object, surface, light, camera move and sound is generated by Python and rendered with Blender Cycles, with no outside textures, models, HDRIs or audio. It needs Blender 4.5 LTS and an NVIDIA GPU with CUDA (~7 GB free).
  - The full render takes about 12.5 GPU-hours on one H100. `preview` takes about 8 minutes and renders the middle frame of each shot.
  - The scene, shot and sound code "was written by AI coding agents working as a film crew."
  - Rebuild check (`VERIFIED.md`, 2026-12-21): scene files match with 0 differences, the sound is byte-identical, and the cut is byte-identical with the same ffmpeg build. Frames agree to the renderer's noise floor (64.0 dB PSNR average, 56.2 dB lowest), not byte for byte.
  - Some render sessions come out in a second state where the wind-blown snow sits differently, so the script re-renders a session when a frame doesn't match.
  - note: The film's scene code is large (~41k lines across `scene/`, `kit/` and `sound/`), so it reads as a showcase of a fully procedural film rather than a small-code example. The branch doesn't say which skill version produced it.

## Gotchas

- `capture.cjs` needs a WebGL scene and installed `three` + `playwright-core`. Raw `Uint8Array` POST bodies are ~12× slower, and un-collected Blobs die with `ERR_BLOB_OUT_OF_MEMORY`.
- moderngl and the capture driver read bottom-up pixels, so their `ffmpeg` lines use `vflip`.
- Don't use muxer stream-truncation flags to hide A/V length drift. Make `N_FRAMES` and `N_SAMPLES` exact.
- Don't fake compactness with line-golf that inflates tokens, and don't trade away brief-required visuals or audio.
- note: The skill tells agents to plan in scratch and smoke-test in `/tmp`. Keep that habit when running it.
- note: `SKILL.md` names no agent-specific tools, so it works as-is in any harness.

## Related

- [Seekable cinematic timelines for browser 3D](../../game-dev/3d-art/seekable-3d-timelines.md)
- [AI design-brief prompt and reference-repo workflow for browser 3D worlds](../../game-dev/3d-art/ai-3d-world-brief.md)
- [Papercraft pop-up dioramas in three.js](../../game-dev/3d-art/papercraft-diorama-threejs.md)
- [Low-poly rocks in Blender](../../game-dev/3d-art/blender-low-poly-rocks.md)
- [Stylized VFX with a few Blender nodes](../../game-dev/vfx/blender-stylized-vfx-nodes.md)
- [Baked 2D flow-sim fire atlas](../../game-dev/vfx/baked-flow-fire-atlas.md)
- [Code-made pixel art effects (pixelfx)](../../game-dev/pixel-art/pixelfx-code-pixel-effects.md)
- Library copy of the skill: [`skills/creative-coding/nano-code2video/`](../../../skills/creative-coding/nano-code2video/SKILL.md)
