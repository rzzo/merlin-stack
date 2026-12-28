# NVIDIA SimReady Assets: find, fetch one USD asset, convert for Godot or Three.js

- **Source:** [nvidia/simready-assets on Hugging Face](https://huggingface.co/datasets/nvidia/simready-assets)
- **Author:** NVIDIA
- **License:** CC BY 4.0 (dataset card `license: cc-by-4.0`; each asset's `com.nvidia.simready.packaging.json` says `"license": "CC-BY-4.0"`, and `.metadata/LICENSE.txt` is the CC BY 4.0 text)
- **Date added:** 2026-12-28

note: checked 2026-12-28 against dataset revision `c87614185fef57102b9c9dc1d44b5fa7a2a5d844` (last modified 2026-12-11). Only metadata, folder listings and a few small text files were read; no asset was downloaded.

## Summary

A public, ungated Hugging Face dataset of simulation-ready USD props (appliances, equipment, furniture, engine parts, groceries and more), one folder per asset, licensed CC BY 4.0.
There is no catalog file: the top-level folder names are the index, so an agent can search them through the Hub API and download only the one asset folder it needs.

## What the dataset says

- The card is short: it welcomes users to "NVIDIA's open-source SimReady Assets dataset" and points to [SimReady Central](https://huggingface.co/spaces/nvidia/simready-central) for discovering simulation-ready assets, and to [nvidia/simready-central-library](https://huggingface.co/datasets/nvidia/simready-central-library) for contributors. Front matter: `license: cc-by-4.0`, `viewer: false`.
- The dataset page shows **3,285 assets** (USD) and **Total file size: 506 GB**. The top-level listing has 3,285 asset folders plus `.gitattributes` and `README.md`.
- Not gated, not private.

## Layout (from the Hub API listings)

Top level: one folder per asset, named `<category>_<name>_<variant>`, e.g. `appliance_microwave_a01`.

Inside one asset (`appliance_microwave_a01`):

```text
appliance_microwave_a01/
  com.nvidia.simready.packaging.json          license, package id, hashes
  .metadata/
    LICENSE.txt                               CC BY 4.0 text
    com.nvidia.simready.root_usds.json        entry USD file(s)
    com.nvidia.simready.packaging.bom.json    bill of materials
    ...validation / conformance / benchmark JSON
  simready_usd/
    sm_appliance_microwave_a01_01.usda        root USD (entry point)
    payloads/base.usda, geometries.usd, instances*.usda, materials.usda, Physics/
    payloads/materials/*.mdl, materials/OmniPBR/*.mdl
    Textures/t_*_alb.png, t_*_nor.png, t_*_orm.png, t_*_rou.png
    source_assets/                            copies of MDL files and textures
    runnables/physics/{mujoco,newton,physx}.usd[a]
    .thumbs/                                  preview PNGs
```

- `.metadata/com.nvidia.simready.root_usds.json` lists the entry file: `"simready_usd/sm_appliance_microwave_a01_01.usda"`.
- The root USD header has `metersPerUnit = 1`, `upAxis = "Z"`, `defaultPrim = "RootNode"`, and references `./payloads/base.usda`. Metadata records `asset_license = "CC-BY-4.0"`, `author = "NVIDIA"`, category, extents and mass.
- Materials are NVIDIA MDL (OmniPBR / OmniGlass). Texture suffixes: `_alb` albedo, `_nor` normal, `_orm` occlusion/roughness/metallic, `_rou` roughness.
- note: that one asset folder lists about 560 MB, mostly large texture PNGs, and textures appear in both `Textures/` and `source_assets/`. Asset folders vary widely in size, so check before downloading.

## Technique

### 1. Search the index without cloning

List top-level folders through the API (paginated, 1,000 per page; follow the `Link: rel="next"` header):

```bash
curl -sS "https://huggingface.co/api/datasets/nvidia/simready-assets/tree/main" -o tree.json
```

Then filter folder names by keyword, e.g. `microwave`, `chair`, `valve`. Never `git clone` the dataset and never run an unfiltered `hf download` / `snapshot_download`: that pulls the whole ~506 GB.

### 2. Inspect one asset folder

```bash
curl -sS "https://huggingface.co/api/datasets/nvidia/simready-assets/tree/main/appliance_microwave_a01?recursive=true"
curl -sSL "https://huggingface.co/datasets/nvidia/simready-assets/resolve/main/appliance_microwave_a01/.metadata/com.nvidia.simready.root_usds.json"
```

Sum the file sizes in the listing to see the download size first.

### 3. Download only that asset

```bash
hf download nvidia/simready-assets --repo-type dataset \
  --include "appliance_microwave_a01/**" \
  --exclude "**/.*" "**/source_assets/**" "**/runnables/**" \
  --local-dir ./simready
```

note: `--exclude` skips thumbnails/metadata dot-folders, duplicate `source_assets/` copies and physics runnables, which a render-only conversion does not need. Drop the excludes if the USD references a file under `source_assets/` or you need the license text from `.metadata/` (it is small; fetch it separately if excluded). A single file can also be fetched directly:

```bash
curl -sSL -o LICENSE.txt "https://huggingface.co/datasets/nvidia/simready-assets/resolve/main/appliance_microwave_a01/.metadata/LICENSE.txt"
```

### 4. Convert in Blender (note: our conversion notes, not from the dataset)

1. Open the root USD named in `root_usds.json` (`File > Import > Universal Scene Description (.usd/.usdc/.usda)`), so payloads and references resolve relative to it. Keep the folder structure intact.
2. Scale: `metersPerUnit = 1`, so the asset is already in meters. Leave the import scale at 1 unless the scene uses other units.
3. Up axis: the USD is Z-up, and Blender is Z-up, so the import normally lands upright. Check the orientation in the viewport; if it lies on its side, rotate it +90° about X and apply the rotation.
4. Materials: MDL (OmniPBR) usually does not come through as Principled BSDF. Rebuild each material: `_alb` → Base Color (sRGB), `_nor` → Normal Map node (Non-Color), `_orm` split with Separate Color: R → Ambient Occlusion (optional), G → Roughness, B → Metallic (Non-Color). Use `_rou` for roughness when there is no `_orm`.
5. Optional decimation: add a Decimate modifier (Collapse) for real-time use, or downscale textures (e.g. to 1K/2K) before export.
6. Export `File > Export > glTF 2.0 (.glb/.gltf)` with **+Y Up** on (the default), which converts Blender's Z-up to glTF's Y-up. Use GLB for a single file with embedded textures.

### 5. Use in Godot or Three.js (note)

- **Godot 4:** copy the `.glb` into the project; Godot imports it as a scene. Check scale (1 unit = 1 m) and that materials show albedo, normal and ORM correctly.
- **Three.js:** load with `GLTFLoader`; enable the right color spaces (`texture.colorSpace = THREE.SRGBColorSpace` for base color maps is handled by the loader for glTF).

### 6. Record CC BY 4.0 attribution

Keep a credits entry per asset used, e.g.:

```text
"appliance_microwave_a01" by NVIDIA, from NVIDIA SimReady Assets
(https://huggingface.co/datasets/nvidia/simready-assets), licensed CC BY 4.0
(https://creativecommons.org/licenses/by/4.0/). Modified: converted from USD to glTF, textures resized.
```

CC BY 4.0 requires credit, a link to the license, and an indication if changes were made.

## Gotchas

- No index/catalog file exists; the top-level folder list is the catalog, and the API paginates it.
- The API's `siblings` list is capped (100,000 files), so count assets from the paginated top-level tree, not from `siblings`.
- An unfiltered clone or download pulls the whole dataset (~506 GB on the dataset page).
- Payloads and texture paths are relative: download the whole asset folder (minus excludes), not just the root `.usda`.
- MDL materials do not translate automatically in Blender; expect to rewire textures.
- Physics payloads (PhysX, MuJoCo, Newton) are for simulation and are not needed for rendering.

## Related

- [3D Model Anything: iPhone LiDAR scan to Three.js](3d-model-anything.md)
- [Low-poly rocks in Blender](blender-low-poly-rocks.md)
- Skill: `nvidia-simready-assets`
