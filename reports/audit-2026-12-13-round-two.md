# The audit's open leads, second round, 13 December 2026

The first round ([audit-2026-12-13.md](audit-2026-12-13.md)) ended with a list of open leads: things seen and not
fixed, or not proven. Daaki's word after it was "You can continue as needed", so nine workers took those leads, one
area each, each in a git worktree of its own, with the first round's rules: a bug fix comes with a test that failed
first, one commit a defect. One reviewer then read every change, looked the dice log's new byte patterns up in both
games' real programs, downloaded the two pinned tools again to check their checksums, and ran both repositories'
suites. Branch `claude/open-leads-round-two` in both repositories, made on the first round's branches and, once
Daaki had those merged (the mod's #790 and Recompiled's #193, 13 December), put onto `obsidian-edition` and `main`.
Daaki answered the first round's four questions the same evening; the answers and what was done with them are
[below](#daakis-answers-to-the-first-rounds-questions).

**Proof.** Nothing here was played by hand. The fixes are to the Loader's log lines, its reports and its copies of
the game's files, to the runtime's DOS, BIOS, CD and sound answers, and to the build scripts; each has a test that
failed before, and none changes a picture. Recompiled was built here with both games and the mod, and the games'
regression suite run on it (Tests, below). Three things could not be tried here and say so where they stand: the
sound clock on a real sound card, the Windows compile of the runtime (CI's), and a real convergence of the mod's
entry lists.

## Fixed

### The mod

1. **Wake of the Ravager: no red ring and no gold rings after the game was started again** (real bug). Quit to DOS
   and start the game again in the same DOSBox, or load in a way that restarts it: the Loader attaches the same dice
   log to a DSCLOG2 loaded anew, and it kept what it had last written to the old one (RINGS_ON, the red table,
   Alt's marks), so it wrote none of it to the new one. No ring under the enemy chosen with Tab, no gold rings with
   Alt, until the ring's choice was switched off and on. Attaching forgets them now. Shattered Lands makes its ring
   state anew at each attach and never had the fault. Found by the new switch tests (Dev, below).
2. **The sequel's dice log did not know five of the game's rolls** (real bugs, the sequel). The summoning spells'
   picks (Monster Summoning IV and V's 1d12, Conjure Elemental's and Conjure Greater Elemental's 1d4) read as
   nameless dice; Monster Summoning V's twelve faces pick from seven creatures, and the line says 7. Mirror Images'
   d100 against a spell was dropped, or read as a magic resistance roll against a spell never cast. The dice of
   Aid, Vampiric Touch and Life Drain read "Dice: 1d8 = ..." and their hit points were not put down to the spell.
   The creation screen's ability dice were written a second time, as "Dice: 4d4 = ...", beside the creation lines.
   A double spear's "-1 second head" never showed (the log looked for Shattered Lands' weapon type, 150, where the
   sequel's is 39), so a specialist's hit on the second foe read 1 more than was dealt. Each signature was found
   in the sequel's real program, once.
3. **Shattered Lands' Conjure Elemental's pick** read "Dice: 1d4 = [3] = 3", or "Fireball: 1d4 = ..." when a saving
   throw came next. It is the Summoning line now.
4. **The dice log after a load or a restart, both games.** A break check's first roll and the first of a hit die's
   two were kept when rolls were lost from the ring or the game was started again, so a later roll was shown with a
   first that was never its own. The round in view (the dice window's "Round 3. Now: ..." line and the combat
   panel's header) stayed that of the fight left behind after an earlier save was loaded. A double spear's "-1
   second head" waited for the next double spear hit, so after a turned swing that missed, the next hit read 1
   less than the game dealt. For fifteen seconds after a spell's roll, hit points changed with no roll of their own
   are put down to that spell; after a load they were put down to a spell of the game left behind ("regains 5 HP
   from Fireball").
5. **The sequel's break check read one byte of an item's power** where the game tests the word. Latent: no item of
   today's files has a power with a zero low byte.
6. **The readable layout coloured every "Dispel Magic ... dispelled" as bad news.** It goes by whose spell went
   now: bad news when a spell of the party's went, good news when a foe's did (from the log's own earlier "gives"
   line; with none, by who had the effect).
7. **A freeze report said Dark Sun Recompiled's `dsun.log` was "(not found)" while its zip carried that log**: for
   a Recompiled game the Loader had not started itself, and for a log with no line the text keeps. The text and
   the zip now ask the same function for the program, and the text says why nothing is shown.
8. **A freeze report takes the player's own home folder out by its name.** The rules that find where a name ends
   go by the text alone, and Codex's second review of #790 left one shape no rule can settle: `'C:/Users/D'
   Angelo'`, a path in apostrophes that ends at such a name. The machine that writes the report knows its own home
   folder, so that name is taken out first, whole, wherever a path names it; a home that is not under `Users` or
   `/home` was not touched at all before. Another's folder is still left to the rules.
9. **The cooked vulture's switch was read two ways** (Shattered Lands). With `"vulture": null` or `0` typed into
   `settings.json`, the game's copy had Dinos's question but the dice log of a game played with no Loader window
   took the switch for off: the party got the XP and not the full rest. One reading now, and a test that opens the
   Options tab on a file with every switch null, 0, false or missing and compares each box with every other reader:
   no other key is read two ways.
10. **A start of Shattered Lands that failed still changed the roster's sound effect volume** in the player's
    `CHARSAVE.GFF`. It is the last step now, as the sequel's already was.
11. **Three of the sequel's parts go in whole or stay out whole** with a game file that is not the GOG release's
    (another mod, a translation, a damaged file); with GOG's files nothing changes. The small talk window was made
    though the scripts' faces could not be made small: every talk would have drawn a 72 by 72 face over the text.
    The pick pointer's picture could be missing while the program still asked for it. A Spellarcher's arrows
    buttons could have been shown with no icon. Worked out from the code and the repository's notes, not seen.
12. **A patch table entry longer or shorter than what it replaces** moved every byte of the program after it and
    stopped the start under another patch's name, as if the player's file were wrong, or wrote a program one byte
    out. It is refused by its own name, in both games' tables and the sequel's spell and script fixes. Every real
    entry is the right length.

**Changed: Shattered Lands on Dark Sun Recompiled no longer gets DOSBox-X's louder sound effect level.** This is
the first round's "Left for Daaki" item 1, held back then because nobody had measured Recompiled's loudness. It
has been measured now (next section): the notch changes no sound on Recompiled, so there is nothing to hear and
nothing to lose. What it did change was the program's copy, which a Recompiled mod build is made from, with
whether a DOSBox-X was found on the machine.

**Cleanup, no behaviour meant to change.** The lights' readers (`worldlights`, `npclights`) take a game's map
thing layout (the table's place, a record's length, each offset) from one place, tied by a test to the names the
rest of the Loader uses. The sequel's off paths for two switches gone from the Options tab (`spells_manual`,
`effects_kept`) are removed: nothing could reach them.

**Docs.** The Loader page, the Options tab's note and the features page said the New spells box takes effect at
once; in Wake of the Ravager the new spells count from its next start. The dice log page's Summoning row. A guard
test ties the page's quote of the tab's note to the tab's own string.

**New tests.** 29 tests for six of the Options tab's switches on the sequel's path (the chance to hit, the chance
under the pointer, the red ring, the Look box, names over figures, Alt's rings and names), which the feature
review had found read there with no test; 5 for Steady pace off; 3 for the dice tab's Readable layout and the
tab's open sections. All nine switches are honoured in normal play; item 1 above is what the tests found.

### Recompiled

1. **INT 21h, the file calls** (`runtime/dos.c`; neither game is known to meet any of these). A path with `..`
   reached the host's folders above the game's: DOS takes `.` and `..` out of a path first, and above a drive's
   root answers "path not found". Find-first with a drive and no backslash (`D:*.*`) searched the game's folder. One
   search was kept for the whole program, so two searches under way took each other's files: a search is its
   DTA's now, as in DOS, and names are matched in 8.3 form. A read into video memory and a write from it went to
   the memory array under the VGA's planes. A file from outside DOS's calendar got a date made of the bits that
   did not fit, and a `localtime()` with no answer was dereferenced. Delete removed an empty folder on Linux.
2. **INT 21h, the memory calls.** Allocate, resize and free walked the chain of memory control blocks without
   checking it: a size of FFFFh or a ring never returned, and a size leading into a block's middle handed out
   memory inside a live block. A broken chain is DOS's error 7 now, with one log line. This check runs on every
   allocation in both games.
3. **The XMS driver's move** took a length near 4 GB at a video memory address for a move inside video memory (the
   sum came round), ran about ten seconds and reported success.
4. **The mouse driver's limits** (INT 33h functions 07h and 08h) were kept as given: with the maximum first the
   pointer was mirrored, and with the minimum one above the maximum function 04h divided by zero and the program
   died. Both games give them the right way round.
5. **A cut-short CD track never ended** (Wake of the Ravager). A `TrackNN.ogg` that holds less sound than its last
   page says left the drive "playing" for good, and the game, which waits for the drive, got no more music. The
   track ends where its sound ends. All 40 real tracks end within one CD frame of the table, before and after.
6. **A failed unpacking of the CD image started the game without its CD**: no music, the CD's speech and scenes
   missing, and no word of why. The start stops with a window, "The CD couldn't be unpacked", that says which of
   the two it was (the image damaged, or the folder not writable or full); the next start unpacks again. A disk
   found full only as a file is closed went unnoticed.
7. **The music's clock** could pass the PC's clock, and notes were then placed only at buffer starts, every 20 ms:
   from the program's start with a sound device that takes two buffers at a time. It is held at the PC's clock at
   each buffer's end. The clock also lost 48 millionths of the time (the part of a buffer's length under a
   microsecond): the FM music fell 60 ms behind every 21 minutes, then skipped ahead. Proved with a stand-in for
   the sound device and counted in the real program on SDL's dummy device; **not heard on a real sound card**.
8. **The Sound Blaster's DSP** ran the data byte of four commands (E0h, E2h, 38h, 24h) as a command of its own.
   Neither game's driver sends them.
9. **farrealloc of an upper-memory block that must grow** answered no memory whenever upper memory itself had no
   free piece of the new size, though the game's own heap had room (always for sizes above 65,516 bytes, and
   always inside a wide pass). That one case is left to the game's own farrealloc now. Latent: in both games,
   plain and with the mod, farrealloc has one call site, in a routine nothing calls. The first round's note that
   the fix "needs the lifted farmalloc entry in GameDesc" was wrong: it needs no change there.
10. **The build scripts went on after failed steps** (the first round fixed `build_all.sh`; the sweep found the
    same in the rest). `build_mod.sh`, `converge.sh`, `converge_mod.sh` and `rebuild.sh` piped each step into
    `head`, `tail`, `cut` or `grep` and read no exit status: a failed lifter or compile ended in "built" or
    "CONVERGE_DONE" with the program of the build before. One shared helper, `tools/step.sh`. `converge_mod.sh`
    also called a round clean when the program could not start at all. `stage_release_builder.sh` staged a release's
    builder with no tools and no entry lists when `git ls-files` failed. `build_all.sh`, given a mod folder that is
    not the mod's, built without the mod and said nothing.
11. **The player's builder took whichever file the folder listed first** when a name was there twice in different
    case (`DSUN.EXE` and `dsun.exe`, on Linux): the name as the game ships it wins now, and two translations or two
    `RESOURCE.GFF` stop the build, since the running program opens whichever its folder lists first.
12. **Two checks of the regression suite could not fail.** `changes` (a file the program must have rewritten)
    passed when its pattern matched no file; `writes` (a file the game must have written) was met by a save left
    over from before the run.
13. **Downloads with no checksum.** CI's Windows jobs ran innoextract's zip, as downloaded, on the owner's
    installers, and `setup_mingw_sdl.sh` copied whatever it downloaded into the compiler's folder (its SDL2.dll goes
    into the release). Both are checked against a SHA-256 now, and a lint test demands a check after every
    download. Both checksums were computed from two separate downloads; innoextract's also matches a second public
    source. `bench_title.sh` threw away the exit status of the run it timed.

Recompiled's own change notes are in its `CHANGELOG.md`.

## The sound effect level on Dark Sun Recompiled

The first round left one question for a listen: Shattered Lands on Recompiled gets DOSBox-X's louder sound effect
level whenever a DOSBox-X is found, and nobody had measured what that does there. A worker measured it, with
headless recordings of the same seconds of play, the game's own level (100/63) against the notch (159/79):

- **The notch changes no sound on Recompiled.** Four pairs of runs (a fight with music, a fight with the music
  silent, music with the arena's crowd, a loaded game): the effects' peaks 0.00 dB apart, every window's RMS within
  0.05 dB, no clipped sample.
- **Why:** Recompiled stores the Sound Blaster Pro's mixer registers and never applies them (`runtime/opl.c`), and
  turns every 8-bit sample into sound at one fixed gain (`runtime/sb.c`). The game's volume reaches the sound
  driver, the driver writes the mixer, and nothing uses it.
- So the change above (the notch for DOSBox-X alone) cannot be heard. It is made for what it does do: the pages
  are true again, and a Recompiled mod build no longer depends on whether a DOSBox-X is on the machine.

Three more things came out of it: the game menu's SOUND EFFECT VOLUME does nothing on Recompiled; Recompiled's
effects are louder than GOG's DOSBox plays them at the game's own level (worked out from both programs' code,
not measured side by side: about 9 dB for ordinary effects, more for the arena's crowd loop); and the notch's first
number, 159, is the game's music volume. The first two are what Daaki's answer settles (below); the third is still
left for Daaki.

## Daaki's answers to the first round's questions

The first round left four questions. Daaki's answer, 13 December, 19:43 UTC: "have recompiled match the dosbox
levels. Go ahead with your recommendations for the others".

1. **Recompiled's sound levels are to match DOSBox's, in both games.** Not in this branch: it is a change to
   Recompiled's Sound Blaster (the mixer made to work, by the volume rule of the DOSBox GOG sells both games in),
   with a comparison of levels against a real DOSBox, in pull requests of its own. The change made here, the notch
   for DOSBox-X alone, is the mod's half of it: with the mixer working, the game's own volume is as loud on
   Recompiled as in GOG's DOSBox, which is the level the notch brings DOSBox-X to, so a Recompiled start must not
   get the notch on top.
2. **RAVAGER.md's "Nothing is missing now"** is matched to its table: the last section says that no part of the mod
   waits to be brought to the sequel, and names what the rows that say "partly", "most" and "no" are (Shattered
   Lands' own story and fixes, the new items that come only with a party taken across, the spells on the ground
   that keep the sequel's pictures).
3. **The attacks of opportunity count** stays under *The chance to hit under the pointer* (no new switch): the
   switch's label says so on the Options tab, and so do the Loader page's table, the guide and the features page.
   A new test holds the label, the table, the guide and the dice log's shared switch together.
4. **Guard stays as it is**: an enemy that begins its move already beside a guarding member is struck before its
   first step, as in the original game. The guide and DEVELOPMENT-RULES.md now say so; no code changed.

## Left for Daaki (nothing changed)

1. **The DOSBox-X notch's 159 is the music volume.** The game limits it to 100 when it applies it, so nothing is
   louder, but after a loaded game the music bar's top becomes 159 (measured), and by the menu's code the first
   presses of the bar's down arrow then do nothing. Not tried in play. The cure would be (100, 79), with rosters
   that already hold 159 put right. It is the same in DOSBox-X, where the notch is meant to be.
   **Done on 14 December** (Daaki: "Do 1 and 2, not 3"; branch `claude/dosbox-x-music-volume`): played in
   DOSBox-X, and it is real, though not quite as written above. After a plain load the bar stands under two
   thirds at full volume and its up arrow pushes the number to 106 with nothing louder; the presses of the down
   arrow that do nothing, nine of them, come when the music is switched on in the menu. A save kept the 159 in
   the roster, for GOG's DOSBox afterwards too. The level is (100, 79) now, and a start puts such a roster right.
   Wake of the Ravager has no music volume bar and is unchanged. Still a sum and not a measurement: whether 87
   would sit nearer GOG's level in DOSBox-X than 79. Log: `playtest/logs/2026-12-14-music-volume-notch.md`.
2. **Wake of the Ravager: the New spells box ticked in play, in a game started with it unticked.** The helper's
   rule follows the box at once, but the copy of the game's files has no record, icon or text for the new spells
   until the next start. The game's spell record reader answers a null pointer for a missing record and its
   callers do not check, so a listed new spell's name and numbers would be read from the interrupt table. Expected
   from the disassembly, not seen. To try it: untick New spells, start the sequel, load a party with an air cleric
   of level 11 or more (or a wizard who knows a new spell), tick the box, open the USE spell list. A guard is
   possible (never set the rule over a copy without the spells) and needs that play to prove it.
   **Done on 14 December** (Daaki: "Do 1 and 2, not 3"; branch `claude/new-spells-next-start`): played, and it is
   real (slots with no picture, a name read from the interrupt table, UNKNOWN for a description; nothing was cast
   and nothing crashed). The sequel's dice log now sets the rule only over a copy that holds the new spells'
   records, so the box ticked in play counts from the next start. Shattered Lands has no such hole. Log:
   `playtest/logs/2026-12-14-new-spells-mid-game.md`.
3. **Parts the sequel's helper asks for whatever the copy holds**, with a game file that is not GOG's: the kit
   pages, the weapon window, the new spells' records and the pick button's icon cannot be left out by leaving
   program patches out (item 11's way), because the helper's own paths lead to them. Expected result: the game's
   fatal "Failed to open window" at the creation screen. Shattered Lands has the same gap for its two windows. The
   choices: mask the rules at run time (which also switches off kits already on a saved party), refuse the start
   with a message, or change the helpers.
   **Left alone, by Daaki's decision of 14 December**: players with Steam's files or their own original discs
   must be able to play the mod, so no start is refused over game files that are not GOG's. Of the three
   choices, refusing the start is out; nothing was changed here.

## Open leads (seen, not fixed)

The mod:

- Item saves against acid are told twice in both games (the helper's line, and the d20's own "Dice: 1d20" line).
- The sequel has a second saving-throw routine with no twin in Shattered Lands (file 8DF0Eh); its d20 is not
  named. Very likely the unexplained "Dice: 1d20 = [1] = 1" of two playtest logs of 2026-11-21.
- Eighteen dice calls of the sequel's own code print as nameless dice. Not identified.
- An item's power is still read as one byte in `sprites.py` and `champions.py` (item 5's latent case).
- After a reattach the sequel's dust and light state and the combat panel's "on" are kept the same way item 1's
  rings were. Not shown to matter in play.
- A hand-edited `null` or `0` is read as off for eight switches and as on for the rest, though each switch's own
  readers agree.
- With New spells unticked, the sequel's copy keeps two Sunstroke program patches while Sunstroke's record is the
  game's own. Not checked whether that pairing is meant.
- Shattered Lands with the whole resource copy missing: only the lantern's patches are left out; the purse, the
  pick pointer and the new spells are still asked for.
- `dos/dsclog2.asm` has a comment about an option that is gone (a helper file: left for the next helper change).

Recompiled:

- Python's embeddable zip for the Windows release is downloaded with no checksum (`setup_builder_tools.sh`):
  www.python.org cannot be reached from the machine this ran on, so no checksum was guessed. The lint test lists it
  as the one unchecked download.
- INT 21h AH=67h (set handle count) is unhandled; several DOS error codes differ from DOS's (find-first in a
  missing folder answers 18, not 3); AH=43h ignores AL.
- The mouse driver's function 00h does not restore the default limits, and function 09h, which each game calls
  once, is logged as unhandled.
- With no sound device, every stall of the host loop over about 140 ms loses most of the stall from the sound
  cards' clock. `--wav` with a sound device open writes only a header.
- One `TrackNN.ogg` that cannot be opened drops it and every later track from the CD's table of contents.
- Inside a wide pass, a block of the game's own heap that must grow where only upper memory has room gets "no
  memory", where the real game would get an upper block.

## Tests

- **The mod**: the whole suite with both games' files, `python3.12` under `xvfb-run`, `-n 3`: 4,248 passed, 128
  skipped, 887,496 subtests (3 min 16 s), on the branch as it is put onto `obsidian-edition` with Daaki's answers in.
  The start-up tests on the real game files: 5 passed. The first run of the combined branch had 4 failures, a clash
  between two workers' changes (the switch tests gave the fight its round before the Loader's first pass, which now
  forgets the round in view); the test's fixture was put right, and the three restart tests still fail without the
  ring fix they were written for.
- **Recompiled**: a full build of both games with the mod passed, and on it the games' regression suite
  (`tests/run.py -j 4`, 16 cases, both games, plain and with the mod): 16 passed (391 s). `tests/dos_units.sh`,
  `wide_units.sh`, `cd_units.sh` and the new `sound_units.sh` passed; the Python unit tests: 105 passed;
  `tools/bench_title.sh` once: exit 0.
- **Not run here**: the Windows compile of the runtime (CI's release job); a real convergence of the mod's entry
  lists through the changed `converge_mod.sh` (its new rule has unit tests only); the sound clock on a real sound card.
