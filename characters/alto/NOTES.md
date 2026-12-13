# alto

- Body type: creature, a bending upright biped (bear standing on two legs): one skinned triangle
  mesh with real flat facets (gen v3; it folds along facet edges when it bends), lean
  custom rig `AltoRig` (23 bones; see Decisions, stage 7), not Auto-Rig Pro.
- Face: screen
- Clips: idle, wave, think, point, nod, happy_hop, turn_point_up; extras sit_listen, cheer,
  stretch_yawn
- Generator and settings used: Tripo v3.1 on Runware (`tripo:v3.1@0`), multiview, textureQuality
  detailed, textureAlignment original_image, texture + pbr on. Images: front = the unmirrored
  no-tail front (208737d2; the mirrored file differs by 0.0003), left (6b30df83), back (80fbea08).
  The approved right view is a local flip of the left and could not be uploaded to Runware (no
  upload path for local files from this session), so:
  - `gen/v1.fbx`: front, left, back (3 views); quad true, faceLimit 10000, FBX; task 742d2e8d-f9d7-46a9-b271-fffb6be34a6a, seed 1874521, $0.45.
  - `gen/v2.fbx`: front, left, back + the generated right (a9aedd29, not the approved flip); quad
    true, faceLimit 10000, FBX; task 8b4bdb81-b5c3-4f93-831e-91de92f491b0, seed 1874522, $0.45.
  - `gen/v3.glb`: front, left, back (3 views); triangles, faceLimit 15000, GLB; task
    65287b28-0b51-457d-9bcb-6614ca2ffaa0, seed 10125683, $0.40.
- Decisions:
  - 2026-12-12: brief approved (`concept/brief.md`). Same style as Shard (faceted smoky charcoal
    glass, screen face) with a warm amber glow (#FFB347) in place of cyan. Calm coach. Commercial
    use: yes, so check generator licences. Hand Learning Studio a `--plain` export.
  - 2026-12-12: stage 2, round 1 concepts in `concept/options/1.png` to `4.png` (+ `compare.png`,
    made with `scripts/make_compare.py` from the main checkout). All Nano Banana 2.1
    (`google:nano-banana@2.1`), 1024x1024 PNG, style reference = Shard's chosen concept (Runware
    image ff0455a4-1515-4813-ac8d-c507788a72f8), about $0.036 each. Shared prompt: the brief's
    material, face, A-pose framing and negatives; one VARIANT paragraph each:
    - 1 chunky cub: task 6b501db3-8fe5-493e-be6d-f6d417235ce9, seed 1271682374, image 4facba29.
    - 2 angular crystal: task c1f09365-124f-479c-8b72-2a9ac733b44d, seed 1027942580, image 80f182e8.
    - 3 sturdy coach (chest core, wrist and ankle bands): task bf8ce342-fae7-481a-8819-923b51459e4f,
      seed 1903075546, image 35b6fd52.
    - 4 big visor (collar ring, long seams): task 1453a18d-c090-41ab-a306-8c89ca6ff148, seed
      1446877834, image 002eed24.
    Full prompts: `get_task_details` on each task. Watch: in 1, 3 and 4 the stub tail shows between
    the legs from the front; remove it or move it behind in the views.
  - 2026-12-12: concept 3 (sturdy coach) picked; details in `concept/brief.md`. The person first
    answered 2 in the question, then sent "3" and confirmed 3.
  - 2026-12-12: stage 3 views, all Nano Banana 2.1, 1024x1024 PNG, about $0.036 each.
    - Front: concept 3 edited to remove the stub tail between the legs (task e8400609, image
      208737d2-5ea1-484f-9387-cc4c950eb89b, seed 1723754511; `views/work/front_notail.png`), then
      mirrored with `scripts/mirror_front.py` (axis x=512, kept left) to `concept/front_sym.png` =
      `views/front.png`.
    - Left: task a61531d5, image 6b30df83-4441-4c06-90b1-a4d0066e00fa, seed 4242, reference = the
      unmirrored no-tail front. Nose points to the image left (correct for the character's left).
    - Back: task 25163ab7, image 80fbea08-e194-4cf2-896c-af672a9917bd, seed 4242, same reference.
    - Right: a horizontal flip of left.png, so both sides match exactly (the generated right, task
      df15b926, image a9aedd29, had different seams, more sheen and pads on the back of the paw;
      kept as `views/work/right_generated.png`). The flipped right is not on Runware: upload it
      before the 3D call.
    - Sheet: `views/work/four_views.png` (1 front, 2 left, 3 back, 4 right). The stub tail is on
      the left, back and right views only (hidden from the front).
  - 2026-12-12: views approved by the person (`views/work/four_views.png`).
  - 2026-12-12: stage 4, three variants generated and saved untouched in `gen/` (settings above).
  - 2026-12-12: stage 4 checks of the three variants (`inspect/gen_v1`, `gen_v2`, `gen_v3`; front
    and three-quarter renders of all three in `inspect/fronts.png`, top row front, bottom row 3/4,
    columns v1, v2, v3). All three: face toward +X (rotate -90 deg about Z later), centred on the
    origin so the feet are at z = -0.5 (1 m tall), 4,096 px textures, one mesh, one material, no
    rig, clips or FaceScreen (expected for a raw generation). The symmetry score is low (0.47 to
    0.57) only because the model faces sideways. The eyes are painted on the face plate; check for
    modelled sockets at the face stage. Body renders lighter and glossier than the brief's
    charcoal, with a strong iridescent wash on the back and arms (fix in stage 6, as for Shard).
    - v1: 18,434 tris, 9,217 quads, 0 open edges, 0 non-manifold. Darkest body, cleanest grid.
    - v2: 18,316 tris, 9,157 quads, 18 open boundary edges. More iridescent wash on the back.
    - v3: 14,896 tris, triangles, 2,934 open boundary edges (unwelded islands), 9.2 MB. Real flat
      facets and the crispest look, but long thin triangles that would crease when skinned.
  - 2026-12-12: picked gen v1 (quads, 18,434 tris, 0 open edges), copied to `work/v1.fbx`: an even
    quad grid skins well on a bending body, it has the darkest body, and it used only approved
    views.
  - 2026-12-12: stage 5 check of `work/v1.fbx` (`inspect/work/`), reviewer FAIL as expected for a
    raw generation. Mesh health is clean: one closed mesh, 9,217 quads, 0 ngons, 0 open or
    non-manifold edges, A-pose arms clear of the body. To fix, in order:
    - Stage 6: rotate -90 deg about Z (the face points +X), feet to z = 0 (now -0.498), apply
      transforms, then read the real symmetry score (0.526 now only compares front with back).
    - Stage 6: maps to 1,024 px; darken the body to the brief's charcoal (it renders mid slate
      grey with a blue cast) and cut the pale iridescent wash on the arms, head top and back;
      rework the glow as a hot core (now flat paint; the amber fills nearly the whole ear); keep
      the thin seam lines and node dots alive at 1,024 px.
    - Face (stage 6 or 9): the amber eyes and their halo are painted on the plate, so paint them
      out or cover them fully with an opaque visor. The muzzle rises into the lower third of the
      plate and the rim runs round it to the chin, so the usable flat area is only the band above
      the muzzle. Get a head-on wireframe close-up of the head to see whether there are sockets or a
      stepped rim before building the visor. The head is small, so the face is small at 200 px.
    - Stage 7 (rig): the armpit is a short thick web (weight bleed); there is almost no neck (nod
      must come from the head bone with a wide falloff); the belly hangs over very short legs with a
      small gap between them (sit_listen is the hardest clip); the tail stub can be weighted to the
      hips; ears are small nubs.
    - Look again after the rotation: a denser wire patch on one side of the torso and on the soles.
  - 2026-12-12: stage 6 first pass on v1. `work/make_slim.py` (v1.fbx -> `work/alto_slim.blend`:
    rotated -90 deg about Z, feet on z = 0, mesh and material `AltoBody`) and
    `work/fix_material.py` (1,024 px maps, charcoal body, amber `AltoEmissive` map, painted eyes
    removed). Check `inspect/slim/`: all budgets ok, symmetry 0.995 once it faces forward.
    `work/probe_slim.py` writes head close-ups and colour statistics to `work/probe/`: v1's plate
    has a stepped rim but no eye sockets. Still to tune if v1 is kept: the plate rim and seam lines
    came out too thick.
    The person then said "too smooth now" and "angular and crystal was the design".
    `work/probe/geometry_v1_v3.png` (no textures; v1 left pair, v3 right pair) shows why: v1's
    facets are only painted and normal-mapped on a rounded quad mesh, while v3 has real flat
    facets, plus a modelled hexagon frame, wrist bands and eye sockets. My v1 recommendation put
    skinning ahead of the design. Asked the person whether to switch to v3 (reopens row 4).
  - 2026-12-12: the person chose to switch to gen v3 (row 4 reopened by slim-mesh, then set back to
    done with the new pick). `gen/v3.glb` copied to `work/v3.glb`; `work/v1.fbx` is kept but no
    longer used. `make_slim.py` now reads v3: welds the unwelded islands (8,983 -> 7,450 verts,
    open edges 2,934 -> 0), drops the imported custom normals, marks edges sharper than 14 deg
    sharp (6,897 of 22,344) with smooth faces, so facets stay crisp; then rotates, grounds and
    names as before. `fix_material.py` handles v3's single ORM map (roughness G, metallic B); glow
    lines tightened (core step 0.22 to 0.65, halo 6 mm, gain 1.0) because amber lines read thicker
    than Shard's cyan; FILL_GAIN 0.75 on the chest core, bands and pads; painted eyes removed.
    Check `inspect/slim/`: 14,896 tris, 1,024 px maps, 0 open or non-manifold edges, symmetry
    0.988, on z = 0, facing -Y. Look: `work/slim_look.png` (`work/look.py`, EEVEE, not the app's
    tone mapping).
    Carry forward: v3 has modelled round eye bumps on the plate, a modelled hexagon frame and
    modelled bands. The eyes are now painted plate-dark; the stage 9 visor must cover them (as
    Shard's covered its sockets). The ear glow is faint after the "do not fill the whole ear"
    rule; a few seam lines are broken into dashes. Skinning (stage 7): weights per welded vertex;
    sharp edges split vertices only at export. Expect folds along facet edges at joints.
    pyright: the repo config only includes `scripts/`, and this worktree has no `.venv`; checked
    with `npx pyright --pythonpath /Users/williamtower/projects/tripo-models/.venv/bin/python
    characters/alto/work`: 0 errors, 0 warnings.
  - 2026-12-12: reviewer PASS on the first v3 build (stage 6 scope). It warned that the raised eye
    pads would still read as eyes and block the stage 9 visor, so they were flattened now:
    `make_slim.py` relaxes the 133 pad vertices into the plate (EYE_X, EYE_Z, EYE_Y, 40 rounds)
    and `fix_material.py` flattens the normal map there. Before and after:
    `work/probe/head_34_solid_before.png`, `head_34_solid.png`. Check unchanged: 14,896 tris,
    0 open edges, symmetry 0.988. Reviewer asked again because the mesh changed after its PASS.
    Reviewer notes left for later stages: chest core and bands read as flat amber (no hot core),
    plate rim thicker than the concept, some seams dashed, ear glow faint, the brief's iridescent
    edge sheen is gone, upper back may be a step lighter than the front. Judge these in the viewer
    (app tone mapping) at stage 12 before tuning further. At export: sharp edges split vertices,
    recheck the 1 MB limit; the normal map was baked against the dropped normals, recheck in the
    viewer; mirror weights by nearest surface, not topology.
  - 2026-12-12: second reviewer PASS, with a note that the box relax had dented the plate and
    reached the muzzle top. Replaced it in `make_slim.py`: only the pad footprint (95 verts within
    44 mm of each eye centre, x 0.064 m, z 0.841 h) moves, only in y, onto one quadratic surface
    fitted to the ring of plate round both eyes in mirrored coordinates; edges inside the pads
    stay smooth. Largest move 9.3 mm. Result in `work/probe/head_solid.png`, `head_34_solid.png`:
    smooth symmetric plate, muzzle and rim untouched, faint ripples only. ("133 pad vertices"
    above was the whole box, not the pads.) The painted eye discs are still darker than the plate
    (0.05, 0.055, 0.065); the stage 9 visor must cover them or they get repainted then.
  - 2026-12-12: third reviewer PASS on the final build (stage 6 scope). Correction to the entry
    above: the plate is not fully clean. One short sharp crease is left at each pad site (clearer
    on the +x side), from the hard 44 mm cutoff. It does not show in the textured renders or at
    200 px and sits behind the stage 9 visor, so it was left: fixing it changes the mesh after the
    PASS. If the visor stage needs it cleaner: feather the move over 44 to 55 mm, keep edges with
    either vertex in the pad smooth, and merge near-zero-area faces (that reopens row 6).
  - 2026-12-12: stage 7. `work/make_rig.py` (alto_slim.blend -> `work/alto_rig.blend`): armature
    `AltoRig`, 23 bones, all deform except root: root, hips, spine, chest, neck, head, tail, and
    per side ear, shoulder, upper_arm, forearm, hand, thigh, shin, foot (`.L` = the character's
    left, +X). Joints from `work/probe_landmarks.py`: crotch at z 0.17, shoulder (0.20, 0, 0.61),
    elbow (0.31, 0, 0.49), wrist (0.40, -0.01, 0.42), hip (0.13, 0, 0.25), knee z 0.14, ankle
    z 0.055. Automatic (heat) weights, limit 4, normalised; 0 unweighted verts. One correction
    after binding: leg weights fade out between z 0.18 and 0.27 and tail weights in front of
    y 0.17 to 0.22, handed to the hips (heat weights had given the belly's underside to the
    thighs, and a leg lift dented the belly).
    Pose test: `inspect/rig/pose_test.png` (`work/pose_test.py`; rows rest, wave + head turn + leg
    lift + lean, crouch + arms forward + nod). Wave, elbow, head turn and lean are clean; the
    crouch holds together. Check `inspect/rig/`: 23 bones, max 4 influences, no strays.
    Axis notes for clips (rolls 0; the script prints them): hips, spine, chest, neck, head, ears:
    local X = world +X (pitch; +X nods down), Y up the bone, Z = world -Y. Thigh, shin: X = +X,
    Z = +Y. Arm bones are mirrored: on .L local X points forward (-Y), on .R it points back (+Y),
    so the same local turn gives mirrored motion; check each arm turn in a preview. pose_test.py
    turns bones about world axes instead, which avoids the question.
    For clips: the visible leg is only 0.17 tall, so steps and the hop come mostly from the hips
    and root; sit_listen needs the hips lowered and the belly resting, not a deep knee bend; the
    head has almost no neck, so nod with head plus a little neck and chest.
  - 2026-12-12: stage 8. `work/make_clips.py` (alto_rig.blend -> `work/alto_clips.blend`): 10
    clips at 24 fps, one action each on its own muted NLA track: idle (97 frames, loop), wave
    (left arm), think (right paw to the chin, head tilted), point (left arm out to his left, head
    turned to it), nod, happy_hop, turn_point_up, sit_listen, cheer, stretch_yawn. Poses are
    written in world terms (turns about world axes, and directions for the arm bones), converted
    to each bone's local quaternion, so rolls don't matter. No IK: squat() bends the knees and
    moves the root so the feet stay put; sit_listen drops the root 0.135 m and swings the legs
    forward. Previews: `work/clips/<clip>.png` (`work/preview_clips.py`, front row and
    three-quarter row, 6 frames; `--grey` for a plain render that shows folds).
    turn_point_up is a 38 deg part turn with the left arm up and out: a 65 deg turn hid the left
    arm behind the head, and the right arm covered the face.
    The person approved all ten clips 2026-12-12. Check `inspect/clips/`: 10 actions, no standard
    clips missing, symmetry 0.988 (the rest pose is unchanged).
  - 2026-12-12: stage 9, face built, waiting for approval. `work/make_face.py` (alto_clips.blend
    -> `work/alto_face.blend` + `work/alto.layout.json`), adapted from Shard's: a separate
    `FaceScreen` visor (object, mesh, material; dark glossy, coat 1) inside the plate's amber rim
    over the band above the muzzle: superellipse, centre z 0.8525, half width 0.108, half height
    0.0675, with an arch cut for the muzzle's top. Depth follows the plate, smoothed hard and
    moved forward until it clears the facets plus 3 mm (a visor hugging the facets showed their
    creases as glare). It covers the flattened eye pads and the dark painted discs. Weights copied
    from AltoBody; front-projected UVs. The body mesh is unchanged, so row 6 is not reopened.
    Layout: uvAspect 1.6, eyeU 0.27, eyeV 0.52, eyeRadiusV 0.2.
    Shots: `work/face/<expression>.png` and `work/face/sheet.png` (`work/face_shots.sh`,
    `work/face_sheet.py`; 3x pixel density, cropped to the head, because Alto's arm span makes
    even the bust framing small). Seen: eyes read clearly; the single centred icons (alert,
    success, heart, question, loading, speaking) are clipped a little at the bottom by the muzzle
    arch; a small glare patch where the visor meets the muzzle bridge. The app draws the face in
    its own colours (cyan eyes), not Alto's amber: that is app code, not the model.
    Viewer: this branch is 3 commits behind main, and its `scripts/viewer/viewer.ts` has no
    `expression=` parameter; face_shots.sh bundles main's viewer.ts through VIEWER_SRC until main
    is merged in. `STATUS: none` from the shot script: the #status read came back empty; check it
    at stage 12.
    The person approved the face 2026-12-12 (as shown, centred icons a little clipped). Check
    `inspect/face/`: face_ok and app_ready true, 16,840 tris, 2 meshes, symmetry 0.989.
  - 2026-12-12: stage 10, export. `work/export_preview.py` (alto_face.blend ->
    `work/alto_reduced.glb`, 4.1 MB), then `scripts/optimize.sh`: `export/alto_web.glb` 0.52 MB
    (meshopt, not for the app) and `--plain` -> `export/alto_web_plain.glb` 0.90 MB (quantized,
    no meshopt), the hand-over file. Layout copied to `export/alto.layout.json`. Both validate
    with no errors. No build script regenerates this model beyond the work/*.py chain
    (make_slim, fix_material, make_rig, make_clips, make_face, export_preview).
  - 2026-12-12: stage 11, check. `inspect/web_plain/` and `inspect/web/`: 15,952 tris (the
    optimizer welded a few), 1,024 px, 23 bones, 10 clips, AltoBody + FaceScreen, face_ok,
    app_ready, symmetry 0.988.
  - 2026-12-12: stage 12, viewer (main's viewer.ts, see stage 9). Status for the plain file:
    ready, faceMaterials 1, no clips missing, extensionsRequired EXT_texture_webp +
    KHR_mesh_quantization (no meshopt). Shots: `inspect/web_plain/viewer.png` (full),
    `inspect/web_plain/viewer/happy.png`, `clip_<clip>.png` (one held pose per clip,
    `work/web_shots.sh`), `status.json`. Seen: in sit_listen the head tilts back and the glossy
    visor catches the viewer's light, washing out the eyes at that angle.
  - 2026-12-12: glare fix (rows 9 to 11 reopened by export-character, the person asked). FaceScreen
    material: roughness 0.08 -> 0.32, Coat Weight 1 -> 0 (`work/make_face.py`). The add-face
    skill's mirror-gloss recipe suits a flat screen facing the camera; on Alto's visor it mirrored
    the viewer's lights when the head tilted back. Rebuilt alto_face.blend, alto_reduced.glb and
    both web GLBs (0.52 / 0.90 MB), re-checked (`inspect/face`, `inspect/web`, `inspect/web_plain`:
    same numbers), viewer shots retaken. Reviewer PASS; a soft grey sheen is left on half the
    visor in sit_listen, eyes readable. `work/face/*.png` (the approved sheet) still show the old
    glossy visor.
  - 2026-12-12: hand-over. The person chose Replace in Learning Studio. In
    `~/projects/learning_studio/frontend/src/assets/tutor/`: robot.glb and robot.layout.json
    backed up as `<file>.bak-2026-12-12` (the original robot, 1.01 MB), then replaced by
    `export/alto_web_plain.glb` and `export/alto.layout.json`. Nothing committed there (2 modified,
    2 untracked backups). Not changed: `robot-portrait.webp` is still the old robot's picture.
    The app's `characters.test.ts` was not run (vitest is not installed in its node_modules);
    its two file conditions hold by the viewer's status: every robot clip present, no meshopt.
    Not yet seen in the running app.
  - 2026-12-12: seen in the running app (Learning Studio `/tutor-demo`, Vite, no backend). Alto
    loads as "Robot", the face draws (happy shown) and the full view frames him. Problem: the
    lesson-size view and the lesson footer show only his chest; the head is cut off. Cause: the
    robot's camera views in `frontend/src/components/tutor/characters.ts` are fixed for the old
    robot (bust aims at y 0.47; Alto's head is at about y 0.70 to 1.00). Needs a Learning Studio
    code change to the robot's `views` (as Orb got); not made yet. Gesture buttons not yet
    watched in the app.
    Fixed 2026-12-12 (the person said yes): robot `views` in Learning Studio's `characters.ts`
    now full from [0.3, 0.57, 2.65] at [0, 0.5, 0], bust from [0.15, 0.84, 1.5] at [0, 0.8, 0].
    On `/tutor-demo` the lesson size and the lesson footer show his head and shoulders, and wave
    plays. Tutor tests 61 passed, tsc clean. Learning Studio commits ce982e4 (model) and 0f009cc
    (camera), pushed on feat/headaudio-lipsync.
  - 2026-12-13: portrait, face sheet and clean-up.
    Portrait: `work/portrait.sh` (with `portrait.ts`, `portrait.html`) renders
    `export/alto-portrait.webp` (640 x 800, transparent) from the hand-over GLB with the app's
    scene code and the robot's own "full" view, so the still lines up with the live robot. Copied
    over Learning Studio's `robot-portrait.webp` (the old picture is in that repo's git history).
    The first render showed his hands cut by the 4:5 frame, so the robot's full view moved back:
    from [0.34, 0.58, 3.0] at [0, 0.5, 0] (bust unchanged).
    Browser test on `/tutor-demo` (Vite, no backend): both hands in the full view, all six
    gestures play (wave, think, point, nod, happy hop, turn and point up), happy face and the
    speaking pulse draw, the new portrait loads (640 x 800), no console errors. Tutor tests 61
    passed, tsc clean. Not tested: a real lesson with the backend.
    Face sheet: `work/face/*.png` and `sheet.png` re-shot from `export/alto_web_plain.glb`, so
    they show the satin visor (`face_shots.sh` printed no viewer status on this run; the tracked
    `status.json` was kept).
    Clean-up: the two `.bak-2026-12-12` files in Learning Studio were deleted (the person said
    so), the dev server stopped, the worktree's `.claude/launch.json` removed.
  - 2026-12-13: tested in a real lesson (Learning Studio main at eb7950c, Django on 8000, Vite on
    3000, the dev database's "Puzzle test lesson", card 4). Alto loads live in the lesson footer
    (head and shoulders, 84 x 105 px), turns for a wrong answer, shows the green tick face for a
    right one, and the tutor chat opens and answers (POST /api/v1/tutor/ 200). No console errors.
    Not seen: his speaking pulse during a chat answer (the person switched character mid-test).
    Seen but not Alto's: the chat answer's inline code wraps one letter per line in the narrow panel.
  - 2026-12-13: textures as files, for the app.
    `export/alto_web_plain.glb` stores its four textures inside the file. three reads those
    through `fetch()` on a `blob:` address, which Learning Studio's production `connect-src 'self'`
    blocks, so Alto would have loaded there with no textures. It showed up when his pull request
    (157) met the test that came in with Shard (`characters.test.ts`, "keeps its textures in files
    beside the model, not inside it").
    Fix: `python3 scripts/externalize_textures.py characters/alto/export/alto_web_plain.glb
    characters/alto/export/app robot` writes `export/app/robot.glb` (0.78 MB) and
    `robot-basecolor.webp`, `robot-emissive.webp`, `robot-normal.webp`, `robot-orm.webp`. The name
    is `robot` because he is the app's robot tutor and the model names its textures by file.
    These five are what the app ships (same bytes), and `avatarScene.ts` lists the four textures
    in the robot's `modelTextures`.
    Checked on the production build served with the real policy: Alto and Shard load with their
    textures, no policy violations. Learning Studio commit 1d17780, merged to main with pull
    request 157 (eb7950c). `alto_web_plain.glb` is still the file the checks and the viewer use;
    `export/app/` is the copy for the app.
