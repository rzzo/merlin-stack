# Button size and shadow

- **Source:** [Instagram post](https://www.instagram.com/twineuidesign/p/B5d6i_sgP_L/) — “3 Rules for Perfect Button Size,” Tip Nº10, by [@konstantinzhuck](https://www.instagram.com/konstantinzhuck/) (posted by [@twineuidesign](https://www.instagram.com/twineuidesign/))
- **Author:** Konstantin Zhuck (@konstantinzhuck)
- **Posted:** 2019-11-29
- **Source 2:** [Instagram post](https://www.instagram.com/uxbrainy/p/BzvdO9tA7lm/) — “3 Rules To Perfect Button Shadow,” Tip Nº3 plus a bonus formula, Brain By @konstantinzhuck (posted by [@uxbrainy](https://www.instagram.com/uxbrainy/)). A second copy of the same carousel is at [hellotegra/p/BylDzerAz1a](https://www.instagram.com/hellotegra/p/BylDzerAz1a/) (Courtesy of @konstantinzhuck, posted 2019-06-11); that copy is missing the bonus-formula slide, so the complete source is the @uxbrainy post (2019-07-10).
- **Date added:** 2026-12-04

## Summary

A button’s horizontal padding should be larger than its vertical padding, which should be larger than the type size (32 px / 18 px / 16 pt). A button shadow should match the button color, stay under 40% opacity, and sit smaller than the button; a starting formula is given for regular sizes.

## Technique

### Size (Tip Nº10)

1. **Don’t make the button too wide or too narrow.** Perfect horizontal padding for web: **32 px**. Bad examples in the slides: 12 px (too narrow) and 48 px (too wide). On mobile, horizontal padding “could be extended for full screen width.”
2. **Don’t make the button too high or too low.** Perfect vertical padding for web and for mobile: **18 px**. Bad examples: 4 px (too low) and 22 px (too high).
3. **Don’t make the text too big or too small.** Perfect text size for web and for mobile: **16 pt**. Bad examples: 12 pt and 20 pt.

**Formula:** A **32 px** (horizontal padding), B **18 px** (vertical padding), C **16 pt** (text). **A > B > C**. Horizontal paddings should always be bigger than vertical; vertical paddings should always be bigger than the text size. Horizontal paddings: 32 px (more on mobile).

### Shadow (Tip Nº3, plus bonus formula)

1. **Use a shadow color similar to the button color.** Bad: a purple Login with a black shadow. Good: a blue Login with a blue shadow.
2. **Use opacity less than 40%.** Bad: 55%. Good: 30%.
3. **Make the shadow smaller than the button.** Bad: “Size like button.” Good: **70% size**.

**Bonus — the secret formula**, “for regular button sizes. The most important things are: opacity, Y-position and spread.”

| Property | Value |
|---|---|
| Opacity | **35%** |
| X | **0** |
| Y | **18–24** |
| Blur | **40–48** |
| Spread | **−12** |

Final notes from the slides: shadows should complement the button and “shouldn’t pay much attention.” Use them when they are necessary, “not only to visual aesthetics,” and not “just for the beauty.” The formula is “only the starting point.”

## Gotchas

- Mobile may go full-width horizontally, but vertical padding and type stay 18 px and 16 pt in this recipe.
- A black shadow on a colored button is the explicit anti-pattern.
- Opacity at 55% is too strong; stay under 40% (30% is the “good” example; 35% is the formula).

## Related

- [Soft UI (neumorphic) shadows](soft-ui-shadows.md)
- [Fitting many actions into a table row](table-row-actions.md)
- [13 steps toward a responsive website](../layout/responsive-website-tips.md) (full-width mobile buttons also appear there)
- Skill: `ui-button-design`
