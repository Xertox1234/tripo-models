---
name: Blender add-ons (installed and worth buying)
description: What is installed in Blender 5.3 on Will's Mac, what each is for, and what to buy next
---
# Blender add-ons

Blender **5.3.0** on Will's Mac, config in `~/Library/Application Support/Blender/5.3/`. Inventory read headless and read-only on 2026-12-13, and again from the running Blender later that day (15 add-ons). Prices from the stores on 2026-12-13; check before buying (Superhive runs 25% sales a few times a year [C]).

## Installed
| Add-on | Version | On? | Use in our pipeline | Evidence |
|---|---|---|---|---|
| Auto-Rig Pro (full) | 3.79.25 (extension) | yes | Rigging from reference bones; **Remap** retargeting; **Game Engine export** (FBX/glTF for Unity/Unreal with humanoid naming). The full tier is the one with export and Remap ($50; Lite $25 has neither). Supports Blender 2.93-5.3. | [V Superhive] [T Joe/Shard rigs were made by script, not ARP; ARP export untested] |
| Quad Remesher | 1.4.3 (legacy add-on, commercial licence) | yes | One-click quad retopology for deforming parts; guide with curves/density. Broke shading where shells overlap; lost to Decimate on rigid parts. | [T orb] |
| Tripo Bridge | 1.1.0 | yes | Imports from Tripo Studio. Fallback only now. | [T] |
| MCP (Blender Lab) | 1.0.3 (extension) | yes | Lets Claude drive the open Blender. | [T] |
| ND (HugeMenace) | 2.2.1 (extension) | yes (on since 2026-12-13) | Non-destructive hard-surface modelling (bevels, booleans, panels). Useful for hand-made robot parts, greebles, weapons/props for a pack. Free. About half its tools are modal; booleans, weighted normals and triangulate work from a script with `'INVOKE_DEFAULT'` (addon-guide.md). | [V blender.org extensions] [T 2026-12-13] |
| Charge Open Movie Library | 1.0.0 | remote asset library | Hard-surface objects, materials, FX setups from Blender Studio's film, streamed from `cdn.extensions.blender.org` into the Asset Browser; the local folder holds only its manifest. Licence **CC0** (manifest), so kitbash freely. | [V manifest 2026-12-13] |
| Bradley Node Presets (Bradley_G) | 1.0.0 (remote asset library, Blender 5.3+) | yes | ~240 geometry-node groups and ~45 shader groups for motion graphics and VFX. **Free** on extensions.blender.org, licence **CC0**. See the section below. | [V manifest + asset index 2026-12-15] |
| Poly Haven Lite, ambientCG Lite, Cartesian Caramel's Everyday Nodes | 1.0.0 each (remote asset libraries, 5.3+) | yes | Poly Haven: 304 models/materials/HDRIs (16 GB). ambientCG: ~2,200 1K PBR materials, 436 HDRIs (17 GB). Cartesian Caramel: 17 GN utilities. All **CC0**. Details and fit: `kb/blender/asset-libraries.md`. | [V asset indexes 2026-12-15] |
| Fabric Simulation (3DRedbox) | 1.0.0 (legacy add-on) | **off** | GPU cloth (NeDO solver). **Windows + NVIDIA CUDA only: cannot run on this Mac.** | [V README, code] |
| Fluffy Maker | 1.0.3 (legacy add-on) | yes | Fur via Quick Fur + presets. Fur does not export to glTF. Renders only. | [T 2026-12-13] |
| Decal Beast Free (Bala) | 1.0.1 (extension) | yes | Decals as shader projections from an empty; need a bake before export. No decals bundled. | [V code] |
| Procedural Cartoon VFX (RUIDO VFX) | 1.0.0 (extension) | yes | 2D fire/smoke/explosion/rain/snow planes. glTF keeps only a flat emissive quad. Renders only. | [T 2026-12-13] |
| ANOMALY (Lark Lab) | 1.0.0 (extension) | yes | Volumetric phenomena, Cycles only. Renders only. | [V Superhive] |
| Signage Free (Bala) | 1.0.0 (extension) | yes | Shop signs; free edition cannot convert or export. | [V README] |
| Lazy Select, Floaty, B Home Screen | 1.1.1, 1.0.0, 1.0.9 (extensions) | yes | Interface helpers for the person (Alt+Q selection, floating editors, home screen). | [V] |
| Render Only Visible | 1.5.0 (extension) | off | F12 renders only what the viewport shows. | [V README] |

**How to drive each of these (scriptable or modal, recipes, glTF survival):** `kb/blender/addon-guide.md`.
Bundled and on: glTF 2.0 (5.3.43), FBX (5.15.0), BVH, SVG, UV Layout export, Pose Library, Cycles. Bundled but **off**: Rigify, **Node Wrangler** (turn it on: fast texture/material node setup for PBR work), Hydra Storm, VR preview.

## Bradley Node Presets (checked 2026-12-15)
Will installed it on 2026-12-15 ("purchased"; the library itself is free, the author sells project files and takes tips on Ko-fi). Read from its manifest in `~/Library/Application Support/Blender/5.3/extensions/blender_org/bradley_nodes_presets/`, the store page, the CDN asset index (`cdn.extensions.blender.org/asset-libraries/bradley-nodes-presets/_v1/`) and its GitHub repo (Gerstmann-Bradley/Bradley-Node-Presets). Nothing tested on a character yet.

**What it is** [V]: a remote asset library (like Charge): the local folder holds only the manifest, and assets stream into the Asset Browser on demand. One `.blend` per Blender version (5.2 and 5.3, about 7 MB each); 288 assets for 5.3: about 240 geometry-node groups (`G_` prefix), about 45 shader node groups (`S_`), one tool group and a `World BG` object. Catalogs: Falloff, Modifier Deformer, Simulations (incl. XPBD), Curves, Distribution, Randomize, Rotation, Volume Grid, Primitive, Index/Math/Attribute utilities; shader side: Falloff, Coordinate, Shader Utility. Author's focus: motion graphics and VFX, C4D-style falloffs. Presets are maintained per Blender version; the old version goes to bug-fix only when the next Blender reaches beta.

**Blender 5.3** [V]: `blender_version_min = "5.3.0"`, and the store lists 5.3 and newer. It is a pure data library (no Python, no permissions), so there is nothing to break on 5.3 except node-tree compatibility, which the author maintains per version.

**Licence** [V]: **CC0 1.0** (manifest and every asset's metadata). We can bake its effects into models we sell, with no attribution and no share-alike. Still credit it in our own notes. Assets in asset libraries are not reviewed by Blender [V store caution]; it is node data only, so the risk is low [I].

**Fit for our pipeline**
- **Web tutors (glTF, under 1 MB)**: glTF exports only what the Principled BSDF/emission path can express, so the `S_` shader groups (Cartoon, Emissive Alpha BSDF, Gradient Wipe, Star, Venetian Blinds, Parallax Occlusion) do **not** survive export as nodes [I, matches the decal/VFX rows above]. To use one, bake it to the base-colour or emissive texture first; that costs no bytes if it goes into the existing texture. Glow stays as it is: an emissive texture plus app bloom (`kb/export/web-and-app.md`). Low value for tutors today [I].
- **Geometry nodes on a model**: apply the modifier (or let the glTF exporter apply it) before export; anything time-based (Inertial Deformer, simulations, `Time Info`) exports only as its frame-1 result [I]. Candidates worth a try: `G_Edge Damage` (worn edges on robot plating, then bake), `G_Solidified Outline` (inverted-hull toon outline; it adds a full mesh copy, so check the size budget), `G_Planar Remesh`/`G_Voxel Remesh` (proxy meshes, cf. Shard2's weighting proxy), `G_Mirror Modifier`, `G_Surface Curvature` (curvature attribute to drive an edge-wear or AO bake) [I].
- **Jiggle**: `G_Inertial Deformer` (C4D Jiggle-style) moves vertices, not bones, so it cannot reach the GLB as a skinned clip [I]. Wiggle Bones (tested above) is still the route if soft parts ever come back.
- **Sellable models and store pages** (best fit) [I]: turntables and promo renders with `G_Exploded View`, `G_Camera Wiggler`, `G_Text Mesh`, `World BG`, falloff-driven reveal and dissolve effects, `S_Gradient Wipe`; procedural greebles/panels on hand-made props (with ND), applied and baked before export. CC0 makes this clean for commercial packs.
- **Scripting** [I]: assets are node groups, so Claude can append one with `bpy.data.libraries.load(<cached .blend>, link=False)` and add it as a Geometry Nodes modifier or a shader group node. Remote-library downloads are cached in `~/Library/Caches/Blender/remote-assets/<hash>/` [V 2026-12-15]. No operators to call.

**How to use it, demo file, tutorial index, and how his shield VFX is built:** `kb/blender/bradley-node-presets.md`.

**Verdict**: keep installed. No pipeline change for tutors now. First test when we next do a sellable model or store renders: `G_Edge Damage` baked into a robot's base colour, and an `Exploded View` turntable.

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
- **Send to Unreal** (Epic, MIT) if Unreal is a target [C]; dormant since 2023, see the awesome-blender check below.
- **TexTools** (texel density, bake helpers) as a free alternative to Zen UV [C].
- **LODGen** (needs 4.5+) or **LODify** (4.2+) for LOD chains [C]; or our own Decimate script.
- **Rokoko Studio Live** (LGPL): retargets between armatures, streams mocap, handles 52 face shapes [C].

## Skip for now
- **RetopoFlow 4** ($59.99): manual retopo; Quad Remesher covers us, and the store lists Blender 4.2-5.2, not yet 5.3 [V].
- **Hard Ops / BoxCutter** ($19 each, $38 bundle) [C]: ND (installed, free) covers hard-surface needs for now.
- **Better FBX** ($25) [C]: ARP's Game Engine export already writes engine-clean FBX.
- **Bake Wrangler** ($40 commercial) [C]: node-based and powerful, more setup than SimpleBake.
History: on 2026-12-12 SimpleBake, Hard Ops and Faceit were on hold; Will said on 2026-12-13 he plans to buy a few more.

## Checked from awesome-blender (2026-12-14)
Will asked about entries on github.com/agmmnn/awesome-blender. Many entries there are years old; dates below come from the GitHub API and extensions.blender.org on 2026-12-14. "4.2+" on extensions.blender.org means no upper limit is declared; none of these has been load-tested on 5.3 yet.

| Add-on | State | Licence | Fit for us | Verdict |
|---|---|---|---|---|
| **Wiggle 2** (shteeve3d, the list's "Wiggle Bones") | Original repo last pushed 2024-04, 66 open issues. Live forks on extensions.blender.org: **Wiggle 2 "RTX Edition"** (Chamiseul, v2.4.2, 4.2+, fixes 5.x API, ~12k downloads, 5.0/5) and **Wiggle Bones** (Hans_Xwh, v1.1.2, 4.5+, rewrite for 5.0+). | GPL-3 | Spring/jiggle on bone chains, then **Bake Wiggle** writes plain keyframes (new action or overwrite, preroll, loop option). The GLB stays plain animation. Targets: Shard2's 6-bone tail and 2-bone ears; Joe/Alto have no soft parts. **Orb2 has no bones for it**: its helmet is rigid on `head` and the rockets ride `chest` (character.toml [rig]). | **Tested on Shard2 2026-12-14** (kb/tests/2026-12-14_wiggle_shard): the Chamiseul fork is unstable headless on 5.3 [T]; **Hans_Xwh Wiggle Bones 1.1.2 works** [T] (tail stiff 300, ears 1500, gravity 0). Costs +46 KB (mesh ratio 0.70 -> 0.63 to stay at 0.98 MB) and has no floor collision (skip sit/curl clips). Will decided 2026-12-14 it is not worth it for tutors (no bake, no app spring); revisit for game packs only. |
| Jiggle Physics (naelstrof) | Fork of Wiggle 2 (Verlet), pushed 2026-08, v4.5.3, 4.2+. | GPL-3 | Same job; sphere colliders, squash/stretch, bake. | Alternative if Wiggle 2 forks misbehave on 5.3. [V] |
| **UV-Packer** (3d-io) | Now "UnwrellaConnect" extension v1.1.1 (2026-07, 4.2+, MIT) that **calls the separate Packer-IO app** (free, Win/Mac). | MIT + free app | Packing only. Blender's own Pack Islands (Exact shape, concave, rotation) already covers our single-atlas tutors; Meshy UVs are already packed. | **Skip** for web tutors. Revisit with Zen UV for game packs; Zen UV ($39) packs too. [V] |
| **Mesh Utils** (rpopovici) | Last pushed **2020-06**, README targets 2.8x, legacy add-on format. | GPL-3 | Select overlapping geometry (KD/BVH tree), interior faces (AO bake), select by trait. | **Skip**: dead. Built our own instead: `scripts/mesh_overlap.py` (BVHTree.overlap + ray test), in check_character since 2026-12-14. [T] |
| **Blender to Unity FBX Exporter** (EdyJ) | Pushed 2026-04, ~1.3k stars. | MIT | Fixes Unity axis/scale on FBX export. | **Later**, game packs only; ARP's Game Engine export already does Unity. (The list's link actually goes to jayanam/**batex**, a batch FBX exporter, last pushed 2024-08; skip.) [V] |
| **Send to Unreal / UE to Rigify** (Epic) | Epic's releases stopped 2023-11 (tested to Blender 3.6). Community fork JoshQuake/BlenderTools is **archived** (2024). A 2.4.6 extension sits in the extensions.blender.org review queue. | MIT | Unreal round-trip. | **Skip** until an Unreal pack is real; ARP's export covers UE too. Supersedes the "Send to Unreal" line above. [V] |

Size note for baked wiggle: each extra animated bone adds roughly frames x 16-28 bytes per clip before key reduction [I]; tutors are already at ~0.96-0.98 MB, so bake only the bones that move and drop flat keys (glTF exporter animation optimisation). Zero-byte alternative: a small spring on those bones in the app (the "app additive layers" idea in kb/rigging/clip-templates.md).

## AI-friendly candidates (researched 2026-12-13)
"AI-friendly" means Claude can drive the add-on from a script and check the result, with no mouse. Concretely: documented operators that `execute` (or have a Python API), a way to tell when a long job is done, plain output (mesh, weights, images, actions) that survives glTF, and support for Blender 5.3 on macOS. Store pages read 2026-12-13; nothing here is tested yet. extensions.blender.org refuses page fetches (403), but its JSON API works (see "Free extensions" below).

| Add-on | Gap it fills | Script API? | Blender / Mac | Price | Verdict |
|---|---|---|---|---|---|
| **Voxel Heat Diffuse Skinning** (Mesh Online) | Weights on messy, non-watertight AI meshes (Shard2's ruff failure) | **Yes, documented**: `bpy.ops.wm.voxel_heat_diffuse_adaptive()`, `wm.iterative_bone_heat()`, `wm.auto_fusion()`, `wm.afu_populate_mask_bones(preset_type="ARP"|"Rigify")`; poll `scene.voxel_job_finished` / `boneheat_job_finished` / `fusion_job_finished`; settings such as `scene.voxel_resolution`. Calls a bundled C++ tool. Influence bones default 8 (set 4 for games). | 3.6-5.3, macOS 10.15+; needs 8 GB RAM | $30 indie | **Best fit. Buy first for bending bodies.** [V store page] |
| RigMend | One-click humanoid rig for AI meshes (Meshy, Tripo), GLB export presets | Not stated (UI; "Rig Each Selected" batch) | 4.2-5.2 (tested 5.0, 5.2.2) | $24 | Check its operators after buying; humanoids only. [V] |
| WeightMend | Auto weights that tolerate non-manifold meshes; max influences (default 4) | Not stated (N-panel, Ctrl+P menu entry, so probably an operator [I]) | 4.2-5.0 listed; **5.3 not listed** | $15 | Wait for 5.3 support. [V] |
| WeightFix (Meshwright) | Finds and fixes weight faults: over 4 bones, not normalised, empty groups | Not stated (UI buttons) | 4.2-5.3 | $14.99 | Cheap QA step; we can also script these checks ourselves. [V] |
| Atlas Bake | High-to-low bake, ORM packing ("glTF/Unreal use ORM") | Bakes in a headless subprocess, but **no public API** stated | 4.2-5.2, macOS (Metal) | $9 | Good UI tool; for Claude, Blender's own `bpy.ops.object.bake` is more direct. [V] |
| Bake Manager | Queue of bake jobs, engine naming, JSON recipes | Not stated | 4.2-5.2, pure Python | $10 | Same verdict as Atlas Bake. [V] |
| UVPackmaster 4 | Best packing | Embedded Python engine for custom packing logic; no bpy names stated | 2.93-5.3; GPU via CUDA/Vulkan, Mac path not stated | $55 | Only if Blender's Pack Islands falls short. [V] |
| SimpleBake (buy-next #1) | Baking | **Probably**: a community script calls `bpy.ops.simplebake.bake_operation_pbrs2a_background()` after setting `SB.bgbake = 'bg'` (about 3 years old, so verify on the current version) | 5.0+ | $20 | Confirm the operator names after buying. [C gist] |
| UltiBake | Baking, Substance/Marmoset-style | **Yes, documented**: `bpy.ops.api.run_ultibake()` (all Bake Sets) or `bake_set_index=0`; settings are stored per scene. It only *starts* a background bake, so poll for the result. | not checked | not checked | Its docs site is now 404; the API is known only from a search engine's copy dated 2025-04-03. [C] |

### Free extensions, read from their code (2026-12-13)
extensions.blender.org blocks page fetches, but its JSON API (`https://extensions.blender.org/api/v1/extensions/?blender_version=5.3.0&platform=macos-arm64`) lists 1,505 compatible extensions, each with an `archive_url` and an `archive_hash`. I downloaded the candidates, checked their hashes, and classified their operators from the source without importing it (`execute` = scriptable; `modal` = needs the mouse). All are free and GPL; none is installed or tested yet.

| Extension | Version | Ops (execute / modal) | What a script can do | For us |
|---|---|---|---|---|
| **Moveset Free** | 1.3.14 | 57 / 0 | 55 procedural animations for any **humanoid** rig. `gait.create` and `gait.anim_add` add them, `gait.bake` / `gait.bake_one` / `gait.bake_mirror` turn them into Actions, `gait.export_anim` writes a GLB. | **Installed and tested on Joe 2026-12-13** [T]: works from a script after `gait.map_guess` + `gait.map_use` (it mistakes our rigs for Rigify). Raw bakes were unusable on Joe (palms out, ankles together); usable only after a hand-set palm axis, `leg_gap`, and rebuilding clips on his own idle (2026-12-14). Then good: flex_muscles, dance_sway, idle; finger poses fail; no standard tutor clips. See `kb/tests/2026-12-13_moveset_joe/` and `addon-guide.md`. |
| **Bulletproof Retarget** | 1.3.5 | 11 / 0 | `bpr.use_selected`, `bpr.auto_map`, then `bpr.retarget` bakes the source action onto the target. Also `bpr.create_mixamo` and mappings saved to JSON. Mixamo, Rigify, P2M. | Fully scriptable retargeting; an alternative to ARP Remap. |
| Humanoid Remap Studio | 0.1.66 (up to 5.3.0) | 5 / 2 | `hrs.auto_guess`, `hrs.init_slots`, then `hrs.execute_retarget`. The mapping figure and the armature picker are modal. | Retargeting; scriptable except picking. |
| Retarget (KBS) | 6.0.1 | 145 / 22 | Large retargeting and Rigify/CloudRig toolkit. | Heavier; only if the two above fall short. |
| Game Asset Optimizer | 1.0.2 | 5 / 0 | `mesh.generate_lods`, `mesh.auto_decimate`, `mesh.batch_optimize`, `mesh.dual_uv_unwrap`, `mesh.smart_vertex_merge`. | LOD chains for game packs. |
| NK Combine & Bake | 1.0.0 | 1 / 0 | `nkbake.combine` joins meshes onto one shared UV map and one material with baked textures. | Single-atlas export for game packs. |
| PAWS: Bakery | 0.5.1 | 21 / 2 | Texture-set setup is scriptable, but **the bake buttons are modal**. | Use only for setup; bake with `object.bake`. |
| The Better Baker | 5.1.1 | 2 / 2 | Bake buttons are modal. | Not script-friendly. |
| Polygraph | 1.1.2 | 17 / 1 | Triangle and LOD budget stats; reads `bpy.app.background`. | Budget checks (we already have check_character.py). |
| UniV | 4.0.0 | 117 / 2 | Large UV toolset, mostly execute. | UV work for game packs. |
| EasyWeight, Mio3 Copy Weight, RootMaker, Bake Preflight, FlexForge | — | all execute | Weight-painting helpers, weight copy, root bone baking, bake mistake checks, muscle/helper bones with glTF export. | Small helpers, on demand. |

MCP bridges (blender-mcp, dcc-mcp-blender, BlenderMCP Pro and others) are not needed: the Blender Lab MCP already gives Claude full Python [T].

## Better than Moveset for extra clips (researched 2026-12-14)
Moveset failed on Joe because it **generates** motion from a human skeleton scaled by leg length, so a body with non-human proportions gets human stance and arm placement (kb/tests/2026-12-13_moveset_joe). A better source is clips made by hand or captured, transferred as **rotations relative to the rest pose** and then layered on the character's own idle (the `fix_clips.py` step). Our own clip templates (`run.py <name> clips`) stay the source of the seven standard clips; this list is for extras (gestures, dances, game-pack moves). Nothing here is tested yet.

| # | Option | What it gives | Why it should beat Moveset on Joe | Cost / licence | Verdict |
|---|---|---|---|---|---|
| 1 | **Quaternius Universal Animation Library 1 + 2**, retargeted with **ARP Remap** (installed) or **Bulletproof Retarget** (free, 11 execute ops, `bpr.auto_map` then `bpr.retarget`) | 120+ (UAL 1) and 130+ (UAL 2, Jan 2026) hand-made game animations on one humanoid rig; Mixamo-compatible | Real keyframed motion, not a generator; the retarget copies rotations, so Joe keeps his own widths. Then `fix_clips.py` keeps his idle stance where a clip has no footwork. | UAL 1 **CC0** [C OpenGameArt]; UAL 2 standard free; the `.blend` source is $14.99 [C itch.io]. CC0 matters: we can sell characters with these clips baked in. | **Try first.** Fully scriptable, $0-15. |
| 2 | **Tripo text-to-motion / preset retarget** (the `tripo` MCP is already connected) | 1-10 s clips from a text prompt (20 credits each); 100+ preset motions | Any gesture we can describe. Output is on Tripo's skeleton, so it still needs a retarget onto our rig (step 1's tools). | Pro plan credits; task records kept 7 days [C docs.comfy.org] | **Second**, for gestures UAL lacks. |
| 3 | **Meshy animation API** | Library animations (1-10 per call, about 3 credits each) and Text to Motion, retargeted onto a Meshy rig | Same as Tripo; Meshy rigs only standard bipeds. | Meshy credits (separate from Runware) [V docs.meshy.ai] | Only if Tripo's clips are weak. |
| 4 | **Cascadeur** (separate app, Apple Silicon) | Hand-keyed animation with AutoPosing (physics-aware posing, finger AutoPosing); video mocap | Best quality for hero gestures; posing respects any proportions because a person poses it. Not scriptable: it is for Will, not Claude. | Free tier is non-commercial and has **no FBX/glTF export**; Indie about $8/month annual (commercial under $100k/year), becomes perpetual after a year [C] | When a hero clip matters more than speed. |
| 5 | **HY-Motion 1.0** (Tencent, Dec 2025) via the **Motion Gen** add-on (Blender 4.2+) | Local text-to-motion, mapped onto SMPL-X, with a retarget step | Same idea as 2, offline. | Tencent Community licence (not open source), Qwen licence; Motion Gen warns 16 GB Macs crash [C] | **Skip** for now: heavy, licence unclear for selling. |

**Skip:** Moveset on any non-human body (tested). Mixamo for anything we sell until its terms are checked: Adobe allows use in projects but not redistributing the animations themselves [I]. Animator's Glove (finger puppeteering) only matters once a character has finger bones; Joe has none, which is also why peace_sign and heart_hands can never work on him.

Sources: quaternius.com/packs/universalanimationlibrary.html, quaternius.itch.io/universal-animation-library-2, opengameart.org/content/universal-animation-library, developers.tripo3d.com/en/models/animation, docs.meshy.ai/en/api/animation, cascadeur.com/plans, arxiv.org/abs/2512.23464, haseebahmed295.github.io/motion_gen.

## Rules for add-ons in this repo
- Scripts must not depend on a paid add-on silently: check `addon_utils.check(<module>)` and fail with a clear message.
- Record each new add-on here (name, version, date, what it is for) when Will installs it, then mark its claims [T] once used.
