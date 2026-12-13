# Tutor bloom: a real glow in the renderer

Date: 2026-12-13. Status: draft, waiting for approval.

## Why

Shard and Alto were designed with glowing seams, ears and paw pads. In the finished tutors the glow
is only bright paint: it stops at the edge of the shape. The person rejected Shard's glow twice
("There is no actual glow. It looks like pixelated paint that's in poor condition") and says the
glow is still missing on both characters.

The cause is in the renderer, not the textures. Light that spills past the edge of a shape is made by
a bloom pass, and neither Learning Studio's tutor scene (`avatarScene.ts`) nor the workshop viewer
(`scripts/viewer/viewer.ts`) has one. Both draw with a plain `WebGLRenderer` on a transparent canvas.

The person plans to sell characters once they are competitive. Sold assets carry emissive maps, and
the buyer's engine blooms them. So "emissive map plus bloom" is also the standard the work has to
meet outside the app.

## What this is part of

What was called the "texture bench" (phase 3 of the gesture library's plan) turned out to be three
separate projects. This document designs only the first.

1. **Bloom in the renderer** (this document).
2. **Glow maps made for bloom:** the shared texture code that is now copied between Shard's and
   Alto's `fix_material.py`, and new maps for both characters. Designed later.
3. **Facet keeping:** the weld and 14° sharp-edge rule from Alto's clean-up, plus a check that the
   angular look survives to the web file. Designed later.

## Goals

- A tutor's glow visibly leaves its outline, on dark and on light pages.
- Only what a character's emissive map lights is bloomed. Highlights on a glossy body or visor do
  not bloom, so dark bodies stay dark.
- Bloom is opt-in per character. A character without the setting is drawn exactly as today, through
  the same code path, with no new render targets.
- The viewer shows the same bloom as the app, from the same code, so what the person approves in the
  viewer is what the app shows.
- The level the person picked is "faint": a thin rim of light close to the shape.
- A headless test can tell that the glow left the outline.

## Non-goals

- New glow maps for Shard and Alto (project 2). Until then no character in the app turns bloom on.
- Facets and shading (project 3).
- Bloom in Blender renders. Blender 5.3 has its own glare; nothing here depends on it.
- Any change to Robot, Floater or Orb.
- Any change to Learning Studio's Content Security Policy, and any new dependency.

## Anti-goals

- A tutor that looks different, or costs more to draw, for a character that did not opt in.
- A glow so strong it hides the face or washes out the body. The first, untuned test did both.
- A visible rectangle round the tutor where the glow is cut off by the canvas edge.

## What the test showed

A throwaway copy of the viewer with three's own `UnrealBloomPass` was run on Shard's current files
(`characters/shard/export/app/`), headless, on a dark and a light page. Three 0.187, the app's
version, has every part needed in `three/addons/postprocessing/`.

- The glow leaves the outline on both pages. On the light theme it reads as a cyan haze.
- The transparent canvas works: the bloom pass writes its own alpha, and no rectangle shows at the
  canvas size tested (420 by 560 px, full-body framing).
- Bloom by brightness threshold also blooms the highlights on the body and visor and greys the
  charcoal. Bloom fed by an emission-only render does not (see Approach).
- Shard's current emissive map has a hot core and a baked halo. Under bloom the ears burn to white.
  That is a map problem and belongs to project 2.
- With threshold bloom, lowering the map's emission strength from 1.8 to 1.0 dropped the glow below
  the threshold and it vanished. An emission-only render has no threshold, so this coupling goes.
- The face screen (emission 1.7) blooms a little and the eyes stay readable. It was not tested while
  speaking, when its emission pulses up to 25% higher.

The person saw four levels and chose the faintest (threshold mode: strength 0.12, radius 0.1). Those
numbers do not carry over to the emission-only mode, which has to be tuned to the same look.

## Approaches

For getting a glow at all, three ways were put to the person:

- **A. Bloom in the renderer.** Real light past the outline, three's own code, and the way sold
  assets are shown in any engine. Costs an app change and some GPU time. **Picked by the person.**
- **B. Halo built into the model** (transparent shells or cards on the bones). Travels in the GLB
  with no app change, but adds triangles, has transparency sorting problems and looks false from
  some angles.
- **C. Better baked textures only.** Cheapest, but it cannot pass the outline, which is what failed
  twice.

For what the bloom acts on (my call, not yet seen by the person as a choice):

- **Threshold bloom:** bloom every pixel brighter than a threshold. One extra pass, but it blooms
  specular highlights and ties each map's strength to the threshold.
- **Emission-only bloom (chosen):** draw the scene a second time with the lights and the room
  environment off, so the picture holds only emitted light with the body still hiding what is behind
  it; blur that; add it to the normal picture. Tested in the throwaway viewer: the body stays dark
  and thin seam lines bloom too. It costs a second draw of the model.

## Design

### One module, in Learning Studio

The bloom lives in one new module in the app's tutor folder
(`frontend/src/components/tutor/`, beside `avatarScene.ts`). The viewer already bundles that folder
through its `@tutor` alias, so it imports the same module. There is no second copy in the workshop.

The module takes the renderer, scene, camera and a settings object, and gives back three things:
draw a frame, resize, and dispose. `avatarScene.ts` and `viewer.ts` call "draw a frame" wherever they
call `renderer.render` today.

### Settings

A kit in `avatarScene.ts` gets one optional bloom entry:

- **strength:** how bright the spilled light is.
- **radius:** how far it spreads.
- **face:** how much of the face screen's emission feeds the bloom, 0 to 1. The body's emissive
  map always feeds it fully.

No entry means no bloom module is created for that character.

The viewer takes the same three values from its URL (and an on/off switch), so levels can be tried
and shot without rebuilding. Its `#status` JSON reports whether bloom is on and with what values.

### Drawing a frame with bloom on

As built (2026-12-13). Steps 3 to 5 differ from the first design, which drew the normal picture
into a second target and finished with `OutputPass`: in the build that gave fringes on the
character's edges and did not give back the plain picture at strength 0.

1. Draw the scene with the lights' intensity at 0 and the environment intensity at 0, and the
   face's emission scaled by the face setting, into a half-float target. Restore the lights,
   environment and face afterwards.
2. Blur that picture with `UnrealBloomPass` (threshold 0).
3. Draw the scene normally, straight to the canvas, exactly as a character with no bloom is drawn.
   The character's own pixels and edges are the ones the renderer gives today.
4. Draw one full-screen quad over it that holds only the blurred light. The emission-only picture
   itself is not added again, so no glowing area gets twice its brightness.
5. The quad's shader applies the kit's tone mapping and the sRGB conversion to the blurred light,
   and fades it out over the outer 6% of the canvas so the glow never ends in a straight edge.
6. Alpha: the quad is blended as a screen (colour and alpha), with the glow's alpha taken from its
   brightest channel, so the glow blends over whatever page is behind the canvas. At strength 0
   the picture is the plain one, pixel for pixel.

### The glow scales with the tutor's size

`UnrealBloomPass` blurs over a fixed number of pixels, whatever the canvas size. The level was
picked on a 420 by 560 px canvas at pixel ratio 1, full body. The app draws tutors at very different
sizes: up to 360 px wide on the landing and demo pages, and at the bust framing in the step player's
84 px slot (`.sp-tutor-slot` in `step-player.css`, smaller on small screens), at a pixel ratio up to
1.5. Unchanged, the same settings would give a rim about five times larger on the small tutor, and
would reach the canvas edge.

So the module scales the spread to the canvas: the settings mean "this much of the tutor's height",
and a tutor at 84 px gets the same look as one at 420 px. The viewer takes a canvas size and a pixel
ratio from its URL so the small sizes can be shot. If the glow cannot be kept inside the canvas at
the smallest sizes, it is turned down for them, never clipped.

### Every draw goes through it

`avatarScene.ts` draws in two places: the main loop and `gazeStep` (the eyes moving while the tutor
is paused). Both must use the module when a kit has bloom. The scene's resize and dispose paths must
resize and release the module's targets.

### Fallback

If the browser cannot make the half-float render targets, or creating the module throws, the tutor is
drawn without bloom, as today. A missing glow must never stop a tutor from appearing.

### Cost

The emission-only picture and its blur are always made at one small fixed height, whatever the
canvas size, which is also what makes the glow scale with the tutor. The canvas pixel ratio is already capped
(`MAX_PIXEL_RATIO`). The model is drawn twice per frame; tutors are under 30,000 triangles. The
paused tutor draws no frames, as today.

### When the app's checkout has no bloom module

The viewer is bundled from whatever is checked out in `~/projects/learning_studio` (`build.sh`, the
`@tutor` alias, or `LS_FRONTEND`). Until the app change is merged there, that checkout may not have
the module, and a plain import would break the viewer for every character. So `build.sh` checks for
the module and, when it is missing, bundles a small stand-in from the viewer's own folder that draws
without bloom. The `#status` JSON then says bloom is unavailable, and every existing viewer test
still passes.

The app work is done in a separate worktree of Learning Studio cut from its `main`, and the viewer
is built against it with `LS_FRONTEND` while this project is in progress.

### The viewer's page

The viewer gets a light page option beside its dark one, so both themes can be shot. (At first it
also drew the soft radial pool the app put behind the tutor. The person had that pool removed from
the app on 2026-12-13, and the viewer follows.)

## How we know it worked

- **Unchanged characters:** with no bloom entry, the app's existing tutor tests pass untouched, and
  the viewer's shot of Orb is the same picture as before the change.
- **Glow leaves the outline:** a headless viewer test shoots Shard twice on the dark page, bloom off
  and on, and counts pixels outside her outline that changed by more than a tolerance. The outline
  comes from the canvas's own alpha with bloom off; the comparison is made on the canvas's pixels
  laid over the page's base colour, worked out inside the viewer and reported in `#status`.
  Off-to-off must count none; off-to-on must count more than a set minimum. The same on the light
  page, where the glow shifts the colour more than the brightness, which is why the test counts
  change, not brightening.
- **Sizes:** the same test at the step player's size (84 px wide, bust, pixel ratio 1.5) and at
  360 px wide, full body. At each, no changed pixel may touch the canvas edge.
- **Only what emits blooms:** with every material's emission set to 0, the picture with bloom on is
  the picture with bloom off (the status's `strayDelta`). This replaced the first design's "body
  stays dark" check, which had almost no pixels to measure on Shard: nearly all of her body is
  within reach of some glow. Also checked: strength 0 gives the plain picture (`zeroDelta`), and a
  glowing area is not brightened twice (`coreRatio`).
- **The face:** shots at rest and at the speaking pulse's peak, read by a person; the eyes must stay
  two clear shapes.
- **No cut-off:** at the bust framing, where the head is close to the canvas edge, a shot is read
  for a straight edge in the glow. If one shows, the bust framing needs margin or a lower radius for
  that view.
- **The app's own paths:** the viewer has its own draw loop, so the app's wiring (main loop,
  `gazeStep`, resize, dispose, fallback) is checked once by hand: Shard's kit is given a bloom entry
  locally, without committing it, and the demo page and a step player are opened and shot, including
  a paused tutor whose eyes move. The result goes in the hand-over notes.
- **The person's eye:** shots at the "faint" level, dark and light, at 360 px full body and 84 px
  bust, are shown to the person for a yes before anything is merged. These use Shard's current map,
  so her ears will still be near white: what is being approved is how far and how softly the light
  spreads, not the ears. The final strength for each character is set in project 2 with its new map.

## Constraints

- **Two repositories.** The module and the kit change are in `~/projects/learning_studio`, a git
  repo with its own rules: work on a branch there, back up before replacing anything, ask before
  committing. The viewer change and the tests are in this workshop.
- **Content Security Policy.** Production allows no WebAssembly and no `blob:` fetches. Bloom needs
  neither: it is shader passes only.
- **Three 0.187 only**, from the app's own `node_modules`; no new package.
- **Branch state.** This design was written on `claude/custom-blender-addons-aabb04`, which is behind
  `main`: `main` has the current viewer, `scripts/externalize_textures.py`, and Shard's and Alto's
  files. The work starts from a branch that includes `main`. Merging is the person's decision.
- **Sandbox.** Headless viewer shots need the sandbox off, like every render here.

## Decided by the person

- Bloom in the renderer (approach A).
- The level: faint.
- The order: bloom first, then glow maps, then facets.

## My calls, open to correction

- Emission-only bloom instead of threshold bloom.
- One module in Learning Studio, shared by the viewer, and no copy in the workshop.
- No app character turns bloom on in this project. Shard and Alto get it with their new maps in
  project 2; turning it on with today's maps would show white ears.
- The face feeds the bloom at a per-character amount, default 1.
- A small fixed-height blur as the cost limit, with no separate phone setting.
- The glow scales with the tutor's size on screen, and the small step-player tutor glows too.
- The viewer falls back to a no-bloom stand-in when the app's checkout has no module.
- This project approves the spread on Shard's current map; the tuned values are recorded as the
  viewer's defaults and in this document, since no app kit holds them yet.
- The app's wiring is checked by hand with a local, uncommitted switch, not by a new app feature.

## The levels the person saw

All on Shard's current files, threshold bloom (threshold 1.0), 420 by 560 px, full body.

| Level | Strength | Radius | Other |
|---|---|---|---|
| First test | 0.6 | 0.5 | |
| 1: medium | 0.35 | 0.3 | |
| 2: soft | 0.2 | 0.2 | |
| 3: soft, dimmer glow map | 0.2 | 0.2 | body emission strength 1.4 in place of 1.8 |
| 4: faint (picked) | 0.12 | 0.1 | |

The built module blooms what is emitted, with no threshold, so the same look needs other numbers.
Tuned against level 4 by eye: **strength 0.07, radius 0.1, face 1**. These are the viewer's
defaults and the values `tests/test_viewer.sh` uses. Shots: `characters/shard/inspect/bloom/`.

## Left to the builder

- The module's name and exact interface.
- How "add only the blurred light" is done with three's passes.
- The numbers for the "faint" level in emission-only mode, tuned against the person's pick
  (`.superpowers/spike-bloom/out/ladder.png`, level 4) and then shown to the person.
- The minimum counts and tolerances in the tests.

## The throwaway test

`.superpowers/spike-bloom/` (git-ignored) holds the test viewer and its shots. It is deleted when
this project is built; nothing in it is kept as product code.
