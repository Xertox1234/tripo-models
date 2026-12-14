# alto2 status (Alto rebuild to Joe's standard)
Stage: 12 viewer
Next: Will approves clips and face, then merge learning_studio PR #171
Waiting for: Will's approval of clips (stage 8) and face (stage 9)
Current file: export/alto_web_plain.glb

| # | Stage      | Skill             | State | Approved / note |
|---|------------|-------------------|-------|-----------------|
| 1 | Brief      | character-brief   | done  | Alto's brief kept (characters/alto/concept/brief.md) with a bigger head; Will 2026-12-13 |
| 2 | Concept    | new-character     | done  | 4 NB3 4-view sheets (runs alto2.r1.*); Will picked 4 "two-tone coach" 2026-12-13 -> concept/chosen.png |
| 3 | Turnaround | new-character     | done  | NB3 splits front/left/back, eyes removed from front and left by NB3 edits (runs alto2.r2.*) -> views/ |
| 4 | Generate   | new-character     | done  | 2 Meshy 7.5 N1 runs (alto2.r3.*); Will picked B (pose none) 2026-12-13 -> work/v1.glb |
| 5 | Check      | inspect-character | done  | inspect/gen/meshy_compare.jpg: head size held, clean blank visor, 25,000 tris |
| 6 | Clean up   | slim-mesh         | done  | work/make_slim.py: 1.0 m (the live Alto's height), mirror err 0.29% -> mirrored -X, 25,630 tris, 0 open edges, sharp > 20 deg, 1,024 px, AltoEmissive from amber pixels (5.8%), strength 1.8 |
| 7 | Rig        | rig-character     | done  | work/make_rig.py: AltoRig 23 bones (old names), voxel-proxy heat weights, legs/tail faded to hips, max 4; inspect/rig/pose_test.png |
| 8 | Clips      | animate-clips     | done  | work/make_clips.py: 10 clips ported from the old Alto (+ idle look-around, think reaches chin); work/clips/*.png; awaiting Will |
| 9 | Face       | add-face          | done  | work/make_face.py: matte FaceScreen rigid on head, work/alto.layout.json (eyeU .27, eyeV .60); work/face/; awaiting Will |
|10 | Export     | export-character  | done  | work/make_export.py 0.62 (AltoBody 25,630 -> 15,890) + optimize.sh --plain, QUANTIZE_NORMAL=8 -> export/alto_web_plain.glb 0.99 MB (992,640 B), 17,210 tris |
|11 | Check      | export-character  | done  | inspect/web: all budgets ok, app_ready, face_ok, 10 clips, symmetry 1.0; reviewer PASS 2026-12-13 |
|12 | Viewer     | export-character  | done  | viewer ready (work/face/status.json); app copy export/app/ (robot.glb 0.79 MB + 2 webp) + export/alto-portrait.webp; draft PR #171 (feat/alto-rebuild, worktree ~/projects/learning_studio-alto2) replaces the `robot` tutor; bloom still to check in the app |
