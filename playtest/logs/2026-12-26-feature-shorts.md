# The first one-feature short: the wide view (2026-12-26)

Daaki asked for fast shorts of one feature each in place of a trailer, the most noticeable changes first. Filmed on
`obsidian-edition` a2bb34ae2 (3.0.0 before its release step) and Recompiled 5c44b8b. No game was saved. The film and
the stills are in the project's files (`trailer/shorts/`).

## The clips

| Clip | Where | What it shows |
| --- | --- | --- |
| stock_open | `arena-celgor-user` in the unchanged game, plain DOSBox, `aspect=false` and a 320x200 window | the arena's gate as the 1993 game shows it |
| sl_open | the same save on Recompiled, `gameclock.py 12` | the same moment wide; the wheel out to 2x, in to 5x, out; the walk to the platform |
| sl_fight2 | the bout, the log hidden with L | two charges at a beetle |
| pl_village, pl_pyramid, pl_market, pl_wild | `startat.py` 0x10 30 57, 0x30 83 84, 0x2e 83 66, 7 60 50 | places, a walk in each |
| rav_street, rav_volcano | `ravager-after-ambush`; `startat.py --rav 0x3F 63 14 --long 13=14000` | Tyr with the wheel from 5x to 2x; the lava |

## What was learnt

- **The unchanged game and the wide view line up exactly**: a save loads with the same camera in both. In the picture
  at the 2x zoom the 1993 screen is 640x400 at (640, 128) for that save; the wide picture holds 960x540 of the map
  against 320x200, 8.1 times as much.
- **Loading on Recompiled at 1920x1080**: `loadsave.sh` stays at the title menu there. In the picture, LOAD SAVED GAME is at (960, 590) and
  LOAD at (1424, 272); start the dice log again after the load (`loadsl` in `trailer/short_env.sh`).
- **A script that sources `env.sh` from another shell** gets `PT` as `/bin`: call `session.py` from `playtest/` yourself.
- **The music**: RESOURCE.GFF's GSEQ 9 is quiet from 30.8 s and comes in hard at 34.14 s; its beat is 0.4167 s, so cuts
  fall on whole beats. Another hit at 52.06 s takes the end card.
- **Water**: nothing new.
