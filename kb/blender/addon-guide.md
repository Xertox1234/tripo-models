---
name: Driving the installed Blender add-ons
description: For each installed add-on, whether Claude can drive it from a script, the recipe, what survives glTF export, and whether it belongs in the character pipeline
---
# Driving the installed add-ons

The inventory and buying advice are in `kb/blender/addons.md`. This note says **what to do** with each add-on: whether a script can drive it, the steps, what survives a glTF export (the tutor's format), and whether it belongs in the character pipeline. Researched 2026-12-13 on Blender 5.3.0: operators and panels read from the running Blender, the add-ons' own code and READMEs, store pages, and a glTF export test of each one that a script can drive. Tests and results: `kb/tests/2026-12-13_addons_gltf/`.

**Gaps left:** there is no store page to be found for Floaty or Procedural Cartoon VFX (RUIDO VFX's only listed product is an outline generator), so those notes come from the add-ons' code and bundled README. Lazy Select's store page lists Blender 4.1-4.5 and has one review reporting issues; the installed 1.1.1 is enabled on 5.3 but untested [C].

## Rules that hold for every add-on

- **glTF carries only plain data** [V glTF exporter, T 2026-12-13]. Meshes, armatures, actions, shape keys, and a Principled BSDF with image textures and emission export. Procedural shaders, shader node groups, geometry-node hair curves and volumes do not. An add-on whose result is a shader or a curves/volume object must be **baked to a mesh and image textures** before it can reach the tutor.
- **Read how each operator runs before calling it.** In its class, look for `execute`, `invoke` and `modal` (a base class may supply them):
  - **`execute`**: call it with `EXEC_DEFAULT` (the default).
  - **`invoke` and no `modal`**: call it with `'INVOKE_DEFAULT'`. It reads the keyboard modifiers of a fake event and finishes at once. ND's `wn`, `triangulate`, `decimate`, `weld`, `clean_utils` and its booleans work this way [T 2026-12-13]. Some `execute` methods depend on values only `invoke` sets: `nd.bool_vanilla` with `EXEC_DEFAULT` raised AttributeError `protect_reference_obj` [T].
  - **`modal`**: it waits for the mouse. With `EXEC_DEFAULT` it returns `PASS_THROUGH` or `CANCELLED` and changes nothing, and with `INVOKE_DEFAULT` it takes over the person's viewport, so **don't call it**. Drive the plain Blender data it would create, or ask the person to click it.
  - A `FINISHED` or `PASS_THROUGH` result proves nothing, so always check the scene afterwards.
- **Test in a temporary scene, not the person's work.** In the open Blender: make a scene, switch `window.scene` to it, run under `bpy.context.temp_override(window=, area=, region=, scene=, view_layer=)`, export with `use_active_scene=True`, then switch back and remove every datablock created (compare name sets before and after). Headless `Blender -b` without `--factory-startup` loads legacy add-ons but **not extensions** when it cannot write `extensions/.cache` (it can't in the Bash sandbox) [T].
- **Scripts must not depend on a paid add-on silently** (see addons.md): check `addon_utils.check(module)`.

## Quick verdicts

| Add-on | Script can drive it? | Survives glTF? | For the character pipeline? |
|---|---|---|---|
| Auto-Rig Pro | Yes (operators) | Yes (armature, actions) | Yes, stage 7 for bending bodies. See `rigging/rig-and-clips.md`. |
| Moveset Free | Yes, all execute (after a manual bone map and palm axis) [T] | Yes (baked Actions) [T] | Extra clips for human-proportioned tutors; a stylised body needs the stance fixes (step 6). Not the standard seven. |
| Quad Remesher | Yes | Yes (mesh) | Yes, stage 6 for deforming parts. Quirk: output unparented, copy `matrix_world`. |
| Tripo Bridge | Partly (WebSocket from Tripo Studio) | n/a | Fallback import only. |
| ND | **Partly**: 23 execute, 10 invoke-only (scriptable), 28 modal [T] | Modifiers apply on export; hide or delete cutters | Props and hard-surface parts. |
| Fabric Simulation | n/a | Cache modifier, would need baking | **Cannot run on this Mac** (Windows + NVIDIA CUDA only). |
| Fluffy Maker | Yes (wraps `object.quick_fur`) | **No**: fur curves export as an empty node [T] | Renders and marketing stills only. |
| Decal Beast Free | Placement is modal | **No**: the decal is a shader projection [I from code] | Only after a manual bake; ships no decals. |
| Procedural Cartoon VFX | Yes (`cartoon_vfx.add`) | **Plane + flat emissive colour only** [T] | Renders only. |
| Signage Free | Placement is modal | No export in the free edition [V README] | No. |
| ANOMALY | Needs a phenomenon id | No (volume) | No; Cycles renders. |
| Lazy Select, Floaty, B Home Screen, Render Only Visible | UI helpers | n/a | No; they are for the person at the keyboard. |

## Character tools

### Moveset Free 1.3.14 (installed 2026-12-13, `bl_ext.user_default.moveset`)
Procedural animation library for humanoid rigs. Every button is an execute operator. Tested on Joe [T] (`kb/tests/2026-12-13_moveset_joe/`):
1. Select the armature, make it active, then call `bpy.ops.gait.map_guess()`. **Don't skip this:** its auto-detect calls our `upper_arm.L` / `thigh.L` rigs "rigify" and would use the wrong map.
2. **Palm axis, rigs with no finger bones:** the automatic guess comes from the rest pose and is wrong on Joe (`-x`/`x`, arms twisted ~75°, palms facing out). Set `gait_map.palm_auto = False` and `palm_L`/`palm_R` by hand, and check each candidate against the character's own idle (on Joe `-z` on both hands, within 1°). Then `bpy.ops.gait.map_use(on=True)`.
3. `bpy.ops.gait.create()`.
4. **Stance width:** Moveset builds a human skeleton scaled by leg length and places the ankles at its human stance `width`; it drops any rig measurement outside human ranges (Joe's hips measure 0.58 against 0.09, so all were dropped) and his ankles met. Widen with the character's `build.leg_gap` (in `arm["gait_char"]` via `get_char`/`put_char`): `half_ankle_gap / Retarget(arm).scale - walk.width`. Passing the raw measurements in changed nothing visible.
5. `bpy.ops.gait.anim_add(item="act|fist_pump")` (or `pack|emotes`, `pack|dance`…), then set `scene.gait.mode` to the action (or `idle` / `walk`) and `bpy.ops.gait.bake_one()`; the Action is named after it (`idle_normal`, `walk_normal`, `fist_pump`).
6. **Still not his stance** after 2 and 4 (feet turned ~21°, hips swinging, arms hanging into a wide body): rebuild the baked clips on the character's own idle. Clips with no footwork take his idle's legs and hips; walk and dances keep the leg motion as an offset from his stance; arm motion goes on top of his own idle arms (`joe_idle0 @ mv_idle0⁻¹ @ mv(t)` per bone, in `matrix_basis`). Script: `kb/tests/2026-12-13_moveset_joe/fix_clips.py`.
7. `bpy.ops.gait.export_anim(filepath=..., fmt="GLB")` exports the rig, its meshes and every Action on it. Then run `optimize.sh` as usual.

Headless works: `addon_utils.enable("bl_ext.user_default.moveset", default_set=False)` first (in `-b` the extension's operators are not registered otherwise).

It does not make the seven standard clips (no wave, nod, think, point). It assumes human proportions, so on a stylised body expect step 6. Pick emotes that don't need finger bones (peace_sign and heart_hands fail on Joe even after the fixes; fist_pump stays weak).

### Auto-Rig Pro, Quad Remesher, Tripo Bridge
Covered where they are used: `rigging/rig-and-clips.md` (ARP, Remap retargeting), `blender/cleanup.md` (Quad Remesher vs Decimate), `tripo/fallback.md`. The project `CLAUDE.md` names all three.

### ND 2.2.1 (HugeMenace, free)
- **What:** non-destructive hard-surface modelling: booleans with "utility" cutter objects, object/edge/vertex bevels, panels, solidify, screw, arrays, mirror, weighted normals, triangulate, decimate, weld, UV seams, ID materials, LOD suffixes, a silhouette view. Sidebar tab **HugeMenace**, 124 operators [T].
- **Scripting** (classified from ND's source, then tested on 2026-12-13):
  - **23 operators have `execute`:** `set_lod_suffix` (renames to `_high` by default), `name_sync`, `create_id_material`, `bulk_create_id_materials`, `apply_modifiers`, `make_manifold`, `set_origin`, the view toggles, `bool_vanilla` and `bool_slice`.
  - **10 are invoke-only** and work with `'INVOKE_DEFAULT'` [T]. `wn`, `triangulate`, `decimate` and `weld` each added one modifier, named "Weighted Normal — ND WN", "Triangulate — ND", "Decimate — ND SD" and "Weld — ND SW".
  - **28 inherit a modal base:** `bevel`, `solidify`, `mirror`, `screw`, `array_cubed`, `panel`, `seams`, `smooth`, `hydrate` and others. Don't call them; add the plain modifier instead with `obj.modifiers.new(type='BEVEL' | 'SOLIDIFY' | 'MIRROR' ...)`. With `EXEC_DEFAULT`, `nd.bevel` returned `PASS_THROUGH` and added nothing [T].
- **Boolean recipe** [T 2026-12-13]: make the **target** the active object, select the **cutter** too, then call `bpy.ops.nd.bool_vanilla('INVOKE_DEFAULT')`.
  - The target gets a BOOLEAN modifier "Difference — ND Bool". The cutter becomes a wireframe child of the target with `hide_render=True`.
  - With the cutter active instead, it reported FINISHED and changed nothing.
  - `EXEC_DEFAULT` raises an AttributeError.
- **Use:** robot parts, props and accessories made by hand (a tutor's tablet or badge). Finish with Triangulate and Weighted Normals, then apply the stack or export with Apply Modifiers, and run the usual check.
- **Cutters at export:** they stay mesh objects, so export with `use_renderable=True` (they are render-hidden) or delete them first [I: the exporter's renderable filter is not tested here]. `nd.clean_utils` removes *unused* utility objects. Hydrate, per its description, "converts a boolean reference object into solidified geometry"; it is not a way to finish booleans.
- **Docs:** https://docs.nd.hugemenace.co/ is a Docsify site. The page renders with JavaScript, but every page is a plain Markdown file: fetch `https://docs.nd.hugemenace.co/<path>.md`, with the paths listed in `_sidebar.md` [V 2026-12-13]. Confirmed there:
  - **Booleans:** "the order of selection matters": select the utility/reference first, **then** the object to be affected (it is active).
  - **Hydrate:** duplicates a utility object back to a visible, shaded object.
  - **Triangulate:** preserves custom normals by default.
  - **Weighted Normals:** adds the modifier with Keep Sharp.
  - **Clean Utils:** removes unused utility objects and invalid boolean modifiers scene-wide.
  - **Low / High LOD:** renames the object and its data with `_low` / `_high`.
- **Apply Modifiers (`nd.apply_modifiers`)** has three modes (REGULAR, SOFT, HARD), chosen only from the keys held down in `invoke`; `apply_mode` is not a property [V code]. A scripted `'INVOKE_DEFAULT'` call is therefore always REGULAR, which **skips bevels** with more than one segment or with harden normals. To apply everything from a script, use Blender's own `object.modifier_apply` per modifier.

### Fabric Simulation 1.0.0 (3DRedbox, free): cannot run here
- **Requirements:** Windows 10/11, an NVIDIA RTX GPU, CUDA 12.6+. The engine is a private Python with PyTorch, Triton and NVIDIA Warp (about 4 GB). `config.py` raises "NeDO requires a CUDA GPU" otherwise [V README and code]. Installed on the Mac but left disabled.
- **Workflow, for a Windows machine** [V README, V tutorial video https://www.youtube.com/watch?v=yJmOP-DjGSM read 2026-12-13]:
  1. Garment on an animated character: click the garment, **Set Garment**; click the character, **Set Character**; pick Silk / Cotton / Denim; **Simulate**. It reads the scene's frame range and adds a "NeDO Cloth" cache modifier; then Play. Mesh, UVs and materials are kept. The demo was "Done in 0.4 min" for 388 frames.
  2. Live fabric: **Set Fabric** on a plane, optional **Set Collider** (empty means the floor at z=0), **Drop Fabric**, then drag with the mouse; Shift on release pins. Pause / Drop Again / Release Pins / Stop.
  3. Settings seen in the video's panel. The **Fabric** card (live drop) shows Size 1.00 m, Resolution 45 x 45 before a fabric is set, then 100 x 100 in the drop demo, Drop Height 1.00 m and Speed 50 %. The **Garment** card shows only the fabric type (Cotton picked) and Quality 5. Quality is solver iterations: raise it when fast moves pass through the body [V README].
- **For tutors:** a cache modifier does not export. Cloth would have to be baked to shape keys or bones. Not needed for current characters.

### Fluffy Maker 1.0.3 (Blender Procedural)
- **What:** fur. It runs Blender's own `object.quick_fur` (hair curves plus geometry-node modifiers), then adds its "Color" node group from `assets/GN_FUZZY.blend` and five texture presets (bunny, clumpy, fuzzy, sheep, zebra) [V code]. Operators are `sna.add_fur_*`, `sna.remove_fur_*`, `sna.preset_apply_*`. The hashed suffixes may change between versions, so look them up with `dir(bpy.ops.sna)`.
- **Scripting:** `bpy.ops.object.quick_fur(density='LOW', radius=0.01, apply_hair_guides=True, use_noise=True, use_frizz=True)` on the selected mesh works headless [T].
- **glTF:** the fur is a CURVES object and exports as an **empty node with no geometry**; only the body mesh arrives (70 KB test GLB, one mesh) [T 2026-12-13]. Fur for the web would need hair cards or a baked fur texture, which this add-on does not make.
- **Store:** $8 on Superhive (https://superhivemarket.com/products/fluffy-maker); 80.lv says it takes the fur colour from the object's texture. Blender Market ratings average 4 of 5 from 8 ratings. Reviewers call it heavy, ask how to control hair length, and report that Make/Remove Fluffy misbehave **on several meshes at once**, so run it one mesh at a time [C].
- **Use:** Cycles renders of a fluffy character for a store page or brief, not the tutor.

### Decal Beast Free 1.0.1 (Bala)
- **What:** stickers and logos on any mesh. You point it at a folder of your own images (the free edition ships none), pick one, then **Add Decal** places an empty by mouse (a click on the surface, the mouse moves to rotate, the wheel scales, a second click finishes). The decal is a **shader node group** added to the target's material whose Texture Coordinate node uses that empty as its object [V code `normal_graffiti.py`].
- **Scripting:** `gallery.load_previews` and `gallery.refresh_gallery` run from a script [T]. Placement (`object.drag_add_empty`) is modal: it ray-casts from the mouse.
  - Calling its internal `normal_graffiti.sync_preview_for_empty(context, empty, filename)` by hand added no node group; only an RGB node appeared in the material.
  - That attempt is **inconclusive**: the view layer was not updated after the empty was placed, and the add-on may track decals only through the modal path [T 2026-12-13].
  - Until it is retested, treat placement as a by-hand step.
- **glTF:** a node-group projection cannot be represented in glTF, so the decal will not export [I, high confidence]. Baking is a full-edition feature ("Upgrade to Beast"), so with the free edition use Blender's own bake: bake Base Color to the character's existing UVs, then rewire the material to the baked image.
- **Store** [C search summaries of the store pages, 2026-12-13]: the free edition is $0. **Decal Beast V2** ($39 on Superhive, $19+ on Gumroad) adds one-click baking, text decals, wear and animation. The listing gives Blender 4.1-5.0, and the free edition runs here on 5.3.
- **Use:** a badge or logo on a tutor, only when followed by that bake. Usually simpler: paint the logo into the texture or ask Nano Banana for it in the concept.

## Render and scene tools (not for the tutor)

### Procedural Cartoon VFX 1.0.0 (RUIDO VFX)
- **What:** 2D flat fire, smoke, explosions, rain and snow, each as one plane with a procedural, animated shader. 52 presets, Eevee and Cycles; shows only in Material Preview or Rendered [V README].
- **Scripting:** `bpy.ops.cartoon_vfx.add(kind='FIRE')` works with a 3D-view context [T]; `cartoon_vfx.set_kind`, `step` (presets), `face` (face camera), `fit` (fit to camera), `restart`, `remove`.
- **glTF:** exports as a plain quad with a flat emissive "Cartoon Fire" material; the noise, shape and animation are lost [T 2026-12-13]. For the web, render it to a sprite sheet instead.
- **Use:** stylised effects in a promo render or a turntable.

### ANOMALY 1.0.0 (Lark Lab)
- **What:** volumetric "phenomena" (black holes, plasma, attractors) built with geometry nodes, Cycles only.
- **Store** (Superhive product "ANOMALY: Volumetric Light Phenomena for Blender"; the installed manifest calls it "Volumetric Phenomena Library") [V]: Lite is free with 3 phenomena, the full edition is $13.90 list with 48, and it was tested on Blender 5.0 to 5.2.
- **Installed edition:** the installed folder has 4 phenomenon families (`dark_energy_void`, `exotic_structures`, `quantum_exotic_matter`, `wave_field_dynamics`). Which edition that is was not checked [I].
- **Workflow:** Prepare Scene (Cycles, near-black world, AgX), browse and add a phenomenon at the 3D cursor, Preview Light (Rendered view), tune, optionally **Bake to OpenVDB** [V store page and operator descriptions]. `anomaly.create` needs a phenomenon id; called with no id it fails "Unknown phenomenon" [T].
- **Use:** backgrounds for marketing renders. Nothing exports to glTF.

### Signage Free 1.0.0 (Bala)
- Shop signs (neon, light box, plate), with your text and font, a Night/Day slider and wear. Needs Blender 5.2+.
- **Add Sign** places the sign by mouse. From a script, `sign_generator.add_sign` needs `type_id` set to one of the free types `neon`, `light_box` or `plate_sign` (`free_config.FREE_TYPES`). With no type it is cancelled with "This is in the full version of Signage" [T, code].
- Convert to Mesh and Export are full-edition only ($29 list) [V README, operator descriptions], so free signs cannot leave Blender except as renders.

## Interface helpers (for the person, not for scripts)

- **Lazy Select 1.1.1:** in Edit Mode, **Alt+Q** selects whatever is under the mouse (vertex, edge or face) without switching modes; bookmarks save a selection, and parallel-loop selection is included [V keymap in code].
- **Floaty 1.0.0:** detaches any editor into its own window and docks it back; saves workspace snapshots. Sidebar tab Floaty.
- **B Home Screen 1.0.9:** a start-up home screen with recent projects and templates. It fetches Blender release information from the network.
- **Render Only Visible 1.5.0 (off):** makes F12 render only what the viewport shows, restoring the Outliner afterwards. Manual at `docs/index.html` inside the add-on.

## Learning a new add-on (procedure)

0. **Before installing:** an extension on extensions.blender.org can be judged from its code. The web pages return 403 to fetches, but the JSON API (`/api/v1/extensions/?blender_version=5.3.0&platform=macos-arm64`) gives each extension's `archive_url` and `archive_hash`. Download the zip, check the sha256, unzip it into its own folder, and classify its operators without importing it: `python3 -I kb/tools_classify_ops.py <addon_dir> --list`. A Docsify docs site serves its pages as `.md` files.
1. **Inventory:** list its operators and panels from the running Blender (operator `__module__` starts with the add-on's module, such as `bl_ext.superhivemarket_com.<id>`). Read `bl_description`, the manifest and any README.
2. **Code:** classify each operator as execute, invoke-only or modal (the rule at the top of this note). Parse the source with `ast`, including base classes; for ND, 28 of 61 classes get their methods from a base class.
3. **Tutorial:** fetch the author's video with `yt-dlp` (installed 2026-12-13, with deno and ffmpeg): metadata, chapters and captions, then frames with `ffmpeg -vf fps=1` and a contact sheet; crop the add-on's panel to read exact values. With no captions, transcribe with `whisper-cli -ng -m /Volumes/U34Bolt/_shared/caches/whisper/ggml-large-v3-turbo.bin -f audio.wav -l en -otxt` after `ffmpeg -i video -vn -ar 16000 -ac 1 audio.wav`. In the Bash sandbox it crashes at model load unless `-ng` (CPU) is given, because Metal is blocked; on the CPU it ran at about 2x real time [T 2026-12-13]. On a music-only video Whisper invents words ("Let's go." for the whole Fabric Simulation demo) [T], so trust on-screen text over a transcript of music. Keep big files under `/Volumes/U34Bolt/tripo-models/tmp/`.
4. **Test in a temporary scene** (rules above), export a GLB and look inside it: which meshes, materials, images and animations arrived.
5. **Record it here** with evidence tags, and add the add-on to the table in `addons.md`.
