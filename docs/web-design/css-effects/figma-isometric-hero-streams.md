# Isometric gradient "streams" hero illustration in Figma

- **Source:** [@marcelkargul, "Here is how we achieved this beautiful hero illustration, 100% done in Figma: Thread 🧵"](https://x.com/marcelkargul/status/2116933228481433739) (2026-11-01)
- **Thread:** [Step 1](https://x.com/marcelkargul/status/2116933233019670927), [Step 2](https://x.com/marcelkargul/status/2116933236785840175), [Step 3](https://x.com/marcelkargul/status/2116933240153936038), [Step 4](https://x.com/marcelkargul/status/2116933244536885427)
- **Author:** @marcelkargul (Kargul Studio)
- **Date added:** 2027-01-02

## Summary

A landing-page hero background built entirely in Figma: blurred colour blobs with noise, a faint isometric grid, and two mirrored bundles of gradient curved lines ("streams") that cross in the middle.
A small isometric 3D icon sits at the crossing, with soft oval light effects behind it.

## Steps

### Step 1: colour background

"Draw shapes inside a hero frame with desired colors. Set them on Plus Darker Appearance. Blur the shapes and apply a noise effect on the entire frame."

From the step image:
- Layer blur: Uniform, Blur 220.
- Noise: Mono, Noise size X 1, Y 1, Density 80%, Color #FFFFFF 25%.

### Step 2: isometric grid and first stream

"Draw and multiply rectangles to build a grid. Use an isometric tool to turn them on 45 isometric angle. Create a mask to fade out the bottom and the top of the grid. Draw a curved line using the Pen Tool. Make it a stroke of 10px. Apply a Linear Gradient to the stroke and adjust the angle. Then multiply the same line on the sides to create a stream. Group them and apply a Mask to fade out the bottom and the top."

From the step image:
- Isometric tool (Skew & Isometric Tool plugin): X-Axis Degree 0.
- Grid mask: linear gradient, stops 0% #000000 0%, 45% #000000 100%, 100% #000000 0%.
- Stream stroke gradient stops: 4% #154940, 13% #31BA77, 30% #ECF9AA, 35% #F4E68C, 41% #C26465, 49% #C86B54, 67% #3565A4, 76% #287171 (all 100%).

### Step 3: mirror the stream

"Once you have the stream, duplicate the entire group and flip it horizontally. Change the colors of the gradient inside the second group of streams. Center the streams."

### Step 4: light, icon, depth

"Draw some ovals and center them on the frame to create some lighting effects. Use opacity 10% Overlay and apply a Blur Effect. Then draw small circles with different colors. Apply the isometric 45 degree angle and place them randomly. Draw a rounded square shape and fill it with a linear gradient. Put your chosen icon in the middle. This time use the 3D Vector plugin to apply an isometric effect with depth. Place it above the streams. Voila, here is the outcome. Feel free to experiment!"

From the step image:
- Oval: blend mode Overlay, fill #F5E7A0 100%, Layer blur.
- 3D Vector plugin: Isometric, depth 10.
- Icon tile gradient: 0% #F4088A, 43% #416DDB, 100% #8DA830 (all 100%).

## Gotchas

- Both the grid and the streams are masked to fade at the top and bottom, so they blend into the background instead of ending in hard lines.
- The small scattered circles are isometric too, which keeps the confetti in the same perspective as the grid.

## Related

- [Better gradients](../color/ui-gradients.md)
- [@marcelkargul overview](../ux-process/marcelkargul-overview.md)
- Skill: `figma-isometric-hero-streams`
