# Pixel art dioramas in three.js (Diorama playbook)

- **Source:** [Instagram post](https://www.instagram.com/repo.creative/reel/DfEdYDOiIoq/)
- **Source:** [@repo.creative](https://www.instagram.com/repo.creative/)
- **Author:** @repo.creative
- **Posted:** 2026-10-29
- **Date added:** 2026-12-03

## Summary

Tiny animated pixel art scenes rendered live in three.js, with every frame drawn by code, built from a free MIT playbook called Diorama.
The look stays fixed while the subject changes: a slab, a locked camera, a 64-colour palette with dither, inked outlines, and toy-sized people with real joint animation.

## Technique (from the video)

1. Put each scene on a little slab.
2. Lock the camera.
3. Limit everything to a 64-colour palette with dither.
4. Ink the outlines.
5. Add toy-sized people with real joint animation.
6. Change the subject (a pool, a gold rush street, a bank job); keep the look.
7. One skill file holds the whole workflow, so a coding agent can build a scene from a prompt.

The post shares the link by DM only, not publicly.

## Probable repo (note: unverified)

note: a public MIT repo matches the video's description closely: [sloemo01/diorama](https://github.com/sloemo01/diorama). It was created 2026-10-24, before the post. Its README uses the same phrases: slab, 64 colour palette with ordered dither, inked contour, toy-scale people with real joint animation, pool and bank job scenes. The post doesn't link it, so this is a best match, not a confirmed source. The current README differs in one place: a "resettable three-quarter hero camera with free user orbit" rather than a fully locked camera.

Settings from that README:

- **Post pass, fixed order:** draw the render into a small buffer, then gamma, grade, a 64-entry palette snap, ordered dither, an ink contour, and a nearest-neighbour upscale.
- **One camera solve:** fit the camera to the slab's bounding box once, at a fixed three-quarter azimuth, with a `subjectScale` margin. No auto-spin.
- **Everything is a function of `t`:** actors, props, effects and camera come from a beat sheet each frame, so any frame can be frozen and compared.
- **Animation in five layers:** idle, locomotion, secondary motion, glance and weight shifts, then scripted acting on top.

Install (from the README):

```bash
npx --yes @sloemo/diorama "<target>"
```

QA debug handle the README's scripts expect:

```js
window.__diorama = {
  THREE, scene, camera, renderer, post,
  freeze(t) { /* draw(t) synchronously */ },
  view(pos, tgt) { /* optional debug camera */ }
};
window.__dioramaReady = true;
```

## Gotchas

- The video shows the results, not the code. The settings above come from the probable repo, not the post.
- The repo ships its own `SKILL.md`, so this library has no separate skill for it; the shared pixel art rules are in `pixel-art-basics`.

## Related

- [Pixel art scaling: 3 mistakes, 1 fix](pixel-art-scaling.md)
- [Sprite stacking](sprite-stacking.md)
- [Papercraft pop-up dioramas in three.js](../3d-art/papercraft-diorama-threejs.md) (a different look: printed cardstock, hinges, tilt-shift)
- Skill: `pixel-art-basics`
