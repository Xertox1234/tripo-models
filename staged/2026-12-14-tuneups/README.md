# Skill tune-ups (2026-12-14)

Will chose "Small skill tune-ups". Copy into place with:

    cp -R staged/2026-12-14-tuneups/{new-character,animate-clips,add-face,export-character,using-workshop} .claude/skills/

Changes:
- new-character: start sheets from tpl.sheet4.house + sys.turnaround.orb2; image 1 = a real 3D render of a
  Meshy model (finish only), at most 3 refs with leak lists; media_storage refs by mediaURL; blank-visor NB3
  edits before Meshy for screen faces; Meshy defaults pose "none" and imageEnhancement false; expectations
  updated (arms ~30 deg, quadruped head ~20% smaller).
- animate-clips, add-face: no approval stop; previews are self-checked and approval moves to the review sheet.
- export-character: new "Review sheet" step (run.py NAME review) and one approval for clips, face and glow
  strength before the hand-over; where the strength goes in the app (PR #177 pattern).
- using-workshop: time and cost per stage in STATUS.md notes; the single review-sheet approval rule.
