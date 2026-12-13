---
name: Blender cleanup (stage 6)
description: Lessons for cleaning a generated mesh in Blender 5.3: symmetry, reduction, facets, glow maps, MCP quirks
---
# Blender cleanup (stage 6)

Mined 2026-12-13 from CLAUDE.md, the slim-mesh skill and the NOTES.md of Orb, Alto, Joe and Shard2. `[T <character>]` = learned on that character; scripts named are in `characters/<name>/work/`. The skill (`.claude/skills/slim-mesh`) is the procedure; this note is the why.

## Order that works for a Meshy character [T joe, shard2]
`make_slim.py`: import `work/v1.glb` -> weld (Meshy N1 output closes to 0 open edges) -> mirror one half for exact symmetry -> mark sharp edges -> ground and centre (stand on z = 0, face -Y) -> textures to 1,024 px -> make an emission map from the painted glow -> save `work/<name>_slim.blend`. Keep every step in a script so it can be re-run (`rebuild.sh` on Shard ran the whole chain).

## Symmetry: mirror, don't fix by hand
- Generated limbs are often uneven. Joe's raw arms were twisted (one swung back, the other forward; mirror error 6.1%): mirroring the -X half onto +X made them even (symmetry 1.0). Shard2 too. Probe first (`probe_arms.py`) to pick the better half. [T joe, shard2]
- For concept images, `scripts/mirror_front.py` mirrors a front view about its centre before generation. [T alto]
- Mirror weights by nearest surface, not by topology. [T alto reviewer note]

## Reduction: Decimate vs Quad Remesher
- **Rigid parts (never bend): Decimate (collapse).** Orb's helmet: Decimate 0.15 held up; 0.09 looked crumpled and wavy. [T orb]
- **Quad Remesher breaks layered shells**: on Orb's helmet it broke shading where the glass and shell layers overlap. Use it only on a single deforming skin. Its output comes back unparented with the wrong transform: copy `matrix_world` from the source and re-parent; set `adapt_quad_count` False and give a target, or it ignores the target. [T orb]
- **Faceted Meshy characters: don't reduce at stage 6.** Joe (25,530 tris) and Shard2 (26,118) kept every triangle to keep facets; the size cut happens at export (decimate 0.65 to 0.7 with sharp edges re-marked; see export note). Faceted bodies split into many vertices at sharp edges, which is what makes the file big. [T joe, shard2]
- Spend triangles where people look (the head); take them from small parts. [T orb]
- Strays: generated or imported files can carry junk (Orb had a 2 m Icosphere). Ask before deleting. [T orb]

## Keeping facets crisp and curves smooth
- Faceted style: drop imported custom normals, mark edges sharper than 14 to 20 degrees as sharp, smooth faces elsewhere. Alto: 14 deg (6,897 of 22,344 edges); Joe and Shard2: 20 deg. [T alto, joe, shard2]
- Curved parts after Decimate: Data Transfer modifier (face corner data, custom normals, nearest face interpolated) from a hidden full-res copy, then **apply it**: a live Data Transfer makes the glTF exporter re-evaluate it every frame (minutes per export). `characters/orb/work/rebuild_v2.py`. [T orb]
- A normal map baked against normals you then drop will look wrong: recheck in the viewer. [T alto]

## Materials and glow
- Meshy N1 gives only a base colour (roughness 1, metallic 0); its glow lines are flat paint. Make an emission map from the base-colour pixels: Joe used value > 0.62 and saturation < 0.35 (8% of texels), strength 1.8; Shard2 used cyan + white-hot pixels (5.1%), strength 1.8. Check it in the three.js viewer with the app's bloom. [T joe, shard2]
- Meshy's facets and iridescent sheen are painted; don't swap in flat materials on Meshy output (the body goes smooth). Flat charcoal + glow-mask materials suit Tripo H3.5 output instead (`characters/bakeoff/work/standardize.py --flat`). [T bake-off]
- Textures at 1,024 px (2,048 only for a hero). [CLAUDE.md]

## Blender MCP and headless quirks [T]
- After `read_homefile`, importers need `bpy.context.temp_override(window=..., area=..., scene=..., view_layer=...)`.
- `rotation_euler` does nothing on glTF imports (they use quaternions): rotate through `matrix_world`. Raw Tripo v3.1 faces +X; Meshy faces -Y already.
- Run `check_character.py` headless in a shell, not through the MCP: it replaces the open scene. Contact-sheet renders need the GPU: run with the Claude Code sandbox off and check the sheet's timestamp (a crash at the render leaves the old sheet).
- When the MCP hangs, download files with curl via Desktop Commander instead of Python inside Blender.
- The Mac has 16 GB and swaps heavily: keep one Blender open and close big files.
- Type-check scripts with `npx pyright` (fake-bpy-module stubs). CLAUDE.md has the cast patterns.
- In the cloud sandbox, `pip install bpy` (5.3.1) runs headless Blender with Cycles CPU (no GPU/EEVEE/Workbench): `kb/tools_render_ortho.py` renders ortho front/left/back/right of a GLB in ~4 s. Useful for comparing generations without touching the Mac. [T 2026-12-13]
