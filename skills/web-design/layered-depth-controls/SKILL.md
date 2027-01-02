---
name: layered-depth-controls
description: Use when a button or toggle looks flat and needs subtle depth, with stacked Figma or CSS shadows: a 1 px ring or inside stroke, faint inner highlights, and low-opacity drop shadows in gray or the control's own colour; includes exact recipes for a primary button, a secondary button, a depth button, and a toggle.
---

# Layered-depth buttons and toggle

Give controls depth with several small shadow layers instead of one big shadow: a 1 px ring, inner highlights, and soft low-opacity drop shadows.

Credit: @marcelkargul (Kargul Studio): [primary button](https://x.com/marcelkargul/status/2121595791491887512), [secondary button](https://x.com/marcelkargul/status/2116131638916854067), [button with depth](https://x.com/marcelkargul/status/2122385103636861393), [toggle tutorial](https://x.com/marcelkargul/status/2137953662848647338).
Reference doc: https://github.com/rzzo/merlin-stack/blob/master/docs/web-design/ui-patterns/layered-depth-controls.md

Values are Figma effect settings (X, Y, blur, spread, colour, opacity). In CSS, drop shadows map to `box-shadow` and inner shadows to `inset` shadows.

## Primary button

- Corner radius 16, corner smoothing 60% (iOS), fill #462CF2.

| Effect | X | Y | Blur | Spread | Colour |
|---|---|---|---|---|---|
| Drop shadow (1 px ring) | 0 | 0 | 0 | 1 | #351BC2 100% |
| Inner shadow | 0 | 0.75 | 1.5 | -0.5 | #FFFFFF 12% |
| Drop shadow | 0 | 1 | 3 | -1.5 | #141414 8% |
| Inner shadow | 0 | 2 | 10 | -1 | #FFFFFF 20% |
| Drop shadow | 0 | 16 | 8 | -8 | #462CF2 1% |
| Drop shadow | 0 | 6 | 6 | -3 | #462CF2 6% |

```css
.btn-primary {
  background: #462CF2;
  border-radius: 16px;
  color: #fff;
  box-shadow:
    0 0 0 1px #351BC2,
    inset 0 0.75px 1.5px -0.5px rgb(255 255 255 / 12%),
    0 1px 3px -1.5px rgb(20 20 20 / 8%),
    inset 0 2px 10px -1px rgb(255 255 255 / 20%),
    0 16px 8px -8px rgb(70 44 242 / 1%),
    0 6px 6px -3px rgb(70 44 242 / 6%);
}
```

## Secondary button

1. Create a frame with 1 px stroke and 30 px height.
2. Corner radius 10 px.
3. Center the label (Geist 14 Medium). Vertical linear gradient background: 0% #FFFFFF → 100% #F7F7F7.
4. Remove the stroke and add: drop shadow X 0, Y 1, spread 0, blur 2, #282828 8%; drop shadow X 0, Y 0, spread 1, blur 0, #ECECEC 100% (this replaces the stroke as a ring).

```css
.btn-secondary {
  height: 30px;
  border-radius: 10px;
  font: 500 14px "Geist", sans-serif;
  background: linear-gradient(#FFFFFF, #F7F7F7);
  box-shadow: 0 1px 2px rgb(40 40 40 / 8%), 0 0 0 1px #ECECEC;
}
```

## Button with depth

- Label #FFFFFF; fill #296FF0.
- Stroke #FFFFFF, linear gradient at 40%, inside, 1 px.
- Drop shadow #000000 20%, Y 3, blur 6.
- Inner shadow #FFFFFF 24%, blur 6, spread 2.
- Drop shadow #296FF0 100%, spread 1 (a solid 1 px ring in the button colour).

## Toggle

- Track 32 × 18 px; knob circle A 14 px, circle B 10 px. (note: the source does not say which knob is off or on.)
- Fill off #EBEBEB; fill on #FF7F1C.
- Container: drop shadow X 0, Y 0, blur 0, spread 2, #121212 2%.
- Circle A drop shadows: X 0, Y 1, blur 2, #121212 8%; X 0, Y 1, blur 1, #121212 2%.
- Circle A inner shadows: X 0, Y -1, blur 2, #121212 4%; X 0, Y 1, blur 1, #FFFFFF 100%.
- Circle B inner shadows: X 0, Y 1, blur 2, #121212 4%; X 0, Y -1, blur 2, #FFFFFF 100%.
- Circle B drop shadow: X 0, Y 1, blur 1, #121212 2%.

## Checks

- Keep every layer; the depth comes from the combination of faint layers.
- Keep negative spreads where given; they pull the shadow inside the control's footprint.
- Swap the brand colours (#462CF2 / #351BC2, #296FF0) for the product's brand, keeping the same opacities.
