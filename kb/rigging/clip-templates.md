---
name: Clip templates by body type (research and design)
description: Read before building stage 8 (clips) for a new character or changing how clips are made
---
# Clip templates by body type

Research and design, 2026-12-13. This is item 3 of `workflow/improvements.md`. **Built 2026-12-13** (Will: "yes"): `scripts/stages/clips.py`, `cliplib.py`, `clip_templates/` (usage in `scripts/stages/README.md`). Evidence tags: [V] official, [T] tested here, [C] community, [I] inferred.

## Where we are
- Stage 8 is the last stage that is still per-character code. Joe, Alto2 and Orb2 each have their own `work/make_clips.py` (231 to 249 lines). Each was copied from the previous character's script. [T]
- The three biped scripts share their helpers line for line: `t()` (turns about world axes), `arm()` (points arm bones along world directions, written for the left arm and mirrored), `arms()`, `squat()` (bends the knees and moves the root so the feet stay planted), `merge()`, and the keyframe writer. The writer turns world-space poses into each bone's local quaternion, fixes quaternion sign flips, and puts one action on each muted NLA track. Only the rig name differs between Joe's and Alto2's writer. [T]
- What changes from one character to the next is data:
  - the rest directions of the arm bones (`ARM_REST`) and the leg lengths;
  - 27 to 32 named poses per character;
  - the key timings;
  - a few rules learned the hard way (raised arms must clear Orb's helmet; Alto's arm hid behind his head at a 65° turn; Joe's fist covered an eye).
- Shard2 (a quadruped) runs the old Shard script unchanged. It has its own pose style and no `arm()`. [T]
- The app plays one clip at a time with a 0.25 s crossfade back to idle (`avatarScene.ts`). It has no procedural layers: no breathing, no look-at and no additive nods. [T]

## Options researched
1. **Library animation retargeted onto our rigs.** Sources: Mixamo, Quaternius Universal Animation Library 1+2 (CC0, 130+ clips, humanoid rig), Meshy's animation library.
   - **Meshy** offers biped and quadruped rigs, a library of several hundred actions picked by `action_id` (up to 10 per task), and text-to-motion for bipeds. Its animations only work on rigs made by Meshy's own Rigging task, matched by rig type. The biped skeleton is one of nine templates (Mixamo by default); quadruped rigs have no template choice. [V Meshy docs]
   - **What the libraries cover:** human proportions, and mostly locomotion and combat. Retargeted onto a chibi, the arms pass through the head and body. This is the most common forum complaint about Mixamo on small or stylised characters. Our tutor gestures (think with a fist at the chin, point at the screen, nod) depend on proportions and have to clear the head. [C forums, I]
   - **Verdict:** not for tutor gestures. Useful later for game-asset packs that need walk and run cycles. Check the licence before reselling any clip as part of a pack. [I]
2. **Parametric templates by body type (recommended).** Write each clip once per body type, in terms of the character's own landmarks (shoulder width, arm reach, head radius and clearance, leg length, height). Add a few personality settings (tempo, amplitude, bounce). A shared engine turns template + landmarks + settings into keys. This is how our scripts already work underneath. The step that's missing is expressing poses relative to landmarks instead of as raw numbers. [I from our scripts]
3. **Runtime layers in the app** (complements 2). Research on talking avatars layers authored clips (stances, gestures, small fidgets) with procedural, additive breathing, look-aways and gaze. Each layer is stored as an offset from a neutral pose. Plain masking looked robotic. A repetition penalty stops the same gesture looping. NVIDIA ACE's default avatar graph uses one persistent posture (idle / listening / talking / thinking / attentive) plus short gestures that time out back to the posture. three.js supports this with `AnimationUtils.makeClipAdditive` + `AdditiveAnimationBlendMode`. [V Disney Research 2019, V NVIDIA ACE, V three.js]
   - For Learning Studio this means far fewer baked clips: gaze at a code line, nods and breathing can be procedural on the head and chest bones. It's also what the instructor plan needs (stage 3: highlight a code line and look at it). Spring bones for antennae or tails are possible later; three-vrm's spring bone module is built for VRM. [I]

## Recommended design
**Body-type templates.** Each template is the existing clip set rewritten against landmarks:

| Template | From | Traits |
|---|---|---|
| `biped_chibi` | Orb2 | head about half the height; raised arms go out to the side to clear the helmet; quick, bouncy timing |
| `biped_stocky` | Alto2 | big head, short legs; hops come from the hips and root; turn_point_up turns 34-38° |
| `biped_long_arm` | Joe | heavy and slow; fists near the knees; small bounces; head low between the shoulders |
| `quadruped` | Shard2 | tail, ears and sitting clips; no arm clips |

**Engine** (`scripts/stages/clips.py`, run by `run.py NAME clips`):
1. Probe landmarks from the rig: bone heads and tails, plus the mesh's head bounds (a probe already exists from Shard2).
2. Build every pose from template directions scaled by those landmarks.
3. Write the keys with the shared writer.
4. Run automatic checks on every clip:
   - first and last frame match rest, and idle loops seamlessly;
   - hands stay visible from the front (not hidden behind the head);
   - no arm passes through the head or torso, using a bounding-volume test;
   - planted feet don't slide;
   - joint angles stay within limits.
5. Make the preview strip.

**Config.** `character.toml [clips]` holds the template, the personality settings (`tempo`, `amplitude`, `bounce`), and per-clip overrides. A character's own extras (Joe's chest_tap, Alto's stretch_yawn) live in a small `work/extra_clips.py` hook, like Shard's face star.

**Proof that the templates work:**
- Each character's template plus its config rebuilds its shipped clips within about 2° per bone.
- Cross-test: build Orb from the `biped_stocky` template. It should pass the checks, or fail them in a way that shows which landmark rule is missing.

## Motion from reference video (researched 2026-12-14, not built)
Will offered videos of real gorillas to make Joe move more naturally, and the same for the other characters. Two ways, in order of risk:
1. **Movement profile (recommended first).** Measure *how* the animal moves (timing, not poses): step or weight-shift period, sway and bob amplitude, how far the head and arms lag the body (follow-through), overshoot and settle time, rest posture (shoulder height, arm hang, lean). Save it as `[clips.profile]` in character.toml and let the templates use it in place of hand-tuned `tempo`/`amplitude`/`bounce`. Measured from 2D keypoints per frame: an ape model trained on **OpenApePose** (71,868 annotated photos of six ape species including gorillas, 16 landmarks, HRNet-W48, mmpose; paper CC-BY, check the repo's licence for weights) [V eLife 86873], or by hand from frames for a first test. Works from a single phone-camera angle because it needs rhythm and ratios, not depth. Joe stays upright and gentle; the profile only gives his weight and timing.
2. **Full capture per clip (later, experimental).** **MoCapAnything** (CVPR 2026) takes a monocular video plus our own rigged GLB and outputs joint rotations for that rig [V paper; code said to be on the project page, licence not found]. Needs a CUDA GPU, so not on this Mac without a cloud box [I]. Risks: real gorillas knuckle-walk while Joe stands, one camera hides depth, and Joe has no fingers. Any captured clip would still go through the `fix_clips.py` step (layer on his own idle).
Gorilla sources Will sent (checked 2026-12-14):
- Sketchfab "Gorilla Walk Cycle Animation" (Jerome Angeles, 2019, Maya, mech gorilla, 55.7k tris): **view only**, no download button or licence. Usable only as something to watch. [V page]
- Superhive "Gorilla Skeleton Walking Animated Rigged for Blender" (3D Molier, $299, royalty-free, Blender 3.6): **not an add-on**, a bone-skeleton model with one 6 s quadrupedal walk at 30 fps. Real gait data, but four-legged, so it fits a knuckle-walk clip, not Joe's upright moves. [V page]
- YouTube "How to Animate a Gorilla Running" (McCoy Buck, 2018 live stream, 1 h 27, 2D Moho): a tutorial, not data. Tips from its captions: keep the body low to look heavy, head tucked between the shoulders, the legs never land at the same time, vary the timing so cycles don't look mechanical. [T captions]
Sources: elifesciences.org/articles/86873, github.com/desai-nisarg/OpenApePose, animotionlab.github.io/MoCapAnything, arxiv.org/abs/2512.10881.

## Clip set for the instructor plan (proposal, not built)
- Keep the 7 standard clips.
- Add postures: `talk` (2-3 beat-gesture loops), `listen`, `present_left` and `present_right` (gesture toward a UI panel), and `explain` (open arms).
- Gaze at code and the cursor should be procedural in the app, not a clip.
- Characters without a voice (Orb) use the same postures with chirps.
- Clip names stay the app's contract (`characters.ts` maps reactions to clips per tutor).

## Sources
- Meshy Rigging API v2, Animation API v2: docs.meshy.ai/en/api/v2/rigging, /animation
- Blender 4.4 pipeline notes (slotted actions in glTF export; all actions export only in "actions" mode for a single armature): developer.blender.org/docs/release_notes/4.4/pipeline_assets_io/
- Quaternius Universal Animation Library 2: quaternius.com/packs/universalanimationlibrary2.html
- Disney Research, "Animating an Autonomous 3D Talking Avatar" (2019): arxiv.org/abs/1903.05448
- NVIDIA ACE default animation graph: docs.nvidia.com/ace/latest/modules/animation_graph_microservice/default_animation_graph.html
- three.js additive blending guide: salivity.github.io/three.js/article/three-js-additive-animations-and-blendmode-guide

## Built (2026-12-13)
- The engine is `cliplib.py` (Poser and key writer, plus the quadruped IK pass) and the `clips.py` stage (template, extras, tempo/amplitude/bounce, checks, proportion-based template suggestion). The four templates are the shipped scripts' poses, with arm rest and leg lengths read from the rig and root offsets scaled by height. [T]
- All 41 shipped clips are reproduced exactly (0.0000°). Every approved clip passes the checks after calibration:
  - rest tolerance 2.5°, because Shard's IK-baked clips sit about 2° off rest;
  - foot slide limit 10 mm for bipeds and 25 mm for quadrupeds;
  - Alto's sit_listen is marked `moves_feet`. [T]
- Cross-test, Orb built from `biped_stocky`: arm through the helmet in wave (3 frames) and cheer (5), and the hand hidden behind the helmet in turn_point_up (16). From `biped_long_arm`: wave (4) and turn_point_up (6). Orb's own `biped_chibi` passes. So the checks catch the real helmet-clearance problem, and picking the template by proportions matters. [T]
- Not done yet: automatic fixes (for example pushing raised arms outward until they clear the head), the app-side additive layers, and the instructor postures.
