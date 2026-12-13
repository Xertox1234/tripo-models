# shard2 (Shard rebuild)

- Rebuild of the live Shard (characters/shard, untouched) to Joe's standard; Will, 2026-12-13. Brief: characters/shard/concept/brief.md (kept as is). Same tutor id `shard` in Learning Studio when it replaces the old one.
- Body type: creature, bending quadruped (arctic fox): one skinned mesh, lean custom rig like the old ShardRig (30 bones).
- Face: screen. The concept's glowing four-point star between the eyes sits on the face plate; plan (told to Will): draw the star as part of the screen face so it stays between the eyes.
- Clips: idle, wave, think, point, nod, happy_hop, turn_point_up; extras tail_swirl, curl_rest, sit_listen, ear_flick.
- Generator: Meshy 7.5 on Runware (`meshy:meshy@7.5`), images front daa69208-877b-4e03-aeb2-d57b127534d9, left 5478dd85-6c42-4b63-9f9d-bb65c92c5478, back 8ce251c0-874f-405b-a9d1-da2a5b200652 (right e050ef48-6673-4940-95f9-ca89d0200f63 unused), textureModel meshy-n1, pose none, triangle, polyCount 25000, remesh, imageEnhancement false; task b96b3806-235f-4d9a-8469-1f1f970cd3f5, $1.20. Every prompt and run: PROMPTS.md.
- Decisions:
  - 2026-12-13: Meshy slims a stylised quadruped (smaller head, leaner body) on every run; Will accepted D as generated (a head x1.2 test, work/head_scale_test.py, was offered and not taken).
  - 2026-12-13 stage 6: work/make_slim.py (v1.glb -> work/shard_slim.blend + shard_slim.glb). Dimensions 0.55 x 1.90 x 1.45 m (head -Y). Reviewer notes for later: seams cross knee/hock joints (watch stretching); painted eyes and star must be covered by the FaceScreen; check tail-tip bloom in the viewer; export needs care to stay under 1 MB.
- Tools: work/render_ortho.py (ortho 4 views, 1024), work/render_turn.py, work/probe_profile.py.
  - 2026-12-13 stage 6 rerun: scaled to the live Shard's height (0.923 m; now 0.35 x 1.21 x 0.92 m) so its rig layout, clips and app framing carry over. 26,020 tris.
  - 2026-12-13 stage 7: make_rig.py joints from probe_landmarks.py (front legs y -0.28, back legs y +0.13, head pivot (0,-0.37,0.60), ears base (+-0.071,-0.432,0.75), tail (0,0.16,0.42)->(0,0.60,0.335)). Bone heat failed on the body (self-intersecting ruff facets), so weights come from a voxel-remeshed proxy via Data Transfer (POLYINTERP_NEAREST).
  - 2026-12-13 stage 8: the live Shard's make_clips.py runs unchanged on the new rig (11 clips). curl_rest's LIE_T was tuned for the shorter old body.
  - 2026-12-13 stage 8: curl_rest retuned for the longer body (LIE -0.25, LIE_T front (0,-0.17,-0.05) back (0.05,-0.08,-0.095), head tucked, tail -230 deg); Will approved the clips.
  - 2026-12-13 stage 9: the star is its own emissive mesh (ShardStar, 4 points, z 0.731, 1.5 mm in front of the visor, weights copied from the nearest visor vertex), not drawn in the face texture. Visor CX,CZ 0,0.686, A,B 0.117,0.068, superellipse N 2.6; eyes x +-0.0565 z 0.665 r 0.0235; ear groups dropped from the visor weights. Will approved the face. The ears' emission reads near white in the face shots: check with app bloom.
  - 2026-12-13 stage 10: plain export of shard_face was 1.13 MB; make_export.py (Joe's) at ratio 0.7 -> 0.98 MB, 19,514 tris.
