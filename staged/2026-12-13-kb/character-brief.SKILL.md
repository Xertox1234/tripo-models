---
name: character-brief
description: Stage 1 of the workshop flow. Interview the person and write characters/<name>/concept/brief.md before any image or model is generated. Use at the start of every new character, or when asked to plan, describe or brief a character.
---

# Character brief (stage 1)

Nothing is generated until the person has approved a brief. Keep this short: one description, their references, and two rounds of questions.

## Entry check

1. If `characters/<name>/` doesn't exist, run `scripts/new_character.sh <name>` (it writes STATUS.md). Ask for a working name if none was given.
2. Read `characters/<name>/STATUS.md`. This is stage 1, so no earlier row can be `todo` or `doing`. If row 1 is already `done` or `skipped (...)` (an imported model's is `skipped (imported)`), don't redo it: invoke the skill on the `Next:` line instead (`Next: intake` means the router's intake).
3. Set row 1 to `doing` and `Stage: 1 brief`. Announce: "Stage 1, brief: using character-brief."

## Checklist

Track these as todos.

### 1. Description and references

Ask the person to:
- describe the character in their own words (a few sentences is enough);
- share any reference material: images, sketches, screenshots, links, an existing model, or "like X but Y".

Save each reference to `concept/refs/` with a short descriptive file name. For a link, save the URL and a line on what it shows in `concept/refs/links.md`. Look at every image and note what you take from it (shape, colour, style, mood) so the person can correct you.

### 2. Interview

Use the AskUserQuestion tool. Ask at most two rounds of up to four questions, with suggested answers that the description and references make likely; the person can always type their own. Skip anything the description already answers.

Round 1, the essentials:
1. **Role and personality in the tutor:** for example, friendly helper, calm coach, playful sidekick or wise mentor.
2. **Body type:** rigid robot (parts parented to bones, easiest and cheapest), bending body (skinned humanoid or creature, needs Auto-Rig Pro), or floating or no legs. This decides the rig, so say so in the question.
3. **Face:** screen face (emoticon textures drawn by the tutor; swaps expressions and lip sync cheaply) or no face. These are the only two options: the tutor cannot play shape-key faces, so they are not offered.
4. **Art style and colours:** for example, soft toy-like, sleek sci-fi, low-poly or cartoon. Ask for 2 or 3 main colours, and whether it should match Orb or Floater.

Round 2, only what still matters:
- Must-have poses or clips beyond the standard tutor set (`idle`, `wave`, `think`, `point`, `nod`, `happy_hop`, `turn_point_up`).
- Anything to avoid (looks, colours, resemblance to existing characters or brands).
- Whether it may be sold or shared. If yes, every reference and generator must allow commercial use; note that in the brief.
- Size on screen if it differs from the usual tutor corner (about 200 px tall).

### 3. Write the brief

Write `characters/<name>/concept/brief.md` with:

```
# <Name> brief
Status: draft | approved (date)
Summary: one sentence.
Role and personality:
Body type and rig:            (rigid robot / skinned / floating) -> rig plan
Face:                         (screen face / none) -> expression and lip-sync plan
Style and colours:
References:                   file -> what to take from it
Must-have clips and poses:
Avoid:
Commercial use:               yes/no -> licence constraints
Budgets:                      from CLAUDE.md unless changed here
Open questions:
Chosen concept:               (filled in by new-character after the 4 sample concepts)
```

Fill in anything you inferred, and mark it "(assumed)".

### 4. Approval stop

Set `Waiting for: approval of the brief` in STATUS.md, show the person the brief, and ask with AskUserQuestion: approve, or what to change. Update the brief until they say yes to this brief. "Looks good" in passing is not approval; the yes must answer the question. Then set `Status: approved (<date>)` in the brief, and copy the body type, face (`screen` or `none`) and clips into `NOTES.md`. Later stages read the face type from NOTES.md.

## Exit

Update STATUS.md:
- row 1: `done`, note `approved <date>`;
- `Stage: 2 concept`, `Next: new-character (concept)`, `Waiting for: nothing`;
- `Current file: concept/brief.md`.

Tell the person in one line: the brief is approved, next is 4 sample concepts. Then invoke `new-character`. The concept prompts, the views and the 3D settings must all follow the brief, and every prompt is logged as a run in `kb/log/runs.jsonl` (`python3 kb/kb.py log`) with the story in `characters/<name>/PROMPTS.md`.
