# @marcelkargul: UI design techniques overview

- **Source:** [@marcelkargul on X](https://x.com/marcelkargul). Profile bio: "Founder @kargulstudio / A design and engineering partner for scale-ups and enterprise products / Building @tryunderlay", link [kargul.studio](https://kargul.studio).
- **Author:** @marcelkargul (Kargul Studio)
- **Date added:** 2027-01-02
- **Coverage:** 400 original posts (no replies or reposts), 2026-10-30 to 2027-01-02, plus keyword searches for older "how to" posts back to 2026-10-28.

## Summary

A design and engineering studio account that mostly posts finished work: dashboards, mobile apps, onboarding flows, bento grids, brand posters, and motion clips.
A smaller set of posts and one X Article give concrete, reusable specs: a layered design-token system, an agent-in-Figma workflow, shadow recipes for buttons and a toggle, and a Figma hero illustration.

## Technique docs from this account

| Technique | Doc | Skill |
|---|---|---|
| Four-layer colour tokens, effect styles, type scale, screen rules | [Layered design tokens](layered-design-tokens.md) | `layered-design-tokens` |
| Designing 490 screens with an agent inside Figma: tokens only, one rule file, named blocks, audits | [AI agents for product design in Figma](agent-figma-design-system.md) | `agent-figma-design-system` |
| Layered shadows for a primary button, a secondary button, a depth button, and a toggle | [Layered-depth buttons and toggle](../ui-patterns/layered-depth-controls.md) | `layered-depth-controls` |
| Isometric gradient "streams" hero illustration in Figma | [Isometric hero streams](../css-effects/figma-isometric-hero-streams.md) | `figma-isometric-hero-streams` |

## Other stated rules and specs (no separate doc)

**Mobile app basics**
- [How to design the perfect iOS mobile app](https://x.com/marcelkargul/status/2128620664105910292) (2026-12-03): "Flawless shadows", "Consistent spacing", "430px width, 932px height", "Simplifying everything down", "Great typography (SF pro rounded)". The image shows three finance app screens with rounded type, white cards on a light gray ground, and black pill buttons at the bottom.
- [How to design the perfect mobile app](https://x.com/marcelkargul/status/2116628486571938143) (2026-10-31): "sf pro rounded", "maximum 2 font weights", "keep it simple".

**Web app basics**
- [All you need to make a clean web app](https://x.com/marcelkargul/status/2135059819081937118) (2026-12-21): "perfect spacing", "perfect typography", "perfect sizing". "that's it. everything else is just details."
- [Black and white only](https://x.com/marcelkargul/status/2138314381003743451) (2026-12-30): "No animations, no gradients, no shadows, no fancy effects. Just FFFFFF, 000000, and some opacity."
- [Clean landing page for a non-tech company](https://x.com/marcelkargul/status/2130049535552708752) (2026-12-07): "no gradients, no animations, no bento grids".
- Reply on a landing page font ([2128980291960394210](https://x.com/marcelkargul/status/2128980291960394210), 2026-12-04): "just inter w suuuper tight letter spacing".

**Headlines**
- [Buzzword headline critique](https://x.com/marcelkargul/status/2129980368627310977) (2026-12-07): "if someone with no background in your industry doesn't understand what you do after reading the first headline, you're doing something wrong. be specific. be concise."

**Design system first**
- [Before any big product design project](https://x.com/marcelkargul/status/2119069641263685737) (2026-11-07): "we nail the design system first. tokens, colors, typography, sizes, themes. everything locked in before a single screen gets designed. it's the difference between a product that scales and one that falls apart at 50 screens."

**Six UI fonts** ([post](https://x.com/marcelkargul/status/2128208076931264585), 2026-12-02). Specimen cards, one per font:

| # | Font | Style label | Best for | Pairs with | Weights | Variable | License | Get it |
|---|---|---|---|---|---|---|---|---|
| 01/06 | Geist | Grotesk | Product UI, dev tools | Geist Mono | 9 · 100–900 | Yes | Free · OFL | vercel.com/font |
| 02/06 | Inter | UI Sans | Dense UI, dashboards | Instrument Serif | 9 · 100–900 | Yes | Free · OFL | rsms.me/inter |
| 03/06 | Chakra Petch | Techno | Tech, gaming, display | Inter | 5 · 200–700 | No | Free · OFL | Google Fonts |
| 04/06 | Switzer | Neo-grotesk | Brand and UI | Instrument Serif | 9 · 100–900 | Yes | Free · ITF FFL | fontshare.com |
| 05/06 | SF Pro | System | Apple platforms | SF Pro Rounded | 9 · 100–900 | Yes | Apple devices only | developer.apple.com |
| 06/06 | Mona Sans | Grotesk | Product, dev brands | Hubot Sans | 5 · 200–900 | Yes | Free · OFL | github.com/mona-sans |

**Bento grids**
- [What it takes to have a cool bento grid](https://x.com/marcelkargul/status/2134308280969163177) (2026-12-19): "layout: 30mins", "graphics: 3-5 hours", "animation: 3-4 hours".

**Animation pipelines (workflow only, no timings or code)**
- [Illustration animations](https://x.com/marcelkargul/status/2137892136926531999) (2026-12-29): 1. Draw the illustrations in Figma. 2. Animate in AE/Rive. 3. Export to Lottie if using AE. 4. Implement onto the website. (Same steps posted earlier at [2115417219584721290](https://x.com/marcelkargul/status/2115417219584721290).)
- [Website animations](https://x.com/marcelkargul/status/2133505329216344335) (2026-12-17): 1. Ideate with Claude. 2. Illustrate in Figma. 3. Animate in Rive. 4. Implement in Next.js.
- [App animation in After Effects](https://x.com/marcelkargul/status/2134611421648347439) (2026-12-20), a running-app promo: 1. Figma → AE, split every screen and UI element into layers in an iPhone mockup comp. 2. Intro: phone scales in from lens blur to sharp focus, touch cursor drives each tap. 3. Countdown: sheet slides in with spring easing, 3 → 2 → 1 pops with a quick bounce. 4. Live map: pulsing Live dot, route drawn with Trim Paths, map pans to keep the pin centered. 5. Synced counters: distance and progress bar run off one Slider Control. 6. Milestone: flash, zoom out to the full route, "Run complete" sheet. 7. Award badge pops with elastic overshoot and a glow, confetti burst. 8. Outro: modal dismisses into the dashboard, reverse scale-down with lens blur. 9. Polish: curves refined in the Graph Editor, subtle Z-zooms, render.
- [Icon drawing video, 100% in code](https://x.com/marcelkargul/status/2119406341206724799) (2026-11-08): 1. Storyboard in Figma, 6 frames (guide lines, dimensions, outline, fill, details, final icon). 2. Figma MCP + Claude Code export each frame as SVG; a script splits the icon into 15 layers. 3. Remotion + React + SVG: lines draw themselves, labels type in with a caret, fill resolves out of fine dots. 4. CSS 3D camera: tilted plane, low oblique macro view, shallow depth of field, a pool of light follows the action. 5. Remotion edit: 9 shots, hard cuts, camera drifting toward the next action. 6. Revisions: "Everything 28% faster", wider frame, softer shadow, whole numbers only on dimensions, last frame pixel-sharp, grain fades out. 7. Sound in Python + NumPy, tempo rising 100 to 138 BPM. 8. Render: 1080p, 60fps, motion blur, AAC 320kbps, 31 seconds.

**Open-source UI kits**
- [UI kits page](https://kargul.studio/ui-kits) (linked from [2135377019227799783](https://x.com/marcelkargul/status/2135377019227799783)): product interfaces "public on GitHub", each with a live demo. Listed kits: Sales CRM, Calendar workspace, Workflow editor, Kanbaaan, Statsnap, Assetora, Email Agent, Timelines, Alloway. Two were announced on X: [Assetora](https://github.com/kargulstudio/assetora) ([post](https://x.com/marcelkargul/status/2122040892462698897)) and [Statsnap](https://github.com/kargulstudio/statsnap) ([post](https://x.com/marcelkargul/status/2119146653491798402)).

## Showcase posts (no technique stated)

Most posts are images or clips of finished dashboards, mobile screens, onboarding, navbars, palettes, footers, and brand work, captioned only with praise ("cleanest dashboard we've ever designed"). They show taste but give no steps or values, so they are not documented separately. Examples: [different navbar styles](https://x.com/marcelkargul/status/2133653885814526106), [different mobile navbar styles](https://x.com/marcelkargul/status/2134662166204522731), [the art of bento grids](https://x.com/marcelkargul/status/2137693173061464281), [cleanest footer](https://x.com/marcelkargul/status/2126324309073297755).

## Needs video

The technique is only in the video, and the text does not explain it:
- [How to design this stunning dashboard UI from scratch in under 80 minutes](https://x.com/marcelkargul/status/2137300887383036126) (80-minute tutorial video).
- [Unslopping AI design](https://x.com/marcelkargul/status/2127793759220036044) (11 s video, no steps in text).

## Related

- [Button size and shadow](../ui-patterns/ui-button-design.md)
- [Taste Skill 2.6](taste-skill-2-6.md)
