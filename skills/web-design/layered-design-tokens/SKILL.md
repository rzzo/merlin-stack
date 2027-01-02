---
name: layered-design-tokens
description: Use when setting up or reviewing a design system or colour tokens for a product UI (Figma variables or CSS variables), with a four-layer Foundations → Theme → Tokens → Layers structure, a swappable brand theme, scoped job-based tokens, shadow and elevation styles, a type scale with a trimmed set for single-line labels, and contrast and naming rules.
---

# Layered design tokens

Build a design system where colour flows one way: Foundations hold raw values, Theme holds the swappable brand colour, Tokens name every colour by its job, and Layers (fills, strokes, text, effects) only use Tokens and Theme, never Foundations.

Credit: [@marcelkargul, "design system for underlay"](https://x.com/marcelkargul/status/2119067779038851202) (Kargul Studio).
Reference doc: https://github.com/rzzo/merlin-stack/blob/master/docs/web-design/ux-process/layered-design-tokens.md

## 1. Foundations (raw values)

Nothing on a screen points here directly; Theme and Tokens alias these.

- **Gray**, neutral scale fixed in every theme: gray/0 #FFFFFF, 50 #F7F7F7, 100 #F3F3F3, 200 #EBEBEB, 300 #D1D1D1, 400 #A3A3A3, 500 #7B7B7B, 600 #5C5C5C, 700 #525252, 800 #303030, 900 #292929, 950 #262626.
- **Brand scale** (example Violet theme): indigo/50 #EBEFFF, 100 #D1DBFF, 200 #BAC8FF, 300 #97AAFF, 400 #6E7AFF, 500 #5B5BFF, 600 #4C38FF, 700 #462CF2, 800 #351BC2, 900 #291B9C, 950 #241988.
- **Opacity tints** for selection, rings and shadows: brand colour at 1, 4, 6, 8, 16%; gray at 16%; white at 24% and 40%.
- **Status scales**, only the steps the state tokens use, fixed in every theme: blue (information) 50/200/500/950, orange (warning) 50/200/500/950, red (error) 50/200/500/700/950, green (success) 50/200/600/950, yellow (away) 50/200/600/950.
- **Avatar palette**: one OKLCH formula, light set /100 on /800 and deeper set /200 on /900, text contrast 7.0–8.2:1, 11 colours.

## 2. Theme (brand layer)

One mode per brand colour; switching the Theme mode rebrands every layer at once.

- **Primary**, used only for primary buttons, active menu item, links, selection, focus ring: primary-darkest (brand 900), primary-dark (800), primary-base (700), primary-light (100), primary-lighter (50).
- **Primary alpha**, selected fills and brand-tinted shadows: alpha/primary-alpha-1 … -16.

## 3. Tokens (named by job)

Scope each group so it only appears in the matching picker.

| Group | Scope | Tokens → alias |
|---|---|---|
| bg | fills | strong-950, surface-800, sub-300, soft-200, weak-50, white-0 → matching grays |
| text | text fill | strong-950, sub-600 (default secondary text, 5.2:1), soft-400, disabled-400, white-0 |
| stroke | borders, dividers | strong-950, sub-300, soft-200, white-0 |
| icon | icon fill & stroke | strong-950, sub-600 (default icon colour), soft-400, disabled-400, white-0 |
| overlay | modal backdrop | overlay-gray #000000 · 16% |
| state | status colours | information, warning, error, success, away × dark / base / light / lighter (error also has /text) |
| avatar | avatar bg + text pairs | one per colour, assign in order so neighbours differ |
| shadow | effect colour only, inside effect styles | gray shadows 2/4/6/8%, gray ring 16%, primary ring, primary shadows 1/4/6/16%, white highlight, white highlight 24/40% |

## 4. Effects

The first layer is always a 1 px ring instead of a border. `elevation/` adds depth; `state/` adds the brand for interaction.

- elevation/card (task cards, quiet surfaces), elevation/input (inputs, selects, secondary buttons), elevation/outline (inputs inside panels, attachment rows, user avatar), elevation/badge (counts, keys, empty-state icons), elevation/dropdown (menus, popovers, date picker), elevation/modal (modals, command palette).
- state/active (focused field or control), state/selected (selected nav item, active scope chip), state/avatar-active (avatar while its menu is open), state/button-primary (primary button).

## 5. Typography

Single-line UI text sits in a box, so it uses a Trim set (cap-height trim); multi-line text uses the normal set. Example scale (Inter, size/line height, tracking):

| Role | Weight | Sizes |
|---|---|---|
| Title H1–H6 | Medium | 56/64 -2%, 48/56 -2%, 40/48 -2%, 32/40 -1%, 24/32 -1%, 20/28 -1% |
| Label Large → X Small | Medium | 18/24 -1.5%, 16/24 -1.5%, 14/20 -0.8%, 13/20 -1%, 12/16 0% |
| Paragraph Large → X Small | Regular | 18/24 -1.5%, 16/24 -1.1%, 14/20 -0.8%, 13/20 -1%, 12/16 0% |
| Trim Label/Paragraph | Medium / Regular | 14/20, 13/20, 12/16, 10/16, all -0.6% |

## 6. Rules for every screen

- **Colour:** layers use Tokens or Theme, never Foundations. Brand only on primary buttons, the active menu item, links, selection and the focus ring. Neutrals and status colours never change with the brand.
- **Contrast:** text 4.5:1, icons and borders 3:1 (WCAG 2.2 AA). Coloured text uses …/text; icons use …/base. Status never relies on colour alone: always an icon or a label.
- **Type:** one-line text in a box → Trim set; multi-line → normal set; never change a trimmed layer's typography by hand.
- **Layers:** names are lowercase with hyphens (search-field, task-card). Icons keep their library name (lucide/search). Frames without a shadow never clip content.

## 7. Check

Pick a screen and trace every colour: layer → token or theme → foundation. Any direct foundation reference, brand colour outside the primary uses, status by colour alone, or untrimmed single-line label is a violation.
