---
name: 3d-model-anything
description: Use when turning an iPhone LiDAR room scan from the 3D Model Anything app (or a RoomPlan JSON or GLB scan) into an editable Three.js room. Covers exporting the scan bundle, converting and measuring it, modeling from scan and photo evidence, matched-camera comparison, and keeping personal scans private.
---

# 3D Model Anything: iPhone LiDAR scan to Three.js

Doc: https://github.com/rzzo/merlin-stack/blob/master/docs/game-dev/3d-art/3d-model-anything.md
Source: https://github.com/wesbos/3d-model-anything (Wes Bos, MIT). The repo ships the `scan-to-threejs` skill at `.agents/skills/scan-to-threejs/`; use its scripts and references directly rather than reimplementing them.

## Privacy guardrail

Personal or home LiDAR scans, their photos, depth frames and comparison renders are private. Keep them local, keep capture folders git-ignored (the source ignores `data/captures-in/`, `data/captures/`, `data/scans/`), and never commit them to a public repo or publish them in a demo. The source says: "Keep your captures private; inspect assets before publishing your own demo."

## Steps

1. **Capture.** On a LiDAR iPhone Pro or iPad Pro (iOS/iPadOS 17+), scan the room with the 3D Model Anything app. It records RoomPlan walls/openings/furniture boxes, the LiDAR mesh, posed photos with intrinsics, and depth frames.
2. **Export.** Share the room or session via the system share sheet and extract it into an ignored `data/captures-in/<room>/`. Session format: `house-capture/5` (`manifest.json`, `rooms/`, `mesh/`, `photos/`, `depth/`). Whole house: `house-project/1` (`house.json`, `zones/`, `sessions/`).
3. **Set up.** Clone the repo, `npm ci`, `npm run dev` (viewer at http://localhost:5188). Helpers need Python 3; photo work needs Pillow.
4. **Convert.** `house_to_rooms.py` for a house, `bundle_to_room.py` for a session bundle (use the real room index from the manifest), `measure_scan.mjs` for GLB/glTF. Coordinates: meters, +Y up, right-handed. Keep transforms; never align sessions by matching room names.
5. **Inspect.** Draw the plan with `bundle_plan.py`, review a photo contact sheet, and note walls, openings, ceiling steps and object sizes. Record uncertainty rather than inventing measurements.
6. **Model.** Block out floor, walls, openings and large furniture first, then refine to the requested fidelity. RoomPlan boxes are bounds, not finished furniture; take ceiling shape from photos or the mesh.
7. **Compare.** Prepare photos in the converted room's order with `prepare_photos.py`, then render matched views:
   ```sh
   CAP_URL=http://localhost:5188 "$S/cmp.sh" plan 'room=my-room&view=top&ppm=110'
   CAP_URL=http://localhost:5188 "$S/cmp_photo.sh" my-room 0 13 26
   ```
   Inspect, fix the largest discrepancy, repeat. Do not crop comparisons by non-black pixels.
8. **Deliver.** Register the room module in `demos/index.ts`, run `npm run build`, check viewer modes and browser errors, and report which details are measured, modeled or approximate.

## Gotchas

- `gltf-transform optimize` simplifies by default; use `--simplify false` for scans.
- Photo JPEGs are raw landscape sensor pixels; ignore EXIF when projecting with intrinsics.
- `worldmap.arworldmap` is an ARKit map, not a mesh.
- The office demo assets have separate terms from the MIT code.
