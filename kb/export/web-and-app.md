---
name: Export and the Learning Studio app (stages 9-12)
description: Face screen, the under-1 MB export recipe, optimize.sh flags, app contract, camera views, CSP and bloom
---
# Face, export and the app (stages 9 to 12)

Mined 2026-12-13 from the add-face and export-character skills, scripts/optimize.sh and the NOTES.md of Orb, Alto, Joe and Shard2.

## The tutor contract (what the app needs)
- GLB with the 7 standard clips by exact name (or a clip map), and a face: `screen` or `none`. [T orb v3, memory]
- Screen face = a mesh and material both named `FaceScreen`, with one front-projected UV layer, parented to (or weighted to) the head, plus `<name>.layout.json` next to the GLB: `uvAspect`, `eyeU`, `eyeV`, `eyeRadiusV`. The app draws the eyes and icons into an emissive texture at runtime, in its own colours. [skill, T]
- Registered in Learning Studio's `frontend/src/components/tutor/characters.ts`: views (camera position and target for `full` and `bust`), clip map, textures, portrait. Each new body shape needs its own views: Alto's head was cut off in the bust until its views were set (full [0.3,0.57,2.65]->[0,0.5,0], bust [0.15,0.84,1.5]->[0,0.8,0]); Joe (1.74 m) got full [0.64,1,5.9]->[0,0.86,0], bust [0.2,1.52,2.3]->[0,1.42,0.1]. Shard2 kept the old Shard's views by matching its height. [T]
- Tutor PRs: Joe learning_studio #164 (also migration 0011, portrait, css bust zoom), shared question-eyes face #163, Shard rebuild #169. [T]

## Face screen lessons [T]
- Build the visor as a separate mesh over the face area, pushed clear of the facets plus ~3 mm: a visor that hugs facets shows their creases as glare (Alto, Joe). Joe: superellipse N 3 fit by least squares (1, x², x⁴, z, z²) to the band, measured from a front render + depth (`probe_face.py`).
- **Matte, not glossy**: the skill's mirror-gloss recipe (roughness 0.08, coat 1) reflected the viewer's lights when the head tilted back and washed out the eyes (Alto). Now roughness 0.32 to 0.85, coat 0, specular 0 (Joe: matte unlit display, Will's call).
- Marks that sit on the face (Shard's star) are their own small emissive mesh 1.5 mm in front of the visor, weighted from the nearest visor vertex, not drawn into the face texture.
- Generate with a blank visor so nothing painted needs covering (kb/meshy/guide.md).
- Eye size: Joe's eyeRadiusV 0.26 looked small; 0.34 approved. Centred icons can clip at a muzzle arch (Alto).

## Export recipe that hits under 1 MB [T joe, shard2]
1. Apply all modifiers (live Data Transfer = minutes per export).
2. `work/make_export.py`: decimate the body 0.65 (Joe) to 0.7 (Shard2) with a symmetric collapse and re-mark sharp edges at 20 deg. No visible change (`inspect/web/before_after.jpg`). Joe 27.8k verts -> 18,282 tris; Shard2 26,020 -> 18,214 body tris.
3. `bpy.ops.export_scene.gltf(export_format="GLB", export_apply=True, export_animations=True, export_animation_mode="ACTIONS", use_visible=True)`; `use_visible` drops hidden `_original` copies.
4. `QUANTIZE_NORMAL=8 scripts/optimize.sh --plain in.glb out_web_plain.glb` -> Joe 0.97 MB, Shard2 0.98 MB, Alto 0.90 MB.
5. `python3 scripts/externalize_textures.py out_web_plain.glb export/app <name>` -> `<name>.glb` + one `.webp` per texture (Joe 0.76 MB + 2 webp).

## optimize.sh flags and why [V script, T]
- `--plain` (no meshopt): **the app's CSP blocks WebAssembly**, so no MeshoptDecoder; instead `gltf-transform quantize` (KHR_mesh_quantization, read natively) roughly halves a skinned body. The meshopt build (`<name>_web.glb`) is smaller (Alto 0.52 MB) but not for the app.
- `QUANTIZE_NORMAL=8`: 8-bit normals, ~4 bytes a vertex saved; matters for faceted bodies split at sharp edges.
- `--join false`: join merged OrbEye.R into OrbEye.L and the torso into the neck.
- `--prune-attributes false`: pruning stripped the FaceScreen UVs (only used by the runtime texture).
- Still on: weld, simplify, resample, prune; and it **merges identical materials** (OrbShell went into OrbBody): check names the code looks up.
- Textures: WebP, capped at 1,024. WebP was not a visible loss (Shard). [T]
- **Textures as separate files for the app**: three reads embedded images through `fetch()` on a `blob:` URL, which production `connect-src 'self'` blocks; a model with embedded textures loads untextured in production. `externalize_textures.py` + import each texture in `avatarScene.ts` / `modelTextures`. Orb (no textures) doesn't need it. [T shard]
- Normal/ORM maps were removed from Shard's app copy (PR #169). [T]

## Viewer and bloom [T]
- `scripts/viewer` bundles Learning Studio's own tutor code: build every time (`bash scripts/viewer/build.sh`, `LS_FRONTEND` for a worktree). Status JSON: ready, faceMaterials, missing clips, `extensionsRequired` (must not list `EXT_meshopt_compression`).
- Bloom (`tutorBloom.ts`): approved faint level strength 0.07, radius 0.1. Bright painted emission (ears, tail tips) can read near-white with bloom: check in the viewer with `bloom=1` and `measure=1`.
- Learning Studio gotcha: the Mac shell has `NODE_ENV=production`, so `npm ci` skips dev deps and React tests fail ("React.act is not a function"): run vitest with `NODE_ENV=test`.
- Never commit in learning_studio without Will; back up files before replacing; use a worktree per tutor branch.

## For selling (not done yet) [I]
- Stores want FBX too, LODs, and rigs matching engine skeletons (UE5 Mannequin, Unity Humanoid, VRChat). Our lean rigs and screen faces are web-specific; a sellable pack needs a second export profile.
