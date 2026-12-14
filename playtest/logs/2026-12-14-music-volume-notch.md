# The music volume and DOSBox-X's notch (2026-12-14)

**Under test**: a lead of the audit of 2026-12-13 (`reports/audit-2026-12-13-round-two.md`, "Left for
Daaki", item 1): the level the Loader starts Shattered Lands at in DOSBox-X, (159, 79), was written when
the first number was taken for a slider of the sound effects. It is the game's music volume. Daaki's
decision of 14 December: make it (100, 79), put right the rosters that already hold 159, and prove in
play that the music bar's down arrow works after a load. Branch `claude/dosbox-x-music-volume`.

**Builds**: "before" is the mod at `obsidian-edition` after its pull request 810 (eb5cacb4, a worktree of
its own); "after" is the branch. DOSBox-X 2026.10.01 (SDL2), built here from its public source, started
as the Loader starts it (`start_dosboxx.sh`: a game folder, work folder and display of its own). DOSBox
0.74-3 (apt's) with GOG's configuration, as the kit's `start.sh` starts it. The save is the kit's
`pens-after-arena`. Every number below was read from the running game's memory or from the roster file
(`volbytes.py`, new in the kit); the pictures are grabs of the game's window, cut to the preferences
window and doubled. The sound itself was not recorded. `autosave` and `quick_save` were off, and the only
saves made are the two this test is about (F1, in the DOSBox-X game's own folder). Times are UTC.

**Result**: the lead is real, and wider than the report had it. With the old level the music was never
louder (the driver plays 159 as 100), but the game's music bar went wrong in three ways: after a load it
stood under two thirds at full volume; its up arrow then pushed the number to 106 with nothing louder;
and with the music switched on in the menu the bar was full at 159 and the down arrow did nothing nine
times before the tenth press lowered the music. A save kept all of it in the roster, so it stayed when
the player went back to GOG's DOSBox. With the change the roster is 100, 79, 100 in DOSBox-X (100, 63,
100 in GOG's DOSBox), the bar is full after a load, and the first press of the down arrow lowers the
music, also over a roster the old Loader left. The notch also follows the effects' volume alone now: a
music volume the player set no longer keeps a roster from it, or from going back to 63 for GOG's DOSBox
(part 5). Wake of the Ravager has no music volume bar at all, so it has no such fault, and the Loader's
rule for its roster is as it was (the music byte the 255 GOG's roster has).

## 1. The three bytes, from the game's code

Shattered Lands keeps three bytes together in its data segment (file 4AC8Eh: `64 3f 64`):

| Byte | What it is | Starts at |
|---|---|---|
| DS:232Eh | the music volume | 100 |
| DS:232Fh | the sound effect volume, 0 to 127 | 63 |
| DS:2330h | the top of the preferences window's music bar | 100 |

A save writes them into the roster (`CHARSAVE.GFF`, PREF 100, at +2, +3 and +4, after the difficulty's
word) and a load reads them back (74821h). The music driver's "set volume" (3B11Ah) takes
0 to 100, cuts a higher number down and answers what it took. After each time the game hands the driver
the volume (the load, 74892h; the music switched on, 7F9B5h; one of the bar's arrows, 7F5E2h) it does
"if the driver took less than asked, the bar's top is what was asked". The bar is drawn as the volume
out of the top. When the preferences window opens with the music on (7F3D0h), the game asks the driver
for its volume and stores the answer in DS:232Eh. The music bar's arrows move the volume by 6, the sound
effects' by 7 with a top of 127.

The 159 came from the first test of the notch
([2026-11-28](2026-11-28-ravager-voice-volume.md)), which read the first byte as a slider of the effects
because it changed when the sequel's window was used. That log has a correction now.

## 2. DOSBox-X before the change (02:34 to 02:37)

The old Loader's start over the save's own roster (`01 00 64 3f 64 ...`) wrote `01 00 9f 4f 64 ...`:
music 159, effects 79, the top still 100. At the title menu a new game's bytes were the same (the patched
program has `9f 4f 64` at 4AC8Eh; read at 02:41).

**After the load** the memory held music 159, effects 79, top 159: the driver took 100 of the 159, so the
top became 159.

**With the music playing**, the preferences window opened (I, GAME MENU, the sliders):

| Step | Music | Top | The bar |
|---|---|---|---|
| the window opens | 100 | 159 | under two thirds, at full volume |
| down arrow | 94 | 159 | a little shorter |
| up arrow | 100 | 159 | as it opened |
| up arrow | 106 | 106 | full; the driver took 100 |
| up arrow | 106 | 106 | full |
| down arrow | 100 | 106 | a little under full |

**With the music switched on in the menu**: the save loaded again (F2; 159, 79, 159), F4 on the map
("MUSIC OFF"), the window opened (the music bar empty), then a click on the music note:

| Step | Music | Top | The bar |
|---|---|---|---|
| the note clicked | 159 | 159 | full |
| down arrow, presses 1 to 9 | 153, 147, 141, 135, 129, 123, 117, 111, 105 | the same as the music | full each time |
| press 10 | 99 | 105 | the first that lowers the music |
| presses 11 and 12 | 93, 87 | 105 | shorter |

That the top followed the number through the nine presses is the game's own sign that the driver took
less than each of them: the music stayed at 100. The report had "the first presses of the bar's down
arrow do nothing" for a plain load; in play that is the case of the music switched on in the menu, and
after a plain load the bar's length and its up arrow are what is wrong.

**A save keeps it**: after one more load, F1 and SAVE wrote the roster `01 00 9f 4f 9f ...` (music 159,
effects 79, top 159).

![Before and after in DOSBox-X, after a load](files/2026-12-14-music-volume-dbx-after-a-load.png)

*After a load with the music playing. Top row, before: the window as it opens (100 of 159), after one
press of the down arrow, after two of the up arrow (106 of 106). Bottom row, with the change: as it
opens (100 of 100), after the down arrow (94), after two of the up arrow (100).*

![Before and after in DOSBox-X, the music switched on in the menu](files/2026-12-14-music-volume-dbx-music-switched-on.png)

*The music switched off with F4, then on again in the window. Top row, before: the window with the music
off, the note clicked (159 of 159), one press of the down arrow (153 of 153, nothing lowered), ten
presses (99 of 105). Bottom row, with the change: the music off, the note clicked (100 of 100), one
press of the down arrow (94), two of the up arrow (100).*

## 3. DOSBox-X with the change (02:38 to 02:40)

The same game folder as part 2 left it, its roster the one the game had saved (159, 79, 159).

- The Loader's start wrote `01 00 64 4f 64 ...`: music 100, effects 79, top 100.
- After the load the memory held 100, 79, 100. The window opened with the music bar full. Down arrow: 94.
  Down: 88. Up: 94. Up: 100. Up: 100 (it stops at the top). Down: 94. Up: 100. The top stayed 100.
- F4 ("MUSIC OFF" in the dice log), the window, the note clicked: 100 of 100, the bar full. Down: 94.
  Down: 88. Up: 94. Up: 100.
- F1 and SAVE ("GAME SAVED"): the roster on disk was `01 00 64 4f 64 01 00 01 00 01 00`.
- At the title menu before a load, a new game's bytes were 100, 79, 100 (the patched program has
  `64 4f 64` at 4AC8Eh).

The effects' 79 is unchanged: it is the notch, measured on 2026-11-28 and not measured again here.

## 4. GOG's DOSBox over a roster saved under DOSBox-X (02:52 to 02:56)

The roster part 2 saved (159, 79, 159) put in place of the save's own, in DOSBox 0.74-3.

**Before** (the Loader at eb5cacb4): its start wrote `01 00 64 3f 9f ...`. It took the level back to the
game's 100 and 63 and left the top at 159. After the load: 100, 63, 159. The window opened with the bar
under two thirds. Down arrow: 94. Up: 100. Up: 106 with the top 106. Up: 106. Down: 100, the top 106.

**After** (the branch, `PT_ROSTER=FILE sh loadsave.sh pens-after-arena`): the start wrote
`01 00 64 3f 64 ...`, the game's own three numbers. After the load: 100, 63, 100. The window opened with
the bar full. Down arrow: 94. Up: 100. Up: 100. Down: 94. Up: 100. Nothing was saved, and the roster on
disk was the same afterwards.

![GOG's DOSBox over a roster saved under DOSBox-X](files/2026-12-14-music-volume-gog-dosbox.png)

*Top row, before: the window as it opens (100 of 159), after the down arrow, after two of the up arrow
(106 of 106). Bottom row, with the change: as it opens (100 of 100), after the down arrow (94), after
two of the up arrow (100).*

## 5. The notch whatever the music volume (03:04 to 03:08)

The Loader matched the two bytes as a pair, from the time the first was taken for the effects' slider: a
roster got the notch only with its music volume at 100, and lost it for GOG's DOSBox only with the music
at the notch's own number. A player who had moved the music bar kept the wrong effects' volume for the
engine. The branch matches the sound effect volume alone. 79 is the notch's and nobody else's: the game's
arrows move the effects by 7 from 63, 127 or 1 (7F678h) and none of those reaches it.

- **GOG's DOSBox** over a roster with music 94, effects 79, top 159 (what part 2's game would have saved
  after its first press of the down arrow): the start wrote `01 00 5e 3f 64 ...`, music 94, effects 63,
  top 100. After the load: 94, 63, 100. The window opened with the bar at 94 of 100. Up arrow: 100. Up:
  100. Down: 94.
- **DOSBox-X** over a roster with music 94, effects 63, top 100 (the music lowered once in GOG's DOSBox):
  the start wrote `01 00 5e 4f 64 ...`, music 94, effects 79, top 100. After the load: 94, 79, 100. Up
  arrow: 100. Down: 94. Down: 88. Up: 94. The roster on disk stayed 94, 79, 100.

Both rosters are part 2's saved one with those three bytes set by hand.

## 6. Wake of the Ravager's window (02:42 to 02:49)

DOSBox 0.74-3, `RAV_FULL_VOLUME=1 sh ravload.sh ravager-after-ambush`: the roster as the Loader's start
sets it, `01 00 ff 7f 64 01 01 01 01` (music byte 255 as GOG installs it, effects 127). In memory after
the load: music byte 255, effects 127, top 255 (DS:26B4h to 26B6h).

Its preferences window (Tab, then the sliders) has three bars. The line under them names the bar whose
arrow the pointer is on: MESSAGE DELAY, SOUND EFFECT VOLUME, GAME DIFFICULTY. The first bar, beside the
music note, is the message delay, not a music volume: its arrows moved the word at DS:26B7h (20, 28, 36,
28, 20, and 20 again at its least) and left the music byte and its top at 255. A click on the note
switched the music off (the first bar drawn empty) and on again. Switched on, the game drew the first
bar from the two music bytes, full at 255 of 255, with the delay still 28; the next press of an arrow
drew the delay again. That is the game's own leftover from Shattered Lands' window and, by its code, the
same with GOG's roster. So the sequel has no bar the music byte can spoil, and the Loader goes on
writing its music byte as the 255 GOG's roster has. Nothing was saved.

![Wake of the Ravager's preferences window](files/2026-12-14-music-volume-sequel-window.png)

*The sequel's window as it opens (the message delay at its least, 20), after two presses of the first
bar's up arrow (36, MESSAGE DELAY named below), the note clicked (music off), clicked again (music on:
the bar drawn from the music bytes), and the down arrow (the delay drawn again).*

## The tests

`tests/test_sfxvolume.py` has the cases the plays read: the roster as the old Loader wrote it and as the
game then saved it, the numbers the arrows left (153 and 105 with their tops, 106, a top of 159 over a
music volume of 100 or 94), the notch with a music volume the player set, both engines, and a second
start that changes nothing. Against the unchanged code six of its tests fail (23 failures with their
sub-cases); with the change all 14 pass.

## Not tried, and left open

- **The sound was not recorded.** That 159 plays as 100 rests on the driver's code and on the game's own
  read-back (the window read 100 from the driver after 159 was handed over).
- **Dark Sun Recompiled was not played.** It takes GOG's DOSBox's side (the game's 100 and 63), the same
  code as part 4.
- **A new game was not played into**: its bytes were read at the title menu.
- **A roster with a music volume of 255.** By the code, Shattered Lands' window stores what the driver
  answers when it opens with the music on, and the driver answers 255 when it has no volume to report.
  The Loader's start now writes such a roster as 100 too (a test covers it). It was not met in play, and
  if it can happen the game without the mod has the same dead arrow: an open lead, not a finding.
- **Whether 79 is the closest notch.** The audit's sum that 87 would sit nearer GOG's level in DOSBox-X
  is still a sum, not a measurement.

## The kit

- `volbytes.py [--sequel] [ROSTER.GFF ...]`: the three bytes from the running game, or from rosters.
- `loadsave.sh` and `start_dosboxx.sh`: `PT_ROSTER=FILE` puts a roster of the test's own in place of the
  save's before the Loader's start.
- The windows' places and the bytes are in [RESEARCH-PICTURES.md](../RESEARCH-PICTURES.md#sounds).
