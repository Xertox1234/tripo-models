# Wiggle bake test on Shard2 (2026-12-14)

Will chose "Test on Shard" after the awesome-blender check (kb/blender/addons.md). Goal: bake spring
follow-through into the tail (6-bone chain) and ears (2 bones each) so the GLB keeps plain clips.
Nothing shipped was changed; input is a read-only copy of characters/shard2/work/shard_face.blend.

## Setup
- Add-ons downloaded from extensions.blender.org into /tmp/addon_probe and registered from there in
  `Blender -b --factory-startup` (never installed into Will's Blender config).
- `wiggle_bake.py OUT.blend TAIL_STIFF EAR_STIFF DAMP [SKIP_CLIPS]`: pass 1 records the authored tail/ear
  pose, pass 2 runs the sim (target = authored pose, gravity 0, 6 iterations). The sim writes pose
  matrices, so they are converted back to local quaternions (checked: 0.000 deg vs authored with the
  sim off). The result replaces those bones' keys, eased back to the authored pose over the last
  8 frames so clips still start and end at rest and idle loops.

## Results [T]
- **Wiggle 2 "RTX Edition" 2.4.2 (Chamiseul) is unusable headless on 5.3**: stiffness 20-1000 sends the
  tail 60-160 deg off and keeps it there (chaotic); 1400+ locks it fully rigid. Not pursued.
- **Wiggle Bones 1.1.2 (Hans_Xwh) works on 5.3**: stable, sensible lag (default stiffness 400).
- Ears: hard-surface ears bend like rubber at stiffness 300 (nod 45 deg). Use 1500 (about 10 deg on
  ear_flick, ~4 deg elsewhere) or leave ears out.
- Tail at 150 lags up to 77 deg; 300 is the pick (happy_hop 59, point 29, turn_point_up 26, tail_swirl
  20, idle 3 deg).
- **No floor collision**: sit_listen and curl_rest push the tail tip 77-137 mm below the floor
  (authored 72-100 mm above). Those two clips are skipped (authored tail kept). A floor collider
  (Wiggle Bones has colliders) is untested.
- Clip checks: 11 of 11 pass on every variant.
- **Size**: same export ratio 0.7 -> 0.975 MB before (byte-identical to the shipped GLB) vs 1.021 MB
  after (+46 KB, every frame keyed on 10 bones). fit-export brings it to 0.980 MB at ratio 0.628
  instead of 0.70 (about 10% fewer triangles).
- Look: visible, natural tail dip on happy_hop; subtle elsewhere (shard_wiggle_before_after.gif,
  still_d.png; also in project files kb/tests/wiggle_shard/).

## Verdict
Works with Wiggle Bones, but for web tutors the bytes cost mesh detail and ground-contact clips need
exclusion or colliders. A spring on the tail in the app (three.js, 0 bytes, reacts to any clip and to
blending) is the better default; keep the baked route for game packs (FBX/engine clips) where size is
not the limit.

## Decision
Will, 2026-12-14: "I don't think its worth it". No wiggle for the tutors, neither baked nor as an app spring. Revisit only for game packs.
