---
name: Rigging and clips (stages 7-8)
description: Which rig to use, head and neck setup, weights, clip list and how clips were made for each tutor
---
# Rigging and clips (stages 7 and 8)

Mined 2026-12-13 from the rig-character and animate-clips skills and the NOTES.md of Orb, Alto, Joe and Shard2.

## Which rig
- **Rigid robot** (Orb): simple armature, every part parented to a bone (`parent_set(type="BONE", keep_transform=True)`), no weights. Cheapest. After optimize the web file has 0 bones (clips move nodes); that's expected. [T orb]
- **Bending body: a lean custom rig made by script, not Auto-Rig Pro.** Every skinned tutor so far used one: AltoRig 23 bones, JoeRig 20, ShardRig 30. The skill still names Auto-Rig Pro (installed, licensed) for bending bodies; in practice a scripted rig (`work/make_rig.py`) with automatic heat weights was faster to control and to re-run. Use ARP when retargeting library animation onto a humanoid (its Remap). [T alto, joe, shard2]
- Budget: under 60 bones; no face bones (the face is a screen); no finger or ear bones unless a clip needs them. Name bones with `.L`/`.R`. Rest pose = the A-pose of the model, on z = 0, facing -Y.
- Meshy's Rigging API (biped/quadruped, outside Runware) is untested and gives a generic skeleton; our clips and app expect our own bone names. [I]

- **Rig templates (2026-12-14)**: `[rig] template = "biped" | "quadruped"` places the bones from
  landmarks probed on a voxel copy of the body (scripts/stages/rig_templates.py, README "Rig
  templates"). On the four shipped tutors it lands within a mean 2-3.7% of height of the hand-placed
  joints and all 41 clips pass their checks on the template rigs. Start a new character from the
  template, check the pose test and review sheet, and freeze/tune via work/<file>_template_bones.toml.
  Fitted on 3 bipeds and 1 quadruped: expect to adjust a new body type (long tail, wings, no neck). [T]

## Weights
- Heat weights, then limit to 4 influences and normalise (glTF keeps 4). [skill]
- Fix-ups that recurred [T]:
  - legs fade out above the hips/belly (Joe: z 0.40 to 0.50; Alto: 0.18 to 0.27), otherwise a leg lift dents the belly;
  - neck/head weight beyond the neck's width goes to the chest, so shoulder tops stay put in a head turn (Joe);
  - ease the skull onto the head over a band (Joe: z 1.28 to 1.42); a hard step tore a crease behind the ear in a turn;
  - tail weights in front of the tail root go to the hips (Alto).
- **Heat weighting fails on self-intersecting meshes** (Shard2's ruff facets left every vertex unweighted): weight a voxel-remeshed proxy (0.006 m) and copy with Data Transfer (POLYINTERP_NEAREST). [T shard2]
- Copy weights to added parts (FaceScreen visor, ShardStar) from the nearest body vertex. [T shard2, alto]
- Facet edges fold at joints; expect it and check the pose test. Seams that cross knees and hocks may stretch. [T alto, shard2]

## Head and neck (what Will cares about)
- "Good head movement is what matters" (Will on Joe). Put the head pivot at the base of the skull (Joe z 1.30, head low between the shoulders), neck 1.16 to 1.30. Characters with almost no neck (Alto) nod with head plus a little neck and chest. [T joe, alto]
- Pose test every rig: `work/pose_test.py` rows rest, nod, head turn, tilt up, wave (and leg lift, crouch for quadrupeds) -> `inspect/rig/pose_test.png`. Turn bones about world axes in tests to avoid roll confusion. [T]
- Arm bones on AltoRig are mirrored: the same local turn gives mirrored motion. Writing poses as world-axis turns converted to each bone's local quaternion avoids roll problems (Alto's make_clips). [T alto]

## Clips
- Standard set, exact names (the app plays by name): `idle`, `wave`, `think`, `point`, `nod`, `happy_hop`, `turn_point_up`. Extras per character: Joe chest_tap, knuckle_lean, shrug (10 total); Alto sit_listen, cheer, stretch_yawn; Shard tail_swirl, curl_rest, sit_listen, ear_flick (11). The app maps reactions to clips per tutor (Joe: cheer = chest_tap, no = shrug). [T]
- One action per clip on its own muted NLA track of the same name; idle active at the end; export with `export_animation_mode="ACTIONS"`. Idle loops seamlessly; one-shots start and end near rest. 24 fps. [skill, T]
- Clips are made by script (`work/make_clips.py`), adapted from the previous character's: Joe's came from Alto's; Shard2 ran the old Shard's script unchanged because it was **scaled to the old Shard's height** (0.923 m) and kept the same bone names. Scale a rebuild to its predecessor to reuse rig layout, clips and camera views. [T shard2]
- Keep hands and raised arms visible from the front. A raised arm hid behind Orb's helmet (145 to 160 deg vanished); a 65 deg turn hid Alto's arm behind the head, so turn_point_up uses ~34 to 38 deg. Joe's think fist covered an eye at first. [T orb, alto, joe]
- Short legs: steps and hops come from hips and root (Alto). Small hops: Joe's happy_hop is a 6 cm bounce. [T]
- Preview every clip as a strip of frames (`work/preview_clips.py`, ortho, `--grey` shows folds) and get Will's approval before the face stage. Compare each clip's first sample with rest to catch pops. [T]
- Lip sync: planned with HeadAudio in Learning Studio (todo 044), driven from audio at runtime, not baked clips. Status not verified here. [I]
