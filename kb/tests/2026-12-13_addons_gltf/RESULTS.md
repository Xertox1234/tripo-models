# Add-on test: what each installed add-on makes, and what survives glTF (2026-12-13)

Blender 5.3.0 on Will's Mac. Supports the [T] claims in `kb/blender/addon-guide.md`.

## How it was run
- **Headless:** `Blender -b -P test_addons_gltf.py -- <out>` (no `--factory-startup`), giving `result_headless.json`. Inside the Bash sandbox only the legacy add-ons loaded (Fluffy Maker, Tripo Bridge). Extensions did not load because Blender could not write `extensions/.cache`, so their tests fell through. A run outside the sandbox was declined.
- **Live:** the same checks ran in the open Blender through the Blender MCP, giving `result_live.json`. Each test used a temporary scene with `window.scene` switched to it, ran under `temp_override`, and exported with `use_active_scene=True`. Afterwards the original scene was restored and every datablock created was removed; the before/after name sets were empty.
- **Follow-up:** ND operator classes were parsed with `ast` and the invoke-only ones were called with `'INVOKE_DEFAULT'`. Those results are below; they ran in the live Blender and were not saved to a file.

## Results
| Add-on | Call | Result | In the GLB |
|---|---|---|---|
| Fluffy Maker (Quick Fur) | `object.quick_fur(density='LOW', ...)` | One CURVES object | 70 KB. The sphere mesh and an **empty "Curves" node**; no fur geometry. |
| Procedural Cartoon VFX | `cartoon_vfx.add(kind='FIRE')` | FINISHED. Mesh "Fire"; shader of noise, emission, transparent and mix nodes | 1.3 KB. One quad with material "Cartoon Fire" as flat emissive; no texture or animation. |
| ND | `nd.bevel/wn/triangulate('EXEC_DEFAULT')` | PASS_THROUGH, no modifiers | The plain cube. |
| ND | `nd.wn/triangulate/decimate/weld('INVOKE_DEFAULT')` | FINISHED, one modifier each ("— ND WN", "Triangulate — ND", "— ND SD", "— ND SW") | Not exported. |
| ND | `nd.bool_vanilla('INVOKE_DEFAULT')`, target active and cutter selected | BOOLEAN "Difference — ND Bool"; cutter wireframe, `hide_render`, parented to the target; 40 faces after evaluation | Not exported. |
| ND | the same with the **cutter** active | FINISHED, nothing changed | |
| ND | `nd.bool_vanilla('EXEC_DEFAULT')` | AttributeError `protect_reference_obj` (set only in invoke) | |
| ND | `nd.set_lod_suffix()` | Objects renamed `Cube_high`, `Cylinder_high` | |
| Signage Free | `sign_generator.add_sign('EXEC_DEFAULT')` with no `type_id` | CANCELLED "This is in the full version of Signage"; a free `type_id` (neon, light_box, plate_sign) is needed | Not tested again. |
| ANOMALY | `anomaly.create('EXEC_DEFAULT')` with no id | Error "Unknown phenomenon" | |
| Decal Beast Free | `gallery.load_previews` + `refresh_gallery`, then internal `sync_preview_for_empty` | Galleries loaded. Only an RGB node in the material, no decal group; **inconclusive** (view layer not updated, modal path bypassed) | The cube with material zz_Body, no image. |

## Not tested
- Decal Beast through its real modal placement, followed by a glTF export.
- Exporting ND cutters with `use_renderable=True`.
- Fabric Simulation (needs Windows + NVIDIA).
