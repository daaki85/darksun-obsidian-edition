# Research recipes: the game's code and other targets

Part of the playtest guide's [research recipes](RESEARCH.md) (read the startup procedure of
[PLAYTESTING.md](PLAYTESTING.md#startup-procedure) before any in-game test). Tools: [TOOLS.md](TOOLS.md).
The game's scripts and code, the unchanged game, a game in DOSBox-X and the engine inside, and the recompiled program as the target.

## Scripts and the game's code

**A script's IF and ELSE** (both games, Wake's DSUN.EXE DA47h, DAA2h and E02Eh; 2026-12-27,
[log](logs/2026-12-27-wake-quest-repeats.md)). An IF jumps on the whole test, but keeps only its low byte for the ELSE. Coming back
from another script clears every local flag, number and text ([log](logs/2026-12-27-talks-keep-place.md)): set what the talk still reads again
after an award. Wake keeps them where the call stands between `34 (29, ...)` and `34 (30, ...)`, as 197 of its 797 calls
into another script do ([log](logs/2026-12-27-runner-eggs-and-asquir.md)). Shattered Lands has no such pair.
After a true test of 256, 512 and so on, both halves run, so write `(n & 512) != 0`. A true test from a plain `& 128` is
safe. An ENDIF with no IF drops the nesting below 0 and the game ends the script: a repair that takes a TEST and its IF
takes the ENDIF too. A call keeps the nesting, so a return inside an IF is fine. `tests/test_quest_repairs.py` runs talks
by these rules.

- **What is under the pointer** (logs/2026-11-18-hit-chance-hover.md): **DS:0BCBh** is the thing
  the game last found under its pointer on the map (FFFFh: none), from the finder a click uses
  (25B52h: the front figure with a pixel there); the routine that keeps it (1E126h) lights the
  thing up, the one lit in DS:0BD1h, and puts that one back in DS:0BCBh for a pass after the
  pointer has moved on. DS:0BC9h is 1 with the map up and 2 with a menu (the END menu too), a
  window or a talk; DS:11B8h the pointer's mode (1 walk, 2 look, 4 attack; the game puts the walk
  arrow back as each member's turn begins). A map thing's picture box: left at +3, top at +5 less
  the signed byte +0Dh, width +12h, height +13h of its record (DS:6694h + 32 x thing).
- **A floating label taken off in a still scene comes back** a frame after DSCLOG erases it, until
  the view is drawn again (window grabs every 30 ms count its ink: `import -window`, the pixels
  near the label's colour). The Loader asks for the view again itself now (`Labels.took_off`); a
  test that writes a slot by hand must do the same (`shadows.redraw(gd, hdr)`).

- **The docs' code addresses (5883Ah and the like) are DSUN.EXE file offsets**, the patches'
  (`gamepatch.Patch`'s offset), not linear addresses in memory: most of the fight code is an
  overlay, so memory there reads zeros or other code. Disassemble the file (capstone, 16-bit, the
  offset as the address: near jumps and calls come out right within a routine); a near call's
  target is offset + 3 + rel16. Far calls in it carry relocations: leave their bytes where they are
  in a patch. A new hook needs no vector of its own: a site (`gamepatch._site`, DSCLOG's `site`
  table, in order) on VEC_CR_SPELLS; a site replacing a compare puts its flags into the INT's frame
  (`ammo_turn`). (logs/2026-11-14-quiver-turn.md)
- **An overlay's segment immediates are fixed up too** (logs/2026-11-29-enhanced-bug-fixes.md): a
  `mov ax,480h` in an overlay is rewritten with the real segment as the overlay loads, at the byte
  where the program had it. A patch that moves one leaves the fix-up landing on other bytes (the
  sequel's talk froze at its menu, 883A0h). A patch may move DS offsets, never a segment word.
- **Enhanced's names onto DSUN.EXE** (reports/enhanced-kept-bugs-2026-11-29.md): their `exe 0x...` is a
  file offset; their `sub_...` a load address. A far call reaches an overlay by its selector: the word
  at the selector table (segment 4137h) is the stub's segment; the stub starts `CD 3F`, its dword at +4
  plus 52EA0h + 10h is the overlay's code in the file, and its entries (`CD 3F off16 00`) at +20h, 5 bytes each.
- **The free attack's "may react" mark** (348h:231h + combat index) is set only at 59201h, from the
  computer's turn end (57F1Fh) when the creature still has its attack, and cleared at each round's start
  (5778Bh) and after a free attack: a test of the free attack wants a foe that ends its turn beside a
  member without attacking (a ranged foe never does).

- **The arena's flags and numbers can't be set from outside**: the pointers at DS:1352h and 1356h
  stay null in the arena even while a script waits on a message, so a poller never finds them. To
  test a script's branch there, build a copy of the scripts with the test forced (edit the module,
  run `start.sh`, which writes `dos/GPLDATA.GFF`, then put the module back) and note the forced test in the log.
- **Setting the arena's visit count**: in the pens the game's numbers have a place in memory;
  number 12 is the count (4: the next trip is Scar's; 5 and up the everyday speech, or the
  champions' after Scar's death in the arena). Write it at the far pointer DS:1356h + 2 x 12:
  **`setcount.py [N]`** reads it and, with N, writes it.
- **Reading a value inside a script**: a test build whose repair PRINTs (4Fh, 98) a field prints
  nothing for a number; print a marker string under an IF per guess instead (TEST field == N, IF,
  PRINT " aN", ENDIF; the IF's address in `relocate`). Keep such a probe small: one of about 200
  tests (some 5 KB of detour) ran nothing at all, nor did 100 reading fields 72,n. Item fields seen:
  72 = the item's +00h (its kind, minus its object), 85 = its slot (+11h); no field 0-99, nor
  72,0-99, gave its type.
- **Bodies go as the party leaves an area** (logs/2026-12-04-kreen-bodies-cleared.md): the area change
  (DSUN.EXE 69487h) first runs 69DA2h, which deletes every thing of object -1101 (the Dead Body) among
  the first 320 whose +0 & 7 is below 6 (the finder A0:0922h: the next thing of an object from an index,
  140h when none is left; the delete B8:0909h, the thing's +1 word); the mod's patch takes -2666 (the
  thri-kreen's body), -4231 (a golem's rubble) and -5796 (a braxat's body) too. Nothing clears bodies between an arena visit's bouts. An area's kept things are
  in `DARKRUN.GFF`'s SAVE chunks (the arena's own SAVE 2527, 8400 bytes: count the object words there).
- **Calls into an overlay**: a far call's segment word is a selector, an offset into the table at
  segment 4137h (file 46770h), whose word is the stub's segment; the stub's entries (`CD 3F off16 00`)
  are 5 bytes each from +20h, so the entry a call names is (offset - 20h) / 5. A routine's callers from
  inside its own overlay are near calls ("push cs / call"): search the overlay's code for the E8 whose
  target is the routine.
- **A far call that loads another overlay leaves the overlay manager's stub as its way back** (`CD 3F`, the saved IP, a file offset): a hook that asks
  who called must know that form too, and a routine reached through its far wrapper has one frame more between it and the caller. An emulator's test
  that builds the frames by hand misses both.
- **The game's command table** is words at DS:00C0h + 2 x command, the handlers in segment 5DFh
  (the dispatcher at linear 5FE9h, `call [bx+0C0h]`): dump memory with live.py (`gd.guest.read(0,
  0xA0000)`) and `ndisasm -b16 -o OFF`. 41h (5DF:1895h) stores its value, an object's number (or a
  kind, looked up), in 3923:361h (object 2Ch); 49h (5DF:140Ah), the item loop, copies each item into
  one scratch object (2Bh, 3923:35Fh).
- **The pens' master script and named routines**: `KIND='MAS ' dec.py 29 0 140` decodes the pens'
  master script; GPLI 1 is the index of named routines (id, offset, script: 2-byte words).
- **The triggers in memory** (which things have a talk, attack, look, use or use-with script: found
  2026-11-16, logs/2026-11-17-show-usable.md): one table of 13-byte records at the far pointer
  DS:42CCh (+0 the place in the script, +2 the script, +4 the object's id, the number negated as
  the scripts write it, +6 a use-with's other id, +0Bh the next record's index, FFFFh the last),
  the lists' heads words in segment 377Eh plus the load segment (+0Fh talk, +11h attack, +13h
  look, +15h use, +17h use with; +05h the one-square triggers, +09h the boxes). DSUN.EXE 967Ah is the game's own
  "what can be done with this thing" (bits 4 talk, 2 attack, 8 look, 10h use, 20h use with). A
  thing's id: an item record's first word, a creature record's +6. `dsloader.usable.triggers(gd)`
  reads the lists; `usable.py` prints what the Loader would mark.
- **Finding a table in memory from the scripts' numbers**: search the game's memory
  (`g.read(0, 0x110000)`) for one record's words near each other (a trigger's place, script and
  object from the MAS script), print the neighbourhood in the record's size, then look for a far
  pointer to its start in the data segment and for the code that uses that pointer (capstone over
  DSUN.EXE: the image starts at file 5400h; the relocation table gives every use of a segment).
  **Never name a scratch script after a module of Python's** (`dis.py`, `types.py`: capstone and
  live.py then import the script instead, "partially initialized module").
- **The draw list's three sorts of entry** (`drawlist.py all`): things 0-519 that are creatures or
  items; things 0-519 of kind 0 (drawn, no record: the pens' banners and braziers); and numbers
  past 519 (the region's own scenery: 55135...). DSCLOG's rings and labels take the first two
  only. The list holds the whole region (415 entries in the pens), not the view.
- **The inventory's input** (for anyone trying a click there by hand): the game takes clicks from
  its queue of events, never INT 33h's position; what was tried is in [HISTORY.md](HISTORY.md#the-inventorys-input).

- **The scenes' player** (logs/2026-11-29-splash-click.md): the intro and every scene are a
  script run by an interpreter (91D..92221h, 128 opcodes through `cs:[bx+512h]` at 91F48h), which
  calls the step's check (929F5h: one event from the game's queue; DSCLOG's CINE_STEP) after each
  opcode; a 0 from an opcode or the check ends the scene. Its wait opcode (927A1h) counts BX of the
  game's ticks and asks nothing between them, so the SSI logo's 5-second hold ignored a click and a
  key until its end; DSCLOG's CINE_WAIT now makes each tick a step for the mouse. **The grey screen
  after the logos are skipped** (about 5 s before the main menu, the stock game's too) is the music
  changing: 1FB12h asks the music driver (35D1:265h) with 1388h (5000) when the song changes, and
  the game waits in 3B440h (a loop on the timer's count) for the old song's fade (the mod's
  `music_fade` makes it 1 second; Ravager's script command for it does nothing). **The music's volume and branches**
  (logs/2026-12-15-preserver-quirks.md, `musicwatch.py`): the driver's volume is at load + 3931h:2AEh (its
  set-volume 3B11Ah keeps 0-100), the game menu's MUSIC volume DS:232Eh, the switch DS:11AAh (the menu's note;
  F4 sent by xdotool did nothing), a music device present DS:1162h; a fight's start raises the volume by 15
  (571B1h) and its end (57298h) gives back the menu's (the mod's fix). The branch asked of the driver (37BC:0
  in memory) is at load + 3931h:2C8h, the scripts' latch DS:0D9Ah (62FD9h); the fight's end asks for branch 1
  at 63004h when the latch isn't 1, and the fight's own level (62F2Ah) goes to the latch too since
  `fight_music_ends` (2026-12-24: [the Isles' songs](logs/2026-12-24-isles-draj-songs.md)). Finding where a
  wait is: the freeze report's TICKS (`dsloader.freeze.ticks` on the live memory, DSCLOG's header by
  its signature: works from the first logo, before the game's DS can be found); an overlay's
  CS:IP is the overlay buffer's (DC60h and up), so match its bytes in DSUN.EXE with the relocated
  segment words put back (less the load segment, 1A2h here). **A Recompiled freeze report played again
  in DOSBox** (logs/2026-12-07-freeze-empty-item-list.md): load the zip's newest save, do what froze,
  and if `qsave.py state`'s main_ticks stands still, run `freeze.report_text(g.read, hdr, ds, ...)` with
  `freeze._watch` on the live memory (live.py's `g`, `ds`; `freeze.find_header` on a read of the first
  1 MB): DOSBox's timer notes are the code running, unlike Recompiled's. A loop's frames then read from
  the stack (SS = DS) by their saved BPs; the things table is load + 3972h:0C36h (3 bytes each).

**How far the map numbers go** (2026-12-23, [log](logs/2026-12-23-more-map-numbers.md)): the program loads people and things
for areas up to 98 (`cmp` with 63h: Shattered Lands 24C80h, the sequel 8925Dh); 45 and 69 are the ends of the games' own
areas. The numbers past them are `areas.PAST`, which the helpers' lists of region files hold too. A region file not in a helper's list ends the game with
return code 1, and so does a save made on a map that is gone. An area's saved things go by its number, whatever map is there now.
**The scripts' long numbers** (kinds 0Ah and 8Ah; same log): 20 of 32 bits at the far pointer 2C0h:343h, the sequel's 2E8h:343h, kept in
`SAVE` 31 and 32. Only scripts read or write them. 7 to 17 are free in Shattered Lands, 16 and 17 in the sequel (18 and 19 are the Loader's in both), and every bit works in a script's sums. The area
builder's flags and counters use them since 2026-12-23 ([log](logs/2026-12-23-story-memory.md)). The program clears all 80 bytes wherever it
clears the flags and the words (1A521h and 5343Ah, the sequel's 1C9D4h and 57AD3h). `gameflags.py` reads and sets them as `nN` from 200 up.
**A play with no memory edit, for a test of saves**: hang the way to the test's map on a stock exit the save stands near (a
layout's `hooks`, `"instead":true`, before the exit's move or its question's yes), then box `triggers` round each `arrivals`
square: the arrow keys do the rest. A loaded save keeps the triggers its map had, so a trigger added to that map shows only
after the party has left and come back. After `ravload.sh`, kill `$WORK/rav.pid` before the next one: it leaves the last DOSBox running.

**Who holds a square** (2026-12-27, [log](logs/2026-12-27-followers-let-pass.md)): the walk map (far pointer DS:0556h, the sequel's DS:0538h;
128 x 98, a byte a square) has 80h for a wall and 40h for a taken square. Routines (Shattered Lands, segment 142Fh): 0DCh asks for the 40h,
52h marks, 83h clears, 26Dh takes the party's own marks off and 2B9h puts the living members' back, by the places at DS:0546h (4 bytes a
member; 129, 99 is "nowhere"). The sequel's (15AFh): 0E1h, 5AAh, 5FBh, 648h, 692h, DS:0528h. An order is 13h bytes at 3972h:08A6h (3F49h:08A3h):
whom or where, and the order at +4 (11 follows, 10 walks up to talk, 18 goes for the party). The source of the code that lets people
past followers is `followers/`; `python3 followers/build.py check` holds it against the patches. The routine that sets the party out as a fight
starts is `spread/`, checked the same way.

## The unchanged game

For a comparison with the game as it shipped (no DSCLOG, no Loader, no dice log;
logs/2026-11-16-spell-grid.md):

- **Starting it**: a DOSBox config of the Loader's settings with its own autoexec: `sed
  '/^\[autoexec\]/,$d' ../obsidian-edition/dosbox_dicelog.conf > $WORK/plain.conf`, then append
  `[autoexec]`, `mount c ".."`, `c:`, `DSUN.EXE`, `exit`. Kill any DOSBox (by pid), then from
  `$DS_GAME/DOSBOX`: `setsid dosbox -conf ../__support/app/dosbox_darksun.conf -conf $WORK/plain.conf
  &`. The game folder's files are the originals (the Loader writes its copies to
  `obsidian-edition/dos/`). **Not `start.sh` or `loadsave.sh`**: they start the Loader's game.
- **With OpenDS's darkfix betas** (`start_stock.sh`, which takes any game folder):
  `darkfix_apply.py inst/GPLDATA.GFF darkfix-inst/GPLDATA.GFF FIXES` into a copy of `inst` in the work
  folder (it reads their fix files, never runs them), then `start_stock.sh` (GOG's
  `dosbox_darksun.conf` first: with our conf alone DSUN.EXE went straight back to DOS). The intro
  plays (Escape), then the main menu and loadsave.sh's clicks; the Loader's saves load in it, and
  `click.py`, `walkto.py`, `pointer.py`, `state.py` work (they read memory). No dice log: read the
  screen. **A reload replays the same rolls** (a load doesn't reseed): wait a different time before a
  roll to see the other outcome ([the grate's QA](logs/2026-11-24-darkfix-beta-qa.md)).
- **Its intro plays**: two title clicks, then Escape a few times, then the main menu.
- **A save**: copy `saves/NAME/*` into the game folder, then LOAD SAVED GAME (170,109), the slot
  (100,46), LOAD (253,46). A save made with the mod loads.
- **What works**: `click.py`, `creationscores.py`, `sheetinfo.py`, `shotinfo.py`, `hp.py` and the
  memory tools. Not: `buildcheck.py`, the dice log and its readers, and Tab's target (`fightout.sh`,
  `toturn.sh`): attack with `pointer.py attack` and a click on the foe.
- **It differs at creation**: a new preserver gets no CHOOSE A SPELL (the mod's); the window shows
  at a level-up.
- **A screen's layout**: read its WIND chunk in the game's RESOURCE.GFF against the Loader's copy
  in `obsidian-edition/dos/` (`dsloader.gff.read_gff`; a window's places are 30-byte items from
  +105h: the tag at +4, the id at +8, x and y at +0Ch).

## A game in DOSBox-X

The Options tab's DOSBox-X engine, the default (`dsloader/dosboxx.py`; logs/2026-11-18-dosbox-x.md, the
experiment, and logs/2026-11-19-dosbox-x-engine.md, the engine as built). It is always **a game
of its own beside the shared one**: its own display and work folder, never `:55` or
`/tmp/playtest`. `PT_DISPLAY` names the display for every tool (`env.sh`, `paths.py`; default
`:55`), `PLAYTEST_WORK` the work folder, whose `inst` is a copy of the shared game folder (36 MB).

- **DOSBox-X itself**: 2025.01.01 or later (Ubuntu 24.04's package is 2024.03.01: too old).
  Built here from the project's GitHub source in 6 minutes (`apt-get install libsdl2-dev
  libfluidsynth-dev libgl-dev libxkbfile-dev libxrandr-dev libasound2-dev libsdl2-net-dev`, then
  `./autogen.sh && ./configure --enable-sdl2 && make -j4`; the program is `src/dosbox-x`). It is
  lost with the container: build it again.
  **Quicker, with no build** (2026-12-27): Ubuntu's own later package runs on 24.04 as it is. Fetch
  `dosbox-x_2025.02.01+dfsg-1_amd64.deb` from `archive.ubuntu.com/ubuntu/pool/universe/d/dosbox-x/`,
  `dpkg-deb -x` it into a folder and use `usr/bin/dosbox-x` there.
- **`PT_DISPLAY=:59 PLAYTEST_WORK=DIR sh start_dosboxx.sh /path/to/dosbox-x [name=value ...]`**
  starts the mod in DOSBox-X with the Loader's own configuration for it (window single, no quick
  saves or autosaves), an Xvfb on that display if there is none (1600x1000), and the dice log
  (`$WORK/dice.txt`). `PT_SAVE=NAME` loads a save as `loadsave.sh` does. `cycles=N`,
  `core=normal`, `window_scale=3`, `picture=tv`, `fullscreen=true`, `soundfont=FILE` after the
  program change the configuration. It stops only the DOSBox-X and dice log it started before
  (pid files in the work folder).
- **How the tools find a DOSBox-X game**: by its pid in `$PLAYTEST_WORK/dsun.pid` (`live.py`
  reads it before looking for the newest process named dosbox; the start script writes it). The
  Loader's `connect` then reads that DOSBox-X's memory file, named in the configuration its
  command line gives (`dosboxx.process_memory_file`), or in the Loader's `game.lock` for a game
  the Loader started. So each shell needs only `PT_DISPLAY` and `PLAYTEST_WORK`; state, click,
  walkto, route, follow, scroll, memaudit, buildcheck, qsave, framerate, altflag, tabhit,
  hoverlabel, squarewalk, movestate, foepos, panel, dismiss, fightout and toarena all ran
  unchanged. `DSLOADER_MEMORY_FILE` (and `DSLOADER_MEMORY_PID`) in the environment name a file
  outright.
- **A game the Loader itself started** (its window's Start the game, `launch`, `play`, or
  `launch.launch()` from a script): `sh dbxadopt.sh` writes its pid from `obsidian-edition/game.lock`
  into `dsun.pid` and moves the window to 0,0. With `play` or the window there is no
  `$WORK/dice.txt` (the dice log is inside the Loader), and the tools that read it (dismiss.sh's
  question check, toarena.sh, fightout.sh's waits) want one: start the game with a few lines of
  Python that call `launch.launch(game_dir, "a test")` and then `launch.release_game()` (the game
  runs on and `game.lock` keeps its pid and memory file), and then `python3 -u -m dsloader dicelog
  > $WORK/dice.txt` with no `--pid` (it finds the game by the lock file's memory line).
- **The Loader refuses a start while the last game still runs** ("The game started from this
  Obsidian Edition folder earlier is still running"): DOSBox-X takes a second or two to close
  after `kill`, so wait four seconds, or for the pid to go, before the next start ([a start one
  second after the kill](HISTORY.md#dosbox-x-and-the-memory-file)).
- **The menu's clicks want the title past**: two clicks, then 15 seconds, before LOAD SAVED GAME.
- **`shot.sh` doesn't work** (it presses 0.74's Ctrl+F5 and looks in GOG's capture folder): `import
  -window root -crop 320x240+0+0 +repage OUT.png` on the game's display, the window at 0,0.
  A grab taken as the pointer moves can show its arrow twice.
- **`start.sh`, `loadsave.sh` and everything that calls them (toalarm.sh, arenatrip.sh,
  loadquick.sh, picstart.sh) are the shared game's**: they restart the emulator and logger recorded in the shared work folder. For a
  trip, load the save yourself and run the steps after the loadsave line.
- **DOSBox 0.74 beside it, for a comparison**: a copy of `/usr/bin/dosbox` under another name
  (`db74`), started with GOG's configuration and the Loader's (`launch.write_conf` with `engine`
  "gog"), `SDL_VIDEO_X11_WMCLASS=dosbox`, its pid in `dsun.pid`, the dice log with `--pid`. One
  game at a time in one work folder: both engines share `obsidian-edition/dos`.
- **Full screen needs a window manager**: on a bare Xvfb SDL2 says "switched to full screen
  mode" and the window stays 640x400. `apt-get install openbox`, `DISPLAY=:58 openbox &` on an
  Xvfb of the size wanted (1280x720 shows the black bars of a wide screen).
- **The pointer's speed in a larger window**: with the mouse captured, `xdotool
  mousemove_relative 60 60` and the game's pointer (DS:A133h) before and after: 20 across and 16
  down in a Triple window on both engines.
- **`dosboxx_memtest.py /path/to/dosbox-x`** needs no game: it starts DOSBox-X with a memory
  file and a 26-byte DOS program and says whether a second program reads and writes the file (by
  file reads and by a mapping), whether DOSBox-X can be held still, and whether a write to code
  is acted on. It is the check for Windows and macOS (its header has the owner's instructions);
  on Linux it passes.
- **Ending it**: the game's own QUIT (F3, then QUIT at 130, 104) closes
  DOSBox-X about 4 seconds later, with `dos/GAMEOK.TXT` written; the Loader then removes the
  memory file and its `game.lock`. To watch an end, poll the process (`/proc/PID/stat`), `ls
  /dev/shm`, the lock file and `obsidian-edition/Journal/quests.json` every tenth of a second
  from before the click. The mouse is let go with Ctrl+F10 (`xdotool key --window $W ctrl+F10`)
  before clicking in the Loader's window on the same display, and taken again by a click in the
  game's.
- **The mouse wheel in a DOSBox-X game**: `xdotool click --window $W 4` (5 down) is a notch up. With
  DOSBox-X's default `mouse_wheel_key=-1` each notch reached the game as an up arrow and walked the
  party; the Loader's `mouse_wheel_key=0` stops it (logs/2026-11-29-wheel-no-move.md). A middle
  drag for the map: `xdotool mousedown 2`, `mousemove_relative`, `mouseup 2`.
- **DOSBox-X's debugger driven by a script** (logs/2026-12-09-moolite-claims.md): build with `./configure
  --enable-sdl2 --enable-debug=heavy` (libsdl2-net-dev, libncurses-dev; about 5 minutes on 4 cores), run it under
  `script -qfc` (it wants a terminal), with `mcp_server=PORT` in `[dosbox]`: DOSBox-X dials 127.0.0.1:PORT, where a
  small listener sends `REQ <id> EXEC <debugger command>` (`EV CS IP`, `BPINT 21 3D`, `BPM`, `MEMDUMP`, `RUN`) and reads
  `BEGIN <id> OK ... END <id>`. A breakpoint's hit sends nothing: poll `EV`. **Not port 7777**: its MIDI's TiMidity
  handler connects there first and DOSBox-X hangs at start; set `mididevice=none` and `[mixer] nosound=true` too.
  `dbxdebug.py` does all this (`start`, `cmd`, `stop`). Stop it with SIGKILL: a TERM brings up DOSBox-X's "quit
  anyway?" question, which waits on its terminal for ever. If the game is back at `C:\>` after the start, type
  `DSUN.EXE` there (xdotool on :57).
- **A quick DOSBox-X check without a 2025 build**: [its recipe](RESEARCH-RAVAGER.md#its-loading-and-walking), with a sequel save.
- **An autosave or a quick save in a DOSBox-X game**: `start_dosboxx.sh` writes `autosave` and
  `quick_save` false; set them true in `obsidian-edition/settings.json` after it and restart the
  dice log alone (kill `dice.pid`'s pid, then `python3 -u -m dsloader dicelog --pid $(cat
  $WORK/dbx.pid) >> $WORK/dice.txt` from `obsidian-edition/`): it reads the settings once, at its
  start. A fight won with no edit then autosaves (logs/2026-11-21-dosbox-x-unchecked.md:
  `fountain-user` won by Tab + Return and `PT_NO_EDIT=1 fightout.sh`, 5 rounds).
- **The sound of a DOSBox-X game, into a file**: `PT_SDL_AUDIO=disk PT_AUDIO=$WORK/audio.raw` and
  `soundfont=/usr/share/sounds/sf2/TimGM6mb.sf2` after the program (`apt-get install
  fluid-soundfont-gm`): DOSBox-X's own mix, 48 kHz stereo 16-bit, the Sound Blaster's effects and
  the music (the Loader's `mididevice=synth` plays into that mix; DOSBox-X's log says "Opened
  device:synth"). `sox -t raw -r 48000 -e signed -b 16 -c 2 audio.raw out.ogg trim 70 40` makes a
  clip. Its other FluidSynth, `mididevice=fluidsynth`, needs a sound server (no music here:
  logs/2026-11-21-dosbox-x-unchecked.md part 3).
- **More upper memory in DOSBox-X** (logs/2026-11-25-dosbox-x-upper-memory.md): `extra=dos|umb
  end=FBFF extra=dosbox|rom bios allocation max=16 extra=dosbox|rom bios minimum size=16` gives
  48 KB more (CC00-FBFF; `memaudit.py` free upper 16,368 to 65,520 bytes), the game played a
  fight with it. `umb end` past EFFF without the two BIOS lines turns upper memory off.
- **A killed DOSBox-X leaves its memory file** in /dev/shm (32 MB): the next `start_dosboxx.sh`
  removes it, the last one's by hand (`$WORK/memfile.path` names it).
- **`codepatch.py [SECONDS] [game]`**: is a write to code acted on at once (the helper's own
  counter, or the game's main loop).

## DOSBox-X: what the engine is like inside

For a test of the DOSBox-X engine ([a game in DOSBox-X](#a-game-in-dosbox-x) has the
kit's side; `dsloader/dosboxx.py` the configuration and why each line is there).

- **The memory file** is the guest's RAM, offset = guest address, 33,554,432 bytes (`memsize=32`),
  sparse, mode 0600, made again at every start (cut to nothing first: a mapping held over a
  restart would fault, so the Loader uses `pread` and `pwrite`). It stays when DOSBox-X closes;
  the Loader removes it. Read it with any tool: `python3 -c "print(open(PATH,'rb').read()[0xFFFF5:0xFFFFD])"`
  gives the BIOS date.
- **Memory layout**: the game loads at 0224h (0.74: 01A2h) and has 96,928 bytes free with the
  map open (0.74: 99,008); upper memory is CC00h-EFFFh, DSCLOG at CC4Bh with 1,168 bytes free
  below it, the overlay buffer at DD84h, 16,496 bytes free at E592h, the see-through tables at
  E99Bh and the music buffer at ED11h as on 0.74; the far block in the HMA. `memaudit.py` prints
  it all.
- **DOSBox-X's own keys**: its host key is F12 (F11 on Windows); host+F is full screen, Ctrl+F10
  lets the mouse go (as 0.74), Ctrl+F9 quits. Bare F5, F9, F10, Tab, L, R, Alt reach the game
  (all seen). Its menu bar is off (`-nomenu`, `showmenu=false`).
- **Its log** (stdout: `$WORK/dosbox.log` from the kit's script, `obsidian-edition/dosbox-x/dosbox-x.log`
  from the Loader's start) has DOS's own text ("DSCLOG loaded.") with `log console=true`, the
  window sizes it chose ("surface consider=960x720"), "Using memory file", FluidSynth's lines.
- **Pictures**: `normal3x` and `normal4x` on `output=surface` draw an empty grey window with
  this game; everything else the Loader writes draws. A picture test: start with
  `window_scale=3 picture=scanlines`, two clicks past the title, `import -window root`.
- **A write to code** made from outside may not be acted on, on a dynamic core, on either
  engine (`codepatch.py`); `core=normal` after the program on `start_dosboxx.sh` if a test needs
  it acted on.
- **Sound**: no device in the container (`SDL_AUDIODRIVER=dummy`). Since 2026-11-21 the Loader
  writes `mididevice=synth` with the soundfont in `midiconfig`: DOSBox-X's FluidSynth playing into
  its own mixer, so `PT_SDL_AUDIO=disk` records the music and the effects together. The other
  device, `mididevice=fluidsynth`, plays through FluidSynth's own driver ("Failed to create
  PulseAudio connection" here, no music; `extra='midi|fluid.driver=file'` renders it to
  `fluidsynth.wav` instead: the experiment's way).

## The recompiled program as the target

The kit drives the recompiled program (Dark Sun Recompiled) too (`PT_TARGET=recomp`, exported for
every tool; `DSUN` names the program, default `/home/user/darksun-recompiled/build/cmake/dsun`):

- **When `loadsave.sh` leaves the program in the intro** (2026-12-23): its short clicks are missed. Hold them (`xdotool mousedown 1`, 0.25 s,
  `mouseup 1`), and in a menu or the LOAD window put the pointer there first by its place in the window, `xdotool mousemove 5+X 28+Y*6/5`:
  `click.py`'s relative moves alone can leave it where it was. `DS_WIDE=0` keeps the windows where the guide's numbers are.
- **A fight by itself in a headless run** (`dsun --headless --shots DIR --input ...`, clicks in the game's 320x200; 2026-12-30). `fountain-user`, clock set
  to noon: `43:click=208,158` closes the ranger's window and `45:click=114,92` its question, `48:key=SPACE` ends the templar's words. Then Q and E end a turn. U opens Use; the spells'
  icons are at x 175, 194, 213, y 59 and 79, and a click on one closes the page. TAB and RETURN aim and cast (Ester's Curse is 194,59; on Seneca's turn the
  same icon is Biofeedback). Who goes first is by the dice: read the dice log, and run it again if it was another. Each running game needs a copy of the mod's
  folder of its own. A missile is in the air for about a twentieth of a second: shots 30 times a second while `flight_step` is called catch it once or twice.
- **Test colors** (`colortest.py`; 2026-12-30): begin the game without the Loader, which writes its own `COLORS.DAT`. What stays plain in the rainbow is
  drawn another way. A missile did (copied from page to page a word at a time), and so did the talk's faces (their pictures are in `GPLDATA.GFF`).
- **The dressed party in a headless run** (`dsun --headless`, `dicelog --pid`; 2026-12-29): the dice log draws Wake's party in outfits and gear only
  when it finds both games, so put `{"game_dir": SL's folder, "wotr_dir": Wake's, "autosave": false, "quick_save": false}` in that mod copy's
  `settings.json`, and give the program the same copy's `dos` folder as `--cd`. Without it the figures stand in their plain pictures, and a
  change of gear shows nothing. In `--input`, `key=RIGHT/900` is one step however long it is held: walk with a key for each step, 0.35 s apart.
  From `ravager-after-ambush`, 8 UP and 44 RIGHT, then `key=2` and `key=SPACE`, start the thieves' fight; `key=TAB` and `key=RETURN` strike.
  On Thy'rokh's turn `key=U`, then `click=156,146`, makes the druid a wyvern. A jump between areas with no window: `startat.py --prepare --rav`
  before the start, `startat.py --rav AREA COL ROW` once loaded (its pid in `$WORK/rav.pid`), then a `key=DOWN`: the leader's step sets it off.
  A film (`DS_WIDE_FILM`) is 8 GB for 16 seconds: name a pipe (`mkfifo`) and keep only the pictures that differ.
- **When something new doesn't show there** (2026-12-29, the dark violet hood): a branch that changes `tools/lift.py` needs both games lifted again
  (`python3 tools/lift.py build/ds1o`, `ds2o`: 15 s) and a build, or its hook is missing without a word. And a program started by hand runs none of the
  Loader's copying: after a change to figures, colors or shines call `launch.prepare_patched_game` and `ravager.prepare` for that mod copy (30 s),
  then put the lifted build's own `DSUNLOG.EXE` and `DSUNLOG2.EXE` back.
- `start_recomp.sh` (and `loadsave.sh` under that target) starts it with the Loader's patched
  game (`prepare_patched_game`, as start.sh) and the mod's `dos` folder, makes its window 330x273
  at 0,0 (`RECOMP_W` x `RECOMP_H` in env.sh): since the program draws its own title bar (28 rows) and a 5-pixel
  grip round the picture (runtime/titlebar.h, 2026-12-19), that leaves a 320x240 picture at (5,28). The kit's
  grabs (`grab320` in env.sh, `shot.sh`, `pixmatch.py`) cut the frame off, so their pixel positions are DOSBox's;
  a bare `import -window` takes the frame too (2026-12-21: pixel checks read 28 rows off until then). It records its pid in
  `$WORK/dsun.pid` (the dice log and `live.py` use that pid: other dsun processes may be headless
  runs of the program's own tests, and `dsloader dicelog` refuses to guess among several) and
  attaches the dice log. **Its build must match the mod's helper**: the program lifts
  `dos/DSCLOG.EXE` into its `build/ds1o`; a branch with a newer helper needs
  `tools/build_mod.sh <this repo>/obsidian-edition` in the program's repository and its
  convergence runs first (a wrong helper shows as `no function at B....` in `$WORK/dsun.log`).
  **The convergence runs don't fight**: a new helper's fight code is first reached in play, so after a
  helper change load a fight save on the program (`fountain-user`, `ravager-after-ambush`) and play a turn
  or two, then grep `dsun.log` for `no function` (2026-11-30: AOO_BARE's visit, found that way). **Rest once too** (`resthere.sh`, the Roost's ring in the sequel): the first rest on the program crashed it on
  RP_PASS's calls into the game (2026-11-30, logs/2026-11-30-recompiled-ranger-rest.md; the build now seeds those).
  `restvars.py` reads DOSBox only: on the program read the dice log's "At rest:" lines. With the wide view on, `resthere.sh 205 120` misses the ring: start
  the program with `DS_WIDE=0` for it. The sequel's `ravgo.py` and `ravfight.py` don't follow the program (the
  party walked but they read it standing still, 2026-12-20): walk with `ravclick_recomp.py` clicks (the plain arrow up
  the street meets Tyr's thieves) and fight with Computer Control on the USE screen.
- **The distance test (80h) needs a variable first** (2026-12-30, logs/2026-12-30-mirlon-after-pehtucl.md): with an object's number as its first
  argument it finds nobody and always gives 999, as if the other one were dead. Give it `137, 37` (who talks) or `137, 38` (whose trigger).
- **In a death's script the dying one still counts as near** (2026-12-27, logs/2026-12-27-headquarters-assault.md): the distance test (80h)
  finds it. Set a sight watch (1Bh) on the leader (local big number 37) and look in its script, on the next pass. A fight's end (event F461h in
  Wake) comes only from a fight: a foe killed by one shot from outside brings its death (F460h) alone.
  Set the watch last: it can end the script that sets it (logs/2026-12-27-rhone-and-the-temple.md).
- **What a script changes on a thing is lost if it then makes creatures** (2026-12-27, logs/2026-12-27-sprung-domes.md): after
  command 25h the game loads the area's things again as the script ends, and the changed one has its old kind back. N39 and N40
  name the new creature from then on. Keep the change in a saved number and make it at the thing's next touch.
- **A helper that sends the game elsewhere** (2026-12-17, logs/2026-12-17-free-look.md): the program numbers each
  routine's code from the routine's own segment (SL's in-view test 0AC0:AC7A runs as 1627:000A), so an INT
  handler that writes a game offset as the way back (`mov word [bp+..], 0xACC0`) sends it nowhere, and a
  caller's segment word on the stack is not the game's. Add a step to the INT's way back, and tell callers
  apart by segment * 16 + offset.
- **A new helper feature on it** (2026-12-26, the druid's Shapeshift, both games): a clean convergence says nothing about
  helper code that only the Loader or a rare event reaches. Play the feature with the dice log attached, to the end of a
  fight, then `grep "no function" $WORK/dsun.log`: a fight won in Wake as a beast left the druid a beast that way.
  - One guard key a turn: end another member's turn once per "'s turn" line of the log, after a second's wait. A second
    `g` waits in the keyboard and ends the turn you came for, which looks like a fault of the feature.
  - With `DS_WIDE` unset, `loadsave.sh` stops at Shattered Lands' title (it comes up later): the script's three `click.py`
    lines by hand load the save. The small window is then the wide picture made small; the kit's clicks and keys work in it,
    and `xdotool windowsize $W 1930 1113` gives 1920x1080 for a picture.
  - `click.py` misses in the 1920x1080 window. Click there by screen place: `xdotool mousemove X+5 Y+28` (X, Y on the picture),
    then mousedown and mouseup 0.12 s apart. The display must be bigger than the window (1940x1130): on the kit's own
    1024x768 the grab shows a corner of the picture only.
  - `dispatch nested 2001 deep` in the log is helper code whose way back runs one call deeper each time round a loop (a
    druid's change animation, 2026-12-26). The line above it names the functions that repeat: the last one is where to look.
  - Any program's fault in a turn: try the same steps in DOSBox before looking for it in the program.
- **An arena fight on it** (logs/2026-12-22-arena-new-creatures.md): export `DS_WIDE=0`, then [the route's steps](ROUTE.md#into-the-arena-from-the-pens).
  With the wide view on, `walkto.py` misses the bone wall's gap in the kit's small window. `loadsave.sh` keeps its first clicks
  off the title's menu there (they started a new game until then).
- **A build that never ends** (2026-12-22 and 23, logs/2026-12-22-cloak-of-displacement.md, logs/2026-12-23-effect-names-room.md): without a
  new helper's own entry lists two of the generated files took over 25 minutes at -O3. For a test compile them at -O0 (seconds).
  One cause found 2026-12-24 (Recompiled's pull request #364): a table of DSCLOG2's (`site_table`) carried from old lists as code. To find
  another, `ps` names the file `cc1` is on, and its longest function's caller leads back to the wrong entry.
- **Two games at once** (2026-12-22, logs/2026-12-22-continual-lanterns.md): one checkout allows one dice log, so the
  second game runs from a git worktree, with its own `PLAYTEST_WORK` and `PT_DISPLAY`. Put `game_dir` in that worktree's
  `obsidian-edition/settings.json`: without it the log panel comes up with no letters, date or buttons.
- **On a busy machine `loadsave.sh`'s clicks come too early** (the intro still runs): grab the window, click the
  title by hand (`xdotool`, the picture starts at (5,28)), then attach the dice log.
- **A fight in the sequel**: `startat.py` onto the yuan-ti of El's temple (57,60) lands on their trigger, and "Intruders!" came
  back at every click (one a guard; since 2026-12-30 only before the fight). Take `ravager-after-ambush` and `startat.py --rav 0x32 91 13`, a Draxan beside the party.
  Terrannus is dead in `ravager-roost`: what he wears does nothing.
- **Its sound**: `PT_AUDIO=FILE` records it (49,716 Hz), and since 2026-12-13 it is as loud as DOSBox 0.74,
  sound for sound: [the sounds' recipes](RESEARCH-PICTURES.md#sounds).
- **Started by hand** (no Loader, no dice log: a quick look at the intro), run `dsun --game GAME --cd
  MOD/dos` from the program's repository: it finds `build/ds1o` beside the current folder, and
  says "cannot find build/ds1o" from anywhere else. Its first click is a click (DOSBox's only takes
  the mouse, `autolock`), and its intro plays a second or so later than DOSBox's.
- `framegrab.sh` grabs DOSBox's window only: for frames of the program loop `import -window` on its window
  (`xdotool search --pid $(cat $WORK/dsun.pid)`); `movestate.py` prints only its fight line there (2026-12-12).
- **The quick keys on the program, a folder of its own** (2026-12-16, #955): `PLAYTEST_WORK`, `PT_DISPLAY` and `DS_GAME`
  set to a copy of `inst` (a copy without `DOSBOX` for a player with no bundled DOSBox), the Loader's choices in
  that checkout's `obsidian-edition/settings.json` (`"engine": "gog", "recompiled": false, "autosave": false`), then
  `loadsave.sh` and `xdotool key --window W F5`: the dice log's `Quick save: ... (the QUICK page, slot N)` line and the
  folder's SAVQ0N.SAV times show the slot written. A fresh `tools/build_all.sh MOD` (about 4 minutes) matches the helper first.
- `shot.sh` grabs its window and scales it to 320x200 (there is no Ctrl+F5 capture). Its colours
  differ from DOSBox's by one (38 of 63 is 153, DOSBox says 154) and its picture is stretched to
  240 rows a row apart, so pixel checks go through `pixmatch.py` (within 3 a channel, a row up or
  down): msgbox.sh, panel.sh and levelup.sh use it.
- **The wide view (on by default) and the tools**: before recompiled #86 the tools and the dice log took the wide map's
  scratch copy of the game's memory for the game's own (`wide.c`'s `memory[]`, lower in the process, marks and all):
  writes vanished at the next pass and reads stood still (the game clock, DSCLOG's counters and the BIOS ticks looked
  frozen; the map never darkened at night). On an older build set `DS_WIDE=0`; to tell, `hostbase.connect(pid).base`
  equal to gdb's `info variables ^memory$` address (plus 0x40 or so) is the copy (2026-12-05).
- **A monster's Look box on the wide view, both games** (2026-12-17, logs/2026-12-17-wide-look-box-278.md): at 1920x1080,
  SL's `fountain-user` fight has the Templar at window ~1250,860 once L hides the log panel (the guards right of game x 288
  show the no-go sign). In the sequel from `ravager-after-ambush`, `ravgo.py` and the arrow keys left the party where it
  stood on the program: walk clicks north into the alley, then at the window's east edge, meet Tyr's thugs (2, Space).
  A long description needs defences: SL `foeset.py N race=9` (undead), the sequel's creature +0Fh set to 2. To compare
  with `main`, build its runtime into a copy (`git checkout origin/main -- runtime tests`, `ninja dsun`) and swap it in.
- **A window over the wide map, by hand at 960x540** (2026-12-05, logs/2026-12-05-recompiled-look-box.md): with
  the window made 960x540 (`xdotool windowsize`), `pointer.py` and `click.py` stall (`timeout` them): drive the
  mouse with `xdotool mousemove --window W X Y` and `click 1/3/4` (4, the wheel up, zooms the map in: four
  steps from 3x to 5x; at 5x the map and the windows are both 5x and line up). Right-clicks cycle the map
  pointer through the walk arrow, the red sword and the eye: check the shape in a grab before a left click
  (a click with the sword on Legcrusher in the pens starts a fight, "Help! Somebody sound the alarm!").
  At 5x with the camera as `pens-after-arena` loads, Legcrusher stands at about window (560,190); the eye
  at (578,175) opens his Look box beside him. `DS_WIDE_DUMP=FILE` writes each window frame's picture,
  the map picture before it (uint16 a pixel) and the window mask, for a look at what the mask kept.
- **Is the game's own page out of step with the map?** (2026-12-27, logs/2026-12-27-red-hits-and-strip.md) `DS_WIDE_STATS=1` writes
  `[wide-centre] different=N` in `dsun.log`, the dots of the live page that aren't the map's. Play a fight whose view scrolls, count
  the lines of 1,500 or more, and do it again on the change: a leftover strip shows there before anyone sees it.
- **The wide inventory's Loader lines need `PT_WIDE_SHEETS=1`** (2026-12-08, logs/2026-12-08-natural-attack-thac0.md): the
  class and kit lines under the portrait and the bite and claw THAC0 come from the Loader's party file
  (`widesheet.py`), which only the Loader's launch made. With it set, `start_recomp.sh` and `ravload_recomp.sh` give
  the program `DS_WIDE_SHEETS`/`DS_WIDE_ITEMS` in `$WORK/widesheet/`, and the dice log runs through `widedice.py`,
  which writes them (start_dice does it; after `ravload_recomp.sh` start `widedice.py $WORK/widesheet PID` by hand).
  Without it those lines are missing and the natural attacks' THAC0 reads "-", as for a player whose program
  can't read the file. The wide view needs a bigger window: `xdotool windowsize W 1280 720`, then I.
  `widedice.py` also sets the helpers' `EF_WIDE` (no READ LANG. on the Effects screen) whatever `DS_WIDE` says, as a
  Loader that started the game wide would: for a 4:3 check (`DS_WIDE=0`) attach `python3 -m dsloader dicelog --pid PID`
  from `obsidian-edition/` instead (2026-12-09, logs/2026-12-09-wide-effects-read-lang.md). At 1920x1080, E on the map
  opens the Effects screen; its portraits are at window 510,320, 765,320, 510,620 and 765,620, and its inventory icon is at 535,900.
- **The wide inventory by clicks, and beside the 4:3 page** (2026-12-27, logs/2026-12-27-sheet-columns.md): on a display of
  1940x1130, `xdotool windowsize $W 1930 1113`, and add 5,28 to every place here. The title's LOAD SAVED GAME is at 960,592,
  the first slot at 660,270 (Wake 795,270), LOAD at 1425,270. At this size Shattered Lands' title can take over a minute after
  `start_recomp.sh`: look at a grab before the clicks. The four members are at 138,170 / 365 / 557 / 750. For
  Recompiled's `tests/wide_sheet.py`, take the 4:3 page with `DS_WIDE=0` in a window of 970x753 (the picture 960x720) and read
  pixel (3x + 1, 3.6y + 1.8) for each of the 320x200.
- **A shop on the wide view, both games** (2026-12-12, logs/2026-12-12-wide-shop-shelf.md): at 1920x1080 (Xvfb
  1920x1200) the clicks are the window's own: from `selling-junk-celgor` (`selling-junk-user` has no pens' defiler since 2026-12-20) he is at window (905, 405) (the eye, his
  Look box, the lips at 990,470, then 1, two text-box clicks, 1, one click); from `ravager-after-ambush` `ravgo.py y
  1224 x 296 y 936 PID` reaches Notaku (window 930,285; the Look box's first button at 1134,372; 3, 1, 3, 2).
  `DS_WIDE_SHOP_TRACE=1` writes `[shop] ... ready=1` and a `[shop-offer]` line a good once the wide MERCHANT shelf
  has read every page; with none, the board is the game's six-item panel with MORE. **A lookup in game code by
  `cs*16` is wrong since recompiled #172** (a module's CS is its name, F0xxh): `code_key(cs, 0)` gives the address.
- **The wide creation board's notes need `DS_WIDE_CREATION`** (2026-12-09, logs/2026-12-09-trailer-wide-view.md): the
  Loader's launch writes the file (`creationinfo.write(PATH)`); a program started without it shows the plain 4:3 board.
  That log has the board's clicks at 1920x1080. In a fight `camera.py` does nothing on the wide view, and the sequel's
  hour is `ravclock.py`'s (`gameclock.py` is Shattered Lands' only).
- **Under Xvfb, set `SDL_RENDER_DRIVER=software`**: with the default GL renderer (llvmpipe) the program's window thread
  can hang in its present call after about 45 s (gdb: `host_run` in `SDL_RenderPresent`, under libgallium), 2026-12-05.
- **The wide view's window and the game's pixels** (2026-12-08, logs/2026-12-08-wide-pictures-retake.md): the program
  draws on a 1920x1080 canvas (the map at 3x by default, the interface at 5x) and scales it to the window, so at its
  default 960x540 a game pixel is 1.5 window pixels (2.5 the interface's): a grab there is resampled. For whole
  pixels make the window 1920x1080 (Xvfb at least that big: `Xvfb :55 -screen 0 1920x1200x24`). The wheel's zoom
  (3x, 4x, 5x up; 2x, 2.5x down) is written to `build/cmake/dsun.ini` (`zoom=`) and kept for the next run: put it
  back. At 1920x1080 the game's 320x200 lies under the centred interface: game x = (window x - 160) / 5, game y =
  (window y - 40) / 5.
- **The USE screen on the wide view at 960x540** (2026-12-09, logs/2026-12-09-priest-six-names.md): game x = window x / 2.5 minus 32,
  game y = (window y - 20) / 2.5 (the interface 800 wide from x 80). SL's Cilla (112,108) is (360,290), CLERIC
  (455,447), LEVEL (570,447), the first row's icons at y 167, x 520, 565, 610, 655, 700; `xdotool mousemove --window W X
  Y`, then `click 1`, or `click 3` for a description and `click 1` to close it. The sequel's screen is the same.
- **Driving the wide view by window pixels** (logs/2026-12-08-wide-pictures-retake.md): `route.py`'s `viewto.py` drags (`scroll.py`) never moved
  the camera on the program in a 320x240 window (the X pointer had gone to the screen's edge, 1023,663), and
  route.py stalled after one hop. `xdotool mousemove --window W X Y click 1` at the window's size works: a click on
  floor walks there, keys (1-5, Tab, Return, E, L) go to the focused window (`windowfocus --sync` first).
  - The map's no-go sign shows where the game's own docked combat log would sit (game x over about 165, y over
    about 110), though the wide panel is drawn elsewhere: hide it (`L`) to walk there, as for DOSBox at the arena's
    bone gap. In a fight it also shows right of game x 288 and on the status box.
  - **The pointer on the window's last rows scrolls the map** (the game's bottom row), and so does an X pointer
    moved out of the window: the program keeps its last position. An arrow key (a step and back) brings the view
    back on the party in the sequel.
  - Over the map in a fight the pointer puts "N attacks of opportunity" over the party; on the panel's text it
    covers a line. The clear place for a picture is the panel's title bar after the round's name (window 1505,702
    at 1920x1080).
  - `combat_log_open` and the level carry from one run to the next (an `L` left the panel hidden for the next
    load); the level button cycles Short, Detail, Least.
- **Labels over figures in a wide fight** (2026-12-09, recompiled #176): the hit chance, "Miss" and the attacks of
  opportunity show only where the game's own 320x200 view lies in the canvas (at 3x and 1920x1080, window x 480 to
  1440): a foe in the rim gets no hover label. A blinking foe beside the member whose turn it is (pointer on it) is the
  hardest case for a label to stay whole. Count cut frames from a 30 fps x11grab recording by cropping the label's box
  frame by frame (a bright-pixel count is fooled by pale walls and damage numbers: look at the frames). On
  `ravload_recomp.sh` the dice log isn't attached: start `python3 -m dsloader dicelog --pid PID` from
  `obsidian-edition/`, or no label shows. A `DSUN` outside the program's repository needs `DSUN_BUILD` (its
  `build/ds1o` or `build/ds2o`). In a Ravager fight the middle-button drag did not move the camera.
- **The dice log must be attached after the game is loaded**: attached at the program's start,
  or before a save is loaded, it prints nothing afterwards; `loadsave.sh` restarts it after the
  load, and after any restart of the program check that an action shows in `$WORK/dice.txt` before
  trusting its silence.
- **Saves cross over both ways**: a save made in DOSBox loads on the program (pens-kurzak-door),
  and one made on the program loads in DOSBox (pens-kurzak-door-recomp). The program's save
  leaves DARKSAVE.GFF as it was, as DOSBox's did.
- Controls behave as in DOSBox: click.py's relative moves converge on the pointer, walkto walks,
  right-click cycles arrow, red sword, red look, arrow; the arrow over a person shows the portrait
  pointer and a click opens the mod's Look box (Talk is its first button, 216,99).
- **The view does not scroll by itself** here either; the middle-button drag works (the program's
  runtime passes the middle button through). **The drag scrolls only with the Loader attached**
  (the dice log counts: it switches the helper's `scroll_on` on at attach); a program started with
  no Loader, as its own headless tests run, keeps the view still. **A kit tool that stalls on the
  program and not in DOSBox is a program fault to report**, not a tool to work around.
- **The wide talk box reads the dialogue line after the mod's helper** (recompiled #112): DSCLOG's text swap
  (the arena ring's line) happens in the INT that takes the dialogue routine's prologue, so a wide-view hook on
  a probed routine must come after that INT. `swapline.py MATCH TEXT` swaps any next line for a test, both
  targets (logs/2026-12-06-ring-line-wide-talk.md).
- **Doors at Kurzak's stop**: the look pointer on the doorway's drawing (square 95,27, above the
  door square) opens the mod's Look box "Door" (INFO only); the arrow, the look click and the sword
  on the door square do nothing and log nothing; the sword on Kurzak (object 29, then at square
  99,31) does nothing either: no fight starts from a click on a friendly figure.
- **A fault only on the program after a helper's code ran may be a way back the lift lost** (the party stuck after
  a scroll's spell was learnt, 2026-12-06, logs/2026-12-06-scroll-nudge-walk.md): a helper's `push cs / call` to a
  routine ending in RETF comes back with IP 0FFFFh, the caller skips the rest of its code, and what called it runs on
  with its registers and stack. Call a near routine (RET) instead; `test_interrupt_hygiene` holds BOX_NUDGE to it. To
  find the part at fault, build the helper with it switched off (a copy of `obsidian-edition` and of `playtest/` side
  by side, `tools/build_mod.sh` on the copy, 9 minutes) and play the step again. The wide inventory at 960x540 by
  window pixels: Cermak's portrait 70,280, the pack's first cell 402,102, a scroll's spell icon 897,90, the exit
  icon 773,467 (a shop's too).
- **A number wrong only on the program may be the game reading its stack unset** (Merzol's AC
  -21876 in the pens, 2026-12-02: the effects' part of AC compared against a limit set only with one
  effect; DOSBox's leftover was harmless, the program's was not; fixed by `ac_limit_unset`). To see
  inside a lifted routine: find it in `build/ds1o/gen/recomp_*.c` (search its INT site, `int_handler(cpu,
  0x81)`, or a distinctive constant), copy the file aside, add `fprintf(stderr, "[DBG] ...")` lines after
  its `L_ds1o_fn_..._XXXX:;` labels, `ninja dsun` in `build/cmake` (about 15 seconds), start the game
  again and read `$WORK/dsun.log`. Put the file back after; `tools/build_mod.sh` writes it anew anyway.
- **After a patch change, `tools/build_mod.sh <this repo>/obsidian-edition`** (4.5 minutes) lifts the new
  DSUNLOG.EXE (`ravager` after it for the sequel, which needs the sequel's files as `game/ds2`: a link to
  `$PLAYTEST_WORK/rav` does).

- **A pointer fault in a player's video: measure it first, then record the same moves here** (2026-12-08, the
  doubled arrow, recompiled #150). Take every frame (`ffmpeg -i VIDEO -vf fps=10`) and find the arrows by their
  pale outline pixels (R, G > 200, B > 170) under the board. Two arrows a fixed window distance apart at every
  speed means the drawn shape itself holds two arrows. Two that trail by the mouse's speed means a stray copy
  in the game's picture. To record here at the player's window size (`xdotool windowsize W 1292 718`), run
  `ffmpeg -f x11grab -framerate 15 -video_size 1292x718 -i :55.0+0,0 -c:v libx264 -preset ultrafast -qp 0 OUT.mkv`
  in the background while `xdotool mousemove` glides in steps of about 40 ms. Its pictures are timed by the
  Linux runtime: the doubled arrow of Daaki's Windows video never showed here, before the fix or after it, even
  with four busy loops running, so a unit test in `tests/wide_pointer.c` stands in for it. A lit icon's pale
  pixels count as an arrow too: look at any frame the count flags before believing it.

### The picker and its party transfer

**The picker alone** (2026-12-16, logs/2026-12-16-mod-party-transfer.md) needs no game built: build only the
transfer utility (`build/ct`, docs/BUILDING.md's three CHARTRAN lines plus `entries.sh seed`, `find_funcs.py`,
`lift.py`, `lift_drivers.py`) and `cmake -DGAME_BUILDS=$PWD/build/ct`, with `game/ds1` and `game/ds2` linked to
`$WORK/inst` and `$WORK/rav`. Run `./build/cmake/dsun` from `darksun-recompiled/`, so it finds the mod beside it,
with `PYTHON=python3.12` (the Loader's window needs tkinter, which the container's python3 lacks). In a 1024x768
Xvfb its window is 600 wide at (212,146), the buttons 62 apart from y 240 (button 5's middle at 530,512). The
Loader's Tk windows take typed text only after `xdotool windowfocus --sync W` and `xdotool type --window W`. **A
key left down in Xvfb** (by an xdotool run) makes the picker choose its lit button as it opens (a KEYDOWN among
its first events, a print of them showed): `xdotool keyup Return` before starting it again.

**The wide kit with `startat.py`** (2026-12-30, [the joined 3.0.6 build](logs/2026-12-30-joined-3-0-6.md)): start with `JUMPS=1 sh go.sh`
and set `PT_TARGET=recomp`. Wait until the title's four lines stand, or the first click is lost. A jump can't step while a window is open.

### Wake of the Ravager on the recompiled program, beside DOSBox

A save copied into the folder by hand needs its sheets widened first (`ravager.widen_files(FOLDER)`, as `ravload_recomp.sh` does): without it the party
can't walk (NO PATH FROM HERE) and hit points read 1/-32744 (2026-12-29).

(2026-11-28, logs/2026-11-28-ravager-recompiled.md; the program's `build/ds2o`, the mod's sequel with DSCLOG2.)

- **`ravload_recomp.sh NAME`** is `ravload.sh` for the program: a copy of `$WORK/rav` in `$WORK/ravr` (the
  big files linked), the save as slot 1, the sheets widened, the program started as the Loader starts it
  (`--game --build --cd <mod>/dos`), its window 330x273 at 0,0 (a 320x240 picture under the title bar), its pid in `$WORK/dsun.pid`. It kills only
  its own earlier program; stop it with `kill $(cat $WORK/dsun.pid)` (`session.py stop` leaves it: it has
  no owner record). It needs the Loader's copies of the sequel in the mod's `dos` folder (`DSUNLOG2.EXE`
  and the rest: `ravstart.sh` makes them with `RAV_LOADER=1`) and makes them itself when a checkout has
  none (2026-12-13: a fresh worktree ran the plain game under the mod's build, "not the mod's build"), or when a map in
  `areas/wotr/` is newer than they are (2026-12-23). A map taken away stays in them: delete `dos/DSUNLOG2.EXE`. "left out:"
  names a map that can't be built, and a jump to it ends the game at the DOS prompt.
  The tools that read `$WORK/rav.pid` (ravdice.py, ravfight.py, ravlevel.py,
  ravgo.py with no PID) need that file pointed at the program's pid for the run, then back; `ravclick.py`,
  `ravgo.py` take a PID. The dice log: `RAV=$WORK/ravr ravdice.py` with rav.pid the program's.
- **Two games on one display share one pointer**:
  - Keep DOSBox's window off the program's (DOSBox at 360,260): a window over another makes that one's grab black.
  - **DOSBox captures the mouse at its first click and then takes every move**, so `ravclick.py` on
    the program moves DOSBox's pointer instead. Release DOSBox's capture with Ctrl+F10 before driving
    the program. Put the X pointer over the program's window (`xdotool mousemove 160 120`) and keep it
    there; the program's pointer follows the X pointer only while it is over its window.
  - The pointer left at a window's edge scrolls that game's map, which shows as a view far from the party.
    The game's own rule, in both: its pointer on the bottom row (y 199) scrolls down and right, on the right
    column right. `ravclick.py` sent to y 199 or more (a talk's lower options in screen rows, 2026-11-29) parks
    it there, and a long scroll can bring a scripted scene into view (Tyr's street gang); the game's y is the
    screen's x 200/240 in the 320x240 window.
  - **DOSBox takes clicks only with its window focused** (`xdotool windowfocus`): with the program's
    window last focused, a level up's CHOOSE A SPELL ignored every click while the pointer still moved.
- **The Loader's own lines need the dice log**: the inventory's AGE, the Grove Warden's AC and a
  specialist's damage are written by it, so a program with no `ravdice.py` attached shows no AGE, AC 0
  and the plain damage. Compare screens only with the dice log on both.
- **The program's dice log** (since darksun-recompiled's dice_return_sites, logs/2026-11-28-recompiled-dice-log.md)
  has DOSBox's lines: initiative, turns, each attack's roll, damage, a level up's hit points, the fight's
  summary. Before it, every line told apart by the caller's address was missing. It still misses what was
  said before it attached (it attaches after the load), and notes "upper memory had no room for the game's
  overlay buffer" where DOSBox does not. **The program's window, like DOSBox's, takes clicks only when
  focused**: `xdotool windowfocus` it before `ravclick.py`, or a level up's CHOOSE A SPELL ignores the click.
- **Computer Control from `fightcc`-style clicks** took on the program each time. In DOSBox, after the
  first click had taken the mouse, it missed members, and their turns waited. Check each member's box
  (its click shows COMPUTER CONTROL IS ON or OFF), or let `ravfight.py fight` take the waiting turns.
- **Tyr's thieves from `ravager-after-ambush`**: `ravgo.py y 1224`, then `ravgo.py y 1232 x 1839` (twice
  when a passer-by blocks the gap at x 1248) reaches the talk at (1825, 1269) in both. A level up for a
  test there: `ravlevel.py set 0 45707 3 11,12,17 5,6,7` once the fight starts. Ar'Anda gains her 6th
  preserver level at the first kill's XP and gets CHOOSE A SPELL on her next turn, in the fight.
- **Where the game's memory is**: since darksun-recompiled's load-segment move (2026-12-01,
  logs/2026-12-01-recompiled-load-segment.md) the program loads both games at 00A0h (PSP 0090h), 102h
  paragraphs lower than DOSBox (01A2h; before, 0810h, 66Eh higher), so a fixed address such as the
  sequel's known-spells bitset (3F3DCh in DOSBox) is 1020h lower. Work it out from the data segment.
  Free memory with the map open there (2026-12-01, with the overlay modules below the video memory
  fitted to the room missing, recompiled #54): Shattered Lands 65,040 bytes at the slave pens, in one
  piece, the same after 24 inventory and USE screens, a fight and a rest (DOSBox 96,960; it was 30,464;
  under DOS the overlays share one 33 KB buffer, there every module is in place), the sequel 82,992
  after the ambush (DOSBox 69,312; it was 45,840). In a fight Shattered Lands dips about 3 KB, so the
  dice log's "Memory is in pieces" (largest piece under 64,000) can still show there, with one piece.
  The Loader's "no room for the game's overlay buffer" was a false alarm there: the program skips the
  overlay manager's start, so the game makes no buffer (the heap the same as DOSBox's, block for block); the
  Loader no longer says it there (6aef1ac2).
- **The helpers' far-call tricks and the program** (2026-11-28, logs/2026-11-28-ravager-recompiled-parity.md): the
  program lifts a `RET` or `RETF` as the routine's return to its caller. DSCLOG2's FAR_NEAR reached its near routine
  by pushing the routine's offset and a RET, so the program returned instead and the sequel stopped at its first map
  loop (`no function at C08C4`, then a stack overflow); it is now an indirect near call. SL's DSCLOG still goes into
  its tail by a pushed address and RETF (TAIL_CALL, TAIL_GO): the program resumes there by its runtime, but **the
  `ret` after each `call tail_go / dw X` stub and the tail's routines must be in the build's entry list**, or a
  fight froze (no grid crosses, L, Tab and Enter dead) and the inventory crashed the program. Add the stubs' returns
  (the listing's `call tail_go` offsets + 5, at B0100h) to `build/ds1o/misses.txt` after a helper change, and play a
  fight and the inventory with the Loader attached (`converge_mod.sh` reaches neither). The code after a CALL inside
  a function is not an entry: lifted as one, the fountain fight went astray (the program no longer notes those).
- **The program's game clock in the sequel**: the AIL timer's own stack is in its code segment (SS = CS), and the
  program dropped its BIOS-chain callback at 40A39h as "built on the stack", so 0:46Ch never moved: M never closed
  the map, and the helper's timed keys stalled. darksun-recompiled's `note_miss` now drops a stack address only
  when SS is DS. Check 0:46Ch advances (`ravdice.py`'s AGE line moves, or read it) after a program change.
- **Recompiled and DOSBox played side by side** (the sequel from `ravager-after-ambush`, SL from `fountain-user`
  and `pens-after-arena`): the same picture but for the pointer (compare 320x240 grabs row by row, a row up or down:
  the two stretch 200 rows to 240 on different rows), the same keys (M, U, I, L, 5, 6, F5, F9, Tab, Enter, Escape),
  the same log lines. `combat_log_open` in the Loader's settings carries L's choice from one run to the next, so
  start both games with the same setting before comparing the log panel.
- **The sequel's message box on the program** (2026-11-29, logs/2026-11-29-ravager-popup-pause.md): on screen as long
  as DSCLOG2 waits (0.04 s), where DOSBox's USE screen keeps it 0.18 s more. Timing tools for it: `ravmsgtime.py`
  (rav.pid pointed at the program's pid, `BBOX=65,112,255,142` for its 320x240 window at 0,0).
- **`ravroute.py TX TY`** walks the sequel's leader over any distance by the live walk grid (press 6 first).
- **A look click on the program** (2026-11-30, logs/2026-11-30-ravager-templar-quarter.md): focus its window first,
  and aim at the middle of the figure's drawn body (Oberhan: his thing's top-left + 22, 17); at the top-left the
  click found nothing. `ravload.sh` run while the program's window sits at 0,0 sends DOSBox's load clicks into the
  program (its party walked off): start the program after DOSBox, or move a window first.
- **Helper code only the Loader reaches needs a run with the Loader attached** (2026-11-29,
  logs/2026-11-29-recompiled-sewers.md): darksun-recompiled's converge run plays headless, without the
  Loader, so a load of a save on the program with the dice log attached can stop on "no function at
  B6BCD" and the like. Relift from that run's misses (`tools/find_funcs.py`, `tools/lift.py`, `cmake
  --build`), load again, and repeat until a load says none; then `tools/entries.sh save build/ds1o <mod>`.
  The dsun.log's "sent on to B010:xxxx, inside a function" lines that stay after a relift are left to a
  caller's resume block and are harmless.
- **A hang: find the loop, then compare memory with DOSBox at the same step.** `gdb -p PID -batch -ex
  "thread 2" -ex "bt 14"` names the lifted functions on the game thread (their names are the original
  linear addresses); the CPU's registers are the raw bytes at `&g_cpu_state` (ax +0, bx +4, cx +8, dx +12,
  si +16, di +20, bp +24, sp +28, cs +32, ds +34, es +36, ss +38; the guest memory's host pointer at +48), and
  a `watch -l` on that pointer + a linear address catches the lifted code that writes a guest byte (the
  Loader's own writes go through /proc and don't trip it). Try the plain game too (`DS_GAME=ds1`, `--build
  build/ds1`, no `--cd`): a hang there is in the translated game, not the helper. The grate hang was the
  game reading a null animation pointer and walking the interrupt table; under DOS the table's contents
  end the walk, on the program they never did (recompiled #27 changed the unused vectors' segment).
- **Make a lifted routine fail** (2026-12-27, logs/2026-12-27-save-after-a-failed-one.md): changing the game's code in memory does nothing on the program. With gdb, break
  on the lifted function (`ds1o_fn_D3C24`; `$rdi` is the CPU at its entry), `finish`, and write its answer into ax (+0). The program stands still while gdb is
  attached, so arm it in a Python script that detaches by itself.
- **On a wide page of the sequel's, `ravclick.py` never arrives** (the inventory on the program: "pointer (160, 3)"), and walks the pointer out of the window. Put it back with
  `xdotool mousemove 165 150`, and click the page's buttons at their places in the window.
- **A full disk** for a test: the game's folder on a tmpfs of its own (`mount -t tmpfs -o size=400m`), filled with `dd` once the game is loaded.
  Wake's needs `ravdice.py` beside it with `RAV` its folder, for the Loader tells the game of the full disk (2026-12-29).
- **The sequel's `ravclick.py` needs DOSBox's window at 640x480**: a DOSBox window resized to 320x240 (to
  match the program's) makes every click land in the wrong place.
- **Rebuild the program's mod entries before a comparison** (2026-11-29, logs/2026-11-29-recompiled-ravager-offices.md):
  the program runs the helper lifted into its `build/ds2o` (or `ds1o`) when that was built, not the helper in the
  mod's `dos` folder now. A `ds2o` built that morning drew the save window's old "PAGE 1 / PGUP PGDN" text where
  DOSBox had the PAGE 1-4 and QUICK buttons (#374). Check the build's time (`ls -la build/ds2o/image.bin`) against
  the mod's last helper change, and if older: `tools/build_mod.sh <mod>/obsidian-edition ravager` (and without
  `ravager` for SL), then `cmake --build build/cmake`.
- **Two windows at 0,0 take the X pointer from each other**: with the program's 320x240 window over DOSBox's corner,
  `ravclick.py` on DOSBox's pid stopped moving its pointer once the X pointer sat on the program's window (its
  report stays at the old place). Raise DOSBox, put the X pointer in its window clear of the program's, click once to
  capture, then go on (or keep DOSBox at 360,260 as above).
- **Using an item on a thing in the sequel** (Fayina's key on the storeroom door): drop the item beside the thing,
  a look click on it (it goes on the pointer, mode 3), then a click on the thing. Carried there from the pack it does
  nothing (THE DOOR WON'T OPEN). The scripts say which item works on what: MAS `op 112 (-item, -object, address,
  GPL)`; a talk's person is `op 110 (address, GPL, -object)`, a look's use `op 109 (address, GPL, -object)`. Find
  a person by her lines (`gpl.load_scripts`, `gpl.strings`), then her object among the things (DS:67BBh, 25h
  bytes each, the object at +1Bh, top-left +3/+5, feet +0Ah/+0Ch).
- **Taking a container's items**: a click on each cell, then on the leader's figure on the map (the things' +3/+5
  minus the view DS:1408h); T did not take them. The window stays open when emptied; Escape closes it.
- **The game clock** runs in real time, not with the party: +1 game second every 64 ticks of the 96 Hz timer
  (1.5 a real second) while the walk pointer is up, out of a fight and with no menu (SL 25D62h, the sequel
  2A1EFh, the same code), +60 a round in a fight (SL 57431h, the sequel 5B5B0h), and a rest's minutes through the
  pass-time routine (SL 78AC2h, the sequel 82C85h); DOSBox's cycles don't change it. Two runs of the same steps
  differ in time (and in regeneration: a member's HP) by how long each took. Read it with the scale DS:9C0Ah and
  the dword at the far pointer DS:9C0Ch (scripts: variable 89h, index 29h).
