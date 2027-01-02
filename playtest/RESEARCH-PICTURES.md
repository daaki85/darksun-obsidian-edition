# Research recipes: sounds, pictures and timing

Part of the playtest guide's [research recipes](RESEARCH.md): read the [startup procedure](PLAYTESTING.md#startup-procedure) before any in-game test. Tools:
[TOOLS.md](TOOLS.md).

- [Sounds](#sounds)
- [See-through figures](#see-through-figures)
- [Pictures, the picture store and memory](#pictures-the-picture-store-and-memory)
- [Frame rate and cycles](#frame-rate-and-cycles-frameratepy)
- [The picture and the music device](#the-picture-and-the-music-device-picstartsh-picpatternsh), and [zooming the view](#zooming-the-view-vga-tests-2026-11-19)
- [The figure prototypes in the game](#the-figure-prototypes-in-the-game-outfitgamepy)
- [The docs' pictures, one by one](#the-docs-pictures-one-by-one): an index by file name, then the recipes
- [Research with pictures, not for the docs](#research-with-pictures-not-for-the-docs): outfits and portraits, dust, the map at night, an icon's shimmer, the Loader's
  window in the container, video for a trailer

## Sounds

### Recording and matching a sound

- **Hearing the game**: start.sh sends DOSBox's sound to a file when `PT_AUDIO` names one (`export PT_AUDIO=$WORK/audio.raw` before start.sh or loadsave.sh; else
  /dev/null): raw 16-bit stereo at 44100 Hz, about 176 KB a second, real time.
  - **Which clip played**: note the file's size before and after an action, then `python3.13 soundmatch.py $PT_AUDIO A B clip.wav...` gives the loudest sample and
    how well each clip matches (r about 1.0 for the one played; 0.04 for another).
  - **A sound on demand**: `playsound.py N` has DSCLOG play sound N (its SOUND_REQ). The game plays nothing much by itself while the party stands about.
  - **In the sequel**, `PT_AUDIO=FILE` before `ravstart.sh` or `ravload.sh` records it the same way, and `ravsound.py N` has DSCLOG2 play it. Its fight sounds mask
    the breath of a hide (r 0.11 over the whole fight); a hide heard alone matched r 0.996.
- **A sound under the music, on Recompiled** ([log](logs/2026-12-26-draj-three-stories.md)): `soundheard.py $PT_AUDIO A B 72 53 36` takes the
  sounds by number out of the game's files. r is 0.15 to 0.25 for the one played and 0.03 or less for the others. `--dosbox` for a recording of
  DOSBox's, where r is near 1, and `--rav` for the sequel's sounds.
- **Stereo and echo, on Recompiled** ([log](logs/2027-01-02-stereo-and-echo.md)): start it with `DS_SOUND_STATS=1`, and its log has each sound with its place, whether
  it rings, and the picture's middle. `soundsides.py WAV LOG` compares them with a recording by `--wav`. The FM music hides the effects: its two ears differ by
  half a sample, so right minus left is never 0. Silence it in a copy of the program first (FM and CD set to 0 in `audio.c`'s `render`, never committed).
  `PT_AUDIO`'s file runs faster than the clock, so a time in the log isn't a place in it; `--wav` keeps step.
- **The recompiled program's sound into a file**: `PT_AUDIO=FILE` before `start_recomp.sh` (`loadsave.sh` with `PT_TARGET=recomp`) or `ravload_recomp.sh`, as for
  DOSBox: raw 16-bit stereo at the program's **49,716 Hz** (`soundlevels.py --rate 49716`; in the sequel `--pid $(cat $WORK/dsun.pid)` too).
  - The program's `--wav FILE` writes an empty file while a sound device is open.
  - **Its music is in the recording**. Silence Shattered Lands' FM music with `DS_MT32_PORT=1`, which sends it to an MT-32 that is not there, as GOG's copy does in
    DOSBox here. For the sequel's CD music `RAV_NO_MUSIC=1` before `ravload_recomp.sh` takes the folder's `MUSIC` link away (DOSBox with the kit's cue has none).
  - `DS_TRACE_OPL=1` puts every mixer write in `dsun.log` with the driver's call (`ADV 8 +0CAD (0000 0050 ...) -> 0225:0099`: the set-volume call, volume 80).
- **Recording DOSBox-X's sound**: `SDL_AUDIODRIVER=disk SDL_DISKAUDIOFILE=FILE` works for it too (SDL2), but the raw file is 48,000 Hz (DOSBox-X's default `rate`),
  not 0.74's 44,100 ([log](logs/2026-11-28-ravager-voice-volume.md)).
- **Shattered Lands' music in DOSBox records as silence**, for GOG's copy plays an MT-32 by MIDI. For the Sound Blaster's FM music, which the recompiled program
  plays, put the sequel's `SOUND.CFG` in the game folder (`cp $WORK/rav/SOUND.CFG $WORK/inst/SOUND.CFG`: `sbp2fm.adv`, ADV 11; keep GOG's and put it back after) and
  start with `PT_NO_LOADER=1 sh start.sh`: the opening's music is in the recording. Or choose the Sound Blaster's in the test copy
  ([log](logs/2026-12-27-music-on-pages.md)).
- **Two recordings of the same music, lined up**: logs/files/2026-12-13-sound-levels-cdmatch.py (a CD track:
  sample against sample, r 0.996 between DOSBox and the program) and -fmmatch.py (FM music by its loudness
  curve: two emulations of the chip don't match sample for sample).

### How loud a sound is

- **One step for a loudness comparison: `soundlevels.py [--sequel] [--pid PID] [--rate HZ] [--gap S] N...`**
  ([log](logs/2026-12-13-recompiled-sound-levels.md)): it asks for each sound, waits, and prints the
  loudest sample and the loudest 400 ms RMS of its stretch of `PT_AUDIO`'s recording. The same list on two
  engines gives a table to lay side by side: DOSBox 0.74 and the recompiled program agree within 0.02 dB RMS on
  every sound tried (the loudest samples differ by up to 0.3 dB: the two record at different rates).
- **What the loudness means** ([log](logs/2026-11-09-sounds-louder.md)): the game's fight sounds peak about 2,960, RMS -27 to -31 dBFS. DOSBox plays every clip at the
  same peak, so a quiet clip can only be made denser (make.py's soft-limiter drive): hide is -27.5, pick -30.5 dBFS.
- **A sound's descriptor**: +6 is its priority, and the game skips a sound lower than the one playing. **+0Ah (6Eh) is not a volume**
  ([log](logs/2026-11-10-sounds-denser.md)): set from 20 to 127 the output peaked at 2,957 each time.
- **The sequel's sounds for a level**: `RAV_FULL_VOLUME=1` before `ravload.sh` or `ravload_recomp.sh` writes the roster's volume full, as the Loader's launch does (the
  kit's start does not: a loaded save plays at its stored 63).
  - **The CD's music**: `RAV_CD_MUSIC=1` before `ravstart.sh` mounts the CD with its music tracks (GOG's `game.ins`, its `music\TrackNN.ogg` made
    `MUSIC/TrackNN.ogg`: apt's DOSBox 0.74-3 plays them). `RAV_MENU=1` stops either engine at the title menu, where track 2 plays.
  - **Sounds 1 to 3 are loops, played at volume 80** (`SOUND003.VOC` goes on past five seconds). A sound asked for while one plays may stop the loop, may not play,
    and may come out at the loop's 99h, 5.2 dB up, in either engine. For a level, ask from silence or after a plain sound (40, 50, 100), never after 1 to 3.

### The volumes and the preferences window

- **The sound effect volume sets the ceiling** through the card's mixer: the driver writes the mixer's voice register (04h) for a sound it starts, both nibbles (127 x
  volume) >> 10. The rule and every step's number: [sound/README.md](sound/README.md).

  | Volume of 127 | Register | A full-scale clip comes out |
  |---|---|---|
  | 63, the game's | 77h | 20.8 dB down in 0.74 (its loudest sample 2,964) |
  | 80, the sequel's narration (its sounds 1 to 3) | 99h | 15.6 dB down in 0.74, 24 dB in DOSBox-X |
  | 127 | FFh | full scale |

  The Loader starts Shattered Lands at 79 in DOSBox-X (as loud as 0.74 at 63) and the sequel at 127 (`sfxvolume`).
- **The bytes** ([log](logs/2026-12-14-music-volume-notch.md)): Shattered Lands keeps three together, DS:232Eh the music volume, 232Fh the sound effect volume (0 to
  127) and 2330h the top of the music bar (file 4AC8Eh: 100, 63, 100). A save writes them into the roster's PREF 100 (+2, +3, +4) and a load takes them from it.
  **`volbytes.py`** prints them from the running game, or from the rosters named (`--sequel`: Wake of the Ravager's DS:26B4h to 26B6h).
- **The music driver takes 0 to 100** and cuts a higher volume down (3B11Ah). After each hand-over (a load, the music switched on, an arrow) the game makes the bar's
  top whatever volume the driver cut.
- **The window**: Escape, then Options (240,67). Escape closes it. Opened with the music playing, it reads the driver's volume back into DS:232Eh.

  | In the window | Shattered Lands | Wake of the Ravager |
  |---|---|---|
  | The music's note, which switches it (as F4 on the map) | (112,72) | (112,73) |
  | The first bar | the music's volume: arrows at 124,72 and 218,72, six a press | MESSAGE DELAY (the word at DS:26B7h, 20 to 100): arrows at 123,73 and 218,73, eight a press |
  | The second bar | the speaker's: arrows at y 91, seven a press, top 127 | SOUND EFFECT VOLUME |
  | Under them | the difficulty | GAME DIFFICULTY, and a line that names the bar whose arrow the pointer is on |

  In the sequel, switching the music on draws the first bar from the two music bytes (full, 255 of 255) until an arrow draws the delay again: the game's fault, the
  same with GOG's roster by its code.
- **A start over a roster of the test's choosing**: `PT_ROSTER=FILE sh loadsave.sh NAME`, and the same variable for `start_dosboxx.sh`. The Loader's start sets the
  roster's volumes for the engine (`dsloader/sfxvolume.py`). With no engine chosen in `settings.json` and no DOSBox-X found, `start.sh` is GOG's DOSBox's side of it.

### The games' sounds

- **The game's table of sounds**: at load segment + 3A98h, offset 08A2h, 6 bytes each: +1 the kind
  (5 a digital clip), +2 a far pointer to a 12-byte descriptor (+7 its BVOC). 0-130 are digital,
  131-180 another kind (4), past 180 other data: a BVOC numbered past 130 isn't played by its number
  (the mod's 140 and 141 were silent until DSCLOG lent itself entries 131 and 132 for the call), and
  the game keeps the last clip loaded under a number (one lent entry for both sounds played the
  first again).
- **The arena's crowd is a sound that never ends** (58, a 3 second clip repeated 100 times, priority 2): anything of priority 1 stays silent
  there ([log](logs/2026-12-30-quest-reward-sound.md)). The recorded test of a quest's sound: `startat.py 0x2a 30 10 --run
  1602ee8710140087004a` runs an award, and a box about it waits for a click. A test award can bring a new level's windows, so start the
  recording's stretch before the click.

## See-through figures

- **`ghostchk.py`** shows DSCLOG's block (GHOST_SEG), GHOST_ON and the tables; `ghostchk.py 0` marks
  thing 0 (the leader) see-through and has the view drawn again, for a look without a fight or a
  spell; `ghostchk.py 0 1` marks things 0 and 1 (each call replaces the marks). Outside a fight the
  party is one figure, the leader's; walking, it spreads into four. The live table of vectors
  (segment 0, 4 bytes each) shows which handler has each; **the install's bytes turning up twice in
  the image means two probes on one vector**, not chance ([target AC
  255](HISTORY.md#two-probes-on-one-vector-target-ac-255)).
- **On Recompiled, the party's members see-through while they walk** ([log](logs/2026-12-29-soft-shade-and-dust.md)): write a bit a member
  into the helper's header at +204 (STEALTH), again every 20 ms, as the game clears it. The save `fountain-user` has a real hide: its thief hides at
  the start of the fight on some rolls.
- **A big frame see-through** ([log](logs/2026-11-06-see-through-after-fix.md)): `bigthings.py` lists the
  map's things with their pictures' most runs (near the pens' gate none past 164); `setpic.py THING
  PICTURE` draws a thing with another picture in memory (picture 459, a tuft of grass of 563 runs;
  put the old number back after), and `pastblock.py save|cmp FILE` keeps and compares the 4 KB past
  GHOST's block. Past 192 runs only the frame's top is drawn see-through, by design.
- **In a fight** ([log](logs/2026-11-05-fight-test.md)): seen from a real hide and a real Invisibility. The
  pale bits behind a walking figure are the mod's dust (dust.py), not a smear: solid figures leave
  them too, and a full redraw clears them; an END menu left up keeps them on screen.
- **A hidden walk to Move 0, and the turn's end** ([log](logs/2026-11-06-solid-frames-turn-end.md)):
  `walkprobe.py N X Y DIR [SECS]` clicks, then keeps a window grab with N's position, whose turn and
  DSCLOG's STEALTH word (header +204) as often as it can (about 50 a second). **Since GHOST_UNION**
  ([log](logs/2026-11-06-solid-at-turn-end.md)) the figure is solid about 0.1 s after the hiding ends, in
  the next enemy's turn, if that enemy steps or swings; one that does nothing redraws nothing, and
  the old wait applies: the figure keeps its see-through picture through the enemies' turns and is
  drawn solid when a party member's turn begins ([the old wait](HISTORY.md#see-through-figures-at-a-turns-end)).
- **`ghostclear.py [TRIALS]`**: at each enemy turn's start, Cermak marked see-through with
  GH_CHANGED set, the byte and the turn read every 20 ms: whether GHOST_UNION cleared it within that
  turn. `markmember.py THING|none CHANGED` writes GHOST_TAB and its changed byte (GH_CHANGED) by
  hand.
- **Pointer trails**: sweeping the pointer with `xdotool mousemove_relative` (DOSBox takes only
  relative moves) while asking for view redraws (DSCLOG header +242 = 1, 30 a second) showed no
  trails, before or after the fix (interrupts off again while DSCLOG draws: DRAW_MASKED).

## Pictures, the picture store and memory

### Memory and the picture store

- **Memory**: `memaudit.py` lists every DOS block (the game's, DSCLOG's, the overlay buffer, the
  see-through tables, the music buffer, free) and the heap; `memsample.py LABEL` gives one line (free
  DOS memory after the game, more while the inventory or USE screen is open); `dacwatch.py SECONDS`
  shows DSCLOG's palette copy changing (every 30 s where the game cycles colours); `ghostwatch.py
  SECONDS` counts samples with GHOST_ON 0. The current figures are in [where DOSBox's memory
  is](../obsidian-edition/DEVELOPMENT-INTERNALS.md#where-dosboxs-memory-is); the history is in
  logs/2026-11-08-memory-pass.md and logs/2026-11-09-memory-pass-2.md. Comparing builds: [builds,
  the Loader and the tests](PLAYTESTING.md#builds-the-loader-and-the-tests).
- **The picture store** ([log](logs/2026-11-09-missing-figures.md)): the store and its table of 300 picture slots (load segment + 3E60h; DS:1F84h the slots taken) are
  given back only at an area load. The game's store is 741,376 bytes (DSUN.EXE 60D9Bh), and the mod's 1,789,952 (`picture_store`).
  - **How full it gets**: the pens load 203 of the 300 slots on arrival, and walking about adds none (`slotcount.py` at each stop;
    [log](logs/2026-11-09-picture-slots-explore.md)). Fights add a few (bodies, dropped items, spells). Wake of the Ravager's "graphics disappear" note is this same
    limit.
  - **What the mod does about it**: the Loader leaves a figure undressed when the store has no room (`_room_for`), and puts a re-dressed picture into a slot the game
    already has (`sprites.Dresser._in_store`, [log](logs/2026-11-09-picture-store-fix.md)). DSCLOG's PIC_REUSE reuses free slots past 300. So `cachelist.py`'s count no
    longer climbs one a gear change: a new slot only when the outfit is bigger than any free one.
  - **Figures gone from the map** (the party, at times the foes, not drawn though their places are right; clicks on them miss) mean the store ran out. Check
    `cachelist.py` (slots taken) and `cachelist.py all` (the last slot's place + length against 1,789,952), and reload the save or change area to start afresh. I then
    Escape draws them again for a while. How it was found: [the picture store](HISTORY.md#figures-gone-from-the-map-the-picture-store).
- **The store itself** ([log](logs/2026-11-09-picture-store.md)): an XMS block behind the game's paged
  memory manager (handle DS:4C33h, pages through the directory at DS:42D2h); in DOSBox it was guest
  RAM at 110000h, XMS pages 2-2Fh in one run. `picstore.py` finds it and checks every in-memory
  picture against its store bytes (`check`; all should match), lists the STALE cells (`stale`) or
  dumps a slot. The picture pool is 60,000 bytes; opening the inventory (I) puts every picture out
  of memory (`cachelist.py`: 0 in memory).
- **Pictures after RESTART** ([log](logs/2026-12-27-small-faults.md)): test a new game after RESTART too, from a map with many pictures (the pens), for the last game's
  slots must be given back there. Watch the slots taken (DS:1F84h): they drop to about 10 as the arena opens. The pool is whole when its free blocks (DS:8E94h, 8 bytes
  each) and the pictures in memory add up to 60,000.
- **The inventory and the picture cache**: opening it puts every picture out of memory, and its
  icons are loaded through the same cache and let go once drawn, so at 300 slots they are free for
  reuse. PIC_REUSE searches round from after the last slot it reused ([why](HISTORY.md#slot-reuse-and-the-inventorys-icons)).

### Watching what is drawn

- **Watching figures and pictures**:

  | Tool | What it shows |
  |---|---|
  | `figwatch.py SECONDS [EVERY] [TAG]` | passive, no writes: each member's screen place, its map record's +0 (80h: not drawn), its picture slot (+0Fh) with that slot's number and flags (2: in memory), the draw list's order and the member's place in it, and a strip of grabs round each figure |
  | `drawlist.py [all]` | the draw list at DS:6690h, kept in rising y: the drawing finds its window DS:57CAh-57C8h by a scan that stops at the first y past the view |
  | `cachelist.py [all]` | the picture slots |
  | `poolfree.py [SECONDS]` | the picture memory's free bytes, DS:8E94h |
  | `figcheck.py LABEL` | a grab before and after DSCLOG's VIEW_REDRAW (header +242), and the pixels changed round each member: a figure missing then drawn shows hundreds |

  An inventory move in a test: `click.py` the item, then the place.
- **One map thing drawn with another picture** ([log](logs/2026-12-14-celgor-own-figure.md)): a thing's +18h
  is its picture, +0Fh the cache slot holding it (FFFFh none; the slot table is 300 entries of 16 bytes
  at (load_seg + 3E60h) * 16, +0 the picture held). Write the new picture to +18h and FFFFh to +0Fh,
  then have the view drawn again (DSCLOG's redraw word, `shadows.redraw`): the game loads it at the next
  drawing, and picture + 1 in a fight, as for any thing. Without a redraw nothing changes on screen
  until the game draws the view for its own reasons (the inventory opened and closed does). The object
  keeps its own picture, so a thing made afresh (an area change, a script's 25h) comes back with it:
  `celgor.own_figure` writes again each pass. `/tmp`-style checks: list the things of a picture and
  their slots, and the slot table's entries for the pictures (both with `live.py`).
- **A thing of ours that comes and goes on the map** ([log](logs/2026-12-26-crowd-comes-in-once.md)): read the map's list (DS:6690h, a far
  pointer to 8 bytes a thing; DS:57C8h the count) a few hundred times a second. If the thing leaves it and comes back, a script sets
  it down anew: some of the game's scripts, the arena's GPL 2 for one, run again on every pass of its loop. A layout with an error
  is left out of the kit's start without a word, and so are the maps that need it: print `areas.LEFT_OUT` after
  `launch.prepare_patched_game`.
- **A person of the map told to follow the leader**: write 0, 0, 11 (three words) to the thing's order row. Rows are 13h bytes, one a
  thing: *Shattered Lands* (load segment + 3972h):08A6h, Wake (data segment - 47E0h + 3F49h):08A3h. Pick somebody with a free way to
  the party: some never set out. How often the thing's own record changes tells whether it moves at its own pace (about 2 a second
  standing; 50 was the fault). Never save after it.

### Filling the store for a test

- **Changing outfits for a test**: `outfitcycle.py MEMBER SLOT N` changes an outfit N times (waiting for the Loader's copy to be written, not for the slots to grow) and
  prints slots, STALE, the store's end and whether the figure is drawn each time. `randout.py N [SEED]` puts random items of member 0 on and off. `fillcache.py` is of no
  use now: it waits for the slot count to grow, which the store's reuse stopped.
- **Lots of items on the ground** ([log](logs/2026-11-09-picture-slot-reuse.md)): `giveitems.py MEMBER N
  [FIRST]` gives items of different objects (each its own picture) into free backpack cells in
  memory (12 cells: then "no room"); `groundfill.sh CYCLES [FIRST]` gives Gerakis 12 and DROPs each
  (I, his portrait 20,20, a cell then DROP at 213,134; cells x 195/213, y 26-116), cycle after
  cycle, printing `slotcount.py` (slots, store end, in memory, STALE, and PIC_REUSE's reuse count
  `pf_count`, read through a symbol map). Dropped items pile on the party's square: walk off to see
  them. `slotcheck.py`: every map thing with a slot finds its own picture there, every wall's slot
  taken; six entries of the thing table naming slot 0 with nonsense pictures are the table's unused
  ones (the same on a fresh load). From `pens-thornwall-rack` 145 items took the table from 203 to
  300 in nine dozen (about 40 s a dozen).

## Frame rate and cycles (framerate.py)

`python3 framerate.py 20` walks the party back and forth (screen 40,104 to 280,104, a click every 3 s) for 20 s, out of a fight, and prints:

- the frames shown a second (DSCLOG's flip_count), and those steady pace left undrawn (pace_skipped)
- the steps run and lost (pace_ran, pace_lost: steady pace on only)
- the main loop's passes
- the BIOS clock and the game's clock (96 a second) against real time
- the leader's map units a second **while walking** (the waits at a target left out)
- DOSBox's CPU

It finds the helper's counters from a symbol map of the helper as built. `PT_CYCLES=N sh start.sh` (or before loadsave.sh) sets DOSBox's cycles; settings are changed with
`launch.save_settings` before loading. From `fountain-user` after its fight the clicks land in the fountain and nobody walks (0 map units/s): measure from another save.

**The rings' cost** (2026-11-16): `ringall.py [N | all | still | clear] [KIND]` puts a ring under
every thing on the screen (still: all but the party) straight in DSCLOG's table, for a framerate
run without the Loader's say; the Loader writes its own table only when it changes, so they stay
until Alt or a fight's Tab ring. DSCLOG goes round every marked thing's ring at each floor pass,
on the screen or not: 16 rings (4 under the walking party) took the walk from 155 to 122 map
units a second, 87 marked across the region with one in view from 134 to 120, and a ring's
thickness made no difference. Put the party back first (`walkto.py 1672 344`, `viewto.py 1672
344` from `pens-after-arena`): a run started from wherever the last one ended walks into a wall
or drags the view along, and its numbers aren't comparable (0 map units a second once).

How the game paces walking: its timer (DSUN.EXE seg 1DF3:29E8h) sets DS:1F7Eh at each tick of
the game's clock (DS:11D6h, 96 a second); the step (1DF3:26DCh) runs only with it set and clears
it. A tick passed while a frame draws is a step lost.

**Comparing two builds**: run them **alternately in the same session** (before, after, before, after) rather than against an older table. Runs of one build agreed within
0.3 frames a second, so a difference of 1 is real, and a loaded game's first run is as good as later ones. `framerate.py` takes the symbols from
`obsidian-edition/dos/dsclog.asm`: for another build's EXE in `dos/`, set `DSCLOG_ASM` to that build's source, or it reads the wrong counters. Put the EXE back and `cmp` it
afterwards. [A script that does it](logs/files/2026-11-08-drawing-savings-runs.sh), [its results](logs/2026-11-08-drawing-savings.md), and the older measurements:
[HISTORY.md](HISTORY.md#frame-rate-measurements).

**Two engines' speeds** ([log](logs/2026-11-19-dosbox-x-engine.md)): the same cycles do less
on DOSBox-X than on 0.74, and each core has its own pace, so a speed is found by walking, not by
the number. `framerate.py` reads its own game's pid (`live.py`'s: `dsun.pid`), so it measures a
DOSBox-X or a DOSBox under another name beside the shared one. A fresh start for every run, the
engines in turn in one session, `framerate.py 20` from `pens-after-arena`; match the steps run
and lost and the map units a second (within 2 between runs of one setting), then the frames.
0.74's 35,000 on its dynamic core is DOSBox-X's 42,000 on its dynamic core, 20,000 is 22,000, and
GOG's 7,000 (0.74's normal core) is about 8,000 on DOSBox-X's normal core; `dosboxx.SPEEDS` has
them. DOSBox-X's own speeds for a test: `cycles=N core=normal|dynamic` after the program on
`start_dosboxx.sh`.

### The wide view's frame rate on Recompiled

From [an hour of walking in both games](logs/2026-12-31-night-light-playtest.md).

Read both counts on F12: the window can show the pointer and camera again without a new game picture.
For timings take a timestamp after each `game_present` in `runtime/host.c`, with `pictures`, `g_game_pictures`,
`showing_wide` and `wide_zoom_get()` (12 means 3×). Take differences within the walk only. Near the end of
`redraw` in `runtime/wide.c` record the elapsed time, the part around `light_world`, the number of sources at
`shed_lights`, and the time in `cast_sun` since the previous draw. The lighting time is already in the redraw.
`DS_WIDE_LIGHT=0` also drops moving shadows and relief. For the separate checks set only `DS_WIDE_SUN=0`
or only `DS_WIDE_RELIEF=0`. Check `sun.on` and `sheet->has_relief` in play. With moving shadows off,
`sun.minute` stays at zero. Read the game's clock instead.

- Teaquetzl from `selling-junk-celgor`, `startat.py 0x0B 22 33`. Walk north and south at x 360, reversing at
  y 552 and 744. The two wall torches are in reach of the wide view by night. In Tyr from
  `ravager-after-ambush` walk at x 1240, reversing at y 1240 and 1448. Use held arrow keys, release before
  reversing and allow for another step. Read the leader's feet as `startat.py` does. In Tyr the leader is
  member 2, so give that member the single lantern (`lightprobe.py 0 0 2 0`). In Teaquetzl use `2 0 0 0`.
  For the four together use `2 2 2 2`. Those light the picture alone. Disable both kinds of save first.
- After setting the time allow about 20 s for a new hour, check the picture, then measure. Keep any
  screenshot outside the walk. A test across sunset can start the clock at 17:59:16, walk 15 s, then
  measure another 65 s. Check for the actual quarter change before attributing a hitch to it.

## The picture and the music device (picstart.sh, picpattern.sh)

The Loader's **Picture** (plain, scanlines, tv, sharp: `launch.display_lines`) and **Music device**
(`midiout.py`) are DOSBox settings, so most of a check needs no game
([log](logs/2026-11-17-picture-music.md)).

- **Without the game or the lock: `sh picpattern.sh win:3:scanlines win:4:sharp full:3:sharp`.** A
  DOSBox of its own shows a pattern in the game's screen mode (13h) with the Loader's display lines
  for a window (`win`) or full screen (`full`), a scale and a picture; it prints the settings, the
  window's size and any complaint of DOSBox's, and grabs the window (the whole screen for `full`)
  to `$WORK/picpattern/`. It runs on its own display (`:57`, 1920x1080, so the 1280x960 window and
  full screen fit, which `:55`'s 1024x768 can't show) and under another process name (a copy of
  the program called `dbpat`), so it never disturbs a play: `live.py` reads the game recorded in
  `$WORK/dsun.pid`, but with none recorded it takes the newest process named dosbox, as some older
  tools always do, and `picstart.sh` kills every one. **A second DOSBox still named dosbox can be
  taken for the game.** Its window's class is the program's name (`xdotool
  search --class dbpat`).
- **In the game: `sh picstart.sh PICTURE [SCALE] [OUT_DIR]`**, under the lock. A start of its own
  (not the kit's 320x240): `pens-after-arena` loaded with `click.py` alone, which works at any
  scale because it moves the hand until the game's pointer reads the place; then the window's
  size, `picmove.py DX DY` (the hand moved, how far the pointer went), a grab (`import -window`)
  and DOSBox's log. It writes `window_scale` 1 and the plain picture back to settings.json as soon
  as the configuration is written, so a run cut short still leaves the kit's settings. About 75 s
  a picture.
- **The kit's own start never changes with the picture**: at `window_scale` 1 the Loader writes
  `scaler=none` whatever `picture` is stored (`tests/test_launch.py`).
- **What Linux's DOSBox 0.74-3 can and can't show.** It has no DirectDraw: GOG's `output=ddraw`
  is refused ("not a valid value... reset to surface") and the plain surface used. Windows open at
  their sizes with every picture, and OpenGL (`opengl`, `openglnb`) works under Xvfb. Full screen
  with the surface output is not stretched (the picture sits unscaled, and partly off the screen
  under Xvfb), so only Sharp's full screen can be judged here; Scanlines and TV in full screen, and
  how DirectDraw smooths a window's stretch, are for the owner's Windows.
- **Reading a grab for scanlines**: sum a column's pixels down the picture (`PIL`): at Triple a
  game row reads lit, lit, black, with the black line twice under three rows in five (the aspect
  correction's line table); TV reads full, about 5/8, about 1/3.
- **The music device can't be heard here**: the container has no ALSA sequencer ("ALSA:Can't open
  sequencer", then "MIDI:Opened device:none" in `dosbox.log`), and the Windows device list
  (`midiout.devices`, winmm) is None off Windows. The unit tests use a stand-in for winmm.

## Zooming the view (VGA tests, 2026-11-19)

The question was whether DOSBox can zoom the map. The programs are in `playtest/vga/` (README
there). They ran in DOSBox 0.74-3 on Xvfb :77, with no game.

- **Zooming in with the hardware is out.** DOSBox doubles rows (CR09) but ignores the halved dot
  clock (SR01 bit 3), so pixels can't be doubled across.
- **The game's mode stops at 256 KB.** In mode X, DOSBox ignores the S3 bank (CR6A) and wraps
  writes. A 640-wide mode X screen does show (CRTC widened), but 640x400 would fill all 256 KB.
- **The way past it: the S3's 8-bit display with the game's drawing.** With CR31 bit 3 and CR3A
  bit 4 set, DOSBox shows the video memory as a plain 8-bit picture. A mode X page is stored in
  that same layout, so the game's picture shows right (CR13=40 for 320 bytes a row; the CRTC's
  width and doubling still need tuning: the first try showed 640x400 with two copies). The
  game's plane-by-plane drawing still works in that state. Writes with CR6A=4 land past 256 KB
  (the page at 0 is untouched), and CR69=4 shows them. Seen up to 2 MB: CR69 repeats every 8.
- **Not yet known**: what a frame's copy of the live page into a larger picture costs (two
  banks, so through conventional memory); GOG's DOSBox build and its `machine` (the Loader's
  conf can set `svga_s3`); what the game's mode sets do to these registers (each one resets
  them: the helper must set them again).

## The figure prototypes in the game (outfitgame.py)

- The figure prototypes' pictures (`prototypes/outfits.py`, `prototypes/wornlooks.py`) are not the Loader's: to see them in the game they are put
  into the Loader's copy of SEGOBJEX.GFF between the Loader writing it and DOSBox opening it, and
  the game is run with no Loader attached (it would dress the figures again):
  `PT_NO_LOADER=1 PT_AFTER_PREPARE="python3 outfitgame.py 300=Mage,305=Thief,308=Priest" sh
  loadsave.sh pens-after-arena` (`all=Warrior` for every figure). `start.sh` runs
  `PT_AFTER_PREPARE` in `playtest/` after `prepare_patched_game`, and with `PT_NO_LOADER` stops
  before the dice log (so `dice.txt` is not written and nothing of the Loader's runs).
  loadsave.sh shows only start.sh's last line: send the command's output to a file to read it.
- **With no Loader attached the game draws a party member from the game's own picture of its
  figure** (the human man's 2095/2096...), not from the object's own pair in the copy (2450 and
  on, `sprites.picture_ids`): pictures put only into the pair don't show. outfitgame.py writes
  both, so everyone of that figure wears the outfit (Kurzak, a half-giant, has a picture of his
  own and doesn't).
- For a [palette comparison](logs/2026-12-17-grey-isles-colours.md), a 15-frame base bank in
  the party walking slots works with `pens-after-arena`. On each load, capture the starting
  formation with `shot.sh` before walking. The camera starts at (1512, 240), with the party
  facing two ways beside a resident on stone. This keeps the poses and background aligned.
- `OBJECT=worn:LOOK` puts in a look by what's worn (`prototypes/wornlooks.py`: Robe, Leather, Bone
  scale, Chain, Cloak and hood). The names have spaces, so quote the list inside the double quotes:
  `PT_AFTER_PREPARE="python3 outfitgame.py '300=worn:Bone scale,308=worn:Robe'"`
  ([log](logs/2026-11-21-worn-looks-in-game.md)).
- **A fight with no Loader attached**: Tab's nearest-enemy pick is the Loader's, so Tab + Return
  doesn't attack (and fightout.sh's E opens the Effects screen, which its closescreen.py closes). Attack by clicking the foe. `fountain-user` starts Pehtucl's
  ambush on loading; its party is Lex (half-elf woman, object 307), Jenna (human woman, 301), Ester
  (elf woman, 305) and Seneca (halfling woman, 311), not pens-after-arena's: `python3 -m dsloader
  save SAVE01.SAV` (in obsidian-edition/) lists a save's party, race and sex, before guessing who is
  who from the screen.
- `OBJECT=preset:CLASS` puts in `prototypes/presets.py`'s picture instead: the class as a preset of
  the Loader's own gear drawing (clothes recoloured, boots, the fitted cloak), to compare.
- `pens-after-arena`'s party: a human man (object 300), an elf woman (Cilla, 305), a half-giant
  man (308) and a thri-kreen (313).
- A picture 8 pixels wider each side and taller than the game's own draws in its place without
  being cut (it stands on its bottom edge, its middle on the figure's): nothing under the feet.
- A click on a wall shows the no-walk pointer and moves nobody: click the floor.
- Grabbing a walk: `import -window $W` every quarter second from half a second after the click;
  the party crosses the hall in about two seconds, so most grabs are of it standing.

## The docs' pictures, one by one

How each of the docs' pictures was set up and taken, for a retake. The rules for any docs picture (which pictures the class outfits date, the dice log
attached, the Loader's window under Xvfb) are in [the guide's pictures for the docs](PLAYTESTING.md#pictures-for-the-docs).

A picture's first set-up stands under its subject, and what changed at a later retake under that retake's date. Read the newest entry first, then the older ones
for the steps it leaves out. Places are in the game's 320x200 unless the entry says otherwise.

| Picture | Newest entry | Older entries |
|---|---|---|
| `backstab-see-through.gif` | [2026-12-31](#retakes-of-2026-12-31) | [2026-12-22](#retakes-of-2026-12-22) |
| `calendar-in-game-sl.png`, `world-map-ravager.png` | [2027-01-01](#retakes-of-2027-01-01) | [The calendar, the world map and the Journal](#the-calendar-the-world-map-and-the-journal) |
| `celgor-shop.png` | [2027-01-01](#retakes-of-2027-01-01) | [2026-12-27](#retakes-of-2026-12-27), [Talks and people](#talks-and-people) |
| `combat-log-detail.png` | [2027-01-01](#retakes-of-2027-01-01) | [2026-12-31](#retakes-of-2026-12-31) |
| `compare.png`, `first-evening-create.png`, `game-keys.png`, `loader-options.png`, `loader-start.png` | [2027-01-01](#retakes-of-2027-01-01) |  |
| `creation-store-recall.png` | [2026-11-27](#retakes-of-2026-11-27-the-outfits) |  |
| `creation-weapons.png` | [2026-12-30](#retakes-of-2026-12-30) | [2026-12-27](#retakes-of-2026-12-27), [2026-12-25](#retakes-of-2026-12-25), [2026-12-15](#retakes-of-2026-12-15), [2026-12-08](#retakes-of-2026-12-08) |
| `default-party-gerakis.png`, `wand-charges.png` | [2026-12-08](#retakes-of-2026-12-08) |  |
| `effects-charges.png` | [2026-12-24](#retakes-of-2026-12-24) | [2026-12-08](#retakes-of-2026-12-08), [Screens, boxes and effects](#screens-boxes-and-effects) |
| `effects-weapons.png`, `new-spells-effects.png` | [2026-12-08](#retakes-of-2026-12-08) | [Screens, boxes and effects](#screens-boxes-and-effects) |
| `floating-charges.png` | [2026-12-24](#retakes-of-2026-12-24) | [2026-12-22](#retakes-of-2026-12-22), [2026-12-21](#retakes-of-2026-12-21), [2026-12-08](#retakes-of-2026-12-08), [2026-11-27](#retakes-of-2026-11-27-the-outfits) |
| `fogbolt.png`, `semyon-escape.png` | [2026-12-24](#retakes-of-2026-12-24) | [2026-12-21](#retakes-of-2026-12-21) |
| `game-journal-talks.png`, `show-usable.png`, `xp-next.png` | [2026-12-27](#retakes-of-2026-12-27) |  |
| `half-elves.png` | [2027-01-01](#retakes-of-2027-01-01) | [The area editor, the Loader window and half-elves.png (2026-12-21)](#the-area-editor-the-loader-window-and-half-elvespng-2026-12-21) |
| `hit-chance-hover.png`, `squares-in-reach.png` | [2026-12-21](#retakes-of-2026-12-21) | [2026-11-27](#retakes-of-2026-11-27-the-outfits) |
| `journal-tour.gif`, `world-map-tour.gif` | [The calendar, the world map and the Journal](#the-calendar-the-world-map-and-the-journal) |  |
| `lights.png`, `nightfall.png`, `talk.png` | [2026-12-25](#retakes-of-2026-12-25) |  |
| `look-box.png`, `save-pages.png` | [Screens, boxes and effects](#screens-boxes-and-effects) |  |
| `magic-glint.gif` | [2026-12-31](#retakes-of-2026-12-31) | [2026-12-24](#retakes-of-2026-12-24), [2026-12-21](#retakes-of-2026-12-21), [2026-11-27](#retakes-of-2026-11-27-the-outfits) |
| `moving-figures-beasts.gif`, `shapeshift.png` | [Shapeshift's picture (2026-12-26)](#shapeshifts-picture-2026-12-26) |  |
| `moving-figures-monsters.gif` | [2027-01-01](#retakes-of-2027-01-01) | [Shapeshift's picture (2026-12-26)](#shapeshifts-picture-2026-12-26) |
| `picture-modes.png` | [2026-12-24](#retakes-of-2026-12-24) | [2026-12-08](#retakes-of-2026-12-08), [2026-11-27](#retakes-of-2026-11-27-the-outfits) |
| `ravager-save-pages.png` | [2026-12-21](#retakes-of-2026-12-21) | [2026-12-08](#retakes-of-2026-12-08) |
| `recompiled-wide-view.png` | [2027-01-01](#retakes-of-2027-01-01) | [2026-12-08](#retakes-of-2026-12-08) |
| `rings.png` | [2026-12-08](#retakes-of-2026-12-08) | [2026-11-27](#retakes-of-2026-11-27-the-outfits) |
| `shadowseeker-box.png` | [2026-12-24](#retakes-of-2026-12-24) |  |
| `species-enemy.png` | [2027-01-01](#retakes-of-2027-01-01) | [2026-12-29](#retakes-of-2026-12-29) |
| `steady-pace.gif` | [2026-12-08](#retakes-of-2026-12-08) | [2026-11-27](#retakes-of-2026-11-27-the-outfits), [The combat log and the steady pace](#the-combat-log-and-the-steady-pace) |
| `viewer.png` | [The area editor, the Loader window and half-elves.png (2026-12-21)](#the-area-editor-the-loader-window-and-half-elvespng-2026-12-21) | [The Loader's window for a picture](#the-loaders-window-for-a-picture) |
| `weapon-of-choice.png` | [2026-12-30](#retakes-of-2026-12-30) | [2026-12-27](#retakes-of-2026-12-27), [2026-12-15](#retakes-of-2026-12-15) |
| `weapon-picker-options.png` | [2026-12-30](#retakes-of-2026-12-30) | [2026-12-27](#retakes-of-2026-12-27), [2026-12-24](#retakes-of-2026-12-24), [Screens, boxes and effects](#screens-boxes-and-effects) |
| `whirlwind.gif` | [2026-12-24](#retakes-of-2026-12-24) | [2026-12-21](#retakes-of-2026-12-21), [2026-11-27](#retakes-of-2026-11-27-the-outfits) |
| `wide-arena-night-fight.png`, `wide-tyr-day-night.png` | [2026-12-31](#retakes-of-2026-12-31) | [2026-12-08](#retakes-of-2026-12-08) |
| `wide-creation-panels.png` | [2027-01-01](#retakes-of-2027-01-01) | [2026-12-27](#retakes-of-2026-12-27), [2026-12-22](#retakes-of-2026-12-22), [2026-12-21](#retakes-of-2026-12-21) |
| `wide-creation-ravager.png` | [2027-01-01](#retakes-of-2027-01-01) | [2026-12-29](#retakes-of-2026-12-29), [2026-12-24](#retakes-of-2026-12-24), [2026-12-21](#retakes-of-2026-12-21) |
| `wide-creation-sl.png` | [2027-01-01](#retakes-of-2027-01-01) | [2026-12-27](#retakes-of-2026-12-27), [2026-12-21](#retakes-of-2026-12-21) |
| `wide-inventory-ravager.png` | [2026-12-30](#retakes-of-2026-12-30) | [2026-12-29](#retakes-of-2026-12-29), [2026-12-27](#retakes-of-2026-12-27) |
| `wide-inventory-sl.png` | [2026-12-30](#retakes-of-2026-12-30) | [2026-12-27](#retakes-of-2026-12-27) |
| `wide-inventory-thief.png` | [2026-12-29](#retakes-of-2026-12-29) | [2026-12-27](#retakes-of-2026-12-27) |
| `wide-item-box.png` | [2026-12-30](#retakes-of-2026-12-30) |  |
| `wide-map-ravager.png`, `wide-map-sl.png` | [2026-12-29](#retakes-of-2026-12-29) | [2026-12-21](#retakes-of-2026-12-21) |
| `wide-night-light.png` | [2026-12-31](#retakes-of-2026-12-31) | [2026-12-29](#retakes-of-2026-12-29) |
| `wide-rich-map.png` | [2026-12-29](#retakes-of-2026-12-29) |  |
| `wide-zoom.gif` | [2026-12-21](#retakes-of-2026-12-21) |  |

**When a window's layout changes, take its pictures again in the same pull request.** To tell whether a picture is old, set it beside a grab cut the same way: rows
counted in the picture alone say nothing of the game.

### Screens, boxes and effects

- **The Effects pictures' set-ups**: `effects-charges.png` needs Armor on Cilla, and `pens-after-arena`'s
  Cermak has Enlarge, Grease and Magic Missile memorised, not Armor (2026-11-28: the first icon at (177,59)
  is Enlarge); `new-spells-effects.png` is `pens-after-arena`'s Cilla with Cat's Grace, Erdlu Claw and Armor (NEW_KNOWN at
  sheet +45h: 10h, 20h), `effects-weapons.png` its Gerakis made a 9th-level fighter (SHEET_CLASSES 21h = 9), memory only.
- **`elvenkind.png`** ([log](logs/2026-11-18-docs-review-2.md)): from `pens-after-arena`,
  Gerakis's Arm Armor (item 25) made the boots (`setitem.py 25 rec=` with
  `worldgear.ELVEN_BOOTS.hex()`, its slot byte +11h set to 13) or the cloak (`ELVEN_CLOAK`, slot
  12), the inventory open, a right-click on the feet place (174,147) or the cloak place (174,48),
  the pointer off and a `shot.sh` at once: **an item box closes on its own about a second after
  the pointer leaves it**, so only the first capture has it. Crops: the cloak's box 93x66 at
  +184+18, the boots' 112x66 at +173+95, each 200%, side by side, a black row under (410x133).
- **`look-box.png`** ([log](logs/2026-11-17-ingame-doc-checks.md)): the pens' Zombie (creature 21,
  map 1272,856, a room west of Kurzak's), the one creature in the saves' pens with a defence line
  (IMM POISON); none there has magic resistance (`monsters.monster_lines` for each creature shows
  what its box will say). From `pens-kurzak-door`, `teleport.py 1200 864 1112 756` (memory: never
  save after), `pointer.py look`, a slow press on it (160,88); the box is x 171-263, y 49-124:
  `convert -crop 98x82+168+46 +repage -scale 200%` (196x164).
- **The inventory panel's picture**: I opens the inventory; the panel is `shot.sh`'s x 230-319, y
  0-199, scaled 2x (`convert -crop 90x200+230+0 +repage -scale 200%`). A class can be tried in
  memory ([a class in memory](RESEARCH-MEMORY.md#the-party-and-the-maps-people)); never save after.
- **The weapon window** (`weapon-picker-options.png`, in WEAPON-SPECS): `kitbegin.sh`, NEW in slot 2, the race by its portrait, the classes
  (kitspecs.CLASS_Y), DONE. Move the pointer onto a slot without clicking (SPECIALIZE IN ...), then `shot.sh`.
- **A magic item for a look at its box**: [items in memory](RESEARCH-MEMORY.md#items-in-memory).
- **The load window** (`save-pages.png`): a save's name is its STXT chunk
  (`namedsaves.NAME_CHUNK`), a fixed field padded with zeros, so ten saves with plain names are the
  kept saves copied to `$PLAYTEST_WORK/inst/SAVE01-10.SAV` with that field rewritten in place
  (`gff.read_gff` for the old bytes, then `find` and overwrite). Title, LOAD SAVED GAME (170,109),
  the pointer moved off the list, a shot; PAGE 2 (252,106), a shot; both side by side at 200%.
  The ten saves (2026-11-29, with the QUICK button under PAGE 4), from `playtest/saves/`:
  pens-after-arena, pens-kurzak-door, pens-thornwall-rack, rest-no-call-user, fountain-user, pens-new-chest,
  pens-after-scar, trap-user, grate-user and legcrusher-fountain-user (semyon-rack-user's name bytes occur
  twice in its file: skip such a save rather than guess). `namedsaves.save_name` takes the file's bytes, not
  its path. The pointer off the list before the first shot: `click.py 300 190 none` (an `xdotool mousemove`
  doesn't reach the game's pointer); PAGE 1 is at (252,86). `shot.sh` gives the 320x200 picture.

### The calendar, the world map and the Journal

- **The Merchants' Calendar** (`merchants-calendar.png`): drawn, not grabbed: `python3 calendarpic.py` from
  `dsloader.tyrcalendar`'s months, then `convert ... -dither None -colors 64 PNG8:` (run it again if the months change).
- **The calendar in game** (`calendar-in-game-sl.png`, `calendar-in-game-ravager.png`, 2026-12-16):
  `sewers-worshipper` (SL) and `ravager-roost` (`ravload.sh`), the dice log restarted under `/usr/bin/python3.12`
  (Tk; kill the old one by its pid, then remove `dice.pid` and `dice.owner`, or `session.py start` refuses;
  for the sequel `-m dsloader dicelog --pid RAVPID`, writable), `clockset.py 1353540` then `1353660` (`--sequel
  --pid` in Ravager) for 1 Dessalia / 1 Assalia, L shows the log if hidden, then a 0.3 s press on the date at game
  (154,126) (`ravclick.py` in the sequel). Grab `import -window root` (the board fills 1024x768 at 3x: crop
  32,84-992,684), shrink 3x nearest (exact) and scale to 640x400. Escape closes it.
  **After `ravload.sh` in a fresh container** the docked panel came up blank, with no header and no lines (2026-12-17):
  the Loader takes the panel's font from `game_dir` in `obsidian-edition/settings.json`, which only start.sh writes.
  Set it to `$PLAYTEST_WORK/inst` (`launch.load_settings`/`save_settings`, with `"autosave": false` and `"quick_save":
  false` before a clock edit) and restart the dice log. The Characters tab for the birth years: `DISPLAY=:56
  /usr/bin/python3.12 -m dsloader view --pid PID` on a Xvfb of its own at 1440x900, after the text dice log is stopped.
- **The world map in game** (`world-map-sl-draj.png`, `world-map-sl-tablelands.png`,
  `world-map-ravager.png`, 2026-12-25): `pens-after-scar`, then `startat.py` through areas 38, 7, 8, 14h, 0Bh, 0Ah
  (each visit puts its place on the map); `ravager-roost`, then areas 1, 37h and `0x3F 63 14 --long 13=14000`. The dice log
  is `pagedice.py`, and `echo map > $WORK/page` opens it. Grabbed and cut as the calendar above.
  When only the stone or the parchment changes, draw these, the calendar's and Keys again from the pages' own code
  (`worldmapscreen.WorldMap(...).page(n)`, `calendarboard.Board(...).page(n)`, `keysscreen.Keys(...).rows`), after checking
  that the old code gives the committed picture exactly.
- **To put places on the map**: `pens-after-scar`, `startat.py` through
  `38 87 67`, `7 60 50`, `8 64 60` and `10 64 12` (`teleport.py` a few squares off when the leader can't step), L to hide the
  log. `startat.py 0x0B 53 92` adds Teaquetzl: its guards stop the party there, so their talk is ended first.
- **The world map's film** (`world-map-tour.gif`, 2026-12-25), wide, as the Journal's film above: Dark Sun Recompiled on a
  display of its own (Xvfb 1960x1140, the window 1930x1113), `pagedice.py` with its mailbox, `gameclock.py 6` so the trip ends
  by daylight, a few seconds' wait, then two takes: the map and a trip to the Wagon Train, and the way back, repeated until foes stop it in the Red Sands.
  The grey moments while a map loads are cut to under half a second.
  The GIF comes from lossless half-size frames (from the MP4 it lost the arrow's blue and was 10 MB), at 10 pictures a second, 2.5
  while a map loads and brightens, 160 colours.
- **The Journal's film** (`journal-tour.gif`), on Dark Sun Recompiled. Films for the player are wide first (Daaki's rule).
  1. **The talks**: `temple-saved` in DOSBox, a dice log with Tk, then a few talks to fill Talks (`talkface.sh`'s steps without its last loop, `talkpick.py` for
     the replies: the weaver 46 784 416, Hadra 19 464 528, Garr 19 544 528, the gardener 37 816 384).
  2. **The same Journal in the program**: load `temple-saved` there, give the game the Journal's place and three open quests
     ([the numbers](#retakes-of-2026-12-31)), then start the dice log. Never save.
  3. **The film**: `ffmpeg -f x11grab -draw_mouse 0 -framerate 15 -video_size 1920x1080 -i :66+5,28` (lossless: `libx264rgb -preset ultrafast -qp 0`) while a
     script moves the pointer and writes down when and where. Hold each press for 0.3 s, so the button is seen going in. A page's pixels are 4 screen pixels, a
     menu's 5 (from 165, 68).
  4. **After**: draw the pointer over a page and a caption strip under the picture, and no other marks, which look out of place in the game. The GIF is exactly
     half the size, 960 wide, with 10 frames a second and 160 colours: 2.3 MB for 72 seconds.
- **A page open over the game suspends DOSBox** while it shows: close it before stopping the dice log, or the game stays
  frozen until `kill -CONT PID`. `shot.sh` takes the first DOSBox window, so stop any other game first.

### Talks and people

- **Celgor's shop and Dinos's questions** (`celgor-shop.png`, `pens-asks.png`, `pens-asks-dead.png`;
  logs/2026-12-15-no-kalzith.md): `selling-junk-celgor` (138 at 5 in the save), `gameflags.py 760=0 761=0 762=0` (memory only); the
  shop: `openshop.sh`'s steps one by one (it finds Celgor now), a shot of the talk with "Show us what you have" and of
  the shop, side by side, 200%. Dinos: `route.py 1672 1480` (twice: it stops short), the eye on him from memory
  (feet less 16; from the room's west end NO LINE OF SIGHT), Talk at the box's left + 19, y 158, 5, the menu's down
  arrow (313,190) to its end; the answer from a fresh talk with 5 unscrolled (after a scroll the keys count the
  visible lines). Dead: `gameflags.py 772=1 764=1 771=1`, a fresh talk. The Trustee walks off behind walls: Dinos is
  the easier one.
- **The pens' defiler's body** (`celgor-body.png`): `selling-junk-celgor`, by [the route to his pen](ROUTE.md#kalzith). **Reload first**: after a talk the
  attack pointer shows the barred sword on him. `camera.py 1320 752`, `pointer.py attack 120 185` and a click at (262,126), for from (1496,840) it says NO PATH
  FROM HERE. Then `walkto.py 1544 856`, `pointer.py look 120 185` and a slow press on the body at about (252,140) opens it. `shot.sh`, 200%.

### The Loader's window for a picture

- **The Loader's own window for a screenshot** (`dicelog.png`): `/usr/bin/python3.12` runs `python3.12 -m dsloader view` from `obsidian-edition/` (the
  container's python3 has no tkinter; `apt-get install -y python3-tk` gives it to python3.12).
  - **Before it**: stop start.sh's text dice log by pid, for two Loaders would both write to the game, and the window holds `game.lock`. A text dice log started
    beside the window exits at once: `dice.txt` stays empty, and nothing sets the new game's own features.
  - **The display**: `-screen 0 1440x900x24`, for the window is 1320x780. topartyfight.sh's checks need the text log, so play the opening by hand: S at the menu,
    the proclamation's seal at 262,165, then boxclick.sh.
  - **Two windows on one display**: `xdotool windowraise` the one to click. DOSBox keeps the mouse once it has it: Ctrl+F10 (`xdotool key --window DOSBOX
    ctrl+F10`) lets it go. Then `xdotool windowfocus` the Loader before typing, or the keys reach the game.
  - **The opening show is over within about 15 s of the seal**: attach the window before START GAME to have the default party's opening lines and the show's rounds
    in its log.
  - **The Game window box** set to Triple (the list's third line) writes `window_scale` 3 to settings.json: set it back to 1 afterwards
    (`launch.save_settings`), or the next start.sh run's checks fail.
- **A tall picture of the Options tab** (`options.png`, [log](logs/2026-12-07-recompiled-options-section.md)), no game needed:
  1. Export the folder to a neutral path, for the Engine section prints the program's path: `git archive HEAD:obsidian-edition | tar -x -C
     /opt/obsidian-edition`. Put a stub `dosbox-x/dosbox-x` there that answers `-version` with `DOSBox-X version 2025.12.01`, so the section shows the default as
     a player has it. Point HOME at a scratch folder.
  2. Stop any game: the window attaches to a DOSBox running on another display too.
  3. Open every section with settings.json's `options_open`, a list of the sections' keys (`runs`, `in_game`, `map`, `rules`, `new_content`, `engine`,
     `recompiled`, `ravager`, `saves`, `developer`).
  4. Xvfb 1400x4200 on a display of its own, the Loader alone, `xdotool windowsize W 1320 4100` (`xdotool search --onlyvisible --name .` finds the window). A
     smaller window stops short of Restore defaults. Click the Options tab.
  5. Crop the page to 10 rows under Restore defaults ([the last crop](#retakes-of-2026-12-24)) and save it as a 256-colour PNG.
- **`dicelog-readable.png`** ([log](logs/2026-11-29-docs-pictures-bracers.md)): the Loader's window
  attached to a game the kit started, so the kit's loops still run. The game on `:55` at 320x240
  (`loadsave.sh`), the window on a second display (Xvfb `:56` 1700x900), so no window move, no
  Reconnect and no Ctrl+F10. After `loadsave.sh`, kill start.sh's text dice log by pid and start the
  window as `python3.12 -m dsloader view --pid N` from a scratch wrapper that also appends
  `Viewer._append_dice`'s lines to `$WORK/dice.txt` (start.sh truncates that file at each start; the
  wrapper's appends carry on). Then Seneca's backstab round as in [foes in a test
  fight](PLAYTESTING-FIGHTS.md#foes-in-a-test-fight) (twice the loads, a hit on the second). **Take the target's hold off
  before the first Tab** (`addeffect.py del C 34`): a Paralyzed target's Tab line says "hits whatever
  the roll", not the chances. For the picture: `xdotool windowsize` 1320x880, the panes' sash dragged
  from x 951 to 420 (mousedown, two moves, mouseup), the round cropped from the root window with
  **Show details** ticked, and again unticked (its box at 438,240), one crop above the other. The
  first set-up, on one display: [HISTORY.md](HISTORY.md#pictures-for-the-docs).
- **The Loader's Characters cards over a real party** ([log](logs/2026-12-08-party-panel-portraits.md)): load a
  save (`loadsave.sh`, or `ravload.sh` for the sequel), then `python3.12 -m dsloader view` on the same display:
  it attaches to the running DOSBox by itself. Size it (`xdotool windowmove W 0 0 windowsize W 1440 900`) and
  drag the panels' sash from x 610 to 1250 to show two cards a row; crop `662x760+6+140`. It copies the
  loaded save into Named saves. Kill the window by pid before the next game.
- **`viewer.png`**: Xvfb `:56` 1440x900, `dosbox FAKEPTY.COM -exit` in a scratch folder,
  `python3.12 -m dsloader view` (apt's `python3-tk`). Clicks by window position (`xdotool mousemove
  --window W X Y click 1`): Memory tools (950,132), name box (735,199), Search (913,199), the hit
  (700,268), Assign (956,235), All fields (161,132), a byte (995,499). The Game window list is a
  separate window (`import -window` shows it black): Triple is its third line (600,132 on the
  screen); it writes `window_scale` 3, so copy settings.json back afterwards. Picking it there can
  leave a black patch and a window that takes no more clicks: then kill both by pid, start
  `FAKEPTY.COM` first and the window after it (it reads Triple from settings.json and connects at
  once), and do the clicks within ~10 s. From the program's start to the shot in about 9 s: Sadira
  21/30.
- **The practice program** (`tests/make_fake_party.py`, for `viewer.png`): run `dosbox
  FAKEPTY.COM` in a scratch folder, then the window; Sadira loses 1 HP a second and her byte wraps
  past 0 (133/30 two minutes in), so search `sadira`, pick the hit and Assign within about 15 s of
  starting it. Reconnect picks up a restarted DOSBox.

### The combat log and the steady pace

- **The combat log's doc pictures** ([log](logs/2026-11-09-combat-log-shots.md)): from `fountain-user`'s
  ambush, `scroll.py -60 -80` in the fight brings the party left of the panel (the panel's buttons:
  [controls](PLAYTESTING.md#controls)). Pictures are `shot.sh`'s scaled 200%; a GIF is `import -window` grabs in a
  loop (about 32 a second), picked 40 ms apart and `convert -delay 4 -scale 200% -layers Optimize`.
  For a GIF at the docs' 640x400, take DOSBox's own screenshots in a loop (`xdotool key --window W
  ctrl+F5; sleep 0.04`: about 14 a second, all kept, in `inst/__support/app/capture/`), then `convert
  -delay 8 dsunlog_*.png -scale 200% -layers Optimize` (314 frames, 457 KB). Window grabs are
  320x240 (4:3) and gave 1 MB; Ctrl+Alt+F5, DOSBox's video capture, wrote no file. From a fresh
  load of `fountain-user` the first turns stay near the camera after `scroll.py -60 -80`; later a
  member out of movement gets the END menu over the panel (E ends the turn).
- **`steady-pace.gif`** ([log](logs/2026-11-16-doc-pictures.md)): `PT_CYCLES=20000 sh pacerec.sh off
  $WORK/off.mkv`, then `... on $WORK/on.mkv` (each: the setting written, start.sh, pens-after-arena,
  the panel hidden, ffmpeg's x11grab at 70 frames a second for 13 s, clicks east and back; it stops
  itself with `-t`: a `timeout` kill leaves the file unreadable). Then both side by side at half
  speed: `ffmpeg -ss 0.8 -t 10 -i off.mkv -ss 0.8 -t 10 -i on.mkv -filter_complex
  "[0:v]pad=324:240:0:0[a];[a][1:v]hstack,setpts=2*PTS,split[s0][s1];[s0]palettegen=max_colors=128:stats_mode=diff[p];[s1][p]paletteuse=dither=none:diff_mode=rectangle"
  -r 35 out.gif` (about 500 KB). Take `steady_pace` out of settings.json after. At 35,000 cycles
  the two sides look alike: record at 20,000.

### What holds for the wide pictures

Wide pictures come from Dark Sun Recompiled. What follows holds for every entry below that names one.

- **The program**: `tools/build_all.sh <mod>/obsidian-edition` builds it (game/ds1 and game/ds2 links to `$WORK/inst` and `$WORK/rav`; about 25 minutes on 4
  cores). Run the kit with `PT_TARGET=recomp DSUN=<program>/build/cmake/dsun SDL_RENDER_DRIVER=software`. Both games' files must be there: without Wake's the
  Loader draws stand-ins for the great axe, two-handed sword, lotulis, double spear, trikal and darts.
- **The window**: the program's title bar (28 rows) and border (5) stand round the picture, so add (5,28) to a picture's position for the window's.

  | For a picture of | Window | Crop |
  |---|---|---|
  | 1920x1080, the wide view | 1930x1113, on an Xvfb of 1960x1200 | `1920x1080+5+28` of the root |
  | 960x720, the game's own view (`DS_WIDE=0`, a start of its own) | 970x753 | `960x720+5+28` |

- **Loading**: if the title menu is still up after LOAD, click LOAD SAVED GAME (1005,589) and LOAD (1378,265) again and restart the dice log. With `DS_WIDE=0`
  click the title by hand at the picture's (480,400): the second click opens LOAD.
- **The log panel** shows only with the dice log running. With no `game_dir` in `obsidian-edition/settings.json` it has no words, buttons or date, and the party no
  outfits and weapons: `start.sh` writes the file, `ravload.sh` and `ravload_recomp.sh` don't (`launch.save_settings`). `combat_log_open` there keeps whether the
  panel was open.
- **If the dice log joins after the load**, close and open the inventory once, or the small figures are the old ones. Gerakis's portrait, too, changes only then
  after his hands are swapped.
- **Two games at once need two mod folders**: the Loader's lock allows one dice log in each. `widedice.py` and Shattered Lands' dice log can't both run from one.
- **The zoom is kept for the next start** (`zoom=3` in `dsun.ini` is the normal one): set it back after a change.
- **Before and after in one picture**: a row 1692x574, the 4:3 grab at 720x540 at (0,33), the wide one box-scaled to 959x541 at (733,33). The labels are DejaVu Sans
  19 in rgb(236,216,162) on rgb(33,26,20); copy them from the old picture's top 33 rows.
- **Saving**: `import -window root`, then PNG8 with Pillow (`quantize(256, kmeans=3, dither=NONE)`). ImageMagick's `PNG8:` turned a row's browns green.

### Retakes of 2026-11-27 (the outfits)

- **The pictures retaken for the outfits** ([log](logs/2026-11-27-outfit-screenshots.md)): the combat log's four and
  `hit-chance-hover.png`, `squares-in-reach.png`, `floating-names.png` from `fountain-user` (the
  camera put left of the panel with `camera.py`, `untilturn.sh` with Ctrl+F5 in a loop for the
  GIF); `shadows.png` (`shadowsw.py 0`, the view scrolled a pixel and back), `rings.png`,
  `default-party-armor.png`, `floating-charges.png` (Armor dropped on Gerakis's portrait: Cilla
  hides and isn't struck), `whirlwind.gif` (Cilla made an air druid with `sheetbyte.py 3 0x22 5`
  and `spellsetup.py 3=12`, LEVEL to 6), `dust.png`, `magic-glint.gif` (`itemplus.py`) from the
  arena's waves after `topartyfight.sh`; `picture-modes.png`, `steady-pace.gif`,
  `gear.png` from `pens-after-arena`; `creation-store-recall.png` from a new character. To catch a
  label or a spell's bolt, start a grab loop before the click. A Ctrl+F5 loop was too slow for
  Fogbolt's bolt (gone by the first capture); a loop of `import -window $W` grabs (60, `sleep 0.03`
  between, about 0.1 s apart) caught it in flight (logs/2026-11-27-docs-review-pictures.md: Lex, made to
  know Fogbolt, on his turn in `fountain-user`'s ambush, at the Templar; the 25th grab). `spellsetup.py` can't teach the mod's new spells (196 and up): a new
  wizard spell is a bit in the sheet (`sheetbyte.py M 0x45 or0x40`, Fogbolt), a new 6th-level
  priest spell comes with the caster's sphere.

### Retakes of 2026-12-08

- **The retake for Cilla's outfit, the human paintings, the cards' paintings and the 08:00 clock**
  (logs/2026-12-08-docs-pictures-retake.md; #503, #495, #664, #663): what changed from the recipes above.
  - `dicelog.png`, `dialogue.png` (`journal.png` since 2026-12-16: logs/2026-12-16-loader-tab-trim.md has its retake and `options.png`'s): the window started beside start.sh's game (its text dice log stopped by pid) on
    Xvfb 1440x900, DOSBox moved to (1110,650) for the opening (S, the seal, boxclick.sh) and then off the window's
    area (x 1325) before `import -window` (an overlapping window shows in the grab). **The autosave line waits for the
    Announcer's last box** ("Step forward"): click it away, then `Auto - 15 Macro, 08:09` (`Auto - Day 1, 08:09` before 2.21.6's calendar dates). The Dialogue tab's text keeps
    a blinking cursor whatever is clicked: grab six times 0.27 s apart and keep one without it. Quantise
    (`-dither None -colors 256 PNG8:`).
  - `shadows.png`: `scroll.py 0 20` then `0 -20` redraws and brings the camera back exactly (`1 0`/`-1 0` didn't);
    park the pointer after the scrolls. `rings.png`: Tab cycles the targets; keep the clearest ring.
  - `floating-charges.png`: Armor cast from Cilla's first turn on Gerakis's portrait, a Ctrl+F5 loop through
    `toturn.sh`: the frame with "Armor: 9 left" (a Screamer Beetle's hit that time).
  - `new-spells.png`: `sheetbyte.py 3 0x45 or0x70` in `pens-after-arena`; Cat's Grace is 2nd level, so
    `spellsetup.py 3=5 200` (200 isn't taught: slots and levels only) and LEVEL to page 2; Erdlu Claw and Fogbolt are
    page 1's second row (176,77 and 194,77). 148x90 crops at (85,52), 200%, 2-pixel bars.
  - `new-spells-effects.png` and `effects-charges.png` from the same load (Armor, Cat's Grace and Erdlu Claw cast on
    Cilla's own portrait from U); `effects-weapons.png` after `sheetbyte.py 0 0x21 9`, `0 0x24 9` and
    `specset.py 0 long_sword double_spear` (the save has the gythka's).
  - `wand-charges.png`: the Wand of Missiles is SEGOBJEX's RDFF 31007: `setitem.py 16 obj=31007` (Cilla's sling,
    her missile slot), I, her portrait (22,160), a right-click on (66,48); 140x70 at (55,19), 200%.
  - `default-party-gerakis.png`: the pointer on the painting (120,110). Take it from a **new game**, not `pens-after-arena`
    (a game from before the 2026-11-29 swap of his hands, with the Long Sword in the right hand): start.sh, then topartyfight.sh's
    steps by hand up to "Step forward" and its boxes, I. Out of a fight: Wild Fighting changes THAC0 and AC as one starts.
    The DAM lines are the weapon hand's first: Double Spear 1.5x1D8+14, then Long Sword 1D8+13 (2027-01-01, AGE 32).
  - `creation-weapons.png`: with a psionic discipline chosen, PICK A PSIONIC POWER comes before the weapon window;
    take a shot after each power's click: the click after the last one lands on the weapon window (a pick taken).
  - `picture-modes.png`: `picstart.sh MODE 3`, crops 294x270 at (380,222) of the 960x720 grabs (its `pkill -x
    dosbox`: only with no other DOSBox running). `steady-pace.gif`: the guide's line now gives 1.7 MB (fewer colours,
    `-layers Optimize` or dropped repeats don't shrink it: each changing frame is about 3% of the picture); the walk
    back raises dust and is the heavier half, so the docs keep the walk east alone: the first 6.5 s of the line's output,
    `trim=0:6.5` with `palettegen=max_colors=48` (608 KB).
  - `ravager-save-pages.png`: `ravload.sh ravager-after-ambush`, `ravdice.py 1200 OUT` attached (the quick save is the
    dice log's), the folder's `SAVQ*` deleted, `quick_save` on, F5, a minute, F5, F9; the 640x480 grab sampled to 320x200
    ([its own pixels](RESEARCH-RAVAGER-SCREENS.md#its-grabs-outfits-and-creation-pictures)) and scaled 200%.
  - `scene-pointer.png`: start.sh's first `shot.sh` (the SSI logo with the pointer) and the decree's after S, 2-pixel
    bar, 200% (1284x400).
- **The retake for the combat log's colours** (logs/2026-12-08-log-colours-retake.md; #676): what changed.
  - The in-game panel's pictures: a fresh `fountain-user` fight goes differently each load (the dice), so the GIF and
    the three stills come from one run: a Ctrl+F5 loop while `PARTY=... untilturn.sh Nobody` played 50 s (the first
    330 frames, every other, delay 15: 380 KB); the stills at a later turn with `camera.py` putting the party left of
    the panel. **Park the pointer on the status box (266,40)**: on the map it shows "N attacks of opportunity", and
    over the fountain the no-go sign. The monster names in the fountain's palette are #FF9A75 now (the nearest that
    reads 4.5:1; was #EB6D61). Check the panel only: the map has #EB6D61 pixels of its own.
  - `dicelog-readable.png`: Seneca's hide is "halved in daylight" now (needs 33 or less): hold every foe and pass
    rounds (`passn.sh 1`, `passuntil.sh 3`, the panel hidden: she stands under it) until hidden and unheard. The
    Shadowseeker is the backstab weapon now. The window from a scratch wrapper run with `obsidian-edition/` on
    `sys.path`; the sash dragged from 609 to 120 in a 1320x880 window (the dice pane 1192 wide); crop x 138-1288.
  - `dicelog.png`: the window 1320x780 at 0,0 (the picture is the whole window); the opening show's length varies
    (5 rounds this time, 9 before): the caption names the round and the autosave's time.
  - `dicelog.png` again on 2026-12-16 ([log](logs/2026-12-16-docs-retakes.md)): Celgor wins most shows, so a show with
    the acid lines can take a few runs; keys need `xdotool windowfocus --sync` on the window, and the dice pane
    scrolls by its scrollbar's arrow, not the wheel.
  - `recompiled-wide-view.png` needs a Dark Sun Recompiled build (`start_recomp.sh`): none in a fresh container
    (retaken the same day with one: below).
- **`recompiled-wide-view.png`** (the mod README's; [log](logs/2026-12-08-wide-pictures-retake.md)): `loadsave.sh temple-open`, a click at window (1124,300)
  walks to Mikquetzl, 1 five times and a click on the box: the fight. The log in Short. Tab + Return each party turn until a round with a worshipper's line with
  the party in the temple room between the braziers (the fight goes differently each load).
  - Press keys only on a party turn (wait for `Cromwell's turn` and the rest in the dice log): Return in a foe's turn opened the game menu.
  - G puts a member on Guard after NO PATH FROM HERE. With no new dice log line after Tab and Return, the END menu is up and E ends the turn.
  - Grab at the start of each party turn and keep the best.
- **`wide-arena-night-fight.png`** (Dark Sun Recompiled's): `loadsave.sh arena-celgor-user`, `gameclock.py 23`, `L`, clicks at window (1020,660) twice,
  (1020,800), (1020,900) through the bone gap, then (880,840) twice onto the platform. The boxes away (window 1000,180): the bout. `L`, the level button
  (1700,724) to Detail. The Announcer's boxes come mid-fight too: click them before Tab. After the bout, No to "Yell something back?" and the boxes bring a
  second wave.
- **`wide-tyr-day-night.png`** (Dark Sun Recompiled's): `ravload_recomp.sh ravager-after-ambush`, the dice log by hand (`rav.pid` the program's), `L`, the
  wheel up twice (5x), clicks at (960,80), (930,200), (1040,420): the gate house's door top right, the shop below. `ravclock.py 12` and `23`. The torch is faint on
  Tyr's cobbles, so `lightprobe.py 3 0 0 0` (the Eternal Light Coin on the leader, memory only). The two 1920x1080 grabs side by side (3840x1080). Park the pointer
  on the street (330,760).

### Retakes of 2026-12-15

- **The retake for Celgor's figure and face, the weapon window's art and the Options tab's labels**
  (logs/2026-12-15-docs-retakes.md; #861, #797):
  - `celgor-wins.png`: no edit needed (he wins about four shows in five): `start.sh`, then a loop from the title (two
    clicks, S) that takes a `shot.sh` of every box with the dice log's last line and clicks it away until "Step
    forward"; the Announcer's "The rampager falls!" box and Celgor's line at the gate (his face, his figure walking up
    to the party) are two of them. A script outside `playtest/` that sources `env.sh` sets `PT` and `REPO` after it.
  - `celgor-pens.png`: `selling-junk-celgor`, `gameflags.py 760=0 761=0 762=0` (memory only, never save), a few
    seconds for his figure, `panel.sh hide`, the eye on creature "Celgor" (openshop.sh's way of finding Kalzith), Talk
    (163,86), the pointer parked at (300,120); a shot, key 4, a shot.
  - `weapon-of-choice.png`: NEW starts with nothing chosen, so from `kitbegin.sh`: NEW in slot 2, thief (250,69),
    P-KINESIS (250,106), KITS (232,138), SWASHBUCK (240,114), DONE; the powers one click at a time at (122,62) with a
    shot after each (four this time) until the weapon window; `click.py 72 35 none`. The window is x 53-266, y 9-190:
    crop `216x184+52+8`, 200%.
  - `creation-weapons.png`: GLADIATOR (250,37), P-KINESIS, KITS, NO KIT, VIEW PSIONICS (240,138: the discipline list
    back, as the picture has it), DONE, the powers as above (four clicks), the pointer to (298,190) off the tiles
    (on a tile the line says SPECIALIZE IN, not PICK A WEAPON SPECIALTY).

### Retakes of 2026-12-21

- **The manual's wide-view pictures** (`wide-map-sl.png`, `wide-map-ravager.png`, `wide-zoom.gif`, `wide-inventory-*.png`): SL `loadsave.sh pens-after-arena`;
  the sequel `ravload_recomp.sh ravager-after-ambush` and the dice log by hand through `widedice.py` (the Born line needs the wide sheet files,
  `PT_WIDE_SHEETS=1`). [The windows and the row](#what-holds-for-the-wide-pictures).
  - **The maps**: grab within 20 s of the load. Pointer: SL 4:3 picture (700,416), wide (1400,370); the sequel 4:3 (305,232), wide (900,182).
  - **The inventories**: I opens it. Gerakis's gythka to his main hand: left-click it (718,450), the right hand (285,450), the left hand again; never save.
    Right-click an item for its parchment. Cilla's portrait (135,750), Ar'Anda's (135,170) wide, (85,80) at 4:3. The two rows stand 12 apart.
  - **The zoom**: the pointer at (760,672), wheel 5 5 4 4 4 4 5 5 (3x 2.5x 2x 2.5x 3x 4x 5x 4x 3x), each grab box-scaled to 960x540 under a 34-row label.
- **The manual's wide creation pictures** (`wide-creation-sl.png`, `wide-creation-ravager.png`, `wide-creation-panels.png`;
  [log](logs/2026-12-21-wide-pictures-retake.md)): the same 1692x574 row as the map pictures. Export `DS_WIDE_CREATION=FILE` first (`python3 -c "from dsloader
  import creationinfo; creationinfo.write('FILE')"` from `obsidian-edition/`): without it the wide board is the 4:3 one.
  - **The 4:3 half**: game (x,y) is window (5 + 3x, 28 + 3.6y), and the creation screen's game positions work as in [the creation
    screen](PLAYTESTING.md#the-creation-screen). Click the title twice, wait 30 s, then CREATE CHARACTERS (165,92), a right-click on the empty slot (64,52), NEW
    (110,57), PRESERVER (250,45), KITS (232,138), NO KIT (240,106) on its own (it is marked on the 4:3 board), then BATTLMAGE (240,122). Park the pointer right of
    DONE (window 941,660).
  - **The wide half**, in window positions: the slot (514,350) right-click, NEW (760,358), PRESERVER (1090,350), KITS (950,720), BATTLMAGE (1056,657). Park the
    pointer at (1262,905).
  - The name and scores are rolled anew each start. Saved as RGB PNG.
- **The retake for the party's weapons, the hoods and the gladiator's skin** (logs/2026-12-21-docs-pictures-retake.md;
  #752, #1163, #1180, #1226): what changed from the recipes above.
  - **settings.json remembers the combat log panel** (`combat_log_open`, set by L and `panel.sh`): a load shows it as
    the last session left it. Set it true before the combat log's pictures, false before `picstart.sh`'s (the panel
    sat across picture-modes' crops). `panel.sh` checks the frame's light left edge (137,150 of the window grab) since
    the log's colours changed; before 2026-12-21 it read the inside and never pressed L.
  - `gear.png` (retaken 2026-12-23 with the weapons in the hand): `pens-after-arena`, the combat log panel hidden, clicks
    (90,140), (130,165) and (150,115), 76x86 at (101,76), 400%.
  - `magic-glint.gif` (2026-12-23): `pens-after-arena`, the Searing Blade (`setitem.py ITEM rec=`), a staff +2, a long
    sword +2 and a gythka +3 (`itemplus.py`), clicks (90,140) and (200,150), the pointer at (200,60), 45 Ctrl+F5 captures,
    76x76 at (162,99), 400%, 9 hundredths a frame.
  - `dust.png`: the walk starts about 12 captures after the click: frames 12, 16, 19 and 23 of a 0.06 s loop, crops at
    x 80, 92, 100, 108 (y 30).
  - `bonescale.png`: a fresh load (no Searing Blade from magic-glint's edit), then the recipe; the lantern square is
    at crop (7-25, 141-158).
  - The combat log's stills: `camera.py 1010 1368` in round 2 put the party and the guards left of the panel (read
    `memberpos.py N` and `foepos.py` first); + at (311,129) needs a click (`click.py X Y`, not `none`); the level button
    (272,74) cycles Short, Detail, Least. `hit-chance-hover.png`: the pointer on a guard's body (foepos's x, y+6); on
    the floor beside them it shows "N attacks of opportunity". `squares-in-reach.png`: a short walk, R, Tab until the
    ring is clear: the red crosses (attacks of opportunity) show east of the guards.
  - `floating-names.png`: three "Miss" labels at once never came in two runs; find the best frame by a template
    match of the label's text pixels (#D7D7E3, outline #180C04) over the loop's captures.
  - `fogbolt.png`: a Lex hit before his turn can't cast ("YOU WERE HIT"): reload. The Templar may stand under the
    docked panel: `panel.sh hide` first. Grab 20 of the window loop had the bolt in flight.
  - `semyon-escape.png` (new recipe; memory edits): `semyon-rack-user`, `gameflags.py 782=1` (ESCAPING),
    `teleport.py 1576 744 1416 640`, `walkto.py 1576 760`, the look pointer and a slow press on him (176,72), **Talk is
    the look box's first diamond (200,101)**; the pointer parked at (170,170). `route.py` from the save's spot walks
    into an Arena Guard's fight.
  - `ravager-save-pages.png`: up to 3.0.4 an F5 could reach the game instead of the dice log ("SOUND EFFECTS ON", no save: #1915);
    close any window and press it again. The grab made exact: every second column, rows `int(r*2.4)`.
  - `whirlwind.gif`: the arena's second wave ("Yell something back?", No). `camera.py` alone doesn't redraw: use
    `scroll.py` to bring the foes into view before aiming. Window grabs tear now and then: drop those whose slab
    patch differs (`compare -metric AE -fuzz 5% -extract 100x80+220+155`).
  - `floating-charges.png` (not retaken): Armor's charges need a hit on Gerakis, and none came in two waves; a
    Ctrl+F5 loop can't run beside `shot.sh`.

### Retakes of 2026-12-22

- **The retake of the charges, the backstab and the last wide pictures** ([log](logs/2026-12-22-wide-pictures-last.md)):
  - **Record, don't loop**: `ffmpeg -f x11grab -framerate 15 -video_size 320x240 -draw_mouse 0 -i :91.0+0,0 -c:v libx264rgb
    -preset ultrafast -qp 0 FILE.mkv` beside the play loses no moment and does not fight `shot.sh`. A 320x240 frame less
    every 6th row (`np.delete(frame, np.s_[5::6], 0)`) is the game's 320x200.
  - `floating-charges.png`: `arena-celgor-user`, Armor on Gerakis's portrait **before** the arena (U, Cilla 112,108, 177,59,
    66,62), `panel.sh hide`, `viewto.py 500 380`, clicks (144,140) and (150,185), then G (Guard) every party turn: the
    Sligs come and hit him about twice a round, so ten charges give plenty of frames.
  - `backstab-see-through.gif`: `skull-temple-attack`, `clockset.py 273600` (noon, memory only; the save is at 02:30),
    `route.py 1560 808`, `route.py 1640 712`: the fight. G for the others, Tab and Return on Cenna's turn (member 3)
    until the dice log has BACKSTAB (rounds 1 and 3 in two tries). 143 frames at 15 a second, 640x480, `palettegen=stats_mode=diff`,
    `paletteuse=dither=none:diff_mode=rectangle`: 246 KB.
  - `wide-inventory-*.png`: `loadsave.sh` works on the program again (wide). With `DS_WIDE=0` its title click landed on
    START GAME twice: click the title by hand at the 4:3 picture's (480,400), and the second click opens LOAD. After
    Gerakis's hands are swapped, close and open the inventory before the grabs: his portrait changes only then.
  - `wide-creation-panels.png`: the wide board (`DS_WIDE_CREATION`, both games; `RAV_MENU=1 ravload_recomp.sh`), picture
    positions: the big portrait (220,380) 13 times for the thri-kreen, 13 more for the mul, 8 in the sequel for the
    half-giant; DRUID (990,228), FIGHTER (1000,260), FIRE (940,632); the pointer parked at (1104,904). Each grab box-scaled
    to 960x540 at (0,34), (972,34), (0,620), (972,620).

### The area editor, the Loader window and half-elves.png (2026-12-21)

No game play is needed for these.

- **Five of the area editor's pictures** (`docs/area-editor/` has 26; seven are a
  script's, [below](#retakes-of-2026-12-25)): run `python3 -m dsloader.editor` from a scratch copy of
  `obsidian-edition/` (`cp -r` to /tmp), so **New from** and **Save** can't touch the repository's `areas/`.
  Xvfb 1440x900 on a display of its own (1440x1100 for `modal-sl-free`, whose list has grown past 900 rows). The game folder must have had a Loader start, so the Isles' layouts show under
  **Free areas** (17, 23, 32 and 51 to 98 are left; Draj's four maps hold 46, 47, 48 and 50). With no window manager, run `xdotool windowfocus` before typing. In a Tk entry,
  clear with End and BackSpace, not Ctrl+A; in a text box Ctrl+slash selects all. `sl-ground-1x`: New from 2 into
  17, Art from area 3, the doorway of AREA-EDITOR's example (2; 59 57 5 1; 61 60), 1x. `wotr-objects-2x`: New from
  50 into 53, Find 12, select the Preserver, 2x. `talk`: the Druid (43) on area 17, a quest flag The watch,
  Placement > Talk with the page's five lines. `trigger`: area 53, New trigger, the page's three lines, rect 74 88 3 1
  (75 84 overlaps the doorway). `import -window`, then quantize to 256 colours.
  On 2026-12-30 only the caption of the **Map name** button changed in `wotr-objects-2x` and `trigger`: it was cut from a grab of
  the same window at 1440x900 and put in its place.
- **viewer.png** (the Loader window): a DOSBox copy renamed (`dbfake`) running `FAKEPTY.COM -exit`, then
  `python3.12 -m dsloader view --pid PID` (the python with tkinter) from the scratch copy, its `settings.json` with
  `developer_tabs: true`. Clicks at 1320x780: All fields (161,116), Memory tools (948,116), the name box (840,189),
  `sadira`, Search (989,189), the hit (900,263), Assign (1027,229), a byte (881,547); drag the sash from 710 to 610.
  Quantize to 256 colours.
- **half-elves.png**: drawn from the Shattered Lands files with `sprites.Pictures.build`, no role and no gear: rows
  humans 300/301, elves 304/305, half-elves 306/307, frames 0, 3, 7, 9 and 11, 32-pixel cells bottom-aligned on
  (196,150,104), 4x, 1364x396.
- **docs/outfits/**: `python3 -m dsloader.docoutfits /tmp/playtest/inst /tmp/playtest/rav` from `obsidian-edition/`;
  replace only the files whose bytes changed.

### Retakes of 2026-12-24

The recipes above still hold; what differed, by picture ([log](logs/2026-12-24-docs-pictures-retake.md)):

- **Several games at once**: each agent its own worktree, `PLAYTEST_WORK`, display and copy of the games. `picstart.sh` and
  `pacerec.sh` set :55 themselves and `picstart.sh` kills every DOSBox by name, so do their steps by hand beside another game. A
  folder first in `PATH` whose `dosbox` runs a renamed copy with `SDL_VIDEO_X11_WMCLASS=dosbox` lets the kit's scripts work. The Loader
  window attaches to any DOSBox it finds: give it `--pid`.
- `options.png`: crop 696x3564 at (620,116) under openbox (26 December: **What runs the game** first, `runs` first in
  `options_open`; both games as links in `/opt/GOG Games`, named in `settings.json`; 27 December: 696x3594, and with no
  window manager at (619,96)). The Options tab at (840,137); click the
  Characters tab last, or a yellow frame shows round the page. `picture-modes.png`: crops 294x290 at (380,204).
- `magic-glint.gif`: `setitem.py 15 63`, `itemplus.py 15 2` (the metal long sword; a bone one glints in fire's colours).
- `effects-charges.png`: cast Armor before any `spellsetup.py`, which raises her level (10 charges became 13).
- `shadowseeker-box.png`: `setitem.py 20 rec=0afc0e000000f055000073000000000e06ff470101`, right-click (66,92), crop 116x76+72+56, 200%.
- `weapon-picker-options.png`: crops 214x182+53+9 scaled to 642x655, 12 apart; open the window with the pointer already where the
  bow's tile will be.
- **The area editor**: `compare` on a 1500x960 screen, `test-from-here` 1280x960, `scatter`, `talk` and `trigger` 1440x900.
- `celgor-body.png`: don't empty his lists (the scroll is lost); only add the bracers with `npcitems.add_to`.
- `fogbolt.png`: `sheetbyte.py 0 0x45 or0x40`, the foes held with `foeset.py C eff=34`, Lex at (96,150), the icon (214,60); DOSBox
  slowed by 14 Ctrl+F11, filmed at 60 a second.
- `whirlwind.gif`: castable in the arena's first wave: `sheetbyte.py 3 0x22 5`, `spellsetup.py 3=12`, CLERIC, LEVEL 6, the icon
  (233,60). A loop of 3 frames.
- `floating-charges.png`: cast Armor from USE before the arena, then guard (G) every turn.
- `pens-asks.png`: `walkto.py` 1816 1440, 1816 1500, 1720 1510 (`route.py` stops short); the camera 1560,1368, the eye (112,128),
  Talk (135,158).
- `semyon-escape.png`: `teleport.py 1576 744 1416 640` after the flag, look, a slow press at (176,72), Talk (200,101).
- **In a fight** park the pointer at (240,31), the status box's lower edge. Writing the camera can garble the map's tiles: drag it
  (`scroll.py`), and for a GIF cut the drag out of the film.
- **Our own maps** (`isles-*`, `draj-market`, `skimmer`, `lantern-continual-light`): `temple-saved`, `gameclock.py 12`. After an arrival
  `scroll.py 0 20` and `0 -20` clear a leftover hourglass; park the pointer at y 198 (199 scrolls). The Far Sands from the
  village, so that the party stands spread out; `startat.py draj-market 60 42`, the seller's line clicked away; `startat.py skimmer 66
  49` filmed by ffmpeg at 10 a second with the pointer at (317,197), every 6th row dropped; the lantern by `giveobj.py 0 2758`, put on at
  (66,150), then `gameclock.py 22` and `startat.py far-sands 26 37`.
- `journal-isles.png`: take Hadra's quest by talk at `far-sands 29 37`; the window at 1320x780, Quests, "Grey Isles", the divider at 585.
- **Dark Sun Recompiled**: an Xvfb of 1960x1200 holds the 1930x1113 window at (0,0); crop the root at +5+28. If the title menu
  is still up after LOAD, click LOAD SAVED GAME (1005,589) and LOAD (1378,265) again and restart the dice log. Its zoom is
  kept between starts: wheel down twice after Tyr's 5x. 4:3 inventory, picture positions: the right hand (197,330), the left (520,330),
  Cilla (85,600), Thy'rokh (85,430). `ravclock.py` wants `rav.pid`: copy `dsun.pid`.
- `wide-creation-ravager.png` (4:3 / wide): PSIONICIST (790,196) / (1054,356), KITS (690,498) / (945,692), M-WARRIOR (786,442) /
  (1034,632). If THAC0 and AGE go at the kit's click, CON right then left (19,553) / (43,755) and the hit points (245,629) /
  (341,838) bring them back.
- `buildcheck.py` ends "NOT THE BUILD" on `label_put` and the item types' and names' lines though `DSCLOG.EXE` is nasm's own build byte
  for byte: compare the EXE before believing it.

### Retakes of 2026-12-25

[The log](logs/2026-12-25-docs-review-pictures.md).

- `leftover-well.png`, two halves side by side, 1280x480, 256 colours. **The left**: `loadsave.sh temple-saved`,
  `giveobj.py 0 1603` (Degula's Tear), `startat.py 31 82 80`, `gameclock.py 12` (it is night on arrival), `panel.sh hide`. One Down key
  brings the question, Y answers it; the pointer parked at (66,128), a window grab at 200%, then the box away and N to climbing down.
  **The right**: `startat.py 31 108 57` sets off the wyverns' attack, which gets the villagers walking (`fightout.sh`, "Goodbye.", N).
  `startat.py far-sands`, then back with `startat.py 31 77 83`. When a villager stands at the well (1304,1304), put the eye up,
  `scroll.py 0 36`, click his chest (225,86), then the lips (133,117).
- `creation-weapons.png`: the recipe of 2026-12-15 as it stands, from `kitbegin.sh` and NEW in slot 2 (a right-click at
  (112,52), then (158,57)).
- **The area editor's `talk`, `add-step`, `ready-made`, `sheet`, `lights`, `nightfall` and `trigger`** (since 2027-01-01, when its pages changed):
  [a script](logs/files/2027-01-01-map-editor-pictures.py) opens the editor in its own process, presses its buttons by their names and crops the windows. It takes
  ten seconds a game and gives the same pictures to the pixel each time. The bar's counts move whenever a map of ours takes or frees a saved number.

### Shapeshift's picture (2026-12-26)

- `shapeshift.png`, two halves, 1692x574, 256 colours: Dark Sun Recompiled at 1920x1080, `pens-after-arena`, autosave off. The party stood
  round square (105,21) of the slave pens, two ssurrans (object 84, 90 HP each) at (108,24) and (100,23), and the fight begun; Cermak
  made [a druid of the 7th level](PLAYTESTING-FIGHTS.md#a-druid-in-a-beasts-shape) by `kitset.py 2 6 7 0`, with some wounds. **The left**: his
  USE screen, the pointer on the button. **The right**: just after the click. Each frame cut to 1680x1080 (from x 120 and from x 240),
  box-scaled to 840x540, 12 apart, under a line 34 high with the captions.
- `shapeshift-change.gif`, 376x300, 98 pictures, 4.9 seconds: a film of the same place on Dark Sun Recompiled at 1920x1080 and 30 a second,
  the figures moving while they stand, the druid turned into a wyvern and back. Two cuts of `crop=376:300:572:272,fps=20` run on as one. The
  first goes from just before the druid crouches to the wyvern's second round of wing beats, wings up. The second starts 0.15 seconds
  after the USE screen closes and ends as the druid stands, its last picture held for 0.8 seconds (`tpad`). 128 colours
  (`palettegen=max_colors=128:stats_mode=full`, `paletteuse=dither=none:diff_mode=rectangle`).
- `moving-figures-beasts.gif` (960x600) and `moving-figures-monsters.gif` (960x690), 4 seconds each at 15 a second: the feature shorts' films
  of the desert at area 7, round square (42, 52), on Dark Sun Recompiled at 1920x1080, with the creatures put there
  ([how](logs/2026-12-26-feature-shorts.md#the-fourth-short-figures-that-move-2026-12-27)). `crop=960:600:480:180` from 0.3 seconds of the first
  film, `crop=960:690:480:180` from 5 seconds of the second. Colours as for `shapeshift-change.gif`.

### Retakes of 2026-12-27

[The log](logs/2026-12-27-manual-pictures.md), with what every picture of the manual was compared with. All on Dark Sun Recompiled at 1920x1080, the
software renderer (`SDL_RENDER_DRIVER=software`), no autosave or quick save, never saved, both games' files beside the test copy (without
Wake's the Loader draws stand-ins for the great axe, two-handed sword, lotulis, double spear, trikal and darts).

- **Places in the wide view** (picture positions; the window at 0, 0 puts the picture at 5, 28): the title menu's CREATE CHARACTERS (960,503) and LOAD SAVED
  GAME (1005,589); the game menu's Character (483,287), Journal (960,287), Saves (1216,287); View Character's four members (509,322), (766,322), (509,622),
  (766,622), a right-click on an empty one, then NEW at (755,330), (995,330), (870,627), (1127,627); on the wide creation screen the classes at x 1000, y 195 and 31
  a row, the lower parchment at x 990, y 565 and 31 a row, KITS (945,692), DONE (1112,868), EXIT (1140,780). The wide creation screen for a
  title-menu character needs a dice log with the wide sheets on (`PT_WIDE_SHEETS=1`, `widedice.py`).
- `wide-inventory-sl.png`, `wide-inventory-ravager.png`, `wide-inventory-thief.png`, `wide-creation-sl.png`: only the wide halves are new (a whole grab box-scaled to
  959x541, at (733,33), the second row's at (733,619)); the game's own halves are as they were. The Battle Mage: a human, PRESERVER, KITS, BATTLMAGE.
- `wide-creation-panels.png`: the four whole grabs box-scaled to 960x540, at (0,34), (972,34), (0,620) and (972,620).
- `show-usable.png`, `creation-weapons.png`, `game-journal-talks.png`: whole grabs, 1920x1080. The Alt picture is `pens-after-arena` with the key held; the
  gladiator's window opens on WEAPONS; the talk is Wake's Beggar in Tyr, "Why must you beg on the streets?", then the Journal's TALKS.
- `weapon-of-choice.png` (a Swashbuckler, the pointer on the long sword) and `weapon-picker-options.png` (a fighter, a fighter/air cleric, the pointer on the
  bow, 12 apart): the window cut out at 1080x921 from (420,81), three screen dots made two.
- `xp-next.png`: View Character's lower panel, 690x246 from (888,600), Cilla of `pens-after-arena` picked.
- `celgor-shop.png`, 1932x540: two whole grabs box-scaled to 960x540, 12 apart. `selling-junk-celgor`, `gameflags.py 760=0 761=0 762=0` in memory (he
  hasn't met the party then), a look at Celgor, Talk, the first answer twice, "Show us what you have".

### Retakes of 2026-12-29

All on Dark Sun Recompiled at 1920x1080 (window 1930x1113, the grab cropped at 5, 28), never saved.

- The wide halves of `wide-map-sl.png`, `wide-map-ravager.png`, `wide-inventory-ravager.png`, `wide-inventory-thief.png` (Ar'Anda) and `wide-creation-ravager.png`:
  the new colours. A grab box-scaled to 959x541 at (733,33), or (733,619) in the second row. Thy'rokh's portrait (130,590), his gythka (284,450).
- `wide-night-light.png`: `pens-after-arena`, `gameclock.py 0`, Kurzak's call clicked away, once with `DS_WIDE_LIGHT=0` and once without, side by side.
- `wide-rich-map.png`: parts of the richer maps' own pictures: the lava of Shattered Lands' volcano and the pond near Humbleton, `DS_WIDE_RICH=0` on the left.
- `species-enemy.png`: a whole grab of the window at half size.
- `widedice.py` and Shattered Lands' dice log can't both run from one mod folder: stop one before the other.

### Retakes of 2026-12-30

- `wide-inventory-sl.png` and `wide-inventory-ravager.png`, the lower wide half only (the gythka's new words): the picture without the frame box-scaled
  to 959x541, at (733,619). A right-click opens the parchment and the next one closes it. It stays open when the pointer moves off, so move the pointer to
  the lower right corner before the grab. Gerakis's hands are swapped first. If the dice log joins after the load, close and open the inventory once,
  or the small figures are the old ones.
- `wide-item-box.png`: `giveobj.py 0` with the items' RDFF numbers (Cahulaks +2 in 2293, Chatkcha 2646, Ring of Protection +1 5218, Cloak of Displacement
  4700, Veiled Robe +2 2582, Boots of Speed 2668), a right-click on each. Chunk 2293 holds six items and the Cahulaks may not be the first. Each
  parchment is 926x786 from (976,110) of the whole window, box-scaled to 390x333 and put three to a row, 4 apart.
- Two games at once need two dice logs, and the Loader's lock allows only one in a mod folder: end the first game's log before the second starts.

- `weapon-of-choice.png`, `weapon-picker-options.png`, `creation-weapons.png` ([the log](logs/2026-12-30-weapon-window-pictures.md)). The WEAPONS button
  (1735,988) opens the window before DONE, so no power has to be picked. EXIT there is at (1310,918), then EXIT at (760,504) in YOU HAVE MORE, and the
  same character can take another class. The gladiator's is the window alone, 1070x910 from (425,85). The two others keep the 2nd and 3rd of every three
  dots of 1080x921 from (420,81).


### Retakes of 2026-12-31

All wide, on Dark Sun Recompiled with the window at 1930x1113 and the picture at (5,28); positions are the picture's.

- **The stone pointer on the Journal and the world map** needs the program's page mailbox: start it with `DS_CALENDAR=DIR/calendar`, a file holding `?`, and
  give the dice log the same folder (`pagescreen._session`, `pagescreen._pid`, as `pagedice.py` does). Without it the pages open in a Tk window, with the
  system's white arrow. `widedice.py` alone sets only the sheets.
- **The Journal's place** after a load: `gameflags.py n198=LOW n199=HIGH`, the last entry's id cut into two signed 16-bit numbers. `n178=4 n175=2 n189=16384`
  opens three quests of the Isles.
- **The world map film**: `pens-after-scar`, `startat.py 7 60 50`, `teleport.py 1000 1000 840 890` (the arrival square is shut in), `startat.py 8 64 60`,
  `startat.py 10 64 12`, `gameclock.py 6`.
- **`wide-tyr-day-night`**: `lightprobe.py 3 0 0 0` only before the night half. By day a real coin adds nothing, but the probe's does. `ravclock.py` 12 and 23.
- **`wide-arena-night-fight`**: `arena-celgor-user`, `gameclock.py 23`, out through the gap in the bones, the pointer at the bottom edge for a second so
  the platform is in view, then a click on it. A round fought with Tab and Return, G when a member can't reach.
- **`wide-night-light`**: `gameclock.py 0`, the wheel down until the room's right wall shows, once with `DS_WIDE_LIGHT=0`.
- **`combat-log-detail`**: the + at (1874,728) gives the 12 lines with their tabs.
- **`backstab-see-through.gif`**: `ravager-after-ambush`, START GAME from the title, Ar'Anda's turn: Tab and Return.
- **`magic-glint.gif`**: `pens-after-arena`, `setitem.py 15 63`, `itemplus.py` on 15, 18, 20 and 21, a look at the inventory, then the map.
- A change of the wheel's zoom stays for the next start: set it back. The pictures are at the program's
  normal zoom (`zoom=3` in `dsun.ini` beside the program); at 2.5 the figures and labels come out too small.
- **The arena with the mended shadows**: `gameclock.py 23` in the middle of a fight turns it to night, and the shadows follow at the next step of the map.

### Retakes of 2027-01-01

[The log](logs/2027-01-01-pictures-for-the-docs-review.md). Recompiled's pictures are at 1920x1080 and never saved; positions are the picture's (the window's less 5, 28).

- **A load in the wide window**: `loadsave.sh`'s clicks are for the 320x240 window and leave the wide one in the intro. Start with `start_recomp.sh`, click (15,255) once
  a second until the title menu is up, then LOAD SAVED GAME (1005,589), which may take a second click, and LOAD (1378,265). Start the dice log again after it.
- **Places**: a map place (wx, wy) is at 960 + 3 * (wx - camera x - 160), 540 + 3 * (wy - camera y - 100) at the normal zoom. `pointer.py` right-clicks in the small window, so
  do that by hand on bare floor until it reads the mode you want.
- **The creation board**: classes at x 990, y 196 and 31 a row; the lower list at x 1000, y 567 and 31 a row, its last line (945,692) turning the page; the painting
  (220,380); the die (660,535). A click on a picked class or kit takes the pick back.
  - `first-evening-create.png`: DRUID, its spheres' page, the pointer by the name.
  - `species-enemy.png`: a ranger with a discipline and a sphere, DONE, four powers at y 348, x 762, 856, 950 and 1140; the window comes after them. WEAPONS alone never opens it.
- `celgor-shop.png`: as on [2026-12-27](#retakes-of-2026-12-27). He stands at the party's square: the eye on (917,436), Talk (990,470), key 1, boxes clicked at (1500,200), key 1, a box.
- `recompiled-wide-view.png` and `combat-log-detail.png`: `arena-celgor-user`, `L`, clicks (990,760), (990,950), (995,1060), the pointer at the bottom edge for a second, (940,620), and
  the Announcer's boxes away. The first is K'ratchek's first attack (Tab, Return). The second is the next wave: **+** (1866,726) and the level button (1706,466) on a party member's turn, then
  Gerakis's Tab and Return, grabbed 0.9 s later.
- `moving-figures-monsters.gif`: `pens-after-scar`, [the creatures](logs/2026-12-26-feature-shorts.md#the-fourth-short-figures-that-move-2026-12-27) of area 7, the log hidden; 4 s
  of `x11grab` at 30 a second, 15 kept.
- `loader-start.png`, `loader-options.png`: the Loader at 1320x780, both games in `/opt/GOG Games`, `recompiled` in `settings.json` naming any Linux program that has a
  `builder/tools/build_game.py` beside it. `"new_release": false` (or **Stop telling me**) takes the line about a new version away. Taken from a copy of the folder, so its `settings.json` isn't yours. Retaken later that
  day: `loader-start.png` for the words about F9 and the Keys page, and `loader-options.png` cropped to the Options tab (`crop((628, 98, 1298, 730))`) with the example of
  its page: `"options_open": ["saves"]`, `"quick_save": false`. Put the pointer up at the title first, or the option under it is lit.
- The numbered marks on `first-evening-turn.png`, `first-evening-heal.png` and `area-editor/first-map-place.png`: [a script](logs/files/2027-01-01-numbered-marks.py) draws them on
  a grab. The last one is the editor on a new map from Silt Sea north, the Wind Druid at (379, 386), the map pane cropped to (640, 400, 960, 640) of a 1440x900 screen, twice as large.
- `calendar-in-game-sl.png`, `world-map-ravager.png`, `game-keys.png`: the program's pages drawn by the Loader's own code at 1920x1080, no game started.
- `half-elves.png`: [a script](logs/files/2027-01-01-half-elves.py), from the figures the class outfits change.
- **43 pictures left the manual** the same day, since no page for players showed them or because they were pictures of text. Their recipes stand under their dates here.

## Research with pictures, not for the docs

Recipes that use pictures to look into the game rather than to make a docs picture (those are
[above](#the-docs-pictures-one-by-one)).

### Outfit and portrait checks

- For an outfit review with the loader detached, stage the walking and fighting chunks in the disposable
  pictures file before DOSBox starts. Record the object, figure, class combination, and worn items for each
  party member. A fixed-state capture can verify how the sprite and its palette cycle look in the map view.
  Exercise inventory changes separately with the loader attached. [Dwarf and human play
  log](logs/2026-11-23-dwarf-human-outfits.md)
- For Cilla, load the Shattered Lands `pens-after-arena` save and select the fourth party member in
  inventory. Its saved elf figure is 5 and its class bytes are 11, 6, 17 (Preserver, earth Druid, Thief).
  The female elf with all three is a ready-made character outside the creation roster. [Cilla’s portrait and
  sprite check](logs/2026-11-30-cilla-outfit.md)
- **Outfits beside the stock people on a real floor**: cut a clean floor patch from a `shot.sh` capture (its
  palette is the game's), tile it, and paint the built pictures (`sprites.Pictures.build`) and the stock ones
  (SEGOBJEX `BMP` frames 0 front, 1 back, 2 side) on it, feet on one line: the scripts are in project files
  `class-figures/stock-comparison/tools/`.
- **A portrait with newly opened hems** ([inventory portrait hem checks](logs/2026-11-29-portrait-hems.md)):
  compare the transparent pixels and the margins with an empty parchment panel captured in the same area;
  checking only the painted pixels misses a stock garment showing through the opening.
- **The creation screen's full-length picture across classes** ([folded-arm pixel
  check](logs/2026-11-29-thri-kreen-arms.md)): the panel stays in place when the class changes, so the same
  crop (`110x120+0+0`) compares across captures. For a transparency check along the outer edge, capture the
  human first and compare the newly exposed parchment at the same screen coordinates.
- **Class portraits** ([both games' human inventory captures](logs/2026-11-30-human-roster-inventory.md)):
  from the PENS save, I and each party face: Cermak wears his Preserver outfit; compare Gerakis, K'ratchek
  and Cilla with the game's half-giant, thri-kreen and elf inventory pictures. The DOS helper reads the
  portrait from the prepared RESOURCE.GFF, so the check works with the dice log detached too. For human
  fittings, capture the central parchment after each party selection and again back on the first member.
  In both games the human portraits start at (96,49) for the man and (98,52) for the woman, in game
  pixels; in a 320x240 grab, game row y is screen row floor(6y/5).
- **The party's outfits in the new game's opening** ([log](logs/2026-12-01-opening-outfits.md)): the opening is drawn once as the arena
  loads (party thing 0, Gerakis, made with the stock model 2072, slot loaded) and then holds still: the announcer's boxes and the
  show fight (all computer turns, no main-loop pass, so no `VIEW_REDRAW` and no CHANGED thing taken up) never draw the gate again
  till "Step forward". Whatever the Loader repoints after that first drawing stays unseen (thing 0's flags stay 11h, slot FFFFh).
  To time it, poll DS:6694h (thing 0: +0 flags, +0Fh slot, +18h picture) every 0.1 s from START GAME, with the copy's mtime and
  DSCLOG's +242: in DOSBox the things appear about 23 s after the first click, the one main-loop pass comes 1.7 s later. The
  same on the recompiled program, about 43 s in.

### Dust

- **Dust that looks wrong** ([log](logs/2026-12-07-dust-fast-walk.md)): `dustpuffs.py` prints the live puffs' ages each quarter
  second while the party walks; all 24 live and none past half of DUST_LIFE (18) was the ring cut short on a fast game
  (solid pale dashes, Recompiled). On Recompiled point `rav.pid` at the program for `ravdice.py` (the Loader makes the
  dust's table: no dice log, no dust), and walk on dirt (Tyr's yards, the house east of `ravager-after-ambush`'s start).

### Check a weapon on a live opponent

Use the [Kraxis and Tyr checks](logs/2026-12-19-npc-gear.md). For a map
entry i, read the two little-endian words for picture and object together.
In Shattered Lands the entry starts at DS:6694h + 32 × i and the words
are at +24 and +26 decimal. In Wake use DS:67BBh + 37 × i and +25 and +27.
Match the picture to the Loader's OJFF +12 and the weapon to the dice log.
In the final battle start grabbing the window **before** dismissing
“Without another word”. The commander can take the first turn.

### The map at night and the lights

- **The map at night** ([log](logs/2026-11-30-night-tint.md)): `nightprobe.py HOUR` writes the night pass's table for that hour and redraws the view, whatever the area;
  `nightprobe.py off` turns it off. Compare a `shot.sh` capture with it off and on.
  - **With the Loader's dice log running** (`loadsave.sh`) the clock's hour comes back at its next pass: capture within half a second, or stop the dice log first.
  - **It wants a palette read by the helper**: with the dice log never run it asks SL's DSCLOG for one (+224) and waits up to 5 s, else leaves the pass off and prints a
    warning. A table made from an empty palette turns the map one colour, a nearly solid red in the slave pens ([log](logs/2026-12-02-carried-lights.md)). So attach the
    dice log to the current DOSBox first.
  - **Either game's helper**: in Wake of the Ravager (`ravload.sh NAME`, its pid in `rav.pid`) it keeps the sequel's cycled 0-31 and redraws by DSCLOG2's +1922.
  - "no BIOS signature found" means that the BIOS date at FFFF5h has been written over: `live.py` falls back on `hostbase.py`.
- **An arrival on film** ([log](logs/2026-12-23-draj-pink-flash.md)): `arrivalfilm.py OUT AREA [COL ROW]` films the jump into an area
  and says whether its first picture had the area's own colours; `FOOT='command'` films a walk through a real exit instead.
  Do it at night (`gameclock.py 22`, `ravclock.py 23`): by day most maps have the night pass off and a wrong table doesn't show.
- For the inventory light square, load the after-arena or after-ambush save and open Inventory with I.
  Compare the 18×18 area at game (57, 141) against the waist above it. The [inventory light-slot
  log](logs/2026-12-02-light-slot.md) has the native captures and identifies the occupied and free form IDs
  in both games.
- For a placed NPC light, read the live entity number from map-thing word +01h and the object from +1Ah in
  SL or +1Bh in Ravager. Compare the actor’s starting square as well. Shattered Lands can reorder the
  original region entries when it snaps actors to their squares. [Wyrm Belly worker
  check](logs/2026-12-03-forty-npc-lights.md) A camera move or loaded save can give the same actor a
  different map-thing number. After setting a fixture clock, wait for the native palette and profile bytes
  before comparing screenshots. [Guard and templar play check](logs/2026-12-03-npc-lights.md)
- For the original SL Lesser Fire Elementals, launch a disposable game with `-k911 -r27 -x14 -y9 -s`, select
  Start and dismiss the region splash. The Fire Fields place the party by four visible native light centres.
  Compare one source after the VGA redraw has finished and the DOSBox window has returned to its normal
  size. [Fire Fields trace](logs/2026-12-03-light-review-5.md)

- **A carrier's light without an item edit, and the sizes built** ([log](logs/2026-12-08-brighter-wider-lights.md)): `lightprobe.py A B C D` writes the night pass's four
  party bytes (0 none, 1 torch, 2 lantern, 3 coin) and redraws. The Loader writes them only when the party's worn lights change, so they stay with the dice log running.
  - **With no arguments** it reads them, WORLD_ON, which things have a profile and which stand in a light (the kind byte's top bit, `NIGHT_HIT`'s), and the radii and
    tables the helper was built with (`light_sizes.inc`). It finds DOSBox or the program by `dsun.pid`/`rav.pid`.
  - **The pass has light tables only once the Loader wrote them**: at night, with a map light in the area (the pens' braziers, a Tyr soldier).
  - **The hour**: `gameclock.py 23` in Shattered Lands (`gameclock.py 0` from a morning save sets the clock below zero) and `ravclock.py 23` in the sequel.
  - **`pens-after-arena`**: the jump brings Kurzak's call ("Gerakis! Get up here!"). One click on its box (`click.py 200 40`) and the view redraws, with the pens' three
    braziers in view (camera 1512, 240).
  - **`ravager-after-ambush`**: hide the combat log first, or it covers the party: `L` to the sequel's window, for `panel.sh` finds the first window.
- **The sequel's dice log by hand** (ravload.sh starts none, and without it the night pass stays off), from `obsidian-edition/`: `python3 ../playtest/session.py start
  $WORK/dice.pid python3 -u -m dsloader dicelog --pid $(awk '{print $1}' $WORK/rav.pid) > $WORK/dice.txt`. Run `session.py stop $WORK/dice.pid` before the next: a pid
  file left behind says "stop the previous session ... first".
- **An older `wide.c` to compare against**: build it alone (`git show origin/main:runtime/wide.c` over it, `cmake --build build/cmake`, copy `dsun`, put the file back, build
  again) and run it with `DSUN=/tmp/dsun-old DSUN_BUILD=<program>/build/ds1o`: the lists are the helper's, so it runs.

### An icon's shimmer

- **An icon's shimmer** ([log](logs/2026-11-18-item-glows.md)): the game cycles four runs of the palette
  in the inventory too (1-5 green, 6-10 violet, 11-15 the water's, 240-248 fire). Move the pointer
  off (`click.py 280 190 none`), take four `shot.sh` captures 0.4 s apart, crop the cell
  (`convert -crop 22x22+X+Y +repage -scale 800%`) and `+append` them; count the pixels of the
  glow's hue that change. In `fountain-user`, items written with `setitem.py` before the ambush's
  speech is clicked are in hand for the fight: Jenna (member 1; her slot-10 weapon at the
  inventory's 173,92, her chest at 173,70), Seneca (member 3: the 4th portrait, 22,160).
  Twelve icons side by side ([log](logs/2026-11-29-named-icons-review.md)): Jenna's backpack items are 118, 26,
  105, 107, 106, 121, 122, 120, 117, 116, 22, 23 (cells column by column from 195,26); write them with `setitem.py`
  ITEM rec=HEX (records from `worldgear`), then a plain `xdotool key i` (`key --window` never reaches the game) and
  her portrait (20,62). With twelve writes the ambush starts first (about 15 s after loading): I still opens
  the inventory in the fight and the portraits still switch, so the look works either way.
- **A shimmer across many items at once** ([log](logs/2026-11-29-magic-glows.md)): a burst of grabs (`ravburst.sh`, or
  any numbered `$WORK/burst/NAME-N.png`) read with `cellshimmer.py NAME`: each 40-pixel cell that changes, with
  the changing pixels' mean colour (blue, violet, green or fire tells the run). The inventory draws a picture once:
  after a change to OBJEX, start the game again before judging it.
- **SL heirlooms in the sequel for a look**: `heirsave.py IN.SAV OUT.SAV OBJ...` gives the save's party items
  in turn (any object of the Loader's SL copy, its own items too), then the Loader's transfer
  ([RESEARCH-RAVAGER-RECORDS.md](RESEARCH-RAVAGER-RECORDS.md)); a copy of `$WORK/rav` needs `CHARSAVE.GFF`
  (from `saves/ravager-after-ambush`).
  A Loader item with no record of its own (the bracers' tiers, the named weapons) goes in as `rec=HEX`
  (`worldgear.bracers(5).hex()`). **Look at their shimmer in a started game**: the roster's inventory from the
  title menu doesn't cycle the palette ([log](logs/2026-11-29-named-icons-review.md)); START GAME, "Lead on!", and I in
  the Draxans' ambush does.

### The Loader's window in the container

- **The window's Play Shattered Lands (once Start the game) in the container** ([log](logs/2026-11-19-final-audit-fixes.md)): it runs `prepare_patched_game`
  (the copies rewritten, a check of `write_atomic`), then stops at GOG's `DOSBox.exe`, a Windows
  program ("[Errno 13] Permission denied", a message box: OK at 1000,470). A game it was attached
  to that is killed is seen within a few seconds (`Disconnected (process N has ended). Waiting for
  the game...`; logs/2026-11-19-older-loader-bugs.md).
- **The window across a kit reload** ([log](logs/2026-11-19-final-audit-fixes.md)): `loadsave.sh` is a new DOSBox (start.sh
  stops the one in `$WORK/dsun.pid`; the game has no load without a restart here), so the window shows
  `Disconnected (process N has ended)` for a few seconds, then attaches to the new one by itself,
  through the title and the load: no Reconnect needed (still kill start.sh's text dice log by pid,
  or two Loaders follow the game when the window's folder isn't the kit's).
- **The party view's thief skills**: the Characters tab, the mouse wheel over the cards (25 clicks
  of button 5) to reach the fourth; a thief's card ends `Thief skills now: pick pockets 72%, ...`.

### Video for a trailer

- **Video for a trailer** (logs/2026-11-29-youtube-trailer.md, tools in [trailer/](trailer/README.md)):
  `trailer/rec.sh OUT.mkv SECONDS` records the 320x240 window losslessly in the background while the kit's
  scripts play (`topartyfight.sh` + `KEEP_HP=1 fightout.sh` gives the menu, the decree, the show fight and the
  arena fight in one take). Leave the camera alone in a fight (a `scroll.py` drag left most of the ambush on an
  empty corner). **The original game for a before-and-after** runs from a copy of the game folder with GOG's
  configuration (autoexec cut, `scaler=none`, the kit's cycles) and its own autoexec: 320x240 too, so the kit's
  clicks and `state.py` work on it; with no click it plays its whole intro. **The Loader's window** needs
  `python3.12` (apt `python3-tk`) on a display of its own (`:56`), and its Dice log tab fills only once
  start.sh's dice log is stopped and Reconnect pressed. **Shattered Lands' music** is General MIDI, silent here:
  its GSEQ chunks (RESOURCE.GFF 1-23, CINE.GFF 26-29) through `trailer/xmi2mid.py` and fluidsynth. The sequel's is
  Ogg files in its `MUSIC` folder.
