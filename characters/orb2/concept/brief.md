# Orb (orb2) brief
Status: approved 2026-12-13 (Will answered the interview: dark red glow, legs, keep chibi build only, personality and extras as suggested)
Summary: Orb reimagined to Joe's standard: the same small big-helmet robot kid, rebuilt in the faceted, glow-seam style that Joe, Shard and Alto share.
Role and personality: friendly, curious beginner's buddy; the youngest-feeling of the tutors (assumed, from the old Orb's chibi proportions).
Body type and rig: bending biped robot, one skinned Meshy mesh with a lean custom rig like AltoRig (~20-23 bones). Old Orb's rigid 25-bone parts are not reused (assumed).
Face: screen face. Matte black FaceScreen visor (Joe/Shard/Alto style), blank in the concept views (eyes removed by NB3 edits), eyes drawn by the tutor at runtime.
Style and colours: chibi proportions kept from the old Orb (helmet head about half the height, round helmet with ear discs, small body, stubby boots). New: faceted armour plates and thin glowing seam lines like the family; two-tone gunmetal shell with a lighter panel (assumed); glow deep crimson red (#C41E3A) (Will).
References:
  - old Orb (characters/orb, export/orb_web.glb): identity, proportions, helmet with ear discs.
  - Joe front (Runware 6379b62d-...): quality standard.
  - new Shard and new Alto concepts: family style (faceted plates, glow seams, visor rim).
Must-have clips and poses: idle, wave, think, point, nod, happy_hop, turn_point_up, plus 3 extras cheer, spin, no (assumed; the app's orb entry already asks for no, cheer, spin and boost; boost can map to happy_hop).
Avoid: glossy layered glass helmet (broke Quad Remesher and decimation); copying another tutor's glow colour; Alto's chest hexagon and bands leaking in.
Commercial use: yes, may be sold later (NB3 and Meshy outputs allow it).
Budgets: from CLAUDE.md (under 1 MB plain GLB, ~25k tris).
Open questions: none. Will: keep only the chibi build from the old Orb; everything else is new.
App: Orb is already a tutor on learning_studio main (characters.ts `orb`, PRs 151, 155, 156, 157 merged). The new Orb replaces frontend/src/assets/tutor/orb.glb, orb.layout.json and orb-portrait.webp; update the clip map and views in characters.ts.
Chosen concept: (filled in after the 4 sample concepts)
