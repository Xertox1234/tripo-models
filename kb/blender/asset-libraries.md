---
name: Remote asset libraries (Poly Haven, ambientCG, Cartesian Caramel)
description: What the installed CC0 remote asset libraries hold, sizes, and where each fits our pipeline
---
# Remote asset libraries

Checked 2026-12-15 (Will picked this after the Bradley review). Read from each library's manifest in `~/Library/Application Support/Blender/5.3/extensions/blender_org/` and its asset index on `cdn.extensions.blender.org/asset-libraries/<slug>/_v1/` (`asset-index.json` plus `assets-0000N.json`, which list every asset, its type, file and size). Nothing appended or tested on a character yet. Bradley Node Presets: `bradley-node-presets.md`.

## How remote libraries behave [V]
- The extension folder holds only `blender_manifest.toml`. Asset `.blend` files download on first use into **`~/Library/Caches/Blender/remote-assets/<hash>/`** (about 9 MB there on 2026-12-15, so little has been pulled yet). A script can `bpy.data.libraries.load()` a cached file once it is there.
- Each asset declares `bl_versions`; all three libraries below work on 5.3.
- Store caution: asset-library content is not reviewed by Blender. These three are data only, CC0, from well-known publishers [V store pages, manifests].
- **Disk**: the Mac had 19 GB free on 2026-12-15. Poly Haven's demo scenes are 1.2-2.4 GB each; don't pull them casually.

## Poly Haven Lite (Greg Zaal / Poly Haven)
304 assets, 16.3 GB in all, every one **CC0** ("CC0 - Public Domain"), Blender 5.2+ [V index].
| Type | Count | File size (min / median / max) | Examples |
|---|---|---|---|
| Models (collections) | 185 | 3 / 14 / 298 MB | workshop tools, garden and garage props, rocks, plants, barrels, boombox, laptop, chess set |
| Materials | 61 | 15 / 21 / 46 MB | metal plate, rust, concrete, rock, 20+ moon/regolith surfaces, leather, velvet |
| HDRIs (worlds) | 53 | 11 / 22 / 27 MB | **studios**: Studio Small 09, Brown Photostudio 02, Ferndale Studio 12; skies, streets, interiors |
| Demo scenes | 5 | 1.2 / 1.9 / 2.4 GB | The Shed, Lunar Landscape, The Hidden Alley, Namaqualand, A Verdant Trail |
Catalogs: HDRIs by setting, Models by category, Textures by material. Texture resolution is not stated in the index; the material files' sizes suggest 2K or more [I].

## ambientCG Lite (Lennart Demes / ambientCG)
4,879 assets, 17.1 GB in all, every one **CC0**, Blender 4.2-5.1+ [V index].
- **Materials (4,409)**: almost all **1K JPG**, each in two versions (`_NORMAL` for normal-mapped surfaces, `_DISPLACEMENT` for real displacement), so about 2,200 distinct surfaces. Largest groups: tiles, paving, ground, bricks, wood, **metal (202), painted metal, metal plates, diamond plate, corrugated steel, plastic (50), rust, surface imperfections (40), fingerprints, smear, leaking**.
- **HDRIs (436)**: day, evening, morning, night skies, and indoor environments.
- **Models (34)**: low-quality food scans (fruit, bread, pastries) at 1K.
- Files: 1.4 / 6.5 / 12.9 MB (min / median / max).
1K JPG is a good size for web work.

## Cartesian Caramel's Everyday Nodes
17 geometry-node groups in one 5 MB file, **CC0**, Blender 5.2+ [V index]. The repo name says "test-v1", so it is a small personal set, not a big library [V]. Groups: Bevel Mesh Basic (clamp, harden normals), Solid Extrude, Normal Displace, Surface Deform Basic, Curve to Mesh UV, Curve Vectors / Set Curve Vectors, Seams from UV, **SDF Mesh Field** (distance and normal to a mesh as fields), **SDF Collision**, Relax Points, Point Grid 3D, Geometry Velocity, Velocity Step, Particle Simulation Basic, Simulation Wrapper (closure-based), Ease Functions.

## Fit for our pipeline [I unless marked]
- **Review sheets and store renders (best use)**: Poly Haven's studio HDRIs give consistent, real lighting for review sheets and product shots. A matching three.js environment map could make the app look like the renders; the app's lighting is in learning_studio, not here.
- **Robot surfaces for sellable models**: ambientCG metal, painted metal, plates, plastic and the wear overlays (surface imperfections, fingerprints, smear, rust, leaking), baked into a character's base colour or roughness. Pairs with Bradley's `G_Edge Damage`. Bake into the existing texture so a tutor's GLB doesn't grow.
- **Tutors today**: no change. Meshy already gives the colour texture, and an extra detail normal map would cost bytes against the 1 MB budget.
- **Scene dressing for promos**: Poly Haven props (workshop, garage, lunar ground) as backdrops for a robot pack's store clips. Shipping their models inside a paid pack is legal under CC0, but marketplaces may reject resold free assets, so use them only as backdrops [I; check each store's rules].
- **Cartesian Caramel**: `SDF Mesh Field` could give a node-based body-overlap view next to our `scripts/mesh_overlap.py`; `Seams from UV` helps with UV checks. Low priority.
