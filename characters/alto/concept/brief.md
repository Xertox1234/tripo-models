# Alto brief
Status: approved (2026-12-12)
Summary: A futuristic robot bear built from smoky dark glass with a warm amber glow, a calm and
confident coach with a glowing screen face, made in the same style as Shard.

Role and personality: Calm coach. Confident, focused and kind: keeps the learner on track, firm but
never stern, and proud of them when they get it right. Movement is measured and deliberate, with a
bear's weight: steady, grounded gestures, no fidgeting. `happy_hop` is a solid, pleased little jump,
not a bouncy one.

Body type and rig: Bending body, upright on two legs (a bear standing like a person) -> one skinned
mesh with a lean custom deform rig like Shard's, not Auto-Rig Pro (its control bones break the
60-bone budget; decided for Shard 2026-12-12). Planned bones, about 26: root, hips, spine, chest,
neck, head; one bone per ear; shoulder, upper arm, forearm and paw per arm; thigh, shin and foot per
leg; a one-bone stub tail (assumed). No fingers: the paws are mittens. The glass look is surface
detail (facet lines and seams in the texture and shading), not separate hard plates, so the body
bends cleanly. Generate Alto standing in a neutral A-pose (arms out and down about 45 degrees, clear
of the body; legs slightly apart and straight; head forward) so the arms and legs skin well. (assumed)

Face: Screen face -> the front of the head (eye area down to the top of the muzzle) is a smooth,
slightly curved dark-glass face plate with a thin amber rim: the `FaceScreen` material, with
front-projected UVs and an `alto.layout.json`. The tutor draws the eyes, expressions and lip sync on
it at runtime. The bear shape stays: small round ears on top of the head, a short broad muzzle and a
small dark nose below the plate. Lessons from Shard: ask the generator for a flat, featureless plate
(no modelled eye sockets or rims), and plan a separate `FaceScreen` visor over it.

Style and colours: Shard's style, dark-morph faceted glass. A low-poly gemstone bear built from
large flat bevelled facets with soft edges; stylised, chunky and toy-like (big head, round ears,
barrel body, short thick limbs); clearly a robot, not a real animal.
- Body: smoky charcoal glass (around #2B2F36 to #3A404A), semi-glossy, with faceted planes. Same as
  Shard.
- Glow: warm amber (around #FFB347) along the facet seams (constellation-like lines), the ear
  insides, the paw pads and the face-plate rim. This is what sets Alto apart from Shard's cyan.
- Accent: a faint iridescent sheen on the facet edges, kept subtle.
- Nose: small, dark and glossy.
- Family: reads as a set with Shard and Orb (dark shell, glowing lines, screen face).
- Glow treatment from Shard's rework: a soft matte with a hot core and a baked halo, emission
  strength about 1.8, never flat paint; seam lines thick enough to survive a 1,024 px texture; do not
  fill the whole ear.

References:
- `refs/01_shard_chosen_concept.png` -> the style: large flat bevelled facets, charcoal glass,
  constellation seam lines, glowing ear insides, dark face plate with a thin glowing rim and two
  large rounded eyes, small dark nose, faint iridescent edges. Swap cyan for amber and the fox for a
  bear.
- `refs/02_shard_final_in_viewer.png` -> how that style ends up in three.js: darker body, hot-core
  glow, glossy `FaceScreen` visor with the tutor's drawn eyes.
- `characters/shard/concept/brief.md` and `NOTES.md` -> the decisions and fixes to reuse.
Both images are our own earlier work (Nano Banana 2.1 concept, our export), so they may also be used
as image inputs for style.

Must-have clips and poses:
- Standard, by exact name: `idle`, `wave` (raise one arm), `think` (paw to the chin), `point`
  (one arm out to the side), `nod`, `happy_hop`, `turn_point_up` (turn and point an arm upward).
- Extras: `sit_listen` (sits down on its haunches, head tilted, listening), `cheer` (both arms up,
  a big pleased shake for a right answer), `stretch_yawn` (a big bear stretch and yawn for idle
  moments). Names (assumed).

Avoid:
- Too realistic: no photoreal fur and no lifelike animal face. A stylised robot.
- Scary or sharp: no fangs, claws, spiky shards or narrow eyes. Facets are soft-edged.
- Bulky or intimidating: friendly-sized, no huge shoulders, no looming posture. Sturdy, not
  threatening.
- Resemblance to existing bears (Freddy Fazbear, Care Bears, Winnie the Pooh, Ted, Paddington,
  We Bare Bears) or to Baymax-like shapes.

Commercial use: yes -> every generator must allow commercial use of its output. Tripo Studio Pro:
yes. On Runware, check each model's licence before using it (Hunyuan 3D's licence has territory
limits; TRELLIS.2 and others vary). Concepts come from text prompts, with only our own Shard images
as optional style inputs.

Budgets: from CLAUDE.md. Under 30,000 triangles; textures at most 1,024 px; under 60 bones; GLB under
1 MB after `scripts/optimize.sh`. Learning Studio takes `--plain` exports (production's CSP blocks
MeshoptDecoder), so the `--plain` file must also be under 1 MB. Size on screen: the usual tutor
corner, about 200 px tall, so the ears, muzzle and arms must read at that size.

Open questions:
- Eye colour on the screen face: the tutor draws it (Shard's shows blue). Can it be amber for Alto?
  To check in the add-face stage against what the tutor's face code supports.
- Stub tail: one bone, or none (part of the body)? Decide at the rig stage from the generated mesh.

Chosen concept: `concept/options/3.png` (round 1), copied to `concept/chosen.png`. Picked
2026-12-12 (the person first answered 2, then sent "3" and confirmed 3 when asked): the sturdy coach
variant, a grounded pear-shaped bear, widest at the hips, built from large flat bevelled facets, with
a glowing amber hexagonal core panel on the chest, an amber band round each wrist and ankle, a few
thin seam lines with small nodes, small round ears with amber insides, large mitten paws with amber
pads, and a face plate with a thin amber rim and two rounded amber eyes. It reads most like a coach.
Made with Nano Banana 2.1 (`google:nano-banana@2.1`), 1024x1024 PNG, style reference = Shard's
chosen concept (Runware image ff0455a4-1515-4813-ac8d-c507788a72f8), seed 1903075546, task
bf8ce342-fae7-481a-8819-923b51459e4f, image 35b6fd52-d473-4e6d-b1d2-a5a21b2764b7. Prompt: the shared
Alto base (see NOTES.md) plus "VARIANT: sturdy coach. A grounded, confident stance with a bear's
weight: a broad pear-shaped body that is widest at the hips ... Colour placement: the amber is
concentrated in one glowing hexagonal core panel on the chest and one glowing band around each wrist
and ankle, with only a few thin seam lines elsewhere." It is a true front view in an A-pose.
Watch for: the stub tail shows between the legs from the front (take it out of the front view; it
belongs on the back); the head is smaller than the brief's "big head", so the face plate is small at
200 px (check at the face stage); the bands and chest core are large glow areas, so use Shard's
hot-core treatment, not flat paint.
