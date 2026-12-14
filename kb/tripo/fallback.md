---
name: Tripo fallback
description: When to use Tripo instead of Meshy, and the settings that worked
---
# Tripo: no longer used

**Not part of the pipeline since 2026-12-14 (Will): Meshy 7.5 N1 only.** Kept for reference, in case Will picks Tripo again. The cases where it used to be the fallback:
- **Separate parts are needed**: Tripo's `generate_parts` (Tripo Studio MCP, server `tripo`, Pro plan credits) is the only generator here that returns named parts. Can't be combined with texture or quad. [T memory, CLAUDE.md]
- **Budget, flat-colour designs**: Tripo H3.5 on Runware (`tripo:v3.5@0`), 3 or 4 views, `forwardAxis -y`, `removeLighting true`, faceLimit ~15k, then flat charcoal + glow-mask materials (`characters/bakeoff/work/standardize.py --flat`): $0.50, 0.29 MB, best read at app size in round 1. [T bake-off D/F]
- **Local images**: Tripo accepts images uploaded with Runware `media_storage`; Meshy refuses them. [T bake-off]
- Reduction in Tripo's account: `tripo_remesh_model` (500 to 50k faces, untextured whole models) and `tripo_smart_low_poly_model` (bakes texture, needs part names); ask before spending credits. [skill slim-mesh]

Known facts [T]: Tripo v3.1 raw GLBs face +X (rotate -90 deg about Z via `matrix_world`); `quad=true` forces FBX and a 500 to 10k face limit; H3.5 faces front with `forwardAxis -y`; a mirrored 4th view adds nothing; smartLowPoly left holes and a blurry back.


## Archived from the skills (removed 2026-12-14)

From `new-character` (stage 4):

Use Tripo when the person asks, for a cheap draft, or for a rigid robot that needs separate parts (`generate_parts`, which Meshy doesn't do). Tripo goes through the Tripo Studio MCP (server `tripo`, the Studio plan's credits), not through Runware. Before the first call of a session, read the `tripo` tool schemas (ToolSearch `+tripo`) and build the request from them.
- `tripo_multiview_to_model` takes the views in named slots `front`, `left`, `back`, `right` (front plus at least one other). Each view must be uploaded: `tripo_create_image_upload_grant` (PNG, JPEG or WebP, up to 20 MiB), PUT the file to its `upload_url` with the returned headers, and pass the grant's `object_key`.
- Each submission takes its own `idempotency_key`; reusing one returns the first task. Recover an unknown outcome with `tripo_get_model_task_by_idempotency_key`; never submit a replacement. Poll `tripo_get_model_task`. The tools state no costs and spend credits on every submission.
- As of Dec 2026: `family`, `model_version` and `texture` are required; always set `face_limit` (HD v3.1 defaults to 1,000,000). HD v3.5 is triangles only. `generate_parts` needs `texture: false` and works with triangles; with quads one test failed. Export with `tripo_export_model` then `tripo_get_model_export`; a quad model must go out as FBX to keep its quads.
- Starting points: rigid robots, triangles, face limit about 15,000, texture and PBR on; bending characters, quads, 8,000 to 10,000.
- Credits (confirmed in Tripo Studio's Usage History, 2026-12-12, HD v3.1): multiview to model 15, generate parts 30, quads 5; exports free; failed tasks refunded. Texture 10 (2K) and PBR 5 are estimates. Ask for the cost OK in credits, and check the real charge after the first variant.
- The bake-off budget recipe: Tripo H3.5 on Runware (`tripo:v3.5@0`), 3 to 4 views, `forwardAxis -y`, `removeLighting`, face limit about 15,000, then flat materials (`standardize.py --flat`). It bills the Runware balance, not the Studio credits, so only when the person picks it.

From `slim-mesh` (stage 6):

- **Tripo can also reduce a model, for credits.** Blender is the default here because it is free and keeps part names. The Tripo Studio MCP (server `tripo`) has two tools; read their schemas first, and ask the person before spending credits:
  - `tripo_remesh_model`: 500 to 50,000 faces, triangles or quads, only for a whole model with no texture, parts or rig (estimate: 5 credits for triangles, 10 for quads).
  - `tripo_smart_low_poly_model`: triangles 500 to 20,000 or quads 500 to 10,000, can bake the texture (`do_bake`), and needs `part_names` from `tripo_get_model_asset` (estimate: 30 credits).
  - Both work on a model in the Tripo account, not on a local file. Export the result, save it in `work/`, and run the same check on it.
