# Development: internals

*Part of the [development notes](DEVELOPMENT.md). How the dice log works and labels the game's
rolls; DSCLOG's header; its room and the game's memory; the crash, freeze and item-watch reports;
the engine (GOG's DOSBox or DOSBox-X: its start, its configuration and its memory file); reading
and writing the game's memory through the item gate; and what's known of the save, the game's
records and the Loader's game flags. The words used here are in [the
glossary](DEVELOPMENT.md#glossary).*

## Contents

- [How the dice log works](#how-the-dice-log-works)
  - [Labelling rolls](#labelling-rolls)
  - [The dice log's pass: named steps](#the-dice-logs-pass-named-steps)
- [DSCLOG's header](#dsclogs-header)
- [Room and memory](#room-and-memory)
  - [Where DOSBox's memory is](#where-dosboxs-memory-is)
  - [The limits](#the-limits)
  - [DSCLOG's segment](#dsclogs-segment)
  - [The far block](#the-far-block)
  - [The helpers' shared routines](#the-helpers-shared-routines)
  - [DSCLOG2's segment, tail and install](#dsclog2s-segment-tail-and-install)
  - [Upper memory moved down](#upper-memory-moved-down)
  - [EMS off](#ems-off)
  - [The game's overlay buffer](#the-games-overlay-buffer)
  - [The game's blocks kept for good](#the-games-blocks-kept-for-good)
  - [The leader after RESTART](#the-leader-after-restart)
  - [Low memory in play](#low-memory-in-play)
- [Crash, freeze and item-watch reports](#crash-freeze-and-item-watch-reports)
  - [The crash report](#the-crash-report)
  - [The freeze report](#the-freeze-report)
  - [The item watch](#the-item-watch)
- [The engine: GOG's DOSBox or DOSBox-X](#the-engine-gogs-dosbox-or-dosbox-x)
  - [Dark Sun Recompiled's settings](#dark-sun-recompileds-settings)
  - [Both games needed](#both-games-needed)
- [Whose a save is, and who may change it](#whose-a-save-is-and-who-may-change-it)
  - [What a lock promises](#what-a-lock-promises)
  - [An area test, step by step](#an-area-test-step-by-step)
  - [Every place that writes a save](#every-place-that-writes-a-save)
- [Reading and writing memory](#reading-and-writing-memory)
  - [The item gate](#the-item-gate)
  - [Mapping memory](#mapping-memory)
  - [Command-line mapping tools](#command-line-mapping-tools)
  - [Practising without the game](#practising-without-the-game)
- [What's known of the save and records](#whats-known-of-the-save-and-records)
  - [The Loader's game flags](#the-loaders-game-flags)
- [The game's bugs left alone](#the-games-bugs-left-alone)

## How the dice log works

Every roll in the game goes through one function, Borland C++'s `rand()`.

1. When you start the game with the dice log, the Loader writes
   `dos\DSUNLOG.EXE`: a copy of the game's `DSUN.EXE` with some six hundred
   small changes, listed in `PATCHES` in `dsloader/gamepatch.py`. Most replace a few
   bytes of the game's code with an `INT` (60h to 65h, and 80h to FFh) that DSCLOG answers. The
   numbers ran out once, so later sites share one, with a site number after the `INT`, as in
   [Scores and hit points as rolled](DEVELOPMENT-RULES.md#scores-and-hit-points-as-rolled). E9h and
   ECh have been free since the seventh memory pass, and no patch uses 93h to 96h or F7h. What the
   INTs are for: `rand()`, the saving throw, AC, the dialogue window and
   message boxes for the dice log; the inventory, View Character, USE and
   Effects screens and the Look box for what the Loader adds to them; and the
   places each rule change, new item and screen addition needs. The sections
   under [How each part works](DEVELOPMENT.md#how-each-part-works) name the patches each part
   uses. One, at the start of a monster's turn, is in overlay code the game
   moves or unloads to load the dialogue window's, so DSCLOG puts its way
   back in a stack frame the game's overlay manager fixes up (a stale address
   used to restart a fight, or stop the game with "Stack overflow!").

   A few patches change the game outright:
   - 29 saved characters rather than 19, DELETE deleting the one chosen and a
     New character counting as Okay ([more characters](FEATURES.md#more-characters));
   - Enter loading only a save that is there ([more saves](FEATURES.md#more-saves));
   - a script buffer of 11,776 bytes rather than 10,000 (for [Dinos and the
     Trustee](PEOPLE.md#what-dinos-and-the-trustee-say-about-them));
   - data files looked for in the current folder rather than next to the program.

   DSCLOG also hooks:
   - DOS's `INT 21h`, to open the Loader's copies of `SEGOBJEX.GFF`,
     `RESOURCE.GFF`, `GPLDATA.GFF` and the regions' files (its table `copies`: each name once, `RGN??.GFF` for them all, and a file with no copy is the game's; the copy's `D:\` path made in `COPY_PATH` as the file is opened) (for the [new
     items](FEATURES.md#new-items), [Celgor](FEATURES.md#celgor),
     [Semyon](FEATURES.md#semyon) and [no manual
     check](FEATURES.md#no-manual-check)), and to keep what the game last wrote
     to the screen for a crash report ([the crash report](#the-crash-report));
   - the mouse driver's `INT 33h` (for [scrolling the
     map](FEATURES.md#scrolling-the-map));
   - the keyboard's `INT 16h` (for Tab and Enter).

   DOSBox runs it from the game folder, so it uses your saves as usual.
2. `dos\DSCLOG.EXE` (source in `dos\dsclog.asm`) is a tiny DOS program loaded
   into upper memory before the game, so the game loses no memory. It answers
   those interrupts. Its `rand()` returns exactly the numbers the original
   would and also records each call, what code called it, and that code's
   arguments (dice count and sides, THAC0, AC...) in a ring buffer. Others
   record the final saving throw total, the AC the game uses, and the text
   of dialogues and messages (in a second buffer); the rest draw the in-game
   additions and make the new items and the rule changes count.
3. The Loader finds the buffer in DOSBox's memory and reads it every 20 ms
   from the command line (`dicelog`, `play`) and every 50 ms in its window.
   It works out what each roll was for from the code that asked for it, and
   reads the rest (names, weapons, spells, effects) from the game's own data.
   Some rolls come faster than that: the creation screen's die rolls a whole
   character several times while it tumbles, so DSCLOG keeps each
   ability's last four 4d4 itself (`RL_TRIES`, the header's +282, counted at
   +280), and the dice log checks each ability against the one the screen
   shows.
4. To keep bursts of unimportant randomness from crowding out the rolls that
   matter, DSCLOG only records calls from code it knows how to label,
   unless **Show unlabelled rolls** is ticked.
5. Each pass is a list of steps ([named steps](#the-dice-logs-pass-named-steps)), each on its own (`DiceLog._step`): one that
   fails doesn't stop those after it. The game busy with its item lists
   (`ItemsBusy`) waits for a later pass; DOSBox gone (`ProcessError`) is
   passed on; anything else is said once, keyed by its kind and where it was
   raised (`dicelog.error_key`, not its text, which may carry an address), in
   the dice log, the window and `play` mode alike. A write the Loader stops is
   told in the log once ([Reading and writing memory](#reading-and-writing-memory)).
   What the Loader saves as it goes (picked
   pockets, learned speakers' names) is kept for the next pass if
   settings.json can't be written (`DiceLog.save_learned`).
   For timed effects, `effect_changes` also compares absolute expiration times
   from the event queue. If the owner, caster, spell and handle stay the same,
   a different deadline produces a replacement line. The log keeps the last
   known deadline while the effect is active and the timer is absent.
   When a `dicelog` connection ends, the command waits for the stats worker
   before closing the process handle. A game restart inside the same DOSBox
   reuses the connection and worker. What the Loader last wrote to the old
   helper is forgotten at the new attach (#815): the combat log panel's
   `PANEL_ON` and its last L (`Panel.reattached`), and the sequel's dust table
   and `DUST_ON`, so the new helper gets them again.

Because the replacement produces identical numbers, the game plays exactly as
it would without it, apart from what you choose on the Options tab (picking
pockets, the [rule changes](FEATURES.md#rule-changes)), the Loader's other
additions ([the features page](FEATURES.md) lists them) and [the game's bugs
fixed](GAME-BUGS.md).

Limitations:
- Only the GOG release (`DSUN.EXE` of 611,408 bytes) is supported. With
  another version the Loader starts the game without the dice log and says
  why.
- Outside combat, the thief skill, trap and ability checks, the character
  creation rolls and searching junk, hay and wardrobes are labelled; other
  rolls there (for example treasure or random encounters) show up only with
  **Show unlabelled rolls**, as raw numbers.
- A save-file load from the main menu is recognised, so the spells already
  active in it aren't reported as new. A save of the same party loaded in the
  middle of play is seen only when its clock is earlier than the game's was; a
  later one's effects may be listed as if just cast.
- Dialogue speakers are named from the portrait, as the game doesn't keep a name
  with the dialogue: a face only one person speaks with has that name unless
  the player gives another,
  and on a shared face the line's own words tell who it is, or it shows a role or "A / B" (the
  order: [Who each portrait is](DEVELOPMENT-SCREENS.md#dialogue-and-speakers-names); for
  players, [the Journal tab](LOADER.md#the-journal-tab)). A learned
  name is only for a face of ours that two people share: it is the creature the conversation was started on, so
  a scene in which that face speaks for someone else would get that someone's name.
- Weapon breaking is read from the game's code, and the check's rolls are
  logged; the game's own "is broken !" message is logged either way (a break
  itself is [unverified](DEVELOPMENT.md#unverified)).

### Labelling rolls

The log labels a roll by the code that asked for it. Outside fights, the scripts' random command is one routine for every script, so DSCLOG records where the running script is, and the Loader tells the rolls apart by that place.

Elsewhere the Loader knows a roll by the bytes of the code after its dice call (`parent_code`, the `*_RETURN`
constants of `dicelog.py`). Some are left to a line of the helper's own: an item's save against acid
(`ITEM_ROLL_RETURNS`, both games) is told once, by the helper's item save that stands right after the
call. Wake of the Ravager's second saving-throw routine (8DF0Eh, `SAVE2_ROLL_RETURN`) and five rolls
of its spell switch (Power Word Stun's rounds, Heal's and Harm's 1d4, Reincarnation's race and sex)
have lines of their own (#816). A roll nothing names is told as nameless dice ("Dice: 1d20 = [7] = 7").

#### Searching junk, hay and wardrobes

([In How the game
works](HOW-THE-GAME-WORKS.md#searching-junk-hay-and-wardrobes).)

How: the scripts' random command has a routine of its own in the game; the
patched game has DSCLOG look in there (`INT D3h`), which records the roll, its
range, where the running script is (which tells the three searches and their
damage rolls apart) and the three counts (`dsloader/searches.py`): a haystack search in the slave pens logs
`0-10 = 7, an old, soiled loincloth (the party's 2nd find of 6 in this haystack)`, as
the game's message says. Verified in play (before the playtest logs).

**A count for each place** (`dsloader/pilesearches.py`, always; Daaki's choices, 2027-01-01). The game's script 8 counts each kind
in one global number (21 junk, 22 hay, 23 wardrobes), and script 57 the sewer temple's eight holes and grates in number 47. In the
Loader's copy the count is kept in field 86 of the thing used (the item record's byte +0Eh), which a save keeps with it. At each
search's start a jump to code after the script's end loads the number from the field, and at the count another stores it back. So the
game's tests, and the log's reading of the numbers, stay as they are, and the rolls keep the positions that tell them apart.
**The field doesn't start at 0**: it is 2 or 4 in the files' haystacks, 3 in the junk and 1 in the wardrobes, so a count is kept with 16
added, and under 16 means not searched yet. Two haystacks share an object number, so the object can't tell them apart; the
field does. Verified: [log](../playtest/logs/2026-12-31-shared-searches.md). Tests: `test_pilesearches`.

Gedron's safe (GPL 71) rolls 0 to 99 at 6162. The record gives position 6165.
The script adds one and opens the safe on 5 or less, with another 5 for each of
STR 18, 20, 22 and 24 reached. The log reads the acting character as for the
[Bowyer's target](#the-bowyers-archery-target). In Wake of the Ravager, GPL 87
names whoever pulls or hacks at the safe. Both attempts always fail. The log
uses that narration because the script rolls no dice.

#### The Bowyer's archery target

([In How the game works](HOW-THE-GAME-WORKS.md#the-bowyers-archery-target).)

Shooting at the target in Teaquetzl runs script 178, whose rules are [in How the game
works](HOW-THE-GAME-WORKS.md#the-bowyers-archery-target). With a bow in hand, the script counts
objects 1017, 1039 and 30007 (the bow, the Bow +2 and Phrain's Bow) into variables 1 to 3, added
up at 40Dh (the Loader's copy counts Dunesong too: [New items](DEVELOPMENT-CONTENT.md#new-items)).
Its distance command (80h) gives the archer's distance from the target (object 1314) in squares,
as the game's distance routine (DSUN.EXE DD8Ch) counts them: the least n, from its estimate, with
n * n + n at least dx * dx + dy * dy (map squares, the map things' 16ths of a square at DS:669Dh
shifted by 4). The centre's reward needs the Bowyer (object 283) within 25, and is given once
(flag 642). `dsloader/bowyer.py` writes the shot's line from the random command
`PROBE_SCRIPT_RAND` records (position 57Fh, script 178's alone), the archer the one whose turn it
is, the distances worked out the same way from where they stand.

#### Ability checks in the scripts' conditions

([In the dice log's page](DICE-LOG.md#checks-thief-skills-and-searches).)

Some scripts test an ability without the ability check command: a condition
compares the random command with a field of the character acting (fields 23 to
28, STR to CHA), as Chahl's `random(19) <= CHA` when asked about his scars
(script 181), the chains a strong character breaks (76) or a secret door an
intelligent one spots (69, `INT - 10`). `dsloader/scriptchecks.py` finds every
such condition in the Loader's copy of GPLDATA.GFF (17 of them; 14 in the game's own) by the position
DSCLOG records past its random command (as the searches are told apart; a
position two scripts share is left out), and the dice log evaluates the
condition with the roll and the score of whoever's turn it is (outside a fight
the leader, the character acting): `Daaki CHA check: 0-19 = 15, always made
(CHA 20) -> success`. Which way the condition goes is the one the ability
favours (the score 25 with the lowest roll). Verified in play with Chahl (before the playtest
logs).

The [thief skill checks and trap triggers](HOW-THE-GAME-WORKS.md#where-the-game-rolls-thief-skills)
(13 skill checks, 50 trap triggers in 16 scripts) are all there are: every
script in the game's GPLDATA.GFF decodes with `dsloader/gpl.py`, and
`gpl.checks` finds them in every one (`python -m dsloader checks` lists them,
with the 3 ability checks the ability check command makes).

### The dice log's pass: named steps

After the rolls, each pass runs `DiceLog.PASS`, a list of named steps, each on its own (`_step`). A
step (`dicelog.PassStep`) holds its name, what it runs, its phase, whether its lines are said and
whether a half-made record is kept quiet. `EACH` steps run every pass; the rest run every
`EFFECT_INTERVAL`. First come `EFFECTS` ones, then the loading check (`CHECK`, `_pass_loading`), then
`AFTER_CHECK` ones always and `LOADED` ones only with no game loading. Wake of the Ravager's
`RavDiceLog.PASS` is its own list in its own order. It is made of its own steps and Shattered Lands'
steps taken by name (`dicelog.pass_step`, a field changed where it differs). `ravlog.PASS_LEFT_OUT`
names each of Shattered Lands' steps it doesn't take, with why. `test_ravlog.PassStepTests` fails on a
step in neither list, so a step added to Shattered Lands' pass is taken by the sequel or left out on
purpose. (The code audit's S2, 2026-11-27, found a hand-kept copy of the pass had lost the sequel's
flush.)

## DSCLOG's header

The fields the Loader and DSCLOG share are DSCLOG's header, from `hdr:` in
`dos/dsclog.asm`: the signature (`HDR_SIG`, `DSCLOGvf`), then one field a line, each commented
with its offset (`+1830`, `+1867` ...) and what it holds. That source is the layout's one home.
The Loader finds the header by its signature in DOSBox's memory (16-aligned) and names each field
it uses `TSR_*`, in the module that uses it (`dicelog.py`, `kits.py`, `ghost.py`, `freeze.py`,
`cahulaks.py` ...). New fields go at the end, so the offsets of the rest never move (the latest is
the own spells' table `CASTS_OFF` +1904, a word; the next is +1906). A change that both sides must make together
takes the signature up (`DSCLOGvf` came with the small figures): never reuse a signature an
older branch had, or a Loader built there would talk to a helper whose fields differ. `test_header_offsets`
builds DSCLOG with a symbol map and checks every field is at the offset its comment gives, every
`TSR_*` constant of the Loader's is a field's offset, and the constants of the fields from +1860
on each the field of its own name (`FIELDS_BY_NAME`: two branches' fields at the same offsets
would pass the first two).

## Room and memory

DSCLOG has to load into upper memory, or the game loses about 61 KB of conventional
memory (570 KB free rather than 632 KB, measured with a larger build of DSCLOG). It keeps its code and data in one
64 KB segment, all reached through CS, and its big buffers apart, in its far
block. With the map open the game needs 60,000 bytes in one piece each time it
opens the view ("Out of memory in OEOpenGraph" when it can't), so every block
DSCLOG takes out of the game's 640 KB counts.

### Where DOSBox's memory is

DOSBox 0.74, GOG's; its source comes with the game,
`DOSBOX/dosbox-0.74-2.1.tar.gz`. This table and [the limits](#the-limits) are
the one place for the sizes; the sections after them name the symbols only.

| Memory | Size | What uses it |
|---|---|---|
| Conventional (0-9FFFh) | 640 KB | DOS and the shell 8 KB; the game the rest: 97 KB free with the map open (the unmodded game's 57 KB) |
| C000h-C7FFh | 32 KB | the video BIOS (ROM) |
| C800h-C9FFh | 8 KB | DOSBox's own tables (`DOS_PRIVATE_SEGMENT`, handed out from C800h up: to C8C0h with the game running) |
| CA00h-EFFFh | 152 KB | upper memory, with `UMBPLUS.COM` (else D000h-EFFFh, 128 KB): DSCLOG 93.5 KB (95,744 bytes with its PSP and its tail, (10h + `KEPT_PARAS` 1750h) paragraphs, the committed build's), the game's overlay buffer 32.2 KB, the game's music buffer 11.7 KB, the see-through figures' tables 13.8 KB, and the rest free. Measured with `playtest/memaudit.py` in the slave pens with the map open (`pens-after-arena`, the build of that day, its DSCLOG 70,528 bytes): 25,712 bytes free in one piece, between the overlay buffer and the see-through tables, 144 bytes below DSCLOG (above DOSBox's tables) and nothing between DSCLOG and the overlay buffer ([log](../playtest/logs/2026-11-19-merge-2.19-update.md)); `UMB_KEPT`'s spare, below, is today's figure |
| F000h-FFFFh | 64 KB | the BIOS (ROM) |
| 1 MB-1 MB+64 KB | 64 KB | the HMA (A20 on): DSCLOG's [far block](#the-far-block), 65,484 bytes, 36 free |
| above | 31 MB (`memsize=32`) | XMS: the game's memory layer (VMEM) |

**Under DOSBox-X** ([the default engine](#the-engine-gogs-dosbox-or-dosbox-x);
2026.10.01, with the Loader's configuration for it) the same things are in nearly the same places,
and DSCLOG is unchanged. Measured with `playtest/memaudit.py` in the slave pens with the map open,
beside 0.74 ([the experiment's log](../playtest/logs/2026-11-18-dosbox-x.md),
and again on the engine as built, 2026-11-19):

| | DOSBox 0.74 | DOSBox-X |
|---|---|---|
| The game's load segment | 01A2h | 0224h (0824h with DOSBox-X's own defaults: `minimum mcb free`, `kernel allocation in umb`) |
| Free after the game, map open | 99,008 bytes | 96,928 bytes |
| DOSBox's own tables | C800h-C9FFh | C800h-CBFFh (DOS's structures are kept there too) |
| Upper memory | CA00h-EFFFh, 152 KB, with `UMBPLUS.COM` | CC00h-EFFFh, 144 KB (`UMBPLUS.COM` changes nothing: the chain isn't 0.74's) |
| DSCLOG | at the block's start, CA00h | from CC4Bh; 1,168 bytes free below it |
| The game's overlay buffer | after DSCLOG | DD84h |
| The see-through tables, the music buffer | E99Bh, ED11h | the same |
| Free upper memory in one piece | about 26 KB | 16,496 bytes |
| The far block | the HMA (`FAR_SEG` FFFFh) | the HMA, given `[config] dos=umb` (DOSBox-X's default puts DOS there) |
| The guest's RAM, for the Loader | a block in DOSBox's process | a file (`memory file=`), offset = guest address |

So DSCLOG's needs (`UMB_NEED`, sized for D00Ah-F000h) fit with about 10 KB less to spare than on
0.74 with `UMBPLUS.COM`, and the game has 2 KB less conventional memory.

### The limits

Each fails the build when passed (a negative `times`). The figures are the committed `dos/DSCLOG.EXE`'s,
95,520 bytes: the 32-byte header, the segment's image of 65,104 and the tail's 30,384 (`TAIL_BYTES`).
`test_dsclog_room` fails when this page gives another build's (`test_the_page_gives_this_builds_room`,
which names each figure to write), so a change to the helper brings them level in the same commit.
What each change took or gave back is in the [CHANGELOG](../CHANGELOG.md) and the memory passes' logs
(`playtest/logs/*memory-pass*.md`).

| Limit | Used | Room | Spare |
|---|---|---|---|
| [DSCLOG's segment](#dsclogs-segment): `kept_end` (`resident_end` 64,112 + `AFTER_INSTALL` 992) | 65,104 bytes | 65,536 | 432 bytes: 176 past `test_dsclog_room`'s margin of 256 |
| [the far block](#the-far-block): `FAR_END` (its buffers from `FAR_RING`, 10h: 65,484 bytes) | 65,500 | 65,536 | 36 bytes |
| upper memory as DSCLOG loads, its tail and stack too, with the overlay buffer: `UMB_NEED` (the header's +372; `test_fits_upper_memory` checks it too) | 8,064 paragraphs | 8,182 (`UMB_PLAIN`: D00Ah to F000h, upper memory without `UMBPLUS.COM`, so the helper loads high on any DOSBox) | 118 |
| upper memory once installed: `UMB_KEPT` (DSCLOG, the overlay buffer, the music buffer and the see-through figures' tables, with their MCBs) | 9,686 paragraphs | 9,718 (`UMB_ROOM`: CA0Ah to F000h, the room the Loader really gives it, DOSBox 0.74 with `UMBPLUS.COM`, measured; DOSBox-X's block, to FBFFh, is bigger) | 32 (about 0.5 KB; `test_dsclog_room` keeps 32): the limit for new code and data, the segment's and the tail's alike. Counted so by Daaki's choice (2026-11-29). On a DOSBox whose upper memory `UMBPLUS.COM` can't move, the music buffer or the see-through tables may find no room: the dice log reports it (`heapcheck.GHOST_LOW_LINE`) |
| DSCLOG's PSP from 5Ch (the FCBs and the command line, of no use once it stays resident): `SQ_MAP` | 130 bytes | 164 (5Ch to FFh) | 34 bytes |
| the Loader's item names and types: `NAMES_EXTRA` and `TYPES_EXTRA` (`names.EXTRA` and `len(npcitems.TYPES)`, the chunks of the Loader's copy of GPLDATA, `itemtables.py`; `test_names` and `test_header_offsets` check they agree) | 64 names, 50 types | the same | 0: a new one raises both sides' count (the steps, both games: `names.py`'s docstring); it costs no resident memory (the game's tables are as long as the chunks) |

**Dark Sun Recompiled's conventional memory**: the Recompiled replay measures Shattered Lands'
free memory at Ester's Curse cast in the fountain ambush at the normal ceiling, less 57,392 bytes
(the ceiling at which the overhead map and that fight were seen working, with 4,432 bytes free), and
fails below **2,048 bytes** after that deduction
([playtest log](../playtest/logs/2026-12-03-helper-memory.md#recompiled-conventional-memory-cutoff)).

To check them after a change, build a scratch copy with `[map all FILE]` as its
first line (`nasm -f bin -I dos/ -o /tmp/x.exe COPY`, from `obsidian-edition/`)
and read the symbols in the map. What each change took is in the
[CHANGELOG](../CHANGELOG.md) (2.20.0 and older, its
[archive](../CHANGELOG-archive.md)). The memory passes' steps, each verified in the game, are in their
[playtest logs](../playtest/logs/README.md).

The inventory's squares take 24 bytes more of the game's heap while it is open. The patch `light_map_size` (both games, for the lantern square) asks for 60 entries of two bytes, 78h, where the game asks for 48, 60h (DSUN.EXE 6C30Ah, the sequel's 7BB65h). The helpers' code for that square is in the figures above (DSCLOG) and in [DSCLOG2's](#dsclog2s-segment-tail-and-install).

### DSCLOG's segment

What DSCLOG reaches through CS is what stays (to `resident_end`), with the
buffers laid over the install code after it (`AFTER_INSTALL`), together
`kept_end`. This is the limit for new code. The image (`image_len`) is as long.
Buffers that start as zeros, that only the game's own calls fill and that
nothing needs while installing are laid over the install code (declared with
`resb` after the image: the Look box's `look_text`, the USE screen's `u_line`
and `slots_text`, `box_text`, `ns_scratch`, `shadow_tab`, `ef_text`; 992 bytes):
`KEEP` zeroes them before its first DOS call and keeps memory to the tail's end
(`KeepTests`). The segment holds whichever is longer, the install code or
`AFTER_INSTALL`; the install code is the shorter (949 bytes: the vectors set
from a table, `ALL_VECTORS`, each vector's byte and its handler's offset), so
the image is made up to `AFTER_INSTALL`'s size with zeros. SEG_MOVE's two tables of the game's (`seg_space`, `area_space`) and
the tables only one routine reads (the AD&D XP, slot, thief and DEX tables,
the kits' names, the files with copies: `COPIES`, and the
weapon kinds' names, `EF_KINDS`, which `EF_KIND_TEXT` copies into the segment's `EF_KIND_NAME`) are in the
tail, read through `tail_seg`.
Moving a zeroed buffer into `AFTER_INSTALL` frees nothing: it lengthens what it
leaves. The ways to free the segment:

- **the tail** (`TAIL_SEG`, the header's +1834): the paragraphs after the
  image, in the EXE (`section tail`, its labels offsets from its own start),
  loaded with it and kept with it by `KEEP` (`KEPT_PARAS`), outside the
  segment. It costs upper memory as the segment did (the same block), but none
  of the segment's room and none of the HMA's; data that starts with values
  (the item types, the names) stays there as loaded, with no copy. Its segment
  is the image's + `TAIL_PARAS` (+1836, set by the install at +1834); DSCLOG
  reaches it through a segment register set to `[cs:tail_seg]` around
  each use, and a buffer the Loader keeps there has its offset in its header
  field (the Loader reads it at `tail_seg` x 16: LBL_SLOTS, +1838; TICKS, +356;
  LARGE_BITS, +1842; SAVE_TEXT, +1888, the file and the name
  of a quick save, which the game's save routine is handed as far pointers; LOOK_FULL, +158, which
  `SHOW_WINDOW` hands the game with the tail's segment when `SHOW_TAIL` is set). It is real-mode memory, so the game can be handed a far
  pointer into it (the HMA is less safe for that);
- **code in the header's room**: the header keeps its own buffers from +374 to +1813 (the swap,
  pick and Look texts, STATS), each found by the Loader through a header field, so the fields after
  keep their offsets. With `LOOK_FULL` in the tail, the room
  it left, +1054 to +1813, holds code: `SHADOW_OF` and `WAR_HIT`, 3 bytes to spare. The Loader writes
  nothing there but through a header field; a buffer or field wanted there again moves one of them
  back out first;
- **code in the tail** (`TAIL_CALL`): a routine that is long, called from one place and not
  called often can run from the tail: its stub in the segment tests whether there is anything
  to do and calls `TAIL_CALL` with the routine's offset in AX, which sets GS to DSCLOG's segment
  and jumps to it far; there the segment's variables are `gs:` (as long as `cs:`), the tail's own
  tables `cs:`, a routine of the segment's is reached through a far entry there
  (`RING_POINTS_FAR`: the macro `SEG_NEAR`), and the routine ends with `RETF`. A routine that calls the game keeps GS
  on the stack over the call (the game's code and DSCLOG's handlers under it may change it).
  It frees the segment of the routine's length less about 20 bytes, and costs upper memory as
  the tail's tables do. `SAVE_FAR` (quick save's `SAVE_TICK`) and `TINT_FAR` (the squares in
  reach's `TINT_PASS`) are there, after the tables; the tail is padded to a whole paragraph
  (`KEPT_PARAS` counts whole ones);
- **a whole routine in the tail** (`TAIL_GO`): a routine that calls
  nothing in the segment (or only routines there that keep GS and call nothing of the game's, by `SEG_NEAR`) and nothing of the game's moves as it is, its `cs:` reads made `gs:` and its `RET`s
  `RETF`s (or a `call .run / retf` in front, if it calls its own parts), as `X_FAR` in the tail. Its callers
  reach it by "call tail_go / dw X_FAR" (a stub `X: call tail_go / dw X_FAR / ret` where there are several, or
  a test runs it by name), with every register and flag coming back as the routine leaves them. A
  routine moved unchanged keeps it as `X_T`, with `X_FAR: call X_T / retf` before it, and its `cs:` made
  `gs:`; one folded is itself `X_FAR`, with `RETF`s and no `X_T` (`NOTE_SHOT`, `DROP_EFFECT`, `CHA_PRICE`, `GAME_DIE`). A routine fits
  if it has no call (but `SEG_NEAR`'s), `INT`, far jump or jump out of it, no stack read by depth (`PSP_SCORES`), no data
  of its own and no other use of CS or GS, is not reached by falling into it, doesn't read the flags it
  is handed, and is not run per pixel or per figure drawn (`RING_PX`, `SC_FIND`, `CP_ADDR` and
  `POINTER_OVER` stay). Each moved frees its length less the stub's few bytes (`grep "through TAIL_GO"
  dos/dsclog.asm` lists them);
- **DSCLOG's PSP** (the 100h bytes before the header, kept with it): from 5Ch to FFh it holds
  what DOS gave the program as it started (two FCBs and the command line), which nothing reads
  after DSCLOG stays resident, and `KEEP`'s stack while it installs. A buffer of the Loader's
  that needs no starting value can lie there for nothing (`SQ_MAP`, the squares in reach's map,
  at 5Ch: the Loader writes it at the header's address less 100h; `test_squares_drawing` checks
  the two agree); 34 bytes are left;
- **the far block** (the HMA, [below](#the-far-block)): FS, ES or DS set to
  `FAR_SEG` around a buffer's use; the drawing passes keep FS on it for their
  whole run, so a table they read costs nothing to move there (`cs:` becomes
  `fs:`);
- **code written once**: shared by many handlers (`OVR_BACK`, the way back
  through the overlay manager's frame; `SHEET_CLASSES`; `ES_THINGS`, the things' segment in ES;
  `SHEET_OF_AX`, a sheet by its number; `GAME_FAR`, a far call into the game in 8 bytes (the
  macro: `push cs / call far_game` and two words, DS's distance to the segment and the offset; use
  it rather than a far pointer of the routine's own, unless the pointer is set elsewhere);
  `FRAME_UP` and `FRAME_DOWN`, an interrupt's frame a word up (an "add sp,2" the INT stands for,
  `BOX_POP4/6/10`) or down (room for a word the game's code after the INT pops); `OVR_FRAME`, a
  handler's frame the overlay manager can fix up, after its PUSHAD and PUSH ES; `CREATURE_SHEET` / `CREATURE_SHEET_AX`, a creature's
  sheet; `NS_FLAGS_IRET`, a site's way back with AX's flags in its frame; `FINE_ITEM`, the Fine
  Bow's name look-up: use them rather than writing the instructions out again; the sites after
  `VEC_CR_SPELLS`'s INT through one table of a word a site, `SITE_TAB`), and
  tables packed (the rings' outlines a quarter each, mirrored by
  `RING_POINTS`; the AD&D XP table as words of 50 XP);
- **the Loader's files**: text the game reads from RESOURCE.GFF belongs in the
  Loader's copy of it, not in DSCLOG (`spelltexts.py`: the descriptions
  moved there freed 1.6 KB), item types and names in its copy of GPLDATA
  (`itemtables.py`: 1.3 KB, the seventh memory pass), and data read from the player's game (the
  pointer's picture, `POINTER.BIN`).

The install's 256-byte stack is past the image and the tail, in its own
segment: `SS` in the EXE's header is the paragraph after the tail; DSCLOG
asks DOS for both, `LOAD_EXTRA`.

### The far block

`FAR_SEG` (the header's +142) holds, at fixed offsets from `FAR_RING` (10h) to
`FAR_END` (its size in [the limits](#the-limits)): the dice log's ring (`NENT`
63 entries of `ESIZE` 192 bytes; an entry's +184 is its kind, +186 the spell table's segment for
a save, +188 the attack's target's state, and `dsclog.asm`'s comment on the entry has the rest; the
entry of initiative's 0-199 tie-break roll, at 57520h, holds the combatant at +186, the fight at +188
and the round at +190, which DSCLOG counts at each round's start: an older helper leaves +190 zero and
the Loader works the tie-break out as before), the panel's picture, the shadows' cache
(`FAR_SC`), the text buffer, the shadows' spans and each thing's place as last
seen (for the dust), the frames steady pace holds back, the last text written
to the screen (`DOS_WRITE`, for `DOS_QUIT`'s crash report), the dust's table,
the palette as last read (`FAR_DAC`), the rings' tables (`FAR_RING_TAB`,
`FAR_RED`), how far each thing has walked (`FAR_WALKED`), each colour's lighter
one for the dust and the squares in reach (`FAR_LIGHT`), the puffs (`FAR_PUFFS`), the shadows' colours
(`FAR_DARK`), the per-fight tables over every combatant (`FAR_TU`, Turn
Undead's tries; `FAR_SWEPT`, Whirlwind's sweep; `FAR_DJ`, the Djinn's first
turn) and the Loader's bit for each combatant the cahulaks can't tangle
(`FAR_BIG`, the header's +1840), all cleared by `FAR_INIT`. Buffers the Loader
finds through the header keep their field, its value an offset in the far
block, which the Loader reads at `far_seg` x 16 (DAC +238, RING_TAB +246, RED
+248, LIGHT +236). `FAR_INIT` (install code) puts it in the **HMA**
(FFFFh:0010h, A20 on): XMS gives it (function 01h), or, where XMS says there is
none (DOSBox 0.74's answer, 90h: its XMS blocks start at 1 MB + 64 KB,
`XMS_START`), it is used if all zero; A20 is turned on with XMS function 03h
and checked (FFFFh:0010h no longer 0000h:0000h), and checked again on each pass of the map's main
loop (`A20_CHECK`, from `PROBE_SCROLL`): with A20 off every write to the far block would land on
the interrupt vectors and DOS, so, found off, it is turned on again (XMS's 03h) and counted
(`A20_LOST`, the header's +1876, which the dice log reports once: `heapcheck.a20_line`); if it
won't come on, the far block's segments are made the BIOS's ROM's (F000h, whose writes go nowhere)
and `A20_LOST` gets 8000h. The game never calls XMS's A20
or HMA functions (its XMS calls are 08h-0Dh), and no file DOSBox runs is
EXEPACKed (the unpacker fails with A20 on below 64 KB). Without the HMA the
block is a memory block of its own (upper memory, else conventional),
`FAR_SEG` a paragraph below it so that its offsets are the same. The header
gives the Loader each buffer's segment and offset: the ring's `ring_seg` (+268)
and `ring_off` (+16), the text buffer's `tbuf_seg` (+138) and `tbuf_off`
(+128), the panel's `panel_seg` (+328) and `panel_off` (+140). DSCLOG
reaches the internal ones through FS, pushed and set around each use (the game
never sees it changed). The text buffer (`TSIZE`) is 2 KB; the Loader reads its
size from the header and drains it at each read ([step 3
above](#how-the-dice-log-works)); at most 251 bytes came in between two reads
in the opening show, the busiest stretch measured. The most entries put in the
ring in 2 seconds, measured, is 43 (the opening show), 16 in a fight.

### The helpers' shared routines

A routine DSCLOG and DSCLOG2 have the same, line for line, is written once, in
`dos/shared_routines.inc` (included by both after `save_bands.inc`): a macro, `SHARED_name`, that each
helper expands where the routine belongs (its section and place unchanged), with the routine's
heading kept there. Change it there and both helpers get it; a routine that must differ comes out of
the file into each helper. `tests/test_shared_routines.py` fails on a routine written the same in
both sources but not shared, and on a shared one a helper no longer expands.

### DSCLOG2's segment, tail and install

Wake of the Ravager's helper (`dos/dsclog2.asm`) is built as three parts, each a section of its own
whose labels start at 0, laid end to end in the EXE (`THE IMAGE'S PARTS` at the file's end):

| Part | Where (paragraphs into the image) | Reached through | Kept |
|---|---|---|---|
| the segment (`section image`): the header and all the code, to `IMAGE_END` | 0 | CS (every handler) | yes |
| the tail (`section tail`): tables and buffers read by a few routines | `TAIL_PARAS` (the header's +1836) | FS, set by `TAIL_FS` (CS + `TAIL_PARAS`) around each use; the Loader by `tail_seg` (+1834, set as it loads) | yes |
| the install (`section install`): `INSTALL`, `FAR_INIT`, `UMB_ALLOC`, `ALL_VECTORS`, the messages, their variables | `INSTALL_PARAS` (the EXE header's CS; IP its `install`) | CS (its own); DS is the segment there | no: DOS keeps the PSP and the paragraphs before it (31h's DX, `KEPT_PARAS`) |

Only the segment has to fit 64 KB: a label past FFFFh wraps (nasm says "word data exceeds bounds")
and the helper hooks garbage. `tests/test_dsclog2_room.py` fails the build first: any nasm warning,
the segment within 2 KB (`MARGIN`) of 64 KB, a part not where its paragraphs say, and a tail or
install label named after `cs:` in the segment's code (or a segment label in the install's), so a port
written before a table moved fails there, not in the game. The tail and the install each have 64 KB
of their own.

**Upper memory** (measured): with UMBPLUS.COM, as the Loader starts the sequel,
upper memory is one block, CA00h-EFFFh (9,728 paragraphs), and the game puts nothing there; the helper's
block sits at CA0Ah, the see-through figures' at the top (352 paragraphs), and the rest between them is
free (9,728 less `UMB_KEPT`, which **Now**, below, gives: about 33 KB). The
build fails (`UMB_NEED`, `UMB_KEPT` at the file's end) if the helper as loaded outgrows the block without UMBPLUS.COM
(`UMB_PLAIN`: D00Ah on, 8,182 paragraphs), or as kept with the see-through block the one with it (`UMB_ROOM`: CA0Ah on, 9,718),
as DSCLOG's. What is kept was held to the smaller block until 2026-12-28. Once it outgrows that, a DOSBox whose upper memory
`UMBPLUS.COM` can't move may have no room for the see-through figures' block: they are drawn solid, and the dice log says so.

The tail holds the item names past 256 (`ITEM_NAMES`, +196), the USE screen's lines (`SLOTS_TEXT`,
+148, and `U_LINE`), the Look box's whole description (`LOOK_FULL`, +158; `SHOW_TAIL` tells
`SHOW_WINDOW` its segment), the labels' slots (`LBL_SLOTS`, +1838), `LARGE_BITS` and `LARGE_DICE`, `VIEW_MATERIAL_FAR`,
`SAVE_TEXT` (+1914), the sites' table (`SITE_TABLE`), the new spells' compares (`NS_CMP_TABLE`; the
entry found is copied to `NS_ENTRY`), the AD&D slots and XP (`RAV_SLOTS`, `RAV_XP`), the creation
screen's spell list (`CR_DEFS`), the kits' names (`KIT_NAMES`, `KIT_SHORT`: `kit_names_table.inc`, as
in DSCLOG's tail, read by one `KIT_NAME_PTR`), the files with copies (`COPIES`), the Seeker's and the
Justifier's slots (`SEEKER_SLOTS`, `JUSTIFIER_SLOTS`) and the kits' thief skills (`KIT_SKILLS`, with
the item box's thief-skill lines: `IB_SKILLS` hands the box the tail's segment in `IB_SEG`). The
Loader finds each by its header word as an offset at `tail_seg` x 16 (`RavDiceLog._tail_at`). A
buffer handed to the game as a far pointer takes the tail's segment with it (`NAME_PUSH`,
`SAVE_TICK`, `USE_DRAW`). The parts are one block (the tail's tables first, `section tail`, then its
buffers, `section tailz`), so a move frees the segment and takes no more upper memory; the install
is never kept. The tail starts with buffers after its signature (`ITEM_NAMES`, `LBL_SLOTS`, `LOOK_FULL`,
`U_LINE`, `SLOTS_TEXT`, then `TAIL_TABLES`) so that the emulator tests' HLT at CS:FFF0 lands in a buffer, not a table
(`test_dsclog2_room`). What each move freed is in the [CHANGELOG](../CHANGELOG.md).
Code runs from the tail as well (the file's `TAIL CODE`): a site's routine there has a stub in the segment that
pushes its offset and jumps to `TAIL_SITE`, a routine of the segment calls one of the tail's through
`TAIL_CALL` and one of the tail's calls back through `SEG_CALL`, and the tail's code reads the segment's
data through GS (`SEG_GS`). Whirlwind's routines, the creation screen's figure (`CR_DRAW`), the labels'
`LABEL_PUT`, `BOX_FIT` and `BOX_PICS` with its list of pictures, and the item charges' `IB_CHARGES_FAR`
are there. Short routines moved by the rules of DSCLOG's `TAIL_GO` (above) keep their name in the
segment as a stub, "push word X_T / call tail_call / ret", and `X_T` sets GS (`SEG_GS`) and runs the
routine unchanged but its `cs:` made `gs:` (`grep "push word .*_t$" dos/dsclog2.asm` lists them).
**The header's room**: the header keeps DSCLOG's offsets, so DSCLOG's fields
the sequel doesn't have are room, +360 to +1813 the most of it (1,454 bytes). The Loader can't write
there (every write to DSCLOG2 goes through `ravlog.ReadOnlyGuest`, which drops all but the ranges a
ported feature names), so it holds code: `SPEC_OF_SHEET`, `FIG_OF` and `GHOST_DRAW` (1,424 bytes; 30
left as zeros). A field the sequel gains there takes their place: move one of them back out first.
**Now** (the committed build's figures: `test_dsclog2_room` fails when this page gives another's):
`IMAGE_END` 63,440, so 2,096 bytes of the segment free, 48 past `MARGIN`; `UMB_NEED` 8,096 paragraphs of the 8,182 (`UMB_PLAIN`) and `UMB_KEPT` 8,379 of the 9,718 (`UMB_ROOM`);
the tail 64,704 bytes of its own 65,536, so 832 free. The segment and the tail's own 64 KB are the nearest limits, then `UMB_NEED`: 86 paragraphs, 1,376 bytes, for both together. A port that needs more of the segment
moves a table or a routine to the tail first.

What the changes since 2026-12-16 took, in bytes (a dash: nothing, or not noted):

| When | What | Of the segment | Of the tail |
|---|---|---|---|
| 12-16 | `PROT_SCAN`, `CON_SHARE` and `WS_BUILD` moved to the tail as `TAIL_GO`-style stubs | 1,040 back | - |
| 12-17 | `RIFT_CUT` and the priests' Rift bar | 80 | - |
| | the 10th spell level in `RAV_SLOTS` | - | 90 |
| | SUMMONS FIXED, with its guard and the Fist's own object | 192 | - |
| | DISJUNCTION | 16 | - |
| | `MC_FRIEND`, with Disruption's sides, in the tail but for its stub | 10 | - |
| | Symbol of Pain's In Pain | 48 | - |
| | Wall of Ash's animation | - | 96 |
| | Reverse Winds' `RW_SWING`, its tables in the tail | 32 | - |
| | thieves' illusions past 20th (`SH_ROGUE_IS`, `SH_HIGH_TOP`, `KIT_TABLE`'s rows), their tables in the tail | 320 | - |
| | an Elementalist's least slot at the 8th to 10th | 16 | - |
| 12-20 | Body Weaponry's arm a broadsword | 80 | - |
| | Animal Affinity's claws cutting | 16 | - |
| | `SPELL_BLADES` (the Flameblade on undead, the Spiritual Hammer's plus) and the combat log's edge hold | 144 | - |
| | `WC_ARCHER`'s and `EDGE_TEST`'s work moved to the tail behind `TAIL_CALL` stubs, as DSCLOG's `EDGE_TEST_FAR` | 336 back | - |
| | that evening's memory pass: `EF_KINDS` and `XP_FIXES` to the tail, `PSI_ASK` and `TOME_READ`'s reading behind `TAIL_CALL` stubs | 720 back | - |
| 12-22 | `DARK_TICK` and the area `DARK` is for | 112 | - |
| | the Cloak of Displacement | 176 | - |
| 12-23 | `FX_TABLE`, the effects' names and icons with the mod's own, and its code | - | 3,808 |
| | OWN SPELLS (2,048 of the tail's are its table) | 32 | about 2,450 |
| | `SIZE_DICE` reads its large dice through `SZ_CHANGE` | 144 back | - |
| | Moonlight's type | 16 | - |
| | PRISMATIC SPRAY | 32 | 662 |
| | the walls' shade from a table, `wall_shade.inc` | 96 | about 6,100 |
| | a human's own level in `SPELL_BLADES` | 16 | - |
| 12-24 | `ROLL_MAX_HP` to the tail behind a stub | 80 back | - |
| | TIME PASSES (trips and waits) | 16 | about 440 |
| | the pick windows' keys and clicks, `PICK_MOUSE` | 48 | about 430 |
| 12-25 | the ADD list's card, `SHARED_list_card` | - | about 2,500 |
| | `SAVE_TICK`'s work to the tail, as DSCLOG's is, with the script asked for by its number | 96 back | - |
| 12-26 | `KIT_FORBIDS_ONE` and `SCROLL_LEARN` moved to the tail behind stubs | 800 back | 864 |
| | the Wanderer's rules out | 64 back | 48 back |
| | the druid's Shapeshift (`SHAPESHIFT`), the waylaid banner, the archer's turn and LOAD's button (`LOAD_PICK`) | 736 | 1,328 |
| | the save window's page and row put back after F9 (`PAGE_KEEP`) | 64 back | 112 |
| | no wizard slot for a robe +2 with a power of its own (`VEILED_SLOT`) | 16 | 16 |
| | F5 and F9 kept for the Loader while the game writes a quick save (`QS_SAVING`) | 16 | - |
| | the copied combat log panel drawn over at once as the view moves (`VIEW_MOVED`) | 48 | - |
| 12-27 | F9's window left alone by the rest of the map's pass (`LOOP_OUT`; DSCLOG 48) | 16 | - |
| | Enter's click straight to the game's mouse handler (`TARGET_MOUSE`) | 16 back | - |
| 12-28 | Night Vision (`SEES_BY_NIGHT`; DSCLOG the same) | 16 | - |
| | Mislead, with `HS_SUMMON`, `HS_BLADE` and Berserk's end moved to the tail behind stubs | 368 back | about 570 |
| | the memory pass of that day: `DUST_BUILD` with its tables, `DUST_UNION` and `PAGE_SETUP` moved to the tail behind stubs, as DSCLOG's are (DSCLOG: the formation's marks, as here, and `SEG_MOVE`; 640 back) | 624 back | 656 |
| | no effect on Mislead's double (`BERSERK_ADD`'s start) | - | 48 |
| | Mislead cast again keeps the double (`MISLEAD_AGAIN`) | - | 32 |
| | the ranger's species enemy: its to hit, its table and its window (`ENEMY_HIT`, `ENEMY_BITS`, `ENEMY_ASK`; DSCLOG 528 and 400) | 640 | 768 |
| 12-30 | no arrow while a map scene's voice plays (`VOICE_IP`) | 32 | - |
| 12-31 | the proficiencies (`PROF_*`, SHARED_prof_far), with the file names' matching moved to the tail (`COPY_FIND`) | 80 back | 176 |
| | the psionicist's (`PR_FOCUS`, `PR_MANIP`, SHARED_prof_focus, SHARED_prof_manip), with `SHAPE_ROW` cut from 192 to 148 bytes | 32 | 16 |

**To make room for a port**: put a table or buffer that only a few routines read in the tail (a
`section tail` / `section image` pair around it, in place, so the lines round it are untouched) and
read it through FS (`push fs` / `call tail_fs` / `[fs:...]` / `pop fs`, or once for a whole routine,
setting FS again after a call into the game). Data handed to the game, or read with `cs lodsb`
from many places (the weapon kinds' names), stays in the segment. The far block
can't take more: it is the HMA's, 512 bytes free (`FAR_TOP` FE00h).

### Upper memory moved down

DOSBox makes its upper memory block at D000h, but
C800h-CFFFh is RAM too, and DOSBox's tables use only its first 192 paragraphs
(at most a few more later: a program asking for more than 20 file handles,
INT 21h AH=67h, takes some each time; the game does once, at DSUN.EXE 54F3h).
`UMBPLUS.COM`, run by the Loader's config just before `lh d:\dsclog.exe`,
moves the block's start to CA00h: the system MCB at 9FFFh (owner 8, "SC") is
cut to end there and a free block's MCB goes at CA00h, reaching F000h as
before. It does so only if the chain is exactly DOSBox 0.74's (9FFFh 'M' to
D000h, D000h 'Z' free to F000h) and CA00h-CFFFh is all zero and keeps what is
written to it; otherwise it changes nothing and DSCLOG loads at D00Ah. 320
paragraphs stay between DOSBox's tables and the block (the tables measured at
C8C0h throughout a save in the arena, walking and fighting). DOSBox hands its
tables out up to D000h without knowing of the block, so the room is wide: a CD
mount, a program asking for many file handles or the game run twice in one
DOSBox could cross a narrower one. DSCLOG as it loads (`UMB_NEED`) still has to fit
D000h-EFFFh (`UMB_PLAIN`), so it loads high where the block can't be moved;
what it keeps (`UMB_KEPT`) has to fit the moved block, CA0Ah-EFFFh
(`UMB_ROOM`, 1,536 paragraphs more).

### EMS off

With GOG's settings there is one upper memory block of 63 KB,
EMS's 64 KB page frame taking the rest, and DSCLOG doesn't fit it (it loads
in the 640 KB and the game won't start). The Loader's config turns EMS off
(`launch.DOS_LINES`: the game's memory layer uses XMS instead), which leaves
upper memory for DSCLOG and the game's buffers.

### The game's overlay buffer

The game's overlay buffer is 32,992 bytes (twice the largest overlay, the
code the overlay manager loads as needed). The game asks farmalloc for it at
startup (load+3653h:0D5Ch) and keeps it for good, so in the heap it was the
largest block the 640 KB never got back. The patch `overlay_umb` makes that
call `INT VEC_OVR_BUF` (`PROBE_OVR_BUF`), which hands over a block `KEEP`
reserved: `KEEP` (resident code) first cuts DSCLOG's own block down to what
stays (function 4Ah, its `ES` the PSP from `SS`: the word `psp` is install data,
zeroed by then, and a call naming segment 0 fails, leaving the install's 16 stack
paragraphs between DSCLOG and the buffer), then
takes the buffer's block in the memory the install code had, so the
room is in one piece: DSCLOG, the buffer and what is left free. The
header's `ovr_given` (+368) is the buffer's segment once the game has it.
Without the room the probe calls the game's farmalloc, as the call was. If the
buffer still ends up in the heap (another DOSBox, less upper memory), the
Loader reports it in the dice log once, and crash reports say where it is
(`heapcheck.py`).

### The game's blocks kept for good

Of the game's far heap (Borland's,
farmalloc at load:1231h, farfree 1127h, farrealloc 138Eh), 134 KB is taken
before the main menu and kept in place through loading a save, walking, an
area change and a fight, logged by a research build of DSCLOG with those
three functions hooked: the music buffer (12,001 bytes: an XMIDI file), the
sound effects' (24,001: a Creative Voice File), both asked for by the sound
driver's set-up in an overlay; tables of 10,724, 4,963 and 11,778 bytes; the
font and other resources loaded as the menu comes up. Nearly every request goes
through the game's wrapper at 34FA4h (farmalloc of the size + 1, a guard byte
77h at the block's end, which its farfree wrapper at 34F3Ch checks), and its
callers are mostly overlays (running in upper memory, so not to be patched by
address). So `PROBE_HEAP` (INT CBh in place of each function's "push bp / mov
bp,sp") takes them by size: `farmalloc(12001)` is given `POOL_SEG`, a block
`KEEP` took in upper memory, with a heap block's first word (its paragraphs,
which the wrapper reads for the guard byte); farfree of it marks it free for
the next such request; farrealloc of it keeps it if the size fits, else moves
the contents to a block of the heap. Nothing else changes. The music buffer was
chosen as it fits in upper memory beside the rest (752 paragraphs with its MCB;
`UMB_KEPT` counts it):
the sound effects' 1,502 wouldn't, and the sound driver may play them by DMA,
which can't cross a 64 KB page. Measured with a save in the arena: the buffer
in upper memory holding the XMIDI file, walking, the arena's area change and a
fight as usual.

### The leader after RESTART

The leader's number (a word at 369h of its own segment, 3781h past the load segment; the sequel's 3C13h) is set to 0
once, as the program starts, and from a save as one is loaded. RESTART goes back to the title menu with the last party's. The first
region of a new game then ends a fight that never was, and hands the lead to the first member on their feet (59E3Fh): with
the party gathered, the switch (1627:2FE0) sends the old leader's figure to (840h, 660h), off the map. An empty record's place in the list of figures is
-1: the eight bytes before the list go, its block's header with them, then eight are put in at place 3072 of a list of 1,250. The next walk through the
memory blocks (00A0:1857) never ends. `title_leader` (gamepatch.py; the sequel's in ravager.py) puts the number to 0 in the title menu's own routine
(77E68h; the patch is at 77F98h; the sequel's 814ABh and 815D3h), where the state of a fight is cleared too, and only when its argument is 1:
as the program or RESTART opens the menu (1A6B9h; 1CC94h). With 0 it opens again after CREATE CHARACTERS, START or LOAD is left
(708E2h, 716C3h, 74DDDh; 78E7Bh, 79CEEh, 7E000h), and the leader is then the player's own choice for the new party. A member made or added while
nobody is in the leader's place is set down at (840h, 660h) too, as anyone but the leader (54713h, 66702h; 58D96h, 6E315h): `lone_leader` gives them the lead there. [Played](../playtest/logs/2026-12-27-restart-leader.md).

### Low memory in play

While the game runs, the Loader reads its memory every
few seconds (`heapcheck.Watch`): with the map's view open (DS:1F82h set),
below 24 KB spare (DOS's after the game and the heap's free blocks) the dice
log says to save and restart soon, once until it has been back above 32 KB.
A game that has stopped with an error reads as 0 KB, so that line right before
a crash report is the crash, not its cause.
Enough spare but no free piece (the heap's or DOS's) of 60,000 bytes and 4 KB
more is a line of its own (`split_line`: the view can open again only in the
place it gives back as it closes), once until a piece has been 8 KB more than
the map's block again. Nothing can be given back to the game from outside:
every block is its own.

Wake of the Ravager's log watches its game the same way (`RavDiceLog._memory_pass`): its heap's words at
the load segment + 135Bh, its map open while the byte DS:265Ch is 1, the same 24 KB and 32 KB, and the
same lines in its crash report. It has no line about one large piece: its view takes smaller ones.

How the ring, the text buffer and the rest shrank or moved to get here is in
the [CHANGELOG](../CHANGELOG.md) (with a
note at #88 on how its older entries count DSCLOG's sizes).

## Crash, freeze and item-watch reports

The Loader's three reports for a bug: what the game said as it crashed, where it was as it froze,
and the party's items that went missing. The player's side is the README's [Crash, freeze and item
reports](README.md#crash-freeze-and-item-reports).

### The crash report

GAMEEND.COM only reads what is left on the screen, and the game's own fatal
errors (its memory manager's "ABEND: VM...Heap() returned error N", its script
engine's "Mel Fatal Error #: N Trap #: N") are printed while the screen is in
graphics, then cleared as the game puts it back in text mode on its way out.
So DSCLOG keeps the last 256 bytes the game writes to handles 1 and 2 (INT 21h
AH=40h: `DOS_WRITE`). At the first non-zero exit (AH=4Ch: `DOS_QUIT`), it writes
them to `D:\GAMEMSG.BIN`, with the code, the load segment and 256 bytes of the
stack. `launch.game_message` turns that into the crash report's lines: the
text, then the stack's likely far returns as places in DSUN.EXE.

A game that ends as usual has GAMEEND.COM write an empty `D:\GAMEOK.TXT`. The
Loader removes it (with `GAMEEND.TXT` and `GAMEMSG.BIN`) as it starts DOSBox:
DOSBox closing with no error noted and no `GAMEOK.TXT` means the game was cut
off while it ran (`launch.CUT_OFF`), and that is a crash report too.

With DOSBox-X as the engine the same files are written (the autoexec is the same), the report's
first line names DOSBox-X (`gamereports.closed_line`; on Linux a DOSBox killed or crashed has a
negative exit code, told as "ended by signal N"), and in place of GOG's DOSBox's `stdout.txt` and
`stderr.txt` the report has the end of `dosbox-x/dosbox-x.log`, what DOSBox-X printed
(`gamereports.dosbox_output`).

### The freeze report

The game's timer handler (IRQ 0, DSUN.EXE 3925Ch, the game's own from its
start; its timers run from it, 120 strikes a second) begins with `INT VEC_TICK`
(`PROBE_TICK`). Every 32nd strike (about 4 a second) DSCLOG notes what the
timer interrupted: CS:IP, flags, SS:SP before the interrupt, BP, DS and ES, in
`TICKS` (16 records of 16 bytes, the last 4 seconds; in the tail, the header's
+356 its offset there, +358 the records taken). The Loader's
**Freeze report** (`freeze.py`) reads them newest first, names each place
(DSCLOG's, the BIOS's, or the game's segment and DSUN.EXE offset, which overlaid
code doesn't keep), shows the code there now and the newest stack, counts the
notes and the map's main loop for a second, and zips that with the memory below
1 MB + 64 KB. The handler itself loops forever on `INT 3` if the word at its
CS:1B2h is no longer "Test" (its check for memory written over), so notes all
at 33A5:04D9h to 04DBh (load-segment relative) point there.

In Wake of the Ravager DSCLOG2 does the same at the sequel's timer handler (3DA2Ch, site `VEC_TICK`, the
same header fields; there the timer strikes about 1,000 times a second, so the notes are the last half
second). The report knows DSCLOG2 by its header's signature (`DSCLOGR1`) and reads the sequel's DS
(`ravager.DGROUP`), its program's header (5200h) and its memory block (`DSUNLOG2`).

On Dark Sun Recompiled those notes are no use: the lifted code keeps CS:IP only as each call's return
address, so a note holds the place of the game's last call (a freeze report had every note
at IP 1E5Eh). There the report reads the program's own status record instead (`freeze.recompiled_status`;
the recompiled repository's `runtime/bios.c`, `bios_status`): 128 bytes at F000:FF40h, below its name,
signed `DSRSTAT1`, written by its window's thread after every frame. It holds the window's clock (ms), the
functions the game's code has entered, the timer strikes delivered, the wide map's passes and runaways, how
long a pass has run, how long the window has gone without the map and who held it, and the last 16
functions entered (the numbers dsun.log names them by, `fn_0FA14`). Read before and after the second's
watch, it says whether the window and the game's code still run. The report also takes the end of
`dsun.log` (`launch.recompiled_log_tail`; Windows only writes one). `freeze.Watch` reads the record once
a second from the Loader's window and from `dsloader play`, and writes a report by itself when the
window's clock stands still for 8 s or the functions entered for 15 s, once for each stop: Windows
closes a window that doesn't answer (exit code CFFFFFFFh), and the report must be taken before.

The zip also carries what it takes to play the freeze again (`freeze.bundle_files`, `loader_bundle`), as a tester would otherwise have to find and send it by hand: the game can't be
made to save while it is stopped, so the newest files there are. From the folder `launch()` started
(`launch.STARTED_DIR`; else the Options tab's, the sequel's found from it when the helper's signature
says the game is Wake of the Ravager), where the game sees them (`namedsaves.visible_save`: GOG's
`cloud_saves` over the folder when DOSBox or DOSBox-X mounts it): `DARKRUN.GFF`, `DARKSAVE.GFF` and
`CHARSAVE.GFF`, and the newest `SAVES_KEPT` (5) save files of every page, the QUICK page's autosaves too,
as `saves/`; the Loader's `settings.json`, Dark Sun Recompiled's `dsun.log` and `dsun-previous.log` (the
program started, else the one the Loader would start), DOSBox-X's log and `play.log`, each its last 2 MB
(`LOG_BYTES`), from its first whole line, as `logs/`. The report's text lists them, with each save's typed name. Every text in the zip goes through
`freeze.private`, which takes out the player's own home folder by its name as the machine has it (wherever it is,
each letter also as settings.json and Python write it), then makes the user name in any other `C:\Users\NAME` or
`/home/NAME` path `<you>`. The log tails the report's text quotes (`launch.recompiled_log_tail`, DOSBox-X's output)
start at a whole line too, so a home folder's path is never cut at its front where the redaction can't know it
(Codex's #873, `tests/test_codex_873.py`).

### The item watch

The item watch (`itemwatch.py`) reads the party's item lists once a second, and has to see past
the game's renumbering of them at each change of area ([the item gate](#the-item-gate)). Over half the party's items gone
at once (and at least `MOST_GONE`) is a bulk change: it waits until the new
numbers hold still at two looks, then matches old items with new by owner, slot
and what the item is (`_same`: its picture, type, name and plus), falling back
to owner and item. At least `BULK_MATCH` (half) matched is a change of area, and
an item with no match is reported; fewer, or no settling within `BULK_WAIT` (30
s), is a game loaded, and the watch starts afresh. An item gone whose record
still holds its type and name is outside the party (dropped, in a container) and
not reported, unless the record's first word went to 0 (`freed`): the game's
free (1A0A:0A3Ah) zeroes only that word and the free-list link at +4, so a
destroyed item keeps its type and name.

In both games the watch also tells who receives a new item during dialogue or
within two seconds of its last text. Only a new record in the party's lists
counts. In Shattered Lands, GPL 8 leaves the small gem (object 1500) on the
ground. Its search line names the searcher. The watch recognises this gem
even outside dialogue, so whoever takes it later gets the receipt.
Replacements for broken weapons, items made by spells and transfers it can match get no line.

A purchase gets its line from `purchases.py`, run on every pass just before the watch. With the shop's screen in front (`sell.shop_in_front`: the
shop's flag is 1 in a talk too), it reads the thing on the pointer (thing 523's item: `covered.held_item`), then the money. The game takes
the money first, then hands the thing over. The money down and a new thing on the pointer, or in the packs if it was put down at once, is a
purchase. The price is what the money fell by. The money it was told by is the watch's too, so a sale in the same second keeps its line.
A stack growing in place or an item gone before the next look
cannot be seen this way.

Every place the game deletes an item goes through A0:1CD6h. Its ten callers:

| Caller (DSUN.EXE) | When | The watch |
|---|---|---|
| 58D61h, the "use up one" routine, from 58C8Fh | an arrow shot (the last of a stack) | arrows are ordinary (62) |
| 58D61h, from 7AAEBh | Detonate's blast on a worn piece | reported |
| 7AA5Ah, 7ABC4h (from 79186h) | acid and corroding touch on a weapon or armour | reported |
| 73F36h, from 72206h | a wand's last charge (+0Eh down to 0) | wands are ordinary (70-73) |
| 73F36h, from 8B2B0h | an item used up from the USE screen | fruit, scrolls are ordinary |
| 6B143h (by 6B0CDh, 6B121h) | script TAKE (5Ch) to no one; and the effects (7872Fh, 79186h) taking the items spells make | quest types and spell items ordinary; anything else reported |
| 6A894h (by 6A720h) | script DROP (2Fh): the item becomes a thing on the map | reported, unless the whole party's drop (a bulk change) |
| 671C8h | a new character's starting gear that won't fit | (before the watch has seen it) |
| 67401h (40 bytes on) | a new character's worn items cleared | (before the watch has seen it) |
| 67401h (675B4h), from creation and DUAL (86C80h) | a piece the new class can't use, pack full: the item held on the pointer is deleted unless the inventory is open (read from the code: [unverified](DEVELOPMENT.md#unverified)) | reported |
| 7C7ACh, in the effects overlay | none found (no call reaches it) | — |

## The engine: GOG's DOSBox or DOSBox-X

([In the features page](FEATURES.md#the-engine-gogs-dosbox-or-dosbox-x).)

`engine` in `settings.json` is "dosbox-x" or "gog" when the player chose one (`dosboxx.chosen`).
With neither (the default, and anything else stored) `dosboxx.engine` gives DOSBox-X when one is
found that isn't too old (`dosboxx.usable`, its version asked once a program and file time), else
GOG's. The program (`dosboxx.program`) is `dosbox_x_path`, the player's, if that file is there,
else the one in the Loader's `dosbox-x` folder (`dosboxx.bundled`: `dosbox-x.exe` on Windows,
`dosbox-x` or `dosbox-x.app` elsewhere), which the release puts there for Windows (below).
`soundfont` is a `.sf2` file. The order at a start (`launch._launch`, `launch.recompiled_now`): a
recompiled program the command line names for this start (`--recompiled`, as Dark Sun Recompiled's
picker hands its starts to the Loader: `RECOMPILED_NOW`, whatever the engine chosen); DOSBox-X chosen (GOG's
DOSBox chosen skips the recompiled program too);
the [recompiled program](RECOMPILED.md) when it is found or remembered; DOSBox-X by
default; GOG's DOSBox. For the sequel the recompiled program is taken only when it has the sequel's
mod built (`build/ds2o`) or a release's `builder` folder to build it on first start
(`launch.recompiled_has_sequel`), else DOSBox. While that first-start build runs the game can't be connected to, so the
window's status line says how far it has got (`gamereports.recompiled_build_line`, from the `build/<tag>/progress.json` the
builder writes beside the program every two seconds: percent, step, time so far and left; taken as running while
written in the last `BUILD_PROGRESS_FRESH`, 20 s; `tests/test_recompiled_build_line.py`). Restore defaults removes `engine` (`SWITCH_DEFAULTS` has `None` for it). Wake of the
Ravager follows the same engine (`launch._launch_wotr`): with DOSBox-X, `_launch_wotr_dosbox_x`
makes its copies as for GOG's DOSBox and writes DOSBox-X's whole configuration with the sequel's
autoexec (`dosboxx.conf_lines(sequel=...)`, from `ravager.conf_lines`), the CD as F: from
`dosbox-x/ravager-cd.cue` (`ravager.cd_sheet`: GOG's `game.ins` with each file's full path as the
folder has it; GOG names `music\Track02.ogg` where the folder is `MUSIC`, which DOSBox-X couldn't
open on Linux, so the CD wasn't mounted and the game quit); both games start through
`launch._start_dosbox_x`. With GOG's
nothing below runs: `launch._launch`, `write_conf` and `is_game_dir` take their old path. With
DOSBox-X (`launch._launch_dosbox_x`):

1. `dosboxx.problem` refuses the start with no program, one that is gone, or one older than
   2025.01.01 (`dosboxx.version`: `dosbox-x -version` asked of the program; on Windows, where
   that opens a console and waits for a key, and where the program gives no answer, the version
   is read from the program's own file, which holds the name of its configuration file,
   `dosbox-x-2026.10.01.conf`). A version that can't be read at all is let through: the memory
   file then says (below).
2. The patched game and the copies are made as ever (`prepare_patched_game`).
3. The memory file's name is `dosboxx.memory_path`: `obsidian-edition-<ten hex digits of the
   Loader folder's path>.mem`, in `/dev/shm` on Linux (memory, not a disk), else the temp folder
   (`dosbox_x_memory_dir` in `settings.json` names another folder; hand-edited; used only if it is there, and made a
whole path, since the emulator starts in its own folder: Codex's #878). One name for
   each Loader folder, since only one game runs from a folder at a time ([the game's
   lock](#reading-and-writing-memory)). A file left by an earlier game is
   removed before the start.
4. `launch.write_conf` writes DOSBox-X's **whole** configuration to `dosbox-x/obsidian.conf` in
   the Loader's folder (`dosboxx.conf_lines`; nothing of GOG's `dosbox_darksun.conf` is read,
   because DOSBox-X's defaults differ from 0.74's), and DOSBox-X is started in that folder as
   `dosbox-x -conf obsidian.conf -nopromptfolder -nomenu -fastlaunch`, what it prints kept in
   `dosbox-x/dosbox-x.log` for the crash report. The game's folder is mounted by its full path.
5. `launch.note_game` writes the game's pid, program and memory file in `game.lock` (a third
   line, `memory PATH`), so a Loader opened later finds the game and its file again
   (`launch.memory_game`). On every engine it also writes the folder the game was started from
   (`folder PATH`): the quick saves, F9's window, the named saves and the pages take their folder
   from there (`launch.running_dir`), not from the Options tab, which may name another copy.
   `game.lock` is the Loader folder's. A second lock, `obsidian-edition.lock` in each folder the
   game's saves are in (`folderlock.py`), keeps two Loader folders, an old version's and a new
   one's, off one game: a start, the dice log and an area test's recovery all ask it. It names
   processes by pid and starting time, so a Loader or a game that is gone locks nobody out:
   [what a lock promises](#what-a-lock-promises).

**Following the game.** `__main__.connect` reads a game in DOSBox-X through
`process.FileMemory` (the file) and anything else through `process.ProcessMemory` (the
process): [reading and writing memory](#reading-and-writing-memory)
has how, and the memory's layout under each engine. Which file a process has is
`launch.game_memory_file(pid)`: the Loader's own record, the lock file's, or, for a DOSBox-X
started outside the Loader (the playtest kit's `start_dosboxx.sh`), the `memory file=` line of
the configuration its command line names (`dosboxx.process_memory_file`, Linux's `/proc`).
With no pid given and several DOSBoxes running, the only one of the chosen engine's kind is
taken (`process.is_dosbox_x`: a `dosbox-x` beside a `dosbox` is never taken for it, nor the
other way), and two of a kind are listed for `--pid` as before. The window's status line says
"Connected to the game (DOSBox-X, process N, through its memory file PATH)".

**The end.** `gamereports.closed_line` names what closed ("DOSBox-X closed."; ended by a signal on
Linux, "it was ended by signal 9 (killed)"), `GAMEEND.COM` and `GAMEOK.TXT` work as on 0.74 (a
DOSBox-X closed mid-game is a [crash report](#the-crash-report) with
"The game didn't end on its own"), and `launch.release_game` removes the memory file once the
game has ended (DOSBox-X leaves it). The window lets go of the file the moment its DOSBox-X
closes (`_dosbox_closed`), so file and lock are gone a tenth of a second after the process (a
kill: 2.5 seconds, the crash report written first). If the Loader closes first the file stays, with the lock
file's lines, for the next Loader to attach by; if the game then ends unseen, the next
`hold_game` or start removes the file.

**The configuration**, line by line (`dosboxx.conf_lines`; each was needed, found in
[the experiment](../playtest/logs/2026-11-18-dosbox-x.md)
and [the engine's own log](../playtest/logs/2026-11-19-dosbox-x-engine.md)):

| Setting | Without it |
|---|---|
| `[dosbox] memory file=PATH`, `memsize=32`, `machine=svga_s3` | (the point; GOG's machine and memory) the file is 32 MB, sparse, mode 0600, made as DOSBox-X starts |
| `[sblaster] irq=5` (`sb16`, 220h, DMA 1, high DMA 5) | DOSBox-X's default is IRQ 7: the game stops, "Mel Fatal Error ... DSP Detect Fail" |
| `[config] dos=umb` (not DOSBox-X's `high, umb`) | DOS takes the HMA; DSCLOG's far block goes into upper memory and leaves no room there for the game's overlay buffer |
| `[dos] minimum mcb free=100`, `kernel allocation in umb=true` | the game loads at 0824h, not 0224h: 26.7 KB less conventional memory than on 0.74 |
| `[dos] ems=false`, `xms=true`, `umb=true` | as on 0.74 ([EMS off](#ems-off)) |
| `[dos] umb end=FBFF`, with `[dosbox] rom bios allocation max=16` and `rom bios minimum size=16` | upper memory ends at EFFFh (the BIOS takes F000h up): 48 KB less for DSCLOG (free upper memory 16,368 bytes in place of 65,520 in `fountain-user`). `umb end` past EFFFh without the two BIOS lines turns upper memory off ([the log](../playtest/logs/2026-11-25-dosbox-x-upper-memory.md)) |
| `[sdl] autolock=true`, `middle_unlock=none`, `clip_mouse_button=none`, `autolock_feedback=none` | the middle button unlocks the mouse and the right one is DOSBox-X's clipboard: no map drag |
| `[sdl] mouse_wheel_key=0` | each turn of the mouse wheel is an up or down arrow key to the game (DOSBox-X's default, -1): the wheel walked the party, in both games (2026-11-29) |
| `[sdl] sensitivity=N,N` (100 over the window's scale, across and down) | one number alone is across only: in a Triple window the pointer went three times too fast down the screen (60 of the hand's pixels moved it 48 game pixels; 16 on 0.74 and with both) |
| `[render] doublescan=false`, `aspect=true` | the 320x200 mode handed on as 640x400: a window twice the size asked for |
| `[sdl] showmenu=false`, and `-nomenu` | DOSBox-X's menu bar makes the window taller than the picture |
| `[dosbox] quit warning=false`, `fastbioslogo=true`, `startbanner=false`; `-fastlaunch`, `-nopromptfolder` | a question at closing, a logo and a banner at the start, a question about the working folder |
| `[dos] log console=true` | (kept for the crash report: DOS's own text, "DSCLOG loaded.", goes to `dosbox-x.log`) |

`UMBPLUS.COM` runs in the autoexec as on 0.74 and changes nothing (the upper memory chain isn't
0.74's; DOSBox-X's block already starts lower, at CC00h, after the VGA BIOS, C000h-C3FFh, and
DOS's own tables, C400h-CBFFh, and ends at FBFFh: 192 KB, where 0.74's D000h-EFFFh is 128 KB).
Moving DOS's tables out of upper memory (`kernel allocation in umb=false`, `private area in
umb=false`) would add 32 KB there but take 32 KB of conventional memory; `umb start` can't go
below them.

**DOSBox-X in the release.** `.github/workflows/release.yml` downloads DOSBox-X's own 64-bit
Windows build of `DOSBOX_X_VERSION` (`dosbox-x-vsbuild-win64-VERSION-portable.zip` from its GitHub
release; `DOSBOX_X_SHA256`, when set, is checked: it holds that zip's) and adds `dosbox-x.exe`, `COPYING.txt` (GPL 2),
its `README.txt` and a `SOURCE.txt` of its own to the zip's `dosbox-x` folder. DOSBox-X's source
archive of the same tag goes beside the zip as an asset of the release, so the source is offered
from the same place as the program (GPL 2, section 3). Nothing of DOSBox-X is in this repository
(`dosbox-x/` is in `.gitignore`: the Loader's work folder). Linux has no DOSBox-X build of its
own (its project ships a Flatpak) and macOS's is unsigned, so neither comes with the mod.
The step is `.github/scripts/add_dosbox_x.py`. The **Test package** workflow
(`.github/workflows/test-package.yml`) runs it too, on every pull request and by hand on any branch, so a
tester downloads what a release would give: the run's artifact `Obsidian-Edition-test-BRANCH-COMMIT` (the
PR's Checks tab, Test package, Summary, Artifacts) is the unpacked zip with DOSBox-X in its `dosbox-x`
folder, and `dosbox-x-source-VERSION` is the run's other artifact.

**The Options tab's other settings on this engine.**

*Game speed* (`dosboxx.SPEEDS`; the `cycles` setting's three values name the choice, not
DOSBox-X's cycles). DOSBox-X does less with the same cycles than 0.74, and each core needs its
own number: each was chosen to match 0.74's pictures a second, steps run and lost, and walking speed,
measured with `playtest/framerate.py 20` in the slave pens (`pens-after-arena`), the whole party
walking, everything on, both engines in one session ([the engine's
log](../playtest/logs/2026-11-19-dosbox-x-engine.md) has the table, 7,000 to 44,000 cycles on each core).

So: **As the game ships** is `core=normal`, `cycles=fixed 8000` (0.74's `core=auto` runs this game on its
normal core at GOG's 7,000); **Faster** `core=dynamic`, 22,000; **Fastest** `core=dynamic`,
42,000. `dynamic` is DOSBox-X's dynamic core for the computer it runs on: `dynamic_x86` here; on
an ARM computer (an Apple Silicon Mac) it is `dynamic_rec`, which did more per cycle in the
experiment (165 map units a second at 45,000 against 151), so the numbers would want measuring
there. The BIOS clock and the game's clock kept real time in every run.

*The game window and the picture* (`dosboxx.display`; `launch.picture` decides which picture the
window has, as for 0.74):

| Game window | Plain | Scanlines, TV | Sharp |
|---|---|---|---|
| Single | `output=surface`, `scaler=none` | plain | plain |
| Double | `output=surface`, `scaler=normal2x` | `output=surface`, `scaler=scan2x`, `tv2x` | `output=openglnb`, `windowresolution=640x480`, `scaler=none` |
| Triple | `output=openglnb`, `windowresolution=960x720`, `scaler=normal3x` | `output=surface`, `scaler=scan3x`, `tv3x` | `output=openglnb`, `windowresolution=960x720`, `scaler=none` |
| Quadruple | `output=openglnb`, `windowresolution=1280x960`, `scaler=normal4x` | `output=openglnb`, `windowresolution=1280x960`, `scaler=scan2x`, `tv2x` | `output=openglnb`, `windowresolution=1280x960`, `scaler=none` |
| Full screen | `fullscreen=true`, `fullresolution=desktop`, `output=opengl`, `scaler=normal3x` | the same with `scan3x`, `tv3x` | the same with `output=openglnb`, `scaler=none` |

- Seen (Xvfb, Mesa's software OpenGL 4.5): every window opens at its size with every picture;
  Scanlines and TV draw as on 0.74; Sharp is hard-edged.
- **`normal3x` and `normal4x` on the surface output drew an empty grey window** with this game
  (`normal2x`, `scan3x` and `tv3x` draw there), so Plain at Triple and Quadruple goes through
  `openglnb`, which stretches the scaler's picture to 4:3 unsmoothed, as 0.74's surface does
  with its line table. Where OpenGL fails DOSBox-X falls back to the surface by itself.
- Quadruple Scanlines and TV are the 2x scaler doubled by `openglnb` (0.74: by `opengl`,
  smoothed), so the dark lines stay whole lines.
- Full screen was seen under a window manager (openbox on Xvfb, a 1280x720 screen): the window
  takes the screen and the picture is 942 pixels wide, as in the 960x720 window: 4:3, black at
  the sides. Without a window manager (bare Xvfb) SDL2 switches to full screen in name only.
  Plain is smoothed there (`opengl`), as GOG's own full screen is.
- Not offered yet: `output=openglpp` (pixel-perfect: whole multiples only, so 4:3 just at
  1600x1200, 5x6; at 960x720 it draws 960x600), which fits none of the four windows, and
  `glshader=` (CRT shaders: files that come with DOSBox-X's packages, not with every build). Both
  want a setting of their own.
- Full screen is switched while playing with DOSBox-X's host key and F (F12, on Windows F11);
  the window's status line shows the change.

*The music device* (`dosboxx.midi_lines`, from `midi_device` and `soundfont`):

| Chosen | Written |
|---|---|
| a device number (Windows' MIDI outputs, as `midiout.devices` lists them) | `mididevice=win32`, `midiconfig=N` |
| an ALSA port (`128:0`) | `mididevice=alsa`, `midiconfig=128:0` |
| the default, and a soundfont file that is there | `mididevice=synth`, `midiconfig=FILE` |
| the default, no soundfont | `mididevice=default` |

DOSBox-X has FluidSynth twice. `mididevice=synth` plays into DOSBox-X's own mixer beside the
Sound Blaster, so the music needs nothing outside DOSBox-X and is in DOSBox-X's own recordings;
`mididevice=fluidsynth` (with `fluid.soundfont`) plays through FluidSynth's own sound driver
instead, which found no PulseAudio here and left the game silent (the experiment;
playtest/logs/2026-11-21-dosbox-x-unchecked.md). The Loader writes `synth`. MT-32 (`mididevice=mt32`, which needs the Roland ROMs) is not
written for any setting.

**Windows and macOS.** On Windows both games have been played under DOSBox-X, Shattered Lands
under the one that comes with the mod (the wheel and combat log fixes, #366 and #373, came from
those plays). On macOS the code is written and unit-tested, not run. What the code does there, from DOSBox-X's source
(`src/hardware/memory.cpp`, 2026.10.01):

- *Windows.* DOSBox-X opens the memory file with `CreateFile` (read and write, sharing
  `FILE_SHARE_READ | FILE_SHARE_WRITE`, not delete), cuts it to nothing, sets its size, marks it
  sparse, and maps it with `CreateFileMapping` **with no name**: another program can't open the
  mapping, only the file. Python's `os.open` shares read and write, so the open succeeds. There
  is no `pread` on Windows, and Windows doesn't promise that `ReadFile`/`WriteFile` agree with a
  mapped view; it does promise that views of one local file agree, whichever mapping object they
  come from. So `FileMemory` maps the file itself there (`mmap`). While the Loader holds its
  mapping the file can't be cut (`ERROR_USER_MAPPED_FILE`): a DOSBox-X started again would get
  no memory file, so the Loader drops the mapping when the game ends and removes the file before
  each start (a start is refused, with the reason, if it can't). The game is held still for the
  item gate with `NtSuspendProcess` on a handle opened by pid. `-version` isn't run there. The
  configuration is written in the ANSI code page, as for 0.74 (`conf_encoding`): untried.
- *macOS.* The same code as Linux (`mmap` of the file, `MAP_SHARED`; the Loader reads with
  `pread`). No `/dev/shm`: the file goes in the temp folder, on disk, where the system writes
  changed pages back now and then. The process list comes from `ps` (no `/proc`), and a stop
  signal is taken as done. The Loader has never run on macOS with either engine.
- `playtest/dosboxx_memtest.py` checks the file's half of this on any system without the game
  ([the kit's tools](../playtest/TOOLS.md)).

Tests: `tests/test_dosboxx.py` (the engine setting, the version read three ways and refused when
old, the memory file's name and folder, every line of the configuration for each window, picture,
speed, music device and soundfont, the start with a stand-in program: the lock file's memory
line, the file removed at the end, a killed DOSBox-X's lines), `tests/test_filememory.py` (the
file as guest memory both ways, `pread` and mapped; a cut file and a closed DOSBox-X as
`ProcessError`; holding the process still by pid; `connect`'s choice among a DOSBox, a DOSBox-X
and the Loader's own game), `tests/test_viewer_options.py` (the Engine section: chosen, saved,
an old program refused, the soundfont, Restore defaults).

### Dark Sun Recompiled's settings

What the Loader hands [Dark Sun Recompiled](RECOMPILED.md) when it is the engine.

*The GUS patches* (`gus_patches`, `launch.GUS_SETTING`): a folder or a TiMidity `.cfg` file, for
Dark Sun Recompiled only. When it is there, `launch.recompiled_env` starts the program with it as
`DS_GUS_PATCHES` (darksun-recompiled's `runtime/gus.c`: a stand-in for Gravis's UltraMID behind
the game's own GUS music driver, playing from those patches); with none the program's own
`dsun.ini` (`guspatches=`) decides. The program plays Shattered Lands' music from the first that works
of the MT-32 ROMs, the GUS patches and the FM music (darksun-recompiled's `runtime/audio.c`). DOSBox and
DOSBox-X are not given it.

*The Dark Sun Recompiled section* (the Options tab, both games; `launch.recompiled_switches_env`, its settings
`launch.WIDE_VIEW_SETTING` and the rest): the switches only the recompiled program reads, passed as its
environment: Wide view off `DS_WIDE=0`, Smooth scrolling off `DS_WIDE_GLIDE=0`, Full color light off `DS_WIDE_LIGHT=0`,
Lighter map in Wake of the Ravager off `DS_WIDE_LIFT=0`, Richer map colors off `DS_WIDE_RICH=0`, Moving shadows off `DS_WIDE_SUN=0`, Lifelike light off `DS_WIDE_RELIEF=0`, Map zoom at the start
`DS_WIDE_ZOOM` (2-5), Wake of the Ravager's map edge `DS_RAV_RIM_HZ` (20 or 15), Show FPS `DS_FPS=1 since T`
(T the time its box was last clicked, `launch.FPS_SINCE`: F12's choice in the game goes over it until the next click, and a box
clicked off again passes `0 since T`), MT-32 ROMs `DS_MT32_ROMS` (a
folder that is there), Full log `DS_LOG=full`, and the GUS patches above. A switch left at its default passes
nothing, and the program goes by a variable set by hand, else by its own settings. Only some of them are in
its `dsun.ini`: `fps=1`, `mt32roms=`, `guspatches=`, `log=full` and the last zoom (`zoom=`). The wide view, smooth
scrolling and the map edge's rate have only built-in defaults (darksun-recompiled's `runtime/main.c` and
`runtime/wide.c`). `recompiled_window_env` then sizes the
window from the wide view's choice (off: the Game window's 4:3 sizes). Tests: `tests/test_launch.py`,
`tests/test_viewer_options.py`.

*Build both* (`launch.build_both_env`, `BUILD_OTHER_EXIT`): when the Loader finds the other game (and, for Wake of
the Ravager as the other, the program has its mod built in), it starts the program with `DS_LOADER_BUILD_BOTH=1`,
and the program's build question offers **Build both** (darksun-recompiled's build question). The program then
builds the game it was started with and ends with code 75; only the Loader makes a game's files for the mod, so it
makes the other game's and starts the program on it with `--build-only --build-yes`, then shows its window with
neither game started. Tests: `tests/test_launch.py`.

*The build question first* (`earlystart.py`): a build reads only the patched program and the helper of what a start makes,
so when slow copies are to be made (`early.begin` in `launch.prepare_patched_game` and `launch._prepare_wotr`), Dark Sun
Recompiled is started as soon as its program is written, and asks and builds beside their making. It starts no game until `launch._run`
says that the files are ready. `DS_LOADER_START` in its environment is `<the Loader's process>:<a file>`, whose one byte
is `?`, then `R` (ready) or `F` (they can't be made, or the window was closed: the question closes, a build is let
finish, no game starts). The program notices the Loader's end by itself. To the locks and the saves no game runs before
`R`. A word that can't be put there (the file is made again if it went) ends the program. A program without that variable's name
in it (0.3.0 and older) is started after the files.

*Nothing of the player's is touched before the answer.* The start also changes the player's own files for the mod: saves
brought to a folder of their own, Wake's sheets widened, the transfer's objects beside the saves, the roster's volumes, area
numbers. All of that comes after `early.wanted()`, which starts the program if it isn't up and waits for its answer in
`<the file>-answer`: `G` (the game will be played) or `N` (Build both, a build alone). `N`, or the program's end (Not now), and
none of it is done. Put any new write of that kind after `early.wanted()`. Tests: `tests/test_early_start.py`.

### Both games needed

The mod starts only with both games on the computer, whichever is started (Daaki, 2026-12-26). `bothgames.go_on` is
asked before every start, beside `oldrecompiled.go_on`: the window's Play buttons (`viewer._start`), `launch` and
`play`. It looks for the other game (`bothgames.missing`): the folder in the settings (`game_dir`, `wotr_dir`), one
beside the game being started, GOG's and Steam's usual folders (`launch.candidate_dirs`, `wotrart.folders_beside`), then
the folder Dark Sun Recompiled names in `DS_OTHER_GAME`. In each, and in one a player chooses, `bothgames.folder_in`
looks in the folder itself, further down where Steam has the game, and in the folders in it. Any copy counts, as only its files are read, but a whole one
(`bothgames.whole`): DSUN.EXE and RESOURCE.GFF with SEGOBJEX.GFF (Shattered Lands) or OBJEX.GFF (Wake of the Ravager),
files with their names in any case, and each archive one that `gff.py` can read with pictures listed in it
(`gff.pictures_in`), so not what a move or a copy that stopped left behind (darksun-recompiled #387, #1697, #1706, #1729).
When in doubt a copy counts: one wrongly refused keeps out a player who has both games. Of two files whose names differ
by their case, `files.find_file` gives the one worth most, here and to all the rest of the Loader (#1730). Dark Sun
Recompiled has the same rule (`runtime/game_files.c`), and both are tested on the cases in `tests/whole_copies.py`, the
same file in both repositories. Playing Wake of the Ravager still needs GOG's DSUN.EXE (`ravager.is_wotr_dir`).

Not found, the player is asked for the folder (`bothgames.ask`), and it is remembered. With none chosen nothing is
started or written. `launch` then ends with code 0: Dark Sun Recompiled takes any other early end for a Loader that
can't run, and would start the mod without it. What Wake of the Ravager falls back on without Shattered
Lands' files stays, for a folder that is known but can't be read (`tests/test_wake_alone.py`). Tests:
`tests/test_bothgames.py`.

## Whose a save is, and who may change it

A save here is any `.SAV` file or the roster, `CHARSAVE.GFF` (`ownsaves.is_save`). These rules hold
wherever the Loader writes, replaces, moves or deletes one. A change to any of that code is checked
against them, and `tests/test_save_guards.py`, `tests/test_saves_kept.py` and `tests/test_saves_looks.py` have a
test for each: take a guard out and one of them must fail.

Four reviews in one day (2026-12-26) each found new ways to lose a save, most of them in code that decided
which of two saves could go. So the first rule is to decide as little as possible: **where both can be kept,
keep both.** Nothing is deleted because of a date, a name, a path, a note or a number, for each of those can be
wrong: a save unpacked from a backup has today's date, a disk fills between the save and the note about it.

1. **A save belongs to the folder it is really in.** For a link (a slot, or a whole `cloud_saves`, kept in
   a synced folder or led into another game) that is the folder the link leads to, not the one the
   link is in. The same path, the same name and even the same bytes prove nothing: another disk can
   have the drive's letter, and two copies of a game can share a save.
2. **A folder is known by a mark in that very folder.** An area test writes one, named after the test,
   in each folder its saves are really in: the game's, `cloud_saves`, a folder of the saves' own, and
   the ones linked slots lead to. The mark of the folder above says nothing of the one inside it.
   The system's own number for a folder won't do: ext4 gives a deleted folder's to the next one made.
   The mark is asked wherever a save is taken for the player's: before it is copied to `Named saves`, before it is brought to a
   folder of the saves' own, and before anything is put in a slot or a roster (`areatest.players`, `leave_alone`).
3. **Nothing changes a save without the lock of the folder it is really in** (`folderlock.places`; a
   `cloud_saves` has its own, beside the game folder's): no other Loader and no other Loader's game has
   it. Where the saves can be changed and no lock can be made, the start or the change is refused and
   says what to do. Where nothing can be changed, there is nothing to guard and no lock
   ([what a lock promises](#what-a-lock-promises)).
4. **Nothing is lost by a replacement.** What is in the way is copied whole to another file, and flushed to
   the disk, before it is replaced or deleted. A file that the slot itself leads to is no such copy (`ownsaves.copy_of`). The new file is made ready beside it first, then the
   folder's mark and the old file are looked at once more, and only the renaming is left
   (`gff.write_save`). That look is repeated before every try: Windows can refuse a renaming for a moment,
   and a game can save in it. A file that changed meanwhile stops the work. The renaming swaps the two files in one
   step (`gff._swap`: `renameat2`, `renamex_np`, `ReplaceFileW`), and the old one is deleted only if it is still what
   was looked at. A save that came in the last instant goes back in its place, or stays beside it as
   `SAVE01.SAV.kept-1` where it can't, and the message names it. (A drive without such a step has the look alone. So
   has a program that writes on in a file it had open, on Linux and macOS: the lock is the guard there.) Where there was nothing, the
   renaming itself refuses to write over anything (`gff.write_new`), however the name is spelt. (On a drive with
   neither such a renaming nor hard links, the name is claimed with an empty file first: an empty
   file that this Loader has seen stay so for five seconds is no save, and any other is a save the game has just
   begun to write.) Only a change that keeps all a save has, such as its two volume bytes, needs no copy.
5. **A save is copied, or replaced, only when it is finished** (`ownsaves.finished`; `ownsaves.settled` waits once
   for many, and gives each its two seconds from its own first look, for a slow drive needs longer than that to read them all): the same at two looks two seconds apart, whatever its date says (a shared drive's clock can be wrong,
   and this computer's may just have been put right), the same before and after the reading, and, to be brought to another folder, whole: everything its own index names is in the
   file (`gff.read_gff`). Another Loader's game may be saving there, or have stopped half way. The same goes for a file the player
   picks (**Put a save in a slot**): what keeps a synced folder up to date may be writing it. One left out because it kept
   changing, was cut off or is an area test's is told to the player, each with what to do (`ownsaves.not_brought`).
6. **A look that fails is no "nothing there".** Only "no such file", said twice, says that a save, a folder or a
   `cloud_saves` isn't there; any other error stops the work (`look.py`, which `files.find_file`'s and
   `ownsaves.folder`'s `sure` use).
   `os.path.exists`, `isfile` and, in newer Pythons, pathlib's own answer no to every error, so nothing about a
   save is decided by them (`test_saves_looks.NoGuesses` reads the modules for them, and lists the few that decide nothing). A link to a place that isn't there now is no "nothing" either: its drive may be back in
   a moment. Nothing is written through such a link (`look.away` says what to do): the empty folder that its drive leaves would take the
   save, and hide it once the drive is back.
7. **In doubt, nothing is touched.** One folder or slot in doubt and none of the saves are put back.
   The kept ones stay where they are, laid out by name for the player, who is told on every start.
8. **A change is whole or not there** (`gff.write_atomic`: a temporary file, flushed, then put in
   place, unless it was changed meanwhile). `gff.write_save` follows a link, so only code that has checked where it leads uses it.
   A disk that says it couldn't write the folder is a failure too (`gff.flush_folder`): nothing is deleted
   on the strength of a file that may be gone tomorrow, and a copy found there from a try that failed counts once
   its folder is written. A system that can't flush folders is none.
9. **The clock decides nothing alone.** It can have been wrong, and be put right between two saves. So the Loader notes the order in
   which it saw the quick saves made, in `quick-saves.json` beside them: each slot and its save's SHA-256, the last one made at the end
   (`quicksave._by_age`). F5 never writes over the one before it while there is another, and F9 opens the last. A save that isn't
   in the note, made by hand on the QUICK page or on another computer, came after it and counts as newer; only among such saves does the
   date decide. An area test notes nothing, as its saves don't stay.
   The order changes only on proof. A note that can't be read, or is damaged, is no empty one: the Loader goes on with the order it last read or wrote,
   and if it never read one, F5 fills a free slot or makes no save. A save that can't be read as the note is written, or is away at that moment, keeps its place. The note goes
   along when saves are brought to a folder of their own (`brought`) and when the Loader makes one wider (`rewritten`), written before the saves.
   Two notes joined there keep each its own order. A copy brought before has its place in both (`ownsaves.copied_from` tells it, made wider or
   not), so a save made in the game folder after it comes after it, whatever the clock said (#1858). Which of the saves made in the one folder
   goes before which of those made in the other only their dates can say, so a wrong clock can put the brought ones too early or too late among
   those, but never the newest of a note before the others in it. Copies that were brought before there was a note are noted then too.
   While a save can't be read (a synced folder off line: it is only in the cloud), the newest of those that can isn't written over
   either: with one alone left to read, F5 makes no save and says why.
   A quick save that failed isn't a whole save: F9 passes it by, the next F5 takes its slot first, and the player is told. It is known by
   its bytes and date, so a save made in that slot since is a good one. One that can be read all the same is noted as the oldest, for a Loader started later. A slot that can't be written, or that the game
   couldn't write over, is passed over for the next, but a good save is written over only while no free slot can be.
10. **A running game's saves are where that game says.** Nothing that writes in them, or picks a slot to write over, goes by the Options
   tab while a game runs: `folderlock.played_from` (`DiceLog.played`), `launch.running_dir`. Where nothing says, no quick save is made.
   Nor by which folders are on the disk by now (#1806): a program that syncs may bring `cloud_saves` back once DOSBox runs
   without it, or take the mounted one away. `namedsaves.saves_dir` gives the folder that the game was started with, and where
   that one isn't there, nothing is written and no slot chosen.
11. **A look changes nothing.** What only reads (a question to the player, the dice log) copies no save and
   takes no lock: `ownsaves.roster`, not `ravtransfer.roster_file`.

What they don't cover: the game's own writes, a Loader from before 3.0.0 and the game's own shortcut
(neither knows the lock), the instant of a renaming or a deletion itself, and one synced folder used on
two computers at once (a lock is one computer's). The game writes over a save in place, so one stopped half way
for more than two seconds can have a whole index and part of its old contents: the Loader can't tell it from a
whole save, and copies it. In Named saves that loses nothing. A copy in a folder of the saves' own, or one from `cloud_saves` in the sequel's
folder, is made again at the next start that finds the file finished (`ownsaves._copied_again`). A save that the player puts in a slot stays
as it was read until they put it there again. Where the system can't lock files at all, the lock's
file says who runs, and two Loaders started in the same instant could both go on.

The game writes in place, so a save that is one file under two names (a hard link, which a tool that looks for files
alike may make) changes under both. No area test starts on one, and a copy in Named saves that is one file with
another doesn't count as a copy.

### What a lock promises

Both locks, `game.lock` in the Loader's folder and `obsidian-edition.lock` beside the saves, are taken,
written and let go by the same code (`launch.take_lock`, `write_lock`, `unsure_lock`, `drop_lock`).
`tests/test_lock_promise.py` has a test for each line; `tests/test_lock_attacks.py` has the states of a
player's folders that once got around them.

1. **While a Loader holds a lock, or a game one started runs, no other Loader gets it.** The first
   part is the system's lock on the open file. The second is what the file says, as the game outlives
   its Loader's lock. The words are read through the held file; where they can't be read, the start is
   refused and they stay (#1764, `launch.lock_text`). The game is known by its number and by when it
   began (`folderlock.same_process`), not by its program's name: a script may have started it. Where that couldn't be
   told, `?` is written, and it counts as running for as long as its number is in use.
2. **A game the Loader starts never runs unrecorded** (#1751). The file has its full size (`RECORD`) from the
   moment it is taken, so naming the game needs no more room on the disk; one that can't be written refuses
   the start. Just before the program runs (`launch._may_run`), its first byte becomes `?` (`UNSURE`). Once the
   game is named, that byte is put right, last of all. If the disk fails or the Loader is killed in between, the
   mark stays. A marked file is taken by nobody, and the player is told what to do.
   This rests on the mark: `note_game` and `folderlock.note` alone, on a disk that takes nothing more, leave the
   old words. So only `launch._run` starts a game, and it marks first. A game that couldn't be named is tried
   once more as the lock is let go. Before the mark, and where no game runs, the words are written in one
   piece without it, so a Loader stopped there keeps nobody out.
3. **Nothing is written in a file that isn't the Loader's** (#1756, #1767). It must be blank, or all of it be
   what a Loader writes (`launch._ours`, `folderlock._ours`: every line, every word of the JSON and its kind).
   A later version's may say more, and both versions may be on one computer: other lines in `game.lock`, a word in small letters
   and what follows it, before the `holder` line, and other words in the JSON are passed over. So a later version may add
   to them, and must keep all that is there.
   That is looked at before its permissions or its words are changed; one that can't be read is left as it is.
   One with a second name (a game's folder copied with hard links) isn't written in either: a new file takes its
   place under this name, and the other name keeps the old one.
4. **Letting go touches the open file only** (#1758). It is emptied, never deleted: at its path there may be
   another folder's by now. So an empty lock file stays in the folder, and does nothing.
5. **A lock is on the folder that is there now.** Before one already held is counted on, by a new start
   (`hold_game`, #1766, and `folderlock.hold`) or a change of a save (`folderlock.held`), the Loader looks
   whether the path still leads to its file (`launch.still_there`). If not, it takes the new folder's, with its own
   game that still runs. Just before the game's program runs, everything is asked again (`folderlock.ready`): which
   folders have saves, where linked ones lead, and that each lock is held and still there. If anything changed since
   the start began, nothing runs. While the game runs and its Loader is open, the locks are looked at every two
   seconds (`launch.keep_locks`): a file that was deleted, or whose folder was replaced, is made anew, and a slot
   led into another folder since gets that one's lock. The file made anew names the game in its first write, and one that
   couldn't be written is written at a later look (`launch.still_said`). A file in its place that can't be opened is told
   from this Loader's own by the system's number for it. Where a lock can't be had (another Loader has it for a
   moment, the disk is full), the player is told, and it is tried again for as long as the game runs, at most 16 seconds
   apart. The window looks from its own loop. The commands without a window, which may wait for the game's memory or
   for a click, look from a thread of its own (`launch.locks_kept`), and `play` tells the player in a box that nothing waits
   for. `dicelog` holds nothing while it waits for a game. The held locks are changed by one thread at a time (`folderlock.BUSY`).
   A Loader that follows a running game it didn't start (`folderlock.follow`) takes the locks of the folder that game
   plays in, as a start does, and looks after them in the same way. Which folder that is, `folderlock.played_from` says,
   and the quick saves ask it too: this mod folder's `game.lock`, else that of the mod folder the emulator's command line
   leads to (each game a Loader starts has its own there), else a game folder on the command line. The file may name the
   script that started the emulator (`process.parents`). It says the engine too (`launch.ENGINE_LINE`), and with it
   the `cloud_saves` that DOSBox was given to mount, or the folder RecompLauncher keeps the saves in: while a game runs,
   `ownsaves.folder`, `namedsaves.saves_dir` and `launch.saves_overlay` go by that, never by this Loader's own environment or by
   what is on the disk by then. A Loader before 3.0.0 says no engine and no folder (`launch.game_there`): its Dark Sun
   Recompiled has the game's folder on its command line and the saves in it; of its DOSBox only the engine is known, by the
   program's name. The folders on the
   Options tab aren't asked: a player may have two copies of a game. Where nothing says it, the player is told that this
   game's saves aren't guarded.
6. **In doubt, the saves can be changed** (#1752), and in doubt something is there. Only a plain refusal from the
   system, for the folder and for each save in it, tried for writing alone, says that they can't be changed
   (`launch._can_change`). A folder that can't be listed is refused. "Not there" counts only where the system says so
   twice (`look.py`); any other failure stops the start. That a drive can't lock files at all is believed after ten
   tries (`launch._locked`), and the files' words then say who runs. Whoever writes them reads them back half a
   second later (`launch.still_first`) and once more just before the program runs (`launch.still_ours`). While the game
   runs they are compared at every look, on every drive (`launch.written_over`): words another program emptied or put
   back are written again, and the player is told of another Loader's, or of a file that is no longer a Loader's. Those
   are left as they are, also as the lock is let go (`launch.anothers`).
7. **A game writes in no save that has a second name** (#1765). A lock guards a folder, and a hard link is the same
   file in another one. The game writes in a save where it is, so another game's save or a kept copy changed with
   it. Once the locks are held, and again just before the program runs, each such save is made a file of its own,
   with its bytes and its date; the other name keeps the old file (`folderlock._part_saves`). Where that can't be
   done, there is no start. The Loader's own changes put a new file in a save's place (`gff.write_save`), which
   parts it too.

What the rules above don't cover, the locks don't either. What else no lock file can do, and why:

- **A change in the instant between the last look and the program's first step.** The system has no way to do
  both as one. The same goes for a folder replaced, a lock file deleted or a slot led elsewhere while the game runs:
  another Loader could start in the seconds before the next look. That one's start is told to the player; it can't be
  taken back.
- **A lock file deleted, or its folder replaced, once the Loader has closed and only its game runs.** Nobody is there to
  make it anew until a Loader is opened again.
- **A game that a Loader follows and that no `game.lock` names any more** (deleted while no Loader was open), or that an
  older Loader or the player started, with no game folder in its emulator's command line. The player is told.
- **A save joined to another one by some program while the game runs.** The game would have to part them itself.
- **A program given as DOSBox-X that starts the game and ends at once,** or hands it to another program that is
  running already. The Loader knows the program it started, and what that one starts itself, no more. One that waits for the
  game, as Flatpak's does, is fine.
- **A game started in another container** (its own process numbers), once its Loader has closed: nobody outside can
  see whether it runs. It counts as running, and the player is told what to do if it has ended. So is a Loader that
  was killed there, on a drive that can't lock files.
- **Two computers on one game folder** (a network drive, a synced folder). While the first one's Loader is open, a drive that
  passes locks on keeps the second out. Once it has closed, or where the drive passes none on, only the words are left, and
  a process number says nothing on another computer: the second starts. The words could name the computer, but
  then a game that ended with no Loader open would lock every other computer out until the player moves the file, in a
  setup where taking turns is the usual thing. So play on one computer at a time.
- **Two Loaders at once on a drive that can't lock files,** where one of them stands still between its look and its
  writing until the other's game runs: for half a second and all the time that one's game files take to make.

### An area test, step by step

`areatest.py`. The end of a test and a later start put the saves back by the same code
(`_bring_back`); only the message differs.

| Step | If it stops here, or a write fails here | What the next start does |
|---|---|---|
| the game's files made, locks held | the test hasn't started; the saves are the player's | nothing |
| the slots looked at: with one that leads to a file that isn't there, or a save that has a second name (a hard link), no test starts. Then each folder marked, "not begun" at the mark's end | the test doesn't start and says why; the saves are untouched. A mark can be left behind, or the file it was being written in, and does nothing: only a mark's whole name counts, and one that says "not begun" is of no test while its copy of the mod has no list with the mark's number, even if that copy is deleted later | nothing |
| each save copied to `area-test-saves/N.sav`, then the marks and the saves looked at again | the same | nothing: with no list, the copies count for nothing. The next test moves them to `from-an-earlier-test-N` |
| `saves.json`, the list, written last, and all read back as the end will read it; then "not begun" taken off the marks | the same: a copy that can't be read back, or a mark that can't be finished, takes the list away again | from here on the list is there: puts back (nothing differs yet). A mark that still says "not begun" counts too, so another copy of the mod tells the player |
| the game started and played | the test's saves are in the slots, the player's in `area-test-saves` | puts back |
| put back: every folder and link looked at, the locks taken, all looked at again | nothing changed | puts back, or says why not. While the saves in a folder with this test's mark can't be put back, **the game doesn't start from it** (`unfinished`): what is saved there now would go with the test's. The player is told what is in the way, and that moving `area-test-saves` goes on without them. Another copy of the game, with no mark, starts |
| each save in the way copied to `made-in-test`, then replaced or deleted | some saves are back, the others wait; what was in the way is in `made-in-test` | puts back the rest |
| all compared with the list | all are back, the list still waits | finds nothing to change, and goes on from here |
| `saves-are-back` written, with the list's digest: from now on the list doesn't count, even if a virus scanner holds it open (`pending`) | the same: with neither that written nor the list deleted, the player is told and **no game starts** (`all_back`), for its saves would be taken for the test's | goes on from here |
| the marks deleted, then the copies, the list and last `saves-are-back` (`_tidy`), which names the marks | all are back; what is left does nothing. While a mark can't be deleted, or its folder isn't there (a drive that is off), `saves-are-back` stays too, and the next test's takes its marks over | deletes the rest |

What is found as the saves are to be put back:

| Found | Done |
|---|---|
| the tested folder, with its mark | put back |
| the same saves as before the test and no others, in a folder with the mark | nothing to write: done |
| the same saves in a folder without the mark | as for another game's: it can be a copy made before the test, and the tested game still waits for its own |
| the folder gone, and the game the Loader finds now has the mark | put back there: the game was moved |
| the folder gone, no mark found | waits, and says so |
| another game's folder, or another `cloud_saves`, at the old place (no mark) | left alone; laid out in `from-before` |
| the list says the folder couldn't take a mark (nothing there could be changed) | done if nothing differs, else left alone |
| a slot that is a link: to the file it led to as the test began, in a folder with the mark | put back through it |
| a slot that is a link to anywhere else, or a new link | left alone; laid out in `from-before` |
| two slots that lead to one file | the file is put back once; a slot deleted in the test comes back as a file of its own |
| a slot that was a link and is a file now, or is gone | the save is put back in the slot, as a file, and in the file the link led to where that one's folder has the mark: the game may have saved through the link before |
| a folder, or one a slot leads to, in use by another Loader or its game | waits, and says who has it |
| a list without marks, from a copy of the mod made before 26 December 2026 (#1727); no release has such a list | left alone; laid out in `from-before`, till the player deletes the list |
| a list that isn't as it was written (its own digest says so), or names a slot twice | nothing changed, and said |
| a copy that is damaged or gone | nothing changed; the player is told which, and the others are laid out in `from-before` |
| a file in `from-before` that isn't one of the kept saves' copies: the player put it there | stays, as `1-SAVE01.SAV` where a copy needs its name; only the copies are deleted (by their SHA-256) once the saves are back |
| a save in the way that another program is writing | waited for; if it goes on, nothing changed, and said |
| `area-test-saves` a link to a drive that is off | counts as saves that wait: said, and no test starts |
| a folder with the mark of another copy of the mod | no test starts there, no save of it goes to `Named saves` or to a folder of the saves' own, nothing is put in its slots or roster, and each start says where the player's own saves are |
| a mark that names another folder, but has the number of this copy's own list | this copy's: the mod's folder was moved or given another name |

### Every place that writes a save

| Where | What it writes | By which rules |
|---|---|---|
| `areatest.py` | the tested game's saves, put back | all of them, above |
| `namedsaves.restore` | a save put in a slot by the player | the file picked read once it is finished; lock; refused while an area test has the slot's folder, or the one it leads to (`areatest.leave_alone`); the slot's save waited for if the game is writing it, and kept first in `Earlier saves`; refused where the slot leads to a drive that is off |
| `namedsaves.sync` | only the copies in `Named saves`, never the game's | nothing there is written over or deleted, so it needs no lock and needn't know whose a copy is: a slot's other copies are moved to `Earlier saves`, each under a name claimed for it, and the new one goes in where there is nothing. (Where `Earlier saves` leads to another drive, it is written there whole first.) A save that couldn't be copied, twice in a row, is named in the Loader's status line. Only a second copy of the same bytes is deleted, and only while one with a lower name has them. An area test's saves are left out, by the marks of the slot's folder and of the one it leads to, asked again just before the copy goes in (`areatest.players`); another copy of the mod's test is told |
| `ownsaves.bring`, `bring_cloud` | saves copied to a folder that lacks them | under the start's locks; finished, whole ones only (the others wait for a later start), none of an area test, asked before they are read and again just before each goes in, with the file read once more; never over a save that is there (but its own copy, below), nor one that came meanwhile, in small letters too. One the player deleted in Dark Sun Recompiled stays deleted: its note, `NAME.deleted`, has the size, the time and the CRC-32 of the game folder's file, and the time counts only where a note has no CRC-32 (a build of 0.3.0 from before 26 December 2026). A note that says anything else counts for nothing. Shattered Lands' `cloud_saves` is read with the game folder, as either can have the later game (DOSBox plays from the one, Dark Sun Recompiled from the other): of two saves for one slot the newer is copied and the other named (`OLDER`); while one of them can't be read yet, neither. `cloud-saves.json` notes the one of `cloud_saves`, copied or left out, so it isn't brought again once the player takes it out. **Copied again** (`_copied_again`, #1814): `copied-saves.json` notes for each save the file it was copied from, that file's SHA-256 and the copy's own, with one more for each change the Loader makes to the copy (`rewritten`). A file that is gone from there is looked for under the same name in other letters, as the game does on Linux, and so is its `cloud_saves` (#1818). A later start may find that file changed, as after a sync that stopped half way. A copy that is still what the Loader wrote is then replaced in one step, and kept first beside the new one as `NAME.BAK`, `.BAK-2` and on. One the player saved over stays, and the other is named once (`BOTH`). No date decides any of it. While the file is still being written, the copy stays, and the next start tries again (`STILL`). Saves made with other numbers for the player's own maps are named (`areanumbers.mixed`) |
| `ravager.widen_files` | the sequel's saves and roster with the Loader's bigger sheets | under the start's locks; finished ones only: with one still being written the start stops, and none is changed; the file as it was kept first as `NAME.42H`, the last one only |
| `ravtransfer.take_party` | the sequel's roster, asked for by the player | lock; refused while an area test has the roster, or the one that would be brought there; both files read once they are finished; the roster kept before every transfer that goes through, each time under a new name (`CHARSAVE.GFF.BAK`, `.BAK-2` and on), and the player asked before a character is replaced: the question copies nothing, and the transfer stops if the roster has others by then |
| `ravager.share_added` | no save: the items a transfer made (`RAVITEMS.GFF`), without which the sequel's saves and roster have money bags in their place. Kept in the Loader's `dos` folder and beside the saves | under the saves' lock; a damaged one is replaced by the other, and stays beside it as `RAVITEMS.GFF.damaged-1`; where the Loader's own can't be opened, or none that is there can be read, the start stops before a copy of the game's objects is made without them; the two become one with all that either has (`ravitems.joined`: an object keeps its number, a name and a changed item their row where that is free), so two mod folders on one game don't lose each other's; for saves with a folder of their own, the file beside the game folder's is read at each start and never written; where a character or save has items that none of them has, the start says so (`ravtransfer.money_bags`; with the *New items* switch off, nothing of those the switch takes away), and a transfer asks the player first (`without_items`) |
| the game's own quick saves (`quicksave.py` picks the slot) | F5's and the autosave's slot | an empty slot first, then the oldest by rule 9; none while a date that is needed, or the order, can't be read; none where the game's folder can't be told (rule 10); never a slot that leads to another save, or is one file with one |
| `quicksave.py` | `quick-saves.json`, the order the quick saves were made in | no save. One that can't be read or written leaves the order in the Loader's memory. A damaged one is made anew by a Loader that knows the order, never by one that doesn't: that one makes quick saves in free slots only, and a start that has to add to the note stops. Both say to delete it |
| `sfxvolume.set_roster` | two volume bytes and the music bar's top in a roster | under the start's locks; a finished one only. No copy: nothing else in it changes. It keeps its date, by which `ownsaves.bring` takes the newer of two |
| `sfxvolume.start_balanced` | the difficulty byte in Wake of the Ravager's roster, Easy made Balanced | under the start's locks; only while the game has no save in any of its folders. No copy, and it keeps its date, as `set_roster` |
| `areanumbers.leave` | the numbers of the player's own maps, beside the saves | no save, but goes with them. Where the saves get a folder of their own, the numbers beside the game folder's saves are taken in there too (`fetch`), after those that are there already: numbers that can't be read are never given anew, the start is refused and says what to do |

## Reading and writing memory

DOSBox keeps the emulated PC's RAM in one block of its own process memory. The
tool finds that block by looking for the BIOS date string DOSBox writes at
guest address `0xFFFF5` ("01/01/92"), and checks it against the interrupt
table at guest address 0. After that, reading the game's memory is a plain
`ReadProcessMemory` at `block + guest address`. Dark Sun is a 16-bit real-mode
program, so a `segment:offset` address is simply `segment × 16 + offset` in
guest memory. If detection fails on an unusual DOSBox build, you can pass the
block's host address with `--host-base`. `guestmem.py` finds the block, `process.py` reads and
writes the process's memory (and pauses it, for [the item gate](#the-item-gate)), and
`GuestMemory` puts the two together.

**A game in DOSBox-X is read through a file instead** ([the engine](#the-engine-gogs-dosbox-or-dosbox-x)).
DOSBox-X 2025.01.01 and later can keep the emulated PC's RAM in a file (`[dosbox] memory
file=PATH`), which it maps shared: the file is the guest's memory, guest address 0 at offset 0.
`process.FileMemory` is that file behind `ProcessMemory`'s interface (one region, base 0), so
`guestmem.locate` finds it by the same BIOS date and interrupt table and everything above it is
unchanged. No access to DOSBox-X's process is needed: on Linux no root and no
`kernel.yama.ptrace_scope` setting.

- **Linux and macOS: `pread` and `pwrite` on the file, not a mapping.** DOSBox-X cuts the file
  to nothing and makes it again each time it starts (`ftruncate`), and a mapping read at that
  moment would kill the Loader (SIGBUS); a `pread` then comes back short, which `FileMemory`
  raises as a `ProcessError`, as a read of a closed process is. The kernel keeps one copy of a
  file's pages for a mapping and for `read`/`write`, so both sides see each other's bytes at
  once. Windows has no `pread` and makes no such promise: there `FileMemory` maps the file
  (never run here; the owner plays on Windows: [the engine's section](#the-engine-gogs-dosbox-or-dosbox-x)
  has what is known of it, and why a mapping).
- **A file reads on after DOSBox-X has gone**, unchanged for ever, and what the game left in
  memory as it quit is not the game any more. So `FileMemory` is given DOSBox-X's pid and asks
  after it at every read and write (a signal that sends nothing; and every tenth of a second,
  `ALIVE_EVERY`, the fuller `process.process_running`, which also knows a process that has ended
  but not been collected by its parent): once it has gone, the read is a `ProcessError`, as a
  read of a closed process's memory is. The window does not wait for a read: when the DOSBox-X it
  started closes it lets go of the file at once (`Viewer._dosbox_closed`). Before both, a game
  ended by its own QUIT left the Loader connected for 16 seconds, and a quests reading taken
  from the leftover memory was kept (`Journal/quests.json`).
- **The item gate holds the game still by its pid**: `SIGSTOP` and `SIGCONT`
  (`process.stop_process`, waiting until every thread has stopped, as for 0.74); on Windows
  `NtSuspendProcess` on a handle opened for that alone. A signal needs no access to memory, and
  the file takes the Loader's writes while DOSBox-X stands still.
- **Data written is acted on at once; code that has already run may not be**, on a dynamic
  core: the bytes in memory are the new ones and DOSBox goes on running its translation of the
  old. That is as true of 0.74 through process memory (`playtest/codepatch.py`: the helper's
  code and the game's both ran on unchanged there), so nothing the Loader does depends on it;
  the Loader's writes are data (the game's records, DSCLOG's header and tables).
- The playtest kit can name a file outright: `DSLOADER_MEMORY_FILE` (and `DSLOADER_MEMORY_PID`)
  in the environment make every command use it.

The Loader never writes over the start of memory (`guestmem.LOW_MEMORY`, below
600h: the interrupt vectors, the BIOS's and DOS's data) or the first 40h bytes
of the game's data segment (`game.NULL_AREA`), which its C runtime checks at
exit ("Null pointer assignment"). Such a write could only come from a pointer
the game has left empty for a moment (`0:offset`). `GuestMemory.write` refuses
it, notes it in `GuestMemory.refused` (the last 200, for a crash report) and raises
`WriteRefused`, so that a change of two writes or more isn't left half made: the dice
log's step drops it whole (`_step`) and tells it once. A write the Loader works out
from a table's far pointer (the character sheets', the creatures', the known spells')
takes the pointer through `game.table_pointer`, which raises `TableGone` while it reads
null (an area loading), the step then tried again in a later pass: a null pointer plus
a sheet index of 22 or more passes the 600h guard. Reads guard the same way: `game.party_records`
gives no creature or sheet address from a table whose pointer reads null, so the window's All fields
never shows low memory as the party (Codex's #839). Each pass, and each write of the
stats thread, first looks that the game and DSCLOG it attached to are still there
(`DiceLog._same_game`): after a restart inside the same DOSBox nothing is written
through the old data segment or header before the window's own check attaches again.

### The item gate

The game rebuilds its item lists as an area loads (and at START GAME): it writes
the area it leaves out, reads the next one in, and gives the party's items new
records, every one a new number (seen: 70 items of 70 renumbered at each change
between the pens and the arena). Its free lists of item records and of things
(`DS:4D76h`, `DS:4D72h`, the count in use at `DS:4C48h`) move as it does. A
change of the Loader's made across that, from numbers read before it, would land
on records that aren't what they were: a free record the game hands out too, or
a list linked through an item that is now another's. An item cut out of its list
that way is gone without a trace.

So every write of the Loader's to the item lists goes through one gate
(`itemgate.py`). `GuestMemory.write` asks `ItemGate.covers` whether a write
touches them: the free lists' heads, the item table (400 records of 21 bytes
from the far pointer at `DS:165Dh`), the things table with the few past its
520 (`THINGS_PAST`: the pointer's thing, 523), or a creature's list heads
(`CREATURE_ITEM_LISTS`), both where the tables are now and where they were at
the pass's start: a write the Loader worked out from the old place is held up
like any other. A table pointer that has gone null (an area loading) is covered
from 0 to the table's reach (20D0h for the items, 7400h for 512 creatures),
past the 600h the low-memory guard (`guestmem.LOW_MEMORY`) keeps, so a write
through it never lands in DOS's own memory, and the gate refuses while one is
null. Each pass of the dice log (`DiceLog.lines`)
begins the gate first, noting the heads, the region (`DS:117Ch`) and the item
and creature tables' pointers. The pass's first such write waits until
`itemgate.WAIT` (60 ms) has gone by since then, pauses DOSBox
(`ProcessMemory.suspend`: SIGSTOP on Linux, waiting until each thread shows
stopped, about 1.5 ms; `NtSuspendProcess` on Windows), and reads the same
things again. All as they were: the writes go ahead with the game held still,
until the block ends (`itemgate.release`: each step of the pass is one, `_step`
lets the game go after it) or the pass does. Anything changed:
`ItemsBusy` (a `ValueError`), none of the pass's item writes are made, and the
next pass tries again. A process that can't be paused gets the same look with
the writes right after it. A write outside a pass (a tool's) has the lists
looked at over the wait first, without pausing, and is refused the same way if
they changed or either table is null at the end of it; the next try starts afresh. The Loader lets the game go if
it exits mid-pass (`atexit`).

**Short holds.** The game stands still for as long as the Loader works with it held, so the work done then is kept to
few calls into the game's memory, each a system call (and on Windows slower still with another thread reading beside
it: a list walk a record at a time, `ring.unlink` for each thing sold, held Recompiled on Windows most of a second,
its sound cut out). While the gate holds the
game still (`ItemGate.still`: held and paused), `ring.Items.item` serves records from the whole item table read in one
go, read again after any write of the Loader's (`GuestMemory.writes` counts them; the sequel's `ReadOnlyGuest` passes
its writes through to it) or a new hold (`ItemGate.holds`); `covers` takes the tables' places from the gate's own look
rather than reading the pointers each write; and the stats thread (`answer_stats_in_background`, a look every
millisecond) waits until the game is let go. Not held, every record is read as asked for, as the game has it then.

The gate's look sees the free lists' heads, the area and the tables' places, not an item the game
moves between two lists in its wait (an inventory drag, a GIVE): a link read before the wait would
then be written over the move, one list run into another. So every change to the lists is worked out from what is read with the gate held:
`ring.held` holds it, then reads the lists, and the helpers that write them (`ring.unlink`,
`pickpocket.party_list`, `_take`, `_link`, `npcitems.add_to`, `buyback.to_pack`) read again that
way whatever the caller passes in (`_take` checks that the item ahead of the one it takes out is
still ahead of it, else nothing is written). A step that runs every pass (the spell arrows'
strays, Semyon's Thornwall) first looks without the gate, and holds it only with something to do.

Whatever can't be done twice takes the gate before it starts (`itemgate.hold`),
so a refusal leaves nothing half done: Pick Pockets before its d100 (the request
stays unanswered until a later pass), a defiler's scroll before its roll (the
defiler isn't marked rolled for), the pens' defiler's loot before `LOOTED`, and the arena
ring before the search counts as answered. An item moved (`pickpocket.place`)
has its new list found or made before it leaves its old one: with the game's
things all in use nothing moves. The Loader leaves the game a reserve
(`ring.RESERVE`, 20): no new list once fewer than 20 of the 200 dynamic things
are free (`Items.spare_things`, from `DS:4C48h`), and no new item record once
fewer than 20 are on its free list (`Items.spare_items`), so the game's own
people, dressed in each area, and its scripts' items always find one. The
Loader's own writes inside a pass (once the gate has looked) don't count as the
game's changes: the gate notes the heads again as it lets the game go
(`release`), so the pass's later steps go ahead. A sold item's place in the buyback
queue moves on only once it is kept, and the game's own party's steps are marked
done only once made.

### Mapping memory

For Shattered Lands the party is found automatically. The steps below are for
mapping new fields, or for other layouts. The **Memory tools** and **All fields** tabs are hidden
until you tick the Options tab's **For developers** switch (settings.json `developer_tabs`,
`viewer.DEVELOPER_TABS`; Restore defaults leaves it as it is).

1. Type a party member's name under **Locate by name** and press **Search**. A
   name is found in any case of the game's letters (code page 437: É and é
   too); `hex:14 16 12` finds those bytes only. Every address a match starts at
   is listed, overlapping ones too. A letter the code page lacks (`€`), or
   `hex:` with no bytes, is refused and the last hits are kept. The hits are
   forgotten when the Loader lets go of DOSBox.
2. Select the hit that is the character's record and press **Assign**. In the
   hit list, the record shows its name followed by dots, since binary data
   follows the name. A copy in a text buffer is followed by more text. Slots
   2–4 follow automatically if the party's records sit next to each other in
   memory, as they do in save files. Otherwise assign each slot by name.
   Assigning slot 1 again (or a new stride) moves the slots placed by the stride
   and finds their sheets again; a slot assigned by hand keeps its own (Codex's #822).
3. The **character sheet** (XP, classes, levels, saves) is found automatically:
   it carries the same ability scores and entity ID as the creature record.
4. **Save layout** (beside **Search**) stores the addresses. They may change
   when you load a save or restart the game. If a slot starts showing garbage,
   locate it again. A layout file's `count` (slots) must be a whole number of 1
   or more, and **Reload layout** keeps the working layout when the file can't be
   read or, with the sequel running, made the sequel's (Codex's #820, #835).

The **Record bytes** panel shows the raw record. Bytes that change light up
orange, and clicking a byte decodes it as u8/s8/u16/s16/u32: the row shown, and
the value follows the bytes as they change; switching the record clears the pick
(Codex's #825). Use it to map
fields that aren't known yet. Watch a byte change as you take damage, spend
PSP, or equip armour, then add it to `layouts/shattered_lands.json` and press
**Reload layout**.

### Command-line mapping tools

```
python -m dsloader find-text Daaki               # hex dump around each hit
python -m dsloader dump 0x1a2c 128               # hex dump an address
python -m dsloader search u8 23 --near 0x1a2c    # Cheat-Engine-style value search
python -m dsloader next 17                       # ...narrow after the value changes
python -m dsloader next decreased                # also: changed, unchanged, increased
```

`find-text` searches as **Locate by name** does (any case unless `--case-sensitive`) and shows
the whole match with `--context` bytes (64) either side, for the first `--limit` (20) hits. With
`--near`, `search` looks 4096 bytes either side of the address; `--range` changes that distance. Only
`search` takes `--near` and `--range`: the window is set when a search starts, and `next` checks the
addresses it kept. Both show up to 30 matches; `--limit` changes how many. A negative count is refused. `dump` from below address 0 labels its bytes with the addresses they were read from.
`search` keeps its candidates for `next` in `.dsloader-search.json`, written whole to a file of its own beside it
and then put in its place, so a write that fails part way keeps the last search, and two saves at once both
finish (Codex's #787, #793); only the rows printed are walked, not every match (#788). `play` and
`launch` with a game folder that isn't there end with status 1 (#789), and `--ravager` given empty starts
nothing (#832).

### Practising without the game

`tests/make_fake_party.py` writes `FAKEPTY.COM`, a tiny DOS
program holding two made-up characters in the same record shapes as the game.
The first character loses 1 HP every second. Run it in DOSBox and try the
Loader (search for `SADIRA`).

```
python tests/make_fake_party.py
dosbox FAKEPTY.COM
```

![The Loader on the practice program, with For developers ticked in Options: All fields beside Characters, with Sadira and Rikus (the table scrolls sideways to slot 4); and Memory tools beside Dice log, Journal and Options, with her record found and its bytes, one decoded](docs/viewer.png)

## What's known of the save and records

A save file (`SAVEnn.SAV`) is an SSI **GFF** archive: a 28-byte header, the chunks, then a
table of contents that ends with a free list of holes (old places of chunks, their old bytes left
in them), and sometimes old bytes after it. The game rewrites a file in place. `dsloader/gff.py`
gives the whole layout. Two of its chunks hold the party:

- **`SAVE` chunk 5, creature table.** 58-byte records (`0x3a`) for everyone in
  the current region, party first.
- **`SAVE` chunk 6, character sheets.** 71-byte records (`0x47`).

The game keeps the same records in memory, with the party's sheets one after
another. Old copies of a record can linger elsewhere in memory, so the Loader
prefers the sheet at the party's stride position. Offsets are relative to the
start of each record. The evidence comes from five save files covering three
parties, plus the in-game View Character screens.

| Record | Offset | Type | Field | Constant | Evidence |
|---|---|---|---|---|---|
| creature | `+0x00` | s16 | Current HP |  | ≤ max HP everywhere; wounded characters lower |
| creature | `+0x02` | s16 | Current PSP | `game.CREATURE_PSP` | ≤ max PSP everywhere |
| creature | `+0x06` | u16 | Entity ID (`0x80nn` for the party) |  | same value in the sheet at `+0x10` |
| creature | `+0x1a` | s8 | Base AC, before armour and DEX |  | 10 for humanoids, 5 for the thri-kreen; the AC the game shows is worked out from this |
| creature | `+0x1b` | u8 | Movement |  | 12, 15 for the thri-kreen; each round of a fight gives Move × 10 movement points |
| creature | `+0x1f` | u8 | THAC0 | `game.CREATURE_THAC0` | matches the AD&D warrior table at levels 3, 4, 7 and 8 |
| creature | `+0x22` | u8 ×6 | STR DEX CON INT WIS CHA | `game.CREATURE_ABILITIES` | same as the sheet |
| creature | `+0x28` | str 18 | Name | `game.CREATURE_NAME` | |
| sheet | `+0x00` | u32 | XP | `game.SHEET_XP` | matches the game |
| sheet | `+0x04` | u32 | For monsters, the XP they're worth; for the party, usually equals XP | `game.SHEET_XP_VALUE` | matches the XP the party gets for a kill |
| sheet | `+0x08` | s16 | Max HP | `game.SHEET_MAX_HP` | |
| sheet | `+0x0a` | s16 | The hit points rolled (or gained) for every class level, added up | `game.SHEET_HP_BASE` | the game's level-up code (DSUN.EXE 87250h) adds each new level's to it; max HP = this ÷ the number of classes + CON's bonus |
| sheet | `+0x0c` | s16 | Max PSP | `vulture.SHEET_MAX_PSP` | worked out at each level-up (873B2h): CON, INT and WIS bonuses, and for a psionicist +10 a level after the first, plus 1 a level for each WIS point above 15 |
| sheet | `+0x10` | u16 | Entity ID |  | links the sheet to its creature record |
| sheet | `+0x12` | u16 | Class flags, a bit for each class the character has: the clerics 1, 2, 4, 8 (air to water), druid 10h, fighter 20h, gladiator 40h, preserver 80h, psionicist 100h, ranger 200h, thief 400h | `game.SHEET_FLAGS` | the game's class tests read it; the Turn Undead button shows for a cleric bit |
| sheet | `+0x18` | u8 | Race: 1 Human, 2 Dwarf, 3 Elf, 4 Half-elf, 5 Half-giant, 6 Halfling, 7 Mul, 8 Thri-kreen | `game.SHEET_RACE` | ability modifiers fit; 2, 6 and 7 from the character creation code's race table |
| sheet | `+0x19` | u8 | Gender: 1 male, 2 female |  | |
| sheet | `+0x1a` | u8 | Alignment: 1 LG, 2 LN, 3 LE, 4 NG, 5 TN, 6 NE, 7 CG, 8 CN, 9 CE | `monsters.SHEET_ALIGNMENT` | 1, 5, 7 confirmed in game |
| sheet | `+0x1b` | u8 ×6 | STR DEX CON INT WIS CHA | `game.SHEET_ABILITIES` | |
| sheet | `+0x1d` | u8 | CON (among the abilities at `+0x1b`); sets the least a level's hit point roll counts for |  | read by the game's level-up code |
| sheet | `+0x21` | u8 ×3 | Class: 1–4 Cleric, 5–8 Druid, 9 Fighter, 10 Gladiator, 11 Preserver, 12 Psionicist, 13–16 Ranger, 17 Thief (0 = none); each four is air, earth, fire, water | `game.SHEET_CLASSES` | 2, 7, 8, 9, 11, 12, 13, 14, 17 confirmed in game; the elements from the spheres in the game's class and spell tables (see Spells and effects) |
| sheet | `+0x24` | u8 ×3 | Level in each class | `game.SHEET_LEVELS` | |
| sheet | `+0x27` | s8 | Base AC for the AC calculation | `game.SHEET_BASE_AC` | read by the game's AC code |
| sheet | `+0x29` | u8 | Magic resistance (%) | `game.SHEET_MAGIC_RESISTANCE` | read by the game's magic resistance check |
| sheet | `+0x2a` | u8 | Attacks per round × 2 | `game.SHEET_ATTACKS` | read by the game's combat code |
| sheet | `+0x37` | u8 ×5 | Saves: para/poison, rod/staff, petrify, breath, spell | `game.SHEET_SAVES` | match the AD&D warrior table exactly |
| sheet | `+0x3f` | u8 ×3 | The levels before any were lost | `game.SHEET_LEVELS_BEFORE` | the game scales `+0x0a` by them |
| sheet | `+0x43` | u8 | The Loader's kit byte: bits 0-5 the classes' kits, 40h the game's own party's feature, 80h Friends known; FFh none chosen | `kitpages.KIT_BYTE` | the Loader's own |

In memory, the game reaches both tables through far pointers in its data
segment: `DS:0x1665` points to the creature table and `DS:0x1661` to the
sheets (a creature's sheet number is its word at `+0x04`). The data segment
starts with Borland's copyright string at `DS:0x0004`, which is how the Loader
finds the party by itself (`dsloader/game.py`).

**Items.** A creature's items hang off its record at `+0x08`, `+0x0a` and
`+0x0c` (`game.CREATURE_ITEM_LISTS`): each is an object number (the object table has a kind, 1 for an item
and 2 for a creature, and an index), the first item of a list, whose own
records then name the next.

**The party's three item lists.** A party member keeps what it wears in its
`+0x08` list (armour, a shield, rings, a cloak, ammunition: whatever is on the
body and isn't a weapon), the weapons it holds in its `+0x0a` one, and what's
in its backpack in its `+0x0c` one. The inventory screen moves an item from
one to another as it's put on or away, by its type's kind (`+0x00`): a melee,
missile or thrown weapon to `+0x0a`, anything else to `+0x08` (a new list when
there's none; seen in the game: chest and leg armour, a shield in
the left hand and arrows went to `+0x08`, a long sword, a gythka and a bow to
`+0x0a`). The game fights with every weapon in the `+0x0a` list, whatever the
item's slot byte says: a dagger put in a backpack cell but left in that list
is a weapon in hand to the game (its inventory panel lists it, and it attacks
with it). Its AC routine (58DD3h) counts only the `+0x08` list: armour left in
`+0x0a` or `+0x0c` shows as worn and gives no AC (Gerakis's AC in the dice log in a
fight: arm armour in `+0x08`, leg and chest in `+0x0a`, armour -1; the two
lists swapped in memory, -2). So the Loader gives and moves the party's items
through `pickpocket.list_for`, `party_list` and `place`, and `mend_lists`
moves what is left in the held list: backpack items to the
backpack's list, and worn things that aren't weapons (starting armour, a
cloak) to the worn list. A weapon in a hand's or the missile place found in `+0x0c`
goes to `+0x0a` (`weapons_out_of_the_pack`): the computer's turn picks a missile weapon by its slot from
any list (5AE08h), but the attack (58019h) wants it in `+0x0a` and refuses without a word, so the AI
(5786Dh) picks it again for ever. Other worn items found in `+0x0c` are left alone (the
game's own party starts with its armour in `+0x08`, where the screen puts it:
Gerakis's arm armour in a new game).

**People not of the party** keep theirs as the party does: everything worn (armour, a shield, a ring, a
cloak) in the `+0x08` list and weapons in the `+0x0a` one (every guard, templar, gladiator and warren dweller
in six saves, 2026-12-14; the Loader's own Shadowseeker, Gutterknot, Inixhide and Pehtucl's Ring and Cloak of
Protection too, the game readying them from their objects). So `npcitems.add_to` gives such a creature
something to wear or hold in the list `list_for` names (`pickpocket.npc_list_for`, `list_at`); before
2026-12-14 it went in the creature's last list: the pens' defiler's Ashen Robe, Cloak and Bracers of Defense and
Celgor's robe gave no AC (the pens' defiler's Look box read AC 10, 9 once mended) and his Quarterstaff sat in the
worn list, not fought with. `mend_npc_lists` moves an older save's (the pens' defiler's, `kalzith.named`)
body items to their own lists. A band's leftover gear in its backpack's list (Scar's in `pens-after-scar`,
from a build before the champions' gear) stays there: its slots are taken. The game has no AC cap: Celgor
read AC -11 in his Look box with the robe and bracers on base -2.

**A list emptied is given back.** A list is a thing of kind 1 whose word is its first item; the game
never leaves one empty in a creature's head: a list it empties is given back (the head 9999, the thing
on its free list: DSUN's 1A0A:0391h). Its look through a creature's items (0826:0344h over the three
heads, 0826:040Bh down each list and into containers, run by a script's look at the party's items: a
slave pens door's, for one) reads an empty list's first item as item 9999, a record 9999 x 21 bytes
into the item table, and takes whatever words are there as more objects; in the mod's game they led
back to the leader, and the look went round for good (Daaki's freeze in the slave pens, 2026-12-06,
on Dark Sun Recompiled and in DOSBox alike: Gerakis's backpack emptied, most likely sold with S). So `ring.unlink` gives
back a list whose last item it takes (`ring.release_list`: each head or container's contents holding
it made 9999, the thing freed as the game frees one), as do the sale's `buyback._empty`, and the dice
log's `empty_lists` step gives back, once a game is loaded, the empty lists earlier Loaders left in
saves (`ring.mend_empty_lists`; the sequel's the party's alone, the heads it may write).
The Loader's own walk of a creature's items (`ring.Items.chain`, the icons' pass among others) goes into
each container's contents too, and keeps the objects it has walked: a container holding itself, or two
holding each other, is walked once, not recursed into until Python's limit stopped the pass before the
later items (Codex's #842, `tests/test_ring.py`).

Items are 21-byte records (`DS:0x165D`), item types 20-byte ones
(`DS:0x1669`, 115 of them, from GPLDATA.GFF; DSCLOG adds the Loader's own types after them, from
`game.GAME_TYPES` up):

| Record | Offset | Field | Constant |
|---|---|---|---|
| item | `+0x04` | the next item in the list (9999: the end) | `game.ITEM_NEXT` |
| item | `+0x08` | a container's contents (an object number), as in a Dead Body | |
| item | `+0x0a` | its type | `game.ITEM_TYPE` |
| item | `+0x0f` | a spell it carries, one past the spell's number (0: none): readied, the game casts a helpful one on the wearer, for good (DSUN.EXE 6F7F0h sets DS:5402h, so the cast routine at 78D00h makes the time -9999), and a cursed item's (plus below 0) spell against a creature too; C4h and up are the ability items; the acid's check reads it as the item's "magical power" | `game.ITEM_POWER` |
| item | `+0x11` | where it's worn: 0-13 the game's slots (arm, ammo, missile, right hand, finger, waist, legs, head, neck, chest, left hand, finger, cloak, foot), 14-25 a backpack cell | `game.ITEM_SLOT` |
| item | `+0x12` | its name (an entry of the game's name table, 25 bytes each) | `game.ITEM_NAME` |
| item | `+0x14` | its plus | `game.ITEM_PLUS` |
| type | `+0x04` | weight, in tenths of a pound | |
| type | `+0x08` | material in the low four bits (0 wood, 1 bone, 2 stone, 3 obsidian, 4 metal, 5 leather); `0x80` spares a weapon the material's to-hit penalty (the bow, club, quarterstaff, sling, arrows, chatkcha) | |
| type | `+0x0c`, `+0x0d`, `+0x0e` | damage dice: sides, count, bonus | |
| type | `+0x0f` | `0x80`: counts for AC | |
| type | `+0x12` | its AC (on top of the item's plus) | |

Free item records and free objects are kept in lists (`DS:0x4D76`, `DS:0x4D72`),
which is how the Loader adds [the Ring +1](FEATURES.md#new-items) and the pens' defiler's
scrolls as the game would. Each free object is kind 0 with the next free object as its index, the
last one's 9999, and the list holds as many as the count in use leaves (seen 2026-12-17 in both
games: 138 objects from 457 down to 320 in the pens, 135 in Wake of the Ravager, its words at
`DS:56EFh` and `DS:55C6h`). The Loader takes no object from a list that comes back to one it
passed (`ring.Items.spare_things`, Codex's #1035), as it takes no record from such an item list (#897).

Also seen: per-region `RGnn` chunks hold a combined creature record, sheet and
inventory for each character. Region *nn* uses `SAVE` chunks *nn*×60+1 and up
for its own copy of the region state.

The saved characters are `CHAR` chunks of `CHARSAVE.GFF`, 314 bytes each: the
creature record at `+0x0A` (its name at `+0x32`, its status at `+0x26`), the
sheet at `+0x4E`, then its items. The game's own party, which START GAME uses
when no party has been made (Cermak, Cilla, Gerakis and K'ratchek), is objects
300, 307, 308 and 313 in `SEGOBJEX.GFF`: a creature record and a sheet each,
already Okay, with no items. The game gives them their gear as the game
starts (see [the ready-made party](DEVELOPMENT-CHARACTERS.md#the-ready-made-party)).

**Resting.** The rest is the routine at DSUN.EXE 8066Dh (REST, and a
script's request 1): each member's slots are refilled in turn there
(`REST_SITE`), and a priest's tending of the party is part of it (found by
yuan-ti: [acknowledgements](DEVELOPMENT.md#acknowledgements); checked in DSUN.EXE).

**Spells.** They are numbered 0 to 137: 0 to 68 wizard spells (0 is Armor, the
first of the 1st level; its scroll is Old One-Eye's), 69 to 137 priest
spells, a 7-byte record each from 0 (its level first, its name's DS offset at
+5). What the party knows is a table of 138 bytes for each member, 1 for a
spell known, through the far pointer at `DS:0x132A` (in a save, `SAVE` chunk
19).

### The Loader's game flags

The game's script flags (read with var 141, set with var 13) run to 755. The
Loader uses a gap at 396 and the flags above 755 to keep its state in saves.

| Flags | What |
|---|---|
| 396 | Kraxis appeared with Dragonsbane (Shattered Lands, `kraxis.py`) |
| 756-758 | Semyon's shipment: told of, Thornwall put on the rack, a party member carrying it (`semyon.py`) |
| 759 | a party member killed Scar in the arena (the champions' bout due) |
| 760-763 | the pens' defiler: met, friendly, cold, his scrolls and gear given (`kalzith.py`) |
| 764-765 | Semyon: placed in the pens, met (`semyon.py`) |
| 766-769, 773-774 | Dinos's and the Trustee's questions (`pensasks.py`) |
| 770-771 | Semyon: left the arena after his fight, died |
| 772 | the pens' defiler seen dead |
| 775 | the pens' defiler and Semyon taken off the map after the escape |
| 776-778 | the pens' defiler: dressed, looted, sold out |
| 779, 782 | Semyon: settled in his pen; escaping with Scar |
| 780-781 | the cooked vulture: the meal, the reward given (`vulture.py`) |
| 783 | the arena ring's XP given (`ring.py`) |
| 784-794 | Alagorn's menus' overflow (794 at most: `test_pehtuclchest`) |
| 795-796 | Pehtucl's chest: the needle gone, the lock open |
| 797 | Legcrusher seen dead (Kurzak's lines) |
| 798-806 | the clock's years counted, for Restore Youth's floor (798 once begun, 799-806 the number; ages go by birthdays since 2.21.6) |
| 807 | the champions fought |

A save keeps 808 flags (`game.FLAG_COUNT`: a bit each in `SAVE` chunk
29, 101 bytes), and all of 0-807 are in use. A new flag needs room found first (a flag
freed, or the save's flags made longer, if the game allows it); then it goes in
this table and in `tests/test_flagrange.py` (`FLAGS`, or `_ranges` for a block of them), which checks every
flag is in range and none is shared.
`tests/test_audit_flags.py` finds them without the list: every module constant from 756
up, Alagorn's overflow flags with them, and with `DSUN_GPLDATA` the flags the scripts copy
sets or reads.

**The game's numbers.** A save also keeps 200 global numbers (`SAVE` chunk 30, 400 bytes; read
with var 87h, set with var 7). The game keeps both where the far pointers at selector 2C0h (the money's segment) +34Bh
(the flags) and +347h (the numbers) say, the sequel's at 2E8h; the Loader reads them there (`game.flags_pointer`,
`numbers_pointer`). DS:1352h and 1356h (the sequel's 15F2h, 15F6h) are only the save table's copies, 0 in a new game
until it is first saved or loaded. The scripts use 0-136; the Loader uses **198 and 199** for the
journal's place ([the Journal tab](DEVELOPMENT-SCREENS.md#the-journal-tab);
`tests/test_journal.py` checks no script uses them), and **137** for the reply given at the
slave pens' main door (`scriptfixes.MIRLON_SENT`: Kurzak leads to Pehtucl only after "Mirlon sent
me"), **138** for the outcome of the arena's opening show (`celgor.RESULT`: 1 Celgor won, 2 he died,
3 walking to the party, 5 gone to the pens, 6 died and the pens' defiler taken off their map) and **139** for the
show's end's waiting count (`celgor.WAITED`) ([Celgor](DEVELOPMENT-CONTENT.md#celgor-in-the-arenas-opening-show)).
**140** holds the day's festival, which the dice log keeps (`festivals.NUMBER`: 1-5 in the game's first year, 11-15
after it, 0 on an everyday day), **141-145** are 1 once a festival's arena prizes are given (`festivals.GIVEN`) and
**146** once King Tectuktitlay's festival gifts are (`festivals.GIVEN_KING`). **190-193** hold Merzol's hay's needs and rolls
(`haysneak.HIDE_NEED` to `QUIET_ROLL`: [Merzol's hay, unseen](DEVELOPMENT-CHARACTERS.md#hiding-in-shadows-to-backstab)).
**196** is 1 while a caught thief's fight begins
(`pickpocket.CAUGHT_NUMBER`, both games: [caught, and attacked](DEVELOPMENT-CHARACTERS.md#picking-pockets)).
147-189 and 194 are the area editor's, for its quest words, and 197 and 195 are the hour on its maps ([sharing saved
numbers](DEVELOPMENT-AREAS.md#sharing-saved-numbers), `areastory.POOLS`, which leaves out every number above). The maps that ship
use those from 164 on (the `flags` of each `areas/sl` layout, and `areas/sl-numbers.json`); 147 to 163 are a player's own. In Wake of the Ravager (`SAVE` chunk 31) the scripts use 0-150; the Loader uses
160 (the potions' clock, `ravscripts.POTION_CLOCK_NUMBER`), 161 and 162 (`ravscripts.CRAFT_CLOCKS`), 163
(`ravscripts.SHELF_READ`), 164 (the roster places whose ceramic pieces were paid, `ravlog.CERAMICS_PAID`), 165
(the day's festival, `festivals.NUMBER`), 188-195 (the deeds a party brings, `carried.WORDS`), 196 (the caught
thief's, as in Shattered Lands), 197 (the night of the last feyr pack, `tyrfeyrs.NUMBER`) and 198-199 (the
journal's place). 151-159, 166, 167 and 169-187 are the area editor's. The scripts' 20 long numbers (0Ah and 8Ah, 32 bits, `SAVE` 31 and the
sequel's 32) have free ones for it too: 7-16 (17 is a druid's changes of shape in both games, `shapeshift.LONG`; 18 is what a thief's failed pick at the Trustee comes to, `pensasks.TALK`; 19 is the messengers' and the leftover items', `areastory.MESSENGERS_LONG`), and the
sequel's 16 (18 and 19 are the volcano's and the temple's clocks, `ravscripts.VOLCANO_LAST` and `TEMPLE_HOUR`).

**Reading them for the quests.** The Journal tab's quest list reads the game's own flags
(0-755) and numbers, and the Loader's flags above, without changing any
([the quests](DEVELOPMENT-SCREENS.md#the-quests): `dsloader/quests.py`). A Loader flag that
begins or ends something the player would call a quest belongs in its table too.

## The game's bugs left alone

Bugs of DSUN.EXE that are known but not fixed, because nothing in play reaches them or they don't show
(Shattered Lands Enhanced's list, checked 2026-11-29, its two later entries on 2026-12-08 and its 31 more on 2026-12-10:
[the report](../reports/enhanced-kept-bugs-2026-11-29.md); two of the Preserver Engine's quirks on 2026-12-15:
[the play](../playtest/logs/2026-12-15-preserver-quirks.md)).
The user's ask (2026-11-29): keep them in mind, so that **a change that could reach one fixes it first**.
The addresses are Shattered Lands'. The sequel is likely alike where nothing says otherwise.

| Bug | Where | It would show if a change... |
|---|---|---|
| The area rectangle's corners swapped wrongly when x1 is past x2 | 59969h (its call at 75C44h) | called it with corners in either order (its one caller passes a place minus and plus a width) |
| A window list lookup given no window | 2BEF6h | used its other answers (it always answers 1 now) |
| The script text decoder shifting, not rotating | C50Bh | added scripts with that encoding (the installed ones don't use it) |
| A script context's stubs recursing until 16 contexts overflow | A744h | ran script contexts out of story order |
| A GIVE to a handle past the item catalog | script 62 at 5749 (decimal: the script is 8,288 bytes long) | made a script give to a bad handle (the original's own case is out of story order) |
| The sound driver's three paths for a sound of type 4, 6 or 7, behind a test nothing passes (2 entries: the paths and the test), and a balance sent as controller 7 | the start routine 37093h (the test at 371A9h, 373C7h and 374A1h: one word asked whether it is 0, then whether it is 3); the balance routine 37793h (`push 7` at 37842h; its one caller, 37463h, is inside the second path) | made the game play those sounds (none gets past the test, and SSI never shipped them working) |
| A skill check's item bonus (item 2005 on the legs: Move Silently certain, Hear Noise impossible), its two lists passed swapped | 80425h (80530h) | added an item 2005, or used that bonus |
| An unarmed first blow's weapon type a leftover (always 5Ch, a heavy type: no unarmed backstab) | 58019h ([bp-4], read at 58322h) | let an unarmed thief backstab, or read the weapon type of a blow with no weapon |
| Renaming a creature's effects renames every owner above the old number (and may loop) | 77336h (598h:CFh) | called it (nothing does) |
| A combat step with no direction reads below its cost table | 59106h | gave a combat handle of 256 or more (the byte read is 0 below that) |
| printf: "%n" printed as "n", a left-justified field padded with the letter, a string's precision ignored (3 entries) | the formatter | used those in a format the game prints (the game uses only numbers and `%.2d`) |
| A picture's frame removal losing 1 from a size's low word | 5379Dh (the `sbb word [si],0` at 539ABh, which should take the high word) | added a picture of 64 KiB plus 0 to 3 bytes |
| Wrapped text whose last word is wider than a line runs past its end | 14F9Bh | added a word wider than a text line |
| The huge memory move does nothing for a move of 1 byte (its length less 2 tested for a borrow: 1 is taken for 0), so a picture's frame removal of 1 byte to move leaves it in place (2026-12-08) | the move 15F8Fh (the sequel 184BFh); the frame removal 5379Dh (the sequel 57E0Dh) | added a picture with a frame of 1 byte, or moved 1 byte with it (the smallest move now is 5 bytes: every picture's frames, the game's and the mod's, both games) |
| A shop opened with a thing that is not a creature leaves the six trade cells' numbers from the last shop (DS:9408h, the sequel's 9B7Ah): the screen can offer their items, or item 0, for sale (2026-12-08) | the inventory's opening 6C1ABh (the creature test at 6C435h; the sequel 7BC90h); the numbering 8347Ah (the sequel's clear at 906E7h) | made a script's SHOP (command 24h) name a thing that is not a creature: every SHOP of both games' and the mod's scripts names a creature |
| A use-with object's second key compared on the list's first node only | 9720h | relied on USE WITH being offered for the second item of a later use-with script |
| The active window after a redraw is the bottom one | 2C313h | relied on the active window after a redraw |
| An action menu already open is not moved to the place asked | DS:9CDCh | opened a menu that is already open somewhere else |
| The trigger pool full: a new trigger overwrites the node the walk stopped at | CD25h | added many triggers (the pool has never come close to full) |
| The roster's DELETE leaves the roster's file open when none of its chunks holds the character | 54AC1h (the jump at 54B66h goes past the close at 54BB5h) | let DELETE run for a character whose chunk is not in the file |
| The exclusive-or line and point read plane 0, not the point's plane (the read map is never set), so a point in columns 1 to 3 of a group of four is not erased by drawing it again (2026-12-10) | the line 166B5h and the point 16B58h (the `xor` at 16967h, 16993h, 16B0Bh, 16B2Fh; the sequel 18BE5h, 19088h); the box of four lines 2E8E4h | drew with them and erased by drawing again over a picture whose four pixels of a group differ |
| A new character without the psionicist class has only the CON, INT and WIS bonus as PSP; the level-up check, run for every member at each XP award, also gives 4 a level, so the first award raises it (a 7th-level gladiator by 28), once (2026-12-24) | the creation routine's way out for no psionicist (the sequel's 6D75Dh) against the level-up check's (95091h, 95164h) | worked out PSP at creation, or read a rise of it as a level gained |
| The cutscene request (REQUEST 6) tests DS:1162h, a music device installed, not the game menu's music switch (DS:11AAh): the Preserver Engine's "cutscenes need a music device" (2026-12-15) | REQUEST 6, 809F7h | let a copy run with no music device set (GOG's and Steam's set one) |
| Wake: a base price of -100 to -1 makes a better price dearer (ElWardoLoco, 2026-12-27) | 9152Ah, 9163Dh | gave a shop such a price (no script of the game does) |
| Wake: an item of 256 charges or more keeps only the low byte (ElWardoLoco, 2026-12-27; Shattered Lands the same, 721E4h) | 7A942h | gave an item so many (the most any has is 114) |
| Wake: a drain of levels divides by nothing (ElWardoLoco, 2026-12-27) | 95D45h | let a drain of levels reach a member of the party (no spell or foe's does) |
| Wake: Globe of Invulnerability's row in the table of areas is -38 (ElWardoLoco, 2026-12-29) | power 73; 92545h | gave the spell an area or an aim. It goes to its caster and never asks for the table; cast in play, it works |
| Wake: what answers a blow asks the struck creature's kind of the striker (ElWardoLoco, 2026-12-29) | 87422h (its caller's test at 84D2Dh) | gave more creatures the Magma Golem's kind (10): an ordinary striker never comes here |
| Wake: a side's number is used where the area table's two side bits are wanted (ElWardoLoco, 2026-12-29) | 91C4Ah | changed a row of the table: all 112 have both bits alike |
| Wake: a thing of negative height is sorted wrongly (ElWardoLoco, 2026-12-29) | 26DAEh | placed a thing below the ground (no region has one) |
| The sound bar shows its number with the sound off (ElWardoLoco, 2026-12-29) | 8B8BEh; Shattered Lands 7FA50h | only looks odd |
| A load that fails isn't told (ElWardoLoco, 2026-12-29) | 7D8EDh; Shattered Lands 747ABh | changed how a save is read: the reader says itself what it couldn't read |
| Powers 156 (Altruism, Water of Life) and 157 (a loan of Strength) read their giver's record without asking whether there is one (ElWardoLoco, 2026-12-31) | 79186h | had a script or a trap cast one: today a creature always does |
| Wake: with no row of effect 22h, a place in front of the effects' table is read (ElWardoLoco, 2026-12-31) | 85A62h | changed how effects are marked: it is read only while the creature has that effect. The same routine's item number -1 (85B40h) is gone with `halfling_sling` |
| Wake: the draw of a tune never comes to the list's last (ElWardoLoco, 2026-12-27) | 1D6BEh, 1D839h | mended the draw: `areamusic.fights` counts on it to keep other maps' tunes out of a fight |
| A script's search of the party (1F785h) looks at the pointer's thing only after member 3 (`cmp si,4`), so with no fourth member it never does (OpenDS's known-bugs 3.11, 2026-12-28) | 1F7BEh; the pointer is looked at only while 3972h:0Ah is set, which the routine at 22220h does for pointer 33h alone | made 3972h:0Ah reachable. In play (2026-12-28) it stayed 0 with an item held on the map, in the inventory and in every pointer mode, and Mirlon took his gem off the pointer from a party of three with the game's bytes and with a mend alike ([the play](../playtest/logs/2026-12-28-typed-percent.md)); no call to 22220h was found. A mend was written and tested (PR 1879's first commit, `hand_searched`) and left out |
| Changing a map thing into another removes the old one before asking for the new: with no record free the old is gone and the script keeps its old number (OpenDS's known-bugs 3.11, 2026-12-28) | the overlay routine 80E4Ch (the removal's call at 80EE1h, the new one's at 80EFCh) | left an area with no free map record and then let a script change a thing there (not seen in play). Swapping the two calls is no small mend: the removal goes by the old thing's draw row (its record's +1, `DS:6694h` + 32 a thing), and adding the new thing first may move it |
