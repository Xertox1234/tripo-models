# shard

- Body type: creature, a bending quadruped (arctic fox): one skinned mesh, lean custom rig
  `ShardRig` (30 bones; see Decisions, stage 7).
- Face: screen
- Clips: idle, wave, think, point, nod, happy_hop, turn_point_up; extras tail_swirl, curl_rest,
  sit_listen, ear_flick
- Generator and settings used: Tripo v3.1 on Runware (`tripo:v3.1@0`), multiview, images in the
  order front B (89bdf094, unmirrored), left (8ead88ca), back (d502c10a), right (9a05ecd6);
  textureQuality detailed, textureAlignment original_image, texture + pbr on.
  - `gen/v1.fbx`, `gen/v2.fbx`: quad true, faceLimit 10000, FBX; task d9a9b93f, seeds 1874517 and
    1874518, $0.45 each. 19,252 and 18,832 tris.
  - `gen/v3.glb`: triangles, faceLimit 15000, GLB; task b821c018, seed 10125681, $0.40. 14,872 tris.
  - All three come out facing +X (sideways) and centred on the origin, with 4,096 px textures.
- Decisions:
  - 2026-12-12: brief approved (`concept/brief.md`). Commercial use: yes, so check generator
    licences; references are mood only. Hand Learning Studio a `--plain` export.
  - 2026-12-12: concept 2 (angular crystal) picked; details in `concept/brief.md`.
  - 2026-12-12: picked gen v2 (quads, 18,832 tris), copied to `work/v2.fbx`: an even quad grid
    skins well on a bending body, and it has a little more iridescence than v1. v3 (triangles) had
    real flat facets but long thin triangles that would crease.
  - 2026-12-12: stage 5 check of `work/v2.fbx` (`inspect/work/`), reviewer FAIL as expected for a
    raw generation. To fix: rotate so the head points -Y and raise by 0.463 m (stage 6); textures to
    1,024 (stage 10); rig, clips, FaceScreen (7 to 9). Watch: the face plate may have modelled eye
    rims (two loops on the head in the top wireframe), which would hurt the screen face; check the
    front column after rotation. Painted seams may blur at 1,024 px; the material renders lighter
    than the brief's charcoal.
  - 2026-12-12: glow rework (row 6 reopened again). The person rejected the flat cyan fill below:
    "There is no actual glow. It looks like pixelated paint that's in poor condition", then picked
    option B (hot core) from `work/glow/glow_options.png` and added "hot core but maybe don't fill
    the entire ear". fix_material.py was rewritten: the glow is a soft matte (continuous cyan-ness
    on the 4,096 px map, area-averaged), smoothed over the surface in 3D on a voxel grid (the atlas
    is hundreds of small charts, so UV-space blurs stop at chart borders), with a baked 8 mm halo,
    emission strength 1.8 (KHR_materials_emissive_strength; survives optimize.sh, three.js reads
    it), near-black base under the light, and the ear glow pulled in from the rim. A strict
    measure sets the large areas; a looser one adds thin seams only, because on its own it also
    lit large pale patches on the back of the head and upper back (`work/glow/sheet_loose.png`).
    Learning Studio has no bloom (no postprocessing in its frontend), so a halo cannot pass the
    silhouette; that would be an app change. `work/rebuild.sh` now runs the whole chain, the
    check and the viewer shots in one command (sandbox off). Prototype: `work/glow/proto.py`.
    Plain GLB 0.89 MB.
    Approved by the person 2026-12-12 (front views in the viewer artifact and the all-sides contact
    sheet); copied from the worktree to the main checkout and re-staged on U34Bolt. The export
    from before both glow changes is kept in `work/glow/backup/`.
  - 2026-12-12: added to Learning Studio as the fourth tutor, `shard` (branch feat/shard-tutor,
    pull request 158). The app gets `export/app/`: `shard.glb` with its four textures as files beside it
    (`scripts/externalize_textures.py`), not `shard_web_plain.glb`. Why: three reads an embedded
    texture through fetch() on a blob: address, and the site's production `connect-src 'self'`
    blocks that; checked on the production build served with the real policy. Orb and the robot
    have no textures, so Shard is the first to need this.
    In the app: robot's lights and face kit; full view from 3.3 m (she is a metre long and turns
    side on in turn_point_up), bust view aimed at her head; `spin` plays tail_swirl; `no`, `cheer`
    and `boost` borrow think and happy_hop. ear_flick, sit_listen and curl_rest are in the file but
    nothing in the app asks for them yet. Portrait: the app's own full view, 640 x 800.
  - 2026-12-12: glow fix (row 6 reopened, same chain rebuilt, in the worktree copy
    `.claude/worktrees/shard-team-onboarding-069865/characters/shard`; a hook blocks edits to the
    main checkout from a worktree session). The ears and seam lines were near-white in three.js.
    Not compression: `work/shard_reduced.glb` (PNG/JPEG, before optimize.sh) looks the same in the
    viewer, and the emissive map differs by 0.03 on lit texels after WebP. Cause: the generation's
    glow pixels are pale (ears 0.37, 0.69, 0.71; thin lines 0.64, 0.78, 0.79 in sRGB) and the base
    colour under them was just as bright, so lit base + emissive clipped to white under the app's
    ACES tone mapping (`avatarScene.ts`). With the emissive off the ears were still pale teal.
    fix_material.py now sets glow texels' emissive to the brand cyan (#4FE3F0, brightness 0.6 to 1
    from the painted glow) and the base under them to 0.35 of it; the tail tip's base likewise.
    A/B shots: `work/glow/shots_{a,b,c,r}` (current, emissive off, fix, uncompressed);
    `work/glow/backup/` holds the export and script from before. New plain GLB 0.88 MB.
  - 2026-12-12: after the first hand-over, two fixes (rows 6 and 8 reopened, chain rebuilt
    make_slim -> fix_material -> make_rig -> make_clips -> make_face -> export):
    - Lines resharpened: fix_material.py now finds the glow at full 4,096 px and pools it to 1,024
      (a texel glows if >= 2 of its 16 source pixels do), and lifts thin-line texels to brand-cyan
      brightness. Before, it scaled first, so 1 px lines averaged into the charcoal and were lost.
      WebP was not the cause (compared texture crops: no visible loss).
    - IK twist: the front-leg IK pole angle (-90) spun the upper arms ~177 deg about their own axis
      in curl_rest, sit_listen and happy_hop (joints right, shoulder skin twisted; visible in
      three.js as a pale chest gap). Front pole is now +90; make_clips.py asserts leg twist < 30 deg
      (21 deg). Previews: work/clips_fix/. Found by comparing each clip's first glTF sample to rest.
    - Tools: work/sharp/ (variants, crops, render_glb.py), work/clip_shots.sh; the viewer now takes
      `clip=` and `t=` to hold a pose for screenshots.
  - 2026-12-12: stage 10, export. `work/export_preview.py` (shard_face.blend -> `work/shard_reduced.glb`,
    2.9 MB), then `scripts/optimize.sh`: `export/shard_web.glb` 0.52 MB (meshopt, not for the app)
    and `--plain` -> `export/shard_web_plain.glb` 0.84 MB, the hand-over file. Plain was 1.1 MB
    (float vertex data, 700 KB for the skinned body), so `--plain` now also runs gltf-transform
    `quantize` (KHR_mesh_quantization: no WASM decoder, three.js reads it natively; the app's
    test forbids only EXT_meshopt_compression). Layout copied to `export/shard.layout.json`.
    No build script regenerates this model beyond the work/*.py chain.
  - 2026-12-12: stage 9, face approved (option C). `work/make_face.py` (shard_clips.blend ->
    `work/shard_face.blend` + `work/shard.layout.json`): a separate `FaceScreen` visor (object, mesh,
    material; dark glossy, coat 1) over the painted plate, superellipse matched to the rim's inner
    edge with an arch cut for the snout; depth follows the plate 2 mm in front (eye sockets filled,
    so the stage 6 socket must-fix is solved by covering them, not by editing the body). Weights
    copied from ShardBody (neck, head, ear_01), armature modifier; front-projected UVs. Layout:
    uvAspect 1.59, eyeU 0.24, eyeV 0.5, eyeRadiusV 0.2 (bigger and higher than the painted eyes,
    so icons clear the snout). Shots: `work/face/` (`work/face_shots.sh`, `work/face_sheet.py`);
    the viewer gained an `expression=` URL parameter for them. The body's painted eyes stay under
    the visor.
  - 2026-12-12: stage 8, clips approved. `work/make_clips.py` (shard_rig.blend ->
    `work/shard_clips.blend`), 24 fps, 11 actions each on a muted NLA track, idle active. Keyed as
    bone-local Euler turns; sit_listen, curl_rest and happy_hop use a temporary leg IK pass (helper
    target and pole bones, pole angle -90) baked to plain keys, then the helpers and their curves are
    removed (back to 30 bones). Previews: `work/clips/<clip>.png` (`work/preview_clips.py`), overview
    `work/clips/all_front.png`. Blender 5 note: curves are in action.layers > strips > channelbags.
  - 2026-12-12: stage 7. Lean custom rig instead of Auto-Rig Pro (the person agreed): ARP's dog
    rig is ~200 bones with controllers, over the 60 budget, and needs ARP's game exporter.
    `work/make_rig.py` (shard_slim.blend -> `work/shard_rig.blend`): armature `ShardRig`, 30 bones
    (root; hips, spine, chest, neck, head; ear_01/02.L/R; upper_arm, forearm, front_paw .L/.R;
    thigh, shin, hock, back_paw .L/.R; tail_01..06), joints from `work/probe_landmarks.py`, all
    rolls 0. Automatic (heat) weights, limit 4, normalised; 0 unweighted verts. Pose test:
    `inspect/rig/pose_test.png` (`work/pose_test.py`). Axis notes for clips: bones use local X for
    pitch; tail bones point +Y, so +X lifts the tail and -X curls it down; neck/head +X lowers the
    head; upper_arm -X swings the front leg forward and up.
  - 2026-12-12: stage 6. No reduction (18,832 tris, quad grid kept for skinning).
    `work/make_slim.py` (v2.fbx -> `work/shard_slim.blend`): rotated -90 deg about Z (head to -Y),
    centred, stood on z = 0, mesh and material `ShardBody`; symmetry 0.926. Then
    `work/fix_material.py` (edits the blend in place; re-run make_slim.py first): maps to 1,024 px,
    body darkened to charcoal and desaturated (faint sheen), roughness 0.35 + 0.5r, metallic halved,
    new `ShardEmissive` map from the cyan glow pixels. Check: `inspect/slim/`, all budgets ok.
    fix_material.py also paints a cyan tail-tip glow (last 0.09 m of the tail, smoothstep) into
    base colour and emissive; the person asked for it 2026-12-12. The person accepted the stage 6
    reviewer FAIL, which rests only on clips and face (stages 8, 9).
    Must-fix at stage 9: the face plate has modelled eye sockets with raised rims (two loops on the
    head); flatten/relax the area inside the plate before the FaceScreen UVs, or the drawn eyes will
    double up.
  - 2026-12-12: views approved. Front: Nano Banana 2.1 with `chosen.png` as reference (task
    1b0f305f, result B, seed 454534094), mirrored with `scripts/mirror_front.py --keep right` (axis
    x=513) to `concept/front_sym.png` = `views/front.png`. Left, back, right: Nano Banana 2.1, seed
    4242, references front B (unmirrored, already on Runware) + concept 2. Candidates in `views/work/`.
  - 2026-12-13: bloom hand check in Learning Studio (branch `feat/tutor-bloom`, its worktree's dev
    server, `/tutor-demo`), with a local, uncommitted `bloom: { strength: 0.2, radius: 0.2 }` on
    her kit, removed afterwards. Seen: the glow leaves her outline on the full-body tutor, on the
    84 px lesson-size bust and on the tutor in the sample lesson's footer, in the midnight and the
    frost theme; it stays while she is paused (tab reported hidden) and after the window is
    resized; ten swaps to Orb and back gave no console error and no WebGL warning. Not seen: her
    eyes following the pointer while paused (too small to tell in the preview pane; the paused
    eye frames go through the same draw as every other frame). Her ears stay near white until
    the glow maps are re-made for bloom (project 2). No kit has bloom on.
  - 2026-12-13: bloom level approved by the person from `inspect/bloom/sheet_full.png` and
    `sheet_bust.png`: strength 0.07, radius 0.1, face 1 (the "faint" level, on her current map).
    It is the viewer's default; no app kit has it yet. Her own value is set with her new glow map.
  - 2026-12-13: the hand check was repeated after the review's fixes (bloom code fetched beside the
    model; a glow frame that throws falls back to the plain draw), with a local
    `bloom: { strength: 0.07, radius: 0.1 }`, removed afterwards: `tutorBloom.ts` was fetched, the
    glow showed on the full body and the 84 px bust, stayed after a resize and an Orb-and-back
    swap, and the console had no new error. The paused-tutor and frost-theme parts were not repeated.
