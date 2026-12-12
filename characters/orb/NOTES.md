# orb

Orb was imported, not generated here, so it has no `concept/`, `views/` or `gen/`. Its original is
`source/orb.glb` (never edit it; work on copies in `work/`).

- Body type: rigid robot. 40 parts parented to a 25-bone armature, no skin weights.
- Face: screen face. v3 made a `FaceScreen` material from the visor (`work/make_tutor_v3.py`); the
  tutor draws expressions on it at runtime. Layout file: `work/v3/orb.layout.json` (pass it to the
  check with `--layout`).
- Clips: 16. v3 renamed five (`idle`, `wave`, `think`, `point`, `nod`) and added `happy_hop` and
  `turn_point_up`, so all 7 standard clips are there. The other 9 keep the `orb_` prefix: cheer, clap,
  curious, dance, hop, no, oops, shrug, spin.
- Generator and settings used: none (imported model).
- Build script: Orb's `art/robot/build_orb.py` `export_glb()` regenerates the model and will overwrite
  a reduced file. Re-run the reduction (`work/rebuild_v2.py`) after any rebuild.

## Files

- `export/orb_web.glb`: v3, the current web file (same bytes as `export/orb_web_v3.glb`). 25,946
  triangles, 0.41 MB, 16 clips, FaceScreen with UVs, app_ready true. Report: `inspect/web_v3/`.
- `work/orb_work_v3.blend`, `work/make_tutor_v3.py`, `work/v3/`: how v3 was made, its layout file and
  the three.js preview.
- `work/orb_v2_web_candidate.glb`: v2 (26,510 triangles, 0.39 MB, 14 clips). Report: `inspect/web/`.
- `export/orb_web_v1.glb`: v1, failed review (crumpled helmet, joined parts). Report: `inspect/web_v1/`.
- `work/orb_work_v2.blend` and `work/rebuild_v2.py`: how v2 was made (helmet 0.15, body 0.15, custom
  normals from the full-res parts).
- `work/orb_work.blend`, `orb_work.blend1`, `orb_reduced.glb`: v1 working files, kept for comparison.

## Decisions

- 2026-12-11: v1 decimated the helmet to 0.09; it looked crumpled, and optimize's join merged parts.
- 2026-12-12: v2 at 0.15 with normals transferred from the originals; passed review on budgets.
  `optimize.sh` now runs with `--join false`. It merged the `OrbShell` material into `OrbBody`.
- 2026-12-12: v3 made Orb tutor-ready: FaceScreen from the visor plus `orb.layout.json`, the five
  matching clips renamed, `happy_hop` and `turn_point_up` added. Exported with `--prune-attributes
  false` so the FaceScreen keeps its UVs. Check: app_ready true (`inspect/web_v3/`).
