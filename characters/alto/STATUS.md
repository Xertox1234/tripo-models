# alto status
Stage: complete
Next: none
Waiting for: nothing
Current file: export/alto_web_plain.glb

| # | Stage      | Skill             | State | Approved / note |
|---|------------|-------------------|-------|-----------------|
| 1 | Brief      | character-brief   | done  | approved 2026-12-12 |
| 2 | Concept    | new-character     | done  | picked 3 (round 1) 2026-12-12 |
| 3 | Turnaround | new-character     | done  | approved 2026-12-12 |
| 4 | Generate   | new-character     | done  | picked v1 2026-12-12, then switched to v3 2026-12-12 (the person: v1 "too smooth", "angular and crystal was the design"); work/v3.glb |
| 5 | Check      | inspect-character | done  | v1 (inspect/work): reviewer FAIL (expected). After the switch to v3 (inspect/gen_v3): check fails as expected: faces +X, feet at z -0.5, 4k textures, 9.2 MB, 2,934 open edges, no clips, no FaceScreen; 14,896 tris. No separate reviewer run on raw v3; the reviewer compared against it in stage 6 |
| 6 | Clean up   | slim-mesh         | done  | v3: 14,896 tris (no reduction needed), welded (0 open edges), 1,024 px maps, faces -Y on z = 0, eye pads flattened; reviewer PASS 2026-12-12 |
| 7 | Rig        | rig-character     | done  | skinned, lean custom rig AltoRig, 23 bones, heat weights (max 4), pose test inspect/rig/pose_test.png |
| 8 | Clips      | animate-clips     | done  | 7 standard + sit_listen, cheer, stretch_yawn; approved 2026-12-12; check: no standard clips missing |
| 9 | Face       | add-face          | done  | FaceScreen visor + work/alto.layout.json, approved 2026-12-12; check inspect/face: face_ok, app_ready, 16,840 tris; visor made satin 2026-12-12 (roughness 0.32, no coat) after glare in sit_listen, rebuilt and re-checked |
|10 | Export     | export-character  | done  | export/alto_web_plain.glb 0.90 MB (quantized, no meshopt; the hand-over file) + export/alto_web.glb 0.52 MB (meshopt) + export/alto.layout.json |
|11 | Check      | export-character  | done  | alto_web_plain.glb: 15,952 tris, 0.90 MB, 1024 tex, 23 bones, 10 clips, app_ready, reviewer PASS 2026-12-12 ; again after the satin visor: same numbers, reviewer PASS 2026-12-12 (note: a soft grey sheen is left on half the visor in sit_listen, eyes readable) |
|12 | Viewer     | export-character  | done  | viewer OK (ready, no clips missing, extensionsRequired EXT_texture_webp + KHR_mesh_quantization), inspect/web_plain/viewer.png and viewer/*.png; replaced Learning Studio robot.glb and robot.layout.json (backups robot.glb.bak-2026-12-12, robot.layout.json.bak-2026-12-12), 2026-12-12; the app's copy now has its four textures as files (export/app/robot.glb + robot-*.webp, see NOTES), in Learning Studio main since pull request 157, 2026-12-13 |