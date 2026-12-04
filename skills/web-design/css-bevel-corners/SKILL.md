---
name: css-bevel-corners
description: Use when adding beveled or chamfered CSS corners, a retro or sci-fi raised-edge look, or when clip-path would clip borders, outlines, or box-shadows. Covers corner-shape: bevel, multi-color platform edges, nested frames, and angled bevels.
---

# CSS bevel corners with `corner-shape`

Create diagonal (chamfered) corners with `corner-shape: bevel`. Unlike `clip-path`, this reshapes the element's border box, so `border`, `outline`, and `box-shadow` follow the cut.

Walkthrough and more samples: https://github.com/rzzo/merlin-stack/blob/master/docs/web-design/css-effects/bevel-corners.md

## Support

As of late 2026, `corner-shape` is supported in Chromium. It is implemented in Safari 27.3 beta and Firefox 162 nightly. Safe as a progressive enhancement: unsupported browsers keep ordinary `border-radius` rounding.

## Steps

### 1. Basic bevel

Set `corner-shape: bevel`. `border-radius` controls bevel depth (measured horizontally/vertically, not diagonally). The value maxes out at half the element's size.

```css
.box {
  width: 150px;
  height: 150px;
  border: 4px solid;
  border-radius: 32px;
  corner-shape: bevel;
}
```

### 2. Tapered single-side edge

A border on only one side tapers from the full `border-width` down to 0 along the diagonal. Lighter top / darker bottom edges can fake a raised platform.

```css
.box {
  corner-shape: bevel;
  /* NOTE: Only border-top, no other borders. */
  border-top: 6px solid red;
  border-radius: 32px;
}
```

If adjacent sides use different border colors, put those borders on `::before` / `::after` until the Chrome overlap bug is gone (see Gotchas).

### 3. Solid top and bottom edges (no taper)

For an octagon whose top three edges share one color and bottom three share another: make a `::before` trapezoid (radius only on the top corners, no bottom border, height equal to the radius) and flip it for `::after`.

```css
.box {
  --r: 32px;
  position: relative;
  border-radius: var(--r);
  corner-shape: bevel;
  background: hsl(210deg 15% 15%);

  &::before, &::after {
    content: '';
    position: absolute;
    left: 0;
    right: 0;
    height: var(--r);
    border-radius: inherit;
    corner-shape: inherit;
    pointer-events: none;
  }

  &::before {
    top: 0;
    border-radius: var(--r) var(--r) 0 0;
    border: 6px solid white;
    border-bottom: none;
  }
  &::after {
    bottom: 0;
    border-radius: 0 0 var(--r) var(--r);
    border: 6px solid gray;
    border-top: none;
  }
}
```

### 4. Side borders with `outline`

Do not add a regular `border` on the parent; it wraps around the top/bottom edges and leaves a gap. Use `outline` with a negative `outline-offset` so the side stroke sits underneath:

```css
.box {
  --r: 32px;
  --border-width: 6px;
  position: relative;
  border-radius: var(--r);
  corner-shape: bevel;
  background: hsl(210deg 15% 15%);
  /*
    👇 Use outline instead:
  */
  outline:
    var(--border-width) solid darkgray;
  outline-offset:
    calc(var(--border-width) * -1);

  &::before, &::after {
    content: '';
    position: absolute;
    left: 0;
    right: 0;
    height: var(--r);
    border-radius: inherit;
    corner-shape: inherit;
    pointer-events: none;
  }

  &::before {
    top: 0;
    border-radius: var(--r) var(--r) 0 0;
    border: var(--border-width) solid white;
    border-bottom: none;
  }
  &::after {
    bottom: 0;
    border-radius: 0 0 var(--r) var(--r);
    border: var(--border-width) solid gray;
    border-top: none;
  }
}
```

The joint is horizontal, not angled. That is effectively invisible at 1–2px.

Never apply this `outline` pattern directly on a button, link, or input (it overrides the focus outline). Wrap the control in a parent `<div>` that carries the bevel, or build the left/right edges with two absolutely positioned child `<span>` elements and `calc()`.

### 5. Nested “cubbyhole” frame

Add an outer beveled box and flip its lighting (darker on top, lighter on the bottom) so it reads as a recessed hole. Tune colors in HSL.

```css
.outer.box {
  --r: 16px;
  --top-color: hsl(210deg 30% 22%);
  --side-color: hsl(210deg 25% 30%);
  --bottom-color: hsl(210deg 20% 45%);
  padding: 3px;
  background: black;
}
.inner.box {
  --r: 14px;
  --top-color: hsl(210deg 35% 75%);
  --side-color: hsl(210deg 20% 35%);
  --bottom-color: hsl(210deg 25% 30%);
  width: 160px;
  height: 100px;
  background: hsl(210deg 15% 10%);
}

.box {
  --r: 32px;
  --border-width: 1px;
  position: relative;
  border-radius: var(--r);
  corner-shape: bevel;
  outline: var(--border-width) solid
    var(--side-color);
  outline-offset: calc(
    var(--border-width) * -1
  );

  &::before, &::after {
    content: '';
    position: absolute;
    left: 0;
    right: 0;
    height: var(--r);
    border-radius: inherit;
    corner-shape: inherit;
    pointer-events: none;
  }

  &::before {
    top: 0;
    border-radius: var(--r) var(--r) 0 0;
    border: var(--border-width) solid
      var(--top-color);
    border-bottom: none;
  }
  &::after {
    bottom: 0;
    border-radius: 0 0 var(--r) var(--r);
    border: var(--border-width) solid
      var(--bottom-color);
    border-top: none;
  }
}
```

```html
<div class="outer box">
  <div class="inner box"></div>
</div>
```

### 6. Angled bevels

Different horizontal and vertical radii change the bevel angle. `/` is a delimiter, not division. `border-radius` takes eight values (four horizontal, then four vertical); if only the first set is given, it is copied for the vertical radii.

```css
.box {
  width: 150px;
  height: 150px;
  border: 4px solid;
  border-radius: 48px / 48px;
  corner-shape: bevel;
}
```

```css
.box {
  /* Specifying all values at once: */
  border-radius: 1px 2px 3px 4px / 5px 6px 7px 8px;
}
```

`corner-shape: squircle` is also available, and works well with asymmetrical / elliptical radii.

## Gotchas

- Depth is controlled by `border-radius`, not a separate bevel property.
- `clip-path` will not make `border`, `outline`, or `box-shadow` follow the cut.
- Mixed `border-*-color` values change color at the midpoint of the bevel (harsh, rarely useful).
- Chrome bug ([issue 577393733](https://issues.chromium.org/issues/577393733)): adjacent different-colored borders overlap. Fixed in Canary; the source (1 Dec 2026) said the fix ships in Chrome 159 on 8 Dec 2026. Workaround: borders on separate elements.
- Do not use a parent `border` with the trapezoid pseudos; use `outline` + negative `outline-offset`.
- Do not put that `outline` on interactive elements; wrap them or build the side edges with child `<span>`s.
