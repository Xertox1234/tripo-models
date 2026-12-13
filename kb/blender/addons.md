---
name: Blender add-ons (installed and worth buying)
description: What is installed in Blender 5.3 on Will's Mac, what each is for, and what to buy next
---
# Blender add-ons

Blender **5.3.0** on Will's Mac, config in `~/Library/Application Support/Blender/5.3/`. Inventory read headless and read-only on 2026-12-13. Prices from the stores on 2026-12-13; check before buying (Superhive runs 25% sales a few times a year [C]).

## Installed
| Add-on | Version | On? | Use in our pipeline | Evidence |
|---|---|---|---|---|
| Auto-Rig Pro (full) | 3.79.25 (extension) | yes | Rigging from reference bones; **Remap** retargeting; **Game Engine export** (FBX/glTF for Unity/Unreal with humanoid naming). The full tier is the one with export and Remap ($50; Lite $25 has neither). Supports Blender 2.93-5.3. | [V Superhive] [T Joe/Shard rigs were made by script, not ARP; ARP export untested] |
| Quad Remesher | 1.4.3 (legacy add-on, commercial licence) | yes | One-click quad retopology for deforming parts; guide with curves/density. Broke shading where shells overlap; lost to Decimate on rigid parts. | [T orb] |
| Tripo Bridge | 1.1.0 | yes | Imports from Tripo Studio. Fallback only now. | [T] |
| MCP (Blender Lab) | 1.0.3 (extension) | yes | Lets Claude drive the open Blender. | [T] |
| ND (HugeMenace) | 2.2.1 (extension) | **no, installed but off** | Non-destructive hard-surface modelling (bevels, booleans, panels). Useful for hand-made robot parts, greebles, weapons/props for a pack. Enable in Preferences > Add-ons. Free. | [V blender.org extensions] |
| Charge Open Movie Library | 1.0.0 | asset library | Hard-surface objects, materials, FX setups from Blender Studio's film; appears in the Asset Browser. Good kitbash material for props (check its licence, CC-BY [I]). | [V] |
Bundled and on: glTF 2.0 (5.3.43), FBX (5.15.0), BVH, SVG, UV Layout export, Pose Library, Cycles. Bundled but **off**: Rigify, **Node Wrangler** (turn it on: fast texture/material node setup for PBR work), Hydra Storm, VR preview.

## What a game-character pipeline still lacks
Baking (high to low, ORM packing), serious UV tools (seams, texel density, packing), robust skin weights for messy AI meshes, a facial shape-key generator, animation layering. See `kb/game/standards.md`.

## Buy next (ranked for game characters)
| # | Add-on | Price | Why for us | Blender support |
|---|---|---|---|---|
| 1 | **SimpleBake** | $20 single | Bakes Meshy's colour + normal + AO onto a retopo mesh, packs ORM, batch exports maps with engine naming and OpenGL/DirectX normal switching. The step every game character needs, and the biggest gap. | 5.0+ (official releases) [V] |
| 2 | **Zen UV** | $39 standard | Unwrapping, seams, **texel density** get/set, trim sheets, good packing. The UV step after Quad Remesher. | release notes fix 5.0+ [V ArtStation]; test on 5.3 |
| 3 | **Voxel Heat Diffuse Skinning** | ~$30 | Weights for non-watertight or self-intersecting meshes. Shard2's heat weighting failed on the self-intersecting ruff and needed a voxel-remesh proxy by hand [T shard2]; this does that in one step. | check page [C price] |
| 4 | **Faceit** | $78 (ARKit tier), $99 (unlimited) | Semi-automatic face rig, generates the **52 ARKit shape keys**, visemes/phoneme presets, ARKit and Audio2Face capture import. Only when selling a character with a real face; screen-face robots don't need it. | 3.0-5.3 [V Superhive] |
| 5 | UVPackmaster 4 | $55 single | Best-in-class packing; GPU path is CUDA/Vulkan, so on a Mac expect the CPU path [I]. Only if Zen UV's packing is not enough. | 2.93-5.3 [V] |
| 6 | Animation Layers | ~$30 | Layered keyframing over the NLA; faster clip variants (e.g. walk + wave). | [C price] |
Core set 1-3: about **$89**. With Faceit: about $167.

## Free and worth installing
- **Node Wrangler** (bundled, just enable).
- **Send to Unreal** (Epic, MIT) if Unreal is a target [C].
- **TexTools** (texel density, bake helpers) as a free alternative to Zen UV [C].
- **LODGen** (needs 4.5+) or **LODify** (4.2+) for LOD chains [C]; or our own Decimate script.
- **Rokoko Studio Live** (LGPL): retargets between armatures, streams mocap, handles 52 face shapes [C].

## Skip for now
- **RetopoFlow 4** ($59.99): manual retopo; Quad Remesher covers us, and the store lists Blender 4.2-5.2, not yet 5.3 [V].
- **Hard Ops / BoxCutter** ($19 each, $38 bundle) [C]: ND (installed, free) covers hard-surface needs for now.
- **Better FBX** ($25) [C]: ARP's Game Engine export already writes engine-clean FBX.
- **Bake Wrangler** ($40 commercial) [C]: node-based and powerful, more setup than SimpleBake.
History: on 2026-12-12 SimpleBake, Hard Ops and Faceit were on hold; Will said on 2026-12-13 he plans to buy a few more.

## Rules for add-ons in this repo
- Scripts must not depend on a paid add-on silently: check `addon_utils.check(<module>)` and fail with a clear message.
- Record each new add-on here (name, version, date, what it is for) when Will installs it, then mark its claims [T] once used.
