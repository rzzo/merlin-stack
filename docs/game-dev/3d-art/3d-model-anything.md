# 3D Model Anything: iPhone LiDAR scan to an editable Three.js room

- **Source:** [wesbos/3d-model-anything](https://github.com/wesbos/3d-model-anything)
- **Author:** Wes Bos ([wesbos](https://github.com/wesbos))
- **License:** MIT (code and the bundled `scan-to-threejs` skill), Copyright (c) 2026 Wes Bos. The office demo's images and textures have separate terms (`ASSETS-LICENSE.md`).
- **Date added:** 2026-12-28

note: read at commit `b83e6dcb7275cccc20fbc954085884c76ef6cc3f` (2026-12-14). Written from the repo's concepts and workflow; see the source for its code and helper scripts.

## Summary

Capture a room on a LiDAR iPhone with the free 3D Model Anything app, export the scan bundle, then have an AI coding agent rebuild it as an editable Three.js scene using the repo's `scan-to-threejs` skill and viewer.
It is an iterative reconstruction workflow: the scan is measurement evidence and the posed photos are visual evidence, and the agent models, renders from the same cameras, compares, and fixes the biggest differences.

## Technique (from the source)

1. **Capture.** Scanning needs a LiDAR iPhone Pro or iPad Pro on iOS/iPadOS 17+. In one ARSession the app records RoomPlan geometry (labeled walls, doors, windows, openings, furniture boxes), the LiDAR mesh (`mesh/room-N.ply`, colored live by photo coverage), posed photos with camera pose and intrinsics, and depth frames. [App Store](https://apps.apple.com/app/3d-model-anything/id6825843398).
2. **Export and extract.** Share the room or session through the system share sheet (AirDrop or Files) and extract it into `data/captures-in/<room>/`, which the repo's `.gitignore` excludes. Session exports use the `house-capture/5` format; a whole house uses `house-project/1` (`house.json`, `zones/`, `sessions/`).
3. **Know the bundle.** A session holds `manifest.json`, `structure.json|usdz` (RoomPlan merge), `rooms/room-N.json` (RoomPlan JSON), `mesh/room-N.ply`, `photos/photos.json` + `photos/NNNN.jpg`, `depth/` frames, and `worldmap.arworldmap` (an ARKit map, not a mesh). Coordinates: meters, +Y up, right-handed, same as Three.js. Photo transforms are camera-to-world and the camera looks down −Z; JPEG pixels are the raw landscape sensor image, so ignore EXIF when projecting.
4. **Use the skill.** Open the repo in an agent that supports local skills and ask it to use **scan-to-threejs** (`.agents/skills/scan-to-threejs/SKILL.md`) on the extracted export. The viewer/runtime in the repo is needed for its capture workflow.
5. **Convert and measure.** Pick the converter by input: `house_to_rooms.py` for a house (`house.json`), `bundle_to_room.py` for a session or shared-room bundle (`manifest.json`; keep original room indices, which need not start at 0), `measure_scan.mjs` for GLB/glTF scans. Raw RoomPlan JSON gives walls, openings and object bounds only. Keep session-to-room and room-to-house transforms and apply them to geometry, photo poses, lights and reference layers. Never align sessions just because room names match.
6. **Start with the plan.** `bundle_plan.py` draws walls, doors, windows, furniture boxes and each photo's position and direction, and prints per-wall photo coverage. Then review a photo contact sheet.
7. **Model from evidence.** Establish floor, wall planes, openings, ceiling steps and object dimensions before detail. RoomPlan boxes are bounds, not finished furniture; RoomPlan reports one flat height per wall, so take ceiling shape from photos or the mesh. Record uncertainty instead of inventing measurements. Modeling conventions: floor at y = 0, room centered on x/z, walls as `WallDef` data (origin, along-wall `u`, inward normal `n`), profile sweeps for moldings and trim, furniture built from simple recipes.
8. **Prepare photos.** `prepare_photos.py` rotates the raw sensor pixels once, resizes them, and names them in the converted room's photo order. Do not assume sorted filenames match filtered photo indices.
9. **Compare with matched cameras.** With the viewer running (`npm ci`, `npm run dev`, http://localhost:5188):
   ```sh
   CAP_URL=http://localhost:5188 "$S/cmp.sh" plan 'room=my-room&view=top&ppm=110'
   CAP_URL=http://localhost:5188 "$S/cmp_photo.sh" my-room 0 13 26
   ```
   These capture and stitch comparisons; they do not score similarity. Inspect, fix the largest discrepancy, repeat. Do not crop by non-black pixels: empty scan regions are evidence. The Overlay view (scan at 45% opacity) is the quickest alignment check.
10. **Deliver.** Implement a `RoomModule`, register it in `demos/index.ts`, run the production build, check viewer modes and browser errors, and state which details are measured, modeled or approximate.

Requirements: Node.js 22.12+ for the viewer; Python 3 for helpers; Pillow for photo prep and comparisons; optional depth reconstruction needs NumPy, Open3D and Pillow; capture scripts use the `agent-browser` CLI.

## Privacy

From the source: "Keep your captures private; inspect assets before publishing your own demo." Only the office example is distributed; other rooms, scan bundles and photo collections are not, and personal capture folders are git-ignored.

note: treat any personal or home LiDAR scan, its photos, depth frames and derived comparisons as private. Keep them local, keep them out of public repos (check `.gitignore` before committing), and do not upload them to public demos or datasets.

## Gotchas

- `gltf-transform optimize` simplifies by default; pass `--simplify false` for scans.
- `worldmap.arworldmap` is not a mesh or a Three.js asset.
- PLY red/green coverage colors are diagnostic, not photographic textures.
- Separate sessions do not necessarily share a world frame; identity matrices alone do not prove alignment.
- A passing build does not establish visual accuracy; compare matched-camera renders.
- The office demo's assets are not covered by the MIT license.

## Related

- [NVIDIA SimReady Assets](nvidia-simready-assets.md)
- [Papercraft pop-up dioramas in three.js](papercraft-diorama-threejs.md)
- Skill: `3d-model-anything`
