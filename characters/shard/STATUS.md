# shard status
Stage: complete
Next: none
Waiting for: nothing
Current file: export/shard_web_plain.glb

| # | Stage      | Skill             | State | Approved / note |
|---|------------|-------------------|-------|-----------------|
| 1 | Brief      | character-brief   | done  | approved 2026-12-12 |
| 2 | Concept    | new-character     | done  | picked 2 (round 1) 2026-12-12 |
| 3 | Turnaround | new-character     | done  | approved 2026-12-12 |
| 4 | Generate   | new-character     | done  | picked v2 2026-12-12 |
| 5 | Check      | inspect-character | done  | inspect/work: reviewer FAIL (expected): faces +X, 4k textures, no clips, no FaceScreen; 18,832 tris, clean quads |
| 6 | Clean up   | slim-mesh         | done  | 18,832 tris (no reduction), facing -Y, charcoal material, 1k maps; glow reworked 2026-12-12 (soft matte smoothed in 3D, baked halo, emission 1.8, ear glow off the rim, tail tip): the person picked option B "hot core" and asked not to fill the whole ear; glow approved 2026-12-12; reviewer PASS (re-review after reopen, 2026-12-12) |
| 7 | Rig        | rig-character     | done  | custom skinned, 30 bones, heat weights, max 4 influences; inspect/rig |
| 8 | Clips      | animate-clips     | done  | 7 standard + tail_swirl, curl_rest, sit_listen, ear_flick; approved 2026-12-12; front IK pole fixed (upper-arm twist 177 -> 21 deg), same motion (work/clips_fix); reviewer PASS |
| 9 | Face       | add-face          | done  | FaceScreen visor + work/shard.layout.json (option C: big centred eyes), approved 2026-12-12; inspect/face face_ok, app_ready, 20,776 tris; body mesh unchanged |
|10 | Export     | export-character  | done  | export/shard_web_plain.glb 0.89 MB (quantized, no meshopt; for Learning Studio) + export/shard_web.glb 0.55 MB (meshopt) + export/shard.layout.json; rebuilt 2026-12-12 with work/rebuild.sh after the glow rework; uses KHR_materials_emissive_strength |
|11 | Check      | export-character  | done  | shard_web_plain.glb: 17,898 tris, 0.89 MB, 1024 tex, 30 bones, 11 clips, app_ready, reviewer PASS (after the glow rework, 2026-12-12; notes: ear cores read pale at 200 px, small cyan flecks at the ear tips, bright glint on the nose, more seam lines on the back of the head) |
|12 | Viewer     | export-character  | done  | viewer OK (ready, no clips missing, extensionsRequired EXT_texture_webp + KHR_mesh_quantization), inspect/web/viewer/*.png, inspect/web/clips/*.png; no meshopt; re-staged the reworked-glow file on U34Bolt (learning_studio/shard/shard.glb, shard.layout.json, shard-viewer.png), replacing the earlier copy, 2026-12-12; added to Learning Studio as the fourth tutor `shard` 2026-12-12 in Xertox1234/learning_studio pull request 158 (branch feat/shard-tutor): export/app/shard.glb with its four textures as files, layout, portrait |
