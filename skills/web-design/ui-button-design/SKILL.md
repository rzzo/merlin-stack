---
name: ui-button-design
description: Use when sizing a UI button or giving it a colored drop shadow, and you need a starting formula for padding, type size, opacity, and spread.
---

# Button size and shadow

Doc: https://github.com/rzzo/merlin-stack/blob/master/docs/web-design/ui-patterns/ui-button-design.md

Horizontal padding should be larger than vertical padding, which should be larger than the type. A button shadow should match the button color, stay under 40% opacity, and sit smaller than the button.

## Size

Use **A 32 px** horizontal padding, **B 18 px** vertical padding, and **C 16 pt** text, with **A > B > C**.

- Horizontal: 32 px on web; on mobile it may extend to full width.
- Vertical: 18 px on web and mobile.
- Type: 16 pt on web and mobile.

Do not use the tight 12 px / 4 px / 12 pt examples, or the oversized 48 px / 22 px / 20 pt ones.

## Shadow

1. Color the shadow similarly to the button (not black on a colored fill).
2. Keep opacity **under 40%** (a good example is **30%**).
3. Make the shadow about **70%** of the button size, not the same size.

Starting formula for regular button sizes (opacity, Y, and spread matter most):

- **Opacity 35%**
- **X 0**
- **Y 18–24**
- **Blur 40–48**
- **Spread −12**

Use shadows to show depth, and only when needed; treat the formula as a starting point.
