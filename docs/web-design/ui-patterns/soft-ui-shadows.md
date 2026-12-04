# Soft UI (neumorphic) shadows

- **Source:** [Instagram post](https://www.instagram.com/uibucket/p/B4uXgLoABAh/)
- **Author:** Alexunder Hess (@alexunderhess.design), posted by [@uibucket](https://www.instagram.com/uibucket/)
- **Posted:** 2019-11-11
- **Date added:** 2026-12-04

## Summary

A raised “soft UI” card is the same color as its background, with a dark down-right drop shadow and a white up-left drop shadow. A small inset circle uses a white inner shadow.

## Technique

The walkthrough is on a light-grey UI (search field, a list of “Upcoming live trainings,” and a “Music by @iksonmusic” card).

1. **Background.** Fill the canvas with **#F1F3F6**. This is also the color of the UI elements.
2. **Shape.** Draw the first shape in the same color, **#F1F3F6**.
3. **First drop shadow.** Blur **80**, X **30**, Y **30**, Opacity **10%**, Color **#3754AA**.
4. **Second drop shadow.** Blur **80**, X **−30**, Y **−30**, Opacity **100%**, Color **#FFFFFF**. This is a white highlight up-left, which makes the shape look raised.
5. **Inner shadow on a small circle.** Add a circle and use an inner shadow: Blur **20**, X **4**, Y **4**, Opacity **50%**, Color **#FFFFFF**.

## Settings

| Layer | Blur | X | Y | Opacity | Color |
|---|---|---|---|---|---|
| Background / shape fill | — | — | — | — | **#F1F3F6** |
| Drop shadow (down-right) | **80** | **30** | **30** | **10%** | **#3754AA** |
| Drop shadow (up-left) | **80** | **−30** | **−30** | **100%** | **#FFFFFF** |
| Inner shadow (circle) | **20** | **4** | **4** | **50%** | **#FFFFFF** |

## Gotchas

- The shape fill must match the background, or the soft raised look fails.
- You need both shadows: the dark down-right *and* the white up-left.
- Units are as shown on the slides (no px label on Blur/X/Y).

## Related

- [Button size and shadow](ui-button-design.md)
- Skill: `soft-ui-shadows`
