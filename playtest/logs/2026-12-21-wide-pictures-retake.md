# 2026-12-21: the mod's Recompiled wide-view pictures retaken

**What**: five docs pictures retaken on Dark Sun Recompiled with the mod, from the docs review of 2026-12-21.
`wide-creation-sl.png` was out of date because Recompiled c176592 packs the pick buttons against the parchment's
right edge, so SPELLS now sits beside WEAPONS. `wide-map-sl.png`, `wide-map-ravager.png`, `wide-zoom.gif` and
`recompiled-wide-view.png` were retaken for the party figures: weapons in hand (#1163) and bare Gladiator skin (#1226).
Nothing in the game changed. No memory was edited and nothing was saved by hand. The game autosaved once after the
temple fight, in the scratch game folder.

**Build**: darksun-recompiled at 68a8a57 (it has c176592), `sh tools/build_all.sh <this repo>/obsidian-edition`, with
game/ds1 and game/ds2 linked to `/tmp/playtest/inst` and `/tmp/playtest/rav`. `apt-get install libsdl2-dev` and
`git submodule update --init` came first. The build took about 9 minutes on 4 cores. `tools/build_all.sh` has no
execute bit in a fresh checkout, so run it with `sh`. Xvfb :55 at 1920x1200, `SDL_RENDER_DRIVER=software`.
`git status` in darksun-recompiled stayed clean (game/ and build/ are ignored).

## What was learnt

- **The program's window has its own title bar now.** It is a 28-row stone bar with a 5-pixel border on the other
  sides, so the picture sits at (5,28) and the window is the picture plus 10 by 33. A 1920x1080 picture needs a
  1930x1113 window, which runs off Xvfb's 1920-wide screen, and `import -window` then keeps only 1920 columns. The first
  wide grabs lost the picture's last 5 columns this way and were all retaken. Instead, move the window to x -5, grab
  the root and crop `1920x1080+0+28`. A 960x720 picture is a 970x753 window, cropped at `+5+28`.
- **`loadsave.sh` misses on the program because of the bar.** It makes the window 320x240 and clicks game positions
  scaled to it, so each click lands a row up. LOAD SAVED GAME's click opened CREATE CHARACTERS instead. A load by window
  clicks works: the title's two clicks, 30 s, then LOAD SAVED GAME and LOAD at the menu's game positions scaled to the
  picture's centred 4:3 area (the save is slot 1 already). Then start the dice log again. `ravload_recomp.sh` still
  loads, because ravclick.py reads the game's own pointer.
- **The log panel needs the dice log.** A 4:3 grab taken after the dice log had died showed no panel, so it was retaken.
- **A script outside `playtest/` that sources env.sh** gets the wrong `PT` and `REPO` from `$0`, as RESEARCH-PICTURES
  says. Under bash `$0` is `bash`, so `start_dice` ran `/bin/session.py`.
- **The temple fight on the wide view**: press keys only on a party turn. Tab and Return sent in a foe's turn opened
  the game menu, and after it the menu stone stayed lit for a turn. G (Guard) after NO PATH FROM HERE; when Tab and
  Return write no dice log line, the END menu is up and E ends the turn. E with no END menu opens Effects; its
  return button is at window (1500,930). The pointer on the panel's bar at picture (1505,702) shows the no-go sign
  over L; (1515,710) shows the arrow.
- **The wide creation board** needs `DS_WIDE_CREATION` (creationinfo.write). NO KIT is marked on the 4:3 board and
  must be clicked off before a kit takes a click; on the wide board it is not marked. The recipe is now in
  RESEARCH-PICTURES ("The manual's wide creation pictures").

## The pictures

| Picture | How | Seen |
| --- | --- | --- |
| wide-creation-sl.png | 4:3 and wide boards, human male Preserver, Battle Mage | SPELLS beside WEAPONS at the right edge. Names Khamarr (4:3) and Cyrus the Great (wide), rolled at random |
| wide-map-sl.png | `pens-after-arena`, both halves 15 Macro, 08:21 | Gerakis holds his weapons and shows bare skin |
| wide-zoom.gif | the wide pens, wheel 5 5 4 4 4 4 5 5 at picture (760,672) | the old GIF's framing frame for frame, 1.37 MB; zoom back at 3 |
| wide-map-ravager.png | `ravload_recomp.sh ravager-after-ambush`, widedice.py by hand | 15 Octavus, 08:04 both halves, the age lines in the panel; a Tyr passer-by in the shop door (4:3) |
| recompiled-wide-view.png | `temple-open`, the fight, Round 1 at Finster's turn | worshipper and Mikquetzl lines in the panel, the party by the brazier in the temple room; 91 colours, PNG8 |

**Water**: no new area reached.
