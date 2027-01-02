# Layered-depth buttons and toggle

- **Sources:**
  - [@marcelkargul, "how to design the perfect UI button"](https://x.com/marcelkargul/status/2121595791491887512) (2026-11-14): primary button and its Figma Appearance panel
  - [@marcelkargul, "how to design secondary button"](https://x.com/marcelkargul/status/2116131638916854067) (2026-10-30): four-step secondary button
  - [@marcelkargul, "button, with some depth to it"](https://x.com/marcelkargul/status/2122385103636861393) (2026-11-16): fill, stroke, and three shadow effects
  - [@marcelkargul, "how to design this beautiful toggle component"](https://x.com/marcelkargul/status/2137953662848647338) (2026-12-29): "Toggle Tutorial", Kargul Studio
- **Author:** @marcelkargul (Kargul Studio)
- **Date added:** 2027-01-02

## Summary

Four Figma recipes that give buttons and a toggle depth with stacks of small shadows: a 1 px ring or inside stroke, faint inner highlights, and low-opacity drop shadows in gray or the button's own colour.
All values below are copied from the post images; CSS versions are marked note:.

## 1. Primary button ("Start Free Trial")

From the Figma panel in the second image:

| Setting | Value |
|---|---|
| Opacity | 100% |
| Corner radius | 16 (all corners) |
| Corner smoothing | 60%, iOS |
| Fill | #462CF2, 100% |

Effects, in panel order:

| Effect | X | Y | Blur | Spread | Colour |
|---|---|---|---|---|---|
| Drop shadow | 0 | 0 | 0 | 1 | #351BC2, 100% |
| Inner shadow | 0 | 0.75 | 1.5 | -0.5 | #FFFFFF, 12% |
| Drop shadow | 0 | 1 | 3 | -1.5 | #141414, 8% |
| Inner shadow | 0 | 2 | 10 | -1 | #FFFFFF, 20% |
| Drop shadow | 0 | 16 | 8 | -8 | #462CF2, 1% |
| Drop shadow | 0 | 6 | 6 | -3 | #462CF2, 6% |

note: CSS approximation (Figma inner shadow → `inset`; corner smoothing has no CSS equivalent):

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

## 2. Secondary button ("All integrations")

1. Create a frame with 1px stroke and 30px height.
2. Set the corner radius to 10px.
3. Add text and center it (Geist/14/Medium). Add vertical linear gradient to background: 0% #FFFFFF 100% → 100% #F7F7F7.
4. Remove the stroke and add effects:
   - Drop shadow (X: 0, Y: 1), Spread 0, Blur 2, #282828 8%
   - Drop shadow (X: 0, Y: 0), Spread 1, Blur 0, #ECECEC 100%

note: CSS approximation:

```css
.btn-secondary {
  height: 30px;
  border-radius: 10px;
  font: 500 14px "Geist", sans-serif;
  background: linear-gradient(#FFFFFF, #F7F7F7);
  box-shadow: 0 1px 2px rgb(40 40 40 / 8%), 0 0 0 1px #ECECEC;
}
```

## 3. Button with depth ("+ Add team member")

| Part | Value |
|---|---|
| Button Label | #FFFFFF |
| 1. Button Fill | #296FF0 |
| 2. Button Stroke | #FFFFFF, Linear 40%, Inside, 1 |
| 1. Drop shadow | #000000, Opacity 20%, Y 3, Blur 6 |
| 2. Inner shadow | #FFFFFF, Opacity 24%, Blur 6, Spread 2 |
| 3. Drop shadow | #296FF0, Opacity 100%, Spread 1 |

note: the stroke is a white linear gradient at 40%, inside, 1 px. CSS has no gradient border stroke; a close stand-in is a 1 px gradient border via `border-image` or a masked pseudo-element.

## 4. Toggle

| Part | Value |
|---|---|
| Size | Width 32px, Height 18px; Circle A 14px; Circle B 10px |
| Fill (Off) | #EBEBEB, 100% |
| Fill (On) | #FF7F1C, 100% |
| Drop shadow on container | X 0, Y 0, Blur 0, Spread 2, #121212 2% |
| Drop shadow on circle A | X 0, Y 1, Blur 2, Spread 0, #121212 8%; X 0, Y 1, Blur 1, Spread 0, #121212 2% |
| Inner shadow on circle A | X 0, Y -1, Blur 2, Spread 0, #121212 4%; X 0, Y 1, Blur 1, Spread 0, #FFFFFF 100% |
| Inner shadow on circle B | X 0, Y 1, Blur 2, Spread 0, #121212 4%; X 0, Y -1, Blur 2, Spread 0, #FFFFFF 100% |
| Drop shadow on circle B | X 0, Y 1, Blur 1, Spread 0, #121212 2% |

note: the image labels two knobs, "circle A" and "circle B". It does not say which belongs to the off or on state. Circle A is 14 px and circle B is 10 px inside an 18 px track.

## Gotchas

- The recipes rely on many low-opacity layers. Dropping layers or raising opacity makes the control look heavy.
- Several shadows use negative spread, which shrinks the shadow inside the control's footprint.
- The primary button's first drop shadow (spread 1, no blur) acts as a 1 px darker ring, the same idea as the design-system rule "The first layer is always a 1 px ring instead of a border."

## Related

- [Button size and shadow](ui-button-design.md)
- [Soft UI (neumorphic) shadows](soft-ui-shadows.md)
- [Layered design tokens](../ux-process/layered-design-tokens.md)
- [@marcelkargul overview](../ux-process/marcelkargul-overview.md)
- Skill: `layered-depth-controls`
