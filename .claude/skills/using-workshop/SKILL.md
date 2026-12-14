---
name: using-workshop
description: Routes every character request in this workshop through the flow. Read characters/<name>/STATUS.md and invoke the current stage's skill. Loaded at every session start by the SessionStart hook.
---

# Using the workshop

Characters here are made in 12 gated stages, from brief to a web-ready GLB. Each character's
progress lives in `characters/<name>/STATUS.md`. The status file, not memory and not the wording of
the request, decides which skill runs next.

## Routing

- **Making, continuing, fixing or exporting a character:** read `characters/<name>/STATUS.md`,
  then invoke the skill named on its `Next:` line. Never pick a stage skill from memory or from
  the request alone. If `Waiting for:` names an approval, ask for it before anything else.
- **New character:** run `scripts/new_character.sh <name>` (it writes STATUS.md), then invoke
  `character-brief`.
- **Imported model** (one that did not come through stages 1 to 4, like Orb): run the **intake**
  below.
- **`Next: intake`:** an intake that stopped part-way. Resume it at step 3, doing whatever of
  steps 3 to 7 is not done yet.
- **"Where are we?":** report the status table (one line per character: stage, next skill, what
  it is waiting for), and the next step.
- **Quick checks and questions** skip the flow: `inspect-character` on any file, reading a report,
  answering a question about a model. They change no STATUS.md.
- **`Stage: complete`:** the character is finished. Leave it alone unless the person asks to change
  it; then reopen the stage that change belongs to (see Going back).

Announce each stage when it starts, in one line: "Stage 7, rig: using rig-character."

## Intake for imported models

1. Ask the person what the model is for (which tutor, which body type, which face: screen face or
   none).
2. Run `scripts/new_character.sh --imported <name>` and copy the original into
   `characters/<name>/source/`. Never edit the original. The script writes STATUS.md with stages 1
   to 4 `skipped (imported)` and `Next: intake`, so a session that stops before step 7 comes back
   to the intake, not to character-brief. If the folder already exists with no STATUS.md, the script adds only
   what is missing (STATUS.md, the folders, NOTES.md if there is none) and keeps what is there.
3. Write `NOTES.md`: where the model came from, what it is for, what is known about it.
4. Check that STATUS.md shows stages 1 to 4 as `skipped (imported)` (the script wrote them).
5. Run the check (`inspect-character`) on the copy.
6. Mark later stages `done` only where the report proves it (for example rig `done` when the report
   shows bones and parented parts; clips `done` when `standard_clips_missing` is empty). Put the
   evidence in the note column.
7. Set `Stage:`, `Next:` and `Current file:` to the first stage that is not done, and continue
   there.

## Rules for every stage

- **States:** `todo`, `doing`, `done`, `skipped (<reason>)`, `reopened (by <skill>: <why>)`. A stage
  is skipped only when the person agrees, with the reason in the row.
- **Approval** means an explicit yes from the person to the specific thing shown (this brief, these
  four views, this variant, this review sheet), asked with AskUserQuestion. Record it in the row with the date:
  `approved 2026-12-12`.
- **Time and cost:** when a row goes to `doing`, write the start time in its note (`start 2026-12-14 19:05`); when it goes to `done`, end the note with the time it took and what it spent (`; 42 min, $3.60`, cost from `python3 kb/kb.py runs --character <name>` for that stage's runs, `$0` for Blender-only stages). Pauses waiting for the person count separately (`; 42 min work, 3 h waiting`). This shows where the time goes next round.
- **One approval for clips, face and glow:** stages 8 and 9 do not stop for approval; the person approves both, and picks the glow strength, on the review sheet at stage 12 (`export-character`). Every other approval stop stays where it is.
- **Current file:** every stage that writes a new file updates `Current file:`, so a fresh session
  never resumes on an old version.
- **Going back:** a stage that changes earlier work (for example the face stage removing eye parts
  after clean-up) sets that earlier row to `reopened (by <skill>: <why>)`, updates `Current file:`,
  and runs the check and the `model-reviewer` again. It sets the row back to `done` once the
  reviewer passes. A `reopened` row belongs to the stage named in it: Entry checks stop only on
  `todo` and `doing`, so a session resumed mid-way returns to that stage, not to the reopened one.
- **Drift section:** when the session-start context has a `## Drift` section (from
  `scripts/status_check.py`), tell the person what it lists before routing any character it names,
  and fix the STATUS.md from the evidence only with their yes. Run the check with `--prs` before
  writing "PR open" or "waiting for merge" in a STATUS.md, and again at every stage's Exit.
- **Disagreement:** when STATUS.md and the folders disagree (for example `Current file:` names a
  file that does not exist, or a `done` stage has no output), say so to the person before
  continuing. Do not guess which one is right.
- Never edit `gen/` or `source/`; copy into `work/` first. Never commit unless asked.

## Red flags

These thoughts mean stop: you are about to leave the flow.

| Thought | Reality |
|---|---|
| "I know the next stage, no need to read STATUS.md." | Read it. The file is the only record that survives a compact or a new session. |
| "It's only a small fix, I'll skip the check." | Every stage ends with its check. Run it. |
| "The person said 'looks good', so I'll mark it approved." | Approval is an explicit yes to the specific thing, asked with AskUserQuestion, recorded with the date. |
| "This stage doesn't apply, I'll skip it." | Skipping needs the person's agreement and a reason in the row. |
| "I changed the mesh during the face stage, but clean-up is already done." | That is going back: reopen the earlier row, update `Current file:`, re-run the check and reviewer. |
| "STATUS.md says one file, the folder has another; I'll use the newest." | Say that they disagree and ask. Don't guess. |
| "The request says 'export it', so I'll go straight to export-character." | The Entry check sends you to the earliest unfinished stage first. |
| "The report looks fine, the reviewer is overkill." | Stages that list the reviewer need it: stage 5 records its verdict, and clean-up, check again and any reopened stage need its PASS. |
