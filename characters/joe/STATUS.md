# joe status
Stage: complete
Next: none (learning_studio PR #164 merged 2026-12-13)
Waiting for: nothing
Current file: export/joe_web_plain.glb

| # | Stage      | Skill             | State | Approved / note |
|---|------------|-------------------|-------|-----------------|
| 1 | Brief      | character-brief   | done  | approved 2026-12-13 (written after the pick; the person asked for mockups first). Name Joe |
| 2 | Concept    | new-character     | done  | picked 1 (round 1) 2026-12-13: Nano Banana 3 one-prompt 3-view sheet, gentle giant, silver glow |
| 3 | Turnaround | new-character     | done  | views/1/front, left, back split from the sheet by Nano Banana 3, 2026-12-13 (no separate approval: the person picked from the 3D results) |
| 4 | Generate   | new-character     | done  | picked Meshy 7.5 sample 1 (gen/m1_meshy75.glb) 2026-12-13 out of 4 Meshy + 4 TRELLIS.2; work/v1.glb |
| 5 | Check      | inspect-character | done  | inspect/work: 25,000 tris, 1 mesh, 2K texture, 4.95 MB, centred not grounded, symmetry 0.509 (one arm further forward), 11,148 open edges before weld; no rig/clips/face (expected) |
| 6 | Clean up   | slim-mesh         | done  | 25,530 tris (no reduction, facets kept), welded (0 open edges), arms evened by mirroring the -X half (symmetry 1.0), grounded and centred, 1,024 px base + new emission map from the painted glow; trial optimize --plain 0.895 MB; reviewer PASS 2026-12-13 (stage scope) |
| 7 | Rig        | rig-character     | done  | skinned, lean custom rig JoeRig, 20 bones (no ear or finger bones), heat weights (max 4) with fixes: belly off the legs, shoulder tops off the neck/head, skull eased onto the head; pose test inspect/rig_pose_test.png (nod, head turn, tilt up, wave) 2026-12-13 |
| 8 | Clips      | animate-clips     | done  | approved 2026-12-13. 10 clips in work/joe_clips.blend (make_clips.py, preview_clips.py); check: standard_clips_missing [], budgets ok; |
| 9 | Face       | add-face          | done  | FaceScreen + work/joe.layout.json, approved 2026-12-13 (matte visor; ? per eye via learning_studio PR #163) |
|10 | Export     | export-character  | done  | export/joe_web_plain.glb 0.97 MB (body decimated 0.65 at export by work/make_export.py; QUANTIZE_NORMAL=8); app copy export/app/joe.glb 0.76 MB + 2 webp |
|11 | Check      | export-character  | done  | 18,282 tris, 0.97 MB, app_ready, reviewer PASS 2026-12-13 |
|12 | Viewer     | export-character  | done  | viewer OK (inspect/web/viewer.png); handed to Learning Studio as a fifth tutor on branch feat/joe-tutor, PR #164 (person asked 2026-12-13); portrait export/joe-portrait.webp |
