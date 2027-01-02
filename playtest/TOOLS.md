# The playtest tools

Every tool in `playtest/`, with the first sentence of its own header comment (`python3 tools_index.py` writes this page again from the files: run it after adding or changing a tool). `env.sh` and `live.py` are the others' shared set-up. How to use them is in [PLAYTESTING.md](PLAYTESTING.md). The tools in the folders have pages of their own: the trailer's in [trailer/README.md](trailer/README.md), the VGA test programs in [vga/README.md](vga/README.md).

| Tool | What it does |
|---|---|
| `acs.py` | each combatant's AC as the game counts it (gd.counted_ac), to hold against the dice log's "target AC" |
| `addeffect.py OWNER EFFECT [SPELL] [CHARGES]` | give combatant OWNER (0-3 the party) the effect EFFECT (35 Poisoned, 13 Diseased, 34 Paralyzed...) in memory, untimed. |
| `altflag.py [latency N \| watch SECONDS]` | the BIOS's shift flags (0:0417h; Alt is bit 3, Ctrl bit 2, the Shifts bits 0 and 1), which the Loader reads for "show what can be used" (dsloader/usable.py). |
| `ammodump.py` | Jenna's and Ester's quiver, bow and backpack item records (item number, list, address, the record in hex: count +2, link +4, type +0Ah, name +12h, plus +14h, slot +11h). |
| `arenatrip.sh` | from pens-after-scar, rest in the fire room till Kurzak calls, answer at once, and count the game's free things (thingsfree.py) there and on arriving in the arena. |
| `arenawaves.sh` | with the arena's first fight on, fight every wave (fightout.sh) and click away the messages between them, until the YES/NO question ("Yell something back at the Announcer?"), which it answers N. |
| `arrivalfilm.py OUT AREA [COL ROW] [--rav]` | film the party's coming into an area, to see a flash of wrong colours. |
| `autoplay.py SECONDS` | the game's Computer Control for all four members, set again every half second for SECONDS (a load or Space clears it): a whole fight played by the game for a balance test (PLAYTESTING-FIGHTS.md). |
| `award.py N` | N XP as the game's award gives it: each member's sheet XP += N / its classes (a human: N) |
| `bashloop.sh N` | use Pehtucl's chest from beside it and answer Y to "Bash it open?" until the lock breaks (N tries) |
| `bigthings.py` | the map's things with their walking picture (+18h), its frames' most runs (from the Loader's SEGOBJEX.GFF) and where they stand, the most runs first: for a test of drawing a big frame |
| `bodyitems.py` | each Dead Body on the map (object 1101 or the thri-kreen's 2666, the golem's rubble 4231, the braxat's 5796), its things: item, name, type, plus, power, value, name number and +02h, and the type's worn place, weight... |
| `bodywatch.py` | polls the map's things for bodies (objects 1101, the thri-kreen's 2666, a golem's rubble 4231, a braxat's 5796) every 0.3 s and appends each change to $WORK/bodywatch.log with the dice log's line count and whether a... |
| `boxclick.sh` | click a waiting message away by clicking ON it (160, 20, the speech box at the top): a click wherever the pointer happens to be (after a drag, say) didn't always count (2026-11-01) |
| `breakitem.py ITEM ... [money=N]` | breaks each item (its number in the item table, itemlists.py's) as the game does when a weapon breaks in a fight (DSUN.EXE 59E96h: type 107, "Broken Weapon", object 1210, no value), and sets the party's money. |
| `buildcheck.py [NAME...]` | checks the DSCLOG running in DOSBox is the build in obsidian-edition/dos. |
| `buildcheck_syms.py` | read NASM symbol maps for the two DOS helpers (the tests' build_map, one reader for the tests and the playtest tools; |
| `cachelist.py [all]` | the game's picture cache: the slots taken, the STALE ones, and with "all" every slot. |
| `calendarpic.py` | Draw the manual's Merchants' Calendar. Run with DS_GAME pointing to Shattered Lands. |
| `camera.py [X Y]` | read the camera (the view's top-left, DS:1178h), or set it to X, Y (map units) to look somewhere the view won't scroll to by itself (it does not follow the leader everywhere) |
| `canuse.py MEMBER TYPE...` | whether the kit rules (restrict.kit_forbids) let party member MEMBER use each item type, and pick it as a weapon spec |
| `carried.py NAME` | what the creature named NAME carries, list by list: item, name as the game shows it, type, slot, value, plus, name entry and the +02h word (2026-11-11: guavas named "Brgnd.Chst Armor"). |
| `castfight.py SECONDS PLAN` | a fight with spells. On a caster's turn it casts by the plan file, one spell a turn; |
| `cellshimmer.py NAME [CELL]` | which parts of a burst of grabs shimmer: every CELL-pixel square (default 40) of $WORK/burst/NAME-*.png (ravburst.sh's, or any numbered grabs) whose pixels change across the frames, with how many change and their... |
| `chartran.sh SAVE.SAV OUTDIR [DEBUG]` | runs Wake of the Ravager's own transfer utility (CHARTRAN.EXE, from $RAV, setup_ravager.sh) on one Shattered Lands save in a headless DOSBox of its own (not the game's: no Loader, no lock needed), and leaves in... |
| `chestuse.sh [y\|n]` | uses Pehtucl's chest from a square beside it (ROUTE.md, Pehtucl's chest): the eye set with pointer.py look, a slow press on the chest (163,70), its look box's third button (236,101), then the walk arrow back. |
| `click.py X Y [left\|right\|none]` | move the game's pointer to game pixel X,Y (320x200) and click. |
| `clockset.py [SECONDS] [--sequel] [--pid PID]` | the game's clock (game seconds from 08:00 of the game's first day: 15 Macro, or 15 Octavus in the sequel) read, and with SECONDS written, in memory (GAME_TIME_PTR and its scale; |
| `closescreen.py [rav]` | press Escape while a screen, window or menu is up, and never on the bare map, where it opens the game menu (since 2026-12-25). |
| `codepatch.py [SECONDS] [game]` | does a write to CODE in the game's memory take effect at once? (The DOSBox-X experiment, 2026-11-18: the Loader patches code while the game runs, and a write that doesn't go through DOSBox's own page handlers, as one... |
| `colortest.py` | Test colors for Dark Sun Recompiled: every picture of a game in a rainbow no palette holds, to see that a kind of picture can take more colors than 256 (dsloader/colors.py). |
| `creationscores.py` | the creation screen's scores, classes and race, and the least and most the game last worked out |
| `dacwatch.py SECONDS` | DSCLOG's copy of the palette (TSR_DAC) watched: each change, hashed whole and for colours 16-223 only. |
| `darkfix_apply.py GPLDATA_IN GPLDATA_OUT FIXES_DIR` | put OpenDS darkfix-ds1 GPL repairs (every fix .py in FIXES_DIR, a checkout of their ds1-patch/fixes) into a copy of GPLDATA.GFF, with our own code: each fix's REPAIRS list is read by AST, never imported or run, and... |
| `dbxadopt.sh` | makes the kit's tools follow the game the Loader itself started (its window's Start the game, `launch` or `play`) rather than one of the kit's start scripts: it writes that game's pid, read from the Loader's lock... |
| `dbxdebug.py start DOSBOX-X [GAMEDIR] \| cmd COMMAND... \| stop` | the game in a heavy-debug DOSBox-X whose own debugger a script drives (break on code, an interrupt or a memory change; |
| `dec.py SCRIPT LO HI` | decode GPL script SCRIPT (the game's own GPLDATA.GFF, $DS_GAME) from offset LO to HI (hex): each command's offset, number and arguments. |
| `dismiss.sh [N]` | click away up to N (default 6) waiting messages (msgbox.sh), then print the dice log's last lines. |
| `doorpath.py TC TR` | the shortest way from the leader to square (TC, TR) on the live grid, through closed doors too (live 192+ where the region file has a doorway); |
| `doors.py` | the closed doors and gates on the edge of the area the party can reach now: squares the live grid blocks (192 and up) where the region file's grid has a doorway (below 192). |
| `doorwatch.py SECONDS` | Kurzak's door and the two who use it, printed at each change (every half second). |
| `dosboxx_memtest.py DOSBOX-X [normal]` | says whether a second program can read and write DOSBox-X's memory file while DOSBox-X runs, without the game: the check to run on Windows and on macOS, where the mod's DOSBox-X engine is untested. |
| `dosmem.py [PID]` | DOS memory in any running DOSBox, no helper needed (so either game, modded or not, or Wake of the Ravager): every block of the conventional chain and the upper memory chain (owner's name, size), the largest free... |
| `drawlights.py [--watch SECONDS]` | which map lights the Loader counts (worldlights.profiles) against the game's draw list, in either game (issue 1162: a fixture the helpers don't draw must not light a target for NIGHT_HIT). |
| `drawlist.py [all]` | the game's draw list (far pointer DS:6690h, count DS:1F72h; |
| `dropcell.py MEMBER [CELL ...]` | takes party member MEMBER's items in these backpack cells (14 to 25) out of the pack, in memory, as the Loader takes one out (ring.unlink); |
| `dsword.py ADDR [VALUE]` | the game's DS word at ADDR (hex), or set it (memory only). |
| `dustpuffs.py [SECONDS] [--sl] [--pid PID]` | DUST's live puffs in the running game, each quarter second for SECONDS (5): the BIOS tick, how many puffs are live and their ages in ticks (a puff lives DUST_LIFE, 18). |
| `effects.py` | every active effect (owner, caster, effect id), its charges and game seconds left (60 a round), as the Loader reads them. |
| `f10watch.py MEMBER SECONDS` | follows a party member's turn for F10 tests, printing each change with its time: whose turn (DS:4979h), the member's turn flags (37BD:01D5h, bit 0 "can walk"), movement points (+22Bh), swings (+181h) and attack... |
| `festivalday.py sl\|rav KIND` | the running game's clock moved on, in memory, to 04:00 or so of the next first day of festival KIND (festivals.KINDS: 1 Highest Sun, 2 Dessalia, 3 Lowest Sun, 4 Assalia, 5 Zenalia), and the number the Loader should... |
| `figcheck.py [LABEL]` | whether the party's figures are drawn on the map. |
| `figfilm.py` | film the foes of a test fight and prove, pixel by pixel, which of their pictures the game drew. |
| `fightout.sh [MAX]` | finish a fight the game's own way, so its scripts see each kill: every foe to 1 HP (hp.py 1), then on each party turn Tab (the mod picks the nearest enemy) + Return (attacks). |
| `figwatch.py SECONDS [EVERY] [TAG]` | passive watch for the party's figures (no writes). |
| `fillcache.py MEMBER SLOT UNTIL` | fills the game's picture slots (cachelist.py) the way a change of gear does, fast. |
| `fillevents.py [fill N OWNER... \| list OWNER] [--sequel]` | the game's list of timed effects filled for a test (memory only, never save after). |
| `foepos.py` | each combatant past the party: its name, HP and figure on screen (feet x, y - 10) |
| `foepower.py` | Have every foe of a fight draw one psionic power, to see where the computer aims it. |
| `foeset.py` | foeset.py [COMBATANT [race=R] [cls=A,B,C] [lv=A,B,C] [mr=N] [hp=N] [int=N] [con=N] [name=S] [eff=ID[:SPELL[:AMOUNT]]] ...]: memory only, never save after (2026-11-09, logs/2026-11-09-group-3.md). |
| `follow.py OBJECT [ROUNDS]` | keep the party within a few squares of a map object that walks (an escort). |
| `framegrab.sh DIR SECONDS` | the game window grabbed (import -window) as fast as it goes, about 36 a second, into DIR/f00000.png on, for SECONDS; |
| `framerate.py SECONDS [X1 X2 Y]` | walks the party back and forth between screen points (X1,Y) and (X2,Y) for SECONDS and reports the frame rate, a second at a time and in all. |
| `gameclock.py [HOUR \| +HOUR]` | the game's clock moved to HOUR (0-23) of its present day, in memory, and the header's KIT_OUTDOORS byte the Loader writes from it a tick later (daynight.py: 10h night, 20h a map open to the sun, 40h dark, the low... |
| `gameflags.py [F=0\|1 ...] [nN=V ...]` | set the game's script flags (F, read with var 141) and global numbers (nN, var 135) in memory, then show the ones named (flag 512 Mirlon's gem given, n137 the pens' door reply, 2026-11-29). |
| `gamekeys.py [dis START [LEN]]` | the keys the game itself acts on with the map up, read from DSUN.EXE ($DS_GAME): the root's table at 1BC5Bh (26 keys, then their handlers), the map overlay's at 71C1Bh (overlay 4272h: 33 keys) and that overlay's jump... |
| `gearpoll.py` | watches the Loader's creation gear reach the roster, for 110 s. |
| `ghostchk.py [THING...]` | DSCLOG's see-through figures: its block (GHOST_SEG), GHOST_ON, the first REP and BLEND bytes and GHOST_TAB; |
| `ghostclear.py [TRIALS]` | whether GHOST_UNION clears a see-through mark within an enemy turn. |
| `ghostturn.py` | in a fight, GHOST_UNION's whole view on a GHOST_TAB change (GH_CHANGED) in the enemies' turns. |
| `ghostwatch.py SECONDS` | DSCLOG's GHOST_ON and its palette copy watched every 20 ms: each change of GHOST_ON, and how many samples had it 0. |
| `givebonescale.py MEMBER` | gives party member MEMBER the bone scale set (the game's chest piece, object 1033, and the mod's arm and leg pieces and Bone Helm, bonescale.py's records) into free backpack cells, in memory, as giveitems.py gives... |
| `giveitems.py MEMBER N [FIRST]` | gives party member MEMBER up to N items of different objects in memory (never save after). |
| `giveobj.py MEMBER RDFF[:PLUS] ...` | gives party member MEMBER the item record of each RDFF chunk named (the Loader's copy of SEGOBJEX.GFF, obsidian-edition/dos/, so the Loader's own items too), its plus set to PLUS when given, into free backpack cells,... |
| `groundfill.sh CYCLES [FIRST_TYPE]` | fill the ground with items (2026-11-09, the picture-cache test). |
| `groundfilm.py OUT [X Y] [SHOTS] [STEP]` | film the map view, to see whether still ground moves. |
| `guard_start.sh` | the watchdog. Every 20 s: GONE if DOSBox has quit; |
| `heads.py` | the double spear's and the lotulis' tables in the running game's helper (twoheads.py): who is too dull for the twirl, who parries, the round each creature saw the twirl in. |
| `healparty.py` | each party member's hit points to their sheet's most (memory only: never save after) |
| `heirsave.py IN.SAV OUT.SAV OBJ...` | a copy of a Shattered Lands save whose party's items, first to last (member 0's lists first), are given object OBJ's own item record in turn (the Loader's copy of SEGOBJEX.GFF's, so its own items too: Hayneedle... |
| `helpervars.py [--sl] NAME...` | the words at the named labels of the running helper's segment (DSCLOG2's, in the sequel at $WORK/rav.pid; |
| `hitcheck.py [ATTACKER]` | the chance to hit before the swing (dsloader/hitchance.py), read-only: for whoever's turn it is (or combatant ATTACKER) against every enemy, what the Loader would say on the "Chosen with Tab" line (without the dice... |
| `holdprof.py PID SECONDS` | the dice log run here in place of start.sh's (kill that one first, by its pid), each time it holds the game still for its item writes (the item gate) timed, with its reads then by where they came from and any file... |
| `hostbase.py` | connect(pid): the game's memory as live.py's connect, and when its search finds no BIOS date at FFFF5h (DOSBox 0.74-3, 2026-11-30: 16 bytes written over F000:FFF0 once the game ran, so dsloader's search for... |
| `hovercost.py SECONDS \| loader` | what the chance to hit under the pointer (dsloader/hover.py) costs. |
| `hoverhit.sh C [attack]` | the chance to hit under the pointer against the swing itself. |
| `hoverlabel.py [X Y \| foe C] [watch SECONDS]` | the chance to hit under the pointer (dsloader/hover.py) as the game has it: moves the pointer (no click) to game pixel X, Y, or onto enemy combatant C's figure (10 pixels above its feet), then prints the pointer, its... |
| `hp.py HP` | every combatant past the party (index 4 and up) to HP hit points, its sheet's most too. |
| `itemedit.py MEMBER SLOT [slot=N] [e=N] [f=N]` | show (and change) the item party member MEMBER has in slot SLOT: its slot byte (+11h), +0Eh (an ability item's amount) and +0Fh (its ability byte, FAh-FFh STR-CHA, or a spell). |
| `itemlists.py` | each party member's three item lists (+08h worn, +0Ah held weapons, +0Ch the backpack) as (item, slot byte, type). |
| `itemplus.py ITEM PLUS` | item ITEM's (its number in the item table, carried.py's second column) plus byte (+14h) set: a plain piece made magic for a picture (docs/magic-glint.gif: Gerakis's leather pieces +2, the Loader dressing them with... |
| `kalprobe.py HEX` | a script probe for a test in Shattered Lands, ravprobe.py's twin: Kalzith's talk (GPL 218 from 1, the Loader's script, in obsidian-edition/dos/GPLDATA.GFF) replaced by the script commands HEX, then return and exit. |
| `keyhammer.py PIDFILE N` | X and Z pressed with no pause between, 20 keys N times, in either game ($WORK/dsun.pid, $WORK/rav.pid), and whether the map's main loop still runs (the helper's count of its passes). |
| `killfoes.py` | kill every foe in memory (aging.kill), not the arena's prisoners. |
| `kincheck.py [OBJ ...]` | the map things of each object named (default: Scar 87, his henchmen 229 and the old clone 2611, the arena's gladiators 181 and the trikal one's clone 2610, Merzol 180) with their squares, and the creatures whose own... |
| `kinds.py [CREATURE=KIND ...]` | a creature record's monster kind (+16h: 0 people; |
| `kitbegin.sh` | Shattered Lands started afresh for kitsweep.py: the game's own roster (CHARSAVE.GFF from __support/save: the roster holds 24 characters, and a 25th made stops the game with "CHARSAVE.GFF file not found"), start.sh,... |
| `kitdrive.py` | helpers for driving Shattered Lands' creation screen by script (kitsweep.py): clicks by the game's pointer, the creation sheet's race, classes and kit byte, shots. |
| `kitset.py MEMBER CLASS LEVEL KITBYTE` | the member made a single-class character of CLASS (the sheet's class number) at LEVEL with kit KITBYTE (0 none, 1-3 the class's kits in kitpages.KITS order). |
| `kitspecs.py` | the characters the kit sweep (kitsweep.py, ravkitsweep.py) makes in each game: every kit of kitpages.KITS, each class's on a race of its own for the pictures, each multiclass kit on its race. |
| `kitsweep.py [N...]` | Shattered Lands' creation screen driven for each character of kitspecs.SPECS (or those numbered N): from VIEW CHARACTER with a member in slot 1 and slot 2 empty, NEW in slot 2, the race by the portrait, the classes,... |
| `known.py MEMBER` | the spells party member MEMBER knows (the known table, low four bits), by number and name |
| `knownbyte.py MEMBER SPELL [VALUE]` | the raw known byte of a Shattered Lands party member's spell (the game's known table, 138 bytes a member; |
| `kurzakcall.py SECONDS` | Kurzak's call to the arena, printed at each change (every quarter second): the game's clock, the call's number (136), the seconds since the script last noted the time (its big number 4), the flags 20 (the alarm),... |
| `leasts.sh (on the creation screen; ROWS="y ..." to pick rows)` | for each score's square, a right click (lower) then the least the game worked out, then a left click back |
| `leavearena.sh` | takes the party from the arena to the pens, right after "Go back to the pens" (arenawaves.sh), before the arena's patience runs out (a few actions). |
| `leftdefilers.py [--rav]` | the defilers' creature records and where each one's scroll would go: for every record of a defiler's object, whether it is on the map or left behind by an earlier area, its hit points, its three item lists and who on... |
| `levelup.sh` | if CHOOSE A SPELL is up (a preserver's level-up, mid-fight; |
| `lightprobe.py [A B C D]` | the party's lights as the night pass has them (DSCLOG's or DSCLOG2's LIGHT_EQUIPMENT, one byte a map thing 0-3: 0 none, 1 torch, 2 lantern, 3 Eternal Light coin), the map's own (WORLD_ON and how many things have a... |
| `loadquick.sh [ROW]` | start the game (start.sh) and load a save of the QUICK page (SAVQnn.SAV, the quick saves and autosaves: dsloader/quicksave.py) that is in the game folder already, from the main menu: LOAD SAVED GAME (170, 109), the... |
| `loadsave.sh NAME` | start the game (start.sh, or start_recomp.sh with PT_TARGET=recomp) with the save in saves/NAME copied into the game folder (as slot 1), and load it. |
| `mapfast.py OUT.png [X Y W H]` | a picture of the whole region the party is in (or of its map units X Y W H), one map unit a pixel, in about a minute: the view is set in memory (CAMERA) and drawn again by DSCLOG, not dragged as mapshot.py does, so... |
| `mapshot.py OUT.png [W H]` | a picture of the whole region the party is in, W x H map units (default 1920 x 1536). |
| `markmember.py THING\|none CHANGED` | GHOST_TAB with only THING marked see-through (or none), and GH_CHANGED set to CHANGED (1: DSCLOG's GHOST_UNION draws the whole view at the next step). |
| `memaudit.py` | DOS memory now: every block, its owner and size, and DSCLOG's header figures. |
| `memberpos.py N` | party member N's figure on screen, to click (its feet x, and y - 12), from its map position and the camera; |
| `memsample.py [LABEL]` | one line of the game's memory: the map's flag, the heap, its free blocks, DOS memory free after the game. |
| `memtour.py ROUNDS [--rav] [--out FILE] AREA[:COL:ROW]...` | a leak check: the party taken round the areas ROUNDS times with startat.py, the game's memory read after each arrival, then a table by area, a column a round. |
| `movestate.py [R]` | in a fight, whose turn it is, its square, the movement points it has left (37BD:022Bh + creature x 2) and its turn's flags (37BD:01D5h; |
| `mrroll.py` | mrroll.py, a gdb script: sets a creature's magic resistance beside the game's real d100, to test a roll at the number or one over it, on Dark Sun Recompiled in either game. |
| `msgbox.sh` | exit 0 if a message waits for a click: the speech box with a portrait at the top (its frame's pixel at 60,3 is 154,154,178) or the grey message window (113,113,138 at 200,50). |
| `musicwatch.py [SECONDS]` | Shattered Lands' music state, one line each time it changes (polled every 10 ms; |
| `nightprobe.py [HOUR \| R,G,B \| off]` | the map's colours for an hour, written into DSCLOG's (or DSCLOG2's) night pass by hand. |
| `notegame.py PIDFILE FOLDER [recompiled]` | tell the Loader's lock file (obsidian-edition/game.lock) which folder the game that the kit started plays from, as the Loader does for the games it starts. |
| `npcgear.py` | every creature on the map now (the game's things that are creatures), with the items in its three lists: +08h worn, +0Ah held (what the Look box lists and the game fights with), +0Ch backpack. |
| `npcnow.py [--stock]` | memory only, never save after. The people now on Shattered Lands' map get the sheets, scores and hit points that npckits.py gives their objects, or with --stock the ones they had before it: a save made in a region... |
| `nullguard.py [PIDFILE]` | the game's null-pointer guard, DS:0000-0005 (four zero bytes, then "Bo" of Borland's copyright, which the C runtime checks as the game quits: "Null pointer assignment"), and the data segment found by the copyright's... |
| `onfeet.py [--rav] [SECONDS]` | party members (not the leader) resting 0.8 s or more within 16 pixels of a creature's feet on the map, watched for SECONDS (default 5): the check for a member drawn into someone (Reyhan in the Ravager's Roost,... |
| `openshop.sh` | after `loadsave.sh selling-junk-celgor` (selling-junk-user with n138 at 5 in the save: since 2026-12-20 the Loader takes the pens' defiler off the map as a game with 138 at 0 loads), the pens' defiler's shop... |
| `orderwatch.py SECONDS` | fight_on and whose turn, with each new dice-log line, timed every 10 ms (which came first: a blow or the fight's start). |
| `outfitcycle.py MEMBER SLOT N [SECONDS]` | changes MEMBER's outfit N times and prints the picture store after each. |
| `outfitgame.py OBJECT=OUTFIT[,...]` | the outfit prototype's pictures (prototypes/outfits.py) put into the Loader's copy of SEGOBJEX.GFF, to look at them in the game. |
| `outfitlive.py MEMBER [classes=C1,C2,C3] [slot=SLOT]` | checks the Loader's class outfit live: sets party member MEMBER's three class bytes (sheet +21h, the creation codes: 1 cleric, 6 druid, 9 fighter, 10 gladiator, 11 preserver, 12 psionicist, 13 ranger, 17 thief)... |
| `outfitpose.py OBJECT=FIGURE:OUTFIT:POSE[,...] -- COMMAND [ARGUMENT ...]` | runs the Loader's dresser with party members held in one picture of a class outfit, to look at a single walking or fighting frame in the running game. |
| `pacerec.sh on\|off OUT.mkv` | a recording for docs/steady-pace.gif: pens-after-arena, steady pace on or off, the party walked east and back, recorded at 70 frames a second from the X display (the DOSBox window at 0,0, 320x240) |
| `pagedice.py PIDFILE [MAILBOX]` | the Loader's dice log on the game whose pid is in PIDFILE, which also opens the pages over the paused game when asked, with no click on the panel: `echo map > $WORK/page` opens the world map (`calendar`, `journal`... |
| `paintshots.py GAME OUT [--menu] FIGURE:BUILD[,BUILD...] ...` | the creation screen's big painting (the inventory's, for the classes picked) of each figure and class build, a 320x200 picture of the screen for each, in either game. |
| `panel.sh hide\|show` | the combat log panel (bottom right) hidden or shown, by its frame's pixel at 137,150 in the 320x240 window grab (137,125 in the 320x200 capture; |
| `panelcopies.py DIR` | frames of framegrab.sh (320x240) with copies of the combat log's docked panel left on the map: its stone and well colours counted left of it (x 0-133, rows 130-239) and above it (x 136-319, rows 100-140), more than... |
| `party.py` | each party member's classes and levels, the gladiator flag, the scores the game uses now (the creature record's), and every item with its slot, +0Eh and +0Fh (ability bytes) |
| `passmiss.sh` | in a fight, the party's turns passed through each member's END menu (memberpos.py, E) until a foe misses (the dice log's "-> miss"), then the view dragged and shots taken (missdrag.png, missafter.png). |
| `passn.sh N` | pass N party turns, passuntil.sh's way (a click on the member's figure, the END menu checked by its grey pixels, E). |
| `passto.sh N (PASS_LIMIT tries, default 60)` | pass party turns until member N's: a click above the member's figure opens its END menu (the screen's top-left block changes), then E (END TURN); |
| `passuntil.sh N [MAX]` | pass party turns until member N's: a click ON the figure (memberpos.py), the END menu checked by its grey pixels in a shot (over 1300; |
| `pastblock.py save\|cmp FILE` | the 4 KB past GHOST's block (GHOST_SEG + 885 paragraphs), kept or compared |
| `paths.py` | the same paths as env.sh, for the Python tools |
| `pickdice.py PID` | the dice log (`dsloader dicelog --pid PID`) with a pocket's rolls taken from $WORK/pick.txt, read at each try: "PICK QUIET TALK EXCUSE" (the d100s to pick and to slip away, the caught thief's d20 and which of... |
| `picmove.py DX DY` | move the hand DX, DY screen pixels (xdotool, relative: DOSBox has the mouse) and print how far the game's pointer (DS:A133, game pixels) went. |
| `picpattern.sh WHERE:SCALE:PICTURE ...` | the Loader's display settings (launch.display_lines) tried in a DOSBox of its own, without the game and without the DOSBox lock: a 33-byte program puts a pattern on the game's screen mode (13h, 320x200) and waits. |
| `picstart.sh PICTURE [SCALE] [OUT_DIR]` | the game started with one of the Loader's pictures (plain, scanlines, tv, sharp) in a window SCALE times the game's (default 3), NOT the kit's 320x240 start: pens-after-arena loaded by the pointer (click.py), then... |
| `picstore.py [check\|dump SLOT\|stale]` | the game's picture store (the 1,789,952 bytes (741,376 without the mod) behind memory handle DS:4C33h) as the Loader can reach it (2026-11-09, logs/2026-11-09-picture-store.md). |
| `pixmatch.py X Y R G B [X Y R G B ...]` | exit 0 if every named pixel of a fresh 320x240 window grab is that colour, within 3 a channel and one row up or down. |
| `placefoe.py THING DX DY [MEMBER]` | map thing THING (a foe's combatant number) put DX, DY squares from party member MEMBER (default 1) in memory (DS:669Dh + 20h a thing, in sixteenths): a foe beside a member for a melee test, or two squares off for a... |
| `playsound.py N` | have DSCLOG play sound N from the map's main loop (its header's SOUND_REQ, +1822): a game sound (0-130) or one of the mod's (140, 141). |
| `pocket.sh MEMBER_X MEMBER_Y NAME [PURSE_X]` | one pocket try: U, the thief's portrait on the USE screen (its position), the purse (157,145, a slow press; |
| `pointer.py [walk\|look\|attack [X Y]]` | the map pointer's mode (DS:11B8h: 1 walk, 2 look (the eye: also talk, use), 4 attack; |
| `poolfree.py [SECONDS]` | the game's picture memory (the blocks at DS:8E94h, 8 bytes each: +0 the bytes free in it (dword), +4 its far pointer; |
| `powers.py` | each party member's known psionic powers (selector 2F0h's segment, +77h + member x 22h + power, bits 3-7: known), by name. |
| `probecheck.py` | the check kalprobe.py and ravprobe.py make before they write a probe (issue #1234, 2026-12-21). |
| `profcheck.py LOG...` | a dice log of a proficiency fight (proffight.sh, ravproffight.sh) checked against the game: every attack's HIT or miss against its needed number, and every hit's worked-out damage against the hit points the game took... |
| `profdice.py PIDFILE \| rav SECONDS OUT` | the dice log (of the game whose pid is in PIDFILE, or ravdice.py's of the sequel) with the Options tab's switch for what classes learn by level (dsloader/proficiencies.py) at hand: off while the file $WORK/profoff is... |
| `proffight.sh NAME ROUNDS "MEMBER profset-words" ...` | a fight for what the classes learn by level (dsloader/proficiencies.py): the save fountain-user loaded, its members remade (profset.py), the ambush begun, every foe at 400 hit points and the party healed, fought... |
| `profset.py` | profset.py MEMBER [race=N] [cls=A,B,C] [lv=A,B,C] [kit=N] [halves=N] [hp=N] [psp=MOST[,NOW]] [spec=KIND,...] [enemy=K] [scores=STR,DEX,CON,INT,WIS,CHA] ...: a party member remade in memory for a test of what its... |
| `qsave.py SLOT [NAME] \| load \| state` | ask DSCLOG for a save by the game's own routine (SAVE_REQ, the header's +1886: dsloader/quicksave.py), as the Loader's quick save does, and say what came of it and how long it took (seconds of this machine's clock,... |
| `rackcheck.py` | the slave pens' weapon rack (object 2599; |
| `randout.py N [SEED]` | N random outfit changes for member 0: each time one of its worn items (slot under 12) taken off (slot byte +11h set to 50) or put back, waiting for the Loader's copy of SEGOBJEX.GFF to be written; |
| `ravaudit.py` | DSCLOG2's words of the port audit's rest in the running sequel ($WORK/rav.pid): LOCK_BARRED (the tail's, its offset at the header's +2114: the locks each member failed at its thief level now, as the Loader wrote... |
| `ravburst.sh NAME SECONDS [X Y W H]` | a burst of window grabs of the running Wake of the Ravager ($WORK/rav.pid's DOSBox), as fast as `import` goes (about 15 a second), into $WORK/burst/NAME-NNN.png, then a sheet of up to 24 of them, evenly spaced,... |
| `ravclick.py X Y [left\|right\|none] [PID]` | Wake of the Ravager's click.py: moves the pointer to game pixel X,Y (320x200) by relative moves until the game's own pointer (DS:A109h x, A10Bh y; |
| `ravclick_recomp.py X Y [left\|right\|none]` | ravclick.py's click on Dark Sun Recompiled's Wake of the Ravager ($WORK/dsun.pid): the X pointer moved by absolute moves inside the program's window (its size read with xdotool, any size) until the game's own pointer... |
| `ravclock.py HOUR \| +HOUR` | Wake of the Ravager's clock moved to HOUR (0-23) of its present day, in memory (its GAME_TIME_PTR 9C0Ch and scale 9C0Ah, ravlog's; |
| `ravcopied.py` | which of the Loader's copies the running sequel ($WORK/rav.pid) has opened: DSCLOG2's COPIED word (its header's +146), each bit named from dos/dsclog2.asm's COPIES table (the game file and the copy it was sent to). |
| `ravcreation.py [ROLLS] [RULES] [PID]` | Wake of the Ravager's creation screen checked, the die pressed ROLLS times (default 20; |
| `ravcreation.sh [ROLLS]` | Wake of the Ravager started as the Loader starts it (ravstart.sh, RAV_LOADER=1, to the title menu), CREATE CHARACTERS (160,92), a right-click on the roster's first slot (70,56), NEW (110,57), then ravcreation.py... |
| `ravcreatures.py [OUT] [PID]` | Wake of the Ravager's creature records (31h bytes each, at the far pointer DS:19C9h; |
| `ravdice.py [--all] SECONDS [OUT]` | the Loader's dice log for Wake of the Ravager (dsloader.ravlog.RavDiceLog: the sequel's layout, its memory read only) attached to the running sequel ($WORK/rav.pid), its lines printed (and appended to OUT) as they... |
| `ravds.py [--fuzzy] HEX...` | Shattered Lands data-segment offsets to Wake of the Ravager's: for each SL instruction using the offset (mov/cmp/les/lea... |
| `ravfig.py [0\|1]` | Wake of the Ravager's figure shadows (DSCLOG2's FIGURE SHADOWS) in the running game ($WORK/rav.pid): prints the header's fig_shadows (+1960), the floor passes they were drawn in (+1962), the shadows cast (+1964) and... |
| `ravfight.py` | ravfight.py [state\|begin\|end\|wait N\|until N\|cast X Y LEVELS\|attack\|fight [S]\|tabfight [S]\|shoot [S]]: Wake of the Ravager's fight by its memory. |
| `ravfirst.py` | a sequel party member's wizard spells and psionic powers as the game holds them, and DSCLOG2's first spells' and powers' counts (the running sequel, $WORK/rav.pid; |
| `ravfixes.py [OUT] [--skip=NAME,...]` | a copy of Wake of the Ravager ($RAV, default $WORK/rav) in OUT (default $WORK/ravfix, hard links but for the two files changed and those the game writes) with the mod's bug fixes that carry over unchanged: five of... |
| `ravfoeset.py [INDEX [race=N] [con=N]]` | Wake of the Ravager's foes for a test (memory only, never save after): lists each foe standing (creature side +15h 7, HP +0 above 0; |
| `ravframerate.py SECONDS [X1 Y1 X2 Y2]` | Wake of the Ravager's framerate.py: walks the party back and forth between game points (X1,Y1) and (X2,Y2) (ravclick.py; |
| `ravgo.py [x\|y TARGET]... [PID]` | walk Wake of the Ravager's leader with the arrow keys until its world x (or y) is within 10 of each TARGET in turn (the leader: the party's map object 0-3 on screen; |
| `ravhold.sh [FOLDER]` | a real Hold Person in Wake of the Ravager's first fight (the Draxans' ambush in Tyr), for the held-target rule (DSCLOG2's HELD_HIT, HELD_DAMAGE): ravstart.sh FOLDER (default $WORK/rav; |
| `ravinvfig.py [FIG C1 C2 C3 [RACE]]` | Wake of the Ravager: the creature named $WHO (default Thy, a name's start) its figure (+10h: 0 human man ... |
| `ravitems.py N... [--worn]` | Wake of the Ravager's combatant N's items, as its helper reads them: the item number, type, worn slot (+13h), plus (+16h), power (the word at +10h) and the type's material (+4), flags (+0) and armour byte (+0Bh). |
| `ravitemset.py ITEM TYPE SLOT POWER ...` | a test edit (never saved) of Wake of the Ravager's item ITEM: its type (+0Ah), worn slot (+13h) and power word (+10h; |
| `ravjump.py REGION COL ROW` | a jump for a test to any region of Wake of the Ravager, the way the game itself moves the party there: Reyhan's talk in the Harbinger's Roost (GPL 140, the part a talk runs, from +45) made the script command 5Eh... |
| `ravkeys.py` | R, F10 and Alt in the running sequel ($WORK/rav.pid): DSCLOG2's words for them and the game's. |
| `ravkits.py` | the kits in the running sequel ($WORK/rav.pid; |
| `ravkitsweep.py [N...]` | Wake of the Ravager's creation screen driven for each character of kitspecs.SPECS (or those numbered N), as kitsweep.py does Shattered Lands': from VIEW CHARACTER (the roster's) with a member in slot 1 and slot 2... |
| `ravknow.py SPELL [LEVEL]` | a test edit (never saved): Wake of the Ravager's first party member (Ar'anda in the opening party; |
| `ravlevel.py` | the level cap by XP in the running sequel ($WORK/rav.pid; |
| `ravload.sh NAME [FOLDER]` | Wake of the Ravager from the save in saves/NAME (SAVE01.SAV, CHARSAVE.GFF, DARKSAVE.GFF copied into FOLDER, default $WORK/rav, as slot 1), started as the Loader starts it (RAV_LOADER=1; |
| `ravload_recomp.sh NAME [FOLDER]` | ravload.sh's run on Dark Sun Recompiled ($DSUN, its build/ds2o: Wake of the Ravager with the mod) instead of DOSBox, for comparing the two. |
| `ravloot.py` | looting with T, selling with S and M/U/I in the running sequel ($WORK/rav.pid): DSCLOG2's LOOT_KEY and SELL_KEY fields (its header's +1846 to +1859, DSCLOG's), the shop loop's passes and OVERHEAD (from `nasm -l`'s... |
| `ravmem.py` | ravmem.py [hp=M:V] [psp=M:V] [status=M:V] [int=M:V] [slots=M:L:N] [wslots=M:L:N] [hit=M:0]: Wake of the Ravager's party for a rest or spell test, setmem.py's twin (the running sequel, $WORK/rav.pid). |
| `ravmsgtime.py X Y [SECS]` | how long Wake of the Ravager's message box stays: clicks game X,Y (ravclick.py) and times DSCLOG2's msg_waiting (the box's wait) and the box on screen (pixels in BBOX, root-window x1,y1,x2,y2, default the middle of a... |
| `ravmulticlass.py [RACE...]` | Wake of the Ravager's creation screen asked, race by race, which classes and multiclass combinations it lets a character take (the screen open, as ravcreation.sh gets it, the dice log not needed). |
| `ravplay.py SECONDS STAGE OUT [TAG]` | a late fight of the running sequel played to its end, for how hard it is (RESEARCH-RAVAGER.md, "How hard is a late fight?"): its talk pressed on, ravstage.py's party of STAGE full as round 1 starts, then Computer... |
| `ravprobe.py HEX` | a script probe for a test in Wake of the Ravager: Reyhan's talk (GPL 140 from +45, ravjump.py's place, in the Loader's obsidian-edition/dos/GPLDAT2.GFF) replaced by the script commands HEX, then return and exit. |
| `ravproffight.sh NAME ROUNDS "MEMBER profset-words" ...` | proffight.sh's twin in Wake of the Ravager: the save ravager-after-ambush loaded, its members remade, the party put among the Draxans of the soldiers' house (startat.py --rav 0x32 94 8), every foe at 400 hit points,... |
| `ravquick.py` | the quick saves in the running sequel ($WORK/rav.pid): DSCLOG2's QUICK SAVES (its header's +1904 on, MAIN_TICKS at +260) and the game's words the Loader writes for them. |
| `ravray.py` | choose the ray of Prismatic Spray in the running sequel ($WORK/rav.pid), for a test of each one. |
| `ravring.py OUT SECONDS [PID]` | follows Wake of the Ravager's helper (DSCLOG2, header "DSCLOGR1") and appends every new ring entry (192 bytes, DSCLOG's ENTRY LAYOUT) to OUT as a hex line, polling 5 times a second, for SECONDS. |
| `ravroute.py TX TY [PID]` | walk Wake of the Ravager's leader to world position TX, TY over any distance: a path found from the leader's feet on the game's live walk grid (the far pointer DS:0538h, 128 squares a row, one byte a 16-pixel square:... |
| `ravscare.sh [FOLDER]` | Scare in Wake of the Ravager's first fight (the Draxans' ambush in Tyr), for the saving throw's fixes: ravstart.sh FOLDER (default $WORK/rav; |
| `ravsetitem.py ITEM OBJ[:PLUS[:SLOT[:COUNT]]] [ITEM OBJ... ...]` | a test edit (never saved) in the running sequel ($WORK/rav.pid): item ITEM (ravitems.py's numbers) made object OBJ's own item record from the Loader's copy of OBJEX.GFF (obsidian-edition/dos/OBJEX2.GFF), its plus... |
| `ravshop.py CMD ...` | Wake of the Ravager's shops and scrolls for a test (run from playtest/; |
| `ravsites.py [NAME...]` | where Shattered Lands' patch sites (dsloader.gamepatch.PATCHES) are in Wake of the Ravager's DSUN.EXE, by likeness: SL's 64 bytes round each site (the patch's own bytes left out) scored against every place in WotR's... |
| `ravsound.py N...` | have DSCLOG2 play sound N from the sequel's map main loop (its header's SOUND_REQ, +1822, as playsound.py does DSCLOG's): one of the sequel's own (0-139: PLAY_SOUND plays no other) or one of the mod's by Shattered... |
| `ravspecs.py [MEMBER...\|check]` | the weapon specs of the running sequel's party and DSCLOG2's WEAPON PICKS' counts, read only. |
| `ravstage.py STAGE [hp]` | the party of `ravager-roost` in the running sequel ($WORK/rav.pid) at a later stage of the story: pyramid (Raenika's garden), volcano, crypt or end (the Lord Warrior). |
| `ravstart.sh [FOLDER]` | Wake of the Ravager in DOSBox (GOG's settings, sound off), from FOLDER (default $WORK/rav; |
| `ravstore.py [roll\|gear]` | STORE and RECALL and the fuller starting gear in the running sequel ($WORK/rav.pid). |
| `ravtab.py` | the state of choosing an enemy with Tab in the running sequel ($WORK/rav.pid; |
| `ravtail.py` | DSCLOG2's parts in the running sequel ($WORK/rav.pid): its segment (the INT F5h vector's), the tail's segment the helper set at its header's +1834 (it must be the segment + TAIL_PARAS, +1836) and the tail's signature... |
| `ravtext.py [N]` | Wake of the Ravager's text buffer (DSCLOG2's TEXT, sites 93 and 94): the last N records (default 40) the dialogue window's input and the message box left in it (kind 0 a reply, 1 a portrait and its number, 2 text, 3... |
| `ravthief.py [MEMBER] [PID]` | Wake of the Ravager's own thief-skill routine (its DSUN.EXE 8C647h, SL's 8023Bh) run in an emulator (unicorn) on the running game's memory, for party member MEMBER (default 0), once with the game's list of slots that... |
| `ravtone.py [warm\|neutral\|show] [FLAG]` | (builds of 2026-11-22 only) Wake of the Ravager wall shadows' tone (DSCLOG2's WS_GAIN, header + 5F8Bh) swapped in guest memory, DARK made again; |
| `ravtypes.py TYPE...` | the running sequel's ($WORK/rav.pid) item type records, raw and read: the flags (+0, kits.py's bits: 01h melee, 02h missile, 04h a shield, 10h thrown; |
| `ravweights.py [N...] [--str N=S]` | Wake of the Ravager's item weights as the running game has them: the type table's +2 byte (DS:19CDh, 15 bytes a type) for each item combatant N carries (default 0-3), their total, the creature's STR (+19h, the index... |
| `ravwhere.py COLUMN ROW [SQUARES]` | everything on Wake of the Ravager's map now ($WORK/rav.pid) within SQUARES (default 4) of a map square: its place in the game's list, the top left of its picture (x, y), the square of its feet, and its object number. |
| `ravxfer_check.py SAVE.SAV [SAVE.SAV...]` | the Loader's party transfer (dsloader/ravtransfer.py) set against SSI's own (CHARTRAN.EXE, through chartran.sh) on each Shattered Lands save: every roster chunk the two write (CHAR, CACT, SPST, PSST, PSIN) compared,... |
| `rec.py [FIRST LAST]` | the combat records (58 bytes) of creatures FIRST to LAST (default the party, 0-3), hex from +10h, to find a field by comparing what the screen shows |
| `regionmap.py [--rav] [--grid] [--walls] REGION\|all OUT` | a picture of a whole region straight from the game's files, with no game running (mapshot.py needs the party there): the ground, the walls and every object the region file places, one map unit a pixel (2048 x 1568,... |
| `restalarm.sh` | in the fire room (toalarm.sh), rest at the ring (map 1931, 856) with the look pointer until Kurzak calls, then wait there till his patience runs out: the alarm, and a fight with the guards. |
| `restfixmem.py [check\|fix\|undo]` | the rest routine's pass 2 (DSUN.EXE 8066Dh, overlay 5E8h) in the overlay buffer, if loaded: `check` says which version is there (the game's: the effects read before the free cures; |
| `resthere.sh X Y` | rest at the fire ring at screen X Y in Shattered Lands (ringrest.sh's steps for any ring: the eye, a slow press, the walk arrow back, about 8 s). |
| `restvars.py [--rav]` | the rest pass's bytes in the running helper, after a rest (DSCLOG's, or with --rav DSCLOG2's in the running sequel, $WORK/rav.pid): rp_level (each member's casting level in the pass: a priest's level, a ranger's... |
| `ringall.py [N \| all \| still \| clear] [KIND]` | for measuring the rings' cost (framerate.py): a ring (DSCLOG's RING_TAB, kind 1) under every one of the game's things on the screen now, whatever it is (N: under the N nearest the screen's middle; |
| `ringrest.sh` | rest at the fire room's ring in pens-fire-count4 (camera 1728,768: the ring at screen 203,88): the eye, a slow press on the ring, the walk arrow back (2026-11-09). |
| `rolog.py [--d20]` | a read-only dice log beside the session's own Loader (2026-11-08). |
| `route.py TX TY` | walk the party's leader to map position TX, TY over any distance: a path found on the region's walkability grid as the game has it now (live.py's live_map, DS:0556h; |
| `savediff.py A.SAV B.SAV [-v]` | two saves (or any two GFF files) compared chunk by chunk (dsloader/gff.py's read_gff): the chunks only one has, and for each chunk both have that differs, its size in each and how many bytes differ (with -v, the... |
| `scroll.py DX DY` | drag the map view with the middle mouse button by DX, DY game pixels (the user's advice, 2026-11-01): the way to see past walls, where the view won't scroll by itself. |
| `scrolltest.py [shinobi] [give]` | member 0 made an 8th-level Shinobi (memory only: never save after) and the defilers' scrolls (defilerscrolls.scroll) given to members 0 and 2. |
| `scwatch.py [SECONDS]` | DSCLOG's shadow cache (SHADOW CACHE, the far block's FAR_SC: SC_SLOTS slots) watched while the game runs, every second: the slots filled (a slot's first word not 0), the next to fill (SC_NEXT), and how many times the... |
| `sellsound.py` | on a shop's screen (openshop.sh), S and TAKE IT as selltime.py, then the purse's sound followed: SOUND_REQ (+1822) asked and played (FFFFh again) while the shop's screen is still up (DS:11B2h 1), or not... |
| `selltime.py` | on a shop's screen (openshop.sh), S pressed and TAKE IT clicked, timing the Loader's answers to each (SB_OFFER, then SB_TAKE to SB_DONE), on DOSBox or the recompiled program (logs/2026-12-07-loot-sell-pause.md). |
| `session.py start\|stop PIDFILE [COMMAND ...]` | manage processes started by the playtest kit. |
| `setarrows.py MEMBER N` | the member's quiver stack's count made N, in memory (never save after; |
| `setcount.py [N]` | read (and with N, write) the arena's visit count, the game's number 12 (4: the next trip is Scar's). |
| `setitem.py ITEM TYPE\|obj=N\|rec=HEX` | makes item ITEM (its number in the item table) a plain item of type TYPE in memory. |
| `setmem.py [hp=M:V psp=M:V status=M:V ruleshi=+N\|-N power=M:P slots=M:L:N]` | the party's HP, PSP and status (creature +0, +2, +1Ch), DSCLOG's rules_hi (the header's +270: +N sets bits, -N clears them; |
| `setpic.py THING PICTURE` | a map thing drawn with another walking picture (memory only, never save) |
| `setup_game.sh` | the game for testing, in $GAME: the GOG installer extracted with innoextract. |
| `setup_guide.sh` | the owner's walkthroughs made searchable. |
| `setup_ravager.sh` | Wake of the Ravager, the sequel, for comparing with Shattered Lands (its code, data and README), in $RAV (default $WORK/rav): the owner's GOG installer, extracted with innoextract. |
| `shadowsw.py [0\|1]` | DSCLOG's figures' shadows switch (shadows_on, its header +220) read, or set: 0 for a picture without shadows (docs/shadows.png's left half), 1 back. |
| `sheetbyte.py MEMBER OFFSET [VALUE\|orVALUE]` | party member MEMBER's character sheet byte at OFFSET read, or set (orVALUE ORs bits in), with its three classes printed. |
| `sheetedit.py MEMBER [levelN=V] [flags\|=V] [flags=V]` | show (and change) party member MEMBER's character sheet: its three classes and levels and its class flags word (+12h; |
| `sheetinfo.py` | each party member's name, classes, levels, race, kits and weapon specs (by name), status (0 New) |
| `sheetscore.py MEMBER [lv=N] [str= dex= con= int= wis= cha=]` | the sheet's first level (+24h) and the creature record's scores (+22h on: what the game's DUAL window reads), then race, classes, levels, alignment and scores. |
| `shot.sh OUT.png` | a screenshot of the game (DOSBox's own capture, Ctrl+F5: the 320x200 picture) |
| `shotinfo.py` | the camera, member 2's map and screen place, whose turn it is, and each foe on the screen with its place and distance (for a shot: click about 10 pixels above the foe's feet). |
| `shut.py` | Pehtucl's chest (object 1568) given the shut type (pehtuclchest.SHUT_TYPE, 67h) in memory, as a new game makes it: the pens-new-chest save's chest was made before the shut type. |
| `simloot.py THING` | T on map thing THING (a body: bodyitems.py lists them) without its window, as DSCLOG's LOOT_KEY counts it (LOOT_THING, LOOT_MODE 0, LOOT_SEQ + 1), for the dice log to loot it: a test where clicking is awkward. |
| `slmsgwatch.py` | Shattered Lands' message box timed: polls its countdown, DS:4938h (10,000 passes of the box's event loop, set as it opens, 0 as it closes; |
| `slotcheck.py [LABEL]` | every map thing with a picture slot (+0Fh) finds its own picture's number in that slot (+18h, the walking picture, or +18h + 1 for its fighting one), and every wall's slot is taken. |
| `slotcount.py [LABEL]` | one line: the leader's place, the game's picture slots taken (of 300), the store's end (of 1,789,952 with the mod), how many are in memory and STALE, and with DSCLOG's PIC_REUSE how many slots it has reused. |
| `soundheard.py [--rav] [--dosbox] RAW START END N...` | which of Shattered Lands' own sounds N (--rav: Wake of the Ravager's) are in a recording of Recompiled (PT_AUDIO=RAW, 16-bit stereo at 49,716 Hz; |
| `soundlevels.py [--sequel] [--pid PID] [--rate HZ] [--gap S] N...` | play each sound N and print how loud it came out in the recording PT_AUDIO names (start.sh's, ravstart.sh's, start_recomp.sh's or ravload_recomp.sh's): the loudest sample, the loudest 400 ms RMS in dBFS and the... |
| `soundmatch.py RAW START END WAV...` | in DOSBox's recorded output (RAW: 16-bit stereo at 44100 Hz, from start.sh with PT_AUDIO set; |
| `soundsides.py WAV LOG` | on Recompiled: each sound of a fight against its place in the picture, right over left in dB, as it should be and as recorded ([how](RESEARCH-PICTURES.md#sounds)) |
| `specset.py MEMBER KIND...` | party member MEMBER's weapon specs made KIND... |
| `spellsetup.py [MEMBER=LEVEL ...] [hp=N] [SPELL ...]` | teaches each MEMBER the spells, fills its slots and sets its casting classes to LEVEL, in memory (never save after). |
| `squarecost.py LEGS COL1 ROW COL2 [POINTS]` | what a walk costs in a fight, for the squares in reach: on a party member's turn it walks the member along row ROW between columns COL1 and COL2, LEGS times, its points set to POINTS (250) before each leg (a test's... |
| `squaresweep.py POINTS [all\|edge\|out][here] [MAX]` | the Loader's squares in reach (dsloader/squares.py) against the game, on a party member's turn in a fight, from where its turn began. |
| `squarewalk.py COL ROW [POINTS]` | on a party member's turn in a fight, click the middle of walk-map square COL,ROW with whatever pointer is up (pointer.py walk first) and say where the member stopped and what movement it has left. |
| `stagetalk.py sl\|rav SCRIPT FROM TO FACE [REPLY...]` | a talk page of a game's own scripts as the hex for startat.py's --run, to see it in the talk box from any save, with no person to find: a short line, a click, then the words that the game's own GPLDATA.GFF has in... |
| `stallwatch.py SECONDS` | on the recompiled program, its status record (F000:FF40: the window's clock, the game's functions entered) read every millisecond for SECONDS, saying when either stood still over 0.1 s: a stall seen. |
| `start.sh` | Xvfb :55, the Loader's patched game in DOSBox as the Loader starts it (the repository's current code: rebuild = restart), and the Loader's dice log ($WORK/dice.txt). |
| `start_dosboxx.sh DOSBOX-X [name=value ...]` | the mod in DOSBox-X (the Options tab's other engine: dsloader/dosboxx.py), a game of its own beside the shared one, for the kit's tools. |
| `start_recomp.sh` | the game on Dark Sun Recompiled ($DSUN, its build of the mod) instead of DOSBox, with the Loader's patched game prepared as start.sh does and the dice log attached. |
| `start_stock.sh [GAMEDIR]` | the stock game (no Loader, no dice log) in plain DOSBox on :55, from GAMEDIR (default $WORK/darkfix-inst: a copy of inst with OpenDS's darkfix applied by darkfix_apply.py). |
| `startat.py AREA [COL ROW]` | start the party here, for a test: the party moved to any area and square of the running game, from any save, in Shattered Lands or Wake of the Ravager (--rav), DOSBox or Recompiled, with no talk to click and no... |
| `state.py` | one line of the game's state: fight (fight_on, whose turn), region, the leader's map position, the camera, and the flags named on the command line (state.py 11 505) |
| `stepfight.sh` | from the arena gate, clicks south until the fight is on (topartyfight.sh's last loop) |
| `storefill.py [rav] [LEFT \| --table N]` | how full the game's picture store is, and with LEFT, filled at once but for LEFT bytes of what the original game gives it, as a fight with a hundred spells fills it: one slot of the picture table (cachelist.py) more,... |
| `swapline.py [MATCH TEXT]` | reads DSCLOG's text swap (the arena ring's line, ring.py) in the running game, or sets it to show TEXT for the next dialogue line starting with MATCH (memory only). |
| `symread.py` | Read DSCLOG variables by name in the running game: `python3 symread.py NAME [NAME...]` (each's first 4 bytes, hex), from a symbol map of obsidian-edition/dos/dsclog.asm as built (the tree's DSCLOG.EXE). |
| `tabhit.sh [TABS [nohit]]` | the chance to hit before the swing against the swing itself. |
| `talkface.sh NAME AREA X Y` | someone's talk window as a picture, and what the talk log made of it: the party put two squares from the person at map X, Y (the layout's "at"), the look pointer on them, the lips clicked, $WORK/talk-NAME.png, and... |
| `talkpick.py WHAT...` | works an open talk of Shattered Lands by its words. |
| `teleport.py X Y CX CY` | the party (map objects 0-3) put at map X, Y and the camera at CX, CY, in memory (DS:669Dh + 32n, DS:1178h); |
| `textfilm.py` | film a fight on Dark Sun Recompiled's wide view and count, frame by frame, how much of each name over a figure ("Miss", a spell's name, a charge, the chance to hit) is on the screen. |
| `thief.py MEMBER LEVEL \| MEMBER off` | a party member made a thief of LEVEL in memory (class 17 in a free class place of the sheet, its level, the thief flag 400h), or no thief (off). |
| `thingkinds.py [--rav] [X Y RADIUS]` | the map's things drawn like figures (their draw entry's flag 4) with their kind in the game's things table (3 bytes a thing: kind, index; |
| `thingsfree.py [LABEL]` | the game's dynamic things (objects 320-519, handed out from a free list). |
| `tilesheet.py` | what the game's page of ground pictures holds now, 20 to a row: the region's TILE numbers, "-" for a place with none of them. |
| `toalarm.sh` | from pens-after-scar to the fire room (1896, 856), through Kurzak's entryway and the east passage. |
| `toarena.sh` | after Kurzak's call, from the fire room: up to the arena (route.py through his entryway, his stop, the corridor at y 408), then a click into the gap south of (1816, 408): "Enter the arena?" (answer Y yourself) |
| `tofight.sh N` | fountain-user loaded, Ester's arrows made N, the ambush started, every foe Paralyzed, and on to Ester's turn (logs/2026-11-14-quiver-turn.md). |
| `topartyfight.sh` | a fresh DOSBox at its title: START GAME, through the opening show fight, the party gathered (6), the panel hidden (L), stepped forward until the arena fight is on; |
| `toturn.sh N` | the party's turns played until member N's (state.py's turn): Tab + Return for each member, and E when the same member's turn is still up after that (no Move left: its END menu, wherever the game puts it, waits; |
| `turnsetup.py MEMBER LEVEL [COMBATANT=HD ...]` | memory only, never save after (2026-11-09). |
| `turnwatch.py MEMBER SECONDS` | polls whose turn it is and the member's turn bytes every 5 ms, printing each change with its time. |
| `underpointer.py X Y` | which map things a click at game pixel X,Y (320x200) would find, by the box test of the game's finder (DSUN.EXE 28852h: the draw list, far pointer DS:6690h, walked from its last entry; |
| `unlist.py THING \| --restore` | take map thing THING's entries out of the game's draw list (Shattered Lands' far pointer DS:6690h, count DS:1F72h; |
| `untilturn.sh NAME` | play party turns (Tab + Return) until NAME's turn comes, messages clicked away. |
| `usable.py [all]` | what the Loader would mark as usable while Alt is held (dsloader/usable.py): each thing's number, kind, name, map place and screen place, those in the view only unless "all"; |
| `viewmatch.py AREA SHOT.png... [--rav] [--game FOLDER] [--recomp] [--view WxH]` | pictures of the game's window laid over the area editor's picture of the same map, to see whether the game draws the ground (its shade above all) as the editor shows it. |
| `viewto.py X Y` | drag the view (scroll.py, the middle button) until map point X, Y is near the screen's centre, so a far spot can be clicked. |
| `volbytes.py [--sequel] [ROSTER.GFF ...]` | the games' volume bytes. With no file, the running game's: Shattered Lands' music volume, sound effect volume (0-127) and music bar's top (DS:232Eh, 232Fh, 2330h) and its sound and music switches (the words at... |
| `walkfilm.py` | every walk and blow of the foes in a fight that is on, played by hand in the same order each time and filmed, so that two builds can be set side by side (Dark Sun Recompiled, wide view). |
| `walkprobe.py N X Y DIR [SECS]` | a click at screen X, Y (game pixels), then for SECS seconds (default 6) as often as it can, a sample of the walk. |
| `walktime.py N X Y [DIR]` | a click at screen X, Y (game pixels), then party member N's map position every 50 ms until it has stood still for 1.5 s: each step's time (the walking pace), and with DIR a window grab at each step (DIR/wNN.png) |
| `walkto.py TX TY [TRIES]` | walk the party's leader to map position TX, TY (16ths of a square, as party_position) with left clicks on the map in Walk mode (the plain arrow pointer; |
| `wallshade.py` | Work out the walls' shade for the Wake of the Ravager areas that have none, and write it where DSCLOG2's WALL SHADOWS and the area editor read it (obsidian-edition/dos/wall_shade.inc). |
| `wearlight.py MEMBER [OBJECT [SLOT]]` | MEMBER wears a light, in memory (never save after): 2752 a lantern (the default), 2758 a lantern of continual light, both in the lantern square (55); |
| `whereis.py [NAME]` | every creature on the map now with its thing number, creature number, map position (x, y in map units, as route.py and viewto.py take them) and object number, NAME keeping only the names that hold it (any case). |
| `whoinfront.py SECONDS [--rav]` | the running game's draw list read again and again: do two figures on one spot (the same row, column and height) ever change places in it while they stay there? Prints each pair and how often it did. |
| `widedice.py` | the dice log, publishing the Loader's wide sheet files (widesheet.py: the party file, with the class lines and the bite/claw THAC0, and the item file) for a program the kit started, as the Loader's launch does. |
