# Mesh overlap check (2026-12-14) [T]

Tool: `scripts/mesh_overlap.py` (no add-on; replaces the dead Mesh Utils idea). Also runs inside
`scripts/check_character.py` for every mesh up to 200k tris; fields go on each object in report.json.

`Blender -b --factory-startup -P scripts/mesh_overlap.py -- MODEL [--json OUT] [--render OUT.png]`

## How it works
- Welds glTF UV-seam duplicate vertices first (remove_doubles 1e-5 x height). Without the weld,
  every Meshy GLB showed ~3% false "crossing" faces along UV seams.
- Crossing faces: `BVHTree.FromBMesh(bm).overlap(itself)`, ignoring pairs that share a vertex.
- Hidden faces: 12 hemisphere rays from each face centre (offset 1e-4 x h, reach 0.6 x h);
  hidden if every ray hits. These are faces buried inside the body (wasted tris, z-fighting risk).
- Render: crossing faces red, hidden faces blue, front/side/back, Workbench x-ray.
- Warnings in check_character: crossing area > 0.5% or hidden area > 1.0% per mesh.

## Results
| Model | Crossing faces (area) | Hidden faces (area) |
|---|---|---|
| Synthetic: 2 crossing cubes + cube inside | 12 (49%) | 10 (13.4%) |
| Alto2 Meshy v1.glb raw | 5 (0.01%) | 72 (0.06%) |
| Shard2 raw | 0 | 4 |
| Joe raw | 0 | 24 (0.01%) |
| Orb2 raw | 0 | 184 (0.24%) |
| Tripo bakeoff A / D | 0 / 57 (0.04%) | 0 / 167 (0.09%) |
| Shipped web: Shard2 / Alto2 / Joe / Orb2 body | 0 / 0 / 0 / 0 | 5 / 33 / 18 / 262 (0.62%) |
| Old Orb v3 web (hand-built parts) | Shin/Leg/Forearm 19-36%, Torso 7.8%, HeadShell 1.7% | 0.3% |

## Verdict
- Meshy 7.5 meshes are clean; on them the check is a guard, not a fixer. No shipped tutor warns.
- It catches kitbashed or joined-primitive parts (old Orb's limbs are overlapping primitives
  joined into one mesh: harmless when rigid, a problem if deformed or remeshed).
- Use it after any join, boolean, mirror or hand-modelled add-on part, and on non-Meshy inputs.
