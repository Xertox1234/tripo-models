---
name: Game-ready character standards
description: Topology, retopo, UVs, PBR, baking, LODs and budgets for game characters
---
# Game-ready characters: the standards

Web tutors (Joe, Shard2) are one GLB with baked colour, rigid or lightly weighted parts, under 1 MB. A game character sold to other developers is judged by stricter, well-known rules. Read this before promising anything "game ready". Read 2026-12-13.

## What "game ready" means to a buyer [C, consensus of marketplace listings and guides]
1. Clean **quad-based topology** with edge loops where it bends (shoulders, elbows, knees, hips, fingers, mouth and eyes if the face moves). Triangulated on export is fine; the source is quads.
2. **Non-overlapping UVs** (except deliberate mirrored halves), even texel density, islands packed with padding.
3. **PBR texture set**: base colour, normal, and ORM (occlusion, roughness, metallic packed in R, G, B) or separate maps; emissive if it glows. Power-of-two sizes. [V Fab: powers of 2, max 8192, recommended max 4096]
4. A **low-poly mesh with a normal map baked from a high-poly** (or a clean mid-poly with no bake for stylised work).
5. **Real-world scale** (metres, 1 unit = 1 m in Blender; ~1.8 m for an adult human), feet on the origin, facing the engine's forward.
6. **Rigged** to a standard humanoid skeleton (see `engines-and-rigs.md`), skin weights with at most 4 influences per vertex for broad compatibility, and a **set of animations**.
7. **LODs** (at least 2 or 3 levels) or a clear statement that there are none. [V Fab UEFN rules: "state which LODs are included, even if it includes none"]
8. Clear **naming** of meshes, materials, bones and textures; no stray objects.

## Budgets (guides, not hard limits)
| Target | Character triangles (LOD0) | Textures | Bones |
|---|---|---|---|
| Mobile, many on screen | 300 to 3,000 [V Android: Armies soldiers ~360 tris] | one 512 to 1K set | 20 to 40 |
| Mobile hero | 5k to 15k [V Android: a robot at 11k] | one 1K to 2K set | up to 75 per mesh section on UE mobile [V UE] |
| PC/console stylised | 10k to 30k [V CGTrader help: "safe range" 10-30k] | 2K sets, 1 to 3 materials | 50 to 100 |
| PC/console realistic | 15-25k nude, 50-60k clothed [V CGTrader help] | 4K sets, body/head/clothes split | 70 to 200 (fingers, face) |
| Social VR (VRChat) | up to 20k (50k ceiling) [V CGTrader help] | | |
Mobile: keep any single mesh under 65,535 vertices (16-bit indices) and triangles above ~10 px on screen. [V Android]
Skin influences: engines clamp to 4 or 8 per vertex by platform; UE allows up to 12 with Unlimited Bone Influences. Ship 4 for safety. [V UE 5.9 docs]

## LODs [V Android, UE]
- Halve triangles per level (Android's rule): LOD0 100%, LOD1 50%, LOD2 25%, LOD3 ~12%.
- Unreal can generate skeletal LODs itself (Skeletal Mesh Reduction plugin) and can drop bones per LOD (fingers, face). Unity uses an LOD Group of separate meshes. So ship LOD meshes in the FBX (`_LOD0`, `_LOD1` suffixes) for Unity and Godot; Unreal buyers can regenerate.
- In Blender: Decimate (collapse) per level on a copy, keep the same armature and UV seams. Decimate beat Quad Remesher for rigid parts on Orb [T orb]. Free add-ons LODGen / LODify automate it [C].

## Topology and retopology
- Meshy 7.5 gives triangles (N1 forces triangles) or quads (`topology: quad`, FBX, with the `meshy-7` texture only) [V]. Meshy quads were clean but the meshy-7 texture was lighter and glossier on Alto [T bakeoff round 2].
- For deforming characters: retopologise the Meshy mesh. Quad Remesher (owned) gives quads in one click; guide it with edge-loop curves and a density map at joints and face. Then **transfer the texture** (bake from the Meshy mesh onto the new UVs, see below), and Data-Transfer custom normals if shading breaks [T orb v2].
- Quad Remesher broke shading where shells overlap (Orb glass over shell) [T orb]; split overlapping shells into separate objects first.
- Hand retopo (RetopoFlow, or Blender's snapping + PolyBuild) is for the face and hands when an expressive face is sold.
- Joints need 3 loops each (elbow, knee); shoulders need a loop around the deltoid; mouths and eyes need concentric loops if blendshapes are planned. [C standard practice]

## UVs
- Meshy's UVs are auto-generated islands, fine for baked colour, poor for painting or trim sheets [I from our renders].
- For sale: seams hidden (inside arms, under the jaw, back of the head), straightened islands for hard-surface parts, one texel density across the body (the face can be 1.5 to 2x), 8 to 16 px padding at 2K.
- Blender 5 has a good built-in packer; UVPackmaster 4 and Zen UV are faster and better (see `kb/blender/addons.md`).

## Baking high to low (the core game trick)
- High = Meshy's full-precision mesh (no remesh; millions of triangles) or the 25k textured mesh; Low = the retopologised mesh with clean UVs.
- Bake in Cycles "Selected to Active" with a cage or extrusion ~1-2 cm: normal (OpenGL for Unity/Godot/Blender, DirectX for Unreal; flip green), base colour (emit or diffuse colour only, no lighting), AO, and roughness/metallic if the source has them.
- N1 textures are base colour only [V]; roughness/metallic must be authored (flat values per material ID are fine for stylised robots) or come from a `meshy-7` + `pbr` run [V schema; I quality untested].
- Meshy's `lowPoly` option (meshy-7 only, +$0.40) returns a light mesh with a baked normal map and no colour [V]. A cheap LOD or a test of its quality is still to do [I].
- SimpleBake (paid) wraps all of this with channel packing (ORM) and batch export.

## Our route for a game character (proposed, untested end to end) [I]
NB3 4-view sheet → views (blank face if FaceScreen) → Meshy 7.5 (N1 for stylised; also try `meshy-7`+`pbr` and `topology: quad` FBX) → Blender: scale/facing → Quad Remesher retopo (quads, ~15-30k tris) → UVs (seams, pack) → bake colour+normal+AO from the Meshy mesh → author roughness/metal/emissive → Auto-Rig Pro rig with Unreal/Unity humanoid naming → weights (≤4 influences) → clips (idle, walk, run, jump at minimum) → shape keys if a face → LODs → export FBX (Unity/Unreal) + glTF (Godot/web) → engine import tests → listing. See `deliverables.md`.
