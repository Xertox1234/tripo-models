---
name: Sculta: what it is and where it fits
description: Sculta (pure-Rust headless 3D modeller for AI agents): scope, limits, fit with our pipeline
---
# Sculta

Researched 2026-12-15 (Will asked). Sources: github.com/wrong-nebula/sculta (README, ROADMAP.md, docs/reference/language-and-formats.md, read at commit of 2026-12-15, v0.4.7 released, 0.4.8-dev on main), npm `sculta-3d`, tympanus.net/codrops/discover/sculta. Companion: github.com/wrong-nebula/bonedry. Not tested hands-on yet (see "Test plan").

## What it is
- A headless, scriptable 3D **solid/CAD-style modeller**, not a GUI app and not a sculpting tool. You write a short script in its own language, `Sculta-Pipe` (`box(4,2,0.4) | bevel(...) | cut(cyl(...))`), and it builds a watertight mesh. [V README]
- Made for AI agents: CLI, ~0.8 MB WASM npm package `sculta-3d`, and a 4-tool MCP server (`eval`, `inspect`, `tx`, `export`). Claude Code can drive it directly. [V]
- Pitched as a replacement for **headless Blender scripting (bpy)** for procedural modelling. Its own benchmarks claim ~80x faster start, 3.5x fewer tokens, 95-100% vs 79% task pass rate. These are the project's own numbers, not an independent audit. [C codrops]
- Ops: booleans, bevel, shell, Catmull-Clark subsurf, voxel remesh, QEM `decimate`, pipe/loft/sweep/thread, `text3d`, linear/radial patterns, LSCM `unwrap()`, built-in zero-GPU 4-view PNG renderer, SVG blueprints, clearance/lint checks. [V]
- Formats: imports `.glb/.obj/.stl`; exports `.glb`, `.step`, `.3mf`, `.stl`, `.obj`, `.svg`, `.png`, and `.blend` via an optional local Blender bridge. [V]
- Licence GPL-3.0-or-later (the tool; models you make with it are yours). Maker: "wrong.systems"/Nebula. Very new (Dec 2026), ~28k GitHub stars in weeks and many clones, so expect fast change and hype. Older name in companion docs: "Forma". [V/C]

## Limits that matter for us
- **GLB round trip drops**: skeletons, skin weights, morph targets, **animations**, normal / metallic-roughness / occlusion maps, extra UV sets. Keeps triangles, base-colour and emissive images on UV0, vertex colours, PBR factors. Normals are recomputed. [V language-and-formats.md]
- Import budget: 32 MB file, 200,000 faces. Our raw Meshy Orb2 (`orb2/gen/a_posenone.glb`) is 25,000 tris with one base-colour image, so it would load. Our shipped tutor (`orb2/export/app/orb.glb`, 2 skins, 10 clips) would lose its rig and clips. [V + our GLB stats]
- Out of scope by design: organic sculpting, rigging, skinning, shape keys, animation, texture painting, baking. Docs say hand those to Blender. [V ROADMAP, docs]
- Quad retopology is "later/deferred". No help for our Quad Remesher step. [V ROADMAP]

## Fit with our pipeline [I]
- **Does not replace** any stage of NB3 -> Meshy -> Blender cleanup -> ARP rig -> clips -> face -> export. Characters are organic AI meshes; Sculta is for parametric hard-surface parts.
- **Could help with**:
  1. Hard-surface **accessories and props** made by Claude from a script: display plinths, name plates, antennae, visor frames, rocket nozzles, badges with `text3d`. Export GLB, join in Blender before rigging. Cheap, repeatable, no Meshy credits.
  2. **Sellable-product extras**: matching bases/stands for a robot pack, or 3D-print versions. `sculta-print` (opt-in crate) runs printability checks and `.3mf`/`.step` export, if figurines ever become a product.
  3. **Browser/mascot widget**: the WASM build can make simple geometry live in a web page (e.g. a stand or UI props). Low value; the characters themselves still come from Blender.
- Our existing Blender script stages already do decimate, previews and review sheets, so Sculta's renderer and decimate add little.
- **BoneDry** (same maker, rigging/animation engine) claims auto skinning and IK from a GLB. Untested; our ARP + clip templates already work. Only worth a look for procedural mechanical rigs.

## Test plan (not run)
1. `npm i sculta-3d` in a scratch folder (WASM; the CLI blocks filesystem `load()`, so use the JS API `session.insertAsset()` or the MCP server).
2. Load `orb2/gen/a_posenone.glb`, render a quad PNG, export GLB; check texture, size, normals in Blender.
3. Script a plinth with a glowing ring and a `text3d` name plate; time it and check it imports cleanly into Blender 5.3.
Don't use the `curl | sh` installer or the "paste this into your agent" setup line in the README; install from npm or a pinned release.
