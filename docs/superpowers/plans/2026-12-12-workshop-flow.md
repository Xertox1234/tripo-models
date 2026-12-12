# Workshop Flow Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Make character work in tripo-models one guided flow: a router loaded at every session start, a status file per character, and a gated skill for every one of the 12 pipeline stages.

**Architecture:** A project `SessionStart` hook injects the `using-workshop` router skill plus a live status table read from `characters/*/STATUS.md`. Each stage skill checks STATUS.md on entry, runs its checklist, stops for approval where the choice is the person's, records the result, and invokes the next skill. `check_character.py` gains the exit checks the face stage needs, and a reusable three.js viewer proves the face works before hand-over.

**Tech Stack:** Bash (hook, tests), Blender 5.3 Python (check script), Markdown skills, TypeScript + three.js r187 bundled with esbuild (viewer), headless Chrome (viewer test).

**Spec:** `docs/superpowers/specs/2026-12-12-workshop-flow-design.md` (approved 2026-12-12). Read it before any task.

## Global Constraints

- Standard clip names, exact: `idle`, `wave`, `think`, `point`, `nod`, `happy_hop`, `turn_point_up`.
- Screen face = a mesh with a material named exactly `FaceScreen`, with UVs, plus `<name>.layout.json` with keys `uvAspect`, `eyeU`, `eyeV`, `eyeRadiusV` (Orb's: `characters/orb/work/v3/orb.layout.json`).
- Face types offered anywhere in the flow: `screen` or `none`. Never shape keys.
- Budgets (CLAUDE.md): < 30,000 triangles, textures ≤ 1,024 px (2,048 hero), < 60 bones, GLB < 1 MB after `optimize.sh`.
- STATUS.md header lines, exact spelling: `Stage:`, `Next:`, `Waiting for:`, `Current file:`. Row states: `todo`, `doing`, `done`, `skipped (<reason>)`. A finished character has `Stage: complete`.
- Hook: matcher `startup|clear|compact`; output `{"hookSpecificOutput":{"hookEventName":"SessionStart","additionalContext":"..."}}`; bash builtins and plain reads only; always exits 0.
- Hand-over: ask each time: replace `~/projects/learning_studio/frontend/src/assets/tutor/robot.glb` + `robot.layout.json` (back both up first) or stage in `/Volumes/U34Bolt/learning_studio/<name>/`. Never commit in learning_studio.
- Sandbox: write anything under `.claude/skills/`, `.claude/hooks/` or `.claude/settings.json` with the Write/Edit tools, not shell. Git writes and Blender renders need the sandbox off.
- Git: commit only after the person has said yes to commits for this build (ask once at the start of execution). Commit steps below assume that yes.
- Python scripts stay at 0 pyright errors and 0 warnings (`npx pyright`).
- Installing tools the build needs is OK'd by the person (2026-12-12). Pin versions and record them in `package.json`; nothing goes into Learning Studio's `node_modules`.

## Review Focus

1. **A character folder with no STATUS.md** (made before this build, or by hand): the hook must still exit 0 and list it as `no STATUS.md`, and the router must offer the intake. Test in Task 3.
2. **A STATUS.md with a missing or garbled header line:** the hook prints `?` for that field rather than failing or emitting broken JSON. Test in Task 3.
3. **Skill text containing quotes, backslashes and tabs** (every skill has them): the hook's JSON must still parse. Test in Task 3 (it injects the real router skill).
4. **A face mesh whose UVs were stripped by a re-export:** `face_ok` must be false. Test in Task 1.
5. **A stage skill invoked out of order** (for example `add-face` while rig is `todo`): the skill must send Claude back to the earlier stage. Pinned by the entry-check section that Task 4's structure test requires of every stage skill.

---

## File structure

| File | Responsibility | Task |
|---|---|---|
| `scripts/check_character.py` | `--face screen\|none`, FaceScreen UV check, `--layout` and `layout_file` | 1 |
| `tests/test_check_character.sh` | Blender `--no-render` runs on Orb files, asserts on report.json | 1 |
| `scripts/status_template.md` | STATUS.md template for new characters | 2 |
| `scripts/new_character.sh` | also writes STATUS.md; `CHARACTERS_DIR` override for tests | 2 |
| `tests/test_new_character.sh` | creates a character in a temp dir and checks NOTES.md and STATUS.md | 2 |
| `characters/orb/STATUS.md`, `characters/orb/NOTES.md` | Orb marked complete; NOTES updated to v3 | 2 |
| `.claude/hooks/session-start.sh` | builds the injected context | 3 |
| `.claude/settings.json` | registers the hook | 3 |
| `tests/test_session_start.sh` | runs the hook on fixture roots, validates the JSON | 3 |
| `.claude/skills/using-workshop/SKILL.md` | router | 4 |
| `tests/test_skills.sh` | structure test for all skills | 4 |
| `.claude/skills/{character-brief,new-character,inspect-character}/SKILL.md` | reworked for the flow | 5 |
| `.claude/skills/slim-mesh/SKILL.md` | stage 6 | 6 |
| `.claude/skills/{rig-character,animate-clips}/SKILL.md` | stages 7, 8 | 7 |
| `.claude/skills/add-face/SKILL.md` | stage 9 | 8 |
| `scripts/viewer/{index.html,viewer.ts,build.sh}` | reusable tutor-faithful viewer | 9 |
| `tests/test_viewer.sh` | headless Chrome smoke test on Orb | 9 |
| `.claude/skills/export-character/SKILL.md` | stages 10 to 12; `slim-and-export` deleted | 10 |
| `CLAUDE.md`, `README.md`, `.claude/agents/model-reviewer.md` | docs and reviewer point at the flow | 11 |

Tests are plain bash scripts that print `PASS <name>` / `FAIL <name>` lines and exit non-zero on any failure; `tests/run_all.sh` (Task 4) runs them all.

---

### Task 1: Check script: screen-or-none face, UV check, layout file

**Files:**
- Modify: `scripts/check_character.py` (argument parsing near the top; the "Learning Studio compatibility" block)
- Create: `tests/test_check_character.sh`

**Interfaces:**
- Produces: CLI `--face {screen,none}` (default `screen`), `--layout PATH` (optional). Report keys under `learning_studio`: `standard_clips_missing: list[str]`, `face: str`, `face_screen_material: bool`, `face_screen_uvs: bool`, `layout_file: str | None` (absolute path when found, else null), `face_ok: bool`, `app_ready: bool`.
- Rules: `face_screen_uvs` is true when some mesh whose materials include `FaceScreen` has at least one UV layer. `layout_file` is `--layout` if given and it exists, else `<model dir>/<model stem>.layout.json` if it exists, else null. For `--face screen`: `face_ok = face_screen_material and face_screen_uvs and layout_file is not None`. For `--face none`: `face_ok = True`. `app_ready = not standard_clips_missing and face_ok`. A warning is added for each false part, naming what is missing.

- [ ] **Step 1: Write the failing test** `tests/test_check_character.sh`

Runs `Blender -b --factory-startup -P scripts/check_character.py -- <file> --out $TMPDIR/chk/<label> --no-render [...]` and asserts with `python3 -c` on report.json:
  - `v3_ok`: `characters/orb/export/orb_web.glb --layout characters/orb/work/v3/orb.layout.json` → `face_screen_uvs == True`, `layout_file` ends with `orb.layout.json`, `face_ok == True`, `app_ready == True`.
  - `v3_no_layout`: same file, no `--layout` → `layout_file is None`, `face_ok == False`, a warning contains `layout`.
  - `uvs_stripped`: make `$TMPDIR/chk/stripped.glb` with `npx --yes @gltf-transform/cli@4 optimize characters/orb/work/v3/orb_reduced_v3.glb $TMPDIR/chk/stripped.glb --compress meshopt --join false` (attribute pruning on) → with `--layout`, `face_screen_material == True`, `face_screen_uvs == False`, `face_ok == False`.
  - `face_none`: `characters/orb/export/orb_web_v1.glb --face none` → `face_ok == True`, `app_ready == False` (clips missing).
  - `shape_keys_rejected`: `--face shape_keys` → Blender's exit status is non-zero (argparse rejects it).

- [ ] **Step 2: Run it and check that it fails**

Run: `bash tests/test_check_character.sh` (in the sandbox is fine: `--no-render`; the `uvs_stripped` case needs `registry.npmjs.org` allowed)
Expected: FAIL on `v3_ok` (no `face_screen_uvs` key), `v3_no_layout`, `uvs_stripped`, `shape_keys_rejected`.

- [ ] **Step 3: Implement the rules above in `scripts/check_character.py`**

`--face` choices become `["screen", "none"]`. Read UV layers from `o.data.uv_layers` on the original (not evaluated) mesh objects in `all_meshes`. Update the module docstring's usage lines.

- [ ] **Step 4: Run the tests and pyright**

Run: `bash tests/test_check_character.sh && npx pyright`
Expected: 5 PASS lines; `0 errors, 0 warnings`.

- [ ] **Step 5: Commit**

```bash
git add scripts/check_character.py tests/test_check_character.sh
git commit -m "check: screen-or-none face, FaceScreen UV and layout checks"
```

---

### Task 2: STATUS.md template, new_character.sh, Orb marked complete

**Files:**
- Create: `scripts/status_template.md`, `tests/test_new_character.sh`, `characters/orb/STATUS.md`
- Modify: `scripts/new_character.sh`, `characters/orb/NOTES.md`

**Interfaces:**
- Produces: STATUS.md format exactly as in spec §3: the four header lines, then a 12-row table `| # | Stage | Skill | State | Approved / note |`. Skills per row: 1 `character-brief`; 2, 3, 4 `new-character`; 5 `inspect-character`; 6 `slim-mesh`; 7 `rig-character`; 8 `animate-clips`; 9 `add-face`; 10, 11, 12 `export-character`.
- New character values: `Stage: 1 brief`, `Next: character-brief`, `Waiting for: nothing`, `Current file: none`, every row `todo`.
- `new_character.sh` honours `CHARACTERS_DIR` (default `<repo>/characters`), fills `{{name}}` in the template, and makes `source/` too. NOTES.md's `Face:` line reads `(screen face / none)`.

- [ ] **Step 1: Write the failing test** `tests/test_new_character.sh`

With `CHARACTERS_DIR=$(mktemp -d)`: runs `scripts/new_character.sh testbot`, asserts `testbot/STATUS.md` exists, contains `^Stage: 1 brief$`, `^Next: character-brief$`, `^Current file: none$`, exactly 12 table rows in state `todo`, and `testbot/NOTES.md` contains `screen face / none` and not `shape keys`. A second run with the same name exits non-zero.

- [ ] **Step 2: Run it and check that it fails**

Run: `bash tests/test_new_character.sh`
Expected: FAIL (no STATUS.md; the folder is made under the repo, not the temp dir).

- [ ] **Step 3: Write `scripts/status_template.md` and update `scripts/new_character.sh`**

- [ ] **Step 4: Run the test**

Run: `bash tests/test_new_character.sh`
Expected: all PASS; nothing new under the repo's `characters/`.

- [ ] **Step 5: Write Orb's STATUS.md and update its NOTES.md**

STATUS.md: `Stage: complete`, `Next: none`, `Waiting for: nothing`, `Current file: export/orb_web.glb`; rows 1 to 4 `skipped (imported)`; 5 to 12 `done` with notes: 5 `inspect/source`, 6 `v2: 26,510 tris, reviewer PASS`, 7 `25 bones, parts parented`, 8 `v3: 7 standard clips + 7 extra`, 9 `v3: FaceScreen + work/v3/orb.layout.json`, 10 `export/orb_web.glb (v3), 0.41 MB`, 11 `inspect/web_v3: app_ready true`, 12 `work/v3 preview`.
NOTES.md: Face line → FaceScreen made from the visor in v3 (`work/make_tutor_v3.py`), layout `work/v3/orb.layout.json`; Clips line → v3 renamed five and added `happy_hop`, `turn_point_up`; Files → `export/orb_web.glb` is v3 (same bytes as `orb_web_v3.glb`), report `inspect/web_v3/`; delete the "Open:" decision; add a decision line for 2026-12-12 v3.

- [ ] **Step 6: Re-check Orb with the Task 1 script, to confirm STATUS.md's claims**

Run: `Blender -b --factory-startup -P scripts/check_character.py -- characters/orb/export/orb_web.glb --layout characters/orb/work/v3/orb.layout.json --out characters/orb/inspect/web_v3 --no-render`, then read `learning_studio.app_ready`.
Expected: `true`. (Re-render the sheet later with the sandbox off if wanted.)

- [ ] **Step 7: Commit**

```bash
git add scripts/status_template.md scripts/new_character.sh tests/test_new_character.sh characters/orb/STATUS.md characters/orb/NOTES.md characters/orb/inspect/web_v3/report.json
git commit -m "status: STATUS.md per character; Orb marked complete"
```

---

### Task 3: Session hook

**Files:**
- Create: `.claude/hooks/session-start.sh`, `.claude/settings.json`, `tests/test_session_start.sh`, `tests/fixtures/hook/` (fixture roots)

**Interfaces:**
- Consumes: STATUS.md header lines (Task 2); `.claude/skills/using-workshop/SKILL.md` (Task 4; until then the script injects the fallback line `using-workshop skill missing: run the flow by reading CLAUDE.md`).
- Produces: `session-start.sh [ROOT]` (ROOT defaults to the project root, found from `$CLAUDE_PROJECT_DIR`, else the script's `../..`). Context text = `<EXTREMELY_IMPORTANT>` + the router skill + `## Characters` + one line per `characters/*/` folder: `- <name>: stage <Stage>, next <Next>, waiting for <Waiting for>, file <Current file>`, or `- <name>: no STATUS.md (run the intake)`. A missing header field prints `?`. Escaping follows superpowers' `escape_for_json` (backslash, quote, newline, CR, tab).
- `.claude/settings.json`: `{"hooks":{"SessionStart":[{"matcher":"startup|clear|compact","hooks":[{"type":"command","command":"\"$CLAUDE_PROJECT_DIR\"/.claude/hooks/session-start.sh"}]}]}}`.

- [ ] **Step 1: Write the failing test** `tests/test_session_start.sh`

Fixtures under `tests/fixtures/hook/`: `ok/` (one character with a full STATUS.md, a skill file containing `"quotes"`, a `\backslash` and a tab), `nostatus/` (a character folder with no STATUS.md), `garbled/` (a STATUS.md missing `Next:`). For each: run the script with the fixture as ROOT, assert exit 0, `python3 -c 'import json,sys; d=json.load(sys.stdin); c=d["hookSpecificOutput"]["additionalContext"]'` parses, and:
  - `ok`: context contains the skill's quoted text intact and `stage 4 generate, next new-character (generate)`.
  - `nostatus`: contains `no STATUS.md (run the intake)`.
  - `garbled`: contains `next ?`.
  - `real`: run on the real repo root: contains `orb: stage complete`.

- [ ] **Step 2: Run it and check that it fails**

Run: `bash tests/test_session_start.sh`
Expected: FAIL (script missing).

- [ ] **Step 3: Write `.claude/hooks/session-start.sh` (Write tool) and make it executable**

`chmod +x` needs the sandbox off, or invoke it as `bash .claude/hooks/session-start.sh` in settings.json instead. Pick one and keep settings.json and the tests consistent.

- [ ] **Step 4: Run the test**

Run: `bash tests/test_session_start.sh`
Expected: 4 PASS.

- [ ] **Step 5: Write `.claude/settings.json` (Write tool; the person approves it)**

- [ ] **Step 6: Commit**

```bash
git add .claude/hooks/session-start.sh .claude/settings.json tests/test_session_start.sh tests/fixtures/hook
git commit -m "flow: SessionStart hook injecting the router and character status"
```

---

### Task 4: Router skill and the skill structure test

**Files:**
- Create: `.claude/skills/using-workshop/SKILL.md`, `tests/test_skills.sh`, `tests/run_all.sh`

**Interfaces:**
- Produces, for every later skill task, the **stage skill frame** that `tests/test_skills.sh` enforces on every skill named in the STATUS template's Skill column:
  - frontmatter `name:` equal to its folder name, and a `description:`;
  - headings `## Entry check`, `## Checklist`, `## Exit`;
  - the Entry check names `STATUS.md` and says to invoke the earlier stage's skill when an earlier row is `todo` or `doing`;
  - the Exit section names `Current file:` and the next skill by name, and that name is an existing skill folder (for stage 12: `none`, the character is `complete`);
  - no mention of `shape key` as a face option.
- The test checks a skill only once its folder exists and lists the missing ones as `PENDING` (not FAIL), so it can run from this task on. Task 11 makes PENDING a failure.
- `using-workshop` content (spec §2): every character request goes through STATUS.md; new character → `character-brief`; imported model → the intake steps (spec §5, written out here); "where are we" → the status table; quick checks bypass the flow; `Stage: complete` characters are left alone unless asked; the "Going back" rule from spec §3 (a stage that changes earlier work reopens that row, updates `Current file:`, and re-runs the check and reviewer) applies to every stage; when STATUS.md and the folders disagree (for example `Current file:` names a missing file), say so before continuing; announce each stage ("Stage 7, rig: using rig-character."); a red-flags table of at least 5 rows (for example "I'll skip the check, it's a small fix", "I know the next stage, no need to read STATUS.md", "The person said 'looks good' so I'll mark it approved" → approval means an explicit yes to the specific thing, recorded with the date).
- `tests/run_all.sh` runs every `tests/test_*.sh` and exits non-zero if any fails.

- [ ] **Step 1: Write `tests/test_skills.sh` and `tests/run_all.sh`**

- [ ] **Step 2: Run the skill test and check that it fails**

Run: `bash tests/test_skills.sh`
Expected: FAIL: `character-brief`, `new-character`, `inspect-character` lack the frame sections (and `slim-and-export` is ignored, as it isn't in the template).

- [ ] **Step 3: Write `using-workshop/SKILL.md` (Write tool)**

- [ ] **Step 4: Run the hook test again and check the real router is injected**

Run: `bash tests/test_session_start.sh && bash .claude/hooks/session-start.sh | grep -c "using-workshop"`
Expected: 4 PASS; count ≥ 1.

- [ ] **Step 5: Commit**

```bash
git add .claude/skills/using-workshop tests/test_skills.sh tests/run_all.sh
git commit -m "flow: using-workshop router and skill structure test"
```

---

### Task 5: Rework character-brief, new-character and inspect-character for the flow

**Files:**
- Modify: `.claude/skills/character-brief/SKILL.md`, `.claude/skills/new-character/SKILL.md`, `.claude/skills/inspect-character/SKILL.md` (Edit tool)

**Interfaces:**
- Consumes: the stage skill frame (Task 4), STATUS.md format (Task 2), check flags (Task 1).
- `character-brief`: Face question offers `screen face` or `none` only; Exit sets row 1 `done` with the approval date, `Next: new-character (concept)`.
- `new-character`: Entry check reads `Next:` to pick its part: `(concept)`, `(views)` or `(generate)`, each with its approval stop (spec §4 table) and its own exit updating rows 2, 3, 4 and `Current file:` (`concept/chosen.png`, `views/`, the picked `work/` copy). The generate part's exit sets `Next: inspect-character`. Remove the "Hand over" section's free-form next steps; the flow replaces them.
- `inspect-character`: keeps working alone with no gates (state that in its first lines). When invoked as stage 5 from the flow (STATUS.md has `Next: inspect-character`), its Exit sets row 5 `done` with the reviewer verdict and `Next: slim-mesh`. Pass `--face` from NOTES.md and `--layout` when a layout file exists.

- [ ] **Step 1: Edit the three skills**

- [ ] **Step 2: Run the skill test**

Run: `bash tests/test_skills.sh`
Expected: PASS for `using-workshop`, `character-brief`, `new-character`, `inspect-character`; others PENDING.

- [ ] **Step 3: Commit**

```bash
git add .claude/skills/character-brief .claude/skills/new-character .claude/skills/inspect-character
git commit -m "flow: brief, new-character and inspect run as gated stages"
```

---

### Task 6: slim-mesh (stage 6)

**Files:**
- Create: `.claude/skills/slim-mesh/SKILL.md`

**Interfaces:**
- Content: sections 1 to 3 of the current `slim-and-export` (measure, sort the parts, reduce), and the reduction lessons from its "Lessons from Orb" (decimate ratios, Data Transfer normals and baking, no Quad Remesher on layered shells, spend triangles on the head). The approval stop is only for deleting a stray. Exit: check + `model-reviewer` PASS against `inspect/source`, row 6 `done` with the triangle count, `Current file:` = the reduced `.blend`, `Next: rig-character`.
- Do not delete `slim-and-export` yet (Task 10 does).

- [ ] **Step 1: Write the skill**
- [ ] **Step 2: Run `bash tests/test_skills.sh`.** Expected: `slim-mesh` PASS.
- [ ] **Step 3: Commit** `git add .claude/skills/slim-mesh && git commit -m "flow: slim-mesh stage skill"`

---

### Task 7: rig-character and animate-clips (stages 7, 8)

**Files:**
- Create: `.claude/skills/rig-character/SKILL.md`, `.claude/skills/animate-clips/SKILL.md`

**Interfaces:**
- `rig-character`: branch on the brief's body type. Rigid robot: a simple armature, every part parented to a bone, no skin weights (CLAUDE.md "Rigid parts"); floating: the same, with no leg bones. Bending body: Auto-Rig Pro. Exit check: bones < 60, `verts_over_4_influences` 0 on every object, no stray. Row 7, `Current file:`, `Next: animate-clips`. No approval stop.
- `animate-clips`: make the seven standard clips with their exact names, plus the brief's extra clips; Auto-Rig Pro Remap where a source animation exists. Point at `characters/orb/work/make_tutor_v3.py` sections 1 and 2 as the worked example (renaming actions and NLA tracks; keying `happy_hop` and `turn_point_up`; the note that a raised arm hides behind a big head). Approval stop: show a preview of each clip (render a few frames per clip into `work/clips/<clip>.png`, or a short video, which is the builder's call) and ask. Exit check: `learning_studio.standard_clips_missing == []`. `Next: add-face`.

- [ ] **Step 1: Write both skills**
- [ ] **Step 2: Run `bash tests/test_skills.sh`.** Expected: both PASS.
- [ ] **Step 3: Commit** `git add .claude/skills/rig-character .claude/skills/animate-clips && git commit -m "flow: rig and clips stage skills"`

---

### Task 8: add-face (stage 9)

**Files:**
- Create: `.claude/skills/add-face/SKILL.md`

**Interfaces:**
- Face `none`: set row 9 `skipped (no face in brief)` and move on; there is no approval stop.
- Face `screen`: steps taken from `make_tutor_v3.py` sections 4 and 5: a separate `FaceScreen` mesh and material (dark glossy base; emissive is set by the app); a front-projected UV layer in world space at rest, u across and v up; remove the UVs from every other mesh; write `<name>.layout.json` (`uvAspect` = screen width / height, `eyeU`, `eyeV`, `eyeRadiusV` from the eye placement in the brief or the modelled eyes) next to the work GLB; remove modelled eyes if the screen replaces them. If this changes a part that clean-up reduced, reopen row 6 as the spec's "Going back" rule says.
- Approval stop: show the face in the viewer (Task 9's `scripts/viewer`) with each expression, and ask.
- Exit check: `check_character.py --face screen --layout <file>` → `face_ok` true. `Current file:`, `Next: export-character`.

- [ ] **Step 1: Write the skill**
- [ ] **Step 2: Run `bash tests/test_skills.sh`.** Expected: `add-face` PASS.
- [ ] **Step 3: Commit** `git add .claude/skills/add-face && git commit -m "flow: add-face stage skill"`

---

### Task 9: Reusable tutor viewer

**Files:**
- Create: `scripts/viewer/index.html`, `scripts/viewer/viewer.ts`, `scripts/viewer/build.sh`, `tests/test_viewer.sh`
- Modify: `.gitignore` (add `scripts/viewer/viewer.js`)

**Interfaces:**
- `viewer.ts` = `characters/orb/work/v3/preview.ts` generalised: the GLB and layout come from URL parameters `?glb=<url>&layout=<url>[&framing=bust]` instead of fixed names; the camera frames the model's bounding box instead of Orb's fixed numbers. It also writes the `__preview` state (`ready`, `error`, `faceMaterials`, `clips`, `missing`) as JSON into `<pre id="status">` once the first frame has rendered, so a headless DOM dump can read it.
- esbuild is installed once as a pinned dev dependency of this folder (the person has OK'd installs): `npm init -y` if there is no `package.json`, then `npm install --save-dev --save-exact esbuild` (needs `registry.npmjs.org`); `node_modules/` is already git-ignored; commit `package.json` and `package-lock.json`.
- `build.sh`: `NODE_PATH=$HOME/projects/learning_studio/frontend/node_modules node_modules/.bin/esbuild scripts/viewer/viewer.ts --bundle --format=esm --alias:@tutor=$HOME/projects/learning_studio/frontend/src/components/tutor --outfile=scripts/viewer/viewer.js` (three r187 from Learning Studio, the same as the app). It fails with a clear message if Learning Studio's `node_modules/three` is missing.
- Serve the repo root: `python3 -m http.server 8765` from `/Users/williamtower/projects/tripo-models`, then open `http://localhost:8765/scripts/viewer/index.html?glb=/characters/<name>/export/<name>_web.glb&layout=/...`.

- [ ] **Step 1: Write the failing test** `tests/test_viewer.sh`

Starts the server on port 8765 in the background, runs `"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" --headless=new --use-angle=swiftshader --virtual-time-budget=15000 --dump-dom "<url for Orb: glb=/characters/orb/export/orb_web.glb&layout=/characters/orb/work/v3/orb.layout.json>"`, extracts the `#status` JSON, and asserts `ready == true`, `faceMaterials >= 1`, `missing == []`. A second URL with `glb=/characters/orb/export/orb_web_v1.glb` asserts `missing` contains `happy_hop`. Kills the server on exit (trap). Runs with the sandbox off (Chrome).

- [ ] **Step 2: Run it and check that it fails**

Run: `bash tests/test_viewer.sh`
Expected: FAIL (no viewer).

- [ ] **Step 3: Write `index.html`, `viewer.ts`, `build.sh`; run `bash scripts/viewer/build.sh`**

- [ ] **Step 4: Run the test**

Run: `bash tests/test_viewer.sh`
Expected: 2 PASS.

- [ ] **Step 5: Take one screenshot to check by eye**

Run Chrome headless with `--screenshot=$TMPDIR/orb_viewer.png --window-size=420,560` on the Orb URL and look at it: Orb visible, the face drawn on the visor.

- [ ] **Step 6: Commit**

```bash
git add scripts/viewer/index.html scripts/viewer/viewer.ts scripts/viewer/build.sh tests/test_viewer.sh .gitignore package.json package-lock.json
git commit -m "viewer: reusable tutor-faithful viewer with headless smoke test"
```

---

### Task 10: export-character (stages 10 to 12); retire slim-and-export

**Files:**
- Create: `.claude/skills/export-character/SKILL.md`
- Delete: `.claude/skills/slim-and-export/` (its content now lives in `slim-mesh` and here)

**Interfaces:**
- Consumes: `optimize.sh`, `check_character.py --layout`, `model-reviewer`, `scripts/viewer` (Task 9).
- Content: Blender export call and `use_visible=True` note (from `slim-and-export` §4); `optimize.sh` (now with `--prune-attributes false`); the export lessons (bake modifiers before export; optimize merges identical materials; a build script can overwrite a reduced file); copy `<name>.layout.json` next to the web GLB in `export/`. Stage 11: check with `--layout`, `app_ready` true, reviewer PASS against `inspect/source`. Stage 12: viewer smoke test, plus a screenshot saved to `inspect/web/viewer.png` (the reviewer reads `inspect/**/viewer*.png`). Approval stop: hand-over per Global Constraints (ask each time; back up; never commit). Exit: rows 10 to 12 `done`, `Stage: complete`, `Next: none`, `Current file: export/<name>_web.glb`.

- [ ] **Step 1: Write the skill and delete `slim-and-export`**

Check first that nothing else still names `slim-and-export`: `grep -rn "slim-and-export" .claude CLAUDE.md README.md` should list only files Task 11 rewrites.

- [ ] **Step 2: Run `bash tests/test_skills.sh`.** Expected: all 10 skills PASS, none PENDING.
- [ ] **Step 3: Commit** `git add -A .claude/skills && git commit -m "flow: export-character stage skill; retire slim-and-export"`

---

### Task 11: Docs, reviewer, and the end-to-end walk-through

**Files:**
- Modify: `CLAUDE.md` (Skills and Pipeline sections; "Face (screen face or none)"), `README.md` (a "How a character gets made" section with the 12-row stage table, and the new check flags `--layout`, `--face screen|none`), `.claude/agents/model-reviewer.md` (read `STATUS.md` alongside NOTES.md; FAIL when `face_ok` is false for a screen face, which now includes UVs and the layout file), `tests/test_skills.sh` (PENDING becomes FAIL)

- [ ] **Step 1: Edit the docs and the reviewer; make PENDING fail**

- [ ] **Step 2: Run everything**

Run: `bash tests/run_all.sh && npx pyright` (with the sandbox off, for the viewer and Blender tests)
Expected: every test PASS; pyright 0/0.

- [ ] **Step 3: Walk through the flow by hand**

1. `bash .claude/hooks/session-start.sh | python3 -c 'import json,sys;print(json.load(sys.stdin)["hookSpecificOutput"]["additionalContext"][-400:])'` → the status table shows `orb: stage complete`.
2. `CHARACTERS_DIR=$TMPDIR/walk scripts/new_character.sh walkbot`, then run the hook with a fixture root pointing at `$TMPDIR/walk` → `walkbot: stage 1 brief, next character-brief`.
3. In a fresh Claude session (ask the person to start one, or `/clear`): say "carry on with orb" → the router reports it complete and does not start a stage. Say "check characters/orb/export/orb_web.glb" → `inspect-character` runs with no gates.

- [ ] **Step 4: Commit**

```bash
git add CLAUDE.md README.md .claude/agents/model-reviewer.md tests/test_skills.sh
git commit -m "docs: CLAUDE.md, README and reviewer point at the workshop flow"
```
