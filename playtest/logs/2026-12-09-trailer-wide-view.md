# The new trailer's footage on Recompiled's wide view (2026-12-09)

Daaki asked for a new trailer (thread "Update the YouTube trailer"): a fresh cut of about two and a half minutes
on Dark Sun Recompiled's 16:9 view, both games in every part, the combat log never over the fight. Footage taken
on Recompiled built from its `main` (baa7b3c) with this repository's `obsidian-edition` at c2894103
(`tools/build_all.sh <this repo>/obsidian-edition`, about 15 minutes in a fresh container), the window made
1920x1080 under an Xvfb of 1920x1200, and ffmpeg's x11grab at 30 fps. The cut and its tools are in the project's
files (`trailer/2026-12-09-new-cut/`); the wide cut's composer is `trailer/compose_wide.py` here.

## The clips

| Clip | Save | What it shows | Memory edits |
| --- | --- | --- | --- |
| sl_arena_open | arena-celgor-user | the whole arena in 16:9, the wheel zooming in, a walk | none |
| sl_arena_bout | arena-celgor-user | the Announcer in the wide talk box, the bout, the coloured log right of the fight | none |
| sl_arena_day, sl_arena_night | arena-celgor-user | the same view at 12:00 and 22:00 | `gameclock.py` |
| sl_inventory | arena-celgor-user | the wide inventory, four class paintings, kits | `gameclock.py` |
| sl_pens_lights | pens-after-arena | 23:00: braziers, a guard's torch; the leader with a torch, a lantern, the coin | `gameclock.py`, `lightprobe.py` |
| sl_creation | none (a new game) | the wide creation board's notes: elf, ranger, water, Stalker, thri-kreen; the large psionic power picker | none |
| rav_street_day, rav_street_night | ravager-after-ambush | Tyr in the wide view at noon and 22:00 with a lantern | `ravclock.py`, `lightprobe.py` |
| rav_inventory | ravager-after-ambush | the wide inventory (with `widedice.py`: the class lines, the bite's THAC0) | none |
| rav_notaku | ravager-after-ambush | Shadow Square, Notaku's talk and shop, a torch bought for 1 | none |
| rav_thieves_fight | ravager-after-ambush | the Tyr thieves' fight, the log right of it | none |
| rav_stock_*, rav_mod_* | ravager-after-ambush | DOSBox 640x480, `RAV_SKIP=figures,sl_interface,class_outfits,small_portraits` against the whole mod | none |
| loader | arena-celgor-user | the Loader attached: the character cards, Options' Dark Sun Recompiled section | none |

Not usable: a pens walk (cramped at the zoom it loaded at), Pehtucl's ambush from `fountain-user` (the fight
runs along the map's bottom edge, where the camera can't go lower and the log would cover it; a member was left
at END MOVE's menu by Tab and Return), and an attack of opportunity tried in the arena bout (the slig beside
Gerakis was a body: no blow). No game was saved after an edit.

## What was learnt

- **The wide view at 1920x1080**: `xdotool windowsize W 1920 1080` after `loadsave.sh` (it sets 320x240). The
  wheel's zoom is kept from one start to the next. The game draws its own pointer, which x11grab's
  `-draw_mouse 0` doesn't hide: park it on the menu stone at top left (window 300,140) for still shots.
- **`camera.py` does nothing in a fight on the wide view** (the fight keeps its camera), and at a map's edge
  it can't move the view past it: frame a fight before it starts, or zoom (wheel at the fight).
- **The arena bout from `arena-celgor-user` at the second zoom step**: window (1000,800) walks to the bone
  wall's gap, (950,950) onto the platform: the Announcer, and clicks at (1000,150) through his lines start the
  bout. Its foes come from the west, so the log panel (lower right) stays clear of them.
- **Ravager's clock**: `ravclock.py HOUR` (`gameclock.py` is Shattered Lands' only: it stops with a TypeError on
  the sequel). Both need `$WORK/rav.pid` pointing at the program's pid on the sequel.
- **The sequel's wide inventory lines**: `ravload_recomp.sh` attaches no dice log; start
  `widedice.py $WORK/widesheet PID` (one dice log only: stop `ravdice.py` first, and an earlier game's
  `widedice.py`, which refuses to share the folder).
- **The creation board's notes need `DS_WIDE_CREATION`**, which the Loader's launch writes
  (`widesheet.environment`): `python3 -c "from dsloader import creationinfo; creationinfo.write(PATH)"` from
  `obsidian-edition`, then start the program with `DS_WIDE_CREATION=PATH`. Without it the board is the 4:3 one.
  The main menu at 1920x1080 is the game's picture at 4.5 by 5.4 from x 240 (game x, y to `240 + 4.5x, 5.4y`); on
  the widened board, at 1920x1080: the big portrait (220,350) steps the race, the classes from (1060,194) 32 apart
  (ranger 386, gladiator 290), a sphere or discipline list from (950,572), a kit from (1040,597), DONE (1110,870).
  Thirteen portrait clicks from the human man reach the thri-kreen.
- **Notaku on the wide view**: `ravgo.py y 1224 x 296 y 936`, the eye (two right-clicks) on him at window
  (620,372), the Look box's talk button (1136,370), replies 3, 1, 3, then 2 for the shop. The torch (1 coin) is
  the second item; a click buys it into the pack.
- **The Tyr thieves on the wide view**: `ravgo.py y 1224`, `ravgo.py y 1232 x 1839`, reply 3 starts the fight;
  `ravfight.py tabfight 260` finishes it. Its fight is drawn at the screen's right edge.
- **The Loader's window under Xvfb**: `/usr/bin/python3.12 -m dsloader view` (tkinter is only in 3.12 here,
  after `apt-get install python3-tk`); stop the kit's dice log first and press Reconnect.
- **Water**: nothing new (no new area reached).
