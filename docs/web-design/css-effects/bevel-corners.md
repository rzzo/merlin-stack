# Creating Beveled Corners with “corner-shape”

- **Source:** [https://www.joshwcomeau.com/css/bevel-corners/](https://www.joshwcomeau.com/css/bevel-corners/)
- **Author:** Josh W. Comeau
- **Date added:** 2026-12-02
- **Source last updated:** December 1st, 2026

## Summary

`corner-shape: bevel` turns `border-radius` into a diagonal chamfer and reshapes the element's border box, so `outline` and `box-shadow` follow the cut (unlike `clip-path`, which is applied after those). Comeau then builds a retro raised-platform look with tapered or solid multi-color edges, a nested “cubbyhole” frame, and angled bevels.

## Technique

### 1. Basic bevel

`corner-shape: bevel` changes how `border-radius` works: instead of a quarter-circle, it draws a diagonal line. `border-radius` still controls the depth. The distance is measured horizontally/vertically (not diagonally), and it maxes out at ½ the element's size (a 150px box maxes at 75px, same as a circular radius).

```css
.box {
  width: 150px;
  height: 150px;
  border: 4px solid;
  border-radius: 32px;
  corner-shape: bevel;
}
```

Hello-world playground:

```html
<style>
  .box {
    corner-shape: bevel;
    border: 2px solid tomato;
    /* Try changing me! */
    border-radius: 16px;
  }
</style>

<div class="box"></div>
```

Because this changes the actual border box, `outline` and `box-shadow` respect the beveled corners:

```html
<style>
  .box {
    --shadow-color: hsl(0deg 0% 0% / 0.5);
    corner-shape: bevel;
    border: 6px solid red;
    outline: 6px solid white;
    border-radius: 32px;
    box-shadow:
      0px 2px 4px var(--shadow-color),
      0px 4px 8px var(--shadow-color),
      0px 8px 16px var(--shadow-color);
  }
</style>

<div class="box"></div>
```

### 2. Mixing colors

Different `border-*-color` values behave like rounded corners: the color changes halfway through the bevel, with a harsh transition in the center. Comeau doesn't find this very useful.

```html
<style>
  .box {
    /* A white border... */
    border: 2px solid white;
    /* ...except on top: */
    border-top-color: red;
    
    border-radius: 16px;
    corner-shape: bevel;
  }
</style>

<div class="box"></div>
```

A single-side border is more useful: the width tapers from the full `border-width` down to 0 along the diagonal edge.

```html
<style>
  .box {
    corner-shape: bevel;
    /* NOTE: Only border-top, no other borders. */
    border-top: 6px solid red;
    border-radius: 32px;
  }
</style>

<div class="box"></div>
```

Lighter top / darker bottom edges can fake a raised platform. As of December 1st 2026, a [Chrome bug](https://issues.chromium.org/issues/577393733) makes adjacent different-colored borders overlap. It is fixed in Chrome Canary and was scheduled to ship in Chrome 159 on December 8th 2026. Until then, put the borders on separate elements, e.g. `::before` / `::after`:

```html
<style>
  .box {
    position: relative;
    background: hsl(45deg 90% 60%);
    border-radius: 32px;
    corner-shape: bevel;

    &::before, &::after {
      content: '';
      position: absolute;
      inset: 0;
      border-radius: inherit;
      corner-shape: inherit;
      pointer-events: none;
    }
    &::before {
      border-top: 6px solid hsl(50deg 100% 75%);
    }
    &::after {
      border-bottom: 6px solid hsl(35deg 60% 46%);
    }
  }
</style>

<div class="box"></div>
```

### 3. Solid top and bottom edges (no taper)

For the Button Sounds UI, Comeau preferred each corner to match either the top or bottom color all the way through, rather than tapering. On an 8-sided octagon:

- The top three edges are a lighter color.
- The bottom three edges are a darker color.
- The two vertical edges connecting them are somewhere in-between.

Trick: a `::before` with `border-radius` only on the top two corners, no bottom border, and `height` equal to that radius, becomes a trapezoid that sits flush as the top edge. Flip it for `::after`.

```html
<style>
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
</style>

<div class="box"></div>
```

### 4. Side borders with `outline`

A regular `border` on the parent wraps around the top/bottom edges and leaves a gap between the corners:

```html
<style>
  .box {
    --r: 32px;
    position: relative;
    border-radius: var(--r);
    /*
      👇 Try adding a regular border:
    */
    border: 6px solid darkgray;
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
</style>

<div class="box"></div>
```

Use `outline` plus a negative `outline-offset` so the side stroke sits underneath the top/bottom edges:

```html
<style>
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
</style>

<div class="box"></div>
```

The joint between top/bottom and sides is horizontal, not angled. Comeau says this is not visible with 1–2px borders (the chunky 6px demo makes it obvious).

### 5. Nested borders (cubbyhole)

Give the platform an outer edge as well. Flip the outer box (darker on top, lighter on the bottom) so it reads as a recessed hole or cubby. Comeau tunes colors in HSL.

```html
<style>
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
</style>

<div class="outer box">
  <div class="inner box"></div>
</div>
```

### 6. Angled bevels

Use different horizontal and vertical radii. The `/` in `border-radius` is a delimiter, not division. The property takes eight values: four horizontal, then four vertical. If only the first set is given, those values are copied for the vertical radii.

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

Elliptical `border-radius` (this long predated `corner-shape`):

```html
<style>
  .box {
    border: 2px solid tomato;
    border-radius: 16px / 32px;
  }
</style>

<div class="box"></div>
```

`corner-shape` has other values beyond this post. `squircle` is noted as producing more satisfying rounded corners with asymmetrical / elliptical values:

```html
<style>
  .box {
    border: 2px solid tomato;
    border-radius: 32px / 64px;
    corner-shape: squircle;
  }
</style>

<div class="box"></div>
```

## Gotchas

- **Support.** As of late 2026, `corner-shape` is only in Chromium. It is implemented in Safari 27.3 beta and Firefox 162 nightly. Comeau treats it as a valid progressive enhancement (unsupported browsers keep ordinary rounded corners).
- **Depth is `border-radius`, not a new property.** The CSS Working Group reused `border-radius` rather than adding something like `bevel-depth`.
- **`clip-path` is not a full substitute.** It can cut shapes, but it is applied after borders, outlines, and shadows, so those won't follow the cut.
- **Harsh mid-bevel color break.** Mixed `border-*-color` values change color at the center of the bevel.
- **Chrome overlap bug.** Adjacent different-colored borders overlap ([issue 577393733](https://issues.chromium.org/issues/577393733)). Fixed in Canary; the article said the fix ships in Chrome 159 on December 8th 2026. Workaround: put those borders on separate elements (`::before` / `::after`).
- **Don't put a regular `border` on the parent** when using the trapezoid top/bottom pseudos; it wraps around those edges and leaves a gap. Use `outline` + negative `outline-offset` instead.
- **Don't use this `outline` trick on interactive elements** (button, link, input). It overrides the focus outline. Two workarounds from the article: (1) apply the beveled edge to a parent `<div>` that wraps the interactive element (Comeau's preference; also works as a `BeveledBox` wrapper), or (2) omit the outline/border and build the left/right edges with two child `<span>` elements, `position: absolute`, and `calc()`.
- **Horizontal joints.** The top/bottom-to-side joint is drawn horizontally, not angled. Invisible at 1–2px; obvious with thick borders.

## Related

None yet.
