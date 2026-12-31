# Development: screens, controls and saves

*Part of the [development notes](DEVELOPMENT.md). How the game's own screens show more (the combat log, names over figures, THAC0 and saves, the Look box, charges), what the Loader's tabs read, and the controls, saves, game speed, picture and music: where the patched game calls DSCLOG, and what the Loader reads and writes. The engine (GOG's DOSBox or DOSBox-X: its start, configuration and memory file) is in [the internals](DEVELOPMENT-INTERNALS.md#the-engine-gogs-dosbox-or-dosbox-x). How the dice log labels the rolls outside fights (searches, the Bowyer's target, the scripts' ability checks) is in [the internals](DEVELOPMENT-INTERNALS.md#labelling-rolls). Most headings name the section of a player's page they explain (the [features page](FEATURES.md), the [README](README.md), [items](ITEMS.md), [kits](KITS.md), [bugs fixed](GAME-BUGS.md), [how the game works](HOW-THE-GAME-WORKS.md), [the dice log](DICE-LOG.md)); the rest, a part of one or a note of their own, say which at their start.*

## Contents

- [Dialogue and speakers' names](#dialogue-and-speakers-names)
- [The Journal tab](#the-journal-tab)
  - [The quests](#the-quests)
- [The combat log in the game](#the-combat-log-in-the-game)
  - [What the game allows](#what-the-game-allows)
  - [The panel](#the-panel)
  - [The Merchants' Calendar from the date](#the-merchants-calendar-from-the-date)
  - [Pages over the paused game](#pages-over-the-paused-game)
  - [The world map](#the-world-map)
  - [Travel by the world map](#travel-by-the-world-map)
  - [The game menu's Journal](#the-game-menus-journal)
- [Names over figures](#names-over-figures)
- [THAC0, saves and thief skills](#thac0-saves-and-thief-skills)
- [The creation screen](#the-creation-screen)
- [Spell slots on the USE screen](#spell-slots-on-the-use-screen)
- [Detonate's blast on an item](#detonates-blast-on-an-item)
- [The psionic power check](#the-psionic-power-check)
- [What hurts a monster (the Look box)](#what-hurts-a-monster-the-look-box)
- [Charges in item boxes](#charges-in-item-boxes)
- [No manual check](#no-manual-check)
- [Scripts' requests and refused casts in the dice log](#scripts-requests-and-refused-casts-in-the-dice-log)
- [Spell immunities in the dice log](#spell-immunities-in-the-dice-log)
- [The game menu](#the-game-menu)
  - [The Keys page](#the-keys-page)
- [Looting a body: T and Shift+T](#looting-a-body-t-and-shiftt)
- [Selling plain gear: S](#selling-plain-gear-s)
- [Choosing an enemy: Tab, Enter and the rings](#choosing-an-enemy-tab-enter-and-the-rings)
- [The chance to hit before the attack](#the-chance-to-hit-before-the-attack)
  - [Under the pointer](#under-the-pointer)
- [Squares in reach](#squares-in-reach)
- [F10 takes a whole move back](#f10-takes-a-whole-move-back)
- [Showing what can be used: Alt](#showing-what-can-be-used-alt)
- [Scrolling the map](#scrolling-the-map)
- [A key opens a screen and closes it again](#a-key-opens-a-screen-and-closes-it-again)
- [Keys that close a box, and replies by number](#keys-that-close-a-box-and-replies-by-number)
- [The whole party in view](#the-whole-party-in-view)
- [The view in fights](#the-view-in-fights)
- [Looking round in the enemies' turns](#looking-round-in-the-enemies-turns)
- [The computer's turn and the pointer](#the-computers-turn-and-the-pointer)
- [The pointer in scenes, and where it starts](#the-pointer-in-scenes-and-where-it-starts)
- [Spells on the Effects screen](#spells-on-the-effects-screen)
- [CHOOSE A SPELL's grid](#choose-a-spells-grid)
- [More saves](#more-saves)
  - [Quick save, quick load and autosave](#quick-save-quick-load-and-autosave)
- [The ADD list's card](#the-add-lists-card)
- [More characters](#more-characters)
- [Game speed](#game-speed)
- [Picture and music](#picture-and-music)

## Dialogue and speakers' names

(The talk in the Loader's [Journal tab](LOADER.md#the-journal-tab), which took the place of the Dialogue tab.)

The game keeps the clicked reply's row at DS:1F0A (Wake of the Ravager: DS:25BA) while it flashes it, about 7 ms on Dark
Sun Recompiled: too short to be sure of. So the patch `reply_kept` (7D9A2h; 88914h in the sequel) adds the reply's
number, from 1, to a byte that stays (`game.REPLY_SUM`, DS:5734; DS:6553: the last of the tenth reply's text, which no
reply is long enough to reach). When the byte has grown and no flash was seen, the log takes the reply of that number
from the list it kept. Two answers missed between two looks would read as one, their sum;
the log looks far more often than a player answers.

**Letters and books** (Wake of the Ravager). A script sends `BOOK` as a piece of text of its own before a letter's
words, for the parchment, and `MAP` with a number for a drawn map; neither is shown. `textlog.writing` takes the first
off, the Journal's file keeps it as the mark of one, and the speaker is `speakers.WRITTEN`.

**Learned speakers' names.** The dialogue window gets only a portrait number.
When the game runs a script on someone (clicked, or coming up to the party) it
notes who; the log reads that as a conversation opens. A conversation showing
one face, started on a named creature outside the party, is that creature
talking, and the portrait takes its name (`settings.json`'s
`speakers_learned`). Only a face with no word of its own below is learned: a face of ours that two
people share. A speech with no replies teaches a
name only when its speaker stands within 4 squares of the party
(`GameData.talk_target_distance`: Kurzak's call to the arena is started on no
one, and once taught "Trustee"). Several faces taking turns teach nothing.
A face the game gives one person or several (below) learns nothing: until 3.0.0 a shared face took the last
name learned, in every talk already in the journal too, so Alhena became Azami once he had talked.

**Who each portrait is** (`dsloader/speakers.py`, Daaki's ask, 2026-12-11).
Every script of both games was read in order, each spoken line (command 4Fh)
with the face set before it (command 54h), and each face named from what is
said under it ("I'm Kurzak, leader of the guards"), the replies offered ("You
must be Magnolia"), the narration around it and the pictures themselves.
Shattered Lands' scripts show 107 faces, every one named (103 with a 4Fh
line under them; 8, 22, 23 and 109 only with replies or narration); Wake of
the Ravager's show 161 by number, 159 named, and seven more kept in a number (below). A name
comes from, first to last:

1. the player's own (`settings.json`'s `speakers`);
2. on a map of ours, the layout's (`speakers.on_new_map`, by the map the line was said on): its people
   speak under the games' faces too, and Draj's Captives have a villager's. A talk there teaches no name.
   A face of ours has one number everywhere (`isles.face_number`: 180 and up, in the order of `isles.FACES`, so
   add new ones at the end). Two people who share one aren't named here, and a talk teaches who it is;
3. `SL_NAMED` / `RAV_NAMED`: a face only one person speaks with (Kurzak's 5,
   the Announcer's 119, Matthias Morthen's 8 in the sequel). Nothing is
   learned over it, so the Announcer calling out mid-fight, or Kurzak's call
   run on no one, can't give it a wrong name;
4. `SL_SHARED` / `RAV_SHARED`: a face the game gives to several people, a
   role (`Guard`, `Miner`, `Mind flayer`) or the two it is used for
   (`Alhena / Azami`, `Kel / Notaku`);
5. the learned name, above;
6. `Portrait N`, the game's number (none is left with a line under it).

**Which of them it is** (`SL_PEOPLE` / `RAV_PEOPLE`, `speakers.told`; Daaki's find, 2026-12-27: the arena's
prisoner with the ring was "Semyon", who is the other one). Before a shared face's role, the line's own words
decide. The people under one face talk from different scripts, so the tables give each person's scripts, and
`dsloader/saidin.py` finds the script of a line: it reads the text pieces of every script the game runs (the
Loader's copy, else the game's file; about a second, once a run), and looks for them in the line and the replies
offered. A piece that other scripts have too tells nothing, nor one under 12 letters, nor one that is part of a
longer piece found. No game text is kept here, and nothing new is written in the journal, so **a journal from an
older save is named right too**. Two people in one script need `SL_MARKS`, a line or reply that is only theirs: the
arena's prisoners (portrait 118, script 5) are the only pair. About nine lines in ten tell; the others ("What can I do
for you?") take the name of the nearest line that does, under the same face and in the same talk
(`journal.names`), or keep the role. `test_speakers.test_the_words_tell_*` tries every line of both games.
Known gaps: the ghosts of Korbnor's palace (portrait 120, script 101: a guard, a smith and a prince) are `Ghost`,
and script 24's and 156's rumors, which many people tell, are under the face's role. Seven of the sequel's faces
(`GIVEN_FACES` in the test) are set only by a number the script keeps (GPL 148, 155, 175), so a search for command
54h with a number misses them: Tyr's passers-by (`CITIZEN`: script 155 draws their name from twenty), traders and
the Veiled Alliance's members. The test also fails on a script where a face of two names speaks and no one is given.

The sequel's tables are keyed by its own numbers (`RavDiceLog` keeps a sequel
face as `RAV_PORTRAITS` + its number), so neither game's names stand for the
other's faces. Two sequel faces have no line under them, 123 (GPL 53) and 155
(GPL 59), and no name. `tests/test_speakers.py` reads both games' scripts
(`DSUN_SL`, `DSUN_WOTR`) and fails on any face a script shows with no name
(but 123 and 155, which must still have no line: given one, they fail too),
or a name for a face no script shows (but the Loader's own faces that no stock script shows,
`LOADER_FACES`: Celgor's 121, `celgor.FACE`): after a script change that adds a face,
name it there. The Journal tab shows `DiceLog.speaker` as
it stands, so an older entry takes the new name too.

## The Journal tab

([On the Loader's page](LOADER.md#the-journal-tab).)

`dsloader/journal.py`. The dice log hands the journal each dialogue entry as it
is made (after `_not_ours`, so not the log's own turn summaries), the reply
chosen, and each message box (`DiceLog._journal_note`), with the game's clock
and region read then. A message box is a reward if it says "receives N
experience points", and left out if it is one of the game's notices (SAVING
GAME, GAME SAVED, CAN'T SAVE DURING COMBAT). Within one pass the talk goes
before the message boxes; the order between them isn't kept.

**The file.** `Journal/journal.jsonl`, a line of JSON for each entry, only ever
added to: `id` (counted from a random place each time the Loader starts, `journal.first_id`, so that two Loaders,
two computers or a new folder never give one number twice; before 3.0.0 from 1), `parent` (the entry before it in that game; 0 for a game's
first), `kind` (`talk`, `chosen`, `message`, `reward`), `clock` (game seconds),
`region`, `portrait`, `speaker` (the name as known when it was said; the tab
shows the name as known now), `text`, `replies`, `title`, `game` (`sl` or `wotr`: the
game it was written in, whose region table names its area whatever layout the Loader has
when it is read; entries an older Loader wrote have none and take the layout's). A game's journal is
the chain from its newest entry back through the parents, so one file holds
every game and every branch. A line that isn't an entry is passed over; a file
that can't be written keeps its entries in memory for the next try, and the log says so, and when it is written again.
Another Loader's new lines are read from where this one left the file's end; the whole file only when that end is another
(a synced folder can change it too). What the file lacks is written to it, and an entry whose id it has for another gets a new one
(`Journal._take`).

**Following the saves.** The newest entry's id is kept in the game's global
numbers 198 and 199 (low word, high word: `journal.NUMBERS`; [the game's
numbers](DEVELOPMENT-INTERNALS.md#the-loaders-game-flags)), read where the
game's own far pointer says (`game.numbers_pointer`), which the game saves whole (`SAVE` chunk 30, 400 bytes, 200
words) and loads back. The game's scripts read and set numbers 0-136 only
(`ScriptNumbersTests`, with `DSUN_GPLDATA`), and 137-199 are zero in every
save in `playtest/saves`. Every pass, right after what was said is taken in (`_journal_sync`, so that a save made at
once has it), but not while the game reads a map, `Journal.sync` reads the id:

- the one last written: the chain's new entries are flushed to disk before their
  head is written into the game's numbers. A refused write leaves the last head
  in memory and is retried;
- another, read twice running (`STEADY`: a game being loaded may show one for
  a moment): a game was loaded or begun, and its chain is shown (`_follow`,
  `changed` counted so the tab draws it again). An id no entry has (the file
  lost) gives an empty journal whose new ids start past it, so an id a save
  holds is never given to another entry (the file keeps that floor as a
  `{"next": N}` line, which no reader takes for an entry, so a Loader started
  later keeps it too: #963);
- none (the pointer null): nothing,
  and entries added meanwhile have ids the game doesn't hold yet. A save made
  then holds the older id; when it is loaded, and that id is on the chain shown
  till then, entries after it can be recovered if their clock is strictly
  earlier than the loaded game's. An entry from the same game second can
  belong to play after the save was made.

Each entry is added with the id that the game's numbers held as it was heard (`Journal.add`, `under`), and joins that
game's chain. With another id than the one last written, it waits for `sync`; if `sync` finds a third one by then, that game
was left again, and the entry is dropped. What is heard while a map is read waits too (`wait`), as the map can be a saved
game's whose id isn't there yet. A clock gone back means a load also with the id unchanged (`Journal.loading`), and takes away what
was said since. A talk still waiting for its END belongs to the game before the load (`DiceLog._journal_before`). If the file can't
be read at that moment, `sync` sorts it out once it can.

Before the first id is read (the Loader just started), entries wait
and join the game's chain when it is known; until then the tab shows the
chain last added to. On the first stable read after attachment, the journal
reads from disk again before assigning IDs, under the game's lock. This
accounts for entries another Loader wrote while the window was waiting.
`DiceLog.detach` flushes pending entries and resets that first read.
At the title the numbers read zero, an
empty journal; the game's own comes back when its save is loaded, and nothing
is written to the file until something is said.

**The tab** (`Viewer._build_journal`, `_journal_tick` after each dice pass):
new entries are added at the end (`journal.rows`: a heading where the day or
the region changes, then the speaker, the text, the replies, the answer under
them); the whole is drawn again when the chain became another or the Show box
or the words wanted changed. With either set, each new entry draws the whole
again (`journal.chosen` keeps an answer with its talk). The switch is `journal`
in `settings.json` (**Keep a journal**, on the tab); the windowless starts keep
the journal too.

Region names (`journal.region_name`): `journal.REGIONS` has the slave pens, the arena and the buried temple (all the areas, in the sequel:
`ravlog.REGIONS`), a map of ours has its layout's name (`areaquests.place`), any other the world map's name of the place it is
part of (`_map_place`: White Sands for 0Ah), and one with none of these is `Area 63h`, its number. Shattered Lands' autosaves
take the same names; the sequel's have shorter ones (`ravlog.region_short`).

A message box is a reward (`journal.kind_of_message`) when it says someone
receives, gains or earns a number of experience (or "exp"): the game's routine
says "... receives N experience points!", and the 34 awards the scripts give
themselves are worded each their own way ("The party gains 4,000 exp!").

Tests: `tests/test_journal.py` (entries kept and read again, a save loaded showing its own chain,
a branch played from it, entries from while the numbers were away, a lost file, the tab on a real
window, and with `DSUN_GPLDATA` no script using the journal's numbers). Verified: [log](../playtest/logs/2026-11-16-journal.md)
(Kurzak's speeches recorded; a save holding an older id loaded, its id read back from the game,
and the talk after it filed as a branch).

### The quests

`dsloader/quests.py` (the table, and what is open or finished) and
`dsloader/questdraft.py` (the tool that drafts it). The Show box's last
choice, **Quests**, draws the list in the journal's own text
(`Viewer._journal_tick`, `quests.rows`), the count beside it saying how many
are open and finished.

**What the game keeps.** No quest log: its scripts keep the story in 808
global flags (a bit each at the far pointer `game.flags_pointer` reads, `SAVE` chunk 29: read
in a script with variable 8Dh, set with destination 13) and 200 global numbers
(`game.numbers_pointer`, `SAVE` chunk 30), and 20 long numbers of 32 bits (`game.longs_pointer`, chunk 31). A deed is rewarded in one of two ways:

- script 74's routines, at 135 for each party member and at 171 for one
  person, the amount put in number 16 first: 57 calls in 40 scripts, 78,510 XP
  counting the amount set last before each (three calls choose between two
  amounts, one gives what the party gave), saying "... receives N experience
  points!";
- the script itself (command 21h: who, how many), with words of its own: 34
  places.

**The table.** `QUESTS`, each a `Quest`: a name, the area or person it
belongs to, `told` (shown while it is open: only what the party was told
when it was given), `stages` (what it says as it goes on: a condition and its words each, the first that holds, in place of
`told`), `ended` (shown once finished), `turns` (how a finished quest turned out, written the same way, in
place of `ended`), `ends` (other endings, written the same way, that finish it with no `done`: its giver
killed, say), its `given` and `done` conditions (`F(n)`: flag n set; `N(n, v)`: number n at v or more;
`B(n, b)`: bit b of number n; `All(...)`: every one of those in it), `steps`
(an open quest's progress, "2 of 3"), a `reward` (the regions, the amount,
each party member or one) for a quest finished when the journal holds that
message, the rewards it was read from (`sites`: script and offset), and how
sure it is:

- `HIGH`: the done flag (or number) is set within 12 commands
  (`questdraft.NEAR`) of a reward in the script named, and no script clears
  it;
- `MEDIUM`: the done condition was read by hand to lie on the reward's way
  but further off (a comment says where), or the quest is finished by its
  reward's message alone.

`quests.status`: finished when any `done` or `ends` holds or the reward is among the
journal's reward entries of the chain shown (so it goes back with a load, as
the chain does). Open when not finished and any `given` holds; else not known
and not listed. A quest with no `given` shows only once finished. Of the 79
quests, 41 come from the rewards of the game's routine (51 of the 57 calls)
and 2 from scripts' own awards (two more such awards end quests of the 41: the
chief's daughter and the alliance). The mod has 4 of its own (Semyon's shipment,
the champions' bout, the cooked vulture, the arena's ring: the modules' own
flags), and the maps built for the mod 32 (the Grey Isles road 2, the Grey Isles 14, the City of Draj 16: the
area layouts' own flags). `LEFT_OUT` lists the other 6 calls with the reason for each; none is left out
for a cause not known. The
words are the project's own: with the game's scripts at hand,
`NoGameTextTests` checks no line of the table holds a line of theirs.

**Telling a reward by its message.** Ten quests have a `reward`: eight keep
no flag at all, the temple's is far from its reward, and Kalinin's is cleared
by the last battle. The journal's reward entry gives the region, the amount
and whether it was each party member's or one person's; `SCRIPT_REGIONS`
says which regions' master scripts start each script with a reward (`MAS n`
is region n's; directly or through one other script), and the test holds
each such quest to a message no other reward of the routine could give in
its regions. A reward given while the journal was off, or its file lost,
isn't seen: the quest is then not listed.

**Flags the table must not use.** Script 74 at 251 clears flags 5, 8, 9, 11,
13, 70 and 316-320, and is run as a region is entered: each region uses them
for its own passing state (317 and 318 are set beside two rewards). Flags
65, 267 and 268 (an ally's word given) are cleared by the last battle's
script 62.

**Reading the game.** Every quarter second, but not while a game is loading,
`DiceLog._quest_look` reads the 101 bytes of flags,
the 400 of numbers and the 80 of long numbers (`quests.read_state`) and keeps the reading
(`quest_state`); while the flags' pointer is null the last one stays, until the game is gone or started again
(`DiceLog.detach` forgets it: the next game's is read afresh). The tab asks
for it at each pass.

**Without the game.** The viewer writes the reading to `Journal/quests.json`
with the journal's head at that moment and its game (`sl` or `wotr`), when it
changed, every five seconds at most (`_quests_keep`), and before the dice log
lets go of the game: at closing, a reconnect and a game restarted in the same
DOSBox (`_quests_keep_last`; `detach` forgets the reading). With no game attached (or none read
yet) the tab shows that reading, as its own game's quests whatever layout the
Loader has, under a line saying so, if its head is an
entry of the chain shown (or both are empty: a new game); otherwise the
reading is some other game's, and the tab shows only what the journal's own
rewards tell, under a line saying that. The reading is not kept per save: one
file, the last game read.

**Adding a quest.**

1. `python -m dsloader.questdraft GPLDATA.GFF -o /somewhere/outside/draft.txt`
   (never into the repository: the draft holds the game's text). For each
   reward it gives the script and offset, the amount, whose it is, the flags
   and numbers set within 12 commands, the flags the script sets and tests
   before it with the other scripts that use them, and the text around it.
   `--flag N` lists every place a flag is set or tested with the text there;
   `--script N` one script's rewards. `playtest/dec.py` shows the commands.
2. Read the script around the reward: which flag is set on every way to it
   and nowhere else (done), which is set when the task is given (given: often
   in another script, found with `--flag` on the flags the reward's script
   tests), and that neither is a scratch flag or cleared later.
3. Write the entry in your own words, `told` with nothing the party hasn't
   heard by then, and take the call out of `LEFT_OUT` if it was there.
4. `tests/test_quests.py` with `DSUN_GPLDATA` says whether the flags are
   where the entry claims; a reward told by its message needs its script in
   `SCRIPT_REGIONS`.

**A quest of a built area** (the Grey Isles, Draj) has `ours=True` and tests its
layout's own flags. A layout packs its flags as bits of the free numbers,
so its conditions are `B(number, bit)` (`("bit", n, bit)`), read from the
same numbers as `N`; a number from 200 on is half of a long number. Keep the numbers and bits the same as the layout's
`flags` (`test_layout_bits` checks them by name).

Tests: `tests/test_quests.py` (the table's shape; open and finished from flags, numbers, steps
and the journal's rewards; nothing shown of a quest not given; the reading from memory and from
every save in `playtest/saves`; the last reading kept on disk; the tab on a real window; and with
`DSUN_GPLDATA` the table held to the scripts: each done flag set beside a reward in its script,
each given flag set by the game, none a region's scratch flag, all 57 rewards of the game's
routine in a quest or in the list left out, a reward told by its message alone unlike any other
in its region, the draft tool's output, and no line of the table one of the game's).

Not done yet: the other 29 of the scripts' own awards (allies joining, the
strongholds' ends), and "given" flags for most quests (of the game's, only
Gilal, the chief's daughter, the temple, Notaku's three errands,
Semyon and the alliance have one): the rest show under Finished only.

**Wake of the Ravager.** `dsloader/ravquests.py` is the sequel's table, put in
`quests.QUESTS` (with `BY_KEY` and the saves' chunks) by `ravlog.apply_layout`
while the sequel runs; its flags and numbers are at the same offsets of its
money's segment (`game.MONEY_SEG`, 2E8h:34Bh and 347h; SAVE chunks 30 and 31; the flags' bytes in memory
the same as a loaded save's), so `quest_look` reads it as Shattered Lands'. Its
rewards: script 27's routines at 112 (each party member) and 148 (one person),
the amount in number 3, the regions' scratch flags cleared at 228-353
(`questdraft.SEQUEL`, chosen by the missing GPLX): 125 calls in 60 scripts and
103 of the scripts' own awards, every one of its 350 scripts read (`gpl.py`:
with no GPLX a query's test takes a value when the next byte can start one,
and B3h is a field term as B1h). 43 quests: 37 by a flag set beside the
reward, one by a number (Surrakina's bargain), five by their message alone;
`LEFT_OUT` gives the reason for each of the other 90 calls (small finds and
skill checks, talk checks that can be tried again, amounts shared in a
region, flags cleared later, one never given: GPL 45 at 2451 waits for flag
127, which no script sets). None is left out for a cause not known. Six have a `given` (Arslan's errand, the
medallion, the villager in the rubble, Fayina's debt, the hermit's student,
Velden's armour);
the walkthrough in the private repository helped name them, the words the
project's own. The rest were looked for (each reward script's
flags tested before it and set in another script, the talk beside them read):
most are finds, fights and puzzles that no one asks for, so they have nothing
to show before they are done. Tests:
`tests/test_ravquests.py` (with `DSUN_WOTR`, the same checks as Shattered
Lands' against the sequel's scripts, and none of the table's lines theirs).

## The combat log in the game

([In the features page](FEATURES.md#the-combat-log-in-the-game).)

### What the game allows

What was measured before the panel was built (Stage 0 of
[the design brief](../reports/archive/combat-log-design-handoff.md)), with the patched game and the
dice log running:

- **Pages.** The game keeps a table of pages at `0980:0004` (DSUN.EXE
  segments, less the load segment; the shadows read it): each page's memory
  segment (`+4`; a child page, flag `40h` at `+C04h`, names its parent there),
  its bounds (`+404h` x0, `+604h` y0, `+804h` x1, `+A04h` y1). Pages 0 and 1
  are the two screens (`A400h` and `A000h`, 320 x 200 in mode X); the others
  are windows over them and buffers in the rest of video memory (`A7E8h`, a
  third 320 x 200; smaller ones to `AE55h`).
- **The flip.** The routine at `0980:5814` (DSUN.EXE 14414h) shows one screen
  or the other (the CRTC start address; `0980:118E` says which, 1 for `A400h`)
  and swaps them for −1. It is called from 45 places, all in overlays, for
  screens and windows: in five seconds of walking on the map the page shown
  changed three times, on opening and closing windows.
- **The map draws into the screen shown.** The view's floor, walls and
  figures go straight into `A400h`, the screen on show (the shadows' `v_seg`
  read live), a rectangle at a time as things move (`PROBE_REDRAW` 2475Fh,
  `PROBE_REDRAW_ALL` 24B18h, the floor routines 2700Eh and 27162h). So there is
  no last moment of a frame on the map: a panel over the view has to be drawn
  again after each of those redraws that overlaps it (their way back, as
  `FLOOR_POST` does for the floor), or the figures walking under it would
  wipe it (the panel is: see below).
- **Keys.** On the map End and PgUp scroll the view (16 pixels down-left and
  up-right: the numeric keypad's diagonals; PgDn and Home likely too, at the
  map's edge here), so they stay the game's; L did nothing on the map, and is
  the panel's.
- **Font.** The game's text font is RESOURCE.GFF's FONT 100, 9 pixels high
  with its shadow (`art.py`): a panel 67 pixels high holds a header and 6
  lines.
- **Memory.** The Loader turns EMS off, or DSCLOG has too little upper memory: [EMS
  off](DEVELOPMENT-INTERNALS.md#ems-off).

### The panel

- **Only while the map is the screen.** `DiceLog._update_panel` asks for the panel
  (`TSR_PANEL_ON`) only with the game's `DS:0BC9h` at 1 (`_map_up`): with a window, a screen, a
  menu or a talk up (2) it is taken off, and put back when the map is the screen again;
  `combat_log_open` is untouched, so L's choice stays (drawn regardless, it covered the save and
  load windows' QUICK button and list, and a member's END menu).
- **Where it lives.** The Loader draws the panel's picture (`combatlog.py`:
  180 × 78 palette indices in the area's own colours, matched to the palette
  DSCLOG last read (the next area's own from its file while it loads: [GRAPHICS](DEVELOPMENT-GRAPHICS.md#day-and-night-and-lights)), among the colours the game doesn't cycle: 16-223 in Shattered Lands,
  32-223 in the sequel, which cycles 1-31 for fire, so letters there ran orange to yellow
  and back (`Panel.ink_first`; the floating labels the same, `Labels.ink_first`)) into DSCLOG's far block, beside the dice log's ring
  (`FAR_PANEL`; its segment `panel_seg`, header `+328`: [the far
  block](DEVELOPMENT-INTERNALS.md#the-far-block)).
- **Readable inks** (`combatlog.inks`; Daaki's AODA check, WCAG AA). Every line's ink reads at 4.5:1 or
  better on each of the well's four shades. In Shattered Lands a line keeps its nearest colour where that
  reads, and one that falls short takes `readable`'s: the nearest (CIE Lab) of the area's colours that reads
  and stays `APART` from the kinds chosen before it. In the sequel, whose palette lacks the well's shades,
  the well is `SEQUEL_WELL`'s (its darkest blue-grey and greys) and every line's ink is `readable`'s at 5:1
  (`SEQUEL_READABLE`). Tests: `test_combatlog.py`'s `test_*_inks_read_*`.
- **Putting it on screen.** DSCLOG copies the picture into the screen on show,
  a plane at a time (`PANEL_BLIT`, its height kept on the screen; the Loader
  stores each row as its four planes' bytes in turn, `combatlog.planar`, so a
  plane's part of a row is copied whole with `REP MOVSW`), from the main loop
  (`PANEL_TICK`, in `PROBE_SCROLL`) when the floor has been drawn since or the
  Loader has a new picture (`panel_new`, `+330`).
- **Kept whole.** The game draws what moves a rectangle at a time, through one
  routine (2475Fh, 1DF3:142F: a window page the rectangle's size, the floor,
  walls and figures drawn into it) or the same steps inline in the routine
  drawing again all that moved (from 24B18h). A rectangle over the panel,
  while it is on screen, is drawn as its parts round it instead (`CLIP_CHECK`,
  `REDRAW_PARTS`: above, below, left and right, through 2475Fh, `RP_BUSY`
  letting them by), so nothing the game draws there covers it: the routine
  itself is left out (its caller's way back kept in a frame of its own shape,
  for the overlay manager), and the inline one goes on at its end (24C65h).
  The routine first puts back the ground under the game's own boxes at the top
  (191F:07DD). In a step of the view's scroll (the inline one with no flip:
  only the scroll calls it so) that ground is the step before's, so `RP_CALL`
  has the game keep it anew (191F:075A) before each part (`RP_SCROLL`).
  With the routine's last argument the screens are flipped and the rectangle
  copied to the other, so the panel is put on the screen not shown first
  (`PANEL_DRAW_OTHER`). What still reaches it is the view drawn whole
  (a scroll, centring on whose turn it is), put back on the next pass of the
  main loop. The game's own scrolling (at the screen's edge, following who
  walks) copies the screen as it is, the panel too, and draws only what comes
  into view, which left copies of the panel on the map; so when `PANEL_TICK`
  finds the view moved since its last pass (`CAM_X`, `CAM_Y` against
  `panel_cx`, `panel_cy`), it has the view drawn again whole (`VIEW_AGAIN`),
  round the panel, and then puts the panel. That alone comes a pass late (copies stood
  for up to 49 frames at a fight's turn, the header in a row, "Needs Needs
  Needs"), so the game's moves of the view are caught as they end, as
  the sequel's (`PANEL_FOLLOW` at the three "add sp,8" after 2191:0648, the view
  following a figure; `CENTRE_THING`, `CENTRE_XY` at the end of the centring routines
  191F:01FF and 191F:0281, a turn's centring), and `VIEW_MOVED` draws again only where
  the scroll copied the panel to (its place moved by the old view less the new: one
  rectangle, `REDRAW_CLIPPED`), then puts the panel; a copy now shows for 2 frames at
  most, while the game itself is still drawing. Those frames still showed in the edge scroll (the
  pointer at x 0 or 13Eh and more, y 0 or C7h and more, which steps the view every pass: a doubled
  border, the sequel's up to four copies; the user's report, 2026-12-20), so there the panel goes off:
  `EDGE_HOLD` (`SHARED_edge_hold`, from `PROBE_SCROLL` with the pointer just read) takes it off at the
  first step (`panel_shown` 0, the view under it drawn again) and `PANEL_TICK` leaves it off while
  `edge_held` is `EH_HOLD`; the pointer off the edge, or the view still for `EH_TICKS` (4 BIOS ticks)
  with it there (the map's end, `EH_STOP`), puts it back. Not during a drag, and not where
  `PORT_HOST_PANEL` (0D5Ah) reads 1: Dark Sun Recompiled draws the panel over the picture itself, and
  keeps it shown. SL's reading (`EDGE_TEST_FAR`) is in DSCLOG's tail. The inline routine's way back
  (`RESUME`, which the floor's and the rectangle routine's probes also use,
  and which the parts come through) is kept on the stack while the parts are
  drawn: overwritten, the game went on from the wrong place and wrote over its
  own memory until it quit.
- **Flips.** Much of what the game draws in a fight (a step of an attack, a spell's effect, the
  view drawn whole) goes into the screen not on show, and then the screens are flipped
  (0980:5814, DSUN.EXE 14414h); the panel, drawn into the screen on show, would be missing until
  `PANEL_TICK`'s next pass (longer in a monster's turn: the main loop doesn't run while the game
  shows an attack or a spell). So `FLIP_PANEL`, in the rectangle routines' probes, puts the panel
  on the other screen first for a rectangle away from it with the flag to flip (as `REDRAW_PARTS`
  does for one over it), and `FLIP_SITE` (`INT 98h` and its site number over "mov ax,0A000h / cmp
  word [118Eh],0" in the flip, 14444h, where the screen to show is set and the VGA not yet told)
  puts it on the screen about to show, if it is on the one shown now. Only the frame or two after
  a message closes is left without it (measured in the arena's fight). A game window is never
  drawn over: on the map with one up (a message, a figure's menu, EXIT GAME, the game menu)
  `SCREEN_IS` is 2, and the panel waits until it closes. A rectangle over the panel that is to be
  flipped to (the flag, into page 1) is drawn whole, not in parts: the panel is put on that screen
  at the flip and the routine's copy to the other screen takes it along. In parts, each part
  would be a flip of its own (the pointer off and on, a wait for the monitor's refresh,
  `PROBE_FLIP`): a monster's turn flipped about 25 times instead of 15 and took 1.03 seconds
  against 0.89; drawn whole it costs nothing measurable.
- **The pointer.** The game draws its pointer into the screen on show itself:
  28D1:093D keeps what is under it (from page `[A05Dh]`, the map without the
  panel) and draws it; 28D1:0B7F puts what it kept back, so taking the pointer
  off over the panel leaves a patch of map. `PROBE_POINTER` (the stack check
  at the start of 093D, 2EA55h) puts the panel first when the pointer is to be
  drawn over it, or was last drawn over it (`[A137h]`, `[A13Fh]`;
  `POINTER_MOST`, 32, the box). `PANEL_DRAW_POINTER` puts the panel and then
  calls 093D, without taking the pointer off. `PANEL_TICK`'s refresh with the
  panel unchanged (at most once a BIOS tick), is `PANEL_DRAW_AROUND`: the
  panel without the pointer's box (`PB_SKIP` in `PANEL_BLIT`), so the pointer
  stays on screen.
- **On and off.** The Loader sets `panel_on` (`+326`) while the panel is to be
  shown (in and out of fights: `combatlog.py`); cleared, or the Loader silent for 5 seconds (`stats_stamp`, which it
  writes about once a second), DSCLOG has the view drawn again without it.
- **The game's windows.** A figure's menu, a question or EXIT GAME are shown
  on the other screen, the view drawn there again first: the panel is not on
  it, and is back when the window closes. Full screens (USE, View Character)
  stop the main loop, and `PANEL_LIVE` counts the panel as on screen only on
  the map (`ON_MAP`: the game's `DS:0BC9h`, `SCREEN_IS`, is 1 on the map, 2
  with a character's screen or a talk over it, 0 on the title, the menus and in
  character creation; the game's DS is learnt in `PROBE_POINTER`): else the hooks that draw the view round the panel
  and keep its clicks from the game drew a full screen round it too, the panel
  left over it and the clicks there lost. (Drawing it into both
  screens doesn't work: the game keeps other pictures in the one not shown.)
- **The lines (Stage 2).** The Loader keeps the fight's dice log lines
  (`combatlog.Log`, the last 200, from the moment it sees a fight to 5 seconds
  after) and draws them into the picture: a header line (`round_status`: the
  round, who is acting, who is next), then the last 6 rows of the well. Each
  line's level (`shorten`) is worked out from the log's own wording (the
  attack, save, magic resistance, damage and d100 patterns), an attack's
  damage put on its line; its kind (`line_kind`, the Loader's colours) from
  the full line; whose line from the name it starts with (a filled pip for
  the party, hollow for a monster). The game's font comes from RESOURCE.GFF
  (`art.Font`); without it the panel has no lines. A new picture is written
  only when something in it changes.
- **Scrolling (Stage 3).** DSCLOG's mouse handler (`PANEL_MOUSE`, in
  `MOUSE_EVENT`; DSCLOG2's `PANEL_EVENT`, in its own `MOUSE_EVENT`, with
  `PANEL_HERE`, the panel shown on the map, in place of `PANEL_LIVE`'s page
  test, for L too: the main loop's call for the pointer misses a quick click and lets the
  game walk there) notes where the pointer is (header `+332`, game pixels, as
  the driver gives them), and a left press on the panel, while the page on
  show is the one the panel was last drawn into (not under a game window), is
  counted with where it was (`+338` on) and kept from the game with its
  release, `+336` set while it is held. The Loader (`Panel.mouse`, each pass
  of the log) makes it a drag of the handle, a page, or a click on the
  **Latest** chip; the mouse wheel comes from a Windows low-level mouse hook
  (`wheel.py`, its own thread), counted only with DOSBox's window in front
  and the pointer over the panel. Scrolled back, the top row stays put
  (`Panel.first`; `None` follows the newest). Once the log holds 200 lines each new
  one pushes the oldest out: `combatlog.Log` keeps those lines and their count
  (`evicted`, `dropped`), and the panel takes their rows off `first` and the
  Latest chip's count, so the same line stays in view (#870, `test_combatlog.py`).
- **Drawn again.** Besides the floor and the redrawn rectangles, the game
  draws parts of the view in a fight as the pointer moves over it (what it is
  over), through routines not hooked: `PANEL_TICK` puts the panel again when
  the pointer has moved, and anyway (round the pointer: see **The
  pointer**), at most once a BIOS tick (`PANEL_TICKS`; counted in passes of
  the main loop, it was most of what the game's CPU did with the pointer
  moving).
- **Sizes (Stage 4).** The Loader sets the panel's top and height (`+344`,
  `+346`, before `PANEL_NEW`; the picture's block is PANEL_W x 130, the most);
  its foot stays at row 198. Smaller than it was, DSCLOG draws the view again
  under it first. Collapsed is 15 rows (the newest line in the header), docked
  78 (7 lines), expanded 130 (12 lines and the filters' row). The lines are in a font of
  the Loader's (`smallfont.py`: the X11 misc-fixed 5x7 glyphs, public domain,
  with the game's shadow, 8 pixels a line); the header, the buttons and the
  filters stay in the game's. The header's level chip
  and - / + buttons, and the filters, are pressed through `PANEL_MOUSE` as the
  scrollbar is. **L** (`INT 16h`, `our_key`, while the panel is on screen:
  `PANEL_LIVE`) is counted at `+348` and kept from the game; the keyboard hook
  is on while the panel is shown, not only with Tab targeting. With the panel
  hidden, L is counted too (`L_ON_MAP`) while the map's main loop has run in
  the last BIOS tick or two (`MAP_TICK`: no game window, menu or save name
  waiting on keys, where L is the game's) and the Loader is there. The Loader
  shows the panel while `Panel.open` (saved as `combat_log_open`, on at
  first): L with it hidden shows it, L or the header's **L** button
  (`combatlog.key_rect`) with it shown hides it, in a fight or out of one (in
  the sequel too: DSCLOG2 has the whole view drawn again, `VIEW_AGAIN`, when the
  panel hides or shrinks, so it goes at once there as well, #373). Out
  of fights the log takes the lines with a roll in them, a birthday's and a festival's
  (`Log.add(rolls_only=True)`, `combatlog.BIRTHDAY`, `combatlog.FESTIVAL`). The level and size are saved in the settings
  (`combat_log_level`, `combat_log_size`). Out of a fight the header says the
  game's day and time of day (`clock_line`: `16 Fortuary, 14:20` from `GameData.game_time`, the day of the Merchants' Calendar's year,
  `tyrcalendar`, the clock's 0 at 08:00 of the game's opening day, `tyrcalendar.START_DAY` (15 Macro; the sequel's 15 Octavus), `game.CLOCK_START`; highest and lowest sun by name, `tyrcalendar.today_name`; as the light has it; the save names use
  the same, `journal.time_of`, an autosave's area that would keep fewer than `quicksave.ROOM_LEAST` letters dropping
  the hour; the journal's headings add the year, `journal.date_heading`), but in the arena (region 2Ah, `combatlog.ARENA_REGION`), once it has
  been read, the arena's count of fights, read there and in the slave pens (29h, `ARENA_REGIONS`) (`arena_line`, docked or expanded; it once had a
  button, A, dropped as the game's A key turns animations on and off):
  the game's global number 12 (`GameData.number(ARENA_FIGHTS)`, a word at the
  far pointer `game.numbers_pointer` reads; scripts' 07h/87h variables), which
  script 3 adds one to when the party walks out of the arena after a call.
- **Not checked mid-fight:** saving and loading, and area changes, as the game
  allows neither in a fight. DOSBox's window size doesn't matter (it is drawn
  into the game's screen).

### The Merchants' Calendar from the date

([In the player's page](PLAYING-WITH-THE-MOD.md#the-merchants-calendar).) Both games. A press on the
header's date (from `HEADER_X` to `Panel.date_end`) sets `Panel.calendar_requested` when the button
is let go, so DSCLOG sees the release before Tk takes the focus; the dice log's pass then opens the
calendar (`DiceLog._open_calendar`, `calendarscreen.show`; the [game menu](#the-game-menu)'s Calendar opens it too,
in a fight as well) with the map up and no fight, after the item gate has let go (a pause
must never overlap it). `calendarboard.Board` draws the twelve months' pages from the player's copy
(the character board, parchment, palette and type: no shipped pictures), today's month first. The board is one surface
at either size: `seamless.widen` joins pieces of it along the way where they match best, and `_drawn_out` stretches its light from
top to bottom. The parchment's tile has bits of stone in its corners, of another shade: `_paper` leaves them out, and
`_burn` gives each sheet a burnt edge all round.

The pages open as every page of ours does ([below](#pages-over-the-paused-game)). A Recompiled from before `PAG1` gets
the calendar as a `TYR1` packet (`calendarscreen.older_packet`: wide, today's month, the four buttons' rectangles,
the twelve RGB pages).

Tests: `test_calendarboard.py`, `test_calendar_mailbox.py`.

### Pages over the paused game

`pagescreen.show(log, title, make)` shows what `make(folder, wide)` gives: a `Pages` with its pages (RGB24 bytes) and
each page's buttons, a rectangle with a target (a page, `CLOSE`, or `ASK` + a number) and a key. Escape always closes. The mouse wheel is Up and Down.
`Pages.ask(number)` gives the next pages for a click on an `ASK`, for a screen with too many to send at once,
or None to close them.

What is slow in a page (the stone, the burnt parchment, the maps, the scripts' index for the Journal) is drawn ahead by `pagescreen.warm`, in a
thread the dice log starts once a game is loaded; a page opened meanwhile waits for the part being drawn (`_making`). Recompiled keeps
the menu's picture until the page comes, so `show` sends a packet of no pages when none can be made.

A button lights up under the pointer and shows that it is pressed; it acts when the mouse is let go on it. `Pages.looks` gives both
pictures from the button's own pixels (`buttonlook.py`): the stone buttons take the colours the games' own have under the
pointer (their USE screens' MAGE and LEVEL: the face 24 steps lighter, yellow letters) and sink while pressed, which the games' own don't;
a list's lines get lighter parchment, darker while pressed. A screen whose places need another look overrides `looks`.

- **DOSBox, DOSBox-X and an older Recompiled:** the first page is made, then a full-screen Tk window
  takes the focus (so SDL lets go of the mouse) and the game stands still until a button
  closes it, Escape or the window closes. In DOSBox the helper holds the map's main loop (`quicksave.hold`: `SAVE_REQ` 8001h,
  `STAND_STILL` in both helpers), interrupts on, so the music plays on. When the loop doesn't come round within 0.6 seconds (a
  creature's turn in a fight), and in an older Recompiled, the whole program is paused (`process.suspend`), its music too. The
  game's window gets the focus and the pointer back after (`_game_window`: Windows, and Linux with
  `xdotool`; DOSBox's own Ctrl+F10 if its mouse was captured); when that fails the combat log says
  "Click the game to recapture the mouse."
- **Dark Sun Recompiled:** the Loader starts it with `DS_CALENDAR`, a private file
  (`pagescreen.environment`). Recompiled writes `W` or `C` there (wide or 4:3), then `P` when it takes `PAG1`
  packets; the Loader answers with one (`pagescreen.packet`; the format is in Recompiled's `runtime/calendar.c`).
  A click on an `ASK` puts `R` and the number there, and a thread of the Loader's (`_answer`) writes the next packet,
  marked as an answer: one that comes after the player closed the screen is dropped.

Tests: `test_pagescreen.py`; Recompiled's `tests/calendar.c`.

### The world map

([In the player's page](PLAYING-WITH-THE-MOD.md#the-world-map).) Both games, opened from the game menu
(`worldmapscreen.show`). Shattered Lands has two sheets, the lands of Draj and the Tablelands; Wake of
the Ravager has the Tablelands.

- **Where the party has been** (`worldmap.py`) is the game's own memory: its running file `DARKRUN.GFF`, and each save,
  has a chunk type `RGxx` (the area's number in hex) for every area the party has come to by a road or a door, so old
  saves show their places too and nothing is added to a save. The area a new party starts in has none: the starting
  place and the area the party is in now are added. `SL` and `RAVAGER` give each place its areas; an area with no place
  only has its name in the bar (`ELSEWHERE`, or the name an added map gives itself).
- **The drawing** (`worldmapart.py`) is our own, in `art/world-map/`: for each sheet and size the bare land, the land
  with every place and road, which place each point belongs to and whose land it is, and `places.json` with the names'
  spots, worked out so that none touches another with every place seen. `picture` puts them together for a party in
  plain Python: burgundy dust round Draj where it hasn't been, the same dust on the Tablelands with the land's shape faintly through it (the
  cities are named there from the start). `prototypes/world-map/draw.py` makes the pictures (Pillow and numpy; about
  20 seconds). Another drawing needs only new pictures and `worldmapart.py`.
- The board's stone and the type come from the player's own files (`calendarboard.stone`).

Tests: `test_worldmap.py`.

### Travel by the world map

([In the player's page](PLAYING-WITH-THE-MOD.md#travel-by-the-world-map).) `travel.py`. A trip is the walk: the party goes through every
area on the way by the game's own roads, so an area's hours, master script, foes and scenes come as they do on foot.

- **The roads** (`SL_ROADS`, `WAKE_ROADS`): each pair of areas the game joins in the open, the square it comes in at and
  its hours, which are the helper's (`test_travel` holds the two tables together, and the squares to the games' scripts). `route` finds the
  shortest way in hours through areas the party has been to. `shut_roads` leaves out the two behind the bones at the fields' east
  end until the party has broken through: the live grid with the party there, else the area's saved squares (`SAVE` 2289).
- **A script a road** (`script`, `wake_script`; Shattered Lands' 300 on, the sequel's 3910 on, in the tables' order): the story's
  tests first, with what they say, then what the game's own edge does on the way out, then the move. It asks nothing. `_WAR`, `_HELD` and
  `_GROUND` are the refusals: a new scene that must keep the party in an area gets its test there. `INSIDE` has the squares of
  the sequel's outdoor maps that are a building or lie behind walls (Humbleton's tree houses and tunnels, the Jann's tents, the
  grounds of El's Temple), where the party is told to find open ground first. The two areas whose
  edges have scripts of their own (`OWN_EDGE`) run them.
- **Starting one.** The Loader writes the script's number in the helper's `SAVE_REQ` ([quick save](#quick-save-quick-load-and-autosave) has the rest of
  its values), and `SAVE_TICK` runs it from the map's loop, where the player could have opened a menu.
- **The trip** (`Trip.tick`): the next road is asked for once the area is up for `SETTLE` seconds. It ends at a fight, a
  talk or a box, an area it didn't ask for, a road that did nothing for `STUCK` seconds, and random foes within `SEEN`
  (18) squares, the distance from which the game's own packs hunt the party (`foes_near`): then `QuickSave.notice` puts `WAYLAID` in the game's own banner first. The combat log holds the hours back and gives them in one line.
- **The screen**: `Choice` in `worldmapscreen.py` is what a click on a place gives, the areas or why not.

Tests: `test_travel.py`. To make a trip with no clicks: `echo "trip White Sands" > $WORK/page` with `playtest/pagedice.py`.

### The game menu's Journal

`journalscreen.make(log, folder, wide)` reads the running game once and gives a `View`, which never
changes: `page(0)` is its picture (RGB, 320 by 200 or 480 by 270), `buttons(0)` its buttons (left, top,
right, bottom, target, key), and a target of 8000h + n asks for the view `ask(n)` gives; FFFFh closes.
`journalboard.py` draws it on the calendar's board (`calendarboard.background`, with its own sheets).

- **Quests**: `quests.listing` from the flags read as it opens (`DiceLog.quest_state` when they have no
  place in memory) and the journal's rewards.
- **Talks** (`journalscreen.talks`): the journal doesn't say where a talk ends, so one is what a person
  says and is told, with the narration round it, in one place, no more than `TALK_GAP` (120) game
  seconds from line to line. Someone who speaks again within `SCENE_GAP` (5) of another makes the
  scene one talk, each speaker named in it. Narration joins the talk before it unless the scripts say it is another
  place's (`saidin.Scripts.apart`: both found, in different scripts, and no command leads to both, though the
  one's script may call another part of the other's). The arena's vulture (script 3)
  hangs over the dying prisoner (script 5), and the game's clock stood at the same second for both when
  played, so "knocks its feathers off!" stood at the end of his talk. Rewards and message boxes stay in the Loader's Journal tab.
- The entries are `Journal.own`: until the game's id is known no other game's chain is shown.
- A face with no name is "Someone"; one with no picture says "No portrait."
- Only the rows and the page shown are laid out, so 8,000 entries open in about a tenth of a second.
- Tests: `test_journalscreen.py` (every picture it can reach is measured against its sheets).

## Names over figures

([In the features page](FEATURES.md#names-over-figures).)

- **The quiver's count.** After each party shot the dice log floats "Arrows: N left" (the quiver's
  count) or "Out of arrows" over the archer (`quiver.py` through `labels.py`, in the charges' blue
  and priority; none with names over figures off), for a missile weapon whose type's first word has
  bit 3 set (`SHOOTS_AMMO`: what both games' count of a shot's ammunition asks, SL's 58C97h, the
  sequel's 5D3BAh; a chatkcha has none, and the sequel's sling neither). The sequel's attack routine
  logs its d20 at the same code (5D05Ch, SL's 589C0h) with SL's frame, so the same step serves it. The turn kept when the quiver runs dry: [An
  archer's last arrow](DEVELOPMENT-CONTENT.md#an-archers-last-arrow-and-a-dry-quiver).
- **What starts one.** A spell's cast: `CAST_SITE` (INT 98h and its site
  number over `mov cx,[bp+6]` at 772AAh, the start of the routine at 772A5h
  that casts a spell or a power, the game's `598:89h`: `[BP+6]` the caster's
  combatant, `[BP+8]` the target's, `[BP+0Ah]` the spell) records an entry of
  kind 8, `KIND_CAST`, with the spell as its value. Every cast goes through it:
  the party's from the USE screen or a click, the monsters', a weapon's or a
  spell arrow's on a hit. The dice log floats the spell's name over the caster
  (`dicelog._float`), and "Miss" over the target of an attack whose roll
  missed. A combatant's number is its map thing's (the game's table of
  combatants, `3972:0C36h`, has one entry a thing).
- **What came of a spell** (2026-12-30). `_save_line` and `_magic_resistance`, and the cast's own immunity tests, float "Slow: saved",
  "Slow: resisted" or "Slow: unaffected" over the target (`_float_result`); `effect_changes` floats what a creature suffers (`SUFFERED`,
  the names of both games) as it starts in a fight; `hp_changes` floats a spell's healing, and on Recompiled the damage (`_float_hp`; in DOSBox
  the game's red burst has it, and one slot a figure is too few). A failed save floats nothing: the damage or the effect does. The sequel's
  second save (`_other_save`) floats nothing either, since its log doesn't know the result. The setting is `floating_text` (off, short, all); an
  older `floating_names` false reads as off.
- **On Dark Sun Recompiled** a passing label has a mark in its mask's last row (`labels.MARK`: its kind, its tenths of a second). The program
  keeps it from then on (`runtime/fight_text.c`: up to 12, rising, pushed up by newer ones over the same figure, fading) and sets 80h in the
  tenths; the Loader then frees the slot (`Labels._pump`). A mark not taken in half a second means an older program or another screen: the
  labels then stand in their slots as in DOSBox until one is taken again. The two rows above have its ink in full color (`labels.MARK_FULL`),
  so that both games show the same: the sequel's palette has no bright green, and its nearest to healing's was grey. In DOSBox healing takes
  the nearest of the palette's greens (`labels.ink`). A standing one (a name, the chance to hit) has its full color in the mask's first row, which
  never has ink (`labels.STANDS`), where the program takes it (`combatlog.takes_colors`). A cure's number, cast from the USE screen, waits so for the map.
- **The Loader's side** (`labels.py`). Each label is drawn in the game's font,
  its ink with a dark edge a pixel round it (the colours nearest gold or
  light grey and near black in the palette DSCLOG last read), as a one-bit
  mask of the ink, 16 bytes a row (128 pixels; longer names shortened word by word,
  then cut) and 11 rows. They go into one of four slots in DSCLOG's tail
  (the header's `+1834` its segment, `+1838` their offset; `LBL_SIZE` 184
  bytes each: the label's number, width, height, how far above
  the feet, the two colours, the map thing, the mask). The helper puts the
  edge on each pixel off the ink with ink among its eight neighbours
  (`LP_VROW`, `LABEL_PUT`), the edge `labels.masks` makes (written by the Loader as a
  second mask it would cost 704 bytes of upper memory). The number is written
  0 first and last of all, so DSCLOG never takes a half-written one. A label
  stays 1.5 seconds, a charge used 3 (`CHARGE_FOR`); a new one takes the slot
  of one over the same figure, else a free one, else the oldest, but a "Miss"
  or spell's name never takes a charge's (its priority). Below them all are the
  standing labels, which take free slots only: the names of what can be used
  ([Alt](#showing-what-can-be-used-alt)) and the chance to hit [under the
  pointer](#under-the-pointer). When a label is taken off, moved or reworded
  the dice log has the view drawn again (`Labels.took_off`: what DSCLOG draws
  over the old place didn't stay in a still scene), and a new Loader empties
  the slots an earlier one left filled.
- **DSCLOG's side** (`LABEL_*`). The map is drawn straight into the screen on
  show, and figures are drawn again as they move, swing and take damage, by
  routines that weren't all hooked in the first trial (a label over melee was
  whole in only a third of the frames). So the labels are put again from the
  game's timer: `PROBE_TICK` (about 120 strikes a second) calls `LABEL_STAMP`
  every other strike. It writes only (no reads of video memory, so the VGA's
  latches are left alone), keeps the VGA's registers as the shadows do
  (`VGA_SAVE`; it waits for its next strike while another pass has them kept,
  `VGA_BUSY`, as the slots are shared), finds the screen on show from where the VGA starts it (CRTC
  0Ch, the high byte the game's page flip sets: A000h or A400h), stays off the combat log's panel, and
  does nothing while the game's busy flag for it is up or off the map. It
  also places a new label (`LABEL_WHERE`: centred over the thing's feet, its
  bottom `UP` rows above them, under the feet if it would reach the game's
  boxes at the top, row 40, and kept on the screen; a figure whose feet are
  above the page's top, the view dragged away, gets none), as the main loop doesn't
  run while the game shows an attack or a spell.
- **The main loop** (`LABEL_TICK`, after `PANEL_TICK` in `PROBE_SCROLL`, which
  runs its pass with interrupts on when the game had them on, off only round
  the pointer's read with the drag's state and `TARGET_CLICK`'s calls to the
  game's mouse handler, so the game's clock loses no ticks to the redraws and
  the retrace wait)
  places labels too, and has where one was drawn again when it goes, moves or
  changes (`LABEL_ERASE`: the game's routine for a rectangle of the view,
  `1DF3:142Fh`, with page 1 and a flip, as its own call at 28185h; page 0
  without one drew to the screen not shown and left the label). When the view
  has scrolled, the game's scrolling has copied any label with it, so all are
  taken off and the view drawn again whole (`VIEW_AGAIN`); the timer doesn't
  put labels while the view isn't where the main loop last saw it.
- **Memory.** The first two slots and the code cost about 1.5 KB of DSCLOG's
  upper memory; the other two,
  720 bytes, fit in the room left.
- **Measured** in DOSBox, a fight in the slave pens with every attack made to
  miss, a slot watcher grabbing the screen as each label came: "Miss" was in
  every one of nine grabs half a second in, through swings and damage
  bursts; a cast from the USE screen showed its name once the map was back.

## THAC0, saves and thief skills

([In the features page](FEATURES.md#thac0-saves-and-thief-skills).)

How: the patched game calls DSCLOG (`INT 65h`) just after the panel's
weapon lines; DSCLOG prints the lines with the game's own text routine,
whose address, like the selected character, it reads from the game's code
around the patch (overlays move, so nothing is fixed in advance). The View
Character screen does the same through `INT F3h`, called once it has drawn the
character's two panels (the saves under the item icons; MOVE, the creature
record's +1Bh, and THAC0 at x D8h on HP's and PSI's lines, 7Fh and 86h, clear
of HP's value at its longest), and the routine that lists the weapons through
`INT FAh` after each one. The THAC0 at the top is the creature's own (its base, +1 of STATS), the weapon
lines' each with all that counts. The Loader keeps the numbers in DSCLOG's memory,
with the time it last did: older than 5 seconds, DSCLOG shows the sheet's
numbers instead. Before a screen is drawn, DSCLOG asks the Loader to
update them and waits for its answer, half a second at most (`STATS_SYNC`:
`stats_req`, `stats_reply`). The game stands still while it waits, its
pointer too, so the Loader answers from a thread of its own
(`DiceLog.answer_stats_in_background`, a look each millisecond, about 4 ms to
work the numbers out), not from its main loop's next pass: that took 26-79 ms
with the Loader's window open, on top of the game's own pause after an item is
picked up or put down (50-90 ms at 20,000 cycles: its mouse handler, DSUN.EXE
3573Dh, only queues the moves, and the pointer is drawn again once the game
has done with the item). That pause is shorter too: the game flips its two
screen pages as it redraws, and its flip (14414h) waits for the next vertical
retrace each time; `PROBE_FLIP` (INT 8Bh in place of the flip's call to the
wait, 1445Fh) skips the wait while a full screen is up (`SCREEN_IS` 2: the
inventory, View Character, USE, a talk) and waits as the game does on the map,
whose pace may hang on it. Measured with a save (Zulak's inventory,
20,000 cycles, where the game last drew the pointer, `DS:A137h`): 56-103 ms
(85 on average) before, 42-45 putting an item down and 63-67 picking one up
after; skipping every retrace wait saves no more, and the rest is the game's
own drawing (a faster game speed shortens it). Nothing else in the game changes.
In Wake of the Ravager DSCLOG2's `PROBE_CHAR` and `PROBE_VIEW` draw the same, from the same Loader's numbers
(`stats_head`, STATS' first 24 bytes: the base THAC0, saves, the weapons' THAC0 and the thief skills), which
`RavDiceLog._write_stats_now` writes into DSCLOG2's tail (`rstats`, the header's `+162`); the header's
`+166`/`+168` are the request and the answer, as DSCLOG's. The reading is all in the tail (`RS_CHAR`, `RS_VIEW`,
`RS_THIEF`, `RS_RANGER`, `RS_ENTRY`, `RS_SYNC`, reached by `TAIL_CALL`), and a weapon's line gets its THAC0
from `RS_WEAPON` (site 104: the "add sp,12h" at 7AE9Bh after the weapon list's line routine, which is SL's with
one more word). With the Loader silent the sheet's numbers come back: the creature's THAC0, the sheet's saves,
and for a thief the skills from the tables with what is worn (`C_THIEF`, then `TH_GEAR`: [the thief
gear](DEVELOPMENT-CHARACTERS.md#hiding-in-shadows-to-backstab)). Tests: `tests/test_ravstats.py`. The flip is the same code (its call to the wait at 1698Fh, the wait at 13BA4h):
DSCLOG2's `FLIP_WAIT` (site 237, `flip_wait`) does the same, `SCREEN_IS` at `DS:0DABh` (seen: 2 with the
inventory up, the flips there counted in `flip_quick`, the map's waiting as before).

Which class levels up next, on View Character: the game looks up the XP for
each class's next level in its tables and shows the lowest. Where it adds the
closing bracket, DSCLOG (`INT D2h`) finds which classes that number
belongs to and adds their letters first.

## The creation screen

([In the features page](FEATURES.md#the-creation-screen).)

What the creation screen gains is drawn by DSCLOG with the game's own text
routine, each where the game draws nothing of its own: the AGE ([The age on
the creation screen](DEVELOPMENT-RULES.md#the-age-on-the-creation-screen)),
SUM ([Scores and hit points as
rolled](DEVELOPMENT-RULES.md#scores-and-hit-points-as-rolled)), STORE and
RECALL ([STORE and
RECALL](DEVELOPMENT-CHARACTERS.md#store-and-recall-on-the-creation-screen)), KITS
([Choosing one](DEVELOPMENT-KITS.md#choosing-one)), and the THAC0, below. The THAC0 shares the
age's sites (`CR_AGE`, `CR_AGE_CON`, `CR_NAME`, `CR_OPEN`), named in the age's
section.

**THAC0** (`CR_THAC0_DRAW`, always, whatever the rules): `THAC0: M18 R19` at `CR_AGE_X`
on the hit points' line, the THAC0 (`CR_THAC0_BASE`) less the game's STR
to-hit table's entry (DS:7C2h + STR) for M and its DEX missile table's
(`DEX_REACTION`'s, + DEX) for R, no less than 0. The game works the THAC0 out
again as the classes change, but `PROBE_THAC0` reads the kit from the party's
sheets, not the one being made, so the creature's `+1Fh` lacks a kit chosen on
the panel: `PROBE_THAC0` keeps the game's own, kit-less (`THAC0_GAME`,
`THAC0_SEEN` from `CR_OPEN` on), and `CR_THAC0_BASE` applies the sheet being
made's kit to it (`kits.thac0`: a Scholar 1 worse; a warrior THAC0 kit's is its
chosen weapon's alone, on the attack: `WAR_HIT`); with none worked out on
the screen (an EDIT), the creature's `+1Fh`, its kit in it. A kit chosen or
taken back (`KIT_SHOWN_DUE`, from `KIT_ROW`) draws the hit points and the
THAC0 again at the click's end (`KIT_REDRAW`), after a Battle Mage's, Mind
Warrior's or Arcanist's hit points are rolled again (`KIT_REROLL`) the age too,
whose PSP box that puts back. The hit points' box (the 7th, `CR_HP_BOX`) is widened to x 243
(`cr_thac0_box`; DONE's left is 244), so the game's putting it back clears the
line. It is drawn after each redraw of the hit points: the panel's, at
`CR_AGE` (65A89h, PSP after them), a click on CON (`CR_AGE_CON`), and `CR_HP`
(a site at 63AC3h, a click on the hit points, and 63EDAh); a click on STR or
DEX redraws neither, so `RL_SUM` (the scores' redraw) puts the hit points' box
back itself (`CR_BOX_PUT`, the far call's operand and the saved backgrounds'
segment read from the overlay's code beside its site, as `CR_NAME` does for
PSP's), draws the hit points again (`CR_PAIR_DRAW`, shared with PSP's) and the
THAC0. Verified in play (no log kept). Tests: `test_thac0_line`.

**Nothing chosen at the start** (`gamepatch.py`'s `cr_blank_*`, `cr_roll_any`, `cr_ready`,
`cr_keep_sphere*`; the sequel's the same names in `ravager.py`). The game gave a new character class
3 (fighter) and the discipline mask 80h (psychokinesis) as the screen opened (65CB1h, 660E0h) and
again on a race change (633B0h, 633FCh), and a priest's click put AIR in the sphere mask (4982h;
the sequel's 42C0h/42C2h): those bytes are 0 now.
A psionicist taken back (6358Bh's second half, 635CCh; 6B352h) marked P-KINESIS and put the other two
out of use; `cr_blank_psi_disc` clears the disciplines' window instead (63F85h, 6BD0Ch: no mark, all in
use) before the spheres' or the disciplines' window opens, as the first reads the marks still on it. The die switched on the class-slot count (one,
two or three classes) and with none rolled nothing but the age: `cr_roll_any` counts the class
bits into the first loop's count, so every case runs the one loop (the least scores are already 3
for no class, `least_scores`). The two loops it no longer reaches hold `cr_ready`, DONE's check (a
class, the discipline, a sphere for a cleric, ranger or druid, else the click's "nothing" path),
and two stubs round the copy back from the party stand-in, which zeroed the sphere and derived it
from the class: on NEW (`[0E9Ch]` -1, the sequel's `[112Eh]`) they keep the sphere as chosen,
0 while none is. The lcalls in that room keep their five bytes (overlay fix-ups write the segment
words). The kit byte stays `KIT_OPEN` through the dice: DSCLOG2's `NEW_SHEET` makes it 0 only at
DONE's copy (return address 6E162h).

**No click and no key while DONE runs** (`cr_done_begun`, `cr_done_clicks`, both games). DONE (6649Ch; the sequel's 6E0B8h) opens the pick
windows from inside the creation screen's own handler, and a click or key left waiting as one of them closes goes to that handler
again: over the die it rolled the finished character once more, and Escape would drop it. DONE marks its start with FEh in DS:0046h, the
CR of the C library's "Null pointer assignment" (a byte nothing reads in play), and the handler answers clicks and keys with 0 while it stands.
DONE's end puts 0 there as the screen's windows go (`cr_done_over`): the opening's FFh (message 1) isn't sent for every board, and
with the mark left standing the next new character's board took no click. Recompiled sets the same mark while its board's own pick windows
are up. The five bytes come from a write that changed nothing: FFh to DS:1A58h (1C96h), the
colour behind the hit points, which is FFh from the start. That byte itself can't be the mark: VIEW CHARACTER then draws
the hit points on black.

**The board closed at DONE** (`cr_done_board`, 66604h; 6E217h). DONE closes its two panels and then the window DS:11A4h (1431h) points to, the
window on show. A preserver's CHOOSE A SPELL opens inside DONE, puts itself there and leaves 0, so the board (3011 in Shattered Lands, 19503 in Wake) stayed
in the list of windows with the map drawn over it. Made with NEW in the middle of a game, no click reached the map again, and one where DONE had
stood began DONE anew. DONE closes the list's first window now (far DS:A12Fh; A105h), which is the board once the panels are gone.

**Five more of creation's faults** (2026-12-27, both games; all in DSUN.EXE):

- `cr_blank_new_spells` (65C85h; 6D8AEh). The template a new character starts from is the last one's sheet, left there by DONE; the
  opening sets it back field by field, but not the byte with the mod's new spells known (+45h; +3Fh), so a second preserver wasn't offered
  those the first had learned.
- `cr_new_alive` (65CF1h; 6D91Ah). The new character's creature record kept the status of the one before it in that place (+1Ch; +14h), and a
  dead one is offered no spells: a preserver made in a dead member's place got no CHOOSE A SPELL.
- `cr_marked_first`, `cr_marked_second` (63EFAh; 6BC81h, the rows marked on a page, as a mask). Leaving the spheres' page with an
  Elementalist's two marks put both in DS:4982h (42C2h), and DONE took the higher for the cleric's own. The row of the sheet's second
  sphere is left out now.
- `cr_done_ranger` (66423h; 6E042h). DONE out of use for a ranger without a sphere, as for a cleric or druid.
- `psi_table` (Wake of the Ravager, file 436F6h: selector 360h's table of the powers given). Power 0, Detonate, filled
  places meant for others: P-KINESIS had it given and one pick fewer, P-METAB in place of Mind Blank, a psionicist three times. Now 4, 4
  and 17 picks, Mind Blank everyone's.

## Spell slots on the USE screen

([In the features page](FEATURES.md#spell-slots-on-the-use-screen).)

Always on, while the Loader (or its command-line dice log) runs. Two patches:
`use` (DSUN.EXE 70FBBh, "add sp,0Ch" in the USE screen's routine that labels
its LEVEL button, which runs whenever the screen is drawn or the level changes:
`INT F2h`, `PROBE_USE`) and `window` (2BBA9h, "xor ax,ax / pop si" at the end
of the game's routine that brings a window to the front and redraws it, which
repaints the screen's panels after a character or a level is picked: `INT F4h`,
`PROBE_WIN`, which draws only on the USE screen's window once `PROBE_USE` has
drawn on it, `USE_WIN`). Both call `USE_DRAW`: for the selected character
(the segment 3931h:25Bh) it finds, in `SLOTS_TEXT` (the header's +148: four
of `SLOTS_SIZE`, 128 bytes, one a member), the heading and the line keyed by
the list on show (DS:4AE8h, a byte a member: 1 MAGE, 2 CLERIC, 3 PSIONIC) and
the level (DS:4AECh, the LEVEL button's), and prints them in the empty panel
under the spells with the game's text routine (2B7Ah:16Dh). The PSIONIC list
has no lines, so it shows none.

The routine's failure exit (2B8FCh, "mov ax,-1 / jmp", a null window) jumped to the
"pop si" that `window` replaces, so it ran the patch's NOP and returned without the pop
(SI not yet changed there, so nothing seen); `window_fail` sends it to the same "pop si /
leave / retf" at 2B8B7h, the routine before's end. `JumpIntoSiteTests` (test_gamepatch.py,
the game's DSUN.EXE from `DSUN_EXE` or `/tmp/playtest/inst`) scans every near jump and call
for one landing past a patch's first byte; short jumps, the switch tables and the overlays'
entries were checked against a disassembly once (only `path`'s jnz at 60D82h, in code that
patch steps over).

The Loader writes the lines (`DiceLog.slots_lines`, `_write_slots`, only when
they change): for each kind of magic the member casts, a heading (`SPELLS
LEFT`, or `NO SPELLS IN ARMOUR` for a multiclass preserver's wizard spells
when the class restrictions bar them, `game.no_spells`) and a line a spell
level (`PRI /5`), each keyed by its first byte (`SLOT_KEY` 80h, the list
shifted 4, the level; 0 the heading), "|" between them. The numbers are
`game.spell_slots`: the slots left from the game's own counts, and the most
with WIS's bonus (`max_spell_slots`), at the levels the class levels reach
without WIS (the game gives WIS's bonus slots at levels the class can't cast
yet too), with the kit's rule or without it (`kit=False`: a Crusader's one fewer
leaves a 7th-level cleric no 4th-level slot of the class's own, but WIS's is cast
there, so the level keeps its line). They are the Characters tab's.

## Detonate's blast on an item

([In How the game works](HOW-THE-GAME-WORKS.md#psionics); its line: [the dice log's page](DICE-LOG.md#checks-thief-skills-and-searches).)

The effect switch (its values at CS:0D96h of the segment at file 78BA0h, case
138 at 797F6h) queues effect 195 (the blast, 1d10) on the target, then calls
7AAEBh: of the target's items listed by A0:1A2Dh, those worn (+2 = 1), the one
whose item +10h is lowest and under 6 (the first on a tie); a 1d20 (the dice
routine, 0538:0089h through the overlay stub) under 15 less its item +14h
(the plus) has 4E0:7Ah take it away (one off a stack whose type's +0Fh has
bit 2, else the whole item; nothing left in its place). The item templates'
+10h: cloak 3, bone helm and leather chest 4, bone scale arm and leg 5, short
sword 6. `DET_ITEM` replaces its "mov dx,0Fh / sub dx,ax" (7AB95h) to record
the check (KIND_ITEM, extra the item | 4000h); the d20's own dice entry (its
caller's code `DETONATE_ROLL_RETURN`) is left out for it.

## The psionic power check

([In How the game works](HOW-THE-GAME-WORKS.md#psionics).)

The check is 5D59Dh (combatant, power 0-33, bonus), from the routine using a
power (5CC2Dh): its return is the d20 when the power works, 0 when it fails
("psionic power check fails", half the PSP), FFh when static disrupts it. Its
d20s come from random(low, high) (`1A0A:2FA9h`, selector A0h), whose code after
`rand()` no filter matched until `RANGE_SITE`; the dice log tells the three
calls apart by the code after each (`POWER_CHECK_RETURN`, `STATIC_FIRST_RETURN`,
`STATIC_SECOND_RETURN`), the psionic defence's two rolls (5D718h, the target and
the attack's elements 400h; random(1, its defence) with the attacker's kept d20
pushed after the arguments, so the call's `[BP+0Ah]`: `DEFENCE_FIRST_RETURN`,
`DEFENCE_SECOND_RETURN`), and skips its other callers (points for some spells'
pictures, 60041h). The score, the byte at `[BP-2]`, is the ability `+0` bits 0-2
of the power's 8 bytes name (`3FB9h:0000h`, `game.POWERS_SEG`; through 508:57h,
the ability as it is now), plus `+0` bits 3-7 (signed), plus the bonus, plus the
user's own number for the power, less 1: for a party member bits 3-7 of the byte
at selector 2F0h, `+77h + member * 22h + power` (0 not known; 1 known, all a new
character has), for anyone else 1 (5C9E7h). The game has routines to raise and
lower that number (5CF35h, 5CFA9h, 1 to 30) that nothing found calls. With a
Synaptic Static (effect 1Eh) kept up by someone else within 90 yards, the user's
d20 over `[BP-8]`, the power's score, disrupts the power (the game dropped the
ability read for it: [psionicbook](DEVELOPMENT-RULES.md#nine-psionic-powers-by-the-book)). Else the keeper's
d20 at or under its own Static score (`[BP-6]`), and no lower than the user's,
does.

## What hurts a monster (the Look box)

([In the features page](FEATURES.md#what-hurts-a-monster-the-look-box).)

How: the patched game calls DSCLOG (`INT F5h`; INT 66h-6Fh can't be used:
the game calls those itself, looking for sound drivers) where the box has
drawn its first status rows; DSCLOG asks the Loader and waits a moment for
its answer, and prints the lines with the game's text routine. `INT F6h`, at
the end of the routine that closes the box, shows the whole description.

The AC is the one `PROBE_AC` last recorded for the creature
(`DiceLog.monster_ac`: the game works an AC out only for an attack, and keeps
none). Before any attack on it, `GameData.counted_ac` counts it as the game's
AC routine (58DD3h) does, as `THORNS_AC` does in DSCLOG: the sheet's base
(+27h, 10 for an armed man), less each worn item's plus and its type's AC
(types with +0Fh 80h, in the worn item list, +8), a fifth of a
gladiator's level and the DEX adjustment; the effects' part (Armor,
Barkskin...) is left out.

## Charges in item boxes

([In the features page](FEATURES.md#charges-in-item-boxes).)

An item that casts a spell has the spell + 1 in its `+0Fh` and its charges
left in `+0Eh` (the routine finishing an item's use takes one off, 721E4h,
unless its type's `+0Fh` has 2). `PROBE_ITEM_BOX` (`INT DAh`, at the end of
the routine filling an item's box, 8C1A1h, the item `[BP+6]`) draws
`Charges: n` in the row after the box's own lines (`IB_CHARGES`) when the
spell byte is below F9h (from there the game's own effects: a belt's STR, a
ring's AC...) and the charges aren't 0, but not for fruit (type 60, eaten
whole) nor scenery (a type whose `+08h` has both 20h and 40h: a door, a
mirror, a crank), where those bytes hold something else (`TYPE_SCENERY`).
With no charges to show, `IB_MATERIAL` (always on) draws `Hit -N` there for a
weapon (its type's dice count, `+0Dh`, not 0) with no plus (the item's `+14h`)
whose type's `+08h` has neither 80h (the game's own exemption: clubs, staves,
the chatkcha) nor 40h (no material), of wood (`-3`), bone (`-1`), stone or
obsidian (`-2`): `game.MATERIAL_TO_HIT`, the attack's own (the box's damage line
already has the material's damage off).

## No manual check

([In the features page](FEATURES.md#no-manual-check).)

How: the dragon's question is the game's script 20, which script 120 runs (a
call into another script, command 14h) when the party leaves the warrens
(region 28h) until bit 12 of the game's variable (135, 73) is set. The right
answer goes on to script 86 at 1087, which sets 255 in the variable (7, 4)
and, in region 28h, that bit. In the Loader's copy of the scripts
(`dsloader/manualcheck.py`), script 20 does just that and returns to script 120
(19h), which takes the party out: the same start (offset 1, its one entry in the
game's table of entry points), no words and no question. The original's script 86
ends every script (31h) after the right answer, so there the party walks to the
way out twice. It is replaced only if it is the dragon's (its `" word on page "`
line).

## Scripts' requests and refused casts in the dice log

([In the dice log's page](DICE-LOG.md#spells-saves-and-effects).)

Two `NS_IMAGE` sites record what the game does without a roll:

- `REQ_SITE` (DSUN.EXE 7FF42h, "mov bx,[bp+6] / dec bx") in the routine running
  a script's REQUEST (command 22h, 7FF30h; a jump table of 20 at its CS:177h):
  kind 6 (`KIND_REQUEST`), the request as the entry's value, the frame for who
  and the two values. `REQUEST_NAMES` names all 20 (from the yuan-ti project's
  notes on the game: rest, door, skill check, rest, an object's state,
  cinematic, trap, random monsters, transform, block and unblock a cell and its
  sight, arena bout, the pointer to walk, music, place an object, change sides,
  game over, count creatures).
- `AIM_SITE` (8455Bh, "cmp dx,-1") where a click on the map takes the readied
  spell's target (84538h; the cast follows) after the aim check (84C54h; its
  other caller, 8404Bh, picks the pointer's form on every pass of the main loop,
  about 2,000 times a second, and is left alone): -1 no creature there, -2 not
  one the spell takes, -3 a wall too long, -4 out of sight (its line-of-sight
  call, 0020:00A4 in the overlay's terms), -5 too far. A refusal is kind 7
  (`KIND_AIM`): the answer and the spell (DS:9428h) in the value, the caster
  (DS:9426h) in EXTRA.

## Spell immunities in the dice log

([In the dice log's page](DICE-LOG.md#spells-saves-and-effects).)

Both games drop a spell silently, before any saving throw, when its target is immune. A helper site there
would cost memory the helpers don't have, so at the cast's event (`KIND_CAST`) the dice log asks the same
questions of the same memory (`dsloader/immunity.py`, `reason`; after `sizes.not_person`) and writes
"... -> unaffected (no saving throw)". Only the sure tests are asked: Free Action against holds and slows,
WIS or INT 19+ against mind-affecting spells and illusions, the undead against mind-affecting spells,
draining and poison, Hold Undead on the living, Shattered Lands' Minor Globe (1st-3rd level and
Disintegrate), its 5th-level fire cleric against fire and a second Graft Weapon, the sequel's Absorbing
Spells and Spell Invulnerability, and its spells marked 4 on the undead. Not the random ones (a thri-kreen's dodge, magic resistance) nor the
sequel's per-monster spell tables. Each game's numbers are `immunity.SL` and `immunity.RAV`; the
routines' addresses are in the module's docstring. Tests: `tests/test_immunity.py`; played in both games
([log](../playtest/logs/2026-12-08-spell-immunity-lines.md)).

## The game menu

([In the player's page](PLAYING-WITH-THE-MOD.md#the-game-menu-esc).) Both games. The menu is WIND 10500 in
RESOURCE.GFF, alike in the two: a frame (BMP 10000, 210 by 116), 14 buttons (BUTN, their pictures ICON) and an
area over each (APFM) that names it in the bar below. `menuwindow.chunks` writes the Loader's copy of it
(`icons.write_resources`; the sequel's `menuwindow.rav_chunks`, from `ravager.resources_fixed` after ravui):

- **The frame** (BMP 10020, 304 by 184) is made of whole pieces of the game's own, joined where they match best
  (`seamless.py`), the headings and the names written on it in the game's font. 10000 stays as it was: the options window uses it too.
- **The buttons** are as wide as their names reach, so a click on a name is a click on its button. Five of the
  game's (`COPIES`) are on other screens too, so the menu has copies of those, with numbers of their own.
- **The new buttons** (`NEW`) have stone made from what six of the game's buttons share, and a drawing from
  `ART` in colours no region changes (`SHATTERED`, `RAVAGER`). Their numbers in the window are 8001h to 8005h
  (`CLICKED`), which no button of the game's has.
- **The areas** are left out, and the bar holds GAME MENU.

The patches to the program (`gamepatch.big_menu`; Shattered Lands' addresses first, then the sequel's):

- **The window's place and frame** (`menu_corner` 61B20h, 6835Ch; `menu_frame` 61B46h, 68382h): it opens at
  `menuwindow.CORNER`, not 55, 42, and without the routine that drew the game's frame, so the window's own
  frame shows.
- **The click** (`menu_click` 616C3h, 67F23h): the search of the menu's 14 button numbers is written shorter.
  In the room saved, a number above the table's last is kept in a word of the data segment and the menu closes as
  Return closes it. The table's numbers for the copied buttons change with it (`menu_button_*`); its last, 11306's
  copy, must stay above every other number the menu tells (the bar's is 11270). The search keeps the compiler's
  shape, by which Dark Sun Recompiled finds the 14 answers, its released versions too.
- **The map's own menu button** (`menu_map_button` 61B05h, 68340h) is taken off the picture as the menu opens. The
  game drew it lit there (90h:37Eh), and a part of it showed between the points of the frame's corner. The call now
  goes to the routine that puts back the map kept from under it (90h:7DDh, B8h:791h).
- **The key** (`gamepatch.menu_key`; `menu_key_esc` 71669h, 79C93h; `menu_key_tab` 71C69h, 7A2D2h). Escape, F3, Alt+X and
  Ctrl+C share a routine on the map and its screens. It closed the screen that was up ([bp+1Eh] holds what closes it) for
  Escape, and else asked EXIT: SAVE GAME?. Escape with no screen up now goes to the call that opens the menu; the other
  three ask as before. Tab's place in the table of keys holds the routine's end. Not among `MENU_PATCHES`: Escape opens
  the game's own menu too, when the bigger one is left out.
- **The area map** (`gamepatch.menu_map`): its frame is smaller than the menu, which showed round it. The map's
  answer goes where Walk's, Look's and Attack's end (6191Dh, 68156h), which closes the menu and draws the view, and
  that part's jump out comes to a test for the map's button in the bytes freed (618FFh, 68138h).

The word (DS:1CF3h, `gamepatch.MENU_WORD`; the sequel's DS:1F7Eh, `ravager.MENU_WORD`) is the first of an
error text shown only as the game quits. `DiceLog._menu_click` reads it on each pass: once the map is up it
puts the text's letters back and opens the button's screen, in a fight too.

### The Keys page

`keysscreen.make(log, folder, wide)` gives the page as RGB rows, 320 by 200 or 480 by 270, on the calendar's
stone with two parchments (`calendarboard.background`), and its one button. `COLUMNS` holds the lines. A line goes in only
if it is true in both games: check the key in the program's tables ([the game's
keys](HOW-THE-GAME-WORKS.md#the-games-keys), `playtest/gamekeys.py`) and in DSCLOG's and DSCLOG2's `OUR_KEY` and
`MAP_KEY`, not in the manual alone, which is wrong about Q. The page has room for 14 lines and two headings a side at 320 by 200, each
meaning 20 letters at most. F5 and F9 show only while quick save is on (`log.quicksave.keys`).

With a game controller on Dark Sun Recompiled, `CONTROLLER`'s two pages come first. `pagescreen.controller()` tells of one: the
third letter of the word the program leaves in the mailbox (`G`; `S` when its A and B are changed over, `SWAPPED`). The
buttons are the program's (`runtime/pad.c`), in the words of its `docs/PLAYING.md`: its `tests/unit/test_pad_words.py` reads
`CONTROLLER`, the manual and what `pad.c` sends, and fails when they differ. Change a button there, its manual and this list together. Test:
`test_keysscreen.py`, on the games' own files too with `DSUN_SL` and `DSUN_WOTR` set.

## Looting a body: T and Shift+T

([In the features page](FEATURES.md#looting-a-body-t-and-shiftt).)

How: DSCLOG's `INT 16h` hook (`OUR_KEY`) hands each key to `LOOT_KEY` first. T
(1474h) or Shift+T (1454h) while the game's DS:05E6h names a container (a map
thing whose window is open; 9999 none) is made Escape, which shuts the window.
When the game reads the key (not a peek: `MK_READ`), DSCLOG counts it in
`loot_seq` (header +1846) with the container (`loot_thing`, +1848) and the mode
(`loot_mode`, +1850: 0 T, everything; 1 Shift+T, all but plain weapons). The
dice log's `_loot_pass` sees the count change and, once the window is shut,
`dsloader/loot.py` moves each item into the backpack of the first member up and
about with room, keeps what doesn't fit in the container, and writes a line of what
each took. Coins (`loot.COINS`, SL's 56Dh-577h, the sequel's 384h-38Eh) go into the purse as the game's own click on
them does, each worth its value times its count, and their records back on the free list. What was left behind, or
the money, stands over the leader for a moment (`dicelog._float_over_leader`). The Loader pauses the game and prepares the destination backpacks before
relinking the container. If a write fails, it restores the saved bytes in reverse
order before the game resumes. Other keys, and T with no window open, pass as they were.

## Selling plain gear: S

([In the features page](FEATURES.md#selling-plain-gear-s).)

How: `SELL_KEY`, next in `OUR_KEY`, takes S (1F73h) or Shift+S (1F53h) only on a
shop's screen. `SHOP_LOOP` (the shop's loop, [beside its
shine](DEVELOPMENT-GRAPHICS.md#magic-items-shine-and-item-pictures)) stamps the BIOS tick in `shop_at` (+1858) on
each open pass. Both games clear it on exit. S needs a pass within `SHOP_FRESH`
(2) ticks, the shop flag set and WIND 13500 first in the window list.
The helper clears the stamp before publishing the press and only rearms S
when the question has returned. The next pass consumes the request even
if the shop closed or the press is more than two ticks old. The helper checks
the front window before showing the offer and again after TAKE IT. The Loader
checks the shop, merchant and pending request before offering and paying.
A timeout withdraws the payment request.

When read, S is counted in `sell_seq` (+1852) with the member on show (the game's 3931h:25Bh,
`sell_member` +1854) and the merchant (DS:179Ch, `sell_merchant` +1856); the key
goes on to the shop, which does nothing with it (not Escape, which shuts the shop). The dice log's `_sell_pass` sees the new count and puts the
shop's offer in `SELL_BOX` (the tail's, right after `SAVE_TEXT`, which the header's
`save_off` +1888 points to; DSCLOG2's +1914): `sell.offer` totals that member's
plain gear (`plain_gear`: no plus or power, not worn or held, not ammunition,
metal, keys, a thing with a name of its own (`special`: the stories of
`shines.story`, and `SPECIAL_OBJECTS`), nor what the shop won't buy; the cooked vulture, item type 60, is no
gear) at the game's price (SELL_PRICE's 60% with **Shops as in AD&D**), and
`write_offer` writes the words (`sb_text`, 24 bytes), the kind (`sb_kind`: 1 an
offer, 0 nothing) and last `sb_offer`, the count it answers. `SHOP_LOOP`'s next
pass, the count past `sell_asked`, runs `SELL_ASK` in the tail (`tail_go`, in an
`ovr_frame` the overlay manager can fix up), which waits up to `SELL_WAIT` (9)
ticks for `sb_offer` (no Loader: nothing), then shows the game's own sell box
(the three-choice menu, stub 41B4h's 25h, as the game's SELL asks: the offer,
TAKE IT, LEAVE IT), or with nothing to sell the words under the figure (stub
4265h's 70h). TAKE IT sets `sb_take`; the Loader sells (`sell.sell`, keeping the
magic for buyback, adding the money at MONEY_SEG 3781h:357h, the purse's sound,
the sale's line) and gives `sb_done`, waited for up to `SELL_DONE_WAIT` (36)
ticks; then the screen is drawn again as after the game's own sale: 4265h's 25h
(the member's lists read again, the cells and items), 6Bh (the money), 70h
("SOLD!"), and 1587h:2C8Dh (1) puts it on screen. DSCLOG2 does the same at the
sequel's addresses (`sell_ask_t`, through `tail_call`: menu stub 466Ah's 25h,
inventory stub 4713h's 20h and 61h, the shop's stub 47A0h's 2Fh for the money,
18C9h:2A81h); `ravlog`'s `_sell_pass` makes the box writable while it runs.

## Choosing an enemy: Tab, Enter and the rings

([In the features page](FEATURES.md#choosing-an-enemy-tab-enter-and-the-rings).)

How: DSCLOG hooks the keyboard (`INT 16h`) and takes Tab, Shift+Tab and, with an
enemy chosen, Enter from what the game reads, counting them for the Loader
(`dsloader/targeting.py`), which marks the chosen one in DSCLOG's
`RING_TAB` (`dsloader/rings.py`). The ring is drawn in the floor pass, after the
shadows, through a table of each colour's redder one made from the palette. For
Enter, DSCLOG puts the pointer at the enemy's feet and gives the game a left
click there, from the main loop, while the routine that finds what is under the
pointer (`DSUN.EXE` 25B52h, `INT DBh`) answers with the chosen enemy for half a
second, whatever stands in front of it.

The keys are taken while the game's own word (`LOOP_ON`) has no window over the map (`MAP_OPEN`), not by how
long ago the map's loop ran: a busy computer made a pass longer than that, and the game got the Enter (#1946).

**The square to strike from.** The game (`DSUN.EXE` 22339h, the sequel's 25EE2h) walks to the free square beside
the foe that is nearest in a straight line, way or no way. The Loader lists those the member whose turn it is can't get to, where
another beside the same foe can be got to (`dsloader/foeways.py`), and the helper has them count as out of reach
(`FOE_WAY`, 22409h and 25FB2h). The list lies in `CLICK_NEAR`, which is empty in a fight.

## The chance to hit before the attack

([In the features page](FEATURES.md#the-chance-to-hit-before-the-attack).)

`dsloader/hitchance.py`, all in the Loader: nothing is asked of DSCLOG and nothing is written to
the game. `predict(gd, attacker, target, rules, hidden, ac_gap)` reads what the game's attack set
(`DSUN.EXE` 58019h) reads and gives a `Swing` for each weapon that would swing; `line` words them
for the dice log's `Chosen with Tab` line (`targeting.update`'s `chance`), `brief` for the panel's
header (`combatlog.header`'s `chance`, the whole header while an enemy is chosen: its room is 103
pixels of the game's font, which `Round 2: Gerakis` nearly fills; `DiceLog._chance_brief` works it
out afresh every half second). The setting is `hit_chance` (`DiceLog.hit_chance`).

What the game's code does, and the Loader after it:

- **THAC0** before the target counts: `GameData.weapon_hits` (with `unarmed=True` a member with only
  a bow gets its fists for melee). The target's part, from 5B8:EDh (7C3E9h) and DSCLOG's
  `PROBE_STEALTH`: its Blur 2 worse, its Fogbolt 2 better, the Golden Girdle of Urnst 3 worse for a
  sword in melee. With Weapon traits, a gythka's first melee swing 4 worse (DSCLOG's piercing
  attack), and the target's wounds from piercing hits this fight (`DiceLog.pierced`, from the
  `pierces` lines) its AC 1 worse each, no worse than 10 (`hitchance.pierced_ac`).
- **AC**: `GameData.attack_ac(target, attacker, rear)`, the game's routine (58DD3h) and its effects'
  part (5B8:F2h, 7C557h) read from the code. The sheet's base (+27h) and the worn pieces whose type
  counts (+0Fh 80h): those on the arms, legs and chest (the item's +11h 0, 6, 9) are the armour the
  spells stand in for, the rest is added after; a shield (the type's word +0, bit 4) isn't counted
  from behind; a fifth of a gladiator's level in armour. Then the effects, on the target unless
  said: Spirit Armor (56) armour 4 at worst, else Improved AC (2) 6; Barkskin (57) 6 less a quarter
  of its level; Shielded (46) 4, not from behind; Magical Vestments (60) 5, 1 better each 3 levels
  above 5; Flesh Armor (59) 10 less its level, or less the strength in its record without one; the DEX adjustment (508:6Bh), not from behind;
  Displacement (58) 2 better; Dispelling evil (52) 7 better against an attacker of race 14 (7AF65h);
  Blind (8) and Slowed (47) 4 worse each; Prot Evil (38) 2 better against an evil attacker (the
  sheet's +1Ah 3, 6 or 9); 4 better when the attacker can't see it (7BD4Bh: the attacker Blind, or
  the target Invisible, 23, or Invisible to Undead, 24, against the undead, unless the attacker has
  Detect Invis, 15); Biofeedback (4) 1 better. Not read: 7BD4Bh's first test of the target (5C0:20h
  with 1Bh), which makes it seen.
- **In Wake of the Ravager** the effects have other numbers (`game.BLUR_EFFECT` and `game.FOG_EFFECT` name
  each game's), and `RavDiceLog._predict` adds what only its to-hit routine counts: the target's Life
  Drained, the attacker's Berserk and Soothe (`_routine_parts`), In Pain (4 worse) and Reverse Winds.
- **What DSCLOG adds to the AC**: a ring of protection's plus is counted (`PROBE_RING_AC`: every
  ring's, or with AD&D's protection rule the better one's and none over magical armour; the
  Templar's ring at the fountain was the first prediction's 1 off). The rest (`KIT_AC`,
  `PROBE_RING_AC`'s cloak, bracers and robe, `BOOTS_AC`) isn't worked out again in the Loader: at each AC the game works out (`DiceLog._ac`, DSCLOG's `PROBE_AC`
  record) the dice log keeps the game's figure less `attack_ac`'s for the same attacker and side
  (`DiceLog.ac_gap`, forgotten with the fight as `last_ac` is), and `predict` adds it. So an enemy
  with one of those is counted right from the first attack on it.
- **Which weapon**: the picker (5900Ah, written again by `gamepatch.main_hand_first`: the right hand's
  weapon first, then the list's order; [BP+6] the last weapon taken, -2 at first, [BP+8] the
  creature's item list, [BP+0Ch] the distance, [BP+0Eh] the count it returns) takes the items in
  hand (their record's +2 1, and 58FBFh answering 4Eh) whose type's range (+0Ah) is 1 when the
  distance is 1 or less, and above 1 when it is more; with none, the attack set swings the natural
  attacks (58127h). The distance is the caller's: a click on a foe attacks at once at 1 or less and
  walks up otherwise (1B123h), the attack pointer shoots (1B730h). So next to the target the melee
  weapons are given, farther off those and the missile weapon if its range reaches
  (`hitchance.squares`, the game's distance between footprints).
- **The facing** is a byte a creature at +5Bh of the round's segment (the one with the initiative
  scores, `game.INITIATIVE_SEG`; `game.FACING_OFF`, `GameData.facing`), below 0 while it faces
  nowhere. The attack set (5826Fh on) asks 96C:009Bh (0EB5Bh; "30:9Bh" in the overlay's code on
  disk, see below) for the direction from the target's square to the attacker's (the feet,
  `DS:669Dh` + 32 x thing, over 16): with `DS:01F8h` 1 (as the game starts) one of eight, by the
  signs of the two differences alone through the table at 3779:0000h (0 north, 1 north-east, and
  on clockwise to 7 north-west; straight north, east, south or west only when the other difference
  is 0), else one of four (0, 2, 4, 6: the nearer). With no facing yet it stores that
  direction (5834Eh: the target turns to its attacker) and the attack is from the front; otherwise
  the attack is from behind when the facing is that direction + 4 (5881Eh, modulo 8): the attacker
  stands opposite where the target faces. Not for an object (its thing's kind 1). From behind:
  [BP-1Ah] set, THAC0 2 less; a backstab ([BP-24h], 2 more) for a thief (the sheet's +12h, 400h)
  in melee with a weapon whose type weighs 40 or less (+4). `predict` gives the answer next to the
  target (`hitchance.way`, `WAYS`), both numbers farther off, and never from behind for a missile
  (DSCLOG's `MISSILE_REAR`) or a target facing nowhere. DSCLOG's changes after the game's are
  followed: a hidden one's attack from behind (`STEALTH`, read from the header at
  `stealth.TSR_STEALTH`), the Girdle of Back Defense (`ITEM_REAR`), a thief in heavy armour
  (`THIEF_REAR`), a Military Scout's and a Rescuer's (`KIT_REAR`), and only the round's first
  attack a backstab with Thieves as in AD&D (`STAB_FIRST`).
- **The order of the swings** is the creature's items' own (the picker walks the list): the left
  hand's weapon often first (Seneca's Hayneedle before her Shadowseeker, Jenna's obsidian sword
  before her bone one: `WeaponHit.order`), and that one is the backstab.
- **A hidden one's second weapon**: the attack set's flags [BP-1Ah] and [BP-24h] are cleared
  once, at its start (58036h), and DSCLOG's `STEALTH` bit is used up by the first weapon, so for
  the second the game lowers nothing (by the facing it is in front). Left up, the flags would
  give the AC from behind, the log's "from behind", and `STAB_FIRST` adding back a 2 never taken
  off, so DSCLOG's `REAR_FRESH` clears a flag the swing didn't pay for, so the second swing is a plain
  one, or from behind (no backstab) by the target's facing; `predict` gives that.
- **Segments in an overlay's code on disk** aren't the program's: the far calls and `mov ax,
  seg` of the overlay code in DSUN.EXE hold a segment's place in the table at file 46770h (8 bytes
  a segment, the first word its segment from the program's start), so `30h` is 096Ch, `0A0h`
  1A0Ah, `2E0h` 37BDh (the round's segment), `360h` 3972h (the things), `390h` 3BF6h (the
  effects), and `4E0h`, `508h`, `5B8h` the overlays' stub segments 41BEh, 41F1h, 42ABh.
- **The d20**: a 20 hits and a 1 misses whatever is needed (589E9h), so `chance` is 5 to 95; with
  the held-target rule a Paralyzed or Out Cold target is hit on any roll (`HELD_HIT`).

Tests: `tests/test_hitchance.py`. Verified: [log](../playtest/logs/2026-11-17-hit-chance.md).

### Under the pointer

`dsloader/hover.py`, the Loader's alone again: a label's slot is all it writes. Setting `hit_hover`
(`DiceLog.hit_hover`), its own: it works with `hit_chance` and "Names over figures" off. The count of
attacks of opportunity over the member whose turn it is (`aoo.Count`, "2 attacks of opportunity" with
the walk arrow on a square) is drawn in the same pass, under a setting of its own, `aoo_count`
(`DiceLog.aoo_count`; under `hit_hover` from 2026-12-13 until the owner gave it a box, 2026-12-19).

- **Which enemy: the game's own answer.** Every pass of the map's loop the game lights up the
  thing under the pointer (`DSUN.EXE` 1E126h, called with 270Fh for "the pointer's": it colours a
  creature by its side, +1Dh, and of the items only a body, object 1101, and blinks it, the thing
  lit in `DS:0BD1h`, the state in `DS:0BCDh`). It keeps the thing in **`DS:0BCBh`** (FFFFh: none),
  from the finder a click uses too (25B52h, DSCLOG's `PROBE_HIT`: camera x, y, pointer x, y; the
  draw list from its last entry, the front, down to the first in the view; a thing drawn, map
  record +0 bit 10h, with a picture, +0Fh not FFFFh, whose box holds the pointer, left +3 less the
  camera, top +5 less the camera less the signed byte +0Dh, width +12h, height +13h; then, on the
  map, the first whose picture has a pixel there, 147D:0166h, mirrored for a draw-list entry's +5
  bit 80h). So the label goes over what a click would act on: the figure in front where two
  overlap, nothing between a big figure's legs, nothing where an ally stands in front. Seen in
  every pointer mode. After the pointer has moved on, the word is the thing lit before for a pass
  (1E2C2h puts it back to take the light off), so `hover.target` believes it only with the
  pointer inside that thing's box (`hover.inside`, the finder's own test), among `rings.enemies`
  (as `_drawn` last found them), and `Hover.update` only when two looks running agree or the
  enemy is the one already labelled; a label up outlasts its enemy's last look by `LINGER` (0.2 s).
- **When.** A fight on, a party member's turn (`whose_turn` under 4), the map up (`DS:0BC9h` 1: 2
  with a window, a menu, the END menu, a talk), the pointer's mode (`DS:11B8h`) 1 walk or 4
  attack (not 2, the eye: a click there only looks, so there is nothing to foretell), and the pointer not on the combat log's panel (the header's `TSR_PANEL_ON` and
  `TSR_PANEL_TOP`: the finder knows nothing of the panel and answers with the enemy behind it).
  The turn passing takes the label off in the same pass.
- **One number** (`hover.swing`, from `predict`'s swings in the game's order; a label is 128
  pixels): next to the enemy the first melee weapon. Farther off the click decides. The walk
  arrow's (1B0E9h: at a distance above 1 the member walks up) is the first melee weapon's, and the
  eye shows that too. The attack pointer's (1B67Bh on: with a line of sight, 898:00A4h, the attack
  at the distance between them, so the picker takes the missile weapon) is the shot's when
  `predict` has one (its range reaches) and the quiver can feed it (`quiver.loaded`), else the
  melee number: with no stack a click with Shattered Lands' attack pointer says "Out of ammo" and puts
  the walk arrow back, whose click walks the member up (the sequel bars the pointer: no label). A stack of none (an edited or damaged save's: the games
  take an emptied stack away) is the same in Shattered Lands, while Wake of the Ravager still shoots
  from it, so its number stays the bow's ([log](../playtest/logs/2026-12-23-empty-quiver-label.md)). Not read: the line of sight (a
  blocked shot's click does nothing, the label still shows), and which weapons have already swung
  this turn (after a kill that keeps the turn, Seneca's label was her Hayneedle's 12+ and the
  swing left her Shadowseeker's 11+).
- **The words** (`hitchance.over`): `12+ (45%)`; next to the enemy `Behind 10+ (55%)`, `Backstab 8+
  (65%)`, `Unseen 10+ (55%)`; where the walk decides `14+ (35%), behind 10+` (`, backstab 8+`: 125
  pixels at its widest in the game's font); a held target with the rule `Hits`.
- **The label** (`Labels.hover`): one standing label of the lowest priority (`HOVER`, below the
  usable names' `NAME`), kept up `HOVER_FOR` past its last asking. It takes a free slot only and
  waits while another label is over its figure; `Labels.show` gives its slot to a "Miss", a
  spell's name or a charge over that figure, or to any of them when no slot is free. Asked for
  again with the same text it writes nothing.
- **The pass** (`DiceLog._hover_pass`, every pass beside `_usable_key`): with the pointer off every
  enemy, four small reads (9 microseconds measured); resting on one, 16. A prediction on show is
  reused for up to `AGAIN` (0.5 s) while the attacker, the enemy, the pointer's mode and both
  one's feet stay the same; making it costs 755 microseconds. If no odds are to be had, the label
  is taken off and the next pass that may show one tries again, without waiting.
- **A label taken off was left on the screen** (found here, with "Miss" as with this label): in a
  still scene DSCLOG's `LABEL_ERASE` showed for one frame and the label was back until something
  else drew the view. `Labels.took_off` now tells the dice log when a label has been taken off,
  moved or reworded, and it has the view drawn again (`shadows.redraw`, `DiceLog._labels_gone`):
  the label is gone 0.2 s after the pointer leaves and stays gone. And a Loader stopped with a
  label up left its slot filled for good: `Labels.tick` empties the slots that aren't its own
  once, at its first look (`Labels.attached` for a game newly attached).
- **Measured** (the fountain's fight, a still scene, 10 s each): the pointer on a guard with the
  label, 23.9 frames shown a second and 933 passes of the map's loop; the same with the switch
  off (the game's own blinking of the figure), 24.1 and 23.9 frames, 2,018 and 2,054 passes; the
  pointer away, no frames (nothing drawn) and 3,168 passes either way. So the frames are the
  same, and the passes a label costs are DSCLOG's upkeep of any label.

Tests: `tests/test_hover.py` (the box and the game's word believed inside it; the swing by the
pointer's mode; every text within a label's width in the game's font; "Miss" and charges before
it, no write for the same text; two looks, the linger, the turn, the map, the panel; the switch
with the other two off; the view asked for again). Verified: [log](../playtest/logs/2026-11-18-hit-chance-hover.md).

## Squares in reach

([In the features page](FEATURES.md#squares-in-reach).)

How: the Loader works out where the party member whose turn it is can still walk
(`dsloader/squares.py`, from `DiceLog._drawn`, four times a second) and DSCLOG marks those
squares in the floor pass.

- **The Loader's side.** `mover`: in a fight, the party member whose turn it is (`whose_turn` under
  4), its square (its thing's place / 16), its movement points (a word a creature at 37BD:022Bh)
  and bit 0 of its turn's flags (37BD:01D5h, "can still walk": without it the points count as 0).
  `reach` on the game's live walk map (the far pointer DS:0556h, 128 x 98 bytes): the squares whose
  shortest way (`costs`: Dijkstra, 10 a straight step and 14 a diagonal one, a square with bit 40h
  barred, corners cut) costs no more than the points, and the squares of a clear diagonal run whose
  last step is begun with 10 or more. `bitmap` makes DSCLOG's `SQ_MAP` of them, 32 x 32 squares
  with the member in the middle (kept on the map at its edges): a Move of 15 fits; the far squares
  of a hasted walker's reach are left unmarked. `Squares.update` writes it (with `SQUARES_ON` 0
  around the write) and asks for the view to be drawn again (`shadows.redraw`) when it changes;
  while the member walks the marks are left as they were until two looks running find it on the
  same square with the same points, as each change has the whole view drawn again. LIGHT is made
  as the dust makes it (`dust.light_table`) when the palette is read again, and the shadows'
  upkeep is asked for with the switch on (`needed`). Out of a party member's turn `SQUARES_ON` is
  0; a DSCLOG met with it left on by another Loader is told so.
- **DSCLOG's side** (`TINT_PASS`, called before `RING_PASS` in `SHADOW_PASS`, so the Tab ring is
  drawn over the marks and both under the figures): for each set bit of `SQ_MAP` (with the
  header's `SQUARES_ON`, +1890, set) the square's middle on the screen (square
  x 16 + 8 less the camera) goes to `RING_POINTS` with `SQ_DOTS`, a quarter of a cross five pixels
  each way, mirrored as the rings' quarters are, and `RING_PX` lightens each pixel four times
  (`R_KIND` 3) through LIGHT: `RING_PX` takes its table from the word `R_TAB`, `FAR_RED` but for
  this pass. LIGHT has a lighter colour only for what the dust takes for ground (sand, dirt, the
  pens' paving); a pixel of any other colour is darkened four times through DARK, the shadows'
  table, instead (`RING_PX`'s `.none`, at a pixel's first look only), so a floor the dust has no
  colours for still shows its crosses, dark ones (seen in the game only with LIGHT emptied in
  memory: the pens' and the arena's floors are all ground to the dust). Things drawn over the
  floor (a rug, the arena's stone platform) are drawn after the pass and cover the crosses under
  them. A row or a square whose cross is all outside what is
  being drawn (a walker's rectangle) is passed over before `RING_DOT` tests its pixels.
- **Where it is kept.** DSCLOG's segment and upper memory had no room left for the pass and its
  map ([the limits](DEVELOPMENT-INTERNALS.md#the-limits)). `TINT_PASS` in the segment is a test of
  `SQUARES_ON` and a call; the loop is `TINT_FAR`, code in DSCLOG's tail run through `TAIL_CALL`
  ([DSCLOG's segment](DEVELOPMENT-INTERNALS.md#dsclogs-segment)), which reaches the segment's
  variables through GS and `RING_POINTS` through a far entry (`RING_POINTS_FAR`). `SQ_MAP` (130
  bytes) is in DSCLOG's own PSP, the 100h bytes before its header, at 5Ch (`squares.SQ_MAP_PSP`):
  the room DOS keeps for a program's FCBs and command line, which nothing reads once DSCLOG has
  stayed resident, so the map costs no upper memory. The Loader writes it at the header's address
  less 100h plus 5Ch.
  `FLOOR_ENTER` takes `SQUARES_ON` beside the shadows', the dust's and the rings' switches.
- **Why one click's reach and not the bare rule.** By the game's rule ([moving in a
  fight](HOW-THE-GAME-WORKS.md#moving-in-a-fight)) a square is in reach when a square beside it
  is reached with 10 points to spare, but the game's own route takes its diagonal steps first, so
  only an all-diagonal way ends on a step begun with 10 to 13: marked by the bare rule, a rim of
  squares would each be a step out of a click's reach, and that click spends the whole Move.
  What is left: the game's route round a wall can cost more than the shortest way (8 points
  more seen, through a doorway off the straight line), so the last cross or two behind a wall can
  take two clicks. The game's route finder (segment 8BBh, 0DFB0h-0EAC1h: a straight run, the
  barred stretches walked round along their edges, then straightened) is not played out.
- **What the game has** (file offsets): the round's start gives each combatant its points
  (57566h, Move x 10, then doubled or halved); the walker's step (1BFB6h) asks the flags
  (41BE:008Eh, 590B2h) and then takes the step's cost from the table at DS:055Ch (59106h: under
  10 left, the points zeroed and bit 0 cleared); a square is barred by bit 40h of its byte
  (142F:00DCh, 197CCh), over a wide figure's whole footprint (2067Bh); the path finder tests only
  the square stepped into (0E711h); F10 in a fight (the key table at 1BC5Bh, 4400h to 1B83Ah)
  puts the member back where its turn began (DS:4966h, 4968h) with its points (DS:4964h), but not
  its flags' bit 0.
- **The cost** (measured in Pehtucl's ambush, a member walked back and forth along a row,
  `playtest/squarecost.py`, on and off in turn): 154 map units a second with the marks against
  157 without with 250 points in memory (the whole bitmap marked), 157 against 160 with a real
  120; a frame a second. Before the pass passed over what is outside the clip, and with the marks
  made again at every step, the same walk was 131 against 156.

- **R shows and hides them** (`DiceLog._squares_key`, every pass; no switch since 2026-12-19, `squares` is in
  `game.ALWAYS_ON`, `DiceLog.show_squares` stays for the tests): the map up (`DS:0BC9h` 1) and a fight on, R or Shift+R flips `squares_shown` (settings.json,
  off by default: `dicelog.SQUARES_SHOWN`, user's choice 2026-11-29), DSCLOG's marks are written at once, a line goes to the dice log and a word
  floats over the member whose turn it is (`_float`: with "Names over figures" on). The marks are
  drawn while `squares_shown` is on. **The key costs DSCLOG nothing**
  (`dsloader/keywatch.py`): DOSBox's keyboard handler puts every key into the BIOS keyboard
  buffer in the game's memory (sixteen words from 0040:001Eh, the tail at 0040:001Ch), and the
  game reads its keys through INT 16h, which leaves the words where they were; the keys pressed
  since the last look are the words between the tail then and the tail now. The Loader only
  looks, so the key reaches the game as well: R is in none of the game's key tables ([the game's
  keys](HOW-THE-GAME-WORKS.md#the-games-keys): the map's and the fight's at DSUN.EXE 1BC5Bh, 26
  keys; the map's second at 71C1Bh, overlay 4272h, 33 keys; and its letters' jump table at
  71BE3h, c to v), and pressed in the game it did nothing to see. A key the game does use is
  counted by DSCLOG instead and taken from the game (L, T, S, F5, F9). **A held R is one press**
  (`KeyWatch.pressed`): an R seen within `HELD` (0.6 s) of the last R seen is the keyboard's own
  repeat, which DOSBox-X puts in the buffer about ten times a second; any number of Rs in one look
  are one press too (counting each R flipped the squares five times on one held R).

Tests: `tests/test_squares.py` (the rules on a made-up walk map, the bitmap, the upkeep),
`tests/test_squares_drawing.py` (`TINT_PASS` in the emulator: the crosses, the clip, the rings'
red kept), `tests/test_keywatch.py` (the buffer's keys, and R). Verified:
[log](../playtest/logs/2026-11-18-squares-in-reach.md),
R and the PSP's map: [log](../playtest/logs/2026-11-18-modernisation-features.md).

## F10 takes a whole move back

([In the features page](FEATURES.md#f10-takes-a-whole-move-back).)

`dsloader/moveback.py`, the Loader's (`DiceLog._move_back_pass`, every pass; setting
`move_back`), and DSCLOG's `F10_PIN` (always on), which leaves a pinned member where it is. The game's F10 (DSUN.EXE 1B83Ah, key 4400h of the table at 1BC5Bh) acts with a
fight on (the word at 377Eh:0019h neither 0 nor 1), a party member's turn (`DS:4979h` under 4) and
the member standing still (1BF9Dh: bit 20h of its map record's first byte, `DS:6694h` + member x
20h): it places the member on the turn's first square (`DS:4968h` x, `DS:4966h` y) and writes the
turn's points (`DS:4964h`) into the creature's movement word (37BDh:022Bh). The three words are
kept by 1E4D6h as a member's turn comes up. It restores nothing else: not the attacks made, and
not bit 0 of the turn's flags (37BDh:01D5h, "can walk"), which the step that leaves under 10
points clears with the points (591BCh).

Everything in DSUN.EXE that takes the bit away, found by its instructions' bytes: 591BCh (the
last step: the points zeroed too); 786CBh (an effect, numbers 22h and 33h, on a party member:
the points untouched); and the whole word zeroed at 1C090h and 78637h (the turn over or lost),
or set to 2 at 58093h. So the Loader sets the bit again only after it has seen, in one turn of one
party member and in this order: the flags with the bit; then the same flags without it and the
points 0; then, the flags still those, the points equal to `DS:4964h` (10 or more), the member on
the turn's first square and standing still. It also forgets the walk the points ran out on (FFh at
3972h:0377h + thing x 1Ch, 0 at 3972h:08AAh + thing x 13h), which the game would otherwise go on
with from the square F10 put the member on.

**Never for a member pinned at F10**: the pin (786A9h-786CBh, in the routine that gives an effect)
clears bit 0 when effect 22h or 33h lands (34 Paralyzed, 51 Stuck; nothing else there touches bit
0, and 591BCh and 786CBh are the only `and word [bx+1D5h], 0FFFEh` in DSUN.EXE) and leaves the rest
of the flags and the points alone. One landing after the last step therefore leaves the flags as
the step did, and the order alone would take it for the last step and give such a member its walk.
So at F10 the member's effects are read (`GameData.effects()`, owner its
combatant): with 34 or 51 among them nothing is written, no line is said, and the turn's sequence is
forgotten. Since DSCLOG's `F10_PIN` (below) the game's F10 no longer moves such a member, so the
mend never sees the points come back for it; the check stays as a second guard.

**A pinned member isn't moved (DSCLOG's `F10_PIN`).** The game's F10 doesn't look at effects: a
member Paralyzed or Stuck, after its last step or with movement left, was put back on the turn's
first square with the turn's points (seen in the game: Lex, Paralyzed by a memory edit after his
last step, back on his first square with 120 points). The site `F10_PIN` (`NS_IMAGE + 122`,
gamepatch `f10_pin`) replaces F10's "or ax,ax / jz 1B872h" at 1B86Bh, the test of 1BF9Dh's answer
(0: standing still) and the jump to the move, with INT 98h, the site's number and a NOP; the "jmp
1BC55h" after it, the key's end, is the game's. DSCLOG returns past that JMP, to 1B872h (the IRET's
IP 4 on: `F10_TO_MOVE`), only for AX 0 and the member on its turn (`WHOSE_TURN`, DS:4979h, its own
combatant number) holding neither effect 34 nor 51 in the game's table (`ns_has`, as `held_hit`
reads Paralyzed); else it returns to the JMP and F10 does nothing. AX and every other register are
kept; nothing after either way reads the flags (the IRET's own come back). 32 bytes of the segment.
Nothing else about F10 changes: a member standing still and not pinned is moved as the game does,
and a pin on anyone else counts for nothing.

**Never after an attack**: either of two bytes of the creature's ends it for the turn, the swings
made (37BDh:0181h) or the attack commands given (37BDh:01ABh). The first alone is not enough: an
attack ends the member's turn (the flags zeroed), but one that kills leaves the turn, with the
swings' count back at 0 and the commands' at 1, and F10 then still puts the member back with its
points.

Tests: `tests/test_moveback.py`; `tests/test_f10pin.py` runs `F10_PIN` in Unicorn (Paralyzed or Stuck on
the member: no move; neither, or a pin on another combatant: the game's). Verified:
[log](../playtest/logs/2026-11-18-modernisation-features.md)
(F10 with movement left: the game's, nothing written; after the last step: walks again; after a
kill made on the last step's square: put back by the game, no walk);
[log](../playtest/logs/2026-11-20-f10-after-spell.md)
(after a spell: a cast zeroes the flags, nothing written, Curse, Reflected Image and Magical Stone,
after the last step and with movement left; Paralyzed by a memory edit after the last step: no walk, and a plain last step still walks again);
[log](../playtest/logs/2026-11-20-f10-held-stays.md)
(`F10_PIN`: Paralyzed after the last step, Stuck after the last step and Paralyzed with movement
left, every foe Paralyzed too: F10 left the member on its square with its points, no Loader line;
the pin taken off, F10 the game's again, after the last step with the walk given back);
[log](../playtest/logs/2026-11-20-f10-real-pin.md)
(a real pin, no memory edit to it: Stuck by the game's Web on the member's own walk, with movement
left and after the last step, and at a Stuck turn's start; Paralyzed by the member's own Hold
Person turned back by Spell Turning, before and after a walk: F10 left the member on its square
with its points every time, no Loader line; the pin taken off, F10 the game's again).

## Showing what can be used: Alt

([In the features page](FEATURES.md#showing-what-can-be-used-alt).)

The Loader's (`dsloader/usable.py`), but for a click on a name (below). It reuses two
things the helper already draws for whatever the Loader names: the rings
(`RING_PASS` rings every thing of the game's draw list whose byte in `RING_TAB`
isn't 0, whatever the thing is and however many) and the four floating labels
(placed over any thing in the draw list).

- **The key.** The BIOS's shift flags, `0:0417h`, bit 3 (either Alt), read from
  the game's memory every pass of the dice log (`DiceLog._usable_key`: 50 ms
  apart in the window, less in the windowless logs), so the marks go up and
  down within a pass of the key, not at the next of the quarter-second looks
  that keep them up (`_drawn`, `_marks`). Alt alone sends the game no key.
  DOSBox lets go of every key when its window loses the focus, so Alt+Tab
  leaves no flag set (tried: the flag cleared as the focus went); as a backstop
  Alt read as held for `STUCK_AFTER` (30 s) takes the marks down until it reads
  clear again. Ctrl wasn't chosen: Ctrl with the function keys is DOSBox's
  (Ctrl+F9 ends it).
- **What is marked** (`usable.marks`), among the draw list's entries (far
  pointer `DS:6690h`, count `DS:1F72h`: the whole region's) that are creatures
  or items in the things table (`3972:0C36h`; the region's own scenery has
  numbers past 519, and drawn things of kind 0, banners, have no record):
  - a creature outside the party, alive: a person if a talk trigger names it,
    else a foe if its side (`+1Dh`) is neither the party's nor 4 (neutral), else
    nothing (in the pens Legcrusher and the Arena Guards are on side 2 and have
    talk triggers, so the side alone doesn't tell);
  - an item: a body (objects 1101, 2666, 4231 and 5796); a door (item types 17h and 72h,
    the only two the game's objects use for doors, unless named a wall: the two
    "Brick Wall" doors are secret); a container (its `+8` a list); anything a
    use, look or use-with trigger names; anything that can be picked up (its
    type's `+08h` without 20h: 60h is scenery).
- **The triggers** are read where the game keeps them, not from the region's
  MAS script, so those a script adds or clears as the story goes count too. One
  table, 13 bytes a trigger, at the far pointer `DS:42CCh`: `+0` the place in
  the script, `+2` the script, `+4` the object's id (the object number negated,
  as the scripts write it), `+6` a use-with trigger's other id, `+0Bh` the
  next one's index (FFFFh the last). The lists' heads are words in segment
  `377Eh`: `+0Fh` talk, `+11h` attack, `+13h` look, `+15h` use, `+17h` use with.
  `DSUN.EXE` 967Ah is the game's own "what can be done with this thing" (it
  takes the thing's id, field 48h through `1A0A:0651h`, walks each list at
  9720h and returns a bit for each that names it: 4 talk, 2 attack, 8 look, 10h
  use, 20h use with); `usable.triggers` walks them the same way. A thing's id
  is an item record's first word and a creature record's `+6`.
- **The rings** (`rings.Rings.update`, which owns `RING_TAB` and its colour
  table, `RED`): handed the marks' table, out of a fight it writes that (ring
  kind 1) and a gold table (`rings.gold_table`: each colour's one clearly nearer
  gold among the palette's, as the red one is made); with none, or in a fight
  whatever is handed in, the Tab ring's table and the red one. The table and
  colours first, `RINGS_ON` last, and the view drawn again. Only things in the
  view or within 16 pixels of it are marked, and the marks are made again as
  soon as the view has moved (`Usable.changed`): `RING_PASS` goes round every
  marked thing's ring at each floor pass, on the screen or not.
- **The names** (`labels.Labels.names`): the four named marks nearest the
  pointer (`DS:A133h`), as standing labels of the lowest priority (`NAME`): they
  take free slots only, give theirs up to a "Miss", a spell's name or a charge,
  and stay while asked for whether or not the floating names are switched on. A
  name's bottom row is 3 rows over the thing's picture (the map record's `+8`),
  at most a man's 34.
- **No two names over each other** (`usable.spread`, 2026-12-27): the Loader works out each name's box
  as DSCLOG will place it (`labels.place`, `LABEL_WHERE`'s rule) and gives a name that would lie over an
  earlier one another height, the free one nearest its own (up to `UPS_MOST`, 90 rows); it stays at that
  height while the place is free, and a name with no place is left out. The pointer near a name counts
  as near its thing (`nearest`'s `boxes`), so a name doesn't give way as the pointer goes to it.
- **A click on a name** (2026-12-27). Everything the pointer does on the map asks one routine what is
  under it (`DSUN.EXE` 25B52h, the sequel's 29DBDh): the lighting up, the pointer's shape and the
  click. It goes by the pictures' pixels, the frontmost first, so an item behind somebody couldn't be
  reached. `PROBE_HIT`, already at its start for Tab's target, asks `NAME_HIT` first (both helpers,
  `shared_routines.inc`): the pointer in the box of a label on the screen whose bit is set in
  `LBL_CLICK` is on that label's thing. The Loader sets the bit (the byte after the four slots,
  `labels.CLICK`) for the names of what can be used only, and clears it before a slot is written
  again. What a click then does, how far it reaches and who minds is the game's as before.
- **The wide picture of Dark Sun Recompiled** (2026-12-27). It shows the map far beyond the game's 320x200 screen, and the game's
  pointer only stands in for the hand out there. The program says what it shows in four words at 0040:00F4h (`usable.seen_view`)
  and where the hand is, in fours of dots from the picture's corner, in the two bytes at 0040:00FEh, given with bit 4 of the word
  before them (`usable.hand`). The names go to what is nearest the hand anywhere in that picture. The table then marks all that can
  be used in the region: it stays the same while the map scrolls, and each change of it draws the whole picture again. A name
  beyond the game's screen is placed, and a click on it taken, by the program (`named_at` in its `runtime/wide.c`): it scrolls or
  walks there and then clicks the thing. In DOSBox those words are 0 and nothing changes.
- **Names of our own** (`usable.NAMELESS`): the sack in Merzol's hay (object 1387) has none in the game.
- **Measured** in DOSBox (the slave pens' hall, the party walking, 20 s runs
  alternated): nothing marked 19.5 frames a second and 155 map units a second
  walked; 3 marked and 2 names 18.0 and 131; Alt held with the switch off as
  nothing marked. A first build that marked all 87 usable things of the region
  cost as much with one ring on screen (16.5 and 120), which is why only the
  view's are marked. A bounds test in `RING_PASS` before its points would take
  most of the rings' share.
- No switch since 2026-12-19: nothing shows until Alt is held (`show_usable` is in `game.ALWAYS_ON`).

**The rings without Alt** (`clicknear.py`). `PROBE_HIT` runs the game's own finder on a copy of its arguments (it changes the
pointer's column itself, over a mirrored picture) and, where that finds nothing with the walk arrow or the look up, asks
`HIT_NEAR`: the thing in the Loader's list `CLICK_NEAR` whose ring or picture's box holds the pointer, the nearest ring middle
winning. The list has the 16 nearest the pointer of the things with a picture up to 48 by 32, no doors, people or scenery, and none in a
fight. It is after the labels' click byte in DSCLOG's tail, and in `RING_TAB`'s 199 bytes past `MAP_COUNT` in DSCLOG2's far block.
Tests: `tests/test_clicknear.py`, and `HitNearTests` of `tests/test_dsclog_drawing.py` (both helpers).

**With a thing on the pointer** (its mode 3) the games' finders skip the test for a picture's dot and answer with the first figure whose
box is under the pointer. Oberhan's key went into the pack of whoever stood at his door. The list then holds the 16 nearest doors and
what the held thing is used on (the use-with triggers), and `HIT_PLAIN` first asks the finder with the mode at 103h: it tests the dots
then, and an answer in the list is taken (`HIT_HELD`). Any other answer is asked for again as the game asks. 103h, not 1: the Loader
reads the mode while the finder runs, and a 1 there made it write the other list. Small things have `covered.py` too.

Tests: `tests/test_usable.py` (what is marked on a made-up map: people, foes, doors, containers,
bodies, items, things with a trigger; not the party, the dead, secret doors or scenery; the
trigger lists walked; Alt's flag and a stuck one; the rings' table and colours shared with the
Tab ring, gold out of a fight and red in one; the names' slots, their places apart),
`tests/test_labels.py` (`LBL_CLICK`) and `tests/test_dsclog_drawing.py` (`NAME_HIT` in both helpers).

Verified: [log](../playtest/logs/2026-11-17-show-usable.md) (the marks in the pens and at the
fountain, a fight beginning with Alt held, bodies after it, Alt+Tab and Alt+Enter leaving nothing
stuck). Not seen: a door opened or a talk begun with Alt held, any region but the pens, GOG's
DOSBox on Windows.

### A thing used on what is covered

Balkazar's mixing bowl takes the terror blossom extract and then a dagger (GPL 6, use-with triggers -1554 and -1190 on
-1555), and the leader has to stand beside it. The game's finder gives the figure drawn last under the pointer, so a
click on the bowl behind a tall leader gave them the extract. `dsloader/covered.py` puts an empty label, its bit in
`LBL_CLICK` set, over the picture of each item in view that the held thing is used on, and `NAME_HIT` answers a click
there with the item. No helper changes, and both games have it.

- **The held thing**: `DS:17A0h` (-1 for none; `DS:1A34h` in the sequel), its map thing's number at `DS:179Eh`
  (`DS:1A32h`), whose entry in the things table names the item. The triggers name the held one first.
- **Which items**: a picture at most 32 by 32 whose middle is its feet. A larger one shows beside a figure, and a
  label is centred on the feet, so it can't lie over a picture that hangs from its corner, as loose items' do. Alt and
  a click on the name still reach those.
- **Nothing is shown**: which things in view the held one works on stays the player's to find out.
- The slots are the least of the labels' (`labels.COVER`), and Alt's names take them over.

Tests: `tests/test_covered.py`. Played in both games with the same click before and after: the bowl with the extract and
the dagger (Recompiled, wide), and a key half on a bust behind a thri-kreen (the sequel, DOSBox; the pair was made for the test).

## Scrolling the map

([In the features page](FEATURES.md#scrolling-the-map).)

How: the game hears of the mouse's buttons from the mouse driver, through a
handler it gives it (`INT 33h`, function 0Ch). DSCLOG hooks `INT 33h` and puts
its own handler in between, which keeps the middle button (the wheel pressed)
from the game (the right button is left to it). The game's main loop
asks where the pointer is (to scroll at the screen's edge); there DSCLOG has
the game centre its view where the drag puts it, with the game's own routine
(the one clicking on the overview map uses, which draws the view again), and
keeps the pointer it reports off the edges meanwhile. The Loader only switches
it (`dsloader/scrolling.py`). (Turning the wheel isn't used: DOSBox 0.74,
GOG's, never passes it on to the game.)

**In Wake of the Ravager** DSCLOG2 does the same, always (its header's +228,
`scroll_on`): the same `INT 33h` hook in front of the game's handler, and the
drag in its `PROBE_SCROLL` (the sequel's main loop's pointer read, where its
pointer box and the panel already are), centring the view with the sequel's own
routine (1C5F:01F3, the camera at DS:1408h) while the map is up and no label or
picture is being drawn.

## A key opens a screen and closes it again

([In the features page](FEATURES.md#a-key-opens-a-screen-and-closes-it-again).)

`MAP_KEY`, in DSCLOG's `INT 16h` handler for both reads and
peeks, turns M into O (the game's key for its overhead map) while the map's
main loop has run within the last tick or two (`MAP_TICK`, set in
`PANEL_TICK`), and lets U and I (USE, inventory) through; `OVERHEAD` then holds
the key's letter. The same key again, the loop not run since (the screen pauses
it), turns into Escape, which closes the screen. U on the inventory or I on USE
goes through (the game switches screens) and moves `OVERHEAD` to it. Any other
letter there clears it, because V and E lead to other screens. Escape, a digit and
the like leave it: they shut an item's box or pick a member, with the inventory still up (#1975). The window in front counts too: with the
inventory's (`WIN_INVENTORY`, 13500, but no shop's, which has the same window) I is Escape, and with USE's (`WIN_USE`, 11500) U is, however the
screen came up. A key pressed while a map loads is kept by the game and opens its screen seconds after `OVERHEAD` was cleared (#2010). The game reads a key in its keyboard interrupt (35600h:
a peek, `AH=1`, then the read, `AH=0`; `keys_once` mends its guard, without which a
second key's interrupt between the two took the key and the read waited for ever), so `OVERHEAD` changes only on the read
(`MK_READ`), and both give the same key. `PANEL_TICK` clears `OVERHEAD` when the
map runs again.

**`MAP_KEYS`**, a table in `SHARED_map_key`, holds the map's other letters (Daaki, 2026-12-31), matched by the letter alone in either case.
Over a screen, a talk or a typed name (`MAP_OPEN`) they are the game's.

- **J, C, O and K** put the number of their page's button (8001h, 8002h, 8004h, 8005h) into the [game menu's
  word](#the-game-menu), so the Loader opens the page as after a click, and are made `KEY_NONE` (FFFFh), which `OUR_KEY` takes. With the
  Loader silent for 5 seconds they are the game's again: O opens the overhead map.
- **W, A, S and D** are made the arrow keys, but in a fight (`PP_FIGHTING`), where W is Wait and A the animations. The game takes a step for
  each key it reads and knows no keys held together, so two of them make no diagonal, as two arrows make none. Dark Sun Recompiled gives the
  game a held walk key every 220 ms (`walks_on` in its `runtime/host.c`), as DOS repeats it.
- **The same key closes the page**: `pagescreen.OwnKey` in DOSBox's window, `own_key` in Recompiled's `runtime/calendar.c`. A key held since
  it opened the page closes nothing.
- **C opens the spells no more**: its place in the game's table of letters leads to the routine's end (`gamepatch.spell_key`), so C on the
  inventory does nothing either.

Tests: `test_map_keys.py`, `test_pagescreen.py`.

## Keys that close a box, and replies by number

From the playtest of 2026-12-27, in both games. All of it is in DSUN.EXE, and the comments beside the patches in `gamepatch` have the addresses.

A window's routine gets a key as an event of kind 6.

- **The talk's window** looked keys up in a table of its own and dropped the rest. With one reply to choose, Escape, Space and Enter choose it now.
  6 to 9, on the row or the number pad, choose the replies under MORE, by the numbers that the log and the Journal give them.
- **The Look box** took no key. Its routine for keys is put at DS:A11Bh as it opens.
- **The defeat window** waits for any event, not for a click alone.
- **A name being typed** ends with Escape, except on the creation screen, where Escape would leave without the character.

**Clicks and Enters that do nothing** get a line in the log (`targeting.py`). It comes `QUIET` seconds after Enter, or after the attack pointer
became the walk arrow, if there has been no step or blow since and no window is up. (A window gone by then is the game's NO PATH FROM HERE.)

**Spells that reached nobody** (Aid, Bless, a cone) get theirs from `unreached.py`.

**LOAD at the title** opens on the page of the save made last (`quicksave.py`, `_page_at_title`). Afterwards the page used last is put back.

## The whole party in view

([In the features page](FEATURES.md#the-whole-party-in-view).)

The map's party is one figure while `DS:1168h`
(`game.IN_COMBAT`: not 0 in a fight and while the party is spread out, so the
Loader's `in_combat` also asks the fight state's +19h) is 0
(each member's map record, `DS:6694h` + 32 a member, has 80h when inside the
leader's figure). The game's key table on the map (1587h:0FEBh, its handlers 34h
on) has 5 call 1587h:3109h (argument 1: the view drawn again), which spreads the
members round the leader and sets it, and 6 call 1587h:32E2h, which gathers
them; a fight's end calls that too (from 1D51h and 3490h, unless `DS:496Ah`).
Loading a game (69218h, reading `DARKRUN.GFF`) sets it from the members' 80h.
`SPREAD_LOAD` (site `NS_IMAGE+48`, over the load's `mov word [1168h],0`, 692CEh)
and `SPREAD_GATHER` (`NS_IMAGE+55`, over the gathering's, 1DFE8h, only when its
way back is a fight's end, not 6's 0CE2h) set `SPREAD_DUE`; `SPREAD_TICK`, in
`PANEL_TICK`, then calls 3109h itself on the map out of a fight, if the party is
still one figure. Then, spread or not, it centres the view on the leader (`DS:4979h` out of a fight) when
the leader's feet are off the screen or in its top 24 lines (`SPREAD_VIEW_FAR`, through `191F:0281h`): nothing
of the game's does so at a fight's end, which left the view where the last one acted or the player had dragged
it, and the map's walking keeps that distance, so the party walked on out of sight (2026-12-24). (A 5 put in the BIOS's buffer waits there: the game reads
keys only in its keyboard interrupt.) Switch: `gamepatch.PARTY_SPREAD`
(`party_spread`, always on: [the switches always on](DEVELOPMENT-RULES.md#the-switches-always-on)).

**In Wake of the Ravager** (DSCLOG2's PARTY_LOAD, PARTY_GATHER and SPREAD_TICK, sites 231 and 232): the
same store, `mov byte [13FAh],0`, where a load finds the party in the leader's figure (70DA6h) and in the
gathering routine (6A823h, overlay stub 46BD:0025); its caller ([BP+2], [BP+4]) tells a fight's end
(18C9:21C6h and 18C9:31A9h) from the 6 key (18C9:0ED6h). SPREAD_TICK calls the 5 key's routine through its
stub, 46BD:002Ah, with the fight state's +19h (segment 3C10h) 0, and centres the view as SL's does (`1C5F:01F3h`).
There the game often centres by itself, as the next turn or a walker's first step comes.

**The party still after a load** (`formation.py`, both games, #1993). The squares come from the leader's and the way the
leader last stepped: SL `DS:165Bh`, the sequel `DS:19BFh`, 0 north and on clockwise. It is written as the leader steps and is in no
save, so after a load the members walked to other squares. While a game is read in (the screen's word 0 or 4) the
Loader's stats thread puts there the way most members' places fit. The main loop is too slow for it: a load in play has the
map up a fifth of a second after the places are read.

**Members kept off a creature's feet** (both games; [the bug](GAME-BUGS.md#pictures-and-memory)). Out of a
fight the routine moving the map's creatures (in SL's DSUN.EXE file, 206C5h and 20CDFh: its start's
`mov di,[bp+6]` and its loop's end, `cmp si,4 / jge`) walks each member to a square worked out from the
leader's by its facing; a taken square (tile byte 40h, map far pointer `DS:556h`) sends the member to the
leader's square instead, to walk up and stop where its way ends. A creature standing where squares meet
(Reyhan in the Roost at (1728, 1394)) gives 40h only to the square its feet are in, so a member could rest on
the squares beside it, drawn into it. `FORMATION_IN` (site `NS_IMAGE+139`, over the `mov di,[bp+6]`) gives
40h to every square whose middle is under 16 pixels from the feet of a creature within 8 squares of the leader
(a thing 4 and on, drawn, not hidden or mid-step, its draw entry's flag 4, its kind in the things' table not 1,
an object's; never the leader's own square),
noting each; `FORMATION_OUT` (`NS_IMAGE+140`, over the loop's end, run once its last thing is done) takes them
off again, so nothing else (a creature's own walk, a fight, a save) sees them. `FORMATION_SITE`
(`NS_IMAGE+138`, over `mov word [1F8h],1` once a member's goal is chosen, 20C8Ch) gives a member the game
sends to the leader's square the square round the leader nearest it that is free and no other member's goal
(sides before corners), and skips the goal's setting when that is the goal it has already, so it doesn't step
to and fro. The routines are `shared_routines.inc`'s SHARED_formation_ends and SHARED_formation_marks (the marks in
each helper's tail). In Wake of the Ravager the same
routine: `formation_in` 23F82h, `formation_out` 245A9h, `formation_room` over `mov byte [442h],1` at 24557h,
DSCLOG2 sites 105 to 107 (the tail's); its things at `DS:67BBh`, 25h bytes each, the tiles' pointer `DS:538h`.
A leader the player walks onto someone's feet still stands there: only the members' squares are chosen. The
kind (`FR_KINDS`: the things' table, kind and index, 3 bytes a thing, SL `3972h:0C36h`, the sequel's
`3F49h:0C33h`, both in the goals' segment) keeps doors out: a door's leaves and posts are objects (kind 1) drawn
like figures and standing where squares meet, and marked they shut the open doorway to the members, so only the
leader went through (the pens' fire-room door, the arena's bone gates, the Roost's north door; 2026-12-01).
Creatures are kind 2, the pens' gladiators (scenery figures) 0, the sequel's Reyhan 5: all still counted.

## The view in fights

([In the features page](FEATURES.md#the-view-in-fights).)

The game writes the view's place (`DS:1178h`,
`117Ah`) in two routines that centre it (on a figure, `191F:01FFh`, and on a
spot, `191F:0281h`; their callers test first whether the figure is off the
screen, `0AC0:AC7Ah`) and in one that steps it toward a spot (`2191:0BE3h`,
with `27845h` deciding: the spot off the screen, or within the margins at
`DS:2F6Fh` to `2F75h` of an edge it is heading for). The drift in a fight is
the last, called from the routine that moves a fight's figure a step
(`0AC0:C7B3h`, at `C9F2h`) on every step (a monster's only while the game
shows monsters' moves, `ES:19h` of segment `377Eh`). Found with `INT 3` put
over the first byte of each routine in a test build of DSCLOG, which kept its
callers' return addresses: in a fight the centring routine was never called,
and every move of the view came from that call (returning to `1CA37h`), for
party members walking as well as monsters. The patch (`camera_still`, once a
switch, always applied now, `CAMERA`) rewrites that call's 54 bytes of set-up: while `IN_COMBAT`
(`DS:1168h`) is set (a fight, or the party spread out), the game's own on-screen test first, skipping the
step while the figure is on the screen; the figure's spot pushed straight from
its record (one `push dword`). The game's `mov ax,377Eh` stays at `CA15h`: DOS
adds the load segment to that word as the game loads (the EXE's relocation
table), so other code put there runs garbled:
`gamepatch.patched` refuses any patch that changes a word DOS relocates
(`gamepatch.relocated`) or one the overlay manager fixes up (`gamepatch.overlay_fixed`). Out of a fight the same routine runs too (the arena's
opening, the party walking out through the gate: held still, the party never
left the view and the scene never went on), so there it is as the game has it,
as is the map's own walking.

**In Wake of the Ravager** (DSCLOG2's CAMERA_WALK, site 230): the sequel's routine stepping a fight's
figure (1FD6Bh) centres the view at once when the figure leaves the middle of the screen (64-256 across,
64-136 down) and otherwise steps it toward the figure (262C:0D80). The site, over `mov bx,[426Dh]`
(200B7h), sends the routine to its end (2019Bh) in a fight while the figure's feet (SI, DI) are on the
screen. The turn's start still scrolls the view to whoever's turn it is (21341h), as the game has it
(not once the player has moved the view in a foe's turn: below).

## Looking round in the enemies' turns

([In the features page](FEATURES.md#looking-round-in-the-enemies-turns).)

The game reads the pointer for its edge scrolling, and DSCLOG drags the map, in the map's main loop
(`PROBE_SCROLL`), which runs only in a party member's turn: while a foe acts the game runs the foe's
turn and its pictures through its handling of events one at a time (SL's `2531:0707h`, the sequel's
`35A7:0000h`, 2F62Fh), never through that loop. So `FREE_LOOK` (DSCLOG) and `FL_LOOK` (DSCLOG2, in the
tail) run after that handling's redraw (SL's after the foe's turn's own call of it, over `cmp word
[1194h],0` at `1A935h`, site `FL_WAIT_SITE`: in `2531:0707h` itself, which every screen's waits run,
an INT threw Dark Sun Recompiled's creation board out; the sequel's `2F65Dh`, site 179, over
`mov ax,[bp-2]`), in a fight in a foe's turn (whose turn at `DS:4979h` or `426Dh`, 4
and up): a drag with the wheel held moves the view as `PROBE_SCROLL`'s does (from the drag's start,
`CAM0_X`); the pointer within 2 pixels of an edge steps it 16 every other BIOS tick, about the game's
own pace. Each move goes through the game's centring on a spot (SL's `191F:0281h`; the sequel's
`1C5F:01F3h`), which draws the view again and puts back the panel (`VIEW_MOVED`, `PROBE_CENTRE`). A
moved view sets `FL_FREE` and keeps where it was left (`FL_CAM_X`, `FL_CAM_Y`).

While `FL_FREE` is set and a foe acts, the game's own moves of the view are left out (`FL_HOLD`):

- **The turn's start.** SL centres on whoever's turn it is from four calls in `0AC0h` (`1B400h`,
  `1B8BAh`, `1CDFEh`, `1DB8Bh`), most of them after the game's test of a thing in the view
  (`0AC0:AC7Ah`). `FL_VIEW_SITE` answers that test "in it" (`0AC0:ACC0h`, `mov ax,1`) and
  `FL_THING_SITE` sends the centring on a thing (`191F:01FFh`) to its end (`191F:027Fh`) when its
  caller is in `0AC0h` (`FL_TURN_SEG`). The sequel scrolls to the creature in steps of 32
  (`21341h`) only when its test of a creature in the middle of the view (`18C9:000Ah`, `1DE9Ah`) says
  it is not: site 187 answers that call (its way back `18C9:34E3h`) "in it" (`18C9:0058h`).
- **A walker followed.** SL's step toward a spot (`2191:0BE3h`, `FL_STEP_SITE` at `278FBh`) goes to its
  end (`2191:0D39h`, "not moved"); the sequel's `CAMERA_WALK` (site 230) sends the walk's routine past
  its view moves, as it does for a figure on the screen.

Left as the game has them: the centring on a spot (a shot's or a spell's flight is drawn only in the
view, and the game's loop waits for it there: held, an Arena Guard's turn went on for ever), SL's
centring on a thing from the overlays (15 calls, a blow's or a spell's), the sequel's centring on a
creature (`1C5F:018Ch`; a blow (`239C7h`) then marks the creature to be drawn and loops until a frame
has drawn it: held, a thief's blow went on for ever) and the sequel's other eight calls of its middle
test (the overlays', before a blow or a spell). After such a move the next pass puts the view back
where the player left it, and the edge's steps count from there.

**Space** in a foe's turn with `FL_FREE` set and a pass within the last BIOS tick or two (`FL_SPACE`,
in `OUR_KEY`, so no window waiting on keys has it) is kept from the game and sets `FL_SNAP`: the next
pass moves the view onto whoever acts (its thing's place less 160 and 100, as the game's own
centring) and ends `FL_FREE`, so the game moves the view again as before. The map's main loop ends
`FL_FREE` too (`PROBE_SCROLL`: a party member's turn, or no fight). `FL_HOLD` doesn't end it: in a
foe's turn a party member's guard blow sets whose turn it is for a moment.

**A window of the game's up** (the party's defeat): the game waits on it in a loop of its own, its
far pointer at SL's `3F8Ch:0000h`, the sequel's `4499h:0000h` (`FL_WINDOW_SEG`, `FL_WINDOW_GAP`; found
through the overlays' segment table, SL's at file `46770h`, the sequel's at `4B080h`), and nothing is
moved while it is not 0: a drag there drew the map over the window (2026-12-17).

## The computer's turn and the pointer

A member under Computer Control (the creature's `+21h` bit 20h, the sequel's `+18h`) plays only while the
pointer is the walk arrow (`DS:11B8h` 1, the sequel's `1440h`): with the eye (2) or the sword (4) on it the turn
stood still until the player put the arrow back. `MAP_TURN_FAR` (DSCLOG's tail, from `SPREAD_TICK` in the map's main
loop) and DSCLOG2's `SPREAD_CALL` put it back in such a turn by the game's own routine (`0AC0:D597h`; `18C9:2535h`,
1 the mode asked). An item held (3) or an aim (5) is left, and the turn waits for it (Daaki's pick, 2026-12-24).

**It stays as the player set it** (`computercontrol.py`, both games, always on). In the same byte 40h locks the setting while Berserk, Charmed,
Confused or Afraid holds the member (the sequel's 7 and 102, 20, 21 and 35). The end of one cleared 20h and 40h, and in the sequel the end of
any effect did. Now bit 10h, which neither game uses, keeps the player's setting from the start of the hold (SL `7867Ch`, `788FEh`; the
sequel `826C9h`, `82AF2h`) to its end (SL `788C3h` on, `7895Bh`; the sequel `82A6Eh` on, `82B21h`). With another holding effect still there the
member stays held. The code fits in the games' bytes, written shorter. Tests: `tests/test_oldclass_control.py`.

## The pointer in scenes, and where it starts

([In the features page](FEATURES.md#the-pointer-in-scenes-and-where-it-starts).)

With DOSBox's `autolock`, as GOG's setup has it, the first click in the window only takes the
mouse; the next one skips the scene.

How: the scenes (the intro, its logos, the decree and the rest) are played by
one routine (`DSUN.EXE` 568BEh, each piece through `660:20`), whose player
asks the game's event queue between a piece's steps (`929F5h`); a key, DX 1,
ends the scene (`92A28h`). The game's own mouse handler isn't installed yet in
the intro, and the mouse driver's pointer can't be drawn there: the scenes'
VGA mode is unchained (mode X, 4 planes, page flipping), which DOSBox's driver
draws as garbage. So DSCLOG draws the game's own arrow (its pointer on the
menus, `RESOURCE.GFF`'s ICON 6001, 10 by 13 in 11 colours of `GPLDATA.GFF`'s
palette). The Loader reads it from the player's game at each start
(`scenepointer.py`) into `dos\POINTER.BIN`, which DSCLOG reads over its
`CP_DATA` as it loads: the rows, the colours (6 bits a part), then each row's
pixels as colour numbers, ending with 0. Without the file DSCLOG keeps a plain
black and white arrow of its own, so nothing of the game's is in the mod. A blank
arrow, or a palette cut short of its colours (a damaged game file), leaves no file.

- **At each step** (`CINE_STEP`, the step's `or dx,dx / jz`): a button pressed
  since the last step (`INT 33h` function 5, both buttons) makes DX 1, as a key
  does. At most 30 times a second the arrow is wiped and drawn again where the
  driver has the pointer (function 3), each of its colours as the scene's
  palette's nearest (read from the DAC, the three parts' differences summed; of
  equals the last, as a picture seldom uses them), in the page shown (the CRTC's
  start address), each pixel's plane selected with the sequencer's map mask and
  the graphics controller's read map (both saved and put back, with the
  controller's mode, bit mask, set/reset and rotate). What was under it is kept,
  and put back only where the arrow still is: a frame drawn over it since stays
  as it is.
- **From the game's timer** (`PROBE_TICK`, while a scene plays): 30 times a
  second the arrow follows the pointer, and about 7 times it is drawn afresh,
  palette and all, so a still picture fading in shows it. The game writes its
  palette with interrupts off, so the timer never reads the DAC halfway
  through its writing.
- **At the scene's start** the driver's ranges are made the screen's (0 to 319,
  0 to 199; its own are 640 across) and the pointer put where it was last
  seen (`MP_X`, `MP_Y`: the arrow's place in a scene, the game's mouse events'
  out of one; the middle at first); a video mode set puts them back, which the
  next step sees (an x past 319) and sets again.
- **In a scene's wait** (`CINE_WAIT`, the wait's `or bx,bx / ja` at `927DFh`; the wait, `927A1h`,
  counts BX of the game's ticks and looks at nothing pressed, so a still picture's hold, the SSI
  logo's 5 seconds, played to its end): each tick is a step as above with no event (DSCLOG calls
  `CINE_STEP` with DX 0), and a click there makes the wait give 0 (`927EFh`), which the scenes'
  player takes as a key's end, so the scene ends at once. A key is still read at the next step only
  (the game's queue isn't read in the wait).
- **The song's fade after the intro** (`music_fade`, always applied): the script command that
  changes the song (1FB12h, from the scripts' interpreter at B360h) gives the music routine
  (35D1:265h, 3B375h) a fade of 1388h (5,000 ms); that routine fades the old song out and holds the
  game in a loop on the timer's count (3B440h) until it is over, then fades the new one in over the
  same time. That hold was the grey screen of about 5 seconds before the main menu. The patch makes
  it 3E8h (1 second), for every script's change of song. Wake of the Ravager's script command for
  it is an empty routine (no fade, no wait).
- **The main menu's song after RESTART** (`music_playing`, always applied): the same command (1FB1Fh) skipped a song the
  scripts had asked for last (DS:1671h), whatever played by then. An area's song (62363h) isn't noted there, so after RESTART or a
  party's death the opening's request for song 17 was skipped and the area's song went on. It is compared with the song
  playing (DS:3D75h) now.
- **At the end** (`CINE_END`, the scenes' routine's `or si,si / jz`, where
  every scene comes, played or skipped) the arrow is wiped.

**Where the pointer starts.** After a video mode set the driver puts its
pointer in the middle of its 640 across; the game then gives it the ranges 0
to 319 (`2A8F2h`), which leave it at the right edge (318, 100). Just after
that (`MOUSE_SET`, its `mov word [0A12Dh],0`) DSCLOG moves it back to where
it was last seen when it is there (function 4; `MP_X`, `MP_Y`, kept by the
scenes' arrow and by every mouse event the game is sent: the middle before
the first), so a pointer moved in the intro or on a menu stays put through the
next screen's video mode set. The driver's own speed is 8 mickeys a pixel
across and 16 up and down; as the game resets the driver at its start
(`MOUSE_INIT`, `356F5h`, after function 0) and again with the ranges, DSCLOG
makes them 8 and 10 (function 0Fh): the window's aspect correction makes a
pixel 1.2 times as tall as it is wide, so 10 moves the pointer as far on the
screen up and down as across.

**Its speed in a window.** With the mouse captured, DOSBox 0.74 moves the
driver's pointer by the desktop mouse's motion times 8 over the mickeys a
pixel (`Mouse_CursorMoved`: one game pixel for each desktop pixel at 8), so in
the usual window, three times the game, the pointer moved three screen pixels
for each one the desktop pointer would: fast, and in steps of three, which
made placing items fiddly. The Loader's DOSBox settings set the mouse's
`sensitivity` (which scales that motion) to 100 over the window's scale, 33 in
the usual window (`launch.display_lines`, with `MOUSE_START`), and
`autolock=true`, as GOG has it: uncaptured, DOSBox reads the desktop pointer's
place in the window instead, which the sensitivity would scale too. In full
screen the scale depends on the monitor, and DOSBox's own is kept.

The two are switches (`SCENE_POINTER`: `cine_step`, `cine_end`; `MOUSE_START`:
`mouse_set`, `mouse_init`). The room in upper memory came from the freeze
report's records (32 to 16, taken half as often).

**In Wake of the Ravager** (DSCLOG2, always on). The sequel plays its films
(FLI, the intro and the rest) with a player of its own (831D4h) in mode 13h,
chained, and asks after each frame for the Shift keys only (`test ax,3` at
8335Ch: Shift held about a second skips the intro; no other key does). Its
narrated opening after START GAME waits in a loop
for the speech to end (69BDDh: `call 230:51 / or al,al / jnz`), with a planar
picture up, and can't be skipped at all. DSCLOG2 puts SL's arrow in both:
`FLI_KEY` after each frame (a press makes the Shift bits, so the game's own
skip follows; the arrow drawn each frame, as a frame overwrites it), `FLI_END`
as the player ends (the arrow wiped), and `SPEECH_WAIT` in the speech loop (a
press stops the speech with the game's own routine, 37B3h:3A5h, and the loop
ends as if it had; the arrow drawn only when the pointer moves or every 4 BIOS
ticks: the loop runs hundreds of times a second while the speech plays, with
the game's timer at about 1 kHz, and redrawing on each pass left the arrow
never on screen). The drawing is SL's (`cp_draw`), with each pixel's address
by the sequencer's chain-4 bit: `y*320+x` chained, SL's plane and offset
otherwise. The pointer's start and speed are SL's `MOUSE_SET` (2F110h, after
the ranges) and `MOUSE_INIT` (39F0Bh, after the reset). The sequel has no ICON
6001 or PAL 1, so the Loader writes `POINTER.BIN` from the Shattered Lands
folder (`ravager.write_pointer`).

**A map scene's voices** (`voice_wait`, since 2026-12-27). A script's request 44 plays `SPCHn.VOC` (222EAh)
and waits in a loop of its own (2240Fh) with the same bytes as the opening's, so `SPEECH_WAIT` is put there
too, at 22414h: a click ends that voice, and the text box kept back comes at once and stays up. The longest is
the quarrel at the Verini Temple's meeting (`SPCH56.VOC`, 2 minutes 25 seconds). A key doesn't end it: DSCLOG2
has no room for the test. The game's own arrow stays on the map while a voice plays, so `SPEECH_WAIT` draws none
there: it knows this wait by its way back (`VOICE_IP`). Until 3.0.5 it drew a second one in DOSBox, and the patch was
left out of DOSBox's and DOSBox-X's starts. Shattered Lands has no such voices.

**The opening told once** (the patches `narration_once*`, `test_narration_once`). START GAME notes narration
49 (`INTR49.VOC`) in a byte, selector 370h +4 (812C9h), and a map script's request another number; the
loading picture (71E9Eh) plays what is noted there, 63h being none. The original never takes the note away,
so every later LOAD in that sitting, F9's too, played the opening's 48 seconds again behind the picture (a click
ended it). Now the note is 63h again once the wait is over. Shattered Lands has no such narration.

**The message box in the sequel** (NO PATH FROM HERE, NO LINE OF SIGHT, a
scroll's YOU LEARN THE SPELL) waits Shattered Lands' time from `MSG_SHOWN`
(5 of the game's clock, 52 ms, as SL's box counts 10,000 event passes, about
0.05 s) plus the options' MESSAGE DELAY past its least (`[26B7h]`, tenths of a
second, 20 to 100; the Loader's `message_delay` patch starts it at 20, not 50); a left or right press (taken from the game's events by DSCLOG2's
mouse handler while the box waits) or a key (taken by its INT 16h hook) ends
the wait at once, as Shattered Lands' own box closes on a key or a click.

## Spells on the Effects screen

([In the features page](FEATURES.md#spells-on-the-effects-screen).)

A click on an effect's icon on the Effects screen ends it in the game; with the
mod (`gamepatch.EFFECTS_KEPT`, always in the game's copy), a spell's effect
is left on: two jumps in the screen's click handler (DSUN.EXE 7F226h and
7F236h, the patches `effects_click_low` and `effects_click_high`) go to its way
out instead of to the routine ending an effect. A psionic power's (spells 8Ah-ABh) still ends, as stopping it there is
how a power is dropped.

Wake of the Ravager's handler (8B08Fh, four patches `effects_click_*`) does the same, but for Anti-Magic Shell (spell 68):
its caster can't cast while it stands, so a click ends it, by the way a power takes past its mark in the character's record.

## CHOOSE A SPELL's grid

([In the bugs fixed](GAME-BUGS.md#numbers-and-pointers-on-screen); `spellgrid.py`.) The window (WIND 17500 in RESOURCE.GFF) has 21
places for the spells on offer, APFM 2BCDh-2BE1h, which the routine (85560h) fills in that order:
the first 15 are the middle five of seven columns, row by row (x 47 to 123, y 24, 44, 64), the next
three the right-hand column (142), the last three the left-hand one (28). Past 15 spells the grid
sat right of centre: the game's 4th level has 16 wizard spells, and with the new spells the 1st has
17 (its own 12 and five more; seen 2026-11-16, compared with the window in the unchanged game's RESOURCE.GFF, the same). The
Loader's copy of RESOURCE.GFF (`icons.py`'s chunks) has the first 18 places six to a row, 19 apart,
filled row by row and centred where the seven columns were (x 38 to 133): room for 18, one more than any level offers, and
the last three stay as they are. The routine and its clicks are the game's: only the places move.

**Its words stay.** The opening routine writes "CHOOSE A SPELL," and the chooser's name after the window is drawn; LEVEL and CANCEL drew the
window anew without them. `spell_words_stay` ends both in the opening's last part (858B4h; the sequel's 934D1h), called as a routine whose
frame `spell_words_frame` makes where a closed page's drawing was.

## More saves

([In the features page](FEATURES.md#more-saves).)

How: the save names the game searches the folder for and writes a save to
(`SAVE??.SAV`, `SAVE%.2d.SAV`) are two strings in its memory; DSCLOG changes
their fourth letter for the page. The window's event routine leaves keys and
buttons it has no use for to a jump to its end; the patched game has DSCLOG
take them there (`INT D8h`, `INT D7h`), and for a new page run the window's
own routines that search the folder, draw the rows and draw the window. Enter
is taken out of the window's key table, so it comes to DSCLOG too, which goes
on to LOAD (or SAVE) as the table did, but not on a row with no save. The
buttons are the game's kind, in the Loader's copy of `RESOURCE.GFF`: placed
in the window under EXIT, with pictures made from EXIT's, its letters taken
away and the page's put in with the game's text font
(`dsloader/savepages.py`; the buttons' own carved letters have no P, G or
digits). LOAD is out of use while the load window's chosen row has no save: set as the window is drawn, and as a
row is shown as chosen (LOAD_PICK, at 74ED1h, 7E0F8h in the sequel), which a click, Up and Down all come to. The game's
own Down stopped on an empty first row after the last one, with no row shown as chosen and LOAD still lit, and LOAD then began
a broken game; it goes on as Up does now, to the last save (`load_down`, 749E0h, 7DB8Ah in the sequel).

The other pages are `SAVB`, `SAVC`, `SAVD` and `SAVQ` (the QUICK page, DSCLOG's fifth letter:
`PAGES`, `sp_letters`), not `SAVE11` on, so the game's own
window never sees them: it puts each save it finds in the row its number names,
with room for ten, and a `SAVE11.SAV` would be written past the end.

Saves under their names (`dsloader/namedsaves.py`): every few seconds the
Loader (its window, the start with no window and `dicelog`: `following.NamedSaves`; `play` once more as the game has
closed, and never in an area test) looks at the 40 slots' files of pages 1 to 4 (not the QUICK page's: its slots are written
over in turn, each with the day and time in its name, so a copy of each would only come and go;
`cloud_saves` before the game folder, as
GOG's DOSBox mounts it over the folder), and copies a save whose bytes differ to
`Named saves/` as `Page P slot NN - NAME.SAV`, the name from the save's
`STXT 1` (up to its first NUL; characters Windows won't take become `_`). A
slot's other copy moves to `Earlier saves` there, its save's date added to its name
(`Page P slot NN - NAME - 2026-12-26 21.40.SAV`): no copy is ever written over or deleted
([why](DEVELOPMENT-INTERNALS.md#whose-a-save-is-and-who-may-change-it)). **Put a save in a slot...** copies
a file with valid party tables back as `SAVE`/`SAVB`/`SAVC`/`SAVD` + the slot, through a temporary file,
the slot's save first kept in `Earlier saves` too.

**In the sequel** (DSCLOG2's MORE SAVES): the same letters in the same two names (DS:2088h, 20B9h) and the
same buttons. The sequel's save and load window is WIND 18500 (Shattered Lands' 3009, the same items at the same
places), its EXIT button 18302 with picture 18109 (the same drawing in the sequel's colours, in its packed form):
`savepages.rav_chunks` puts PAGE 1 to PAGE 4 and QUICK (478Ah to 478Eh) in the Loader's copy of RESOURCE.GFF,
made after ravui from the EXIT the copy then shows (Shattered Lands' with the interface on), their colours read off
that picture (`savepages.SAMPLES`). Site 238 takes both of the window routine's ways out for what it has no use
for: a key (7DABCh) and a button (7DD51h; the routine's `[BP+6]` says which, 6 or 2). PgUp, PgDn and the buttons
change the letter and run the window's own routines, as DSCLOG does (search the folder, draw the ten rows, choose
a row, its name below), then set the buttons' states (PAGE_BUTTONS: the page shown out of use, and LOAD while the
row chosen has no save) and draw the window again. Enter is out of the window's key table (7E04Ah: Esc, Enter, Up,
Down), so it comes to site 238 too: on to LOAD (7DE21h) unless the load window's row chosen has no save. Site 216
sets the states as the window opens (in place of the `add sp,4` after the opening routine draws the window: the
far call before it is fixed up as the overlay loads). Site 239 gives each page's GREQ chunks their own numbers (B
200 + the slot, C 300, D 400, QUICK 100), and the load's GREQ read (site 84) takes the same base. The map's first
pass with no window up notes the page of 1 to 4 shown and puts QUICK back to it, so a window opens on the page of
1 to 4 shown last, as in Shattered Lands (where the Loader does it).

### Quick save, quick load and autosave

([In the features page](FEATURES.md#quick-save-quick-load-and-autosave).) `dsloader/quicksave.py`
holds the policy; DSCLOG has two small parts, `QS_KEY` and `SAVE_TICK`.

**The game's own keys.** On the map the game reads F1 (the SAVE window, the game going on
after), F2 (the LOAD window), F3 (quit), F4 (music on and off) and, from its key table at
DSUN.EXE 1BC5Bh, F5, F6, F9 and F10. F5 (1B811h) draws the view again and nothing else; F9 (an
overlay's entry, 810DCh) breaks the camp the game's rest routine at 80Fxxh makes (the party's
creature records' +1Dh 4, a fire and bedrolls put on the map), and does nothing otherwise. Neither
showed anything on the map in the pens. So F5 and F9 are the two keys, and while the party camps
(+1Dh 4) the Loader gives both back to the game.

**The keys.** The Loader writes the two keys into DSCLOG's header (`QS_KEYS`, +1878; FFFFh with
the switch off, so they stay the game's). `QS_KEY` (from `OUR_KEY`, the INT 16h hook) takes one
and counts it (`QS_SEQ`, +1882, a word each) only while the map is up: its label is on (`on_map`) and the game's `LOOP_ON` isn't 0
(`SHARED_map_open`; DS:0BB6h, the sequel's 0D9Ch: 0 under a window, a talk, a screen or a menu). Up to 3.0.4 it asked instead whether
the map's main loop had run within the last two BIOS ticks. On a slow computer a pass takes longer than that, so the key was left to the
game, and the sequel's own F5 switched the sound effects with no save made (#1915). In a fight the keys are taken on everybody's
turn now, and the log says that the game can't save there. While the game writes a save, for up to half a second, the helper takes the keys too
(`QS_SAVING`, from the call to the loop's next pass), as the sequel's own F5 would switch the sound effects off. With the Loader
silent for five seconds (`STATS_FRESH`) both are the game's again.

**A key pressed while something is under way** isn't lost (`_held`): during an autosave, while a new save isn't seen in its folder yet, and for the
three seconds in which a loaded game or a new companion settles, F5 and F9 wait and are done after it. Of a window that opens first the player is
told (`BUSY`). F5 while a quick save is being written is that save: the game stands still meanwhile. F9 again while its window is on its way does nothing.

**The pass F9's window opens in.** `SAVE_TICK` opens it in the middle of a pass of the map's main loop, where the game itself never does. The loop
asks only at its start whether the map is up (DS:0BB6h, the sequel's 0D9Ch, 0 under a window), so the rest of the pass went on: when somebody had
moved, their piece of floor, their shadows and the corner button were drawn over the window. It draws through the memory that then holds the
window's art, hence the strange tiles. `PROBE_SCROLL` now asks the same after `SAVE_TICK` and goes where the loop goes (`LOOP_OUT`).

**A save.** The Loader writes the file (the game's save path, DS:4B81h, `.\` as the Loader starts
it, then `SAVQnn.SAV`) and the name into `SAVE_TEXT` (112 bytes in the tail, its offset at +1888)
and sets `SAVE_REQ` (+1886) to 1. `SAVE_TICK`, called from `PROBE_SCROLL` (its work is `SAVE_FAR`'s,
code in the tail run through `TAIL_CALL`: [DSCLOG's segment](DEVELOPMENT-INTERNALS.md#dsclogs-segment)), sets it to 0, and
unless a fight is on (the word at 377Eh:0019h, which the game's own menu tests: "CAN'T SAVE
DURING COMBAT") calls the routine the SAVE window's wrapper calls, the overlay entry 4242h:0089h
(DSUN.EXE 6912Dh, `save(far file, far name)`), through its stub as `GIVE_XP` calls its overlay;
then leaves 3 (saved), 4 (the routine returned 0) or 5 (a fight). The routine writes the SAVE
chunks and `STXT 1` into `DARKRUN.GFF` and copies it to the file; it shows nothing.

**A request is for this moment and this game.** The helpers look only at `SAVE_REQ`, so the Loader sees to the rest (`QuickSave._ask`,
`_in_the_way`): a request is written only with the map up, and watched for a tenth of a second, till the helper has it. If a window opens first (F9 and F1 pressed
together), it is taken back. One that waits is taken back as soon as a window is up, a game is loading or the main loop has stood still for half a
second, and after 6 seconds in any case: taken after F2 and a load, it would save the loaded game under the name of the one before. What is left is the instant
between the Loader's look and the helper's, which only the helper could close.

**"Quick save" is said of a save that is there.** `SAVE_REQ` is also a road's (travel.py) and the banner's, and the helper writes 3 over
whatever is there once one of those is over. So the Loader asks for no save until they are answered (`QuickSave.run`, `_others_turn`; F5 pressed meanwhile is taken after them). After a
3 it looks in the slot: another save than before, and a whole one (`_made`, four seconds at most, as a shared drive shows it late). One cut off is `Quick save: not made. Save again`.
One that can't be read is said to be so, not saved. Where the slot has nothing new at all, the game may save in another folder than the Loader looks in. The
line says where the save isn't, and F5 asks for that same slot until a save is seen in it (`_unseen`): the next slot could lose a good save there each time.

**The folder is the running game's own.** The dice log asks for it as it joins a game (`DiceLog.played`, `folderlock.played_from`): the words come from the lock
file of the Loader that started the game, or from the game's command line, never from the Options tab, which may name another copy of the game. Until it is
known F5, F9 and the autosaves do nothing. It is asked for every two seconds, and after ten the player is told and at each key again (`NO_FOLDER`), as in
a game that an older Loader started, or one started by hand. The game's own F1 and F2 always work (Daaki's choice, 2026-12-26).

**An autosave that a window comes before** is asked for again once the map is back (`_not_taken`), unless another game is loaded first: that party's place is
no new area, also when it is loaded under a banner or a road's script (`loaded`).

**A banner.** The helpers show words of the Loader's in the box of the game's own SAVING GAME and PLEASE WAIT (its overlay
entry 41B4h:0020h, 561D7h; the sequel's 466Ah:0020h, 5A68Eh). `WAY_TEXT`, 32 bytes just before `SAVE_TEXT`, holds them: up to
29 letters and a 0, then at +30 (`WAY_AREA`) the number of the area they are for (`QuickSave.banner`). The 22 of YOU HAVE BEEN WAYLAID! fit well.

- As a fight starts in that area, `ACID_ROUND`'s first round calls `WAY_ROUND`, so the banner stands before round 1 even when the
  foes attack at once: the Loader's look at the game would come too late.
- `SAVE_REQ` 8000h (`REQ_NOTICE`, `QuickSave.notice`) shows them at once. The Loader asks for no save while it is there.

`WAY_SAY` takes the combat log's panel off and draws the view again (`WAY_CLEAR`), has the box drawn, waits 36 changes of the BIOS
clock (two seconds; counted, as the clock starts over at midnight) with the game standing still, draws the view once more, or the
fight's first moves would scroll the box about the map, and empties the words, so they come once.

In Shattered Lands `WAY_CLEAR` is called through `seg_near`, whose way back lies after a `retf`. A Dark Sun Recompiled whose lists
lack those addresses begins the round again and again until the game ends with "Stack overflow!": build it with a finder that reads
`seg_near` (`seg_near_returns`, tools/helper_symbols.py there).

What the window does besides, and why the direct call needs none of it (Verified:
[log](../playtest/logs/2026-11-17-quick-save.md)):

- opening the window (overlay 428Ah, 7452Dh) closes the item boxes (1587h:22BAh), stops the
  map's drawing while the window is made (1587h:2CCBh, undone by 2C8Dh at the end) and sets the
  pointer's shape (191Fh:0B36h, 4): all for the window;
- the wrapper (7468Bh) shows SAVING GAME and GAME SAVED and, after the save, writes the 11-byte
  `PREF` 100 chunk (music, sound and such) into **`CHARSAVE.GFF`**, not into the save; a load
  reads it from there if it is there. `DARKSAVE.GFF` is written by neither.

A save by the direct call and one by the window at the same game second (the look pointer up,
which stops the clock) differ in the name and in six words of `SAVE 1` (the map objects' records,
32 bytes each: the word at +15h of the four party members' and two more), which hold a picture's
slot number while the map is open and the picture's own number (negative) while a window has it
closed. Loading either gives the same game (the same places, clock and numbers, in the same
session and from a fresh start), so a load makes those words again.

**Safe moments.** `PROBE_SCROLL` is called only from the top of `main()`'s loop (1A947h), the same
loop whose event dispatch reaches the game's own SAVE window: a save from there is made at a
moment the player could have pressed F1. It is never inside a talk or a message box (their loops
are nested and don't come back to it), and scripts that wait across passes of the loop (Kurzak's
call, the escort to the fountain) are saved by the game's own save in the same state. Tried: a
quick save with Kurzak's call pending, and autosaves after the fountain's ambush, on coming into
the arena and after Scar's bout there (the arena's patience running), each loaded from a fresh
start and played on: the call still stood, the Announcer and the bout began, the arena's next
bout came.

**Quick load.** The Loader writes the row of the page's newest save into `SAVE_TEXT` and sets `SAVE_REQ` to 2:
`SAVE_TICK` puts Q into the two file names (as DSCLOG's page buttons do), chooses that row
(3BA7h:04E4h) and calls the overlay entry that opens the LOAD window (428Ah:0020h, what F2 and the
menus call). The load itself is the window's (Enter or LOAD). In Shattered Lands DS:0BC9h
stays 1 under this window (the menu's own LOAD makes it 2), so the combat log stayed over PAGE 3,
PAGE 4 and QUICK; and the log taken off with the window up has the map drawn over the window with
the wrong tiles. So the Loader has DSCLOG take the log off first (`QuickSave.load_up`,
`DiceLog._map_up`), sets `SAVE_REQ` to 2 two passes of the map's loop later (`LOG_PASSES`), and
puts the log back once DSCLOG has answered. The sequel's word changes under its window, so
nothing waits there (`Layout.hide_log`). The window never opens on
the QUICK page by itself: whenever it is shut (the map's loop running, DS:0BC9h 1) and the page's
letter is Q, DSCLOG and DSCLOG2 put back the letter of pages 1 to 4 they saw last, and the row
chosen on it (`PAGE_KEEP`, `PAGE_BACK`), so a save made by hand doesn't land in a slot that is written over in
turn, nor on the quick save's row of page 1. Seen in the game: an F1 save after an F9 window had gone to
`SAVQ01.SAV` before the letter was put back, and to page 1's slot 7 before the row was.

**Autosave.** The Loader asks for one when the region (DS:117Ch) has changed, or a fight has
ended, and for 4 seconds since the map's loop has run with the game on the map (DS:0BC9h 1) and
no fight; not while a game is loading (the dice log's `_party_check`: the party changed or the
clock went back) and, after a fight, not within a minute of the last autosave. The Loader keeps
observing the area and fight while a keypress or an in-progress request has priority. A due
autosave waits for a free request slot and the usual map conditions. The dice log's load signal
resets the area and fight timers. The first running map after that signal sets the starting area.
The region can still be the old one when the signal ends, so comparing against it could trigger
another autosave four seconds later. Names alone cannot identify a save, since the clock shows
only minutes and different areas can have the same shortened name.

Slots 1-5 hold quick saves and slots 6-10 hold autosaves. Each
kind takes its first empty slot, then its oldest file.

**The disk.** The game's save showed "Disk Space Low !!!" when DOS reported under about 2.7 MB free, and
saved all the same. A full disk cut its working file, `DARKRUN.GFF`, short, and the save after that
ended the game. Both games' check (`save_needs_room`, SL 0x6917D, Wake 0x70C4D: `gamepatch.disk_checks`)
now shows its box and saves nothing, before a file is opened. DOSBox always reports 262 MB for a mounted
folder (`localDrive::AllocationInfo`), so the Loader looks at the real disk each second and, with under
4 MB free in the saves' folder, writes "NO ROOM ON DISK" over the game's text (`_room_told`): the patch
reads its first letter. The Loader asks for no quick save or autosave then, saying so.

**Time and memory.** A save took 0.34 s from the request to the answer (five measured, 20,000
cycles), the game standing still for it; the game's memory read the same before and after
(95 KB of DOS memory free, `heapcheck`). What the two routines and their text cost DSCLOG:
[the limits](DEVELOPMENT-INTERNALS.md#the-limits).

Tests: `tests/test_quicksave.py` (the slots' rotation with the two kinds kept apart, the names,
when an autosave is due: a new area, a fight over; not while a game loads, a window is up or the
disk is nearly full; what is asked of DSCLOG and said; and DSCLOG's `QS_KEY` and `SAVE_TICK` in the
emulator).

## The ADD list's card

([In the features page](FEATURES.md#the-add-list-shows-the-character).)

How (`dsloader/addlist.py`, LIST_CARD in both helpers, `SHARED_list_card`): the ADD window (WIND 3024, the
sequel's 18501) is ten row buttons, a strip that repeats the chosen name and a column of buttons. The Loader's
copy of `RESOURCE.GFF` has it with narrower rows (buttons of their own, 5A00h on: the game's row buttons are the
save window's too), the other buttons in one row under them, no strip, and two pictures of its background: whole,
with three empty panels (60FFh), and the panels alone (60FEh), put back before another character is drawn.

The game reads each saved character whole into a party slot only to take its name for the list. The helper keeps
what the card needs from it then: race, sex, classes, levels, scores, hit points and PSP. One site at four places,
told apart by the way back:

- **the window made**: its rows are given the game's own numbers, so the game's code finds them. A window without
  the Loader's rows is the game's own, and gets no card.
- **a character read**: the copy above, and the name cut to 80 pixels, a row's width (in the list only).
- **the window's background drawn**: ours with the card on it.
- **a row chosen**: the card drawn again.

The painting is the inventory's ([class figures](DEVELOPMENT-GRAPHICS.md), `inventoryart.py`: the helper works out its number
from the figure and the classes, and takes the game's own picture when the file has none). It stands on the inventory's parchment (BMP 13005, each game's
own), made the panel's size by leaving out some of its plain middle, so the torn edges are whole. Most of the sequel's own
paintings have a box of that parchment painted in; the copy has them cut out (`cut_out`), here and on the inventory. "Male" and the race share a line when the
panel has room for it; with three classes the lines are 7 pixels apart, not 8. The 40 places kept cost 960 bytes in
the helper's tail, and nothing in the 64 KB segment but its stub.

## More characters

([In the features page](FEATURES.md#more-characters).)

How: the game's file routines take any number; only its loops over the
characters stop at 20, its roster list has room for 20 and its "Maximum
characters" check counts to 19. The patched game has 30 and 29 there
(`dsloader/gamepatch.py`, a byte each).

A New character counts as Okay wherever the game tests for Okay: a jump each
(`NEW_AS_OKAY` in `dsloader/gamepatch.py`), and `game.py` does the same.

## Game speed

The [speed presets](PLAYING-WITH-THE-MOD.md#speed-presets-by-engine) give cycles per millisecond.
DOSBox-X uses the normal core at 8,000 and a dynamic core for Faster and Fastest.
The higher settings compensate for less work per cycle than GOG's DOSBox 0.74 (see `dosboxx.SPEEDS`).

([In the features page](FEATURES.md#game-speed).)

Measured in the slave pens with the whole party walking and everything on
(`playtest/framerate.py`, which counts DSCLOG's page flips, the steps run and
lost, and the leader's map units while walking; playtest/logs/2026-11-08-drawing-savings.md):

| Slave pens, whole party walking, everything on | Pictures a second | Steps lost a second (of 96) | Walking, map units a second |
|---|---|---|---|
| 20,000 cycles, steady pace off | 18.9 | | 103 |
| 20,000 cycles, steady pace on | 15.5 | 25 | 112 |
| 35,000 cycles, steady pace on | 18.9 | 14 | 141 |

The [steady pace GIF](PLAYING-WITH-THE-MOD.md#steady-pace), from the same save at 20,000 cycles, was filmed again on 2026-12-24.
Its short walk took 1.33 s with steady pace off and 0.93 s with it on, more of a gain than the table's.

A fixed schedule of 70 frames a second on the clock (a tick 70 units, a frame
96) doesn't suit the game: the map draws only when something moved, about 17
times a second, so every frame looks late, and at 20,000 cycles it showed 6
pictures a second and left out 17. The Loader's two speeds run DOSBox's dynamic core (GOG's settings run
this game on the slower normal core): the same cycles do more, at about a third
less of the computer's time.

**Steady pace** (`gamepatch.STEADY_PACE`, DSCLOG's STEADY PACE): the map's
frame (DSUN.EXE 1E8E4h) calls the step for everything (`call far 1DF3:26DC`,
which also builds the list of what moved at DS:57D0h, 10 bytes each: where
the thing was drawn, its size, the thing) and then the drawing of that list
with the page flip (`call far 1DF3:15EA`), the flip waiting for the vertical
retrace; the frame is drawn only when something moved. The step runs only when
DS:1F7Eh is set, which the game's timer (1DF3:29E8h, with the game's clock
DS:11D6h, 96 ticks a second) does at each tick, and clears it: a step a tick
at most, and a tick passed while drawing is a step lost. The "think" that
starts a figure on its next square runs once a step, for one creature at a
time, so catching up a figure's animation steps alone (tried before) only made
it wait at the end of its square. PROBE_PACE_PASS counts the steps run (the
flag set as the step is called); PROBE_PACE_DRAW, at each frame, adds the
steps lost since the last (the clock's ticks less the steps run) to a debt in
quarter ticks and takes off an allowance (`PACE_ALLOW`, 1.5 ticks: about what
the unmodded game's own frames lose, 22 steps a second at 16.4 frames). While
the debt is above 0, on the map (a
fight, the fight state's +19h, draws every frame), the drawing and its flip are
left out and the list is kept in the far block (FAR_PACE, 64 entries); the
next frame drawn has it added after its own, so the old places of what moved
in the skipped frame are drawn over too. PROBE_PACE_PASS sets "something
moved" after the step when a kept list has waited 2 ticks, so a frame is drawn
for it though nothing has moved since. A pause of 24 ticks (a load, a talk)
starts the schedule afresh; the debt is held between -1.5 and 16 ticks.

To count the pictures the game shows, read DSCLOG's `flip_count` (header
+1832, counted at each flip); `pace_ran`, `pace_lost` and `pace_skipped` count
the steps run, the steps lost and the frames left undrawn (`playtest/framerate.py`
finds them by a symbol map of DSCLOG as built).

The Loader's drawing is as cheap as it can be without looking any different:
a shadow is darkened a plane of the video memory at a time (the graphics
card's registers set four times for a figure, not four times for each of its
rows), and a dust puff's pixels are worked out a row at a time, only within
its outline and the part of the view being drawn again. The pictures the
Loader draws the party's gear on are each exactly as long as their outfit,
with only the room round the figure that the party's longest weapon needs in
that frame (`partyweapons.room`), since the game draws a walking figure's whole
picture at every step.

The drawing's savings, with the same picture
(`tests/test_dsclog_drawing.py` runs it over a scene of figures against an
emulated VGA, checks every screen against the one drawn before the change, and
counts the instructions; DOSBox charges about a cycle each). A figure's shadow
is tested against the part of the view being drawn again using its frame's
real width and height, so a figure whose shadow can't reach that part costs
nothing (the strip right of the combat log's panel and the rows under it are
drawn as parts of their own). A frame row outside that part is passed over
before any of its runs is worked out. Each thing remembers which slot of the
shadows' cache holds its frame, so the 80 slots are searched only for a frame
not seen before. The spans are darkened through `XLAT`, and the slant of a
run comes from a table in place of a division. A dust puff's thickness by age,
row and column is worked out once (DUST_BUILD, in the far block) in place of
for every row of every puff, every pass. A see-through figure's pixels go
through `XLAT` in place of a call. Some other passes are skipped. The panel is put again only when the floor drawn
reaches it: the game draws the figures of a rectangle on a page of the
rectangle's own, so the rectangles REDRAW_PARTS draws round the panel can't
cover it. The view is drawn whole at most once in a pass of the main loop
(the panel and the labels each asked for it after a scroll). When no slot
holds a label, LABEL_STAMP returns at once. After walking stops, the dust's
leftovers are cleared with a rectangle round them, not the whole view. A
palette too dark for DARK (a fade, or a dark area) is tried again twice a
second, not in every floor pass. Rings alone widen the rectangles by 16 and 8
pixels, not by a shadow's 72 and 44.
A walker raises a puff every 6 pixels walked (not the clock's ticks); a
walker off the view raises none.

**In Wake of the Ravager** (DSCLOG2's PACE_PASS and PACE_DRAW, sites 233 and 234): the sequel's map frame
(21A61h) has Shattered Lands' shape: the step for everything 21E0:2BB9 (its "something moved" a byte at
[BP-1]), the drawing and flip 21E0:1478, the step flag DS:265Ah and the clock DS:145Eh set by the timer
(2A1AAh), the list of what moved at 42A2h:0028h. The counters `pace_ran`, `pace_lost` and
`pace_skipped` are in DSCLOG2's segment (offsets from `nasm -l`).

## Picture and music

([In the features page](FEATURES.md#picture-and-music).)

Both are lines in the configuration the Loader writes over GOG's
(`launch.write_conf`: `dosbox_dicelog.conf`, read after GOG's
`dosbox_darksun.conf`), from `picture` and `midi_device` in `settings.json`.
What follows is DOSBox 0.74's source (GOG ships it beside its DOSBox:
`src/gui/render.cpp`, `sdlmain.cpp`, `midi.cpp`, `midi_win32.h`).

**The picture** (`launch.display_lines`, `launch.picture`). The game's mode
13h is 320x200 with both sides doubled by the VGA, so DOSBox applies the
`scaler` without "forced". GOG's settings are `output=ddraw`, `aspect=true`,
`fullresolution=desktop`: a scaler makes the picture 2 or 3 times 320x200 and
the output stretches it to 4:3 (and in full screen to the desktop).

| Game window | Plain | Scanlines, TV | Sharp |
|---|---|---|---|
| Single | `scaler=none` | plain | plain |
| Double, Triple | `scaler=normal2x`, `normal3x` | `scaler=scan2x`, `scan3x`; `tv2x`, `tv3x` | `output=openglnb`, `windowresolution=640x480` or `960x720`, the plain scaler |
| Quadruple | `output=opengl`, `windowresolution=1280x960`, `scaler=normal2x` | the same with `scan2x` or `tv2x` | the same with `output=openglnb` |
| Full screen | nothing (GOG's own) | `scaler=scan3x`, `tv3x` | `output=openglnb` |

- 0.74 has scan and tv scalers at 2x and 3x only (`render.cpp`: any other size
  falls to the normal one), so Quadruple doubles the 2x one in OpenGL.
- The scan and tv scalers have no 8-bit output (`GFX_RGBONLY`); DirectDraw,
  OpenGL and a plain surface all take them at the desktop's depth.
- `openglnb` is `opengl` with the texture's filter `GL_NEAREST`
  (`sdl.opengl.bilinear` false). With a `windowresolution` DOSBox opens the
  window at that size (`GFX_SetupSurfaceScaled`), and OpenGL does the aspect
  correction that a plain surface gets from the scaler's line table. The
  plain scaler is kept so that where OpenGL fails (`goto dosurface`) the
  window still opens at its size, with the plain picture.
- A stored `picture` the window hasn't (any at Single) or that isn't one of
  the four is the plain one: the playtest kit's 320x240 window stays `scaler=none` whatever is stored.
- The window's size is the same for every picture, so the mouse's
  `sensitivity` (100 over the scale: [the pointer in scenes, and where it
  starts](#the-pointer-in-scenes-and-where-it-starts)) is too.

Seen on Linux's DOSBox 0.74-3, which has no DirectDraw and takes its plain
surface for GOG's `output=ddraw` (Verified: [log](../playtest/logs/2026-11-17-picture-music.md)):

- Every window opens at its size with every picture (640x480, 960x720,
  1280x960; 320x240 at Single whatever is asked), and OpenGL takes both
  outputs.
- Scanlines at Triple: each game row is two lit lines and a black one, and
  the aspect correction repeats the black line under three rows in five
  (rows of 3 or 4 screen lines). At Double a lit line and one or two black.
- TV at Triple: each row's lines at full, about five eighths and about a
  third of the brightness, the last repeated where the row is 4 lines.
- Sharp at Triple is the same picture as Plain there (the surface's own line
  table is unsmoothed too); at Quadruple the rows are 4 or 5 lines of one
  colour where Plain blends them; in full screen it fills the screen's
  height at 4:3 with rows of 5 or 6 lines (1080 high).
- Scanlines at Quadruple: OpenGL smooths the doubled picture, the dark lines
  4.8 screen lines apart, some a full black line and some two half-dark ones.
- Full screen with the plain surface isn't stretched at all on Linux (the
  picture sits unscaled on a black screen: only the OpenGL outputs scale
  there), so Scanlines and TV in full screen, which keep GOG's DirectDraw
  output, are for Windows to show. The same goes for how DirectDraw smooths
  its stretch in a window.
- In the game at Triple (the slave pens, `playtest/picstart.sh`) the window
  was 960x720 with each of the four pictures and the pointer moved the same
  with each: 28 game pixels across for 90 of the hand's, 23 down for 90.

**The music device** (`midiout.py`). GOG's `[midi]` section is
`mpu401=intelligent`, `mididevice=default`, `midiconfig=` empty. On Windows
0.74's only MIDI handler is `win32`: with `midiconfig` empty it opens the MIDI
Mapper (`midiOutOpen(MIDI_MAPPER)`); with a number in it, that device
(`midiOutOpen(number)`), counted as `midiOutGetDevCaps` counts them. A number
with no device is not an error to it: nothing is opened, the handler reports
success, and the game has no music. So the Loader writes `[midi]`,
`midiconfig=N` for a device chosen and nothing for the default, and reads the
devices' names itself to show them: `midiout.devices` calls winmm's
`midiOutGetNumDevs` and `midiOutGetDevCapsW` through ctypes (no package
needed; `MIDIOUTCAPSW` is 84 bytes, the name 32 UTF-16 units). Where there is
no winmm the window has a field in place of the list. A Linux DOSBox reads
`midiconfig` as an ALSA sequencer port ("client:port", `midi_alsa.h`), so the
field takes that too; anything else stored (`midiout.parse`) is the default.
The game's choice of score (General MIDI, MT-32 or the PC speaker, in its
`SOUND.CFG`) is not touched.

Tests: `tests/test_launch.py` (the picture's lines for every window), `tests/test_midiout.py` (the
stored choice read, anything unknown the default; DOSBox's `[midi]` lines; Windows' device names
read through a stand-in for winmm; the Loader's list) and `tests/test_viewer_options.py` (the
window's two choices).

## Loader contrast, fonts and installed portraits

Portraits and the title's lettering are read from your installed game at
run time (GPLDATA.GFF and RESOURCE.GFF in the install folder the Loader
remembers); nothing from the game is copied into the Loader. Without the game
installed the window uses its own lettering and no portraits.

The Loader aims at Ontario's accessibility standard (the AODA's) for software people read, WCAG 2.0
level AA:

- **Contrast:** every colour used for text has at least 4.5:1 contrast with
  its background (the game's lighter stone is kept for bevels, not behind
  text). The combat log in the game draws in the game's own palette: each
  line takes the nearest of its colours that reads at 4.5:1 on the panel (5:1
  in Wake of the Ravager). On Dark Sun Recompiled the log has its colors in full in both games: the
  picture's numbers are then those of `LOGCOLOR.DAT`, which each start writes on drive D:, and the program
  says at `combatlog.COLORS_AT` that it has read it.
- **Colour is never the only signal:** log lines say `HIT`, `miss`, `saves`
  and so on in words, and changed bytes in the record view are underlined as
  well as highlighted.

- **The game's font** is used only for the window's title and, where they fit, the names and short
  readings on the character cards: it's a 9-pixel bitmap font, fine enlarged as a heading but harder
  to read than ordinary text, so everything else is in the system's fonts. The combat log in the
  game uses a small font of the Loader's (8 pixels a line; its header, buttons and filters in the game's); the
  same lines are in the Dice log tab at any text size.
