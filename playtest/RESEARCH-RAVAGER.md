# Research recipes: Wake of the Ravager

Part of the playtest guide's [research recipes](RESEARCH.md) (read the startup procedure of [PLAYTESTING.md](PLAYTESTING.md#startup-procedure) before any
in-game test). Tools: [TOOLS.md](TOOLS.md).

The page has two halves:

- [Wake of the Ravager](#wake-of-the-ravager): setting the sequel up, starting and driving it, and what its program does (its rules, levels, spells, screens and
  shops, with the addresses in DSUN.EXE).
- [The guide's recipes in the sequel](#the-guides-recipes-in-the-sequel), in the guide's order: loading, builds, controls, the creation screen, fights, spells,
  and a few places in the story.

The rest of the sequel's notes: [its pictures, screens, fights and items](RESEARCH-RAVAGER-SCREENS.md), [its records, the transfer, kits, saves and
gear](RESEARCH-RAVAGER-RECORDS.md), and [the port audit's notes and its spells in a fight](RESEARCH-RAVAGER-AUDIT.md).

## Wake of the Ravager

### Setting up and starting it

- **The game's files**: `sh setup_ravager.sh` puts the user's GOG installer (from the private repository, as the game's: the guide's [rule
  10](PLAYTESTING.md#1-the-rules), or put at `$WORK/dl/rav.exe`) into `$WORK/rav`.
- **Its DSUN.EXE is laid out otherwise than Shattered Lands'**. The creature and sheet records are 42h bytes at the far pointer DS:19C5h, with a class at +1Bh
  and its level at +1Eh. The XP table is RESOURCE.GFF's DATA 1000 (8 rows of 20 words, in hundreds, looked up by `lcall 5C8:20` with 3E8h). Much of the code is
  in overlays, so a far call's segment isn't a place in the file.
- **Playing it in DOSBox** ([log](logs/2026-11-19-ravager-memory.md)): GOG's settings are in `__support/app/dosbox_darksun2.conf` (memsize 16, cycles fixed
  15000, XMS, EMS and upper memory on); it runs as `DSUN -W0 -L` (RAVAGER.BAT) from its folder as C:, with `CHARSAVE.GFF` and `DARKSAVE.GFF` copied in from
  `__support/save` as SL's are. The CD is D:: Linux's DOSBox 0.74 can't take GOG's `game.ins` (its music tracks are .ogg files), so mount a cue of the data
  track alone (`FILE "game.gog" BINARY` / `TRACK 01 MODE2/2352` / `INDEX 01 00:00:00`) with `imgmount d data.cue -t iso`; the music is then silent, nothing else
  missing (`RAV_CD_MUSIC=1` has it: [its controls](#its-controls)). Shift held a second skips the intro (the menu at 6 s). Its window is 640x480 (SVGA).
- **The first click only captures the mouse** ([log](logs/2026-11-19-ravager-memory.md)): click once anywhere harmless, then `xdotool mousemove_relative`,
  checking with a grab (START GAME at window 310,170). START GAME, the narrated cinematic (about 60 s, no skip), then Tyr: "Hurry! You must come with me to the
  Veiled Alliance!" over the map. It runs with `ems=false` and `UMBPLUS.COM` too.
- **The Loader's way** (the port, `dsloader/ravager.py`): `RAV_LOADER=1 sh ravstart.sh FOLDER` makes the Loader's copies (DSUNLOG2.EXE, RESOURC2.GFF,
  GPLDAT2.GFF and OBJEX2.GFF in the mod's dos folder) and starts DSUNLOG2.EXE from D: (the mod's folder) with the game as C: and the CD as **F:**: the game
  finds its CD through MSCDEX whatever its letter (2026-11-19: to Tyr with the CD on F:, as on D:). The copy reads its data from the current folder (C:) by its
  "path" patch (DS:44F2h, SL's 4B81h).
- **Attach the Loader before judging a rule or a name** (2026-12-22): `ravload.sh` starts the game alone, and DSCLOG2 has no switches and none of the mod's item
  names till `ravdice.py SECONDS OUT` runs beside it. Then look at another character and back ([log](logs/2026-12-22-code-audit-colours.md)).
- **A new game** ([log](logs/2026-11-25-ravager-weapon-gaps.md)): the title menu's START GAME (game 159,75), the opening film about 75 s, then the opening talk
  (3, Return x4) and the ambush: [Computer Control](#fights-and-shots) for all four, Escape, about 90 s to "Each party member receives 10000 experience points!"
  (Return x4 for the level lines). Everything from OBJEX.GFF (the Loader's new items, `dsloader/ravgear.py`) shows only so: a save keeps the people and things
  it has made.
- **The opening talk** of a new game with the transferred party runs into the Draxans' fight after three Continues (100,171); the screens open in the fight: the
  top-left icon (22,17), then VIEW INVENTORY (74,171); on the inventory its bar's first icon (170,187) is VIEW CHARACTER; on View Character and Effects the bar
  is (47,171) VIEW CHARACTER, (74,171) the inventory, (122,171) EFFECTS; the inventory's portraits at (25,25), (25,69), (25,117), (25,165).
- **Saving**: Escape (the game menu), Saves (240,48), SAVE (145,105), a slot (127,46), type the name, SAVE (252,47): SAVE01.SAV and CHARSAVE.GFF (DARKSAVE.GFF
  not rewritten). In the name field press End, then Backspace, before typing: the cursor starts at its start.
- **The menu's Saves window** ([log](logs/2026-12-09-ravager-restart.md)) is LOAD (y 92), SAVE (104) and the mod's RESTART (117), at x 145. RESTART goes to the
  title menu at once. In a fight it is LOAD/RESTART GAME, with LOAD and RESTART only: the game can't save then.
- **Don't `import -window` a DOSBox that may have quit**: it hung Xvfb (the EXIT menu's SAVE quits after saving).
- **The opening talk's "Lead on!"** takes a click at (100,171) once a click has taken the mouse: at (100,124), where it shows, nothing happens.
- **Loading**: the title menu's LOAD SAVED GAME (159,110), the slot, LOAD (252,47): `ravload.sh NAME` does it (`saves/ravager-after-ambush`, the opening won).
- **F3, or the menu's Exit**, brings EXIT: SAVE GAME? with SAVE, QUIT and CANCEL (x 145, y 92, 104 and 116), and in a fight EXIT GAME? with QUIT and CANCEL.
- **Each save slot keeps its own view limits** (CHARSAVE.GFF's `GREQ` N, 9 bytes: x0, y0, x1, y1 in pixels; DS:14D7h in play, set by the scripts' request 33),
  so a save copied into another slot can load with another view (`ravload.sh` copies into SAVE01 with the save's own CHARSAVE). A slot whose LOAD button stays
  grey loads with Return ([log](logs/2026-11-30-ravager-kalaobuta-reload.md)).
- **F5 in the sequel is a quick save only on the bare map with `ravdice.py` attached** (the QUICK page, SAVQ01.SAV). With the game menu up, or with no dice log,
  it is the game's SOUND EFFECTS ON/OFF.
- **Restart `ravdice.py` after every `ravload.sh`** ([log](logs/2026-11-27-ravager-view-and-pace.md)): it dies with the DOSBox it was attached to, and without
  it Tab does nothing (a `ravfight.py tabfight` then never attacks and the party loses).
- **A second sequel game** beside the first: its own display and folder, as [Shattered Lands' second game](PLAYTESTING.md#loading-and-saving).
- **ravstart.sh says "No DOSBox window"** when a screenshot loop that runs `xdotool search` every 2 s is on while it looks for the window: don't run one then.

### Its controls and screens

- **`sh ravstart.sh [FOLDER]`** starts it to Tyr with no mouse, in 80 s (Shift twice, **S** on the menu is START GAME).
- **The pointer**: `python3 ravclick.py X Y [left|right|none]` moves there and presses slowly (0.3 s). The game is 320x200 shown at 640x480: **game y = window y
  / 2.4**. Its pointer is DS:A109h (x) and A10Bh (y) (SL's A133h). xdotool's own mouse moves don't reach it.
- **The screens' keys and buttons** ([log](logs/2026-11-27-ravager-sl-interface.md)): out of a fight **U** (USE) and **I** (the inventory) open them straight,
  and the top-left icon (22,17) opens the screen last used. VIEW CHARACTER is at 47,171, VIEW INVENTORY 74,171, LEVEL 197,171, and hovering names a button in
  the bar below. The USE screen acts for the leader out of a fight: a portrait click doesn't change who. The small top button left of a portrait is MAKE <NAME>
  LEADER (47,43 the first).
- **The opening party**: Ar'Anda (elf preserver/psionicist/thief 6/6/7), an earth cleric 7, Thy'rokh (thri-kreen fighter/druid, the leader), and a half-giant
  gladiator 7. Its sheets are at the far pointer DS:19C5h.
- **Keys in the sequel's window** (2026-11-29): `xdotool key --window W` delivers nothing; `xdotool windowfocus W` first, then a plain `xdotool key`. A DOSBox
  of the sequel's that ignores SIGTERM (a hung talk) goes with `kill -9 PID`, its own pid only.
- **Keys** ([with the Loader attached](../obsidian-edition/HOW-THE-GAME-WORKS.md)): I inventory, V character, U the USE screen, M the overhead map, O the world
  map, J the Journal, C the calendar, 1-4 the leader, 5 the whole party shown, 6 the leader only, H the view back to the party, Escape the game menu. In a talk
  the number keys, and Space to go on.
  - **In a fight**: W wait, G guard, A animations. Q opens a GUARD / WAIT / END TURN box beside the member: click END TURN, its place found on a grab.
  - **The menu's Options** (240,67) opens the preferences, whose bars are MESSAGE DELAY, SOUND EFFECT VOLUME and GAME DIFFICULTY ([the
    volumes](RESEARCH-PICTURES.md#the-volumes-and-the-preferences-window)).
- **A click read off a screenshot**: `ravclick.py` takes the game's 200 lines, a 640x480 picture shows them as 480, so x / 2 and y / 2.4. From `ravager-fayina`:
  hold Up 0.8 s, two right-clicks, look at Fayina (120, 54), the lips (148, 81) ([log](logs/2026-12-27-names-and-words.md)).
- **The pointer** over bare ground shows its barred form (an orange ring: the sword's, then the eye's); right-clicks go arrow, sword, look, so take a picture of
  it before a click on a person: **the sword on Notaku started a fight**. With the eye on him the Look box's first button (left, about game 181,66 when the box
  is beside him) talks.
- **Walking**: the **arrow keys** (not the keypad's) walk the leader a step (16 px) a press and the view follows; clicks with the arrow walk too but only on
  screen, and are barred near its edges or on walls. Out of a fight only the leader is on the map (its object, 2 for Thy'rokh as leader); world pixels are
  screen pixels from the camera (DS:1408h). Inside a building with its roof cut away the leader can be hidden behind the roof's edge. The area map (game menu)
  shows a marker that doesn't follow the party.
- **Items on the floor**: a look click on one picks it up onto the pointer (mode 3); a click on the leader then puts it in the leader's pack. A look on a body's
  pile opens it. Each item on the floor is a dynamic thing of kind 1 (the things table at (load+3F49h):0C33h, 3 bytes: kind, first item; its place in the
  DS:67BBh record +3, +5) ([log](logs/2026-11-30-ravager-kalaobuta-charm.md)).
- **Moving items on the inventory screen** ([log](logs/2026-11-22-ravager-class-restrictions.md)): a click on an item picks it up (the backpack's cells light
  where it may go), a click on a slot puts it down ("CANNOT USE THIS ITEM", "ILLEGAL PLACEMENT", "NEED TWO FREE HANDS", "THRIKREEN CAN'T USE" leave it on the
  pointer); a click on another portrait shows that character with the item still held, so it can be carried across. Window to game: x / 2, y / 2.4 (Ar'anda's
  right hand game 65,92, the left 172,92, the legs 172,127, the backpack's first cells 195,27 and 207,27; the portraits 25 by 25, 69, 117, 165).
- **The combat log panel's clicks** ([log](logs/2026-11-27-ravager-log-clicks.md)): the press must be taken in the mouse driver's event handler (DSCLOG2's
  MOUSE_EVENT, PANEL_EVENT), as SL's is: in the main loop's pointer call it is seen only while the button is down, and the game's handler walks the party to it
  anyway. Click the panel's header at game y 126 (docked), not window y / 2.
- **The walkthrough**: `setup_guide.sh`, then `$WORK/guide/ravager.txt`, the owner's copy from the private repository.

### Tyr and the Harbinger's Roost

The save for the Roost is `ravager-roost`, and for the street `ravager-after-ambush`.

- **Tyr from the save**: the street runs north-south at x ~1175; its south end is the city gate ("The gates are locked."). Uhubito's building east of it (door
  on the street, y ~1340); an alley east at y ~1225 (entered from the street at y ~1225-1240), past Arslan's side and the beggar, along the Harbinger's Roost's
  north wall (no door there: its arches are inside doorways seen through the cut-away) to the map's east edge (x ~2020); two thieves stop the party near x 1840
  ("Run along now, pip" makes them fight: won by Computer Control, the party hurt). Fayina is in the Roost's back room (1807, 1352).
- **Shadow Square from there** (`ravgo.py y 1224 x 560 y 1130 x 420 y 1000 x 300 y 900`, about 2 minutes): a ranged-weapon stall blocks y 1224 at x 536 (its
  seller in front of it talks: 1 opens the shop: the Limbo seller 323, thing 16), Notaku's stall north of the end.
- **A shop in a minute on Recompiled** ([log](logs/2026-12-29-own-window-colors.md)): from `ravager-after-ambush`, route clicks 70,3, 60,3 and three times 6,80,
  4 s apart, bring the party to the ranged-weapon stall; two right-clicks, a click on the seller at 98,24 and key 1.
- **Tyr's thieves for a fight** ([log](logs/2026-12-20-body-weaponry.md)): from `ravager-after-ambush`, the arrow keys Up 8 and Right 40 (world 1839, 1224), or
  `ravgo.py y 1224 x 1835 y 1253 x 1841` (a straight `ravgo.py x 1841 y 1253` can stop against a wall at 1265, 1259; 2026-12-06), answer 2 ("Run along now,
  pip"), Space: two thieves and two thugs; Computer Control for all four on the USE screen in the fight (the lower small icon by each box, game 47,52 / 100,52 /
  47,112 / 100,112), Escape to close it. `ravgo.py` says "stuck" once the thieves' talk box is up (it got there): grab the window to see (`shot.sh` is Shattered
  Lands' window only; `import -window` on DOSBox's).
- **The Roost's door** ([log](logs/2026-11-30-ranger-rest-cures.md)): on its north wall at world x ~1621 (an arched doorway with white steps, drawn as if
  inside): the arrow clicked on the steps takes the leader through (the arrow keys stop at the wall line, y 1274). Inside: Reyhan, the owner, behind the counter
  (the look pointer on him talks: 1 rent a room, 3 one night, 25 cp: "the room at the end of the corridor, second door on your left": the corridor runs east
  along the south front, the second doorway is open, its steps clicked again). Renting adds one map object, a fire ring (object 156 at 1976, 1352, kind -1317),
  beside the bed (which takes no pointer).
- **The route to the ring by the arrow keys** (from `ravager-roost`, about 3 minutes):
  1. The look pointer (two right-clicks from the arrow) on Reyhan (game 150,128), keys 1, 3, 4 (rent, one night, goodbye). The talk ends on Reyhan's "Goodbye.":
     Space closes it.
  2. Check the pointer: the arrow keys do nothing under the sword or the eye.
  3. Left 4, Down 9, Right 14 (the corridor, x 1871, y 1465), the arrow on the second doorway's steps (game 270,104), Up 6 (beside the ring, 1956, 1335).
  4. The look pointer on the ring (game 267,108) and click.
- **The route by `ravroute.py`** ([log](logs/2026-11-30-ranger-rest-cures.md)): after the rent, 6 and `ravroute.py 1976 1420`, then Up 4 (the leader at
  1968,1348, the ring at game 270,110 with the camera 1728,1256: the look pointer on its right edge, 276,112). Look with the leader alone: with the whole party
  shown (5) the members stand over the ring. Inside the room the doorways' squares read 40h on the walk grid (`ravroute.py`: NO ROUTE): Down 11 with the arrow
  keys to the corridor first, then `ravroute.py 1746 1364` back to Reyhan (the look pointer on him at game 152,100). His "more than one night" (1, then 2)
  offers one night (2), two days (3), a week (4) and a month (5): untried.
- **A look at the ring rests the party** (the screen dims, 8 hours: HP back, spells, DSCLOG2's REST_POISON per member) only with the Loader's `inn_rest` fix:
  the game's own script loses the one paid night (dsloader/ravscripts.py SCRIPT_FIXES; [log](logs/2026-11-20-ravager-dicelog.md) 25-26). A second look takes the
  spent ring away.
- **The sequel's rest at the Roost** (2026-11-29, [the rest cures by sphere](logs/2026-11-29-ravager-parity-followups.md)): `pointer.py` and `click.py` are
  Shattered Lands' (its pointer words): in the sequel they only right-click and move the party about; use `ravclick.py` (two right-clicks from the arrow give
  the look). After a load the party is spread (DS:13FAh 1), and the arrow keys stop: press 6 first, then 5 to spread it again before the look on the ring if the
  test is a spread party's rest. `helpervars.py rp_spell rp_best` after a rest says whether the priests' pass ran at all (0 and 0: it didn't).
- **Resting**: only at a fire ring (the Look icon on it), or a room at an inn (Tyr's Harbinger's Roost, 25 cp, southeast of the start; a made party gets there
  without the walk: [the steps](logs/2026-12-27-sheet-fight-numbers.md#learned)). The Mines of Tyr level 1 have a fire ring in the room past exit C (the owner's
  map, 2026-11-20: by the dying miner).
- **A rest test's edits** ([log](logs/2026-11-30-ranger-rest-cures.md)): `ravmem.py` (hit points, PSP, status, priest and wizard slots left: `hp=M:V
  slots=M:L:N`), `ravkits.py set/levels/flags` for the class (a ranger: class 13-16, flags 200h; keep the kit byte's 40h on the game's own party), `ravdice.py`
  with `RAV_NO_SAVES=1`, `restvars.py --rav` for the pass's levels.
- **How a look reaches a rest** (2026-11-20): the look dispatcher (63174h-63400h) runs the object's look trigger scripts (a 66h trigger: trigger list
  load+3C10h:13h, bit 8 of 28:834's flags), then, if the object is still there, the program's own look (5B0h:70h, 69473h), whose kind-525h (1317, fire ring)
  branch calls rest(0, 8, 7FFEh) (6951Ch: the rest routine 8CA7Ah). A script's do_action 1 is rest(1, ...), the healers' full heal (status 1 for all, the dead
  too). do_action 15 is no camp: it sets DS:1440h (the pointer mode: 1 the arrow) and DS:4596h to 1, the end of many scripts. To list the triggers: the six
  lists' heads are at load+3C10h:0Dh-17h, records 13 bytes at the far pointer DS:40C0h (+4 the object, +0Bh the next).

### Jumps, scripts and probes

- **Any region for a test** ([log](logs/2026-11-27-ravager-encounters.md)): `startat.py --rav REGION COL ROW` after any load, with no talk. Where a log or an
  entry below names `ravjump.py REGION COL ROW` (after `ravload.sh ravager-roost`, then the look on Reyhan at game 150,128), startat.py does the same.
  - **How it works**: the script command 5Eh moves an object (7FFEh the party) to a region (255 Limbo) and square. GPL 4 is the doors' shared one.
  - **A region's triggers** are MAS N's (6Ah: an area x, y, w, h, an offset, the GPL script; 65h/66h/6Fh: an object's look, talk and the like).
  - **A save edited to another region** (SAVE 18 and 45) only redraws the map under the old region's objects (SAVE 1). A map record's place is its +0Ah/+0Ch,
    and +3/+5 its picture's corner.
  - **Fights at once**: 0x42 the Cloud (air drakes), 0x3E Volcano 1 (fire drakes), 0x44 (the Tarrasque: the area 31-36, 46 runs GPL 124, the cinematic and the
    fight). In 0x43 the earth drake (object 6541 at square 85, 13) rises, but the view stays the Roost's until the camera DS:1408h is written and USE opened and
    closed, and a fight there hangs, for the party isn't set up.
  - **Into a scene that wants its entrance** ([log](logs/2026-11-28-ravager-script-fixes.md)): region 1 (Humbleton) square 20, 20 is inside Ptar's cave, and a
    jump there leaves the party half in, with the scene's triggers unset. Jump to open ground beside the scene's exit area (MAS N's 6Ah areas, a GMAP 0 square)
    and walk in: `1 73 86`, the camera set, Up into the mouth (73,83) and Yes ([a script](logs/files/2026-11-28-ravager-to-ptar.sh)).
  - **The Forest jump can leave the camera behind**: open the overhead map and move the pointer to its edge to scroll the scenery. Check the room's landmarks
    before treating a capture as evidence for a placement.
- **Looking at any spot of a region** ([log](logs/2026-11-27-ravager-furniture-review.md)): after a jump, write the view's top left (DS:1408h, two words) to the
  spot less (160, 100), then U and Escape (USE opened and closed) redraw the map there, the party left where it stands: a picture of any placement without
  walking. Pick the jump's square as the open GMAP square (0) nearest the spot. A jump into Mines 3 near the throne (3Ah, 15, 46) lands in a fight. A second
  jump into 3Ah is all white unless flag 212 is set first: the test's doing ([log](logs/2026-12-27-bracelet-carriers.md)).
- **The other half of a two-layout region, for a look** (2026-11-28, [log](logs/2026-11-28-ravager-furniture-remaining.md)). After a jump, writing the camera
  (DS:1408h) into the half the story state hides (the Alliance HQ east of x 1024, the ruined layout) and USE / Escape draws it: enough for a picture, not for
  walking. Mosaic (0x3C, 18 37) lands in Ikibod's talk, which holds the camera; Cosmos (0x44, 37 27) is clear of the Tarrasque's area.
  `logs/files/2026-11-28-ravager-furniture-region.sh` takes a list of spots in one load.
- **A figure's frame live** ([log](logs/2026-11-27-ravager-encounters.md)): a map record (DS:67BBh + 25h n) holds at +12h the frame being drawn with its width
  and height (a byte each) and at +18h the step of its SCMD script (the frame shown is the previous step's): poll it beside window grabs to tie a glitch to a
  step. The stock game (`RAV_SKIP=figures`) at the same jump is the control for any redrawn figure.
- **Seeing a picture no map object uses** ([log](logs/2026-11-28-ravager-merchants-691.md)): Limbo's objects (the shopkeepers 152-155, 320-325 on picture 691)
  are never on Tyr's map. After `RAV_MENU=1 ravstart.sh` has written the Loader's `dos/OBJEX2.GFF`, set a visible object's picture (its OJFF chunk +12, a word)
  to the one to see, then load: the object shows it, with the object's own colour change applied. Test-only: the copy is rewritten on the next start.
- **Another person's figure for a look**: with the game at its loaded save, write one object's OJFF and RDFF over another's of the same length in
  `dos/OBJEX2.GFF` in place, then jump: the area reads them as it is entered.
- **A script probe** (2026-11-28): `ravprobe.py HEX` puts any commands in Reyhan's talk the way ravjump.py puts the move, then return and exit: the game's own
  interpreter runs them and `ravtext.py` reads back what they print. The ore voucher sale was checked that way (460 vouchers given with `39 ...`, the sale's
  commands copied from GPL 143). Both tools find the talk by the copy's GFF index (`ravjump.talk_at`): a copy whose scripts the Loader lengthened keeps the old
  chunks' bytes too, unindexed, so a search by the talk's bytes finds two (2026-11-28). What a probe can use
  ([log](logs/2026-12-27-more-slips-and-wrong-words.md)): 22h request 23 puts an effect on somebody (spell -1, caster 0), 40 takes one off, 46 casts the spell
  its last number ends in; a combatant's field 13 is its hit points, 22 its status (1 Okay, 7 Dead); `16270f8201`, then `168c3482018201` for each member, walks
  the party in 8028h, and `418928` makes that member the active one. `14 at script` calls a part of a script as the Loader's copy has it, a mend's included.
- [Probing an award](logs/2026-12-18-script-slips.md). A fresh GPL 140 can differ at 126h, inside ravjump's comparison. For a short test, use the indexed chunk
  and verify every byte being replaced at 45 decimal against the original. Keep the probe before 126h. Relocate the loop's two addresses for that entry plus any
  preceding print. Set scaler to none for 320×240. In `ravager-roost`, `ravlevel.py show` gives partial sums while choices are open. Finish the psionic and
  spell choices (Exit at 200,140 or 203,146, confirm at 110,92) and check CLOSE in `ravtext.py` before comparing.
- **How a script hands over an item, and a probe of a real script** ([log](logs/2026-11-29-helmine-net.md)): Helmine's cloak (GPL 3 at 4CCh) is `5Ch (count,
  -object, from, 9999)`, a TAKE (32767 all; -1 the talker, 7FFEh the party; 9999 to no one; of a stack, +02h of the item, it takes that many off,
  logs/2026-12-24-crossing-faults.md), then `16h` setting (7,2) to `1Eh(-object)`, which makes one, then `CALL 14h (491, 27)`, GPL 27's hand-over: to the active
  member's pack (39h) or else dropped at their feet (25h). `ravprobe.py 14XXXXNNNN` (a CALL of script NNNN at XXXX) runs a real script's part, as the Loader's
  copy has it, from Reyhan's talk.
- **A scene to order: the Crypt's bone piles rising** ([log](logs/2026-11-30-ravager-skeleton-rise.md)): a script's step can be played without its story by
  patching the script in memory: walk onto a trigger once so its GPL is in the buffer, find its bytes in DOSBox memory and write the wanted request over them
  (then `15 31`), and walk onto it again. The GPL file on disk is cached and changing it does nothing. Request 22h 5 on an object (negated) plays its state's
  turn (the pile's rise, SCMD slot 34); 22h 9 transforms it at once. The Crypt: `ravjump.py 0x43 95 46`, its portal trigger (95,40) runs GPL 20 at 1377, the
  piles in view with the camera at 1400,504. Tools in logs/files/2026-11-30-skeleton-rise/.

### Fights and shots

- **Starting a fight with people who only stand there**: right click bare floor until the pointer's mode (DS:1440h) reads 4, the sword, then click the person.
  From afar the party only walks up; click again beside them. `q` in a fight opens the member's GUARD, WAIT, END TURN box (END TURN at game 40,109); with no
  fight on it opens the USE screen, and Escape then is needed before anything else ([log](logs/2026-12-22-bare-npc-gear.md)).
- **A fight at will** (2026-12-23, [log](logs/2026-12-23-audit-fixes-played.md)): `startat.py --rav 0x32 99 62` stands the party by a miner; with the sword
  pointer a click on him shoots the leader's missile weapon, before round 1, and starts it.
- **The Pyramid garden's defilers**: `startat.py --rav 0x34 49 33` from `ravager-roost` stands beside one. People there keep their gear in the pack
  (`ravitems.py` slot 14 and on) till a fight starts, then hold it (slot 3).
- **Attacking**: in a fight the **Walk pointer, the plain arrow**, clicked on a foe walks to it and attacks (the manual); the sword pointer shows a barred sword
  in a fight and does nothing, unless the member has a missile weapon (the next entry). Right clicks on bare floor cycle arrow, sword, look: track the pointer
  by picture, not by count. A foe under the arrow turns red. In a crowd a click can take the wrong figure (`ravfight.py attack` aims at a figure's place + 10,
  22). `ravfight.py fight` attacks on every party turn; the ambush was lost that way (Gerakis never struck).
- **Computer Control**: **U**, then the USE screen's lower small icon left of each character box (47,53 / 98,53 / 47,112 / 98,112), lit orange when on. The
  upper one marks the character shown. The inventory screen has the same icons, but may miss one in a fight. All four on won the opening ambush by itself (3
  Draxans, a templar) with the party standing.
- **Talk to a foe in a fight** (2026-12-30): on a party member's turn, two right clicks turn the sword into the eye; click the foe and press the first button of
  its Look box (the mouth). `ravager-roost` has Computer Control on: turn it off first, or the party kills the foe.
- **Sides**: the creature record's +15h is its side: 0 the party, 1 the town's people, 4 the party's summons, 7 a foe. Its name is +21h (16 bytes). A wizard's
  summons (Mordenkainen's Sword) is creature 4.
- **To have Ar'Anda struck**: her thief class makes her hide each turn, and no foe swings at a hidden one. Set her classes without the thief (`ravlevel.py set 0
  40000 3 11,12 18,6`) and walk her among them.
- **Shooting and throwing** ([log](logs/2026-11-30-halfling-sling.md)): with a missile weapon in the bow's place (item slot 2; the quiver is slot 1) the **sword
  pointer** (pointer mode 4, DS:1440h: one right click on bare floor from the arrow) on a foe more than a square off shoots it, even with a hand weapon held. It
  stays barred on bare floor, on a party member, on a foe out of the weapon's range and for a weapon the class may not use (a cleric's staff sling).
  - **By the keys**: in a clump the figures hide each other from the pointer. **Tab** (the nearest enemy, then the next) **and Enter** shoot a far foe as well,
    and Tab's log line gives the bow's chance beside the hand weapon's. With any foe beside the shooter both walk up and strike with the hand weapon instead:
    step away first with the arrow keys, a square a press ([log](logs/2026-12-17-ravager-summons.md), runs w2-w3).
  - **To arm a member**: `ravsetitem.py ITEM OBJ[:PLUS[:SLOT[:COUNT]]]` before the fight (`14 700::2 13 701::1:24`: a bow in the bow's place, 24 arrows in the
    quiver). Or make the weapon already in the bow's place another on the member's turn (`ravsetitem.py 3 706`, a staff sling; `3 703:::24`, darts): it is used
    at once.
  - **An item in a pack or on the body changes the same way**, and keeps its place: an item's box needs no free cell ([log](logs/2027-01-01-round-four-faults.md)).
  - **The objects**: 700 bow, 701 arrows, 703 darts, 704 chatkcha, 705 sling, 706 staff sling, 707 throwing dagger, 708 net, 6981 the Rainbow.
  - **Computer Control** shoots with a bow given this way. A Draxan's sheet made race 8 in memory gets the thri-kreen's paralysing bite, which can lose the
    party the fight: raise the party's levels (`ravkits.py levels M 18`) so it saves ([log](logs/2026-12-08-thri-kreen-missile-dodge.md)).
  - **On film**: Dark Sun Recompiled shows a shot in flight, three to seven frames of a 60 a second grab ([log](logs/2026-12-25-ravager-shots-and-slips.md)).
- **The sequel's javelin (702) is a hand weapon** ([log](logs/2026-11-30-halfling-sling.md)): its type's range is 1 (`ravtypes.py TYPE...` prints a type's flags
  and range: chatkcha, darts and throwing dagger 9, the net 4, sling 16, staff sling 15, bow 17).
- **A bow's shot is the arrows' attack** ([log](logs/2026-11-30-halfling-sling.md)): the attack's item type is the arrows' (6), and the Rainbow shoots the
  quiver's arrows while there are some. `RAV_FRAMES=1` on `ravdice.py` ends each THAC0 line with the set-up's own numbers (its THAC0 after the to-hit routine,
  the attack's item type and the distance, "mode"): the way to see what an attack was made with. A race for a rule's test: `ravkits.py set M KITBYTE RACE` (6 a
  halfling; the opening party has none). A shot beside a foe that came up that round, and a walk out of a foe's reach, draw its blow: raise the hit points first
  (`ravmem.py hp=M:250`).
- **An archer for a test, and the quiver's last arrow** ([log](logs/2026-11-28-ravager-engine-fixes.md)): make the edit **before** the fight starts: a fight
  sets each combatant's ready weapon as it begins, so a bow given mid-fight is swung as a melee weapon (1d1 + STR) and the pointer stays the sword. Before the
  thieves' fight on the way to the Harbinger's Roost (`ravager-after-ambush`, `ravgo.py` to about 1841,1253, answer 2, Space), Gerakis's long sword (his item 13)
  made a bow (type 18, +13h slot 2) and his left-hand item (14) one arrow (type 6, slot 1, +2h count 1). With a bow ready the right-click cycle is walk arrow,
  bow, talk; with no arrows left it is walk arrow, a barred bow, a barred talk. DSCLOG2's `ammo_out` (sym in the build) holds the archer whose round was cut, -1
  when none.
- **A thrower with the Net +1** ([log](logs/2026-11-29-ravager-net.md)): the same fight, Gerakis's item 13 made a Net +1 in slot 2
  (logs/files/2026-11-29-givenet.py `13 2`) and his long sword (item 14) put in the pack from the inventory (a click on it, a click on a pack cell: a drag
  doesn't take); the weapon hand refuses a net. With no hand weapon the right-click cycle is sword, eye, arrow: the sword on a foe at range throws the net (its
  chance shows), on a foe right beside it is barred. A hit casts the item's power (Hold Person, with the target's save in the dice log), and the net is not used
  up. Gerakis is the USE screen's fourth box: its lower small icon (game 100,112) turns his Computer Control on, so for him click the portrait, not the icon.
  xdotool's own mouse moves don't reach the sequel's pointer: use `ravclick.py`.
- **A party member with nothing in hand** (a thri-kreen too) can't attack after a slot edit in memory alone (a barred sword over a foe); moved to the pack on
  the inventory screen (pick the hand's item, click a pack square) the foe turns red and a thri-kreen fights with its claws and bite (the inventory's DAM
  "<4x1D6+8>" with Erdlu Claw). A spellbook for a test: `logs/files/2026-11-26-ravager-new-spells-scroll.py ITEM POWER 60` (the record of item 60, a spellbook,
  over a carried item; the box's spell icon then teaches). A level up for CHOOSE A SPELL: the log's `-levelup.sh`; creation's: `-create.sh` (a throwaway copy's
  roster).
- **A readied item's power, and saving in the sequel** ([log](logs/2026-12-04-ravager-aranda-shadowseeker.md)): the game puts a weapon's helpful power on its
  wielder (an effect record at the game's effects, 10 bytes: owner, caster, spell, the effect at +6, handle +7, 15 at +8) only as the item is readied on the
  inventory screen, and takes it off as it is taken up; **a load doesn't put it on**, so an item written into a hand in memory has no power until it is taken up
  and put back (or the Loader writes the record: `defaultparty.rav_blade_power`). Look at the effects with `ravmem.py` (its last column).
- **The Draxans' ambush can stall on the game's pathing** ([log](logs/2026-11-29-helper-memory-pass.md)): in 1 of 3 runs the Draxans stayed in the house on the
  street's west side, one Draxan's turn never ended ("NO PATH FROM HERE" in the dice log) and neither `ravfight.py fight` nor `tabfight` freed it: start again
  rather than wait. A helper's counters in play (`ghost_draws`, `spec_hits`, ...): `helpervars.py NAME...` (`--sl` for DSCLOG).
- **The ambush for a party taken over from Shattered Lands** ([log](logs/2026-12-26-recompiled-own-saves.md)): a level 5 party loses it. Hold it up with
  `ravmem.py hp=0:250 hp=1:250 hp=2:250 hp=3:250` every few seconds, and let `ravfight.py tabfight` fight with the dice log attached: without it Tab picks no
  foe and nobody attacks.
- **Write to no creature slot past 63** ([log](logs/2026-12-26-wake-panel-and-opening.md)), and don't write to the foes with a loop over `ravfoeset.py`'s list.
  The table holds 64 creatures, and the map's things follow it. A write there leaves a map with no party and few walls, and so does a save made after it.
- **Loading while INTR49 is spoken** (the ambush's narration) waits on the loading picture until the 48 seconds are over.
- **The transferred party in Tyr's ambush** under Computer Control: give the four HP 250 and base AC -10 in memory (48h sheets: `sheet * 48h + 21h`; never
  saved) so the fight lasts 30 rounds or more; put an archer's melee weapon in the pack (an item's +13h 14) to have the AI shoot, though it may take it up
  again.
- **To see the Look box's description** a monster needs more than HP, AC and THAC0 to say: Draxans have no defences, so set their resistance class (the
  creature's +0Fh) to 2 in memory for a test (never saved).

### Spells in play

- **A priest spell for a test** ([log](logs/2026-12-20-body-weaponry.md)): a priest knows every spell its sphere allows (the byte a spell at file 478E3h: 1 air,
  2 earth, 4 fire, 8 water), so make a member a cleric of the spell's element (`ravlevel.py set 1 5500000 1 1,0,0 20,0,0`: Terrannus an air cleric) and give
  slots (`ravmem.py slots=1:5:3`); on his turn U, LEVEL (197,171) four times, Insect Plague the third icon (214,59). The thief up the street answers NO LINE OF
  SIGHT: aim at the thug beside the party (183,72). The dice log is `ravdice.py` (not started by `ravload.sh`).
- **A cast is spoiled** (USE's icons crossed out) when the caster was hit earlier that round ("YOU WERE HIT") or moved: AC -10 and no step before a cast. Or set
  the caster's byte at the load segment + 3C4Fh:0B2h + the member to 0, then press LEVEL ([log](logs/2026-12-26-beast-form-study.md), with a way to end a timed
  effect at once).
- **Saves for a test** ([log](logs/2027-01-02-manual-review-faults.md)): write the sheet's five at +31h (1 always saves but on a 1, 40 never), but don't paralyze
  that creature: it then fails every save. Foes of one kind share a sheet.
- **Turn Undead's icon** is at (157,146), under SPELLS LEFT, for a cleric; a right click describes it. Out of a fight it is there too.
- **Blade Barrier** is a wall: a click for each end. It acts on whoever stands in it as their turn or the round starts.
- **The USE screen's LEVEL** goes round only the levels the caster has spells of, and keeps its level between openings. Give it 2.5 s between clicks.
  `ravknow.py N` writes the slots again when a level shows 0.
- **Targets**: an offensive single-target spell won't take an ally ("INVALID TARGET"), and Hold Person found NO TARGET on a Draxan.
- **Items saving against acid** ([log](logs/2026-11-22-ravager-item-saves.md)): the acid checks (7CEC0h the weapon, 7D02Ah the armour) are reached only from the
  power handler's switch (656ECh, the power at [BP+0Eh], 81 cases at CS:28C1h): Crystal Brittle 103 and the monster powers 275, 283, 284. To play one ([the
  second log](logs/2026-12-14-acid-told-once.md)):
  1. `ravknow.py 103 18`. Crystal Brittle is a touch ("OUT OF RANGE" from two squares), so walk the caster beside the foe, and keep it from being hit that round
     (base AC -10 at sheet +21h).
  2. Cast it from USE (level 9) on a foe. A foe under the spell's pointer shows red; a foe was taken about (8, 5) off its `ravfight.py state` place.
  3. The armour loop takes only the worn slots 0, 6 and 9, and Tyr's street thieves have their armour in slots 14-16 at the fight's start: `ravitems.py N
     --worn` moves it.
  4. Casting the last of a level's slots shows "ZERO LEVEL 9 SPELLS TO CAST": write the slots again and press LEVEL round.
  5. A control with the rule off records nothing in the helper: read the dice log's plain d20 and the items gone (`ravitems.py`).
- **With STORE/RECALL and the starting gear** ([log](logs/2026-11-25-ravager-join-gear-spells.md)): DONE's windows (CHOOSE A SPELL, then the powers' pop-up,
  which every class gets: everyone has a discipline) all come before GEAR_DONE (6E2F2h), so its hold for the Loader starts only once the last window is closed,
  however long they stay up (gear_timeouts stays 0). CHOOSE A SPELL's LEVEL button does nothing while the level being picked is 1 (CR_CAP is that level). A
  stored roll outlives NEW: it is forgotten only at the first button after a change of race, sex, classes or kit, so a new character like the stored one could
  RECALL it (SL's DSCLOG the same). Making more than one: View Character's bar's right icon (270,171) goes back to the title menu, then CREATE CHARACTERS again;
  a right-click on slot 2 (117,56) puts its menu top right (NEW 160,57), on slot 3 (70,127) beside the slot (NEW 110,118). PSIONICIST on the classes' list is
  (265,53).
- **The pop-up windows' buttons at creation**: the powers' discipline button (115,140), EXIT (202,140), its icons from (121,62) 19 apart. CHOOSE A SPELL's icons
  five a row from (124,74), 19 by 17 apart, LEVEL (107,147), EXIT (205,147). "YOU HAVEN'T CHOSEN"/"YOU HAVE MORE"'s EXIT (112,92).

### Its dice log

- **Its fights in the Loader's dice log** ([log](logs/2026-11-20-ravager-dicelog.md)): `python3 ravdice.py SECONDS [OUT]` runs dsloader.ravlog.RavDiceLog (SL's
  dice log on the sequel's layout, its memory read only) on the running sequel. Addresses found for it: the combatants selector 388h at C33h (load + 3F49h), the
  initiative selector 308h at DCh (load + 3C4Fh), the attack's target DS:4206h, the item types 15 bytes (DS:19CDh), the item names RESOURCE.GFF's TEXT 1000 (a
  line a name, from 1), the rules' small tables SL's +70h. A selector's segment: the segment table at load + 45E8h, + the selector. `ravds.py --fuzzy HEX` maps
  an SL data address by the code round its uses. The AC function is the sequel's own (5D520h; its end 5D6E6h, PROBE_AC). `ravdice.py --all` shows every roll and
  each AC worked out.
- **To find an unnamed roll's code** ([log](logs/2026-11-20-ravager-dicelog.md)): catch its entry (its frame's first words are the return address, then the
  arguments: the dice routine's count and sides) and read the code at that address at once, before the overlay moves, then find those bytes in DSUN.EXE.
- **A specialist's line in the dice log** ([log](logs/2026-11-24-ravager-specialize.md)) reads "THAC0 19 base, +3 in bonuses, +1 specialized = 15" (the sequel's
  set-up frame isn't SL's, so the bonuses aren't itemized) and "1d6 = [3] +1 weapon +2 specialized +4 STR 18". DSCLOG2's `spec_hits`, `spec_damages` and
  `spec_rates` count what it did (`helpervars.py`).
- **Another agent's dice log** attached to this DOSBox writes its rules word into DSCLOG2's header: a run whose `rules` (header +170) isn't the Loader's is
  void.

### When it quits, hangs or freezes

- **"Illegal Op (gpl=49)"** as the game quits means that the script interpreter met code it can't read. `RAV_STDOUT=1` shows it, `RAV_MARK=1` writes ENDED.TXT.
  Two causes so far: a jump into a patch's site ([finding why the sequel quits](RESEARCH-RAVAGER-RECORDS.md)) and [a site's way
  back](#running-and-changing-its-code) one byte late.
- **DOSBox dying in a fight**: `ravstart.sh`'s `RAV_CORE=normal` (the CPU core) and `RAV_NOEXIT=1` (DOSBox stays up if the game quits) tell the dynamic core and
  the game's own exit apart. `strace -f -e trace=exit_group,kill,tgkill -p PID` on DOSBox shows how it ends.
- **The game quits to DOS with an empty STDOUT.TXT at the fight's first blow** ([log](logs/2026-12-06-ravager-high-spells.md)): a routine in DSCLOG2's tail
  (DV_HIT) made a near call to a routine in the segment. Use `push word ROUTINE / call seg_call`; test_dsclog2_room's cross-part test catches it too.
- **A helper's work in the timer's interrupt keeps all 32 bits** ([log](logs/2026-11-29-ravager-dicelog-crash.md)): both games do fixed-point sums in EAX, ECX
  and the others (`movsx eax,si`, `imul eax,[bp-0Ah]`), so a handler the timer runs (LABEL_STAMP and LABEL_PUT) must PUSHAD, not PUSHA. With PUSHA the sequel's
  opening ambush with labels on died in rounds 1-5: "Illegal GRP4 Call", "Stack overflow!", the data segment and even DSCLOG2's header overwritten. A call word
  the main line and the timer share (DSCLOG2's FAR_NEAR) is set by one XCHG and given back after. The "Illegal Op (gpl=49)" quits above were another fault,
  mended before it.
- **A walk copied onto a creature freezes input** ([log](logs/2026-11-28-ravager-engine-fixes-2.md)): giving object 17 in Tyr's street (a creature with no
  script of its own) object 15's entry of that table in memory stops every click and key reaching the game within a minute, while game time goes on. A test of
  stuckwalk wants a real save made mid-walk instead: F5 with the dice log while the pedestrians walk, then that save loaded.
- **A message box to order** ([log](logs/2026-11-27-ravager-cutscene-mouse.md)): in the Tyr ambush, a click on game (14,188) (inside the closed room at the
  street's lower left) on a party turn says NO PATH FROM HERE.
- **Where a busy loop spins** ([log](logs/2026-11-27-ravager-cutscene-mouse.md)): a ring in DSCLOG2 that the timer fills with the interrupted CS:IP (its frame's
  return address) found 69BDDh at once.

### Running and changing its code

- **Running one of its routines on the live game** (`ravthief.py`, the thief skills): most of its code is in overlays swapped out to XMS, so lay every overlay
  above A0000h from Dark Sun Recompiled's `build_image.py` (its PSP set to the live one) with that image's stubs, the live memory below; and give the emulator
  SS = DS (Borland reads stack buffers through DS).
- **Running a routine through the helper** ([log](logs/2026-11-22-ravager-class-restrictions.md)): an overlay routine the Loader has patched with INT F5h
  (DSCLOG2's sites) can't run in the emulator as above, which stops at an INT and lays the overlays over C0000h-FFFFFh, where DSCLOG2's upper memory block is.
  `ravthief.py --helper` shows the way:
  1. Patch the site's bytes in the emulator's copy.
  2. Copy DSCLOG2's segment (the INT F5h vector's) to A01Bh:0 (A0000h-BFFFFh is free in the image) and point the vector there.
  3. Dispatch every INT as real mode does (FLAGS, CS, IP pushed; CS:IP from the vector table).
- **Forcing a case in a fight** (2026-11-22): an edit of the game's own overlay code in memory doesn't hold: the fight's overlays are reloaded from XMS several
  times a round, each time at another address (the attack set-up was found at 5B865h, 5C215h, 5E445h, 5F3D5h and 60025h within one fight), so a loop re-patching
  it every 50 ms still missed most attacks. Edit DSCLOG2's own code instead (it stays put in its upper memory block, its segment the INT F5h vector's; offsets
  from `nasm -l`): for the backstab test MISSILE_REAR's first 25 bytes (914h, the class restrictions' version) became `or si,si / jnz .out / mov byte [bp-19h],1
  / mov byte [bp-21h],1 / sub word [bp-1Eh],4` and NOPs, so every attack of the first member is from behind and a backstab, as the game makes one.
- **The overlay manager fixes up segment words in overlay code** (`mov ax,370h` at 999F8h, as `mov dx,338h` in least_scores): none of them is in the MZ
  relocation table (`gamepatch.relocated` doesn't see them; `gamepatch.overlay_fixed` does, and `patched` refuses a patch over one since 2026-12-22), so a site
  whose INT number or NOPs land on one runs another INT (here: DS:4 and DS:4Ch written, the Borland signature broken, the Loader's `find_data_segment` then
  None). Put a site after such a `mov` (999FBh).
- **SITE's way back** is the byte after the site's number: for a 4-byte site the NOP. So a site that stands for a jump adds the target less that address. One
  byte late, PSI_LIST jumped into an instruction ("Illegal Op (gpl=49)" on a click).
- **Any word of the game's rewritten so at start-up goes between `WW_REFS` and `WW_REFS_END`**, the only ones Dark Sun Recompiled reads at run time. The swing's
  `[BP+0Ah]` THAC0 holds for the call's swings (5D052h is each swing's start; the first when `[BP-16h]` = `[BP-0Ch]`). In play: a spell dropped on a member's
  portrait on USE is cast on that member, a drop on the list's panel brings the aim pointer up; the USE screen keeps its LEVEL between openings.
- **`dosmem.py [PID]`** reads the memory of any DOSBox (no helper needed): both MCB chains, the program's far heap (load + 0FE7h in SL, **+ 135Bh** in WotR) and
  DOS memory after it.
- **The view, the party and the pace in the sequel** ([log](logs/2026-11-27-ravager-view-and-pace.md)): the view's place is DS:1408h/140Ah and whose turn
  DS:426Dh; a creature's feet on the map are its map record's +0Ah, +0Ch (DS:67BBh + 25h a creature): log the three every 50 ms to see whether the view follows
  a walker. A turn's start scrolls the view to that creature in steps of 32 (21341h): not drift. Steady pace's counters `pace_ran`, `pace_lost`, `pace_skipped`
  are in DSCLOG2's segment (INT F5h's vector's), offsets from `nasm -l`.
- **Walking speed and steady pace** ([log](logs/2026-11-29-ravager-steady-pace.md)): `ravframerate.py SECONDS` is framerate.py for the sequel (the leader's map
  units a second while walking, DSCLOG2's pace counters, the game's clock DS:145Eh); `RAV_CYCLES=20000 sh ravload.sh` gives the Loader's speed (GOG's is 15,000
  on the auto core), `RAV_SKIP=pace_pass,pace_draw` the control. From `ravager-after-ambush` walk the street up and down (130,20 and 130,170): 40,104 to 280,104
  walks into the houses (0 map units a second). The page flips a second (`flip_waits`) swing by half between runs of one build: compare walking speed, off and
  on in turn, each a fresh start.

### The rules in its code: attacks and thieves

- **Weapon specialization in the sequel** ([log](logs/2026-11-24-ravager-specialize.md)): the weapon attack routine (5CE80h, SL's 5883Ah) has SL's frame with
  its locals two lower: the attacks a round in halves `[BP-0Ah]` (stored at 5CEE8h from the sheet's +24h in melee, the type's +7 for a missile), the damage dice
  `[BP-10h]` (type +9), sides `[BP-12h]` (+8), bonus `[BP-14h]` (+0Ah; the item's plus +16h added unless an Enlarge-like effect 4 is on either side, then the
  strength bonus, 98h:42Bh, at 5CF6Dh); `[BP+0Ah]` the THAC0 the d20 is held against (less `[BP+0Ch]`), `[BP+10h]` the sheet, `[BP+12h]` the item, `[BP+14h]`
  the type, `[BP+16h]` above 1 a missile. After the store the game doubles the halves for a status 4, halves them for 1, a ninth for 7 (628h:5Ch), then (the
  round's parity + halves) / 2, and cuts a shot's attacks to the ammunition left (5D007h-5D046h: "Out of ammo"). The sequel gives every warrior 3 halves (sheet
  +24h) as SL does.
- **The lotulis', double spear's and trikal's traits** ([log](logs/2026-11-26-ravager-weapon-traits.md)). The attack's set-up (5C5E1h) takes `[BP+0Eh]`, its
  caller's distance to the target (the computer's at 5C0D7h, from the distance routine 1D40:35EFh), and passes it on as the hit routine's `[BP+16h]`: **above 1
  is a shot** (5C77Dh: the set-up's missile way, the type's range +6 held against it at 5C8A9h).
  - So a melee weapon of range 2 (the Double Spear 39 alone among the weapons; type 22's +6 is 2 too) swung from 2 squares takes the type's +7 halves (one a
    round), DEX to hit and no STR damage in the unmended game. The computer (5BDC2h) swings it from there, and the DAM lines (7B0B4h: "cmp byte es:[bx+6],1 /
    ja") show it as a missile weapon.
  - **The hit routine's frame**: `[BP+0Ch]` the target's AC (the set-up's `[BP-6]`, from the AC routine 5D520h: target, attacker, the behind flag `[BP+20h]`, a
    far routine called "push cs / call near" at 5C9A7h), `[BP+0Eh]` the attacker's creature, `[BP+18h]` its combatant, `[BP+1Eh]`/`[BP+20h]` the backstab and
    behind flags.
  - The swing loop's "cmp ax,[bp-0Ah]" (5D308h, after "inc [bp-16h]") is passed by every swing and once before the first (SL's AMMO_TURN site).
  - The game's friends go by the bit mask 71h of a creature's side, its foes by F80h (23838h); +14h is 1 Okay, 3 out cold.
- **An overlay routine called from DSCLOG2 by its address** (the INT's way back's CS, its IP + the distance) needs the INT's way back in a BP frame below it, as
  the stinkpots' far calls do, for the overlay manager to fix up.
- **The game keeps a combatant's hand weapons in a copy of its own**: moving the off-hand weapon to a pack slot in the sheet leaves its off-hand swing in place.
  For a test of one weapon alone, put the other in the pack from the inventory screen before the fight.
- **The hit routine's frame**: NS_SWING's BP is the hit routine's; the set-up's locals (the natural attacks' set `[BP-20h]`, which the dice log reads as the
  d20's parent) are at `[bp]`'s frame.
- **The shots a turn and the fight's clock** ([log](logs/2026-11-30-missile-shots.md)): the swing (the combat overlay's 2560h, file 5CE80h) takes the type's
  halves (+7; SL's +0Bh), doubles or halves them for the attacker's speed (628h:5Ch), then makes them (halves + 1 in an odd round) / 2, the round being the
  fight's clock (selector 2E8h, the load + 3C13h:035Bh, a dword, +60 at each round's start: overlay 0C90h) over 60. A weapon rated 1 (the darts, type 38; the
  net, 71; the throwing dagger, 99; an arrow's own type, 6) gave nothing in an even round, the turn spent: DSCLOG2's `MISSILE_FLOOR` makes every missile one a
  round. A read of the clock: `(load + 0x3C13) * 16 + 0x35B`, load = the game's DS less 47E0h.
- **Which missile weapons use ammunition** ([log](logs/2026-11-28-ravager-creation-age.md)): bit 3 of the type's first byte (the game's count at 5D3BAh); the
  sequel's sling and chatkcha have none.
- **Stealth in the sequel** ([log](logs/2026-11-24-ravager-stealth.md)): the attack's set-up (5C5E1h) keeps the attacker's creature in `[BP-0Eh]` (records 31h
  bytes, its THAC0 at +16h, taken into `[BP-1Eh]` at 5C6EEh each attack), the sheet in `[BP-12h]`, the weapon type in `[BP-4]`, the target-is-an-object byte
  `[BP-1Ah]`, from behind `[BP-19h]` and backstab `[BP-21h]` (both cleared once a call, 5C5FEh, while the loop back to 5C6DDh runs a round's attacks); melee is
  `[BP+0Eh]` 1 there and `[BP+16h]` 1 in the hit routine (5D1D6h). Map objects' x, y at DS:67C5h, 25h apart. Each RGNxx.GFF names itself in an `RNME` chunk
  (forest, Tyr, VA Headquarters, Pyramid, Yuan-ti Tunnels, El's Temple, Mines1-3, Jann, Mosaic, Volcano Level 1-3, Silt Giants, Cloud, Crypt, Cosmos, UnderTyr,
  Limbo). The sequel's effect numbers are not SL's (its 25 is Detect Invisible): map SL's tables by name (`ravlog.effect_names`). `ravdice.py` with
  `RAV_STEALTH_ROLL=1` hides every thief and ranger who can.
- **Thieves as in AD&D** ([log](logs/2026-11-25-ravager-thieves.md); the sites run on the game's bytes in `tests/test_ravthief.py` with `DSUN_WOTR`):
  - **The thief skill routine** is 8C647h (SL's 8023Bh), the same code with the sequel's frame: DEX in `[BP-2]` (SL's `[BP-0Ch]`), the skill a dword at
    `[BP+8]`, the thief level in SI (580h:61h, class 11h). The tables are at the game's segment 4A0h (file 49BB0h, load + 449Bh): the base at +skill, race R's
    row at 8 + 8R, the DEX limits A0h, A8h, B0h, the armour penalty B8h.
  - **DSCLOG2's site 52** (THIEF_SKILL, then "jc" +7Ah) does SL's PROBE_THIEF_SKILL there. SL's `thief_skill` bytes are at 8C716h ("mov ax,si / shl ax,2 / add
    dx,ax / mov si,dx", DX base + race), the game's DEX formula after them to 8C795h. BELT_SITE (8C7C5h) keeps the chance to 95.
  - **The attack's hit routine** (5CE80h, SL's 5883Ah) keeps the round's attacks so far in `[BP-16h]` (from the creature's byte at selector 308h, +184h; SL's
    `[BP-14h]`), the damage roll's bonus in `[BP-14h]`. The backstab multiply (SL's 58A80h) is 5D11Bh, the same 10 bytes, after the game's test (`[BP+1Eh]` and
    `[BP+20h]` bytes, the attacks at most 1, 5D0F8h-5D112h) and the multiplier routine 5DE0Ch (SL's 595C4h: x2 to x5 by thief level). Site 53 (STAB_TIMES) gives
    an Assassin one more.
  - **Enlarge** (628h:57h) runs before it at 5D0D2h, so ENL_SITE's enlarged dice are the ones multiplied. STAB_FIRST (from MISSILE_REAR) takes back a member's
    second backstab at the same game clock (the far pointer at DS:9C0Ch, SL's 9B72h: the timer set-up at 2CB40h writes it).
- **What `ravdice.py` should show for a thief**: a skill check as `"<name> tries to open locks: d100 = N, needs C or less"`, with the second line `open locks C
  = <AD&D's> thief level L + <race> + <DEX>` and no "equipment" part when nothing is worn in the hands, legs or quiver; the inventory's skills the same numbers
  before equipment; and a backstab as `"+M backstab (the dice D xT = D*T)"`, with the damage the dice x T plus STR once (DSCLOG2's `stabs` counts them).
- **The thieves' rules as played** ([log](logs/2026-11-25-ravager-thieves.md)): Seneca's inventory (USE, VIEW INVENTORY, her portrait at 25,69) is AD&D's
  average + the sequel's race row + Dark Sun's DEX (the control, `RAV_RULES_OFF=0x100`, the game's sum). A hidden backstab in the Draxans' ambush: "1d4 = [4] +1
  weapon +4 STR 18 +4 backstab (the dice 4 x2 = 8)", 13 HP off. A human thief 3 made an Assassin (`ravkits.py set 1 2 1 17`) has "+6 backstab (the dice 3 x3 =
  9)". With `RAV_STEALTH_ROLL=1` the computer hides Seneca every turn but shoots her sling at range: half the runs end without a backstab.
- **Sunstroke in the sequel's code** ([log](logs/2026-11-29-ravager-sequel-gaps.md)): the spell switch (656D0h, 81 cases at CS:28C1h of segment base 642E0h)
  sends spell 213 alone to 65B69h: a save (`[BP+10h]` set) added Heat Exhaustion (44) for -9999, a failure nothing there. The effects' start (82269h: creature
  `[BP+6]`, `[BP+8]`, the effect `[BP+0Ah]`; 19 cases at CS:0FB4h of base 81770h) gives Sunstroke's effect (101) Paralyzed (69) for -9999 at 82321h. The hold
  spells' failed save (66554h) adds Paralyzed for the spell's own time (`[BP+18h]`) and ends at 65703h. The burn is 101's, each of its owner's turns (81CE1h).
  The mod's `sunstroke_saved` sends the case's failure to 66554h and its save out; `sunstroke_held` skips 82321h's case. No other dispatch table holds effect 101.
- **The creatures' own scripts** ([log](logs/2026-11-28-ravager-engine-fixes-2.md)): the table (SL's 3972:08AAh, stuckwalk.py) is at the load + 3F49h:08A7h, 13h
  bytes an object (the walk order 15 stored at 1E194h). In Tyr's street objects 15 and 16 are pedestrians walking by script file 147.
- **The attack's speed** is 628h:5Ch (the stub at file 4C7A0h maps its entries: 5Ch to 85899h, 66h to 8599Eh, A7h to 83606h, 39h to 8527Bh): Paralyzed (69) 0,
  effect 66 5, effect 56 6, Slowed (91) or Impeded (50) 1, Hasted (42, 51) 4, Slowed (52) 1, else 2. The attack doubles for 4, halves for 1, and its "a ninth
  for 7" never comes.

### The rules in its code: levels, saves and slots

- **The level up and the XP table** ([log](logs/2026-11-25-ravager-level-cap.md)): the level up (9581Ch on: SI the member, DI the class's place; `[BP+6]`
  nonzero levels without the XP) holds the sheet's XP to the table's entry level + 3 (958AAh-95940h: "add ax,3" at 958BDh, the reads at 958E3h and 95931h). Then
  it reads entry level (9597Ah: the next level's XP) and at 959A5h holds the level below 15. It loops on the same place while a level comes (95A85h "dec di"), a
  human only on place 0 (9587Fh).
  - **The XP table is read only through 5C8:20** (6F640h: the resource DATA 3E8h loaded by 128:4ABh, the word at row x 40 + index x 2, let go by 1D0:92h each
    call). Nothing stays in memory, so DSCLOG2 keeps its own copy (RAV_XP_AT). Out of range it reads on into the next row (row 7, the thief's, past the
    resource).
  - **The class-to-row map** is 360h:9Dh (a word a class: 1-4 cleric 1, 5-8 druid 2, 9 fighter 3, 10 gladiator 4, 11 preserver 5, 12 psionicist 6, 13-16 ranger
    7, 17 thief 8).
  - **View Character's next XP** (6FB21h): its copy's classes are rows, the least next XP at `[BP-6]`, "push 1383h" "(" and "push 1386h" ")" around it (6FBDFh,
    6FC08h).
  - **Creation** (6C3A4h-6C4E7h) puts a class at 6th or 7th (XP the most of their needs), then one level more where the XP allows, which a new character's never
    does: 7th at most.
- **Hit dice** ([log](logs/2026-11-25-ravager-level-cap.md)): the class-to-group bytes 4D0h:10h + class (0 priest, 1 warrior, 2 wizard, 3 rogue: psionicist 12
  and thief 17), the groups 4D0h:0 four bytes each (die, levels rolled, fixed gain after, CON's most): (8,9,2), (10,9,3), (4,10,1), (6,9,2).
- **Saves** ([log](logs/2026-11-25-ravager-level-cap.md)): 954D2h, the per-group levels from 953A9h (`[BP-0Ah]` + group x 2), the table 4D0h:6Ch + group x 15 +
  save x 3 (1st level's, a rate in hundredths, AD&D's last row), save = first - min((level - 1) x rate / 100, last); a dwarf's or halfling's CON x 2 / 7 is
  added for the warrior group (it tests the group, CX, for 1 or 4: SL's the same).
- **Spell slots** ([log](logs/2026-11-25-ravager-level-cap.md)): 62A10h by a formula (DS:0670h + class: a nibble list of DS:0684h words: start level, odd/even,
  most), a ranger's 3 2 1 at 12th, 3 2 2 at 13th, 3 3 2 at 14th, AD&D's 2 2 1, 3 2 1, 3 2 2 (ADND_SLOTS now gives the Handbook's). `ravlevel.py` shows the
  party's levels, XP, saves and the helper's counts, and sets a member for a test.
- **Seen in play** ([log](logs/2026-11-25-ravager-level-cap.md)): without the fix the game's XP clamp reads past the table's end for a class at 17th or more and
  sets the XP to 0. The saves are the least of each group's (954D2h's loop). A fight's XP goes a third to each class of a triple class. Level-up messages come
  one a click of the box (160,100), and the dice log's "Message:" lines list them all. On View Character a click on a portrait at the Effects screen's spots
  (70,56) (117,56) (70,127) (117,127) shows that member.
- **Levels 21-30** ([log](logs/2026-11-25-ravager-level-cap.md)):
  - The game's XP table has 20 entries a class, and its reads past them run on into the next row.
  - THAC0 (creature +16h) is read signed (`cbw` at 5C6E9h, 7CFF7h, 844B6h), and View Character shows "THAC0: -9". The THAC0 routine (9534Ch) runs PRIEST_THAC0's
    site for every class group (CX 0-3), so a group's limit goes there.
  - Hit points take the group's fixed gain past its rolled levels (94FF2h).
  - The level up's message (959A5h on) pushes "th" (DS:2B7Eh) for every level past 3rd, and "%Fs gains a level" (DS:2B87h) when the long one passes 29
    characters (a preserver's "is 22nd level Preserver"). Its hold (3 levels on) raises a class four levels an award at most.
  - The wizard spells run to a 10th level (DS:0656h's starts: 111-114 Dome of Invulnerability, Magical Plague, Rift, Wall of Ash). CHOOSE A SPELL opens on level
    / 2, 9 at most (PICK_MOST). Without PICK_ANY the game's own counts from the class level: a 22nd-level preserver's window opened on "LEVEL 11", an empty
    page, and no pick closed it.
  - The psionicists' pop-up (688:61h; its picks 1, 2 at odd levels and at 4th, from 98:C1h's psionicist level, root code at 1D111h) lists known powers too: a
    pick adds 2 to the power's byte (bits 1-7 its number), so it never runs out.
- **The slots left are set only by a rest** ([log](logs/2026-12-17-ravager-dk-slots.md), its `-rest.sh`; USE's SPELLS LEFT lines are the dice log's, spell
  levels 1 to 10). At [the Roost](#tyr-and-the-harbingers-roost) Terrannus is dead (status 7), and a rest gives the dead no slots: make a living member the test
  caster. Attach the dice log only once the party stands by the ring, for attached first the talk's click missed and the route stuck. Attach it before the look:
  without it the rules are off and the slots the game's own.

### The spells in its code

- **The new wizard spells' numbers** ([log](logs/2026-11-26-ravager-new-spells.md)): DATA 0-319 are all the sequel's (wizard 0-114, priest 115-234, psionic
  235-268, MONS269-319); the known bitset's free bits 115-119 are priest records' numbers. So the mod's six are 320-325 (`dsloader/ravspells.py`: DATA 320-325,
  ICON 21320-21325, SPIN 321-326 in RESOURC2.GFF; the game's own ICON stop at 21268, SPIN at 269), known by the sheet's +3Fh/+3Dh bits (as SL's). The game never
  asks for them until DSCLOG2 does. The sequel's spell icons are PLNR or PLAN, and a few of its ICON and BMP chunks are SL's kind; `sequelicons.decode` reads
  all three.
- **Casting the new spells in the sequel** ([log](logs/2026-11-26-ravager-new-spells.md), part 2): the spell handler's switch at 656D0h (81 cases at CS:28C1h of
  the module from 642E0h; Strength 23 and Adrenalin Control F5h share 6623Bh, the effect in `[BP-12h]`, its 1d6 pushed at 6624Eh, the adder at 65AFBh); the
  abilities routine 8527Bh (`[BP-9]` 0 under Anti-Magic 4: no wizard or priest spell's effect), its effect switch at 85351h (9 cases at module 83400h + 2386h;
  STR `[BP-348h]`, DEX `-346h` ... CHA `-33Eh`; out at 8543Bh); a natural attack's dice 86A45h (DX the attack, far `[BP+0Eh]`/`[BP+12h]`/`[BP+16h]` count,
  sides, bonus); the effect records (31 bytes at the load + 3C870h) end with 112, and the creature's effect bits are 15 bytes (7FE93h: 0-119), so the mod's
  effects are 113-119.
- **The zeros after the table are not free** ([log](logs/2026-12-23-effect-names-room.md)): selector 320h's segment starts one byte into record 113 with the
  monsters' special powers left to use: 28 entries of 33 bytes (+0 the creature, FFFFh none; +2 fifteen words, a power's uses left each; +20h when it was filled
  in), how many are filled at DS:654h, cleared as each is taken (62159h), and at +39Ch the known spells. Before a patch puts data in zeros, find the selector or
  segment that starts there. DSCLOG2's `FX_SETUP` copies the effect table to its tail before the game runs and points selector 318h and the program's one own
  reader (1C5Fh:5A4h, the line under a portrait) at the copy.
- **The 8th and 9th-level spells, 328-336** ([log](logs/2026-12-06-ravager-high-spells.md)): the program takes a spell of 148h (328) or more for none (the cast
  at 80593h casts nothing, 96E93h gives no caster level, 754D6h no name): an area copy of Fireball numbered 331 did nothing until those compares were raised. An
  area entry (selector 3D0h, 18 bytes) acts as its +0 key spell: a new area spell needs an entry of its own (WW_SETUP's copies), else it casts the template. The
  fight test: `logs/files/2026-12-06-ravager-high-spells-run.sh TAG` (Ar'anda at preserver 18 with all nine, HP 250 for all, base AC -10, the Draxans 400 HP).
- **Learning the new spells in the sequel** ([log](logs/2026-11-26-ravager-new-spells.md), part 3): CHOOSE A SPELL's pick sets the bitset bit at 936B4h (`mov
  es,ax / or es:[bx+39Ch],dl`, ES 370h before, the spell `[370h:7 + SI]`, the member `[370h:0B44h]`); the page's list is words at 370h:7 (room for 20: 370h:2Fh
  is a dword of the game's). A spellbook's read (from the item box's spell icon, outside a fight) is 999A9h on: `[BP-4]` the power - 1, objects 7918h-79DFh and
  7AA8h-7B0Bh (31000-31199, 31400-31499) learn, any other (a one-use scroll, 313xx) goes to the cast at 9B7Dh; the bit test from 999F8h, YOU LEARN THE SPELL at
  99A5Ch (the book used up), YOU ALREADY KNOW THIS SPELL at 99A86h. An item's power is the spell + 1, compared with 140h at 77CF9h, 9A7D4h and 9A9C5h.
- **The sequel's first spells and powers** ([log](logs/2026-11-25-ravager-first-spells.md)), all read by `ravfirst.py`:
  - **The creation screen's DONE** (6E0B9h, 5C0:57h; SI the member) calls 6E6D8h, the powers (6E906h, 5C0:2Ah), a preserver's spells (6EA10h, 5C0:2Fh), 6ED7Dh,
    then 98:0Fh, all from DONE only (no START GAME path as in SL).
  - **The wizard spells known** are a bitset (selector 320h, the load + 3D62h: 39Ch + 15 a member, bit n spell n; SPELL_STARTS at DS:0656h: 1st level 0-11, 2nd
    12-24, 3rd 25-38, 4th 39-55).
  - **The powers** are a byte each (selector 370h, the load + 3E71h: 9CDh + 22h a member, bits 1-7 the number, 580:39h gives one as 2), the disciplines' bits
    A55h + the member.
  - **The pop-up**: the discipline shown DS:9D7Bh + the member, its picks left DS:43ECh (CHOOSE A SPELL's page level too), its list DS:9C20h (words, 0 the end).
  - **Selector 360h** holds the screen's snapshot (+0 the preserver level at an EDIT's opening, the spells given again only when it differs) and the powers'
    table (+6 three rows of 5, +15h the psionicist's 20).
  - **The level up's windows** take a member and run until closed: CHOOSE A SPELL 688:66h (93160h; one spell a call), the psionicists' pop-up 688:61h (93B62h;
    its count from the psionicist level, closed at none). Module 40's stub segment is DS - 30h, module 15's DS - 103h.
- **The overlay layout** (modules, stubs, entries) comes from Dark Sun Recompiled's `tools/build_image.py DSUN.EXE --out DIR` (its layout.json: a module's
  `record` x 8 is its selector).

### Its screens in the code

- **The sequel's screens: DAM lines, Effects, the Look box's close** ([log](logs/2026-11-25-ravager-screens.md)): the inventory's DAM line routine is SL's at
  7AF9Eh (its item DI, type SI, the creature far at `[BP-6]`, 0 in an item box): the melee branch reads the sheet's +24h at 7B19Eh, the missile branch the
  type's +7 at 7B124h, each then "mov ah,0" and the push for the line's routine (7B1D9h); the bonus, sides and count are pushed under it. View Character's line
  is at 6CA43h on (`[BP-6]` the attacks, `[BP-2]`/`[BP-4]` the dice, `[BP-0Ah]` the item, the bonus stored at 6CAC9h); it took Ester's left-hand weapon. The
  likeness search missed both (the sheet's and types' sizes differ): search for the sheet read (`26 8A 47 24`) instead.
- **The Effects screen** ([log](logs/2026-11-25-ravager-screens.md)): the cells' routine 8AC6Fh (ends 8AFA9h, `[BP-4]` the cells used), the handler 8AB13h (its
  redraw "call 140:60Dh" at 8AC62h, way out 8AC6Ah); USE, then EFFECTS (122,171), the portraits at (70,56), (117,56), (70,127), (117,127), the lower panel's
  lines from (150,108).
- **The dialogue window** ([log](logs/2026-11-25-ravager-screens.md)): its stub 476Ch (SL's 42CAh, entries 25h the input and 34h the wait), found by its
  callers' likeness (SL's 42CA:2Ah calls at 1BC2Ch/1BE74h, the sequel's 476C:2Ah at 1F063h/1F2D6h).
- **The inventory's full-length picture** ([log](logs/2026-11-27-ravager-inventory-portraits.md)): the same engine as Shattered Lands' with other numbers: the
  selected creature's figure is its +10h (SL's +18h), its picture preloaded from slot 15h (SL's 12h): "mov ax,[es:bx+10h] / add ax,15h" at 75DD0h (SL's 6D5A3h;
  two more such lines, 6B053h and 6DBC8h, are the creation screen's); the preloaded pictures' loader is 7B827h (SL's 73034h), its way out with the picture at
  7B89Eh. The sequel's own figures (BMP 20000-20013, 76 by 106) are drawn over a parchment the screen draws, so Shattered Lands' 48 by 95 ones sit on it as in
  Shattered Lands. `ravinvfig.py` sets a member's figure and classes for a look.
- **Its films** (FLI; [log](logs/2026-11-27-ravager-cutscene-mouse.md)) are played by 831D4h in mode 13h, chained. After each frame 1E8h:11h returns the Shift
  flags and `test ax,3` at 8335Ch decides the skip (at once if [631Bh] is set, else only after frame 240), so in the stock sequel only Shift held about a second
  skips the intro.
- **A spoken scene** (the narrated opening after START GAME, and any on the map) waits at 69BDDh, `lcall 230:51 / or al,al / jnz` (37B3h:51h, "the speech still
  plays"). 37B3h:3A5h stops the speech (segment 3611h with the load segment at 1A2h). Its picture is planar with the CRTC start 0. The game's timer runs at
  about 1 kHz while speech plays, and that loop hundreds of times a second: a site in it must not redraw on each pass.
- **The mouse in its code**: the reset's "or ax,ax / jnz" at 39F0Bh (SL's 356F5h), the ranges' "mov word [0A103h],0" at 2F110h (SL's 2A912h).
- **The message box** (560h:2Ah, through 466A:2Ah) is SL's but its wait was empty. The mod's MSG_SHOWN waits the options' time, ended by a click or key.
- **The creation screen's sheet** ([log](logs/2026-11-28-ravager-creation-age.md)): the sheet being made (DS:1429h) is the game's 42h bytes with the creature
  being made straight after it (DS:142Dh = sheet + 42h): write nothing past its +41h. DONE copies it into the party's 48h sheet. The boxes: hit points DS:1224h,
  PSP DS:122Ch (x1, y1, x2, y2). STORE (112,230), RECALL (172,230), DONE (271,217) in game coordinates.
- **The least each score may be at creation** is the overlay routine 6F12Dh (SL's 67399h; the creation sheet's classes at +1Bh, the game's table 360h:153h).
  After a click on a score DS:42D4h holds the least for it ([log](logs/2026-11-28-ravager-engine-fixes-2.md)).

### Items, shops and people

- **A creature's object** is its record's +6, negated (as OBJEX.GFF's kind-2 record has it: Notaku -58, the weaponer -153): how `shopstock.py` knows a seller in
  memory. A **Limbo seller** (the stalls: 323 and the like) is made afresh from OBJEX.GFF's copy when its talk starts, so it has the Loader's items even in a
  saved game; Notaku, who lives in Tyr, keeps the save's list and is topped up by the Loader.
- **In a shop a click on an item buys it** at once ("NOT ENOUGH MONEY" if it can't); the item goes on the pointer.
- **Item names 256 on** (the mod's, DSCLOG2's ITEM_NAMES) are written by the dice log as it attaches: without `ravdice.py` running a mod-named item shows
  another word ("METAL" for the Short Sword).
- **Objects 13000-13999 draw another picture** (a grey ring) whatever their BMP: the Loader's pictures sit at 14000-29999 (`ravitems.own_object`,
  `ravgear.OWN_ICONS` 19900).
- **Palette numbers 1-15** are set by the inventory and shop screens (PAL 1000's 2, a light blue, showed pure blue there): `ravitems.stable_colours` leaves them
  out.
- **Every item record from a map** (the far DS:19C1h, 17h each, as `ravshop.py` reads them): a scan for entities -14000 to -29999 lists the Loader's items
  loaded in the region (Tyr in a new game: Short Sword +1 and +2, Great Axe +1, the metal mace, dagger, pick and polearm).
- **The sequel's weapon specs** ([log](logs/2026-11-25-ravager-new-specs.md)): a spec for a test is made in the **Shattered Lands save** before the party
  transfer (`game.with_specs` on a copy's `SAVE 6` sheets, written back with `icons.with_chunks`), then `python -m dsloader.ravtransfer SAVE COPY SL_FOLDER
  DOS_FOLDER`. The roster's 48h sheets carry it (V3 at +42h..+44h).
  - **A weapon of a kind**: make the held item's type word (+0Ah of its 17h record) the sequel's type in memory (never saved), and put its left hand's item in
    the pack (+13h 14). The item keeps its name, so the dice log's "Obsidian Longsword (1d10)" is the Twohand Sword's type.
  - **The sequel's own types of SL's six kinds**: the Twohand Sword 101 and Crystal sword 35 (two-handed 1d10: the type's +0Bh 40h), Lotulis 61, Double Spear
    39, Trikal 100, Javelin 59, Darts 38 and 43 (the type's dice: count +9, sides +8).
- **A spec edit for a test** must write the packed SPEC_V2 form (the kinds base 17 in the low 17 bits of +42h..+44h): the Loader's age pass rewrites plain bytes
  there. The Effects screen's kit line needs RULE_HI_KITS (1) in DSCLOG2's rules_hi (header +270), which is 0 until the Loader or `ravdice.py` attaches.
- **People added to an area** (2026-12-22, [elven evenings](logs/2026-12-22-elven-evenings.md)): the creature table (DS:19C9h far, 31h bytes a row) has 42 rows,
  and Tyr's own people leave 8. Character sheets run out sooner (Tyr has 4 to spare): give people of one kind the same own word in the sheet (offset 14) and
  they share one. A hook set by a script (6Eh, 6Fh, 65h, 1Bh, 6Ah) needs an entry in chunk GPLI 1, or a save loses it: test it with a save and a load. A script
  called with 14h goes back with 19h. 31h ends the area's script too, before the 22h 37 that lights the screen: look at the picture on arrival, by day as well.
- **Reported bugs' checks** ([log](logs/2026-11-28-ravager-walkthrough-bugs.md)): `ravprobe.py` runs once a load (Reyhan's talk replaced; reload before the next
  probe); a psionicist's power bytes (selector 370h +9CDh, 22h a member) hold the power's number times 2 (`ravlevel.py powers`; `forget N` clears one); an XP
  award is split between the classes, so level one class by its own share. The active effects: the count a word at DS:2100h, 10 bytes each at (load +
  3E71h):24Dh (owner, caster, spell, the effect's id, ...); an entry added there with the owner's member number takes effect (Protected vs Fire, id 77, spell
  138). The damage routine's halving is at 85178h (SL's 7B56Fh). Item powers 140h-147h are the game's own effects (77CDBh's take-off, the box's icon at 9A7D4h
  and 9A9C5h; the powerstone's 146h tested at 99C56h as it is used): the mod's new spells' scrolls share 141h-146h, which DSCLOG2's NS_BOOK tells apart by the
  item's type (77, the scrolls' and spellbooks'). DSCLOG2's rules are 0 until the Loader or the dice log attaches.

### Rooms with changed furniture, and how to reach them

Each was visited for a picture of the mod that changed. Squares are (column, row). Jump with [startat.py](#jumps-scripts-and-probes).

- [Checking ground and small objects in area 68](logs/2026-12-20-wake-ground.md). Jump to (33,43) and check the raw draw list before stepping south. Read the
  final word of each eight-byte entry as signed for direct scenery references. Negative object numbers are skipped by the thing index filter in `ravkeys.py
  things`.
- **Mosaic museum** ([DOSBox playtest and captures](logs/2026-11-27-ravager-mosaic-museum.md)). Use `ravjump.py 0x3C 39 24` from the Roost fixture to reach the
  interactive rows. Row 13 lands across the wall. Look at the head of Horace or Ellith, dismiss the name, select the green hand and press 1 to remove the bust.
  Look picks the detached bust up. Click the empty stand to seat Horace, or open inventory with I and click a backpack slot to store Ellith. The sword breaks
  Khildril. Pick up the bookcase beside Fletch and set it elsewhere, then pick up the exposed book and click Biblid.
- **Completing the museum mirror** ([playtest](logs/2026-11-27-ravager-mosaic-mirror.md)). Square (40, 34) puts the party near the cloth, hand mirror and bag.
  Carry them in the backpack to the stands. Drop them on clear floor so Look can pick them up again, then click the appropriate bust with the item. Once the
  busts match, pick up each of the eight shards and click the wall mirror. After the eighth, walk north through the repaired glass to the Veiled Alliance.
- **Mines shelves and Yuan-ti storeroom.** In Mines 3, use the Bookcase at (35, 71) in sector 10 for the orbs or (93, 11) in sector 4 for the chemicals. In the
  northeast tunnel storeroom, flags 118 and 119 together open the eastern camera bound for a jump to (115, 6). [Room fixtures and stock
  controls](logs/2026-11-27-ravager-mine-and-tunnel-shelves.md)
- **Mines 3 kitchen and chests.** From (72, 91) in sector 2, inspect the small poison box and use each of the three larger crates. The chef’s key opens the
  chest at (48, 86). The armour chest is by the lava pool at (10, 7) in sector 12. [Stock and revised
  visits](logs/2026-11-27-ravager-mine-kitchen-and-chests.md)
- **Side-facing counters.** Four of the 12 placements of 3485/3486 have bit 80h set in their ETAB flags. Flip the drawing horizontally within its existing
  canvas when comparing to a native capture. The other eight use the stored orientation. [Placements, travel squares and silver seat
  joins](logs/2026-11-27-ravager-silver-furniture.md)
- **Forest fruit and sickbeds.** The broad Plant offers acorns and the narrow Plant offers grapes. To replay Cleave’s cure, use square (52, 10), pick up the
  filled Hero Flask from clear ground and click his occupied bed. The game awards 5,000 XP per party member. [Room fixtures, pose checks and camera
  bounds](logs/2026-11-27-ravager-forest-plants-and-sickbeds.md)
- **Village giant artwork.** From the Roost, jump to region 41h at (22, 57) for Velden or (91, 32) for Davin. Both show standing picture 2469 in place. At (15,
  7), dismiss Generoe’s greeting to see his three rocking poses. [Room cameras and comparison frames](logs/2026-11-28-ravager-silt-sea-giants.md)
- **Volcano Core terrain.** Region 3Fh contains 128 ordinary spires. The seven nearby rocks that can be attacked use separate objects and a shared handler. For
  a visit to the eastern crossing, jump from the Roost to (88, 24). [Camera positions and placement checks](logs/2026-11-28-ravager-volcano-core-spires.md)
- **Pyramid cabinet passage.** Jump to (118, 9) with the eastern camera bounds. Look at the cabinet, then choose the green hand. The first use opens it. Look
  and Use again nearby, then answer Yes to enter the Garden. [Camera positions, screenshots and placement checks](logs/2026-11-28-ravager-pyramid-furniture.md)
- **Cosmos gates and relics.** Use the Cosmic scepter on each gate in the western layout. For the Cup of Life, aim at the head of the statue at map (583, 422).
  For the Lyre of the Winds, approach from the west and aim at (509, 451). [Gate and ritual playtest](logs/2026-11-28-ravager-cosmos.md)
- **The last battle and the ending.** The Tarrasque is on side 9, so `ravfight.py fight` (side 7) passes it by. Stand at (92, 23) for the ruby's statue,
  (101, 23) for the hammer's, (102, 29) for the cup's and (92, 29) for the lyre's. Then put the walk arrow back: the look pointer pauses the game and
  the film waits. [From the gate to the credits](logs/2027-01-01-tarrasque-death.md)
- **Kovar and Jumah in the Crypt.** Jump to (15, 70) for the captive. Promise to free him in return for following your lead. The empty wall plates come from
  Limbo object 1017. At (109, 66), Jumah can see the key beside his table. Flag 29 is his cooperation state. [Rescue, key and sarcophagus
  checks](logs/2026-11-28-ravager-crypt-shackles.md)
- **Melantha in the Cloud.** Jump to region 42h at square (118, 88) with the flute. Look at Melantha and agree to give it to her. The seated figure and chair
  leave the room, and the standing giant appears beside the bed. [Cloud playtest](logs/2026-11-28-ravager-cloud-hut.md)
- **Tyr bedroom and Alliance wall-side fixtures.** Jump to Tyr (32, 6) and Look at the brown drawers to open their six-slot container. The red headboard meets
  the light wall trim. Both Alliance storerooms show the jar neck and sacks above the front wall. [DOSBox captures and placement
  measurements](logs/2026-11-28-ravager-wall-furniture.md)
- **Tyr drawers and Mosaic workbench.** Opening the Tyr drawers displays six container slots while the map keeps drawing the closed cabinet. Ikibod keeps
  working after all seven ingredients. His separate attack response vacates the bench. [Room and state captures](logs/2026-11-28-ravager-final-furniture.md)
- **Alliance travel tapestry.** At headquarters square (120, 5), apply the tapestry to the incomplete panel above the party. Apply the feather fan, then Look at
  the filled panel, choose the green hand and answer Yes. The party arrives in the Giants region at (45, 55). [Wall states and
  arrival](../reports/ravager-furniture/limbo-alliance-tapestry.png)
- **Jann empty loom.** Object 3249 starts mirrored in Limbo. GPL 58 replaces Utella at the centre of her square. GPL 74 also places the loom at (79, 43) in the
  other camp. Compare the right post and foot through the change. The Forest’s injured Snaggle also comes from Limbo when GPL 48 checks the expedition counter.
  [Playtest and whole maps](logs/2026-11-28-ravager-limbo.md)
- **Jann tapestry cart.** From square (100, 91), use the late-camp wagon setup in GPL 74. Look at the cart, choose the green hand, then pick up the fallen
  tapestry. [Placement checks and quest captures](logs/2026-11-28-ravager-jann-baskets-and-wagon.md)
- **Second mine rail equipment.** From square (121, 9), Look at the winch and choose the green hand to bring the platform into the shaft. Look again for the
  played-out cable. The next Use reverses it. At (23, 9), Look identifies the station whistle. [Mines 2 rooms and
  controls](logs/2026-11-28-ravager-mines2-rail-and-storage.md)
- **First mine sickroom.** Reach Sicky at square (123, 37). The floor west of column 122 is blocked on that row. Look at the patient from the open square to
  hear his plea. Four empty cots in the mine and two Under Tyr use the same picture. [Barrel join and
  sickrooms](logs/2026-11-28-ravager-mines1-and-under-tyr.md)
- **Forest dining rooms.** For the northern interiors use a throwaway Forest arrival fixture with GPL 48’s camera calls 33 and 38. The ordinary jump can land in
  a room while showing outdoor trees. The bench at (1383, 184) sits behind hanging cloth. [All room squares and camera
  bounds](logs/2026-11-27-ravager-forest-dining.md)
- **Volcano furniture rooms.** Set flag 478 for the eastern Volcano 1 rooms. Volcano 2 flag 442 selects the northern half; clear it for the southern half. The
  northern storeroom visits at (10, 42) and (94, 42) still need the northern flag. A stock / revised jump to Volcano 1 (50, 59) or Tyr (121, 86) shows the
  two-piece torn bed. [Region fixtures and shelf checks](logs/2026-11-27-ravager-volcano-furniture.md)
- **Mines 3 laboratory and forge.** Sector 4 square (102, 50) reaches the floor safe. The Inquisitor’s key opens it. Sector 12 square (29, 7) reaches the forge
  throne. Look at the skeleton and choose the hand on its Throne card. GPL 93 uses story flags 257 and 259 for the release, and 258 records taking the hammer.
  [Native states and test fixtures](logs/2026-11-27-ravager-mine-worktables-and-forge.md)
- **Mines 3 captive and polearm stands.** For the prisoner, revisit sector 4 at (120, 14), Look at the rack and choose the green hand. Answer Yes and dismiss
  the rescue and XP messages. A farewell leaves the empty rack. Sectors 6 and 9 show the two Mines polearm stands. For the Volcano 2 stand, set flag 442 before
  the jump to (16, 27) to select the northern camera bounds. [Room coordinates and stock comparisons](logs/2026-11-27-ravager-racks-and-polearms.md)
- **Mines 3 diners and Elderbrain.** Use sector 2 at (84, 73) for the meal and the serving callback on object 5075 for the slump. Use sector 11 at (14, 45) with
  the barrier down, then the sword on the tank for the destruction. Its intact and breaking pictures are RESOURCE.GFF 11008 and 11016. [Fixtures, captures and
  rewards](logs/2026-11-27-ravager-mines-diners-and-elderbrain.md); [the quick way there with the right palette, and the scene's pace](logs/2027-01-02-elderbrain-tank.md)
- **Pavis and the Mines 3 loot chest** ([playtest](logs/2026-11-27-ravager-basin-and-chests.md)). Temple square (109, 45) brings the party to the scribe.
  Dismiss Jestris’s greeting and use the sword on Pavis to see him leave his paper at the desk. For the Mines chest, the first-visit script sends the party to
  the entrance. A revisit to sector 11 at (35, 47) reaches its chamber. If a direct-room fixture leaves the party white, restore the display with the region’s
  calls 36 (0, 0) and 37 (0, 1) after setting bounds and sector. Look at the chest and choose the green hand on its item card. A second use reports that it has
  been cleaned out.
- **Tantris’s throne and Ikibod’s workbench** ([DOSBox playtest](logs/2026-11-27-ravager-throne-and-workshop.md)). The Roost travel fixture to temple square
  (64, 13) frames all six braziers. Look at Tantris on the throne and advance his warning to see the seat after he leaves. Region script GPL 256 exchanges
  object 562 for the empty throne, 3530, stored in Limbo. In Mosaic, square (18, 37) triggers Ikibod’s greeting. End the conversation to see his counter and its
  bottles unobstructed.
- **Auditing furniture coverage.** Start with every ETAB object and resolve its OJFF picture before filtering by artwork. Adjacent pieces can have unrelated
  picture IDs. Compare both stock and installed masks in map coordinates, then look in the room for a broken join. Stock-identical pictures under different IDs
  can receive different treatments. [Audit, reproduction command and example rooms](../reports/ravager-furniture/coverage-audit/README.md)
- **Checking the two-piece red bed** ([join playtest](logs/2026-11-27-ravager-furniture-joins.md)). In a private Roost travel fixture, Alliance square (6, 26),
  Tyr (27, 5) and Mines 1 (122, 83) show the beds. The second Alliance layout requires the destroyed-headquarters story state. For that throwaway visit, set bit
  2000h of script variable 87h:55h just before travelling to (70, 26). Region script MAS 51 reads that bit to select the eastern camera bounds. Launch fresh for
  each fixture if the game reuses the previous talk script. Confirm the scenery against the region map. Never save the fixture state.
- **Checking market canopies.** A floor-anchored squash opens a gap when a lower picture starts directly below a fixed canopy. In Tyr, compare the last canopy
  row with the first row of the paired counter at the stock map anchors. At the blue stall also compare the feet of all three posts. At the cloth stall the
  ivory canopy meets the red front across ten pixels. A separate thin slice of a barrel can end above the main picture’s floor. Pad that slice to the same floor
  before comparing the two outlines. [Coordinates and room captures](logs/2026-11-28-ravager-market-join-repairs.md)

## The guide's recipes in the sequel

The sequel's side of the [playtest guide's recipes](PLAYTESTING.md#recipes), moved here from it (2026-12-07), by the guide's section. Its inventory, items and
shops: [RESEARCH-RAVAGER-RECORDS.md](RESEARCH-RAVAGER-RECORDS.md#its-inventory-items-and-shops); its screen grabs, outfits and creation pictures:
[RESEARCH-RAVAGER-SCREENS.md](RESEARCH-RAVAGER-SCREENS.md#its-grabs-outfits-and-creation-pictures).

### Its loading and walking

(Shattered Lands' side, in the guide: [Loading and saving](PLAYTESTING.md#loading-and-saving), [A game in DOSBox-X](PLAYTESTING.md#a-game-in-dosbox-x) and
[Walking, the view and doors](PLAYTESTING.md#walking-the-view-and-doors).)

- **The crossing from Shattered Lands**: a small layout in `areas/wotr/` with answers on `has brought` and `past`, Wake started, then `startat.py --rav` to it;
  Wake's own people don't speak of the story. Keep the layout while a save stands on it, or its load ends in DOS. A letter's USE button moves with its pack
  cell: (288,21) for the first row, (288,33) for the second; pages turn at (311,26) ([log](logs/2026-12-24-playthrough-wake.md)).
- **Pointer pictures left on the map**: run the test once with the fix taken out, or a zero means nothing. In Shattered Lands no way to raise the fault with the
  dust alone was found.
- **The elves' fire in Shadow Square** ([log](logs/2026-12-29-book-light-reach.md)): it is put there as the party comes to Tyr by night. From a save in Tyr set
  the clock (`clockset.py --sequel 57600`), go out with `startat.py --rav 0x3C 39 24` and back with `startat.py --rav 0x32 33 53`.
- **`startat.py --rav` wants a region with its 0x** (`0x42`): a plain 42 is read as 2Ah and the game quits to DOS ([log](logs/2026-12-24-playthrough-wake.md)).
- **A second game beside the shared one, in the sequel** ([log](logs/2026-11-25-ravager-level-cap.md)): the copied kit's `ravstart.sh` with `dosbox` changed to
  the renamed copy and its Xvfb line off, `env.sh` and `paths.py` on the copy's display; ravstart's tools read `$WORK/rav.pid`, so a `PLAYTEST_WORK` of its own
  keeps them on the copy's game.
- **The leader on screen**: in `ravager-roost` the leader is party object 2 and object 1 is an empty slot that is never drawn: tools taking the first object on
  screen as the leader (ravgo.py) read the wrong one.
- **After a load the party stands spread**, and ravgo.py then reads a member who is not the leader and says "stuck" (2026-12-14, `ravager-after-ambush`): press
  6 (the party gathers on the leader) before a route.
- **The copies as the Loader's switches make them** ([log](logs/2026-12-14-new-spells-mid-game.md)): the kit makes the sequel's copies with every switch on,
  whatever `settings.json` says. `RAV_SETTINGS=1` (with `RAV_LOADER=1`, which `ravload.sh` sets) gives `ravager.prepare` the Loader's saved settings, as the
  Loader's own start does, and prints the parts they leave out ("new_spells, priest6_spheres, ww_draw, ww_gate" with New spells unticked): the way to test a
  switch that changes the copies. Set the switch in `obsidian-edition/settings.json` first (with `"autosave": false` and `"quick_save": false`), and use a copy
  of the game's folder (`cp -a $WORK/rav $WORK/ravNS`, the folder as `ravload.sh`'s second argument) so the shared one's roster and saves stay as they were.
- **A quick DOSBox-X check without a 2025 build** (no memory file, so no dice log or live.py tools): Ubuntu's `apt-get install dosbox-x` (2024.03.01) and a
  `dosbox` wrapper first in `PATH` that `exec`s it with the conf and `-set "sdl NAME=VALUE"` lines (`-nomenu -fastlaunch`): `ravload.sh` then loads a sequel
  save in DOSBox-X as it does in 0.74 (its pid kept, so `rav.pid` is right).

### Its builds and tests

(Shattered Lands' side, in the guide: [Builds, the Loader and the tests](PLAYTESTING.md#builds-the-loader-and-the-tests).)

- **The old dice log beside the new one, a control on the same game** ([log](logs/2026-11-25-ravager-save-mods.md)): `git worktree add --detach BASE HEAD~1`,
  the Loader's `dos/` copies put in BASE's (`cp -n`), and BASE's `ravdice.py` attached with BASE's Loader on PYTHONPATH: the same rolls in both logs, the lines
  old and new. Both make the Python side's own rolls (hiding), so those differ. Why an attack line didn't break down: `RAV_FRAMES=1` prints the attack set-up's
  locals after it.
- **Comparing two builds' screens in the sequel** ([log](logs/2026-11-28-memory-pass-play.md)): as in Shattered Lands (the old helper, `DSCLOG2.EXE`, copied
  into `dos/` for one load, `compare -metric AE` on each pair of grabs); the sequel's Effects screen has nothing moving (AE 0). ravtail.py's tail_paras against
  "built" tells which sequel helper is running.
- **The Loader's own start of Wake of the Ravager with GOG's DOSBox** (`play --ravager`, `launch --ravager` with the GOG engine): it runs the sequel folder's
  `DOSBOX/DOSBox.exe`, a Windows program. On a **copy** of `$WORK/rav`, replace it with a bash shim that drops `-noconsole` and execs `/usr/bin/dosbox "$@"`,
  and copy `__support/save/*` into the folder first (as `ravstart.sh` does; without them the game stops at once with `DARKSAVE.GFF to DARKRUN.GFF failed`).
  `play.log` in `obsidian-edition/` says when the dice log attaches ([the run](logs/2026-11-27-ravager-ingame-rolls.md)).
- **Hearing the quiet tunes** ([log](logs/2026-12-27-wards-wake-faults.md)): Tyr's street, where a save loads, has a tune of 106 seconds, so one can be waited
  for. DS:08BCh is the kind asked for (1 arriving, 2 walking, 3 a fight), DS:08BEh the kind last played, DS:08BAh set while a pause runs, DS:43F8h the pause's
  count.

### Its controls

(Shattered Lands' side, in the guide: [Controls](PLAYTESTING.md#controls).)

- **To talk twice to someone** ([the relic tests](logs/2026-12-18-cut-content.md)): check the pointer after the first goodbye. If DS:1440h is 2, Look is already
  selected: click the figure, then the mouth. Two more right clicks can select Attack (4). For El's second opening, check that number 18 is set after entering
  the tunnels.
- **A talk begins** with the eye: a click on a person opens their card, and the lips on it start the talk. Wait two seconds between the clicks.
- **Any letter, with no walk to it**: with the game off, make the start of the script of someone near call the letter's in the built `dos/GPLDAT2.GFF` (made new
  at every start), load and talk to them: script 132's start calling script 26 at 24 shows Bakula's letter before Arslan speaks
  ([log](logs/2026-12-27-journal-playtest-faults.md)).
- **Alt, for "show what can be used"**: the sequel's names need the dice log: `ravload.sh` alone attaches none, so Alt shows nothing until `ravdice.py SECONDS`
  runs (its view is read-only but for the buffers the Loader writes, the label slots among them). To compare a label between two builds, crop to its box: the
  braziers, fires and banners animate, so whole grabs differ by a hundred pixels or so ([log](logs/2026-11-28-helper-room-play.md)).
- **The CD's music**: `RAV_CD_MUSIC=1 RAV_SOUND=1 sh ravload.sh SAVE`. The track playing is the word at 0C3Bh in the segment 96Fh below DS (the CD's number, one
  more than `DJ.DAT`'s; FFFFh is none, also when the CD isn't mounted). With the party at a quarter of its health (`ravager-roost`) the game plays its own track
  4 on every map: heal it before a music check ([log](logs/2026-12-23-map-lights-music-sky.md)).
- **Message boxes** ([log](logs/2026-11-27-ravager-sl-interface.md)): the sequel's grey box flashes as briefly as Shattered Lands'. With the Loader it waits 52
  ms more, plus the options' MESSAGE DELAY past its lowest. A click anywhere or a key closes it at once and is used up by it. Its films and its narrated opening
  show the arrow and skip on a click.
- **The combat log panel**: in the sequel, `L` shows the panel out of a fight.
- **A party brought over, as a player does it** ([the first evening](logs/2026-12-27-first-evening.md)):
  1. `python3 -m dsloader transfer` in `obsidian-edition/` opens the file window. It needs a Python with tkinter, and a display of its own while a game runs on
     another.
  2. A question comes, then after about 14 seconds the list of what came over.
  3. In the sequel: CREATE CHARACTERS, a right click on an empty place, ADD. In the wide view (1920x1080) the names stand at y 268, 324, 378 and 432, and the
     ADD button is at (490, 858).
  4. After U wait 1.5 seconds before a click in the USE window. LEVEL is at (1143, 900).
- **Using an item on a thing in the sequel** (Fayina's key on the storeroom door): drop the item beside the thing, a look click on it (it goes on the pointer,
  mode 3), then a click on the thing. Carried there from the pack it does nothing (THE DOOR WON'T OPEN). The scripts say which item works on what: MAS `op 112
  (-item, -object, address, GPL)`; a talk's person is `op 110 (address, GPL, -object)`, a look's use `op 109 (address, GPL, -object)`. Find a person by her
  lines (`gpl.load_scripts`, `gpl.strings`), then her object among the things (DS:67BBh, 25h bytes each, the object at +1Bh, top-left +3/+5, feet +0Ah/+0Ch).
- **Taking a container's items**: a click on each cell, then on the leader's figure on the map (the things' +3/+5 minus the view DS:1408h); T did not take them.
  The window stays open when emptied; Escape closes it.

### Its creation screen

(Shattered Lands' side, in the guide: [The creation screen](PLAYTESTING.md#the-creation-screen).)

- **With the Loader's rules** ([log](logs/2026-12-16-steady-starting-ages.md)): `ravstart.sh` alone leaves DSCLOG2's rules at 0, so there are no kits. Attach
  the dice log (`ravdice.py`) for the kits' panel and pages and for the AGE line under THAC0, as a player has them. A screen opened before the attach shows no
  AGE until the next roll. In Shattered Lands `start.sh`'s dice log does the same.
- **After a change near EDIT**, check that EDIT and then a click on the portrait quits neither game ([the fault and its
  steps](HISTORY.md#from-the-guide-the-creation-screen)).
- **Classes and combinations by race in Wake of the Ravager** ([log](logs/2026-11-29-ravager-multiclass.md)): `ravmulticlass.py [RACE...]` on the open creation
  screen steps the portrait (40,60) to each race (the sheet's +12h), clicks every class, pair and triple on and off (x 255, y 13 to 69) and compares what took
  with Shattered Lands' table in its program (3E300h, 3E310h); about 25 minutes for the seven races. Every race matched (2026-11-29).
- **A kit** ([log](logs/2026-11-25-ravager-kit-choice.md)), with `ravclick.py`, whose coordinates are the 320x200 game's:
  - **To the class list**: from the main menu CREATE CHARACTERS (160,92). The roster's slots are 2 by 2 (portraits at 70,56, 120,56 and 70,112). A right click
    on an empty one brings NEW / ADD / CANCEL, with NEW just under the click: slot 1 110,57, slot 2 160,57, slot 3 140,117, slot 4 162,117.
  - **The class and the kit**: the class list is at x 255 from the fighter's y 29, in the order and spacing of Shattered Lands'. Click one class off before
    taking another. KITS is at (234,138), NO KIT at y 106 and the kit rows at 114, 122 and 130 (x 250), VIEW PSIONICS (260,138) goes back, DONE is (271,182).
  - **`ravkits.py page`** reads the sheet being made (race, classes, kit byte, hit points with their least and most, PSP) and which window is up: 3022, 3023,
    3026 and on are the kit page's, 19504 and 19505 the game's own, which has no KITS button. The game's own shows at NEW when the dice log was attached after
    NEW: click the class off and on again ([log](logs/2026-11-28-ravager-hand-checks.md)).
  - **A Battle Mage's or an Arcanist's** hit points are rolled again as the kit is chosen
    ([log](logs/2026-11-26-ravager-kit-psp-hd.md), step 3).
  - **A new character is 7th level**: a preserver with CON 18 has 21 to 42 hit points.
  - **A member's menu** (a right click on the roster portrait) has EDIT at (110,57) for slot 1 and DROP 10 below it: a click a little low drops the member.
    CANCEL is at (110,82).
  - **The sphere list** has AIR at (240,106) and FIRE at (240,122).
- **STORE and RECALL** ([log](logs/2026-11-25-ravager-store-gear.md)) are at (114,192) and (175,192), under the hit points and PSP, and the die at (145,92).
  `ravstore.py roll` prints the roll on screen and DSCLOG2's counts, `ravstore.py gear` the starting gear's flags (GEAR_DONE holds DONE for the Loader, so the
  dice log must run).
- **DUAL** ([log](logs/2026-11-25-ravager-kit-choice.md)): the roster's inventory (75,171), then a right click on the member's portrait (30,69 / 30,114 and so
  on) gives EDIT, DROP and DUAL, DUAL on the menu's third row (70,98 for the top member, 100,147 for the third). In the DUAL window the classes are at x 181 to
  200 from y 105 (preserver 105, thief 132). A human's kit menu then comes up, its first row at (145,104).
- **The Effects button** is at (121,171) in View Character and (242,185) on the inventory bar. Escape on Effects goes all the way back to the main menu.
- **A kit's THAC0** ([log](logs/2026-11-27-ravager-scholar.md)): the sequel writes a member's THAC0 (+16h of its creature) only when the character is made and
  at a level up, never when gear is readied. So make a new member to see a change, or level one in a fight: set it one XP short with `ravlevel.py set`, then win
  a fight with Computer Control.
  - `ravkits.py show` lists DSCLOG2's counters (`scholar_thac0s` among them). A kit's extra spell window counts when it closes, not while it is up.
  - **The creation screen's THAC0 line** is drawn again at a roll (the die, 145,92) and at a click at (40,162), the second without the game working the THAC0
    out again ([log](logs/2026-11-27-ravager-dam-lines.md)).
- **A kit or rule test in the sequel needs the dice log running** (`ravdice.py`): `ravload.sh` alone leaves DSCLOG2's rules words 0 (`ravkits.py count`'s first
  line). Its age pass puts a test-edited weapon spec (+42h) back within a second or two: once the rules are set (they stay), stop it before such an edit
  (2026-11-29).
- **The sequel's dice log writes only where a feature names the bytes** (`guest.writable`, `_writable`): a write anywhere else is dropped without a word, so a
  ported feature that writes memory (the tracker's XP bonus: logs/2026-11-27-ravager-xp-lines.md) must name its ranges. An XP edit by hand counts as an award
  (and gets the bonus): make it before the dice log attaches.
- **First spells and powers** ([log](logs/2026-11-25-ravager-first-spells.md)), for a new preserver. `ravfirst.py M` reads what came of it. Each window's EXIT
  asks again, at (112,92).
  1. DONE opens CHOOSE A SPELL once a spell ([its look](logs/2026-11-29-one-pick-window.md)): the icons are six a row from about (104,73), 19 by 17 apart, LEVEL
     is at (107,147), EXIT at (205,147).
  2. PICK A PSIONIC POWER follows: the icons from (121,62), 19 apart, the discipline button (115,140), EXIT (202,140).
- **`shot.sh` finds no capture of the sequel's DOSBox**, whose capture folder isn't the game's. Grab its window instead, scaled to 320x200: `import -window
  $(xdotool search --pid $(cat $PLAYTEST_WORK/rav.pid) | tail -1)`.
- **Weapon specialisations at creation** ([log](logs/2026-11-26-ravager-spec-pick.md)): a fighter, gladiator or ranger gets the weapon window after the powers,
  a thief straight after DONE. It needs the Loader or the dice log attached: with DSCLOG2's rules word at 0 (as after `ravcreation.sh`'s start) no window comes.
  - **The window** has four rows of six, the slots 34 apart: the long sword (75,32), club (109,32), two-handed sword (211,100), lotulis (245,100), double spear
    (75,134). EXIT is (228,176), then EXIT (112,92) for the defaults.
  - **A slot's line without picking it**: the pointer on a slot names it under them (`ravclick.py X Y none`; in Shattered Lands kitdrive's relative moves
    without the press). A Swashbuckler's reads WEAPON OF CHOICE ([log](logs/2026-11-29-weapon-of-choice.md)).
  - **`ravspecs.py`** reads the specialisations and the pick's counters. EDIT (right click on a "New" member's portrait, 170,117) asks only for picks still due.
- **The party is empty in CREATE CHARACTERS after a restart**: right click, ADD (the menu's second line), the roster's rows from (100,45), 11 apart, ADD
  (253,46).

### Its fights

(Shattered Lands' side, in the guide: [Fights](PLAYTESTING.md#fights).)

- **The fight log panel takes Tab and Return** ([log](logs/2026-12-20-body-weaponry.md)): with the log panel open, press L to hide it before a Tab + Return
  attack.
- **A man-sized foe made large for a size test** (2026-12-20): `ravkeys.py effect C 32` gives the foes Enlarged, which the creature size rule counts as large
  (the Draxans are man-sized in its tables).
- **A Tab + Return loop** ([log](logs/2026-11-25-ravager-blast-log.md)) must press Q and then E to end a member's turn: Q alone leaves END MOVE up. `ravfight.py
  tabfight` is that loop, and it reaches foes inside a building. `ravfight.py fight` doesn't: its walk stops at the door. Where `ravfight.py attack` beside a
  foe ends in NO PATH FROM HERE, Tab then Return attacks it.
- **Kalaobuta between the table and the west wall** ([log](logs/2026-11-30-ravager-kalaobuta-fixed-play.md)): only a member already beside her reaches her.
  Thy'rokh and Gerakis answer NO PATH FROM HERE to every click.
  - Never end the blocked members' turns in a loop: the party is defeated so. Walk them round, or let Computer Control fight.
  - `ravfight.py tabfight` and `attack` find no foes there, for she isn't on FOE_SIDE (House Gazit's psurlons are on side 8). Click her with `ravclick.py`: an
    `xdotool click` into the window did nothing in that fight, the END menu included.
- **A fight that dies only with the dice log attached** ([log](logs/2026-11-29-ravager-dicelog-crash.md)): play it twice the same way, once with the dice log
  and once without. `ravfight.py fight` drives the party's turns the same each time.
  1. Watch the game's data segment's Borland signature (DS:4), the BIOS clock (0:46Ch) and DOSBox's pid every 2 s. Which of them goes first tells the kind of
     fault and when: the signature moved, the clock stopped, or the program gone.
  2. Leave the dice log's steps out (`ravdice.py`'s `RavDiceLog.PASS`) until the fault goes. In that log it was the labels, the helper's timer work.
- **Quest scripts** ([House Gazit's second half](logs/2026-12-30-house-gazit-second-half.md)):
  - A script's flags of its own (0Eh, 8Eh) hold one bit: 2 reads as 1.
  - "This person" (802Ch) changes in the middle of a talk, so test a mark kept in a person's record only near the talk's start. A saved flag is safe.
  - A screen black for over ten seconds after a move may be a script moving many things (5Eh takes DOSBox about 0.2 seconds each while faded out), not a hang:
    wait 20 seconds.
  - Before calling something part of the floor, look for it in the region's `ETAB`: "Mosaic pbpsur" was an object.
  - `startat.py --run HEX` sets a quest's step.
- **In the 640x480 window** USE's spell icons are at the game's y 58 and the portraits at 47/98 by 53/112 ([the sum](#its-controls-and-screens): x / 2, y /
  2.4).
- **A killed creature leaves the combatants' table at once**: a watcher of that table misses its last hit points.
- **Scrolling in the foes' turns** ([the view](logs/2026-12-17-enemy-turn-view.md), [the free look](logs/2026-12-17-free-look.md)): the game alone scrolls
  (DS:1408h) on party turns only, and each foe's turn puts the view back on the foe (21341h). The mod's free look (DSCLOG2's `FL_LOOK`, site 179) moves it in
  foes' turns too.
  - **Its variables** are in the helper's segment: INT F5h's vector's segment times 16, plus the label's offset from
    `tests/test_dsclog_room.build_map('dsclog2.asm')[0]['image']`.
  - **The Tyr ambush with G on every party turn** is lost in about a minute. Start again with `ravstart.sh`, 3, Return four times and `ravclick.py 160 45`.
- **`ravclick.py` can't move the pointer until the window has the mouse**: after `ravstart.sh`'s talk and its Return presses the pointer reads (158, 99)
  whatever was asked. One `xdotool mousemove --window W 320 240 click 1` takes it. Do it in a foe's turn, where the click does nothing else. A window that
  opened away from 0,0 (192,184 on a 1024x768 screen) does the same: `xdotool windowmove` it to 0,0 and click once inside
  ([log](logs/2026-12-15-dwarf-halfling-saves.md)).
- **R, F10 and Alt** ([log](logs/2026-11-25-ravager-fight-keys.md)):
  - **F10**: after a member's last step the sequel opens **END <name>'s MOVE** (GUARD, WAIT, END TURN), and F10 does nothing while it is up. Press Escape first
    (the menu is a screen up, so it's safe), then F10.
  - **`ravkeys.py`** shows the squares, F10's counts (moves taken back, refused), the points, the flags (bit 0 clear: no walk) and the turn's start.
  - **To pin a member**, `ravkeys.py effect OWNER 66` (Cannot Move) or `69` (Paralyzed), and `del` to take it off. Never save after.
  - **The crosses** on Tyr's grey street are dark: no light for stone. **Alt's rings** come only out of a fight, and in one RING_TAB stays empty.
  - **To end the ambush quickly**, put the four on [Computer Control](#fights-and-shots): with 250 hit points each they win it in a few minutes.
- **A quick fight for a Guard or walk-out test** ([log](logs/2026-12-09-guard-strikes.md)): the Tyr ambush (`ravstart.sh` with RAV_LOADER=1, the talk's 3 +
  Return four times, `ravclick.py 160 45`), `ravdice.py` attached, G on each party turn (the dice log's "X's turn"): the Draxans step up at once.
  `ravager-aurumvorax`'s door steps missed once (the view at load not the README's, and the look pointer then paused the game).
- **A thrown weapon's power in the sequel** ([log](logs/2026-11-29-ravager-net.md)): the item made in memory before the fight, in the bow's place (slot 2), the
  hand weapon put in the pack; aim the sword pointer at a foe in reach but not beside the thrower (beside, it is barred), and read the power's saving throw in
  the dice log. Two Escapes in a row bring the game menu: one closes the inventory, the second opens it. Never save after.
- **A Computer Control archer in Wake of the Ravager shoots only when the bow outclasses its melee** ([log](logs/2026-11-26-ravager-poison-arrows.md)): with a
  short sword in hand, or with it put in the pack in memory (its readied list is the fight's start's), it closes in and strikes; with its bow +15 (`ravitems.py
  N --bow15`, a test edit, never saved) it shoots every turn. `--fine` names its bows the Fine Bow.

### A druid's beast in the sequel

(Shattered Lands' side, in the guide: [A druid in a beast's shape](PLAYTESTING-FIGHTS.md#a-druid-in-a-beasts-shape). Played in [2026-12-26's
log](logs/2026-12-26-shapeshift-wake-plays.md).)

- **The button** is at 175,146 for a druid with Turn Undead too, else at 156,146, as in Shattered Lands.
- **Is it the same druid after the change back?** Keep four records before the change and compare: the creature (49 bytes at far DS:19C9h), the sheet (72 bytes
  at far DS:19C5h), the map thing (37 bytes at DS:67BBh) and the carried items (23 bytes each at far DS:19C1h). Hit points, the place, the turn's bytes and the
  lists' item numbers may differ. Restarting the game leaves the numbers in another order.
- **A foe that casts any harmful power on a hit** (gear, poison, holds): in the item table put charges in its held weapon's +0Eh and the power's number + 1 in
  +10h (slot +13h is 2, 3 or 0Ah for a hand). Lower the druid's AC (creature +12h) and the foe's THAC0 (+16h), and hold the party's hit points up. A weapon's
  plus is its +16h. Spells that help don't land this way: cast those from USE.
- **A fight anywhere**: put creatures by the leader with `startat.py --rav AREA COL ROW --run HEX`. One script holds 32 bytes, about two creatures with their
  sides, so a bigger fight takes several. The triggers it leaves round the leader can start a fight again later: a second fight right after the first is
  startat.py's, not the game's.
- **The change's animation** is timed by the map thing: picture 8610 to 8689 at +19h, the step at +18h (1 to 12 there, 13 to 24 back), whose turn at DS:426Dh.
  Film it at the Loader's own speed (`RAV_CYCLES=35000`; the kit starts at 15000): with a label drawn on the map each step takes longer.
- **Try a change after a walk too**, in the same turn: a walk's order (the word at load + 3F49h:08A7h, 13h a thing, 0Fh) stays up for the rest of the turn and
  stops a script the figure is given on that square, and its walk's last step is still in the map thing (+18h). `(load + 3F49h):08A3h` is where it walks to.
- **Foes are not held as in Shattered Lands**: Paralyzed is effect 69 here (34 there; 34 here is Extra Hit Points), but a record of it written into the list by
  hand did not hold four thugs, nor did a movement of 0 in their creatures: they still struck, and one walked up. To film a figure in the open, walk it five or
  six squares off first; it stood alone for about two rounds. Film the smallest beast in a fight of its own.
- **A new picture is not a new frame**: after a figure's picture and script are written, the game runs the script 0.4 to 2.4 seconds later in a fight, and draws
  the old frame number and place till then. Read +3 to +8 (place, foot point) and +12h to +14h (frame, size) of the map thing for 3 seconds.
- **A script step's own foot point counts only with the step's flag 40h** (`idle.FOOT`), as in Shattered Lands: without it the figure stands on the middle of
  its picture's last row, whatever the step's two bytes say.
- **Tyr's market fills the table of pictures**: 272 of its 300 places are taken as the thieves' fight begins (`sprites.PICTURES_MOST`), so whatever loads a new
  picture is best tried there. The count is the word at `shapeshift.WAKE.loaded`.
- **LOAD with an empty first slot**: save in slot 2 in the game, take SAVE01.SAV out of the folder, and start with `ravstart.sh` (`RAV_LOADER=1 RAV_MENU=1`),
  not `ravload.sh`, which puts a slot 1 back. Then a click on row 2, Down and Up from it, and an empty page (PAGE 2), each with a look at LOAD.
- **Walk first, then change, in one turn**: the arrow keys walk whose turn it is, 16 pixels a press. The thing's feet (+0Ah and +0Ch, words) less its foot point
  (+7 a byte, +8 a word) are its place (+3, +5): that must hold before a change, as a beast, after it and after the next step. Two traps: a step into a foe's
  square is an attack, which ends the turn after a few, so look where everyone stands first; and a key pressed while a blow is shown (an attack of opportunity
  at the walk) is lost, so wait three seconds before `U`.
- **The party's outfits are drawn only if the Loader finds both games**: put `game_dir` (Shattered Lands) and `wotr_dir` in the checkout's
  `obsidian-edition/settings.json`. Without them `ravdice.py` runs on and says nothing, and the figures keep the copy's plain pictures.
- **A save made without the mod's figures**: load with `RAV_SKIP=class_outfits`, walk a step and save (Escape, then `ravclick.py` 210,49, 145,105, a row,
  252,47). To see what the Loader does while a save loads, start the dice log at the title menu, and film the map coming up at 50 frames a second.
- **Wait for the walk to the fight to end** before the next script touches the game: one that sets hit points while the party still walks spoils the play, and
  it must be loaded again.
- **The look pointer is barred on party members**: a beast's Look text is read with `ravlog.monster_lines(gd, MEMBER, None)`.
- **Its game menu in a fight has LOAD and RESTART only**, no SAVE. Escape while aiming a spell opens that menu too.
- **The pointer**: DS:1440h is 1 with the walk arrow, 5 with an aim up, 0 with a screen or a message open.
- **The dice log started in mid-fight knows no turn until the next one begins**: press G once first.
- **"You have been waylaid!" without a trip**: attach `pagedice.py` in place of the dice log, `echo waylaid > $WORK/page`, then walk into a fight in that area.
  For a real trip, `echo "trip PLACE" > $WORK/page` from open ground; the foes come by a roll, so load again if none do.
- **Never let the last member fall in a test of a druid's fall**: the game ends and there is nothing left to compare.
- **On Dark Sun Recompiled play a fall and a win as well as the change**: they reach helper routines the change doesn't, and one missing from the lists shows
  only there (the fallen druid stayed a beast; grep `dsun.log` for "no function").

### Its spells

(Shattered Lands' side, in the guide: [Casting spells for a test](PLAYTESTING.md#casting-spells-for-a-test).)

- **A wizard spell nobody in the party knows** ([log](logs/2026-12-17-thief-illusions.md)): `python3 logs/files/2026-12-17-ravager-know.py M clear N...` marks
  spells 0-119 known for member M (selector 320h, load + 3D62h: 39Ch + 15 a member, bit n spell n), and `ravmem.py wslots=M:L:N` gives slots. A known spell with
  no slot at its level still gets its page, its icon crossed out. A thief past 20th (no Shinobi kit, AD&D's tables on) or a Shinobi past 20th casts from the
  MAGE pages: `ravlevel.py set M 5625000 RACE 17,0,0 28,0,0` (`ravkits.py set M 3` for a Shinobi).
- **A priest spell nobody in the party knows** ([log](logs/2026-12-17-ravager-summons.md), runs sp2 and sp3): make a member a 20th-level druid in the fight,
  `ravlevel.py set 1 5500000 1 7,0,0 20,0,0`, and give slots with `ravmem.py slots=1:L:3` for each level. The class numbers 5 to 8 are air, earth, fire and
  water, each with the element's spells and the druids'. A spell's sphere is its byte at `ravager.SPHERES_FILE` + the spell's number.
  - Paralyse the foes (`ravkeys.py effect C 69`) while the caster waits, or a hit before its turn crosses its spells out. Free them with `ravkeys.py effect del
    C 69`.
  - A page of more than 15 spells shows **six a row** (x 175 to 275): hover the icons for the names before a cast.
- **The USE screen's icons** ([log](logs/2026-11-26-ravager-kit-casting.md), [the measure](logs/2026-12-14-new-spells-mid-game.md)): five a row, 19 apart, at x
  176, 195, 214, 233 and 252, and y 60, 79 and 98.
  - **Names**: a quick hover sweep names only the first three of a row (the rest show "N LEVEL N SPELLS TO CAST"). A right click on an icon shows its
    description with the name, and a left click **on the scroll** (150,100) closes it. One beside the scroll does not.
  - **A spell for a party member** is picked up and dropped on the member's **portrait** in the USE screen: `ravfight.py cast ... OBJECT` with a member leaves
    it on the pointer.
  - **To reach a member's next turn in the Tyr ambush** let the others attack (`ravfight.py attack`). Ending every turn with Q loses it.
- **The USE screen keeps the LEVEL last shown** ([log](logs/2026-11-29-ravager-sequel-gaps.md)): `ravfight.py cast X Y LEVELS` counts LEVEL clicks from where it
  is, so a second cast with the same count lands on another level. Grab the bar first. Sunstroke is the fire druid Thy'rokh's CLERIC LEVEL 6, the first row's
  fourth icon (233,62).
- **An effect's end comes sooner** by moving its event in the queue (`game.EVENT_QUEUE`, kind 7 for the effect's owner) to the game time + N.
- **Another member's spells** ([log](logs/2026-12-23-release-review-fixes.md)) show on the USE screen in a fight only on that member's turn: `ravfight.py until
  N`, then U.
- **A Shinobi's high spells** ([log](logs/2026-12-28-improved-haste.md)): the start script takes about 80 seconds, so a fight script waits for its end. The
  first `ravclick.py` after another window had the focus may only catch the mouse: click again. A caster hurt this round has crossed-out icons. The LEVEL button
  goes over levels with no spell known (3, 6, 7).
- **A spell on its caster alone** (the record's TARGET 7; logs/2026-12-28-mislead.md) is cast with [BP+1Ah] 0: 7E48Eh goes past the summoning call, the look and
  the missile. To see a spell's end without playing its rounds: `logs/files/2026-12-28-effect-due.py 3 30`.
- **What a round area strikes** ([log](logs/2026-12-28-high-priest-spells.md)) is its record's +9, a word in map pixels (16 a square; Fireball 50h, Flame Strike
  14h), not the area table's size. The picture and the harm can so differ: test with foes 1, 3 and 5 squares from the middle, not only on it. Whoever a wall
  hides from the middle isn't struck.
- **An instant spell's picture** is up for a tenth of a second (803CAh: 6 redraws). Film at 15 frames a second or more; a still misses it.
- **The Loader's copies aren't made again for a changed record**: `ravload_recomp.sh` makes them only when `dos/DSUNLOG2.EXE` is missing or an area file is
  newer. Delete `dos/DSUNLOG2.EXE` after a change to a spell's record, picture or icon.
- **A high priest's fight in the wide view**: `logs/files/2026-12-28-high-priest-wide.sh load`, `fight CLASS`, `cast TAG 8 12 X Y`, `act TAG 45`. A wall takes
  two clicks, its ends. The USE screen remembers its page, so a second cast needs 0 LEVEL clicks. One summons at a time: reload for the next.
- **The high summons** ([log](logs/2026-12-17-ravager-summons.md)):
  - **Read the LEVEL button before clicking an icon.** It skips levels with no spell known, and a second after a click the window can still show the page
    before. Click LEVEL once, wait 3.5 s, move the pointer off, wait 2 s, then grab and read it. A click on the wrong page cast a Fireball onto the party.
  - **One summons at a time**: a second "goes unanswered" and spends the slot, so make one run a summons.
  - **The summons is creature 4**, not a party turn (`ravfight.py until 4` doesn't stop for it). Read its "#4's turn" lines in the dice log, `ravfight.py state`
    for where it stands (object 4) and `ravcreatures.py` for its name and hit points. A creature's side is its record's +15h: 0 the party, 4 its summons, 1
    neutral, 7 a foe. Controlled makes it 0.
  - **The USE box** has 7 lines of about 25 letters, and no "%". A right click on the icon itself opens it (the 8th page's first icon is 175,58, the next
    195,58; y 70 is below it and opens nothing). Right-click again to close it.
  - **A hit on the caster** crosses out her icons for that turn. A lasting cloud's damage counts its caster's level as 10, the cap, whatever it is.
- **Bigby's Fist in the open** ([log](logs/2026-12-17-bigby-figure.md)). With only spell 92 taught, click LEVEL three times (1, 2, 3, 8), then the icon at
  (176,58). On the next cast the book stays at level 8. Aim in the street, so that no wall hides the figure:

  | The view wanted | A party member at | Aim at |
  |---|---|---|
  | The whole fist (the foe Draxan 26 at 142,14) | Thy'rokh 162,18 | 136,77 |
  | The hand clear of the wall and above the log, against the paving | Ar'Anda 168,156 | 146,103 |
  | Two figures side by side (`LIST="92 96"`) | Gerakis 168,104 | 192,108 |
  | The gap under the fist beside a member | Thy'rokh 160,40 | 192,52 |
  | The fist beside a member | Terrannus 168,112 | 192,104 |
  | Both facings, at the start of the fist's turn | Ar'Anda 160,32 | 192,48 |

  - Start capturing before the cast and go on through the second *after* the hit line, as the figure finishes its swing. The next turn can scroll the fist off
    the edge, and the status panel can hide it.
  - For a picture of the dice, switch Short to Detail and page back past the next round's initiative. If the attacks of opportunity tooltip covers Detail, move
    the pointer onto a party member.
  - The sword's OJFF at 22Fh points to BMP and SCMD 3238. The second icon (195,58) tests the summons guard.
- **Saves in the Tyr ambush** ([log](logs/2026-12-15-dwarf-halfling-saves.md)): the sequel's dice log writes no "X's turn" lines, so follow `ravfight.py
  state`'s turn (0 to 3 the party) and press G once a party member's turn starts.
  - Hold Person (the priest's, Terrannus's CLERIC LEVEL 2, 214,79) keeps its aiming pointer for more targets after the first: a right click on bare floor ends
    the cast and the turn.
  - Ar'Anda's Fireball (MAGE LEVEL 3, 176,60) on the Draxans once they close in catches the party too.
  - `ravfoeset.py 26 race=2` makes the three Draxans (one sheet) dwarves.
- **A 6th-level priest page for a test** ([log](logs/2026-12-09-priest-six-names.md)): `ravlevel.py set 1 1500000 1 2,0,0 12,0,0` makes the opening party's
  earth cleric (Terrannus) 12th level. Write the priest casts yourself (DS:446Ah + 22h + 0Bh, 7 bytes). USE acts for the leader: MAKE LEADER (98,42) on USE,
  Escape, U again, LEVEL five times. On Recompiled, copy `$WORK/dsun.pid` to `$WORK/rav.pid` after `ravload_recomp.sh` for the tools that read rav.pid.
- **The new spells in play** ([log](logs/2026-12-14-new-spells-mid-game.md)): their records, icons and texts are in RESOURC2.GFF only when the game was started
  with New spells ticked ([`RAV_SETTINGS=1`](#its-loading-and-walking)). The sequel's dice log sets DSCLOG2's rule only over a copy that has them
  (`ravlog.rules_over_copy`).
  - **What the game has**: `helpervars.py rules` (bit 20h is the rule), and `ns_listed` and `ns_casts`.
  - **A wizard who knows them**: `logs/files/2026-12-14-new-spells-sheet.py teach 0 0xF8 0x80` (the sheet's +3Fh and +3Dh bits, as a saved wizard has them; the
    game's known bitset is not theirs).
  - **An air cleric for Whirlwind**: `ravlevel.py set 1 1500000 1 1,0,0 12,0,0`, the casts by `logs/files/2026-12-14-new-spells-casts.py 1 5,5,4,3,2,2,1`, MAKE
    LEADER (98,42), Escape, U, LEVEL five times.
  - **Tick the box in the Loader's real window** (`view --pid`: [the Loader's own window with the game](PLAYTESTING.md#builds-the-loader-and-the-tests)), not by
    writing the word: the guard is in the window's path.
  - **What a spell without a record looks like** (the rule on over a copy without them): a slot with no picture, no name under the pointer but a stray character
    at the screen's bottom left, UNKNOWN on a right click, and a barred aim on a left click that answers OUT OF RANGE, NO TARGET or YOU WERE HIT.
  - **The fight nearest that save**: Tyr's thieves (6, then `ravgo.py y 1224 x 1835 y 1253 x 1841`, answer 2, Space).
- **The game's own 8th to 10th-level wizard spells** ([log](logs/2026-12-17-ravager-stock-high-spells.md),
  `logs/files/2026-12-17-ravager-stock-high-spells-run.sh`):
  - **The pages**: `ravknow.py` teaches 92 to 110 (to 114 with the 10th). USE's LEVEL then steps 1, 2, 3, 8, 9 (10 at preserver 20). The 8th level's icons are
    92 to 101 in order, five a row, the 9th's 102 to 110. A 10th-level cast needs `ravmem.py wslots=0:10:3`, for no class has the slot.
  - **Hold the foes** (`ravkeys.py effect C 69` for each Draxan, 21, 23, 26 and 27 in the ambush), or a blow before the caster's turn crosses out the icons. A
    lasting cloud on the caster (Incendiary Cloud) does it too.
  - **The effects list** (10 bytes each at (DS-96F0h)+24Dh, the count at DS:2100h) holds every creature's, the owner's combatant number first. `ravmem.py` lists
    only the party's.
  - **[Wall of Ash alone](logs/2026-12-17-ravager-ash.md)**: `LIST=114`, and 18,6,7 changed to 20,6,7 in the run script. LEVEL three times reaches 10. Two
    clicks set the wall: in Tyr with the street centred, (106,90) then (226,74) spans it.
  - **OUT OF RANGE** is the aim's range test (92082h: (record +1 word + +3 byte x level) x 4). Touch spells (Otto's, Level Drain) want the caster beside the
    target: walk first, in the same turn.
  - **Time Stop** gives the caster more actions at once.
  - **The game's printing to STDOUT.TXT** (`RAV_STDOUT=1`) shows why a game quit: Prismatic Sphere's "Math Err".
- **Prismatic Spray, a ray at a time** ([log](logs/2026-12-23-prismatic-spray.md)): `LIST=90` teaches it to Ar'Anda, and her first cast needs LEVEL three times
  (1, 2, 3, 7); after it the book stays there. `ravray.py N` makes every cast roll ray N. Put the foes back to 400 hit points and the party to 250 before each
  cast, since the cone takes friends too. A Draxan (9 hit dice) is never blinded: set its three class levels (its sheet's +1Eh) under 8 for that. For a save
  that always fails, write 40 in the five saves at the sheet's +31h. Paralyzed foes get no save, so don't hold those whose save is to be seen.
- **The prismatic walls and Flesh to Stone** ([log](logs/2026-12-23-flesh-to-stone.md)): `LIST="78 79 100 109"` puts 78 and 79 on the page of the 6th level
  (LEVEL three times), 100 on the 8th (once more) and 109 on the 9th.
  - **The saves decide which layers are seen**, so write the foes' five (the sheet's +31h): about 10 shows every branch in a cast or two, 20 kills all at the
    poison.
  - **The sphere** reaches only a foe beside the caster. Don't leave the caster in it: its 10d8 at the round's start crosses out the icons. **The wall** takes
    two clicks and reaches across the street.
  - **Flesh to Stone refuses a member** (INVALID TARGET): give one Petrified with `ravkeys.py effect C 70 79 0`, then put Stone to Flesh on the portrait.
  - **Close the USE screen with its arch (267,171), not Escape**, and look at the window before `ravfight.py end`.
- **Which effects the game itself acts on**: an effect on the list does nothing unless some code asks for it. The bits are read by 608h:25h into a frame and
  tested with `test byte [bp-N]`, or one effect is asked for by 608h:20h. Paralyzed (69) is asked for at 66DFDh and 8DF47h (saves), 84EAFh, 85035h, 85211h,
  8526Bh and 858AEh (acting, the turn, the speed); Petrified (70) at none of them before the mod. So a new effect's play goes on until the creature's next turn
  has been seen to pass.
- **EXIT GAME? is one key from quitting**: with it up, Q is QUIT, and `ravfight.py end` presses Q. F3 brings it. CANCEL is at (145,117).
- **A power aimed at a party member** ([log](logs/2026-11-25-ravager-blast-log.md)): the game refuses a member as a power's target. Make the target's side byte
  (creature +15h) 7, a Draxan's, for the click (both members' if two stand on the spot), and put it back after.
  - A failed power check costs 5 PSP and has a dice log line.
  - A member hit this round, or one whose class can't (Terrannus, Gerakis), has its powers crossed out: cast with Ar'Anda.
  - A member's WIS and PSP written in memory go back to the sheet's at the next round's start: write them on the turn.
  - The PSIONIC page's icons are 18 apart from (176,59), the second row at y 79.
- **A power for a test in the sequel** ([log](logs/2026-11-25-ravager-blast-log.md)): `ravkits.py power MEMBER POWER` gives a member a power for a test (PSP
  200), `ravkits.py blast` reads the blast's counters.
- **Aiming a spell in a fight** ([log](logs/2026-11-27-ravager-shinobi-spells.md)): with the spell pointer up, a party member under it turns yellow, and a click
  there says INVALID TARGET. A foe shows a red edge and the pointer becomes the spell's icon: press then.
  - `ravfight.py state` gives the places (a figure's body is about 12 right and 18 down of its object). In `ravhold.sh`'s bunched party the Draxans stand behind
    the members.
  - After the cast the pointer stays up on the caster's turn: a right click on bare floor drops it.
  - In a fight USE serves only the member whose turn it is (ONLY ACTIVE CHAR CAN CAST). Close USE with **one** Escape and wait for that member's turn: a second
    Escape, with nothing open, brings the game menu, over which `ravfight.py`'s keys do nothing useful.
- **Hit points raised for a test, then a level-up** ([log](logs/2026-11-27-ravager-shinobi-spells.md)): the level's hit points are worked from the edited ones
  and can come out negative. Raise them after a level-up, not before.
- **A web's end without the wait** ([log](logs/2026-12-27-wards-wake-faults.md)): the web's event is in the first queue of timed events (its address at
  DS:2A63h, how many at DS:2A6Bh, 17 bytes each). Its first dword, the due time, made 1 ends it at once.
- **`ravknow.py` serves DOSBox alone**: its address is fixed there. On Recompiled write the bit yourself, at the program's load + 3D620h + 39Ch + 15 a member
  (bit n is spell n).
- **Who stands in a laid area** ([log](logs/2026-12-27-wards-wake-faults.md)): 3 bytes a pair at 3B0h:0Fh (the creature, then the area's number), how many at
  DS:2102h, beside the effects' own count at DS:2100h.

### Volcano floor checks

- **The party** ([captures and script checks](logs/2026-12-18-ravager-floor.md)): load `ravager-roost`. F2, slot 1 and Return reload it. Find Reyhan by eye
  after a load, for the camera can shift.
- **Volcano 1**, with flag 478: (120,48) beside the disc, or (55,74) beside the fire ring. With the camera at (752,1088), Look at (91,116) and press Space to
  finish the rest.
- **Volcano 2**, with flag 442: (111,7) for the pit.

### How hard is a late fight?

All from [this log](logs/2026-12-23-enemy-strong-spells.md):

- **The party of any stage**: `ravager-roost` loaded, then `ravstage.py pyramid|volcano|crypt|end` (levels, hit points, THAC0, spell slots and gear; memory
  only). Raenika's death gives 200,000 XP, so the tool keeps the XP low: a level-up window stops a fight nobody is watching.
- **The places**, each reached with `startat.py --rav`: Raenika's garden 0x34 49 22 (she stands in view: attack her); the Volcano Core's templar 0x3F 63 14
  `--long 13=14000`; Jumah in the Crypt 0x43 beside (107,65); the Lord Warrior 0x44 33 43, then hold Down through the north gate until the picture of him comes.
  The gate's two earth elementals attack first: put them at 1 hit point.
- **The attack click**: the sword (DS:1440h = 4) lands on a figure's body, some 8 rows under its map place, not on its feet; the right-clicks that bring the
  sword up go on bare floor away from the party.
- **`ravplay.py`** plays it to the end and writes a line of result. Computer Control alone loses the last battle; with `PLAYER=1` the two fighters go for the
  foe that `RAV_FIRST` names to `ravdice.py`, and `POTIONS=6` lets a member who is low drink. `RAV_STRONG=0` to `ravdice.py` is the same fight with the enemies'
  strongest spells off.
- **Several games at once**: a work folder, a display and a **copy of the mod's folder and the kit** for each. With one copy between two, the second game's
  Loader makes the shared copies of the game's files again under the first, and the first one's jumps then do nothing. Four at 35,000 cycles run at full speed
  on four processors, with little else beside them.

### Looking at a thing on the map after a jump

Right-click at (160, 170), not near an edge (the view scrolls while the pointer is there), until the eye is up. Click the thing, take a picture (the box opens
left or right of it), then click its green hand. A wall hanging answers only a leader who faces it. Set flags with `startat.py --rav ... --run`: `gameflags.py`
reads Shattered Lands' alone, and the tool then says NOT MOVED. ([log](logs/2026-12-26-volcano-tapestry.md))

### Loot checks across the story

All from [this log](logs/2026-12-21-ravager-wardens-plate.md):

- **The Volcano Core** (region 0x3F): `startat.py --rav 0x3F 63 14 --long 13=14000`. The scripts' long number 13 is the countdown's limit and 12 the time spent,
  so a jump that leaves 13 unset ends in the eruption within seconds. The Templar who breaks the bridge (object 210) stands beside the square; attack him there
  and the talk and the bridge's fall run.
- **The seal scene, and the way into the core by the story's talks** ([log](logs/2026-12-21-ravager-wardens-plate.md)):
  1. Set script flag 478. Wake's flags are bits at the far pointer load + 3C13h:34Bh, flag N bit N % 8 of byte N / 8; its numbers are at :347h, its long numbers
     at :343h.
  2. `startat.py --rav 0x3E 91 47`, then `--run 141e1000bf` (GPL 191 at 7696): Nortemus's death, the quarrel, the walk to the seal, Fori, and the core with its
     limit set.
  - With flag 437 set and no limit the temple erupts at once. A second `--run` in the same place does nothing while the leader stands in the first one's boxes:
    go to another area and back first.
- **No memory edit while a region loads**: one hung the game. Wait until the area is drawn.
- **The view left in another part of the map after a jump**: the view's bounds are DS:14D7h (left, top, right, bottom, words), and `0 0 2048 1568` frees the
  camera (DS:1408h). The Mines (38h) start at `0 0 320 208` whatever door the party came by: the game's doors (GPL 81) set the room's limits with request 33
  after the move. From an added map the Loader frees them (`ravview.py`). `ravdice.py` runs that pass too, so run it for a look at a door: without it the view
  stays on the first room.
- **A foe no one can reach keeps a fight going.** Its hit points at 0 or less don't end it: its status byte (creature record +14h, 7 dead) must be written too.
  Only for a loot check, never where the script's kill is under test.
- **Computer Control out of a fight**: the inventory, then the small head beside each portrait.
- **The loot window shows six things**; the rest of a body's pack has slot 255 and moves into a cell as one is freed. T takes them all. The mod's items come
  first on a body, last in a crate.
