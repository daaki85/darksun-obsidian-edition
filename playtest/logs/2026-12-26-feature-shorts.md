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

## The second short: day and night (2026-12-27)

Daaki chose both shapes for every short: 1920x1080, and an upright 1080x1920 cut.

| Clip | Where | What it shows |
| --- | --- | --- |
| stock_pens | `pens-after-arena` in the unchanged game | the slave pens' hall by day |
| tl_pens, pens_night | the same save and place on Recompiled, `gameflags.py 497=1`, `lapse.py sl tl_pens 16.25 21.5` | nightfall, the braziers and the guard's torch lit |
| light_1, light_2, light_3 | the same, `lightprobe.py 1 0 0 0`, then 2, then 3 | a torch, a lantern, the Eternal Light coin |
| draj_guard, draj_walk | `startat.py 0x2e 83 66` at 23:00 | the guard who stops a party after dark; a walk with the lantern |
| tl_isles | `startat.py 0x10 30 57`, `lapse.py sl tl_isles 4 8.5` | sunrise |
| tl_tyr | `ravager-after-ambush`, `lapse.py rav tl_tyr 16.25 21.5` | nightfall in Tyr |

- **Moving the clock in the pens brings Kurzak's call**, whose box dims the whole map. Flag 497 set first keeps him quiet.
- **The colours change between about 17:00 and 21:00, and 4:30 and 7:00**; the rest of the day looks the same.
- **A light from `lightprobe.py` is a flat disc** until a light of the map comes into view, since the Loader writes the light tables only
  then. Walk past a wall torch before filming.
- **The pointer in a corner of the window scrolls the map**: leave it on a wall, a little way in.
- **GSEQ 8** has its big hits at 89.56 s and 109.56 s, with the same beat as GSEQ 9.
- **Water**: a basin stands by the wall south-east of the market's middle in Draj, about (94, 71).

## The third short: Shapeshift (2026-12-27)

Driven with [the shapeshift plays' script](files/2026-12-26-shapeshift-drv.py) (its game 4, Recompiled, pointed at this kit's folder and display). Nothing saved.

| Clip | Where | What it shows |
| --- | --- | --- |
| sh_wyv3, sh_mast3, sh_jag3 | `arena-celgor-user`, Cermak a druid of 7, 12 and 3 (Shapeshifter), a Dune Reaper (object 149) put at 36, 18 and Paralyzed, 25 to 9 hit points | the walk out, the USE screen's paw, the change, the charge and the kill |
| sh_drake2 | `ravager-after-ambush`, Terrannus a druid of 17 (`ravlevel.py`), `startat.py --rav 0x32 113 75` | the change into a fire drake in Tyr's street, its charge at the thugs |

- **Hold the foe for a clean shot**: the first takes had the Dune Reaper walk up to the party while the druid changed.
- **Take `startat.py`'s boxes away once the fight is on** (`take_boxes`): with them left, the druid's walk put a second foe down on top of the first.
- **An end-of-fight walk in the arena** puts the next jump a square further east each time; load the save again after four or five.
- **Tyr's thieves without the long walk**: that jump lands behind the wall from them. Walk round to the open side, click south, answer 3, Space.
- **A member of a race with a cleric's class before** may still have Turn Undead: the paw is then at 175, 146.
- **GSEQ 13** has a beat of 6/13 s, drops at 49.3 s and has its big hits at 50.76 s and 69.22 s.
- **Loading**: the title takes 12 to 15 seconds here, so `loadsl` clicks again until the party stands on a map.

## The fourth short: figures that move (2026-12-27)

Creatures put down with [own-idle-put.py](files/2026-12-26-own-idle-put.py), then `startat.py` back to the party's square. Nothing saved.

| Clip | Where | What it shows |
| --- | --- | --- |
| stock_pens | `pens-after-arena` in the unchanged game | two figures in the pens' hall, still |
| id_pens | the same save on Recompiled, the party where it loads | the party and a guard breathing |
| id_market | `startat.py 0x2e 83 88` by day | Draj's captives in their pen of bones, and its guards |
| id_des1 | area 7 at (42, 52): wyvern `160,36,48`, jaguar `5274,48,48`, mastyrial `162,36,55`, screamer beetle `150,48,55` | each one's own movement |
| id_des2 | the same place after a fresh load: floater `5000,36,47`, silt spawn `5036,36,55`, Sand Howler `166,49,48`, fire elemental `172,48,55`, braxat `5312,42,58` | the same |
| id_tyr | Wake, area 32h at (100, 78): mind flayer `439,106,74`, yuan-ti `433,95,82`, fire elemental `420,106,82` | not used: the street is dark |
| id_forest | Wake, area 1 at (106, 86): giant snake `5,99,83`, mind flayer `439,113,90`, yuan-ti `433,96,86` | the mind flayer |

- **None of these start a fight** while the party stands still, so the film can run for 24 seconds.
- **`camera.py` leaves strips of the old view** in the wide picture: move the party with `startat.py` instead.
- **In the pens, squares near (97, 28) start the guard's talk**, and one near the forest road in Wake starts the bandits' about 20 seconds after
  the party arrives, and another man's 10 seconds after theirs. End a talk before filming and look at the last picture of the film.
- **Most of the snake's time is spent lying still**: film it for longer than 10 seconds.
- **GSEQ 15** has a beat of 5/12 s, is quiet from 90.6 s, comes in at 93.73 s and has a last hit at 109.56 s.
- **Water**: none in the desert or on the forest road.

## The fifth short: every class (2026-12-27)

| Clip | Where | What it shows |
| --- | --- | --- |
| stock_create | the unchanged game's CREATE CHARACTERS, NEW, each class clicked on and off (x 250, y 13 to 69 by 8) | one portrait and one figure for all eight classes |
| cr_new | the same on Recompiled with `DS_WIDE_CREATION` set; the classes at picture (1010, 194 to 418 by 32) | a human man in each class |
| cr_races | the portrait at (220, 380) clicked on to the next race, then the classes | eight races and their builds |
| cr_wake | the sequel's (`RAV_MENU=1`), the same places | four women |
| of_1 to of_8 | `pens-after-arena`, class bytes written in the sheets (+21h), then `startat.py 0x2e 83 74` and a click at (960, 880) | the party walking Draj's market in eight sets of outfits |

- **A class stays picked until it is clicked off**: click it again before the next one, or the other clicks do nothing.
- **The unchanged game stopped at once with an error too quick to read** under a bare DOSBox config. With the settings of GOG's own
  `dosbox_darksun.conf` (SB16, IRQ 5, EMS on) and `SDL_AUDIODRIVER=dummy` it starts.
- **New outfits show after the next jump**: write the class bytes, wait 4 seconds for the Loader's copy, then `startat.py`. Nothing saved.
- **GSEQ 10** has a beat of 5/12 s, comes in at 66.23 s, and starts a new part at 92.06 s.
- **Water**: a stone basin and a jug stand in Draj's market, about (96, 71).

## Shorts six to ten (2026-12-27)

All on 3.0.0 with Recompiled 0.3.0 at 1920x1080; nothing saved.

| Short | Filmed |
| --- | --- |
| 6, the odds and the combat log | an arena fight in the unchanged game, the same on Recompiled with the log beside it, a street fight in Wake |
| 7, the City of Draj | `temple-saved` with flags 138 and 497 on: market `0x2e`, villa `0x2f`, pyramid `0x30`, hemp fields `0x32`, arena `0x2a 30 12`, by day and at 22:00 |
| 8, the Grey Isles | the skimmer under sail, the Cliff (1), the tunnel (22), the ruins (12), the ssurran village (16), the Druid's isle (25), the giants' isle (37), the merchants' dock (36), and silt runners put down in the Far Sands (19) |
| 9, travel on the world map | `pens-after-scar` taken by `startat.py` through 38, 7, 8, 10, 9, 18, 34 and 33 for a map with ten places; trips White Sands to the Wagon Train and to the Salt Oasis; in Wake, Tyr to Humbleton |
| 10, Wake's figures redrawn | `ravager-after-ambush`, area 32h: `406,92,78 540,95,79 523,105,79 403,109,78` from (100, 78), and `414,73,79 432,74,84 531,77,75 556,86,78` from (81, 79), with both sets of figures |

- **Wake with its own figures on Recompiled**: `ravager.write_objects`, `write_resources` and `write_regions` with `{'figures'}` into a copy
  of the mod's `dos` folder, then `RAV_DOS=THAT_FOLDER sh ravload_recomp.sh SAVE`. Link the copy's `GPLDAT2.GFF` to the mod's own:
  `startat.py` writes its jumps there, and with a second file the party goes to an earlier jump's square.
- **Creatures put on a map in Wake** are there only after the party has stood in that area once: `startat.py` there first, then `own-idle-put.py`.
- **A fight's log keeps the hit points it read as the fight began.** Set a member's now and most together before that, or the film shows 137/28.
- **`pagedice.py`'s mailbox must be named `calendar`** (`DS_CALENDAR=FOLDER/calendar`), or the world map answers "needs Tk".
- **Its `waylaid`** failed on a missing import and works again. The film's thri-kreen were put down by hand and the banner asked for.
- **The world map's pointer isn't in a screen grab**: [short_pointer.py](../trailer/short_pointer.py) keeps where it was.
- **A talk or a box still open stops the next jump**, and `startat.py` then names "box triggers": close it, or `teleport.py` a few squares off.
  Algernon in the Red Sands asks about magic items: MORE, None for now, You can leave.
- **Wake's program ended once** in the next jump after the Volcano Core's opening box (`0x3F 63 14`, without `--long`). Not looked into.
- **Isles' silt runners are rolled on arrival** (by day, one time in two), so put them down for a film.
- **Music**: GSEQ 14 beat 5/12 s, in at 72.07, last hit 92.07. GSEQ 18 beat 5/12 s, in at 66.23 and at 106.23, 20 seconds each. GSEQ 23
  beat 0.49 s, in at 76.82, quiet at 100.32. GSEQ 22 beat 0.478 s, loudest from 111.37 to its last chord at 136.22.
- **Water**: a blue pool stands on the Salt Flats west of the road in from the White Sands.
