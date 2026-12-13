---
name: Why Orb2 came out best
description: Orb2 vs Joe, Shard2 and Alto2: prompts, refs, settings and subject, and what to copy next time
---
# Why Orb2 came out best (2026-12-13)

Will: the new Orb is "far more realistic and polished than the ones that came before". This compares the logged runs of the four Joe-standard characters (`kb.py runs --character <name>`), their chosen sheets and the app portraits. One character is not an A/B test: the reasons below are ranked by how much the evidence supports them. Tags: [T] seen in our runs or images, [I] our inference.

## What differed

| | Joe | Shard2 | Alto2 | Orb2 |
|---|---|---|---|---|
| Subject | robot gorilla | robot fox (quadruped) | robot bear | robot (no animal) |
| Sheet refs | 3 old Alto views + Shard (4) | old Shard + Joe (2) | old Alto + Joe (2) | Joe + Alto2 sheet + Shard (3; r2: 2) |
| Ref roles | "style family" | identity / quality | identity / quality | quality / one narrow thing each |
| Named leak list | no | no | partly | yes, every leaked part by name |
| Blank-visor views | no (only a later test) | no | front + left | front + left |
| Meshy pose | a-pose | none | none (B) | none (A) |
| imageEnhancement | default (on) | on, then off | off | off |
| Final pick | m1 as generated | D as generated | B as generated | A as generated |

## Ranked reasons

1. **The subject suits Meshy: hard-surface parts, not animal anatomy.** [T images, I cause] Orb is a sphere helmet, two discs, a ridge, a barrel torso, segmented tube arms and cylinder boots. Each glowing seam traces the edge of a part (ear rings, boot tops, the visor rim), so the texture lines up with the geometry. The animals need organic forms that Meshy has to guess: the gorilla's open hands and muzzle, the fox's ruff, its thin legs and a head that shrank about 20%, the bear's muzzle. Their "constellation" seams cross smooth surfaces and come out softer.
2. **The full input recipe, which only Alto2 and Orb2 had.** [T] Blank-visor edits on the front and left views gave a clean visor with a crisp rim. `imageEnhancement: false` with `pose: none` kept the concept's arm angle and mitten fists. Orb's B run with a-pose gave half-open fingers, and Joe's a-pose runs gave wide arms and open hands. Joe and Shard2 never had blank visors.
3. **References that are current NB3 sheets, each given one narrow job.** [T] Orb's refs were Joe's front ("quality standard: match material finish, facet size, seam thickness, glow brightness, level of detail") and Alto2's NB3 sheet ("match how its faceted plates, two-tone panels and face plate rim are built"). Joe's refs were old NB2.1-era Alto views with the loose role "style family", and Alto's chest hex and bands leaked into all 4 variants. Each character references the latest good output, so quality compounds.
4. **A named leak list and a colour override.** [T] "Do not copy anything of their bodies, ears, muzzles, chest hexagon, wrist or ankle bands, star mark or colours; Orb's glow is deep crimson red, not amber, cyan or silver." Nothing leaked across 6 sheets with 3 refs. This beats "fewer refs" as the rule: three refs are fine when every one has a narrow role and the leaks are named.
5. **A face plate that is most of the head, and eyes that contrast with the glow.** [T] "The face plate is big and covers most of the front of the helmet"; ice-blue eyes against crimson seams. The visor became a large, clean FaceScreen (portrait).
6. **Combining picks with an edit instead of a new sheet.** [T orb2.r3.rockets_edit] Sheet 1 plus "the rockets from 2", with "Change one thing ... Take nothing else from image 2", came out consistent in all 4 views. Same as Shard's ruff mix.
7. **The system prompt is for a robot, not a robot animal.** [I] It drops "robot animals ... never a real animal" and bans "glass-dome or transparent parts, glossy mirror reflections" and specific robot look-alikes.

## What did not matter
- "Render it like a 3D toy render, no outlines" changed nothing: the family refs keep the outlined drawing style. Meshy N1 turns the outlined drawings into clean 3D anyway. [T orb2.r2.findings]
- Head-size words ("bobblehead", "half his height") did not push the head past about 40%. Meshy kept it (about 45%). [T]
- Dropping the third (Shard) ref changed nothing visible. [T]

## Do this next time
- Start from `tpl.sheet4.house` + a system prompt like `sys.turnaround.orb2` (`kb.py template <id>`).
- Design from simple named parts. Put the glow on part edges and rims, not on lines across smooth surfaces.
- For animals: keep the animal reading in the silhouette and the ears, and make muzzles, ruffs and hands into hard-surface parts (a visor-like muzzle plate, a plated collar instead of fur, mitten fists).
- Refs: Joe's front as the quality standard plus the newest family sheet, each with one narrow job, plus a named leak list.
- Views: split, then blank-visor edits on every view that shows the face. Meshy: `pose: none`, `imageEnhancement: false`, 3 views.
- Untested: whether the hard-surface treatment lifts an animal to Orb's level. A cheap test would be one Alto or Shard sheet in `tpl.sheet4.house` style plus one Meshy run (~$1.35).
