# orb2 status (Orb rebuild to Joe's standard)
Stage: complete
Next: none (learning_studio PR #174 merged 2026-12-13; glow 0.4 in PR #177)
Waiting for: nothing
Current file: export/orb_web_plain.glb

| # | Stage      | Skill             | State | Approved / note |
|---|------------|-------------------|-------|-----------------|
| 1 | Brief      | character-brief   | done  | concept/brief.md approved 2026-12-13 (Will answered the interview: dark red glow, legs, keep only the chibi build) |
| 2 | Concept    | new-character     | done  | NB3 4-view sheets (runs orb2.r1.* to r3.*); Will picked sheet 1 with the rockets from sheet 2, 2026-12-13 -> concept/chosen_rockets.png |
| 3 | Turnaround | new-character     | done  | NB3 splits front/left/back + blank-visor edits (orb2.r3.*) -> views/; no separate approval recorded |
| 4 | Generate   | new-character     | done  | 2 Meshy 7.5 N1 runs (orb2.r4.*); Will picked A (pose none) over B (a-pose, half-open fingers) 2026-12-13 -> gen/a_posenone.glb; inspect/gen/meshy_compare.jpg |
| 5 | Check      | inspect-character | done  | inspect/gen (renders of both variants); no reviewer verdict recorded |
| 6 | Clean up   | slim-mesh         | done  | 1.0 m, mirrored -X (error 0.30%), crimson glow 3.5% of texture; rear slimmed (work/slim_rear.py, Will: "perfect in every way") 2026-12-13; inspect/rear_compare.jpg; check inspect/slim_check (25,738 tris, closed, symmetry 1.0); reviewer PASS 2026-12-14 (after the fact; notes: rockets barely show in side view, 399 hidden faces 0.6% of area, brief's two-tone shell never generated) |
| 7 | Rig        | rig-character     | done  | OrbRig 19 deform bones + root from character.toml (shared stage library); helmet rigid on head; inspect/rig/ |
| 8 | Clips      | animate-clips     | done  | 7 standard + cheer, spin, no (work/make_clips.py); inspect/clips_overview.jpg, inspect/review_sheet.png; approved 2026-12-14 (Will, on inspect/review_sheet.png) |
| 9 | Face       | add-face          | done  | FaceScreen superellipse, rigid on head; export/orb.layout.json (eyeU .30, eyeV .55); inspect/face_sheet.jpg; approved 2026-12-14 (Will, on inspect/review_sheet.png) |
|10 | Export     | export-character  | done  | fit-export ratio 0.716 -> export/orb_web_plain.glb 0.965 MB (965,436 B), 20,006 tris; app copy export/app/ (orb.glb + 2 webp); portrait export/orb-portrait.webp |
|11 | Check      | export-character  | done  | export/inspect/orb_web_plain/report.json: 20,006 tris, 0.97 MB, 1,024 px, 20 bones, 10 clips, app_ready, face_ok, symmetry 1.0; reviewer PASS 2026-12-14 (notes: rockets nearly vanish in side view after the rear slim; FaceScreen 1,662 tris; glow hazy at 0.8 on the light page; inspect/web/ is the pre-slim check) |
|12 | Viewer     | export-character  | done  | review sheet inspect/review_sheet.png; replaced the `orb` tutor in Learning Studio, PR #174 merged 2026-12-13; clips, face and glow (strength 0.4, learning_studio PR #177) approved 2026-12-14 |
