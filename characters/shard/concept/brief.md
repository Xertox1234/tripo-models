# Shard brief
Status: approved (2026-12-12)
Summary: A futuristic robot arctic fox built from smoky dark glass, a calm and wise mystical mentor
with a glowing screen face.

Role and personality: Wise, mystical mentor. Serene, patient and quietly magical: she speaks
calmly, listens closely and encourages without rushing. Movement is slow, smooth and graceful, never
bouncy; even `happy_hop` is a light, elegant spring rather than an excited bounce.

Body type and rig: Bending body, a four-legged arctic fox (quadruped) -> one skinned mesh with a
lean custom deform rig (changed from Auto-Rig Pro's dog rig with the person's agreement 2026-12-12:
ARP's ~200 control bones break the 60-bone budget and need its own exporter): spine, neck and head,
four legs with paws, a 6-bone tail chain and two bones per ear (ear flicks). 30 bones. The glass look is surface detail (facet
lines and panel seams in the texture and shading), not separate hard plates, so the body bends
cleanly. Generate her standing on all four legs in a neutral pose (legs straight, tail out behind,
head forward) so she rigs well; sitting and curling are clips, not the modelled pose. (assumed)

Face: Screen face -> the front of the head (eye area down to the top of the muzzle) is a smooth,
slightly curved dark-glass face plate: the `FaceScreen` material, with front-projected UVs and a
`shard.layout.json`. The tutor draws the eyes, expressions and lip sync on it at runtime. The fox
shape stays: pointed ears, muzzle and a small dark nose below the plate. Eyes should read as friendly,
warm and beautiful: large, soft and rounded, never narrow.

Style and colours: Dark-morph glass. Stylised, chunky and toy-like proportions (big head, big ears,
very full tail, short legs), clearly a robot, not a real animal.
- Body: smoky charcoal glass (around #2B2F36 to #3A404A), semi-glossy, with faceted planes.
- Glow: cyan light (#4FE3F0) along the facet seams, ear insides, tail tip and paw pads.
- Accent: a faint iridescent sheen on the facet edges (ref 07), kept subtle.
- Nose: small, dark and glossy.
- Pairs with Orb's dark shell, so both tutors read as one family.

References:
- 01_arctic_fox_white_face.png, 03_arctic_fox_snowy_face.png -> head shape: short muzzle, small
  nose, rounded furry ears, a calm forward gaze.
- 02_arctic_fox_dark_kit.png -> rounder, cuter, chunkier proportions; the dark colouring.
- 04_arctic_fox_dark_morph.webp -> the charcoal-grey colourway and the thick ruff around the neck.
- 05_arctic_fox_sitting.webp -> the upright sit with the tail wrapped round the paws (the `sit_listen`
  clip) and the overall silhouette.
- 06_arctic_fox_curled.webp -> the curled rest pose (the `curl_rest` clip) and its calm mood.
- 07_crystal_fox_forest.webp -> the material idea: faceted glass with an iridescent edge sheen.
- 08_celestial_fox_tail.png -> a long sweeping tail carrying light (`tail_swirl`); the mystical mood.
- 09_starlight_glass_fox.webp -> warm glowing eyes and inner sparkle inside the glass body.
The references guide the look only. None is copied or fed in as an image input: refs 07 to 09 look
AI-generated and their licences are unknown (see Commercial use).

Must-have clips and poses:
- Standard, by exact name: `idle`, `wave` (raise a forepaw), `think`, `point` (a forepaw or the
  muzzle), `nod`, `happy_hop`, `turn_point_up` (turn and lift the muzzle or a paw upward).
- Extras: `tail_swirl` (the tail sweeps in a glowing arc), `curl_rest` (curls up, tail over the
  nose), `sit_listen` (sits upright, tail round the paws, head and ears turned), `ear_flick` (a quick
  ear twitch with a small head tilt). Names (assumed).

Avoid:
- Too realistic: no photoreal fur and no lifelike animal face. A stylised robot.
- Scary or sharp: no fangs, menacing spiky shards or narrow predator eyes. Facets are soft-edged.
- Resemblance to existing franchise foxes (Pokémon, video-game mascots, etc.).

Commercial use: yes -> every generator must allow commercial use of its output. Tripo Studio Pro:
yes. On Runware, check each model's licence before using it (Hunyuan 3D's licence has territory
limits; TRELLIS.2 and others vary). References are mood only, never inputs, and concepts come from
text prompts.

Budgets: from CLAUDE.md. Under 30,000 triangles; textures at most 1,024 px; under 60 bones; GLB under
1 MB after `scripts/optimize.sh`. Learning Studio takes `--plain` exports (production's CSP blocks
MeshoptDecoder; see Orb's NOTES.md), so the `--plain` file must also be under 1 MB. Size on screen:
the usual tutor corner, about 200 px tall, so shapes, ears and tail must read at that size.

Open questions:
- Eye glow colour on the screen face: the tutor draws it. Should it be cyan to match the body glow, or
  warm amber as in the refs? To check in the add-face stage against what the tutor's face code
  supports.
- A skinned quadruped needs the tutor's `wave` and `point` read as paw gestures. Fine for Learning
  Studio? (assumed yes)

Chosen concept: `concept/options/2.png` (round 1), copied to `concept/chosen.png`. Picked
2026-12-12: the angular crystal variant, a low-poly gemstone fox built from large flat bevelled
facets, cyan seams forming constellation-like lines, slim elegant legs, tall pointed ears with cyan
insides, a large faceted tail, and a face plate with a thin cyan rim. It is the most literal "Shard".
Made with Nano Banana 2.1 (`google:nano-banana@2.1`), 1024x1024 PNG, text prompt only, seed
1909706608, task 544538f2-f618-489f-8af3-e230328b3470. Prompt: the shared Shard base (opaque smoky
charcoal glass #2B2F36 to #3A404A, cyan #4FE3F0 seams, ears and paw pads, faint iridescent edges,
dark face plate with two large rounded glowing cyan eyes, short muzzle and small dark nose; full body,
front view, orthographic, standing on all four legs, plain light-grey background, soft even light;
negatives for props, text, particles, transparency, realism, fangs, spikes, narrow eyes and franchise
likeness) plus "VARIANT: angular crystal. Geometric low-poly crystal shape language ... like a cut
gemstone, but friendly and not sharp. Slightly more elegant proportions: big head and tall pointed
ears, a longer graceful neck, slimmer legs, a large faceted tail. The cyan seams between facets form
faint constellation-like lines." It came out as a three-quarter side view, not front, so the
turnaround stage first makes a true front view from it.
Watch for: slim legs and a thin neck read less well at 200 px and are harder to skin; keep the legs a
little thicker in the views than in the concept.
