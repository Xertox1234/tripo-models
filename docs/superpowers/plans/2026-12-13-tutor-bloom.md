# Tutor Bloom Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** A bloom module in Learning Studio's tutor code, used by the workshop viewer and available to the app per character, that makes a tutor's emissive map spill a faint light past its outline.

**Architecture:** One module, `tutorBloom.ts`, in Learning Studio draws the scene twice: once with lights and environment off (emission only) into a small fixed-height target that `UnrealBloomPass` blurs, once normally; it adds the blurred light to the normal picture and finishes with `OutputPass`. The viewer imports it through a build alias that falls back to a stand-in when the app's checkout has no module. No app kit turns bloom on in this plan.

**Tech Stack:** three 0.187 (`three/addons/postprocessing/`), TypeScript, esbuild (viewer bundle), vitest (app), bash + headless Chrome with SwiftShader (viewer tests).

**Spec:** `docs/superpowers/specs/2026-12-13-tutor-bloom-design.md`

## Global Constraints

- Two repositories. Workshop: `~/projects/tripo-models`. App: `~/projects/learning_studio` (work only in the worktree made in Task 1; never edit its main checkout).
- Commit in the workshop only if the person said to when starting this plan. Never commit in Learning Studio without asking first. Never push either.
- No new package in either repo. three comes from the app's `node_modules` (0.187.0).
- No change to Learning Studio's Content Security Policy; no WebAssembly; no `blob:` fetch.
- A character with no bloom setting is drawn by `renderer.render(scene, camera)` exactly as today: no composer, no render target, no extra import executed at draw time.
- Robot, Floater, Orb, Shard and Alto kits get no `bloom` entry in any commit.
- Headless Chrome and anything that renders needs the sandbox off. `npx pyright` in the workshop stays at 0 errors, 0 warnings (no Python is expected to change).
- Model files (`.glb`, images) are git-ignored and exist only in the main workshop checkout. The viewer tests find them through `MODELS_ROOT` (Task 1). Nothing is written into the main checkout.
- In both repos add files to git by name, never `git add -A`: each worktree has an untracked `node_modules` (a symlink in the app's).
- The bloom module is loaded with a dynamic `import()` only when a kit has `bloom`, so tutors without it download no bloom code. The viewer imports it statically.
- Skill files under `.claude/skills/` are edited only with the Edit or Write tool.
- Plain words in every comment and message, in the style of the files being edited.

## Review Focus

- **Glowing areas at double brightness:** `UnrealBloomPass` writes input plus bloom to its output. Adding that output to the normal picture doubles every lit area. Only the blurred light may be added (Task 3 test `strength 0 is the plain picture`).
- **State left changed after the emission-only draw:** lights hidden, `scene.environmentIntensity` 0, or face emission scaled, if a draw throws part-way. The next normal frame would be dark. Restore in `finally` (Task 3 test `normal picture unchanged by bloom's first pass`).
- **A paused tutor after a resize:** `resize()` in `avatarScene.ts` redraws because a paused tutor has no next frame; with bloom that redraw must go through the module after its targets were resized (Task 5 hand check, step 4).
- **Context loss and dispose:** the module's render targets and pass materials must be released in `dispose()` before `renderer.dispose()`; a tutor swapped ten times must not grow GPU memory (Task 5 hand check, step 5).
- **Glow cut by the canvas edge on the 84 px bust view:** a straight edge in the glow (Task 4 test `no changed pixel on the canvas edge`).

---

### Task 1: Working copies and a viewer that can be sized, lit and measured

**Files:**
- Modify: `scripts/viewer/viewer.ts`, `scripts/viewer/index.html`, `scripts/viewer/build.sh`, `tests/test_viewer.sh`
- Create: `scripts/viewer/bloomStub.ts`

**Interfaces:**
- Produces (viewer URL parameters): `w`, `h` (canvas CSS pixels, default 420 and 560), `dpr` (pixel ratio, default 1), `bg` (`dark` default, or `light`), `bloom` (`1` to ask for bloom), `strength`, `radius`, `face` (numbers), `speak` (`1` holds the face at the speaking pulse's peak), `measure` (`1` adds the `glow` block to `#status`).
- Produces (`#status` JSON): `bloom`: `"off"` (not asked for), `"on"`, or `"unavailable"` (asked for, but no module or the module declined); `bloomSettings`: `{strength, radius, face}` when on.
- Produces (build): alias `@tutor-bloom` resolves to `$LS_FRONTEND/src/components/tutor/tutorBloom.ts` when that file exists and `VIEWER_BLOOM_STUB` is not `1`, else to `scripts/viewer/bloomStub.ts`. `LS_NODE_MODULES` (default `$LS_FRONTEND/node_modules`) says where three is. `VIEWER_OUT` (default `scripts/viewer/viewer.js`) names the bundle.
- Produces (tests): `tests/test_viewer.sh` serves a temporary folder holding two symlinks, `scripts` to this checkout's and `characters` to `${MODELS_ROOT:-$ROOT}/characters`, so a worktree with no model files can test against the main checkout's. It builds two bundles: the normal one, and `viewer.stub.js` with `VIEWER_BLOOM_STUB=1`, picked in the page with `?bundle=stub`.
- Produces (`bloomStub.ts`): the same exports as Task 2's module, with `createTutorBloom` returning `undefined`.

- [ ] **Step 1: Make the working copies.** In the workshop, create branch `claude/tutor-bloom` from `main` in a new worktree and cherry-pick nothing; copy the spec and this plan into it from `claude/custom-blender-addons-aabb04`. In the app: `git -C ~/projects/learning_studio worktree add .claude/worktrees/tutor-bloom -b feat/tutor-bloom main` (sandbox off), then symlink `frontend/node_modules` to the main checkout's. In the workshop worktree run `npm install` (sandbox off; it installs esbuild only).
  Expected: both worktrees exist; `git -C <app worktree> status --short` shows at most the untracked `frontend/node_modules`; `node_modules/.bin/esbuild` exists in the workshop worktree.
- [ ] **Step 2: Write the failing tests** in `tests/test_viewer.sh` (new `check` lines; all runs use `MODELS_ROOT=~/projects/tripo-models`):
  - `"orb: bloom off by default"`: `s.get('bloom') == 'off'`
  - `"orb: bloom asked for with no module is unavailable, still ready"`: URL adds `&bloom=1&bundle=stub`; `s.get('ready') is True and s.get('bloom') == 'unavailable'`
  - `"orb: canvas takes w, h and dpr"`: URL adds `&w=84&h=105&dpr=1.5`; `s.get('canvas') == [126, 157]` (device pixels; three's `setSize` rounds down)
- [ ] **Step 3: Run** `bash tests/test_viewer.sh` (sandbox off). Expected: the two existing checks PASS (after the serving change in Step 4 they still must), the three new ones FAIL.
- [ ] **Step 4: Implement.** `test_viewer.sh`: the temporary serve folder and the two bundles. `build.sh`: the alias, `VIEWER_BLOOM_STUB`, `VIEWER_OUT` and `LS_NODE_MODULES` above. `index.html`: load `viewer.stub.js` when the URL has `bundle=stub`. `bloomStub.ts`: the stand-in. `viewer.ts`: read the parameters, size the canvas and call `renderer.setPixelRatio(dpr)` before `setSize`, set the page for `bg` (dark: today's `#1d2230`; light: `#f5f7fb`; each with the app's radial pool from `tutor-avatar.css` and the theme's `--t-glow`), hold speaking at the pulse peak for `speak=1`, import `createTutorBloom` from `@tutor-bloom`, call it only when `bloom=1`, draw through it when it returns a module and through `renderer.render` otherwise, and add `bloom`, `bloomSettings` and `canvas` to the status. `index.html`: no fixed canvas size in CSS when `w`/`h` are given.
- [ ] **Step 5: Run** `bash tests/test_viewer.sh`. Expected: all five PASS.
- [ ] **Step 6: Checkpoint.** Commit if allowed (see Global Constraints): `Viewer: canvas size, light page and a bloom switch with a stand-in`.

### Task 2: The parts of the module that need no GPU

**Files (app worktree, `frontend/src/components/tutor/`):**
- Create: `tutorBloom.ts`, `tutorBloom.test.ts`

**Interfaces:**
- Produces:
  ```ts
  export interface BloomSettings { strength: number; radius: number; face?: number }
  export interface TutorBloom {
    /** Draws one frame: the scene with its glow. */
    render(): void
    /** Call after the renderer's own setSize, with the canvas's CSS size and pixel ratio. */
    setSize(width: number, height: number, pixelRatio: number): void
    dispose(): void
  }
  export const BLOOM_REFERENCE_HEIGHT = 280
  export function bloomTargetSize(width: number, height: number): { width: number; height: number }
  export function supportsBloom(renderer: Pick<WebGLRenderer, 'extensions'>): boolean
  export function createTutorBloom(
    renderer: WebGLRenderer, scene: Scene, camera: Camera,
    settings: BloomSettings, faceMaterials: readonly MeshStandardMaterial[],
  ): TutorBloom | undefined
  ```
- `bloomTargetSize`: the size of the emission-only picture and its blur. Always `BLOOM_REFERENCE_HEIGHT` tall, width from the canvas's aspect, whatever the canvas size or pixel ratio. This is what makes the glow the same fraction of the tutor at 84 px and at 420 px, and keeps the blur's cost constant.
- `supportsBloom`: true only with `EXT_color_buffer_half_float` or `EXT_color_buffer_float`. (three 0.187 is WebGL 2 only; `capabilities.isWebGL2` is always true and says nothing.)
- `createTutorBloom` returns `undefined` when `supportsBloom` is false. It does not catch its own errors; callers wrap it (Task 5).

- [ ] **Step 1: Write the failing tests** in `tutorBloom.test.ts`:
  - `bloomTargetSize(420, 560)` equals `{ width: 210, height: 280 }`; `bloomTargetSize(84, 105)` equals `{ width: 224, height: 280 }`; `bloomTargetSize(126, 158)` has height 280 (pixel ratio does not matter); a zero or negative size gives `{ width: 1, height: 1 }`.
  - `supportsBloom` is false with neither extension (`extensions.has` returns false); true with either one.
  - `createTutorBloom` with an unsupported fake renderer returns `undefined` and touches neither scene nor camera.
- [ ] **Step 2: Run** `npx vitest run src/components/tutor/tutorBloom.test.ts` in the app worktree's `frontend/`. Expected: FAIL, module not found.
- [ ] **Step 3: Implement** the interface block, `bloomTargetSize`, `supportsBloom`, and `createTutorBloom` up to the `undefined` return (the drawing comes in Task 3; until then it may return `undefined` always).
- [ ] **Step 4: Run** the same command. Expected: PASS. Then `npm run type-check` and `npm run lint` in `frontend/`. Expected: clean.
- [ ] **Step 5: Checkpoint.** Ask before committing in the app.

### Task 3: Drawing with bloom, proven in the viewer

**Files:**
- Modify (app worktree): `frontend/src/components/tutor/tutorBloom.ts`
- Modify (workshop): `scripts/viewer/viewer.ts`, `tests/test_viewer.sh`

**Interfaces:**
- Consumes: Task 1's parameters and status; Task 2's `createTutorBloom`.
- Produces (`#status` with `measure=1`): `glow: { outside: number, edge: number, bodyDelta: number, coreRatio: number, baseDelta: number, zeroDelta: number }`, all from canvas readbacks of one held frame (`clip=idle&t=0`), laid over the page's base colour:
  - `outside`: pixels with alpha 0 in the bloom-off picture whose colour differs from it by more than 4/255 in any channel in the bloom-on picture.
  - `edge`: how many of those lie on the canvas's outermost row or column.
  - `bodyDelta`: mean absolute change, 0 to 1, over pixels inside the outline that are further than 12% of the canvas height from any pixel the emission-only picture lights above 0.05.
  - `coreRatio`: mean brightness of the pixels the emission-only picture lights above 0.5, bloom on divided by bloom off.
  - `baseDelta`: largest channel difference, 0 to 255, between a plain `renderer.render` picture taken before the first bloom frame and one taken after it.
  With `bloom` not `on`, `glow` compares the plain picture with itself.
  - `zeroDelta`: largest channel difference, 0 to 255, between the bloom-off picture and a bloom frame drawn at strength 0 (the viewer builds a second module for this when measuring). It is the check that the path through the targets, tone mapping, sRGB and alpha changes nothing by itself, and that lit areas are not added twice.
  Readbacks are premultiplied: a pixel over the page is `rgb + (1 - a) * page`. The viewer makes its own emission-only picture for `bodyDelta` and `coreRatio` (lights hidden, environment 0, plain `renderer.render`, then restored); the module's interface is not widened for it.
- All tests in this task run with `LS_FRONTEND` set to the app worktree's `frontend` and `LS_NODE_MODULES` to the main checkout's `frontend/node_modules`.

- [ ] **Step 1: Write the failing tests** in `tests/test_viewer.sh`, on `characters/shard/export/app/shard.glb` with `shard.layout.json`, `clip=idle&t=0&measure=1`, default size, `strength=0.2&radius=0.2`:
  - `"shard: bloom on"`: `bloom=1`; `s['bloom'] == 'on'`
  - `"shard dark: glow leaves the outline"`: `s['glow']['outside'] > 500`
  - `"shard light: glow leaves the outline"`: `bg=light`; `s['glow']['outside'] > 500`
  - `"shard: off against off changes nothing"`: no `bloom`; `s['glow']['outside'] == 0 and s['glow']['bodyDelta'] == 0`
  - `"shard: the body stays dark"`: `s['glow']['bodyDelta'] < 0.02`
  - `"shard: strength 0 is the plain picture"`: `s['glow']['zeroDelta'] <= 3`
  - `"shard: core is not doubled"`: `s['glow']['coreRatio'] < 1.25` (weak alone: her ears already clip to white; the strength 0 check is the real guard)
  - `"shard: normal picture unchanged by bloom's first pass"`: `s['glow']['baseDelta'] <= 1`
  - `"orb: still off and ready"` (existing Orb URL): `s['bloom'] == 'off' and s['ready'] is True`
- [ ] **Step 2: Run** `bash tests/test_viewer.sh`. Expected: the new Shard checks FAIL (`bloom` is `unavailable`, no `glow` block); earlier checks PASS.
- [ ] **Step 3: Implement the measuring** in `viewer.ts` (the `glow` block above, using `readPixels` on the canvas, which already keeps its drawing buffer).
- [ ] **Step 4: Implement the drawing** in `createTutorBloom`, following the spec's "Drawing a frame with bloom on":
  - Emission-only draw: hide every light in the scene, set `scene.environmentIntensity` to 0, scale each face material's `emissiveIntensity` by `settings.face ?? 1`; restore all three in `finally`.
  - Blur it with `UnrealBloomPass` at threshold 0, sized by `bloomTargetSize`.
  - Normal draw into a half-float target with 4 samples at the canvas's device size.
  - Add only the blurred light. `UnrealBloomPass.render()` in 0.187 combines its blurred mips into `renderTargetsHorizontal[0]` and only then adds that to its input (read in the app's `node_modules`); use that texture, not the pass's output.
  - Output alpha is the normal picture's alpha plus the largest channel of the added light, clamped to 1.
  - Finish with `OutputPass`.
  - `setSize` resizes the normal target to the device size and the bloom targets to `bloomTargetSize`. `dispose` releases every target, pass and material the module made.
- [ ] **Step 5: Run** `bash tests/test_viewer.sh`. Expected: all PASS. If `outside` on the light page is under 500 at these settings, raise the test's `strength`, not the tolerance.
- [ ] **Step 6: Run** the app's `npx vitest run src/components/tutor`, `npm run type-check`, `npm run lint`. Expected: clean.
- [ ] **Step 7: Checkpoint** in both repos (ask first in the app).

### Task 4: Every size the app uses

**Files:**
- Modify (workshop): `tests/test_viewer.sh`; (app worktree) `tutorBloom.ts` only if a test fails.

**Interfaces:**
- Consumes: Task 3's `glow` block.

- [ ] **Step 1: Write the tests**, Shard, `bloom=1&measure=1&clip=idle&t=0&strength=0.2&radius=0.2`, each on `bg=dark` and `bg=light`:
  - `"step player size"`: `w=84&h=105&dpr=1.5&framing=bust`; `s['glow']['outside'] > 20 and s['glow']['edge'] == 0`
  - `"landing size"`: `w=360&h=450&dpr=1.5`; `s['glow']['outside'] > 500 and s['glow']['edge'] == 0`
  - `"same look at both sizes"`: the fraction `outside / (canvas width * canvas height)` at 84 px full body (`w=84&h=112&dpr=1`) is within a factor of 1.5 of the fraction at `w=420&h=560&dpr=1`. (Two status reads compared in the shell; add a small helper beside `check`.)
- [ ] **Step 2: Run** `bash tests/test_viewer.sh`. Expected: PASS if Task 2's fixed-height target does its job. A FAIL on `edge` at the bust size is a real finding. The spec says to turn the glow down, never clip it: fade the added light to nothing over the outer 6% of the canvas inside the module's adding step, then re-run. Record it in the ledger as a ruling.
- [ ] **Step 3: Checkpoint.**

### Task 5: The app can use it

**Files (app worktree, `frontend/src/components/tutor/`):**
- Modify: `avatarScene.ts`
- Test: existing `characters.test.ts`, `TutorAvatarCanvas.test.tsx` (unchanged, must pass)

**Interfaces:**
- Consumes: `createTutorBloom`, `BloomSettings`, `TutorBloom`.
- Produces: `Kit` gains `bloom?: BloomSettings`, documented in the file's comment style. No kit sets it.

- [ ] **Step 1: Write the failing test** in `tutorBloom.test.ts`: importing `avatarScene.ts`'s kits is not possible (not exported), so the guard is a source test in the style of `characters.test.ts`: read `avatarScene.ts` as text and assert `bloom?: BloomSettings` is declared in `Kit` and that no line matches `^\s+bloom:\s*\{` (no kit opts in).
- [ ] **Step 2: Run** it. Expected: FAIL on the missing declaration.
- [ ] **Step 3: Implement** in `createAvatarScene`:
  - After the model is dressed (so `faceMaterials` is complete), when `kit.bloom` is set: `await import('./tutorBloom')` and `createTutorBloom(...)`, both inside `try`/`catch`; on a throw or `undefined`, carry on with no bloom.
  - One local `draw()` that calls `bloom.render()` when there is a module and `renderer.render(scene, camera)` otherwise; use it in `frame()`, `gazeStep()` and `resize()`.
  - `resize()` calls `bloom.setSize(width, height, renderer.getPixelRatio())` after `renderer.setSize` and before `draw()`.
  - `dispose()` calls `bloom.dispose()` before `renderer.dispose()`.
- [ ] **Step 4: Run** `npx vitest run src/components/tutor`, `npm run type-check`, `npm run lint`. Expected: clean.
- [ ] **Step 5: Hand check, nothing committed.** In the app worktree only, give Shard's kit `bloom: { strength: 0.2, radius: 0.2 }`, start the app's dev server on its usual port (3000 to 3002), and shoot in the built-in browser:
  1. the tutor demo page, full body, dark and light theme;
  2. a step player with Shard as tutor (84 px slot);
  3. a paused tutor while the pointer moves (eyes follow; the glow stays);
  4. the window resized while paused (the picture is redrawn with its glow);
  5. the tutor switched to Orb and back ten times (no console errors, no WebGL context warning).
  Then remove the local `bloom` line and confirm `git diff` shows no kit entry. Write what was seen in `characters/shard/NOTES.md` in the workshop.
- [ ] **Step 6: Review.** Run the app's `/code-review` on the worktree's diff, as its `CLAUDE.md` asks; fix real findings and re-run Step 4.
- [ ] **Step 7: Checkpoint** (ask first).

### Task 6: The faint level, the person's yes, and tidying up

**Files (workshop):**
- Modify: `scripts/viewer/viewer.ts` (defaults), `docs/superpowers/specs/2026-12-13-tutor-bloom-design.md` (record the numbers), `CLAUDE.md` (the viewer paragraph), `.claude/skills/export-character/SKILL.md` only if it names viewer parameters (Edit tool)
- Delete: `.superpowers/spike-bloom/` in the `custom-blender-addons-aabb04` worktree

- [ ] **Step 1: Tune.** In emission-only mode, find the `strength` and `radius` whose spread matches level 4 of `.superpowers/spike-bloom/out/ladder.png` (a thin rim close to the shape). Shoot Shard at `w=360&h=450` full body and `w=84&h=105&dpr=1.5&framing=bust`, dark and light, at rest and with `speak=1`, plus Orb with no bloom, into `characters/shard/inspect/bloom/`.
- [ ] **Step 2: Check the face and the edge by eye:** the eyes are two clear shapes at `speak=1`; no straight edge in the glow at the bust size. If the eyes smear, lower `face` and shoot again.
- [ ] **Step 3: Stop and ask the person** (AskUserQuestion) with the shots: is this the faint glow, yes or adjust? Say that the ears stay near white until the glow maps are re-made, and that the question is the spread. Do not go on without a yes.
- [ ] **Step 4: Record.** Make the approved numbers the viewer's defaults for `strength`, `radius` and `face`; write them into the spec under "The levels the person saw"; update the tests' settings to them and re-run `bash tests/test_viewer.sh` and `bash tests/run_all.sh`. Expected: viewer tests PASS; `run_all.sh` has no new failure. If a glow-leaves-the-outline check fails at the approved numbers (the faint level was barely visible on the light page in the first test), do not lower the test's minimum: stop and tell the person, with the count and the shot, that the level they picked does not register on that page, and ask whether to raise it there.
- [ ] **Step 5: Document.** `CLAUDE.md`'s viewer paragraph gains the new parameters, the `bloom` status values, and the two environment variables.
- [ ] **Step 6: Delete the spike folder** and check `git status` in that worktree is unchanged (the folder is git-ignored).
- [ ] **Step 7: Hand over.** Report both branches by name, what is committed and what is not, and that the app merge and the workshop merge are the person's to do. Projects 2 (glow maps) and 3 (facets) are next and are not part of this plan.
