# Moveset Free 1.3.14 on Joe (2026-12-13)

**Setup.** Moveset was installed from the extensions.blender.org archive (sha256 checked) into the `user_default` repo with `bpy.ops.extensions.package_install_files(..., enable_on_install=True)`, in the live Blender 5.3. Joe's `JoeRig` and `JoeBody` were appended from a copy of `characters/joe/work/joe_clips.blend` into a temporary scene. Joe's files were not changed, and the scene and every new datablock were removed afterwards.

## Steps and results [T]

| Step | Call | Result |
|---|---|---|
| Recognise the rig | `retarget.detect(arm)` | **Wrong:** `rigify`, because Joe's names (`upper_arm.L`, `thigh.L`) look like a Rigify metarig. |
| Bone map | `bpy.ops.gait.map_guess()` then `gait.map_use(on=True)` | All 17 needed bones found (no toes or fingers); `detect` becomes `custom`. **Always do this for our custom rigs.** |
| Character | `bpy.ops.gait.create()` | FINISHED |
| Animations | `bpy.ops.gait.anim_add(item="act|<name>")` (63 library items: packs `pack|…`, actions `act|…`) | FINISHED for 6 |
| Bake | `bpy.ops.gait.bake_one()` for the current `scene.gait.mode` (set `mode="idle"` / `"walk"` for those) | 8 Actions in 1.4 s: idle_normal 192 f, walk_normal 24 f, fist_pump 61, peace_sign 61, heart_hands 72, dance_clap 96, dance_sway 96, flex_muscles 72 |
| Export | `bpy.ops.gait.export_anim(filepath=..., fmt="GLB")` | GLB with all 18 Actions on the rig (Joe's 10 + 8 new), 3.75 MB before optimize (work body, 25k tris) |

All calls ran under `temp_override(window, area, region, scene, view_layer, active_object=arm)`; none needs the mouse.

## How the poses look (sheet_a.jpg, sheet_b.jpg: 3 frames each)

Rows of sheet_a: idle, walk, fist_pump, peace_sign. Rows of sheet_b: heart_hands, dance_clap, dance_sway, flex_muscles.

- **Good on Joe:** idle, walk, fist_pump, dance_sway, flex_muscles. The proportions transfer (short legs, long arms) with no broken limbs.
- **Weak:** peace_sign reads as a salute and heart_hands ends with the hands behind the head, because Joe has **no finger bones**. dance_clap's raised arms pass close to the head.
- **Not checked:** skin deformation close up, the clips in the tutor viewer, and how the clips look after `optimize.sh`.

## Verdict

Moveset works fully from a script on a custom rig, once the bone map is set by hand. It is a fast source of **extra** clips (celebrations, dances, walk) for humanoid tutors. It does not make the seven standard clips (no wave, nod, think, point), so stage 8 still makes those. Prefer emotes that need no fingers.
