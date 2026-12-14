# alto2 (Alto rebuilt to Joe's standard, 2026-12-13)

- Body type: creature, an upright bending biped bear; one skinned mesh, lean custom rig AltoRig (23 bones, the old Alto's names and axes, so the app's clip map and camera views carry over).
- Face: screen (blank visor generated, so no painted eyes to cover)
- Clips: idle, wave, think, point, nod, happy_hop, turn_point_up; extras sit_listen, cheer, stretch_yawn
- Generator and settings used: Nano Banana 3 (concept sheet, splits, eye-removal edits) and Meshy 7.5 N1 (3 views: front, left, back; pose none, triangle, polyCount 25000, imageEnhancement false). All prompts and settings are in kb/log/runs.jsonl as alto2.r1.* to alto2.r3.* (kb.py runs --character alto2). Spend: $3.19.
- Decisions:
  - Brief kept, with a bigger head (Will). Concept: sheet 4, two-tone coach (light warm-grey belly and muzzle, collar ring, chest hexagon, wrist and ankle bands).
  - Views: eyes removed by NB3 edits, the amber plate rim kept.
  - Meshy B (pose none) picked over A (a-pose): closest to the concept, no stray knee pads, mitten fists. Unlike Shard, Meshy kept the head size.
  - Scaled to 1.0 m like the live Alto (the app's views assume it). Mirror error was only 0.29%, so -X was mirrored for exact symmetry.
  - Weights from a 6 mm voxel proxy (as Shard2), then leg weights faded out above the crotch (z 0.17 to 0.26) and the tail in front of y 0.15 to 0.20, both to the hips.
  - Arms hang forward (hands at y -0.10), so the forearm and hand bones go forward too.
  - Clips ported from characters/alto/work/make_clips.py with the new arm and leg lengths; idle now has a slow look left and right (head life); think's paw re-aimed to reach the chin.
  - FaceScreen: matte (Joe/Shard), superellipse inside the rim, centre z 0.852, half size 0.112 x 0.071, arch for the muzzle; weighted 100% to head so the collar can't bend it.
  - Export: decimate 0.62 (0.7 gave 1.047 MB) + 8-bit normals, plain (no meshopt).
