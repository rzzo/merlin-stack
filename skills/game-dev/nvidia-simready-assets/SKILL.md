---
name: nvidia-simready-assets
description: Use when a project needs a realistic 3D prop from NVIDIA's SimReady Assets dataset on Hugging Face (CC BY 4.0). Find an asset by searching the folder index, download only that one USD asset and its textures, convert it in Blender to GLB for Godot or Three.js, and record the CC BY 4.0 attribution.
---

# NVIDIA SimReady Assets

Doc: https://github.com/rzzo/merlin-stack/blob/master/docs/game-dev/3d-art/nvidia-simready-assets.md
Source: https://huggingface.co/datasets/nvidia/simready-assets (NVIDIA, CC BY 4.0, 3,285 USD assets, ~506 GB total)

## Rules

- Never clone the dataset or run an unfiltered download. Fetch only the chosen asset folder.
- Keep each asset's folder structure so relative USD payloads and texture paths resolve.

## Steps

1. **Search the index.** There is no catalog file; the top-level folders are the index. List them (paginated, follow `Link: rel="next"`):
   ```bash
   curl -sS "https://huggingface.co/api/datasets/nvidia/simready-assets/tree/main" -o tree.json
   ```
   Filter folder names (`<category>_<name>_<variant>`) by keyword and pick one, e.g. `appliance_microwave_a01`.
2. **Inspect it.** List the folder recursively and sum sizes before downloading:
   ```bash
   curl -sS "https://huggingface.co/api/datasets/nvidia/simready-assets/tree/main/<asset>?recursive=true"
   curl -sSL "https://huggingface.co/datasets/nvidia/simready-assets/resolve/main/<asset>/.metadata/com.nvidia.simready.root_usds.json"
   ```
   The root-USD JSON names the entry file, e.g. `simready_usd/sm_<asset>_01.usda`.
3. **Download only that asset:**
   ```bash
   hf download nvidia/simready-assets --repo-type dataset \
     --include "<asset>/**" \
     --exclude "**/.*" "**/source_assets/**" "**/runnables/**" \
     --local-dir ./simready
   ```
   Keep the license text: `<asset>/.metadata/LICENSE.txt` (fetch it directly if excluded).
4. **Convert in Blender.**
   - Import the root USD (`File > Import > Universal Scene Description`).
   - Scale: `metersPerUnit = 1`, so it is already in meters.
   - Up axis: the USD is Z-up and Blender is Z-up; if the model lies on its side, rotate +90° about X and apply.
   - Materials are MDL (OmniPBR) and usually do not import as Principled BSDF. Rebuild: `_alb` → Base Color (sRGB); `_nor` → Normal Map (Non-Color); `_orm` → Separate Color, G → Roughness, B → Metallic, R → AO (all Non-Color); `_rou` → Roughness if no `_orm`.
   - Optional: Decimate modifier and texture downscale for real-time use.
   - Export `glTF 2.0` as `.glb` with **+Y Up** on.
5. **Use it.** Godot 4 imports the `.glb` as a scene. Three.js loads it with `GLTFLoader`.
6. **Attribute (CC BY 4.0).** Record credit, license link, and changes, e.g.:
   ```text
   "<asset>" by NVIDIA, from NVIDIA SimReady Assets (https://huggingface.co/datasets/nvidia/simready-assets),
   licensed CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/). Modified: converted USD to glTF.
   ```

## Gotchas

- Download the whole asset folder, not just the root `.usda`; geometry, materials and textures live in `payloads/` and `Textures/`.
- Textures may be duplicated under `source_assets/`; exclude it unless the USD references it.
- Physics payloads (PhysX, MuJoCo, Newton) are not needed for rendering.
