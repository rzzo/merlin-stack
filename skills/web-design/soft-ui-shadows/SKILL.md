---
name: soft-ui-shadows
description: Use when designing soft or neumorphic UI cards that should look raised from a matching background, with a dark down-right shadow and a white up-left highlight.
---

# Soft UI (neumorphic) shadows

Doc: https://github.com/rzzo/merlin-stack/blob/master/docs/web-design/ui-patterns/soft-ui-shadows.md

The shape uses the same fill as the background. A dark drop shadow down-right and a white drop shadow up-left make it look raised. A small inset control uses a white inner shadow.

## Steps

1. Set the background and the shape fill to the same color (**#F1F3F6** in the source).
2. Add a drop shadow: Blur **80**, X **30**, Y **30**, Opacity **10%**, Color **#3754AA**.
3. Add a second drop shadow: Blur **80**, X **−30**, Y **−30**, Opacity **100%**, Color **#FFFFFF**.
4. For a small inset circle, add an inner shadow: Blur **20**, X **4**, Y **4**, Opacity **50%**, Color **#FFFFFF**.

## Gotchas

- Background and shape fills must match.
- Both drop shadows are required; one alone will not read as soft UI.
