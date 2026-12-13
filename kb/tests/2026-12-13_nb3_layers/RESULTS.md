# NB3 layers test, 2026-12-13

Source: Joe's front view (Runware image 6379b62d-93a9-4c09-80f8-8f7523684119, `src_joe_front.png`). Model `google:gemini-nano-banana@3`. Total spend $0.54. Runs logged as `kbtest.2026-12-13.*` (`python3 kb/kb.py show kbtest.2026-12-13.A_parts`).

| test | what | result | cost |
|---|---|---|---|
| A | split into head, torso, right arm, left arm, legs | 5 clean part layers in the asked order + empty background plate; neck and shoulder sockets invented on the torso; restack changes 4% of pixels | $0.239 |
| B | split into robot with blank visor + eyes/rim layer | clean blank dark-glass plate; eyes and rim as their own layer in place | $0.146 |
| C | transparent sheet of 6 eye expressions | right grid and count, true alpha with glow; arc directions flipped for happy/wink/sleepy | $0.093 |
| D | normal map by prompt | plausible, aligned; conventions not verified | $0.063 |

Files: `contact.png` (all layers on magenta = transparent), `B_zoom.png` (visor close-up), `C_on_dark.png`, `A_recomposite.png`, and the raw PNGs (PNGs are gitignored; they stay on this Mac).
