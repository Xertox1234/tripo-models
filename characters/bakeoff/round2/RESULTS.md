# Round 2 bake-off: TRELLIS.2, SAM 3D Objects, Meshy 7.5 (Alto, 2026-12-13)

Same steps as round 1: raw GLB in gen/ -> ../work/standardize.py (rot 0 for all four; all faced -Y out of the box)
-> scripts/optimize.sh --plain -> scripts/check_character.py --face none on the _std.glb (inspect/<key>/).
Comparison image: compare/round2_compare.png (front, back, 3/4, wireframe; A and D from round 1 for reference).

Inputs: Runware images front 208737d2 (unmirrored no-tail front), left 6b30df83, back 80fbea08.
Meshy got 3 views (front, left, back): the flipped right view is not readable by Meshy (see round 1 note).
SAM 3D mask: Runware media c3cd2972 (flood-filled silhouette of front.png).

| key | model and inputs | cost $ | raw tris | open edges raw/welded | mirror_x_err_pct | faces -Y | base_mean_lightness | amber_share_pct | plain GLB MB | shape 1-5 | look 1-5 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| A | Tripo v3.1, 3 views (round 1) | 0.40 | 14,896 | 2934/0 | 0.54 | n | 0.352 | 6.16 | 0.41 | 4 | 3 |
| B | Tripo v3.1, front only (round 1) | 0.40 | 14,334 | 3142/0 | 0.42 | n | 0.384 | 8.84 | 0.43 | - | - |
| C | Tripo v3.1, 4 views (round 1) | 0.40 | 14,848 | 2700/0 | 0.59 | n | 0.351 | 6.75 | 0.41 | - | - |
| D | Tripo H3.5, 4 views (round 1) | 0.50 | 14,468 | 3726/0 | 0.43 | y | 0.305 | 8.57 | 0.38 | 4 | 4 |
| R1 | TRELLIS.2 4B, front only, res 1536, decimationTarget 30000, tex 2048, seed 1874521 (task 22a05914) | 0.04 | 28,793 | 22874/1475 | 0.52 | y | 0.230 | 2.16 | 0.84 | 3 | 2 |
| R2 | SAM 3D Objects, front + mask, seed 1874521 (task b3620c52) | 0.015 | 529,261 | 138/141 | 0.13 | y | n/a (vertex colour) | n/a | 37.9 | 1 | 1 |
| R3 | Meshy 7.5, 3 views, textureModel meshy-n1, a-pose, triangle, polyCount 25000 (task ff9ff978) | 1.20 | 25,075 | 21835/53 | 0.34 | y | 0.225 | 9.62 | 0.62 | 5 | 5 |
| R4 | Meshy 7.5, 3 views, meshy-7 texture, a-pose, quad, polyCount 15000, FBX (task e58eddd0) | 1.20 | 27,537 (13,760 quads) | 50748/19 | 0.47 | y | 0.354 | 10.15 | 0.56 | 4 | 3 |

Round 1's A/B/C scores: see ../RESULTS.md (the round 1 thread fills those in).

## Notes per model
- R1 TRELLIS.2: good silhouette from one image, but the face plate and chest are muddy, the back is invented
  (brown smears, no seams), the amber lines mostly vanish (2% amber). Many open edges after weld (1,475):
  needs remesh. Fine as a $0.04 shape check, not as a final.
- R2 SAM 3D Objects: not usable. It built a 2.5D relief on a flat backdrop card (the background came along
  despite the mask), no real depth or back, 529k triangles, 38 MB after optimize. Meant for objects in photos.
- R3 Meshy 7.5 N1: best of both rounds. Closest to the concept: dark charcoal (lightness 0.225, the
  darkest of all), crisp amber seams front and back, correct stub tail, ears, wrist and ankle bands, flat
  matte facets with no glossy patches. 25k triangles is right at the budget; 53 small holes to weld/fill.
  Triangles only (N1 can't do quads).
- R4 Meshy 7.5 quad: clean all-quad mesh (13,760 quads, 26 tris) that will deform best when Alto bends,
  but the meshy-7 texture is lighter and glossier and it painted the chest hexagon on the BACK too.
  27.5k tris after triangulation, a little over budget at polyCount 15000 (use ~12000).
- Meshy scale is 1.9 m tall raw (Tripo 1 m): harmless, standardize/rig rescale.

## Recommendation
Meshy 7.5 with the N1 texture (R3) for stylised characters like Alto: best look out of the box and the
least cleanup. It costs $1.20 vs Tripo's $0.40, which is small per character. If bending quality matters
more than paint, R4's quad mesh with R3's texture baked onto it is the next thing to try (no new credits:
bake in Blender). Drop SAM 3D; keep TRELLIS.2 only as a cheap single-image shape preview.
Total spend round 2: about $2.46 (plus maybe $0.015 for a SAM call that timed out on my side).
