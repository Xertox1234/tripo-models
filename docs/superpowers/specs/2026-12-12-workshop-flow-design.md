# Workshop flow: design

Date: 2026-12-12. Status: approved 2026-12-12.

## Intent

Making a character should run as one guided flow, the way the superpowers plugin does: Claude always
knows which stage a character is in, uses the right skill for it, stops for the person's approval
where a choice is theirs, and hands off to the next stage itself. The person never has to remember
which skill comes next, and no stage gets skipped by accident.

Why: the current four skills are loosely linked. `new-character` stops at a raw mesh, `inspect-character`
and `slim-and-export` run only when asked, and rig, clips and face (stages 7 to 9) have no skill at all.
Orb showed the cost: v2 passed every budget but had the wrong clip names and no `FaceScreen`, so it
could not play in the tutor until a separate v3 pass fixed it. And nothing records where a character
is, so a fresh session (for example after a compact) has to guess from the folders.

## Goals

- One entry point. "Make a character", "carry on with X" or "where are we?" all go through the same
  router, which reads the state and continues from the right stage.
- Stages run in order. A stage skill refuses to run when an earlier stage is not done or skipped, and
  sends Claude back to that stage.
- Approval stops where the choice is the person's (listed below). Elsewhere Claude moves on without asking.
- Each stage ends by recording what it did and invoking the next stage's skill.
- The flow survives compacting and new sessions: it is loaded again on startup, `/clear` and compact,
  with a summary of every character's current stage.
- Every stage has a skill, including rig, clips and face.

## Non-goals

- Running generation or reviews unattended (no multi-agent workflow scripts).
- Changing Learning Studio. Hand-over keeps the existing rule: back up, ask, never commit there unasked.
- Replacing the check script, `optimize.sh` or the `model-reviewer` agent. The flow calls them.

## Anti-goals (failure even if it works)

- Ceremony on quick jobs. "Check this .glb" or "how many triangles does Orb have?" runs
  `inspect-character` straight away, with no gates and no status changes.
- Asking for approval on things that are Claude's call (file names, re-running a check, which decimate
  ratio to try first).
- A status file that drifts from the folders. Every stage writes it when it finishes; the router
  compares it with the files and says so when they disagree.

## Approaches considered

- **A. Router skill + session hook + one skill per stage + a status file per character.** Chosen: it is
  how superpowers works, each skill stays short, and the status file solves resuming.
- **B. One long pipeline skill with a status file, no hook.** Simpler to maintain, but it loads every
  stage for a two-minute check, and nothing loads it automatically, so a fresh session can drift.
- **C. A multi-agent workflow script.** Dropped: the pipeline stops often for the person's choices,
  which an unattended script handles badly, and it costs far more.

The person chose A: "what matters most is flow. I don't want to be calling skills in the wrong order or
missing steps."

## The design

### 1. Session hook (how the flow is always loaded)

- `.claude/settings.json` (project, new) gets a `SessionStart` hook with matcher
  `startup|clear|compact`, running `.claude/hooks/session-start.sh`. This is the same mechanism
  superpowers uses (its `hooks/hooks.json` and `hooks/session-start`).
- The script prints `hookSpecificOutput.additionalContext` JSON containing:
  1. the full text of the router skill `using-workshop`;
  2. a short live status table, one line per character, read from each `characters/*/STATUS.md`:
     name, current stage, next skill, and any open approval.
- It uses only bash builtins and plain reads, and always exits 0 (a broken hook must never block a
  session).
- `.claude/settings.json` and `.claude/hooks/` are write-protected for shell commands by the sandbox:
  they are written with the Write tool, which asks the person.

### 2. Router skill: `using-workshop`

Short, like `using-superpowers`. It says:

- Any request about making, continuing, fixing or exporting a character goes through the flow: read
  `characters/<name>/STATUS.md`, then invoke the skill for the current stage. Never pick a stage skill
  from memory or from the request alone.
- New character: invoke `character-brief`. Imported model (like Orb): run the **intake** (below).
- "Where are we?": report the status table and the next step.
- Quick checks and questions (`inspect-character` on any file, reading a report) skip the flow.
- Red-flags table in the superpowers style, for example "It's only a small fix, I'll skip the check"
  → "Every stage ends with a check; run it."
- Announce each stage when it starts: "Stage 7, rig: using rig-character."

### 3. Status file: `characters/<name>/STATUS.md`

Created by `scripts/new_character.sh` (and by the intake for imported models). Plain Markdown that is
easy for both people and the hook to read:

```
# <name> status
Stage: 8 clips            (or "complete")
Next: animate-clips       (for new-character, the part too: "new-character (views)")
Waiting for: nothing | <what the person must approve>
Current file: work/<name>_work_v2.blend   (the file the next stage starts from)

| # | Stage      | Skill             | State   | Approved / note                      |
|---|------------|-------------------|---------|--------------------------------------|
| 1 | Brief      | character-brief   | done    | approved 2026-12-12                  |
| 2 | Concept    | new-character     | done    | chose option 3, round 1              |
| 3 | Turnaround | new-character     | done    | views approved 2026-12-12            |
| 4 | Generate   | new-character     | done    | picked gen/v2.glb                    |
| 5 | Check      | inspect-character | done    | inspect/gen_v2                       |
| 6 | Clean up   | slim-mesh         | done    | 24,100 tris; reviewer PASS           |
| 7 | Rig        | rig-character     | done    |                                      |
| 8 | Clips      | animate-clips     | doing   | 5 of 7 standard clips                |
| 9 | Face       | add-face          | todo    |                                      |
|10 | Export     | export-character  | todo    |                                      |
|11 | Check      | export-character  | todo    |                                      |
|12 | Viewer     | export-character  | todo    |                                      |
```

States: `todo`, `doing`, `done`, `skipped (<reason>)`. A stage is skipped only when the person agrees,
and the reason is written in the row (for example "imported already rigged"). The hook reads only the
`Stage:`, `Next:`, `Waiting for:` and `Current file:` lines. When every stage is done or skipped,
`Stage: complete`, and the router leaves the character alone unless the person asks to change it.

**Going back (my call):** a later stage that changes earlier work (for example the face stage removing
eye parts or splitting out a visor after clean-up) sets the earlier stage's row back to `doing` with a
note, updates `Current file:`, and runs the check and the reviewer again before moving on. Every stage
that writes a new file updates `Current file:`, so a fresh session never resumes on an old version.

### 4. Stage skills

Each stage skill has the same frame:

1. **Entry check:** read STATUS.md. If an earlier stage is `todo` or `doing`, stop and invoke that
   stage's skill instead. Set this stage to `doing`.
2. **Checklist:** its steps, tracked as todos, as superpowers does.
3. **Approval stop** where listed below: ask with AskUserQuestion, and record the answer and date in
   the row.
4. **Exit:** run the check where listed, set the row to `done`, update `Stage:`, `Next:` and
   `Waiting for:`, then invoke the next skill. One line to the person: what was done, what comes next.

| Stage | Skill | Approval stop (the person's choice) | Exit check |
|---|---|---|---|
| 1 Brief | `character-brief` (kept) | approve the brief | |
| 2 Concept | `new-character` (kept, split into three gated parts) | pick 1 of 4 concepts, or another round | |
| 3 Turnaround | `new-character` | approve the four views | |
| 4 Generate | `new-character` | pick a variant | inspect each variant |
| 5 Check | `inspect-character` (kept; also usable alone) | | reviewer verdict |
| 6 Clean up | `slim-mesh` (new; the reduce half of `slim-and-export`) | only if a stray must be deleted | check + reviewer PASS |
| 7 Rig | `rig-character` (new) | | check: bones ≤ 60, influences ≤ 4 |
| 8 Clips | `animate-clips` (new) | approve the clips after seeing them | check: `standard_clips_missing` is empty |
| 9 Face | `add-face` (new) | approve the expressions | check: `face_ok` true + layout file present |
|10–12 Export, check, viewer | `export-character` (new; the export half of `slim-and-export`) | approve hand-over to Learning Studio | check: `app_ready` true + reviewer PASS + viewer screenshot |

`slim-and-export` is retired. Its Orb lessons move into `slim-mesh` and `export-character`.

New skills, in outline:

- **`rig-character`:** rigid robot: parent parts to bones of a simple armature (no skin weights, per
  CLAUDE.md). Bending body: Auto-Rig Pro. The brief's body type decides which.
- **`animate-clips`:** make the seven standard clips with their exact names, plus any extra clips the
  brief asks for; retarget with Auto-Rig Pro Remap where a source exists. Renders a short preview of
  each clip for the person to approve.
- **`new-character` (my call: one skill):** it reads STATUS.md and jumps to its concept, views or
  generate part, each with its own approval stop. `Next:` names the part.
- **`add-face`:** screen face or none (the person's decision: the tutor cannot play shape-key faces, so
  the flow does not offer them). A screen face means a `FaceScreen` mesh and material (what
  `avatarScene.ts` looks for) with UVs laid out for the tutor's face drawing, plus
  `<name>.layout.json` (`uvAspect`, eye position and size), the file the tutor loads next to the GLB.
  Orb v3 is the worked example: `characters/orb/work/make_tutor_v3.py` and `work/v3/orb.layout.json`.
  Exit check: `face_ok` true and the layout file present.
- **`export-character`:** export from Blender, `optimize.sh`, the check, the reviewer, then a viewer
  screenshot that draws the face with the tutor's own face code (as Orb's `work/v3/preview.ts` does
  with `@tutor/faceScreen`), so the screenshot proves the face works, not just that the material exists.
  **Hand-over (the person's decision: ask each time):** offer either replacing
  `frontend/src/assets/tutor/robot.glb` and `robot.layout.json` in learning_studio (back both up first),
  or staging the GLB and layout in `/Volumes/U34Bolt/learning_studio/<name>/`. Never commit. Stage 12 is
  done once the person has chosen and the copy is made, or has said to hold it.

### 5. Intake for imported models

For a model that did not come through stages 1 to 4: ask the person what it is for, copy the original
into `source/`, write NOTES.md and STATUS.md, mark stages 1 to 4 `skipped (imported)`, run the check,
and mark later stages `done` only where the check proves it (for example rig `done` when the report
shows bones and parented parts). Then continue at the first stage that is not done.

**Orb is complete** (the person's statement; v3 report: `app_ready` true, 25,946 triangles, 0.41 MB).
It gets a STATUS.md with `Stage: complete`, stages 1 to 4 `skipped (imported)`, 5 to 12 `done`, and
`Current file: export/orb_web.glb` (v3). It does not go through the flow. Its NOTES.md, which still
describes v2, is updated to v3 at the same time.

### 6. Check script change

`check_character.py` counts only a screen face as app-ready: `--face` becomes `screen|none`
(`shape_keys` removed), and the report gains `layout_file` (whether `<name>.layout.json` sits next to the
model or in `--layout PATH`) for the face stage's exit check.

`face_ok` also requires the `FaceScreen` mesh to have UVs. The face texture is only attached at runtime,
so `optimize.sh`'s attribute pruning used to strip those UVs (tested 2026-12-12: `TEXCOORD_0` gone
without `--prune-attributes false`, kept with it). `optimize.sh` now passes that option, and the check
catches it if it ever happens again.

### 7. Other files that change

- `CLAUDE.md`: the Skills section points to `using-workshop` as the way in and lists the stage skills
  in order; the Pipeline list names each stage's skill; "Face (screen face or shape keys)" becomes
  "Face (screen face or none)".
- `character-brief`: the face question offers screen face or none.
- `scripts/new_character.sh`: also writes STATUS.md with every stage `todo`.
- `.claude/agents/model-reviewer.md`: reads STATUS.md for intent alongside NOTES.md.
- `README.md`: a short "How a character gets made" section with the stage table.

## Left to the builder

- Exact wording of skills and the red-flags tables.
- How the hook script parses STATUS.md, provided it stays builtins-only and always exits 0.
- The viewer for stage 12: generalise Orb's `work/v3/index.html` + `preview.ts` into a reusable page
  under `scripts/viewer/` that takes a GLB and layout file (my call: a local page, so nothing in
  Learning Studio is touched before hand-over).
- How the clip previews in `animate-clips` are made (contact-sheet strip or short video).
- Testing: run the hook script by hand and check its JSON; check the router reports Orb as complete;
  make a throwaway character with `new_character.sh` and check the router starts it at the brief, and
  that a stage skill sent out of order sends Claude back.

## Calls I made (check these while reading)

- Screen face needs `<name>.layout.json`, and the viewer draws the face with the tutor's face code.
- STATUS.md has a `Current file:` line; later stages that change earlier work reopen that stage.
- `new-character` stays one skill with three parts.
- The viewer is a local page, not Learning Studio's demo page.
