# shard2 status (Shard rebuild to Joe's standard)
Stage: 12 viewer
Next: done. Merged to learning_studio main 2026-12-13 (PR #169)
Waiting for: nothing
Current file: export/shard_web_plain.glb (app copy export/app/)

| # | Stage      | Skill             | State | Approved / note |
|---|------------|-------------------|-------|-----------------|
| 1 | Brief      | character-brief   | done  | Shard's brief kept as is (characters/shard/concept/brief.md), Will confirmed 2026-12-13 |
| 2 | Concept    | new-character     | done  | 4 NB3 4-view sheets; Will picked 1, then changed to 3 (star) + the ruff of 4 in darker grey; mix A picked 2026-12-13 -> concept/chosen.png |
| 3 | Turnaround | new-character     | done  | views/front, left, back, right split by NB3 from mix A 2026-12-13 |
| 4 | Generate   | new-character     | done  | 6 Meshy 7.5 runs (sheet 1 x2, mix A x4); Will picked D = gen/e2_meshy75_3v_noenh.glb (3 views, imageEnhancement off), as generated, 2026-12-13 -> work/v1.glb |
| 5 | Check      | inspect-character | done  | inspect/gen: 25,000 tris, closed after weld, mirror err 0.41%, 1.45 m tall, faces -Y |
| 6 | Clean up   | slim-mesh         | done  | work/make_slim.py: 26,118 tris (no reduction), symmetry 1.0 (mirrored -X), sharp > 20 deg, 1,024 px base + ShardEmissive from cyan + white-hot pixels (5.1%), strength 1.8; reviewer PASS 2026-12-13 |
| 7 | Rig        | rig-character     | done  | work/make_rig.py: ShardRig 30 bones (same names and axes as the live Shard), heat weights made on a voxel proxy (0.006 m) and copied over (direct heat weighting left every vertex unweighted), max 4; inspect/rig/pose_test.png |
| 8 | Clips      | animate-clips     | done  | approved 2026-12-13 (Will: approve, fix curl_rest). 11 clips; curl_rest retuned (LIE -0.25, longer LIE_T, head tucked, tail wrapped); previews work/clips/, all.jpg |
| 9 | Face       | add-face          | done  | approved 2026-12-13. work/make_face.py: FaceScreen visor (matte) + work/shard.layout.json; separate emissive ShardStar mesh above the eyes; face sheet work/face/sheet.png |
|10 | Export     | export-character  | done  | work/make_export.py decimates at 0.7 (ShardBody 26,020 -> 18,214; the export pipeline also trimmed FaceScreen 1,944 -> 1,720 and ShardStar 8 -> 6 tris, both still render right) -> export/shard_web_plain.glb 0.98 MB (QUANTIZE_NORMAL=8 --plain), 19,514 tris; no visible change (inspect/web/before_after.jpg); app copy export/app/shard.glb 0.82 MB + 2 webp |
|11 | Check      | export-character  | done  | 19,514 tris, 0.98 MB, app_ready, 11 clips, face_ok; reviewer PASS 2026-12-13 |
|12 | Viewer     | export-character  | done  | tutor viewer loads the app copy (ready, faceMaterials 1, 11 clips): inspect/web/viewer.png, viewer_face.png; bloom still to check in the app. Handed over 2026-12-13 as a replacement for the live `shard` (same id, views and clip map kept): PR #169; portrait export/shard-portrait.webp |
