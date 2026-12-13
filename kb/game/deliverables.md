---
name: What buyers expect in a game character pack
description: Deliverables, file layout, listing facts and a pre-sale checklist for game characters
---
# Deliverables for a game character listing

Read 2026-12-13. Pairs with `kb/market/` (demand, licensing, AI disclosure).

## Fab minimums for characters [V Fab asset format requirements]
- At least **one high-quality game-ready full character** (or 5 arms-only first-person sets).
- Rigged to the **Epic Skeleton** (A-pose, no bones moved or renamed, IK bones present, Third Person Template animations laid out in an overview map) **or** with a full Control Rig **or** with a full custom animation set; non-Epic rigs need at least **idle, jump cycle, walk, run**.
- **10+ unique animations** for animated characters, with a way to preview them on the product page.
- An **overview map** (UE format). Textures power of two, max 8192, recommended max 4096; material instances.
- UEFN: scale to the MetaHuman skeleton, unweighted IK joints, physics asset, proper LODs, state which LODs are included.
- AI-generated content must be labelled "Created with AI" [V Fab AI page, see `kb/market/licensing.md`].

## What a good pack contains [C, from top listings; I for our choices]
- `Meshes/`: `CharacterName.fbx` (skeletal mesh + LODs), `CharacterName.glb`, optional `.blend` source.
- `Textures/`: `T_Name_BaseColor`, `T_Name_Normal` (say OpenGL or DirectX), `T_Name_ORM`, `T_Name_Emissive`, at 2K (stylised) or 4K; PNG or TGA.
- `Animations/`: one FBX per clip or one FBX with named takes; root motion stated.
- `Docs/README`: triangle and vertex counts per LOD, texture sizes and count, material count, bone count, skeleton type, pose (A or T), scale, forward axis, engine versions tested, list of animations with frame counts and loop flags, shape-key list, licence and the AI disclosure.
- Previews: turntable (front/side/back), wireframe shot, UV layout shot, texture-set sheet, a GIF or video of each animation, an in-engine screenshot. Buyers distrust AI models without wireframes [C 404 Media / CGTrader threads].

## Listing facts to state (CGTrader, Fab and Unity all have fields for these) [V Fab; C others]
Polygons/triangles, vertices, rigged yes/no, animated yes/no (count), LODs, PBR yes/no, texture resolution, UV mapped/unwrapped/overlapping, formats, game-ready flag, low-poly flag, AI flag.

## Pre-sale checklist (game) [I, extends kb/qa/checks.md]
- [ ] Imports cleanly in UE 5.x, Unity 6 and Godot 4 at the right scale and facing; humanoid maps green in Unity's Avatar; UE IK Retargeter auto-maps to the Mannequin.
- [ ] No non-manifold or zero-area faces; no overlapping UVs except mirrored; normals unified; no ngons in the source.
- [ ] ≤4 bone influences per vertex; weights normalised; no stray vertex groups.
- [ ] Every clip loops cleanly where it should; no foot sliding on walk/run in place.
- [ ] LOD triangle counts roughly halve each level; silhouettes hold.
- [ ] Texture sizes power of two; normal map convention named.
- [ ] Naming consistent; no hidden objects; one material per part type.
- [ ] Wireframe, UV and turntable previews made; README filled in; AI disclosure included.
