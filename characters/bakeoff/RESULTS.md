# Bake-off round 1 results (Alto, 2026-12-13)

Comparison image: `compare/bakeoff_round1.png` (front, back, front wireframe, app-size front).
Every variant went through `work/standardize.py`: joined, turned to face -Y, grounded, welded,
maps capped at 1,024 px (512 for the clean-material ones), then `scripts/optimize.sh --plain`.
Same camera and lights for all. Scores (1 to 5) are judged from the renders against `inputs/front.png` and `inputs/back.png`.

| Key | Model and inputs | Cost | Tris | Open edges raw / welded | Faces front out of the box | Base lightness (lower = closer to charcoal) | Plain GLB MB | Shape fidelity | Look at app size | Notes |
|---|---|---|---|---|---|---|---|---|---|---|
| A | Tripo v3.1, 3 views, tris 15k (Alto gen v3, current) | $0.40 | 14,896 | 2,934 / 0 | no (+X) | 0.352 | 0.41 | 4 | 3 | Crisp facets. Grey-blue sheen on back and arms. |
| B | Tripo v3.1, front image only | $0.40 | 14,334 | 3,142 / 0 | no | 0.384 | 0.43 | 3 | 3 | Front fine. Back invented: the chest core is copied onto the back. Lightest. |
| C | Tripo v3.1, 4 views (right = mirror of left) | $0.40 | 14,848 | 2,700 / 0 | no | 0.351 | 0.42 | 4 | 3 | No visible gain over A, because the 4th view repeats the left. |
| D | Tripo H3.5, 4 views, forwardAxis -y, removeLighting | $0.50 | 14,468 | 3,726 / 0 | yes | 0.305 | 0.38 | 4 | 4 | Darkest, closest to the brief, no wash, faces front. Facets a little softer, blotchy gloss on the back. |
| E | Tripo v3.1, 4 views, smartLowPoly | $0.50 | 13,573 | 2,939 / 37 | no | 0.351 | 0.42 | 4 | 3 | Tidiest triangle layout and crisp front, but a blurry back and 37 holes left after the weld. |
| F | D + clean materials (flat charcoal, glow kept) | +$0 | 14,468 | (as D) | yes | n/a (flat) | 0.29 | 4 | 5 | Best read at app size and smallest file. Facets come from the mesh, glow lines from a mask of the generated texture. |
| G | Rodin Gen-2, 3 views, quad low, taPose | $0.40 | 15,012 | 1,744 / 0 | yes | 0.322 | 0.44 | 3 | 3 | Even quad grid, best for bending. But the body is smooth: the facets were only painted on. Iridescent back. |
| H | G + clean materials | +$0 | 15,012 | (as G) | yes | n/a (flat) | 0.25 | 2 | 3 | Shows G's smooth shape: the faceted crystal design is lost. |

Not run: Meshy 7.5 and Rodin with the 4th (uploaded) view. Both providers refused the uploaded right view (Runware media 366ef1f2). Tripo accepted it. Round 2 (TRELLIS.2, SAM 3D, Meshy 7.5) is in `round2/`.

## Findings

1. **Input views mostly matter for the back.** One image (B) gets the front right but invents the back. A mirrored 4th view (C) adds nothing over 3 views (A).
2. **Tripo H3.5 beats v3.1 at the same budget.** It faces front out of the box (`forwardAxis -y`), and `removeLighting` gives the dark charcoal of the brief without the iridescent wash. Alto's cleanup needed manual fixes for both. Cost is $0.10 more.
3. **Clean materials are the biggest visible win at app size.** They give a crisper read, a 25 to 40% smaller file, and no muddy texture, with almost no effort (`standardize.py --flat`).
4. **Rodin's quads are the cleanest topology, but it smooths faceted designs.** Use it for smooth characters that bend, not for crystal or low-poly styles.
5. **smartLowPoly** gives tidy triangles but a weaker back texture and leftover holes. Not worth it over H3.5.

## Recommendation

- Default for new tutors: Tripo H3.5, 3 or 4 real views, `forwardAxis -y`, `removeLighting true`, faceLimit about 15k, then clean materials in Blender (the F recipe).
- Smooth, bending characters: also try Rodin Gen-2 quad low and compare.
- Keep the front-only run for quick looks only.

## Update after round 2 (2026-12-13, 15:05)

Round 2 (`round2/RESULTS.md`) found Meshy 7.5 with the meshy-n1 texture (R3, 3 views) best out of the box.
Finalists side by side: `compare/finalists.png` (D, F, R3, and R3F = R3 with the clean-material recipe).

- R3 keeps the faceted crystal look, with matte facets, dark charcoal (lightness 0.225) and seams front and back. Its plain GLB is 0.62 MB with 25k tris, inside the 1 MB / 30k budget.
- R3F shows that Meshy's facets are mostly painted. With flat materials the body goes smooth, so do not use the clean recipe on Meshy output.
- Revised recommendation: **Meshy 7.5 N1, 3 views, texture kept as is** for the best look ($1.20 a run).
  **Tripo H3.5 + clean materials (F)** stays the budget option ($0.50, 0.29 MB) and suits flat-colour designs.
