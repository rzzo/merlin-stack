# Layered design tokens: Foundations, Theme, Tokens, Layers

- **Source:** [@marcelkargul, "design system for underlay"](https://x.com/marcelkargul/status/2119067779038851202) (2026-11-07), four images of a "Design system Guide"
- **Same guide reposted:** ["the foundation of any great project is a great design system"](https://x.com/marcelkargul/status/2121621870541963552) (2026-11-14), ["the key to building a great app is a great design system"](https://x.com/marcelkargul/status/2127412088771596773) (2026-11-30)
- **Related post:** ["before any big product design project, we nail the design system first"](https://x.com/marcelkargul/status/2119069641263685737) (2026-11-07)
- **Author:** @marcelkargul (Kargul Studio)
- **Date added:** 2027-01-02

## Summary

A Figma design system where colour flows one way through four layers: Foundations (raw values), Theme (the swappable brand colour), Tokens (named by job), and Layers (fills, strokes, text, effects).
The guide also lists shadow colour tokens, elevation and state effect styles, an Inter type scale with a "Trim" set, and rules for colour, contrast, type, and layers.

## The four layers

Guide text: "Colours flow in one direction: Foundations hold raw values, Theme holds the swappable brand colour, Tokens name every colour by its job. Layers only use Tokens and Theme, never Foundations."

| Layer | Holds |
|---|---|
| Foundations | Raw values |
| Theme | Brand · mode: Violet |
| Tokens | Named by job |
| Layers | Fills, strokes, text, effects |

## 01 Foundations

"Raw values. Nothing on a screen points here directly. Theme and Tokens alias these."

- **Gray** ("Neutral scale, fixed in every theme"): gray/0 #FFFFFF, gray/50 #F7F7F7, gray/100 #F3F3F3, gray/200 #EBEBEB, gray/300 #D1D1D1, gray/400 #A3A3A3, gray/500 #7B7B7B, gray/600 #5C5C5C, gray/700 #525252, gray/800 #303030, gray/900 #292929, gray/950 #262626.
- **Violet** ("Brand scale behind the Violet theme"): indigo/50 #EBEFFF, indigo/100 #D1DBFF, indigo/200 #BAC8FF, indigo/300 #97AAFF, indigo/400 #6E7AFF, indigo/500 #5B5BFF, indigo/600 #4C38FF, indigo/700 #462CF2, indigo/800 #351BC2, indigo/900 #291B9C, indigo/950 #241988.
- **Opacity** ("Tints for selection, rings and shadows"): indigo/opacity/1 #462CF2 · 1%, /4 · 4%, /6 · 6%, /8 · 8%, /16 · 16%; gray/opacity/16 #6D6D6D · 16%; white/opacity/24 #FFFFFF · 40% (as printed); white/opacity/40 #FFFFFF · 40%.
  - note: the white/opacity/24 label says 24 but the printed value reads 40%. Check against the source image before relying on it.
- **Status scales** ("Only the steps the state tokens use · fixed in every theme"):
  - blue (state/information): blue/50 #EBF1FF, blue/200 #C0D5FF, blue/500 #335CFF, blue/950 #122368
  - orange (state/warning): orange/50 #FFF3EB, orange/200 #FFD9C0, orange/500 #FA7319, orange/950 #71330A
  - red (state/error): red/50 #FFEBEC, red/200 #FFC0C5, red/500 #FB3748, red/700 #D02533, red/950 #681219
  - green (state/success): green/50 #E3F7EC, green/200 #C2F5DA, green/600 #1DAF61, green/950 #0B4627
  - yellow (state/away): yellow/50 #FFFAEB, yellow/200 #FFECC0, yellow/600 #E6A819, yellow/950 #624C18
- **Avatar palette** ("One OKLCH formula · light set /100 on /800, deeper set /200 on /900 · text contrast 7.0–8.2:1"): rose /100-/800, orange /100-/800, yellow /100-/800, green /100-/800, teal /100-/800, blue /100-/800, coral /200-/900, lime /200-/900, mint /200-/900, sky /200-/900, pink /200-/900.

## 02 Theme

"The brand layer. One mode per brand colour; switch the frame's Theme mode to rebrand every layer at once. Mode today: Violet."

- **Primary** ("Primary buttons, active menu item, links, selection, focus ring — nothing else"): primary-darkest → indigo/900 #291B9C, primary-dark → indigo/800 #351BC2, primary-base → indigo/700 #462CF2, primary-light → indigo/100 #D1DBFF, primary-lighter → indigo/50 #EBEFFF.
- **Primary alpha** ("Selected fills and brand-tinted shadows"): alpha/primary-alpha-1, -4, -6, -8, -16 → indigo/opacity/1 … /16.

## 03 Tokens

"Every colour named by its job. Each group is scoped, so it only appears in the matching Figma picker."

| Group | Scope | Tokens |
|---|---|---|
| bg | Fills · frame & shape | bg/strong-950 → gray/950, bg/surface-800 → gray/800, bg/sub-300 → gray/300, bg/soft-200 → gray/200, bg/weak-50 → gray/50, bg/white-0 → gray/0 |
| text | Text fill · sub-600 is the default secondary text (5.2:1) | text/strong-950 → gray/950, text/sub-600 → gray/600, text/soft-400 → gray/400, text/disabled-400 → gray/400, text/white-0 → gray/0 |
| stroke | Borders and dividers | stroke/strong-950 → gray/950, stroke/sub-300 → gray/300, stroke/soft-200 → gray/200, stroke/white-0 → gray/0 |
| icon | Icon fill & stroke · sub-600 is the default icon colour | icon/strong-950 → gray/950, icon/sub-600 → gray/600, icon/soft-400 → gray/400, icon/disabled-400 → gray/400, icon/white-0 → gray/0 |
| overlay | Modal backdrop | overlay/overlay-gray → #000000 · 16% |
| state | Fixed status colours, always with an icon or label · icons use base, coloured text uses …/text | information, warning, error, success, away: each with /dark, /base, /light, /lighter |
| avatar | Project avatars · bg + text pairs, 11 colours, assign in order so neighbours differ | avatar/rose … avatar/pink |
| shadow | Effect colour only · used inside effect styles | see below |

State token values: information/dark blue/950 #122368, /base blue/500 #335CFF, /light blue/200 #C0D5FF, /lighter blue/50 #EBF1FF; warning/dark orange/950 #71330A, /base orange/500 #FA7319, /light orange/200 #FFD9C0, /lighter orange/50 #FFF3EB; error/dark red/950 #681219, /base red/500 #FB3748, /text red/700 #D02533, /light red/200 #FFC0C5, /lighter red/50 #FFEBEC; success/dark green/950 #0B4627, /base green/600 #1DAF61, /light green/200 #C2F5DA, /lighter green/50 #E3F7EC; away/dark yellow/950 #624C18, /base yellow/600 #E6A819, /light yellow/200 #FFECC0, /lighter yellow/50 #FFFAEB.

Shadow tokens: shadow/gray/shadow-8 #141414 · 8%, shadow/gray/shadow-6 #141414 · 6%, shadow/gray/shadow-4 #141414 · 4%, shadow/gray/shadow-2 #141414 · 2%, shadow/gray/ring-16 → gray/opacity/16 #6D6D6D · 16%, shadow/primary/ring → primary-base #462CF2, shadow/primary/shadow-16 → alpha/primary-alpha-16 #462CF2 · 16%, shadow/primary/shadow-6 → alpha/primary-alpha-6 · 6%, shadow/primary/shadow-4 → alpha/primary-alpha-4 · 4%, shadow/primary/shadow-1 → alpha/primary-alpha-1 · 1%, shadow/white/highlight → gray/0 #FFFFFF, shadow/white/highlight-40 → white/opacity/40 #FFFFFF · 40%, shadow/white/highlight-24 → white/opacity/24 #FFFFFF · 24%.

## 04 Effects

"The first layer is always a 1 px ring instead of a border. elevation/ adds depth; state/ adds the brand for interaction."

| Style | Used for |
|---|---|
| elevation/card | Task cards, quiet surfaces |
| elevation/input | Inputs, selects, secondary buttons |
| elevation/outline | Inputs inside panels, attachment rows, user avatar |
| elevation/badge | Counts, keys, empty-state icons |
| elevation/dropdown | Menus, popovers, date picker |
| elevation/modal | Modals, command palette |
| state/active | Focused field or control |
| state/selected | Selected navigation item, active scope chip |
| state/avatar-active | User avatar while its menu is open |
| state/button-primary | Primary button |

note: the guide names these styles and shows a preview of each, but the images do not list the shadow values inside each style.

## 05 Typography

"Inter only; companies can't change the font. Single-line UI text sits in a box, so it uses the Trim set (cap-height trim). Multi-line text uses the normal set."

| Style | Weight | Size/line height | Tracking |
|---|---|---|---|
| Title/H1 Title | Medium | 56/64 | -2% |
| Title/H2 Title | Medium | 48/56 | -2% |
| Title/H3 Title | Medium | 40/48 | -2% |
| Title/H4 Title | Medium | 32/40 | -1% |
| Title/H5 Title | Medium | 24/32 | -1% |
| Title/H6 Title | Medium | 20/28 | -1% |
| Label/Large | Medium | 18/24 | -1.5% |
| Label/Medium | Medium | 16/24 | -1.5% |
| Label/Small | Medium | 14/20 | -0.8% |
| Label/Compact | Medium | 13/20 | -1% |
| Label/X Small | Medium | 12/16 | 0% |
| Paragraph/Large | Regular | 18/24 | -1.5% |
| Paragraph/Medium | Regular | 16/24 | -1.1% |
| Paragraph/Small | Regular | 14/20 | -0.8% |
| Paragraph/Compact | Regular | 13/20 | -1% |
| Paragraph/X Small | Regular | 12/16 | 0% |
| Trim/Label/Small | Medium | 14/20 | -0.6% |
| Trim/Paragraph/Small | Regular | 14/20 | -0.6% |
| Trim/Label/Compact | Medium | 13/20 | -0.6% |
| Trim/Paragraph/Compact | Regular | 13/20 | -0.6% |
| Trim/Label/X Small | Medium | 12/16 | -0.6% |
| Trim/Label/2X Small | Medium | 10/16 | -0.6% |

Trim note on the guide: "Dashed box = the text layer; no space above cap height or below baseline."

## 06 Rules

"What every screen follows."

- **Colour:** Layers use Tokens or Theme, never Foundations. Brand only on primary buttons, the active menu item, links, selection and the focus ring. Neutrals and status colours never change with the brand.
- **Contrast:** Text 4.5:1, icons and borders 3:1 (WCAG 2.2 AA). Coloured text uses …/text; icons use …/base. Status never relies on colour alone: always an icon or a label.
- **Type:** One-line text in a box → Trim set. Multi-line text → normal set. Never change a trimmed layer's typography by hand.
- **Layers:** Names are lowercase with hyphens: search-field, task-card. Icons keep their library name: lucide/search. Frames without a shadow never clip content.

## Gotchas

- A layer that points straight at a Foundation value breaks rebranding, because only Theme and Tokens get swapped.
- Status colours are fixed across themes; do not tint them with the brand.
- The Trim set exists because Figma text boxes include space above the cap height; mixing trimmed and untrimmed single-line labels misaligns them.

## Related

- [AI agents for product design in Figma](agent-figma-design-system.md)
- [@marcelkargul overview](marcelkargul-overview.md)
- [An HSL color scheme for a website or app](../color/hsl-color-scheme.md)
- [Tips for picking a UI color palette](../color/color-palette-tips.md)
- Skill: `layered-design-tokens`
