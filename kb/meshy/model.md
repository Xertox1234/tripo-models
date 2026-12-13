---
name: Meshy 7.5, model facts
description: Runware fields, constraints, prices and response shape for meshy:meshy@7.5
---
# Meshy 7.5: model facts

Read 2026-12-13 from the live Runware schema and Runware's 8 Meshy 7.5 guides (https://runware.ai/docs/models/meshy-7-5/guides). Re-check `model_schema` before relying on a field.

## Identity
- Runware AIR `meshy:meshy@7.5`, released on Runware 2026-11-27. Text-to-3D, image-to-3D, multi-image (2 to 4 views). [V]
- Meshy's own API and web app also have Rigging (biped and quadruped) and Animation APIs. They are not on Runware; using them needs a Meshy account. [V docs.meshy.ai]

## Request fields (Runware schema) [V]
- `inputs.images`: 1 to 4 images (UUID, URL, data URI, base64), **front first**. Up to 20 MB each, at least 32 px a side. Or `positivePrompt` (up to 800 chars) for text-to-3D. Exactly one of the two.
- `inputs.referenceImages`: texture references; up to 4 with 2+ views, otherwise 1. Cannot be combined with `texturePrompt`.
- `outputFormat` `GLB` (default) or `FBX`. Quads survive only in FBX.
- `settings`:
  - `textureModel` `meshy-7` (default, realistic, PBR, up to 8K) or `meshy-n1` (stylised base colour, few seams). **N1 forces** `textureSize: 2048` and `topology: triangle`, and rejects `pbr`, `texturePrompt`, `lowPoly`, `lowPolyDetail`.
  - `texture` (default true), `pbr`, `textureSize` 2048/4096/8192, `texturePrompt`.
  - `pose` `none` (default) `| a-pose | t-pose` (humanoids).
  - `topology` `triangle | quad`, `polyCount` 100 to 300,000 (default target 30,000 when remeshing), or `decimation` 1 to 4 (not both). Any of these forces `remesh: true`. Without remesh settings you get the full-precision mesh (millions of triangles).
  - `geometryResolution` `standard | 2K | 4K` (Ultra passes, for fine engraving).
  - `imageEnhancement` (default true; needs `inputs.images`). False keeps the input's exact look.
  - `lowPoly`, `lowPolyDetail` `low|high`: a second, lighter file with a baked normal map and no colour texture (meshy-7 only).
  - `autoSize` (real-world height in metres), `origin` `bottom | center` (setting it turns on autoSize).
- `numberResults` 1 to 4 in the schema, but in practice `numberResults: 2` returned one model and charged once. Ask for variants as separate tasks. [T shard2 round 3]
- No seed field. Generate several and keep the best. [V]

## Response [V, T]
- `outputs.files[]` of `{uuid, url}` (low-poly copy has `role: "lowPoly"`); `cost`.
- Takes 1 to 5 minutes (4 views took ~5 min vs ~1 min for 3 on Shard). Always async with your own taskUUID and poll `get_task_details`. [T]
- Download `im.runware.ai` files with curl on the Mac; the sandbox blocks the host. [T]

## Price (Runware, 2026-12-13) [V]
- No texture $0.80; textured 2K/4K $1.20; 8K $1.40; Ultra geometry +$0.20; low-poly copy +$0.40. Our N1 runs with 3 or 4 views were all charged $1.20. [T]

## Input sources that work [T]
- Images made on Runware (by NB3) as UUIDs: always accepted, opaque or transparent PNG. [T kbtest.2026-12-13.M1_meshy_transparent_blank]
- Images uploaded from the Mac through Runware `media_storage`: **refused by Meshy** (and Rodin); Tripo accepted them. So every view must be generated or regenerated on Runware (an NB3 copy edit is enough). [T bake-off round 1]

## Output facts [T]
- Faces -Y in Blender (glTF +Z forward) out of the box; stands about 1.9 m tall (longest side ~1.9 units) unless autoSize.
- With `polyCount: 25000` the count lands on 25,000 (24,990 once). Raw GLB with N1 2K texture: ~5 MB; ~0.6 MB after `scripts/optimize.sh --plain`.
- Open edges after weld: 0 on most N1 3-view runs, 53 on Alto R3, 112 on a 4-view Shard run.
