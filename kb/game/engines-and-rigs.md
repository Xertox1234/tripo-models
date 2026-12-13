---
name: Engines, humanoid rigs and facial blendshapes
description: Export to Unity, Unreal, Godot; UE/Unity/Mixamo skeleton rules; ARKit 52 shapes
---
# Engines, rigs and faces

Read 2026-12-13. Engine docs move fast: re-check the version pages before a release.

## Export formats [V Fab formats; I engine habits]
| Engine | Ship | Notes |
|---|---|---|
| Unreal 5.x | FBX (or a UE project zip for Fab's UE format) | Fab's UE format needs a zipped project with one `Content/<Pack>` folder, Config, `.uproject`, no redirectors, ≤15 GB [V Fab]. Normal maps DirectX (green flipped). Scale: Blender metres export at 1.0 with "Apply Unit". |
| Unity 6 | FBX + PNG textures (or a `.unitypackage`) | Humanoid rig via Avatar mapping; skin weights default to 4 per vertex [V Unity]. Normal maps OpenGL. Unity Asset Store rules apply for the Unity format on Fab [V Fab]. |
| Godot 4 | glTF 2.0 (`.glb`) or the `.blend` itself | Godot imports `.blend` files directly [C]. Has a humanoid SkeletonProfile + BoneMap retargeting in the import dialog [V docs page exists; details I]. |
| Web / three.js | glTF 2.0 | Our tutor pipeline (`kb/export/web-and-app.md`). |
Blender's bundled FBX exporter has limits with animation; Auto-Rig Pro's Game Engine export (owned) writes engine-clean FBX/glTF with the right axes, root bone and naming. Better FBX ($25) is an alternative [C].

## Humanoid skeleton conventions
**Unreal (Epic Skeleton / UE5 Mannequin)**: `root` → `pelvis` → `spine_01..05` → `neck_01..02` → `head`; `clavicle_l/r`, `upperarm_l`, `lowerarm_l`, `hand_l`, fingers `thumb_01_l` … `pinky_03_l`; `thigh_l`, `calf_l`, `foot_l`, `ball_l`; plus `ik_foot_root`, `ik_hand_root`, `ik_hand_gun` and twist bones. For a Fab character rigged to the Epic Skeleton: A-pose, **no bones moved or renamed**, extra child bones allowed if documented, IK bones included, and the Third Person Template animations shown in an overview map [V Fab].
- UE's IK Retargeter + Auto Retargeting recognises UE4/UE5 Mannequins and MetaHumans as templates; names need not match exactly; spine/neck chains can differ in count [V UE 5.9].
**Unity Humanoid**: at least 15 required bones (hips, spine, chest optional, neck optional, head, upper/lower arm, hand, upper/lower leg, foot), mapped by the Avatar; T-pose is the default pose expected ("Enforce T-Pose" fixes others); name bones clearly (`LeftArm`, `RightForearm`) [V Unity 6]. Any reasonable humanoid rig maps; fingers and toes optional.
**Mixamo**: upload FBX (embed media) or OBJ/zip; auto-rigger places markers at chin, wrists, elbows, knees, groin; an already-rigged FBX is mapped automatically [V Adobe]. Output bones are `mixamorig:Hips` etc. Mixamo animations are free to use in projects but a buyer expects *your* clips, not repackaged Mixamo ones [I licence: check before selling any Mixamo-derived clip].
**Practical rule**: rig with Auto-Rig Pro, export with its "Humanoid" (Unity) or "Universal/UE Mannequin" naming preset [I preset names: check in ARP 3.79], and offer both an Epic-Skeleton FBX and a generic humanoid FBX.

Non-humanoids (Shard is a quadruped): no engine standard; ship your own skeleton with all animations, document root and forward axis [V Fab non-Epic: "at least idle, jump cycle, walk, and run"].

## Facial blendshapes
- **ARKit 52** is the de facto standard (iPhone face capture, Live Link Face, Unity Live Capture, many VTuber tools). Names, exactly [V Apple]:
  eyes: `eyeBlinkLeft/Right`, `eyeLookDownLeft/Right`, `eyeLookInLeft/Right`, `eyeLookOutLeft/Right`, `eyeLookUpLeft/Right`, `eyeSquintLeft/Right`, `eyeWideLeft/Right` (14);
  jaw: `jawForward`, `jawLeft`, `jawRight`, `jawOpen` (4);
  mouth: `mouthClose`, `mouthFunnel`, `mouthPucker`, `mouthLeft`, `mouthRight`, `mouthSmileLeft/Right`, `mouthFrownLeft/Right`, `mouthDimpleLeft/Right`, `mouthStretchLeft/Right`, `mouthRollLower`, `mouthRollUpper`, `mouthShrugLower`, `mouthShrugUpper`, `mouthPressLeft/Right`, `mouthLowerDownLeft/Right`, `mouthUpperUpLeft/Right` (23);
  brows/cheeks/nose: `browDownLeft/Right`, `browInnerUp`, `browOuterUpLeft/Right`, `cheekPuff`, `cheekSquintLeft/Right`, `noseSneerLeft/Right` (10);
  `tongueOut` (1). Left/right are the face's own sides.
- Apple notes a cartoon can use only `jawOpen`, `eyeBlinkLeft`, `eyeBlinkRight` [V Apple]. A sensible small set for stylised sales: those 3 + visemes (below) + smile/frown.
- **Visemes** for lip sync: Oculus/Meta 15 (`sil, PP, FF, TH, DD, kk, CH, SS, nn, RR, aa, E, ih, oh, ou`) are what VRChat and many lip-sync tools expect [C].
- Screen-face robots (our tutors) don't need blendshapes; they swap face textures. For a game pack, offer the face as a texture atlas plus a tiny script, or as shape keys on a real face mesh.
- Faceit (paid) generates the 52 ARKit shapes semi-automatically from a rigged face (see `kb/blender/addons.md`).
- glTF carries morph targets (three.js, Godot); FBX carries blendshapes (Unity, Unreal). Keep shape-key names identical across both.
