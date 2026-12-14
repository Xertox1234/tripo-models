# orb2 (Orb reimagined to Joe's standard, 2026-12-13)

- Body type: chibi biped robot, one skinned Meshy mesh, rig OrbRig (19 deform bones + root) from character.toml via the shared stage library (scripts/stages/). Helmet rigid on the head bone (fix "take").
- Face: screen (blank visor generated, eyes removed by NB3 edits)
- Clips: idle, wave, think, point, nod, happy_hop, turn_point_up; extras cheer, spin, no (work/make_clips.py, ported from alto2)
- Generator and settings used: Nano Banana 3 (4-view sheets, rockets edit, splits, eye-removal edits) and Meshy 7.5 N1 (3 views: front, left, back; pose none, triangle, polyCount 25000, imageEnhancement false). All in kb/log/runs.jsonl as orb2.r1.* to orb2.r4.*. Spend about $3.80 (plus up to $0.33 in timed-out NB3 calls).
- Decisions:
  - Brief (Will): dark red glow, legs, keep only the chibi build from the old Orb; curious youngest buddy; extras cheer, spin, no.
  - Concept: sheet 1 "Classic Orb" with the backpack rockets from sheet 2 (NB3 edit of the whole sheet: concept/chosen_rockets.png).
  - Head stayed ~45% of height (NB3 would not go to half with words alone); not enlarged in Blender.
  - Meshy A (pose none) picked by Will over B (a-pose gave half-open fingers).
  - Slim: 1.0 m (the app's views assume about a metre), mirror -X (error 0.30%), crimson glow 3.5% of texture.
  - Face: superellipse centre z 0.755, half 0.178 x 0.118, n 2.8, rigid on head; layout eyeU .30 eyeV .55.
  - Export: fit-export chose ratio 0.738 -> export/orb_web_plain.glb 0.976 MB, 20,576 tris; app copy export/app/ (orb.glb + orb-basecolor/emissive.webp), portrait export/orb-portrait.webp (work/portrait.sh with LS_FRONTEND and LS_NODE_MODULES). check_character: budgets ok, app_ready, face_ok, symmetry 1.0.
  - Learning Studio: draft PR #174 (feat/orb-rebuild, worktree ~/projects/learning_studio-orb2) replaces the `orb` tutor files; characters.ts extras no/cheer/spin, boost -> happy_hop (dropped from gestures), new views.
  - Waiting: Will's approval of clips (inspect/clips_overview.jpg) and face (inspect/face_sheet.jpg). Reviewer subagent not run (remote session).

## Rear slim edit (Will, 2026-12-13)
- Will: torso too wide toward the rear. work/slim_rear.py (reads orb_slim_v1.blend) pulls verts with y > -0.02, |x| < 0.15+0.03 fade, z 0.20 (soft) to 0.578 (hard cut at the neck gap) toward y -0.02, keeping 60% of depth (K 0.6). A soft top edge left a fin on the backpack; the hard cut fixed it. Will: "perfect in every way".
- Re-ran rig, make_clips.py, face, fit-export (ratio 0.716, 0.965 MB, 20,006 tris), externalize, portrait, check (all ok). learning_studio commit 095966e on feat/orb-rebuild (PR 174, draft).
