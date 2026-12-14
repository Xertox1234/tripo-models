---
name: Meshy 7.5, recipes
description: Copy-paste Meshy 7.5 requests that worked, each from a logged run
---
# Meshy 7.5: recipes

Always: run it with `scripts/gen/runware.py` (own `taskUUID`, async, polling and logging built in), views as Runware image UUIDs (never `media_storage` uploads), log the run with `kb.py log`.

## 1. Stylised biped tutor (default)
From `orb2.r4.A_posenone` and `alto2.r3.B_posenone` (both picked); earlier `joe.r2.m1`.
```json
{"model":"meshy:meshy@7.5","outputFormat":"GLB","includeCost":true,
 "inputs":{"images":["<front>","<left>","<back>"]},
 "settings":{"textureModel":"meshy-n1","pose":"none","topology":"triangle","polyCount":25000,"remesh":true,"imageEnhancement":false}}
```
$1.20, ~1 to 2 min. `pose: none` keeps the concept's arm angle (45 degrees with gaps) and mitten fists. `a-pose` spread Joe's and Alto's arms wide and opened hands (Orb B: separate fingers). For a FaceScreen character, make the front and side views blank-visor first (NB3 recipe 4, edit form).

## 2. Quadruped
From `shard2.r7.D_noenh` (picked). Same as 1 with `"pose":"none"`. Expect proportion drift on big-head designs; plan a Blender proportion pass.

## 3. Asymmetric character
Same as 1 with 4 images (front, left, back, right). Takes ~5 min; check open edges.

## 4. Bendy character, quad topology (untested beyond Alto R4)
`"textureModel":"meshy-7","topology":"quad","polyCount":12000,"outputFormat":"FBX"`. Lighter, glossier texture; consider baking an N1 run's texture onto it.

## 5. Cheap shape check before spending $1.20
`"texture":false` ($0.80) or TRELLIS.2 from the front ($0.04, `microsoft:trellis-2@4b`).

## 6. Colourway variants (untested)
Recipe 1 plus `inputs.referenceImages` = one NB3 recolour edit per view, front first. Shape unchanged, paint follows the references.
