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

## How the poses look

**Correction 2026-12-14.** The first verdict below ("good on Joe") came from small front-view contact sheets and was wrong. In the tutor viewer Will found every raw clip unusable: palms twisted to face away from the body and ankles touching in every pose.

### What was wrong, measured [T]

Measured against Joe's own `idle` (`exp.py`-style probe; frame 11 of `idle_normal`):

| Problem | Raw bake | Cause |
|---|---|---|
| Arms twisted | upper arm, forearm and hand ~75° off his idle | Joe has no finger bones, so `map_guess` guessed the palm axis from the rest pose: `-x` / `x`. Testing every axis: `-z` on **both** hands matches (hands within 1°, upper arms 22°). |
| Ankles together | 0.12 m apart, his stance is 0.44 m | Moveset scales a human skeleton by leg length and places ankles at its human stance `width`. Joe measures far outside its ranges (hip width 0.58 vs 0.09, arms ~3x), so `measure()` dropped every value. Setting `build.leg_gap` to his ankle spacing gives 0.44 m. Feeding the raw measurements in changed nothing. |
| Feet and hips still off | feet turned ~21° in every clip, hips swing 22° in fist_pump | Same human skeleton. |
| Arms into the body | idle arms hang straight down into his wide torso; his own idle holds them out | Same. |

### Fix (`bake_all.py`, then `fix_clips.py`) [T]

1. `bake_all.py`: palm axis `-z` set by hand, `leg_gap` from his ankle spacing, bake the 8 clips, export.
2. `fix_clips.py`: rebuild every clip on Joe's own `idle`. Clips with no footwork (idle_normal, fist_pump, peace_sign, heart_hands, flex_muscles) take his idle's hips and legs; walk_normal, dance_clap and dance_sway keep their leg motion as an offset from his stance; arm motion is applied on top of his idle arms (`joe_idle0 @ mv_idle0^-1 @ mv(t)`, per bone, in `matrix_basis`).
3. `legs.py` measures hips and legs per frame against his idle: the five no-footwork clips are now 0° and under 0.5 cm off in every frame.

Optimized with `optimize.sh --plain`: 1.48 MB (18 clips), no validation errors. Viewer page: https://claude.ai/artifact/TE5Vh5rFzkGUemGa4DmDuJ

### How the fixed clips look (still frames in the tutor viewer)

- **Good:** idle_normal (his own stance), flex_muscles, dance_sway.
- **Usable:** dance_clap (hands clap over the head).
- **Weak:** fist_pump (the fist stops at chest height).
- **Unusable:** peace_sign (reads as a salute) and heart_hands (hands over the head): no finger bones.
- **Not checked:** walk_normal in motion, palms from the side, the hand-back from a gesture's end to his idle, skin deformation close up.

## Verdict

Moveset runs fully from a script on a custom rig, but it assumes **human proportions**. On a stylised body like Joe its raw bakes are unusable. It needs a hand-set palm axis (no finger bones), `leg_gap`, and a rebuild on the character's own idle. After that it gives a few extras (flex, sway, clap). It does not make the seven standard clips, and emotes that need fingers fail. For Joe it is not worth it over hand-made clips from `run.py clips`. Try it first on a character with human proportions and finger bones.

The old small sheets (sheet_a.jpg, sheet_b.jpg) show the raw bakes and should not be trusted for palms or stance.
