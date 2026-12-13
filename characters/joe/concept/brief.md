# Joe brief
Status: approved (2026-12-13; written after the pick, answers from the person: name Joe, gentle giant, keep the hexagon)
Summary: A futuristic robot gorilla built from smoky dark glass with a pale silver-white glow, a gentle giant in the same family as Shard and Alto, with a glowing screen face.

Role and personality: Gentle giant (confirmed). Strong, calm and reassuring: the patient helper who makes hard things feel safe. Movement is heavy and slow, with a gorilla's weight; never threatening. `happy_hop` is a pleased, grounded bounce with the knuckles. (assumed)

Body type and rig: Bending body, upright on two legs -> one skinned mesh with a lean custom deform rig like Alto's (not Auto-Rig Pro: its control bones break the 60-bone budget). Planned bones about 24: root, hips, spine, chest, neck, head; shoulder, upper arm, forearm, hand per arm; thigh, shin, foot per leg. No fingers: closed mitten fists. Long arms (fists near the knees) need room in `wave` and `point`. (assumed)

Face: Screen face -> the eye band under the heavy brow is a smooth dark-glass plate: the `FaceScreen` material, front-projected UVs and a `joe.layout.json`. The tutor draws the eyes, expressions and lip sync. The gorilla shape stays: heavy brow, short broad muzzle with two dark nostrils, small round ears. Lessons from Shard and Alto: a flat featureless plate, and a separate visor over it. (assumed)

Style and colours: The family style, dark-morph faceted glass. A low-poly gorilla built from large flat bevelled facets; broad barrel chest and belly, long thick arms, short slightly bowed legs, big rounded head low between high shoulders.
- Body: smoky charcoal glass (#2B2F36 to #3A404A), semi-glossy, faceted planes.
- Glow: pale silver-white (#E6ECFF) along the facet seams (constellation lines with nodes), the eyes, palm and sole pads. Sets it apart from Shard's cyan and Alto's amber.
- Silverback: a saddle of lighter silver-grey facets across the back, outlined by a glowing seam.
- Chest: a small glowing hexagon core (keep, the person 2026-12-13).
- Accent: faint iridescent sheen on the facet edges.

References: Shard's and Alto's approved concepts and views (our own work, used as style inputs). Concept: `concept/chosen.png` (sheet 1, Nano Banana 3). Views: `views/1/`. Full prompts: `PROMPTS.md`.

Must-have clips and poses:
- Standard, by exact name: `idle`, `wave`, `think` (fist to chin), `point`, `nod`, `happy_hop`, `turn_point_up`.
- Extras (assumed): `chest_tap` (a gentle double tap on the chest core, a proud "you did it"), `knuckle_lean` (leans forward on the knuckles, listening), `shrug`.

Avoid:
- Scary or aggressive: no bared teeth, no chest-beating rage, no narrow eyes, no looming pose.
- Too realistic: no fur, no lifelike ape face. A stylised robot.
- Resemblance to existing gorillas: Winston (Overwatch), Donkey Kong, King Kong, Harambe.

Commercial use: yes (assumed, as for Shard and Alto) -> every generator must allow commercial use. Nano Banana 3 and Meshy 7.5 on Runware: check licences before release.

Budgets: from CLAUDE.md. Under 30,000 triangles; textures at most 1,024 px; under 60 bones; GLB under 1 MB (`--plain` too). Size on screen: the usual tutor corner, about 200 px tall; the gorilla is wide (arms out), so check it fits the frame.

Open questions:
- Extra clips (chest_tap, knuckle_lean, shrug) are guesses: the person has not changed them.

Chosen concept: `concept/options/1.png` (round 1), copied to `concept/chosen.png`. Picked 2026-12-13 from the 3D results: Meshy 7.5 sample 1 (`gen/m1_meshy75.glb`, now `work/v1.glb`). Made with Nano Banana 3 (`google:gemini-nano-banana@3`), 2048x1024 PNG, task 98031e00-ebe6-406d-b506-4f7db34410ef, image 8c0851b7-35ab-4f1f-ad3f-3a2d05557022; prompt and references in PROMPTS.md, round 1.
