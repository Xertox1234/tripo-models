# Rig templates (2026-12-14) [T]

Goal: place a new character's bones automatically from its body shape, so stage 7 needs no
hand-placed coordinates. Code: scripts/stages/rig_templates.py; wired into rig.py (`[rig] template`).

## Method
- Voxelise the slim body: voxel-remesh a copy (H/150) so it is closed, cast rays up each column and
  fill between hits; 128 cells over the height.
- Slice horizontally and label the parts in each slice (numpy-only connected components).
- Biped: crotch = first slice where a part crosses x = 0; leg line = leg part centroids; armpit =
  top of the run of separate arm parts; arm line = arm part centroids; head start = first slice
  narrower than 0.65 x shoulder half-width, then up while it keeps narrowing; shoulder z = armpit +
  0.6 (head start - armpit); elbow and wrist at 0.40 and 0.75 along the arm line.
- Quadruped: track each foot part upward until it merges (elbow, knee); hock = rearmost point of the
  back leg; spine at the body's top minus half its thickness; tail along the centre of the vertical
  slabs behind the hips; ears = parts above the head.
- data/*_vox.npz are the four grids (used by tests/test_rig_templates.sh).

## Results (distance from the hand-placed joints, % of height)
| Tutor | Mean | Max | Clip checks on the template rig |
|---|---|---|---|
| Joe (biped, gorilla) | 3.7 | 7.8 (hand tip; Joe's fists sit higher) | 10/10 ok |
| Alto2 (biped bear, ears + tail) | 2.1 | 4.7 | 10/10 ok |
| Orb2 (biped chibi) | 2.1 | 4.2 | 10/10 ok |
| Shard2 (quadruped, 6 tail + 2x2 ear bones) | 2.0 | 4.9 | 11/11 ok |

compare.png (local, not committed: *.png is ignored; copy in the project files): template bones
(orange) over the hand-placed ones (grey), front and side. Biggest misses: Joe's hunched spine (the
template runs straighter, chest 7%) and hand tip; Shard's ear base. None changes a clip check.
Shipped rigs keep their explicit bones (compare.py: 0.000 mm).

## Limits
Fitted on 3 bipeds and 1 quadruped. Arms must hang free of the body somewhere (A-pose or Meshy pose
none); arms touching the torso along their whole length, wings, or no legs need `[rig.adjust]` or
explicit bones.
