---
name: Meshy 7.5, how to get good characters
description: Inputs, texture model, pose, polycount and known failure modes for Meshy 7.5, official plus tested
---
# Meshy 7.5: getting good characters

## Inputs
- **Views beat a single image.** One image makes Meshy invent the back; 2 to 4 views of the same object fix it. Front first; the other order doesn't matter. Back views help characters most. [V Runware multi-view] Confirmed: front-only runs invent backs (Tripo B, TRELLIS.2); 3-view Meshy runs keep seams on the back. [T bake-offs]
- **3 views are enough for a symmetric character.** A 4th (right) view added nothing three times (Alto, Shard x2) and once left 112 open edges and took 5x longer. Use 4 only for asymmetric designs. [T shard2.r3.*, shard2.r6.*]
- Every view must be the same object: a view that drifts on a colour or part puts two versions in front of the model. Check each view against the front first. [V]
- Whole object in frame, plain background, even light, no hard shadows (they hide form and get painted in as dark patches). Near-orthographic views avoid distorted proportions. [V Runware, V Meshy web docs]
- Matching views can be made from one image with an image-editing model (Runware's guide does it; we use NB3 splits of a 4-view sheet). [V, T]
- **Transparent PNG views work** (made on Runware). Grey-background views worked as well or better. [T kbtest.2026-12-13.M1_*, M2_*]

## imageEnhancement
- On by default: a cleanup pass for noisy photos. Runware recommends `false` for clean renders and illustrations, to keep colours exactly. [V]
- On Shard, turning it off did not change Meshy's proportion drift. We now set it false for NB3 views. [T shard2.r7.*]

## Texture model
- **meshy-n1 for our stylised characters.** It paints directly on the surface, few seams, colours stay on their own parts. On Alto it gave the darkest charcoal (closest to the brief), crisp seams front and back, matte facets. meshy-7 was lighter, glossier, and painted the chest hexagon onto the back. [V, T bake-off R3 vs R4]
- N1 limits: 2K base colour only, triangles only, no PBR, no texture prompt, no low-poly copy. Fine for web tutors (we cap textures at 1,024 anyway).
- Meshy's facets are mostly *painted*: replacing the texture with flat materials makes the body go smooth. Don't use the flat-material recipe on Meshy output. [T bake-off R3F]
- Texture references (`inputs.referenceImages`) repaint without changing shape; the first paints the front. Details from a reference can leak onto unseen sides. Untested by us. Possible use: N1 with a recoloured reference per view for colourways (sellable variants). [V, I]

## Pose
- `pose: a-pose` / `t-pose` are humanoid presets: a neutral symmetric stance with arms ~45 degrees out. [V]
- Results on our bipeds: arms spread to a wide A-pose on Joe 1 and 3 and both blank-visor runs (open hands), but stayed close to the body on gorilla 2 and 4. Check every result. [T joe.r2.*, kbtest M1/M2]
- Quadrupeds: use `pose: none` (presets are humanoid). [T shard2.r3]
- Pose preset beats the concept's pose: NB3 ignored A-pose requests, Meshy fixed it on most runs. [T]

## Shape fidelity: the drift problem
- **Meshy pulls stylised proportions toward realism.** Shard (big head, chunky body) came back with the head ~20% smaller relative to the body, a leaner, shallower body, thinner legs and the head lower and more forward, in all 6 runs; imageEnhancement off didn't help. Texture stayed faithful. [T shard2.r7.findings]
- Fix in Blender (head x1.2 with a smooth falloff into the neck looked closest), or exaggerate the views before Meshy (untested). Compare with orthographic renders against the views, framed tight; small perspective renders hid the drift. [T, I]
- Joe (a gorilla, closer to a realistic build) did not show it. Expect drift on chibi or big-head designs. [I]
- Alto2 (a big-head upright bear, 3 blank-visor views, a-pose and pose none) kept the head size in both runs: the drift looks quadruped-specific, not big-head-specific. [T alto2.r3.A_apose, alto2.r3.B_posenone]
- `pose: none` on a biped kept the concept's arm angle (~20 deg, with a gap) and closed mitten fists; `a-pose` spread the arms wide, opened one hand and added knee pads that were not in the views. Prefer `none` when the concept already has clear arm gaps. [T alto2.r3.*]

## Polycount and topology
- `polyCount: 25000`, triangle: lands exactly; fits the 30k budget; raw ~5 MB, ~0.6 MB plain after optimize. Joe then went to 0.97 MB with decimate 0.65 + 8-bit normals. [T]
- Quad (meshy-7 only, FBX): clean all-quad mesh that bends best; 27.5k tris after triangulation at polyCount 15000, so use ~12000 for a 25k budget. Next thing to try for bending characters: R4's quads with N1's texture baked on in Blender. [T bake-off R4, I]
- `decimation` levels are rough (octopus: 100k / 73k / 9k / 4.5k faces). `lowPoly` keeps the full mesh and adds a light copy with a normal map but no colour (bake colour yourself). [V]

## Face-screen characters: blank visor (2026-12-13)
- Feeding views whose face plate is empty gives a model with a clean, dark visor: no baked eyes to paint out before adding the FaceScreen. Two runs, both clean. [T kbtest.2026-12-13.M1_*, M2_*]
- Best route: NB3 edit per view that shows the face ("Change one thing: the face plate becomes empty, plain smooth dark glass ..."), opaque grey background, ~$0.06 a view. The layer-split route also works but strips nearby glow (Joe's ear insides). [T M2 vs M1]
- Renders: `kb/tests/2026-12-13_meshy_blank_visor/meshy_blank_visor_compare.png`.

## Other generators, for reference (bake-offs on Alto)
- Tripo H3.5 + flat materials: budget option ($0.50, 0.29 MB), suits flat-colour designs. Rodin Gen-2 quad: cleanest topology but smooths faceted designs. TRELLIS.2: $0.04 shape preview only. SAM 3D: unusable for characters. [T bake-off rounds 1-2] See `tripo/fallback.md`.
