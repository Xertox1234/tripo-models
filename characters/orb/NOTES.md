# orb

Orb was imported, not generated here, so it has no `concept/`, `views/` or `gen/`. Its original is
`source/orb.glb` (never edit it; work on copies in `work/`).

- Body type: rigid robot. 40 parts parented to a 25-bone armature, no skin weights. The web export
  has 39 mesh parts and no armature: optimize.sh drops a rigid model's skin, and clips move nodes.
- Face: screen face. v3 made a `FaceScreen` material from the visor (`work/make_tutor_v3.py`); the
  tutor draws expressions on it at runtime. Layout file: `export/orb.layout.json`, next to the web
  GLB (a copy of `work/v3/orb.layout.json`, same content). Pass it to the check with `--layout`.
- Clips: 16. v3 renamed five (`idle`, `wave`, `think`, `point`, `nod`) and added `happy_hop` and
  `turn_point_up`, so all 7 standard clips are there. The other 9 keep the `orb_` prefix: cheer, clap,
  curious, dance, hop, no, oops, shrug, spin.
- Generator and settings used: none (imported model).
- Build script: Orb's `art/robot/build_orb.py` `export_glb()` writes the heavy raw build (branch
  `chore/orb-build-raw` moves its default to `robot2/export/orb_raw.glb`, so it no longer overwrites
  the light `orb.glb`). After any rebuild, run the post-build step with the sandbox off:
  `characters/orb/work/rebuild_from_build.sh RAW_GLB OUT_DIR` (prep_reduce.py, rebuild_v2.py 0.15
  0.15, make_tutor_v3.py, optimize.sh --plain, check_character.py; exits non-zero unless budgets and
  app_ready pass). It writes only to OUT_DIR; copy the result over by hand after a backup.

## Files

- `export/orb_web.glb`: v3, the current web file (same bytes as `export/orb_web_v3.glb`). 25,946
  triangles, 0.41 MB, 16 clips, FaceScreen with UVs, app_ready true. Report: `inspect/web/`
  (2026-12-12, with `export/orb.layout.json`; reviewer PASS). Earlier v3 report: `inspect/web_v3/`.
  Tutor viewer: `inspect/viewer/orb_web.png` and `status.json` (ready, 1 face material, no clips
  missing; needs `EXT_meshopt_compression` and `KHR_mesh_quantization`).
- `work/orb_work_v3.blend`, `work/make_tutor_v3.py`, `work/v3/`: how v3 was made, its layout file and
  the three.js preview.
- `work/orb_v2_web_candidate.glb`: v2 (26,510 triangles, 0.39 MB, 14 clips). Its report in
  `inspect/web/` was replaced by the v3 check on 2026-12-12.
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
- 2026-12-12: Added to Learning Studio as a third tutor character (`orb`) on branch `feat/orb-tutor`
  (worktree `learning_studio/.claude/worktrees/orb-tutor`, not committed). The loader now registers
  `MeshoptDecoder`; the portrait `orb-portrait.webp` was rendered from the app's own scene. Checked on
  `/tutor-demo`: loads, face draws, wave and turn_point_up play, no console errors.
- 2026-12-12: PR #151 merged into Learning Studio main (186fac3). Review found that production's CSP
  (`script-src` without `'wasm-unsafe-eval'`) blocks MeshoptDecoder, so the app ships
  `export/orb_web_plain.glb` (`optimize.sh --plain`, 0.87 MB, no meshopt; report
  `inspect/web_v3_plain/`: same 25,946 triangles and 16 clips, app_ready true). Hand Learning Studio
  `--plain` exports; a test there fails any tutor GLB that requires EXT_meshopt_compression.
- 2026-12-12: The post-build step is now one script, `work/rebuild_from_build.sh`. `work/prep_reduce.py`
  replaces the hand set-up of `orb_work.blend`. On a fresh build it gave 25,948 triangles, 0.73 MB
  (optimize.sh --plain now also quantizes), 16 clips, the same layout and app_ready true.
