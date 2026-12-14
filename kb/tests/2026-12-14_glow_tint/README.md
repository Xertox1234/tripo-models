# Glow colour: is it washed out, and does a tint fix it? (2026-12-14)

Trigger: the stage-6 reviewer saw Alto2's amber glow as lemon yellow in the check's contact sheet.

## Findings [T]
- **The lemon yellow is the check render, not the app.** check_character renders emission at 1.8 with
  plain clipping: amber (1.0, 0.70, 0.28) x 1.8 clips to (1, 1, 0.5). In the app's renderer (the review
  sheet, ACES Filmic) Alto2's seams read gold-amber, Orb2's crimson-pink, Shard2's cyan
  (bloom0_shipped_vs_s1.0.png). Judge glow colour on the review sheet, never on the contact sheet.
- Shipped emission maps (median of glowing texels, sRGB): Alto2 #EDA652 (already amber), Orb2 #D44D67
  (pinker than the brief's #C41E3A), Shard2 #6BA8B6 (greyer than #4FE3F0), Joe #E7EEF6 (silver, as meant).
  Strengths in the GLBs: 1.8 / 2.0 / 1.8 / 1.8.
- A pixel sampler on the review sheets ("brightest 5% with saturation > 0.25") measured the pale belly
  and specular highlights, not the seams; it said cream / pale pink / grey-blue for both shipped and
  tinted builds. Look at the crops instead (crop.py); the numbers misled twice.
- A hand model of three's ACES curve predicts washout above ~1.0 strength for saturated maps, but the
  real sheets show the bloom and the lit body matter as much; use it for direction only.

## Trial
`run.py NAME glow --tint <brief hex> --strength 1.0|1.4` (scripts/stages/glow.py, glowtint.py, mix 0.85),
then fit-export and review into characters/NAME/work/glow_trial/s1.0, s1.4 (git-ignored). Result
(bloom04_shipped_s1.0_s1.4.png, per character: shipped, 1.0, 1.4): Orb2's seams turn a truer crimson with
less pink haze; Shard2's ears, legs and seams a more saturated cyan; Alto2 changes least (lines slightly
yellower and dimmer, less orange halo). Lower strength also means less bloom, so the bloom strengths
picked in learning_studio PR #177 would need a fresh look with any change.
Note: fit-export chose ratio 0.584 for Alto2 where the shipped GLB used 0.62 (make_export.py), so an
adopted Alto2 rebuild has ~6% fewer triangles.

## Decision
Waiting for Will, per character (keep shipped, 1.0 or 1.4).
