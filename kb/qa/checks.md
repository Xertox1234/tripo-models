---
name: QA: check script and reviewer
description: What check_character.py and the model-reviewer measure, what they caught, and gaps
---
# QA: check script and reviewer

## scripts/check_character.py [V script docs in CLAUDE.md and inspect-character]
`Blender -b --factory-startup -P scripts/check_character.py -- <model> --out characters/<name>/inspect/<label> --face screen|none [--layout FILE] [--no-render] [--hero]`
- Writes `report.json` and `contact_sheet.png` (top row textured, bottom wireframe; front, back, left, top, three-quarter).
- Budgets: triangles 30,000, texture 1,024 px (2,048 with `--hero`), bones 60, file 1 MB (glTF only).
- `learning_studio` block: `standard_clips_missing`, `face_screen_material`, `face_screen_uvs`, `layout_file`, `face_ok`, `app_ready`. A model can meet every budget and not be app-ready.
- Overlap (per mesh, `scripts/mesh_overlap.py`, 2026-12-14): `self_intersecting_faces/area_pct` (faces crossing other faces, after welding UV-seam duplicates) and `hidden_faces/area_pct` (faces buried inside, by ray test). Warns over 0.5% crossing or 1% hidden area. Meshy meshes read ~0; see kb/tests/2026-12-14_overlap.
- Warnings: strays, loose vertices, non-manifold edges, >4 influences, unapplied transforms, feet off the ground, off-centre, symmetry < 0.9, missing clips or face parts.
- Readings that are normal: symmetry drops after decimation (Orb 0.918 -> 0.835 web); a rigid robot's web file has 0 bones; a raw generation fails on clips, face and often budget.

## model-reviewer subagent [V .claude/agents/model-reviewer.md]
- Read-only second opinion. Looks at images first (facing, holes and missing backs, symmetry, shading artifacts, wireframe density, strays, readability at ~200 px, the three.js screenshot), then numbers. Returns PASS/FAIL with evidence.
- FAIL on: any budget over, a stray in a web file, a visible hole or missing back, wrong facing, a shading artifact visible at web size, a missing standard clip, `face_ok` false for a screen face, a dropped clip count.
- Stage 6, stage 11 and any reopened stage need its PASS.

## What they caught [T]
- Orb v1: crumpled helmet and merged parts (FAIL) -> Decimate 0.15 + normal transfer, `--join false`.
- Orb: a 2 m stray Icosphere; Orb failing the tutor contract (missing clips, no FaceScreen) before v3.
- Alto: a dented face plate after a box relax; a crease at each eye-pad site; a normal map baked against dropped normals; glossy visor glare in sit_listen.
- Joe stage 6: reviewer note that emission must be checked with bloom; reviewer has no stage scoping (it would FAIL any pre-stage-8 model on missing clips; tell it the stage).
- Shard2: seams crossing knee/hock joints; painted eyes and star to be covered by the FaceScreen; tail-tip bloom.

## Gaps and ideas [I]
- No automatic **shape-fidelity** check against the concept: Shard's 20% smaller head was found by eye. Add: alpha silhouette of each NB3 view vs an ortho render of the model, IoU and head-height ratio per view (kb/nb3/layers.md idea 5). `kb/tools_render_ortho.py` already renders the model views headless.
- No check of glow brightness under bloom beyond the viewer's `measure=1` numbers.
- Stale contact sheets after a sandboxed crash: always check the timestamp.
