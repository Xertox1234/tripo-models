---
name: Bradley Node Presets: how to use it
description: Using Bradley's geometry/shader node presets in Blender 5.3, and how his shield VFX is built
---
# Bradley Node Presets: how to use it

Researched 2026-12-15 (Will asked for usage guidance and the shield effect in the store promo). Sources: the 5.3 `.blend` from github.com/Gerstmann-Bradley/Bradley-Node-Presets, read with `bpy` 5.3.1; its `5.3/LOG 3.3.txt`; the three promo videos on extensions.blender.org; video descriptions and auto-captions from youtube.com/@bradleyanimation120 (about 1,000 videos). Summary and licence are in `addons.md`. Nothing here is tested on our characters yet.

## Getting the presets in
- **Remote asset library (what Will installed)**: Preferences > Get Extensions > Asset Libraries. Assets show in the Asset Browser and in the Add menu of the Geometry Nodes and Shader editors (catalogs "Bradley GN Presets" and "Bradley Shader Presets"). Drag one in to append it. [V]
- **The author does not recommend the remote library yet** [V README, video lut9wYLjDH0 "Remote Asset Library Release, but I Don't Encourage you to Use it yet"]: it is hard to set up, lacks features (Blender issue #161776), and assets downloaded for two Blender versions show up as duplicates. His alternative is his free **add-on** (ko-fi.com/s/533fca5ca9), which fetches the right preset file for your Blender version, keeps it updated, and has an "open folder of presets file" button in its preferences. If duplicates or missing updates show up, switch to the add-on. [V]
- Prefixes: `G_` geometry-node group, `S_` shader group, `T_` tool. A leading dot (`.G_World BG`) is a hidden helper. `Z..._` names are test trees, not presets. [V blend]
- **Breaking changes between Blender versions**: preset sockets change (5.3 deprecated Set Curve Tilt Alignment, Random Helices Distribution, Set Particle Parameters, Hair on Surface, Noise 3D, Voronoi 3D, S_Randomness). Files that **link** presets can break when Blender is upgraded, so **append**, don't link, in anything we keep. [V LOG 3.3, video L5EIkIQ57aM]

## Learning a preset fast
1. **The demo file is the library file.** The preset `.blend` is also the author's test scene: 100 objects with modifiers set up to show each preset (Edge Damage, Inertial Deformer on Suzanne, Exploded View, Camera Wiggler, Solidified Outline, Mirror, Paint Wave Solver, UV Deformer knit test and more), plus 30 demo materials (`ZA_..`, `ZSA_..`). Open it directly: from the add-on's folder button, or download `5.3/Bradley Preset@b5_3.blend` from the GitHub repo (6.7 MB). [V]
2. **Hover for tooltips**: 418 input sockets have descriptions (key ones: Proximity Falloff, Gradient Wipe, Hexagon Array). [V blend]
3. **Framed comments inside each group** explain the internals (casual shorthand, for his own use). [V video L5EIkIQ57aM]
4. **Recurring inputs**: `Decimal Shift` divides the value above it by 10^n, so 2 means /100; Blender's slider can't type precise small numbers, and this is his workaround. `Falloff` is always a 0-1 strength field (the C4D mograph idea), and most presets take or output one. `Animation` on falloffs blends from none (0) through normal (0.5) to full (1). [V tooltips, video rJ7ZLPAixv4]
5. **Tutorial index**: video titles say `[Tut]` (voiced), `[Noding]` (silent live build), `[Demo]` (show only). His **Geometry Nodes Beginners** series (P0-P17, Blender 5.0+) teaches nodes without presets. Preset-specific tutorials: Proximity Falloff (pK-N-AiYTfo), Directional Falloff (N4Gky9xLigI), Delay Falloff (essAVE14Ge4), Inertial Deformer (3bMXzN1st-c), Paint Wave Solver (slagBsGFyGE), Bend Deformer (nSjPwMAFFUU), Mirror Modifier (3mYzqq06JRQ), Value Precision (rJ7ZLPAixv4). Many project files are paid on Ko-fi. [V]
6. **Helper add-ons he uses** [V video 4ci5OfI7vDc]: his Voronoi Linker fork (lazy connect), Toggle Socket Visibility and Profiling Buddy (both on extensions.blender.org), his Geometry Nodes Execution Time add-on, and Node Wrangler (bundled; we should switch it on).

## The shield effect (promo video 1)
The bubble around Suzanne that bullets hit, with glowing rings spreading on impact and sparks bouncing off, is his **"Interactive Shielding VFX"** (Blender 4.1, presets 2.1). Full tutorial: youtube.com/watch?v=aGHTXawGzCg (43 min); his finished file is paid at ko-fi.com/s/6538525dfc. Frames: `kb/research/bradley_shield_promo.jpg`. An older, simpler version: **"Hexagon Shield Impact"** (e9RYdM6b5H4, Blender 3.1): a hex grid (`G_Hexagon Array`) lit by `G_Delay Falloff` from the hit point. How the 4.1 version is built [V transcript]:
1. **Emitter**: a grid parented to an empty. In a Simulation Zone, `G_Join Particles` + Points Distribute emit a few points every N frames; Set Position offsets them along their normal (velocity stored as an attribute).
2. **Impact unit (shader only)**: a UV sphere with `G_Store UVMap`. Its material: UV minus 0.5, x scaled by 2 (to undo the sphere's UV stretch), into a spherical Gradient Texture, then a mirrored Color Ramp to make a ring, mixed with Transparent BSDF + Emission (Alpha Blend), with noise on top. Animating the ramp makes the ring expand.
3. **Hit detection**: `G_Collision in Ray` (a Raycast with a hit margin, using the particle velocity) against a shield UV sphere. Points that hit are removed from the stream and re-joined as surface points, snapped onto the sphere.
4. **Rings at the hit points**: Instance on Points with the impact sphere, rotation aligned to the shield normal (Sample Nearest Surface), rotated 180° so it lies on the shell. Each hit's age (frame minus birth time) becomes a 0-1 attribute; the **Attribute node is set to Instancer**, and in the shader it drives ring scale (0.8 to 1, eased) and fade-out. Interpolate in the shader, not in geometry nodes. A white-noise ID per hit gives random colours.
5. **Shield material**: Layer Weight (Facing) into a Color Ramp as the mix factor, so the rim glows and the middle is transparent; Shade Smooth.
6. **Bullets and sparks**: capsules on the particles, `G_Align Rotation to Velocity`; on a hit, duplicated points get the stored hit normal as velocity, plus `G_Cumulative Force` gravity (-9.8) and size shrinking with age.
7. **Interactive**: the bullets aim at a target empty, leading it with `G_Temporal Object Info` velocity. Rings stay stuck to a moving shield through a "previous frame" Simulation Zone and Sample Index (a hand-made `G_Dynamic Surface Sampling`).
8. Rendered in EEVEE with bloom; the emission strength is high (about 35). [V]
In 5.3 most of these presets keep their names; `Set Particle Parameters` was replaced by `Join Particles`. [V LOG]

## Fit for us
- **Not exportable as-is**: it is a simulation plus custom shaders. glTF gets neither, so it cannot ship inside a tutor GLB. [I; see addons.md]
- **Learning Studio / mascot widget**: the same idea is cheap in three.js: a sphere with a fresnel rim, plus ring decals that expand from impact points with an age uniform, then our existing bloom. It could suit a "shield up" or "blocked" moment for a tutor. That is app work, not Blender work. [I]
- **Sellable models and store pages**: render the real effect in Blender (EEVEE, bloom) for promo clips, e.g. a robot pack with a shield-impact turntable. Check the licence of his paid project file before reusing it; the CC0 licence covers the presets, not necessarily his Ko-fi scenes. [I]
- To try first: open the 5.3 file and play the demo objects; follow the shield tutorial in 5.3 on a tutor GLB (Orb2 inside the bubble) and render a 3-second promo. [I]
