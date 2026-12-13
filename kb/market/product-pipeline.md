---
name: Product pipeline toward sellable characters
description: The plan for turning the tutor pipeline into in-demand products, with NB3 layers in it
---
# From tutor pipeline to products (draft, 2026-12-13)

Everything here is [I] (a plan), built on demand.md and licensing.md. Will decides the first product.

## The product
A **style-consistent pack of 3 to 5 stylised robot creatures**, each: rigged (rigid parts on bones, plus a humanoid-compatible rig for bipeds), 10+ clips (the 7 tutor clips plus locomotion: walk, run, jump, hit, die), a screen face with 8+ expression textures, GLB under 1 MB and FBX, preview turntables, a readme. First on itch.io (low friction), then Fab with the AI label.

## Pipeline (stages map to the existing 12-stage workshop)
1. **Brief with a market slot** (stage 1): the brief names the buyer (indie game, web mascot, VRChat) and the pack it belongs to, so the style stays consistent across the pack. Reuse one system prompt per pack.
2. **Concept sheets** (stage 2, NB3): 4-view sheets, pose fixed at concept time (gaps between limbs), 2 references max.
3. **Views** (stage 3, NB3): split to single views; then **layer split per view**: body with a blank visor + face layer (recipe 4); for outfitted designs, body / outfit / accessory layers. Check that the blank plates match across views.
4. **3D** (stage 4, Meshy 7.5): from the blank-visor views. For outfitted designs, try body-only views and outfit-only views as separate Meshy runs. [untested]
5. **QA** (stage 5): silhouette and normal-map comparison of NB3 views against orthographic renders of the model, to catch proportion drift (Shard: head 20% small) with numbers.
6. **Cleanup, rig, clips, face** (stages 6 to 9): as today. Face expressions come from NB3 transparent sprite sheets (recipe 6) using the face layer from step 3 as the design.
7. **Export + store kit** (stages 10 to 12 + new): GLB/FBX, turntable renders, NB3 store banner with editable text (SVG), AI disclosure text, provenance from the run log.

## Next tests, in order (each small)
1. Blank-visor split on all 4 views of one character, check plate consistency (~$0.60).
2. One Meshy run from blank-visor views vs the normal views ($1.20): does the visor come out clean?
3. Silhouette QA script: alpha of a transparent NB3 view vs Blender ortho render, IoU per view.
4. Part split on all views of a sheet; check the parts agree across views before any per-part 3D.
