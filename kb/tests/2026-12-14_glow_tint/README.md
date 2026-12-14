# Glow colour: is it washed out, and does a tint fix it? (2026-12-14)

Trigger: the stage-6 reviewer saw Alto2's amber glow as lemon yellow in the check's contact sheet.

## Findings
- [T] In the app's renderer (the review sheet: three.js, ACES Filmic, the app's bloom) the shipped
  glows read: Alto2 gold-amber (seams #E3CD9D at bloom 0), Orb2 pink (#E29AAD, brief crimson #C41E3A),
  Shard2 grey-teal (#6A8F9F, brief cyan #4FE3F0). Measured with sheetcol2.py (median of the brightest,
  saturated pixels of the bloom-0 tile; page background reads #14161B as a check).
- [I] The lemon yellow is likely the check render: emission x 1.8 with plain clipping turns amber's
  green channel up to full. Not confirmed on the contact sheet. Judge glow colour on the review sheet.
- [T] Shipped emission maps (median of glowing texels, sRGB): Alto2 #EDA652 (already amber), Orb2
  #D44D67, Shard2 #6BA8B6, Joe #E7EEF6 (silver, as meant). Strengths in the GLBs: 1.8 / 2.0 / 1.8 / 1.8.
- Mistake made and fixed: the first sampler converted Blender's already-sRGB PNG pixels to sRGB a
  second time, which made every glow look cream or pastel. 8-bit PNG pixels from Blender need no
  conversion.
- [T] Shard2's white-hot star is only 29 texels; a tint at mix 0.85 turns them cyan.

## Trials
`run.py NAME glow --tint <brief hex> [--mix M] [--strength S]` (scripts/stages/glow.py, glowtint.py),
then fit-export and review into characters/NAME/work/glow_trial/<variant>/ (git-ignored, about 90 MB).
- s1.0, s1.4: tint and strength together. Orb2 seams go from pink #E29AAD to a redder #DC8193;
  Shard2 from #6A8F9F to #6B9DAA. Alto2's tint is nearly a no-op (#EDA652 to #E7A03F), so its strip
  shows strength alone: lines slightly dimmer, halo less orange.
- tint, str (Orb2, Shard2): tint at the shipped strength, and strength 1.0 with no tint, to split the
  two. Tint alone changes only `<name>-emissive.webp` in the app; strength alone changes only the GLB.
  [T] Result (orb2_/shard2_shipped_tint_strength_both.png: shipped, tint, strength 1.0, both; bloom
  0.4 on dark and light pages): the tint does the work. Orb2 tint-only seams #E68C9F, redder at full
  brightness; Shard2 tint-only gives clearly cyan ears, legs and halo, most visible on the light page.
  Strength 1.0 alone only dims the glow (Orb2 #DB8C9F, Shard2 #678F9E) and gets no closer to the brief.
  Recommendation: tint only, at the shipped strength, for Orb2 and Shard2; leave Alto2 as shipped.
- Round 3 (<name>_round3_shipped_tint_m1_p2_p2s12.png: shipped, tint 0.85, mix 1, mix 1 + push 2,
  push 2 at strength 1.2), seams at bloom 0 [T]:
  Orb2: shipped #E29AAD, tint #E68C9F, m1 #E6889A, p2 #E77F86, p2s12 #DF7984. Push 2 is the first
  that reads red rather than pink; at 1.2 it is a little darker and redder still.
  Shard2: shipped #6A8F9F, tint #6A9DAA, m1 #6BA1AD, p2 #6AA8B6, p2s12 #6AA5B2. Push 2 is the most
  cyan; its seams stay muted because they are thin and mixed with the dark lit body, while the ears
  and paw pads read clearly cyan.
  [I] Neither reaches the brief hex on screen; ACES and bloom keep bright glow paler than the hex.
  Best so far: push 2 at the shipped strength for both (`--tint <hex> --mix 1 --push 2`).
- fit-export chose Alto2 ratio 0.584 where the shipped GLB used 0.62; pin the shipped ratio on
  adoption so only the glow changes.

## Other reviewer notes, looked into 2026-12-14 [T]
- Alto2 "unexplained arcs in a corner of glow_mask.png": amber painted in Meshy's own base texture
  (AltoBase), on a UV patch used by 220 small faces on both hands and lower legs: the paw pads and
  wrist/ankle bands the brief asks for. Not an artefact.
- Alto2 "hard-edged glow mask": the mask is a threshold plus a 3x3 blur, but in the app (review sheet,
  bloom 0, 3x crop) the seams read as clean neon lines with no stepping. No change needed.
- Orb2 "rockets barely show in side view": the chosen concept (concept/chosen_rockets.png) has two
  short nozzles under the backpack, and the model matches it. The approved rear slim (slim_rear.py,
  run at K 0.6) moved the backpack and nozzles 10 cm toward the body (rear y 0.231 -> 0.131 m); the
  nozzles still stick out about the same few millimetres past the pack. Making them read from the
  side would mean lengthening them, a design change. Will 2026-12-14: the rockets are fine as they are.

## Decision
Will 2026-12-14: push 2 (`tint_mix = 1.0`, `tint_push = 2.0` in [slim.glow]) applied to Orb2 and Shard2
at their shipped strength and export ratio; reviewer PASS; approved on the new review sheets; the two
`-emissive.webp` files replaced in Learning Studio (not committed there). Alto2 kept as shipped.
