# Icon libraries, and a dated SF Symbols note

- **Source:** [Instagram post](https://www.instagram.com/memorisely/reel/Df18PLqOcHS/)
- **Author:** Memorisely (@memorisely)
- **Posted:** 2026-11-17
- **Source 2:** [Instagram post](https://www.instagram.com/design_pilot/p/BzDZvieARd5/) — “How to improve your UI Design workflow with SF Symbols,” by Chethan (@design_pilot), about the SF Symbols Mac app from [@apple](https://www.instagram.com/apple/). Posted 2019-06-23; this section is **dated (WWDC 2019 / iOS 13)** and is not a current SF Symbols reference.
- **Date added:** 2026-12-04

## Summary

Pick one icon library per product and do not mix sets or design a one-off icon family from scratch. The second source is a 2019 walkthrough of Apple’s then-new SF Symbols app, kept here as a historical note with the point sizes and container heights it showed.

## One library per product (@memorisely)

On-screen text: “Stop designing your own icons.” The caption: “stick to one library per product. Mixing sets is the quickest way to make a UI feel off.”

Libraries shown:

| Library | URL | Notes on the slide |
|---|---|---|
| Animate UI | [animate-ui.com](https://animate-ui.com) | animated SVG |
| 3D Icons | [3dicons.co](https://3dicons.co) | 3D |
| Untitled UI | [untitledui.com/icons](https://untitledui.com/icons) | Line / Duocolor / Duotone / Solid |
| Phosphor | [phosphoricons.com](https://phosphoricons.com) | weights Thin / Light / Regular / Bold / Fill |
| Heroicons | [heroicons.com](https://heroicons.com) | Outline / Solid / Mini / Micro |
| Lucide | [lucide.dev/icons](https://lucide.dev/icons) | “a common default for React” |

## SF Symbols (dated: WWDC 2019 / iOS 13) (@design_pilot)

This section describes the Mac app and icon set as announced for iOS 13. It is not updated for later SF Symbols releases.

- In iOS 13 the icons were redesigned with a “rounder look,” in outline and filled styles (compared with iOS 12).
- They are “crafted to optically align with the text” and are “compatible only with the San Francisco font.”
- Icons “can be typed in like any text layer.” “The icon stoke changes based on the text weight” (typo “stoke”). Stroke stays the same if the weight stays the same.
- Icons are specified in typographic points and change with the associated text. Examples shown: **17 pt**, **19 pt**, **21 pt**, **23 pt**.
- Each icon has **3 scales** at the same point size. “We do not have to consider the scale when designing. But will be used by the developer. The UI container will pick the right scale for the icon in order to best fit the space.”
- At **font size 17 pt**, the scale examples are:
  - **Small** — container height **24 pt** (a “folder Sample text” pill)
  - **Medium** — container height **36 pt** (a Search field)
  - **Large** — container height **44 pt** (an “Add To” bar)
- “They can be localised for any another language. You can create your own custom icons using the SVG template available from the SF Symbols Mac App.” The File menu in the screenshot includes **Export Custom Symbol Template… (⌘E)** and **Prepare Custom Symbol for Xcode…**

## Gotchas

- Mixing icon libraries in one product is the explicit anti-pattern in the 2026 source.
- The SF Symbols material is from **2019 / iOS 13**. Do not treat those point sizes, scales, or the app menus as a current Apple reference.

## Related

- [Fitting many actions into a table row](../ui-patterns/table-row-actions.md)
- [Eight typography terms](../typography/typography-terms.md)
