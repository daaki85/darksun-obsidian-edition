# Documentation review (2026-12-25): the last look before 2.22.0 and 0.3.0

One reader read the documentation of both projects, held its facts against the code and the games' own files, and opened every picture on
the player's pages. Line numbers are those of the release branches before the fixes: `7d4440c4f` for the mod, `c8944e6` for Dark Sun
Recompiled. The fixes are on the branch `claude/docs-review-2026-12-25` of each repository.

**In short**: no fault was found in the code. About 125 were found in the docs, most of them small, and all are mended but the few
under [Left open](#left-open). Three kinds mattered:

- pages that promise no spoilers told both new stories to their end;
- numbers had stayed behind when the arena's fight, the Isles' random foes and the saved numbers changed;
- how far Dark Sun Recompiled has been played was told as it stood a month ago.

**Is anything missing?** Nothing known now. What was missing is in [part 9](#9-missing).

**Are items where they belong?** Yes on the player's pages. For developers one section has outgrown its page: "Testing a map of ours" is a
quarter of [PLAYTESTING](../playtest/PLAYTESTING.md) ([suggestions](#suggestions)).

## The faults that mattered, gravest first

| Where | It said | It is |
| --- | --- | --- |
| PLAYING-WITH-THE-MOD.md:594 | travel by the world map starts outside cities, caves and houses, and goes by roads already walked | Tyr's streets will do, any road between two places visited counts, and six places of Shattered Lands' map take no trip (`travel.py`, `GOALS`) |
| PEOPLE.md:611 | the two braxat have AC 0 | AC −2, and −5 for the one with the shield (`islesrules.py:119`) |
| GAME-BUGS.md:243 | the messengers' letters don't go to the sequel | they do, and can be read there (`ravitems.PAPERS`) |
| obsidian-edition/README.md:409 | when updating, move the old Dark Sun Recompiled into the new folder | the old one can't play 2.22.0: unzip 0.3.0 there and bring `dsun.ini` over, without its `mod=` line |
| AREA-EDITOR.md:1072 | room for 1,120 flags in a map of your own | 14 numbers are left, 224 flags: the Isles and Draj are always installed and use the rest |
| PEOPLE.md:11 | all but five of the mod's people and scenes have a switch | only four have one |
| README.md:68 (the front page) | 2.21.7 "let the Trustee's key be picked" | it mended that he kept a key already picked |
| PATCH-NOTES.md:243 | the Loader's Dialogue tab | the Journal tab took it in |
| PATCH-NOTES.md:233, RAVAGER.md:422 | what the sequel lacks is on a list | the list says that nothing is waiting |
| DEVELOPMENT-INTERNALS.md:1427 | saved numbers 147-189, 194, 195 and 197 are free | the Isles' and Draj's maps use 42 of the 46. A change in the making took 194 and 195 on 25 December, and Draj's maps were left out of the game without a word |
| DEVELOPMENT-INTERNALS.md:1431 | Wake's 188-195 are the area editor's | they hold the deeds a party brings from Shattered Lands (`carried.WORDS`) |
| DEVELOPMENT-CONTENT.md:1392, 1790, 2033 | three script sizes, one with 41 bytes left | 10,974, 11,355 and 11,364 bytes, the last with 12 left |
| areas/sl/README.md:280 | the Isles' random foes stand on fixed squares | since #1599 each pack comes at one of six to eight places |
| areas/sl/DRAJ.md:11, 317, 409 | the braxat's fights, the free bits, what the villa needs | those fights were with 10 hit dice, not today's 14; 194 has bits 14 and 15 left; `fear-maze.json` is needed too |
| Recompiled README.md:76, PLAYING.md:9, STATUS.md:26, START-HERE.txt:3; the mod's obsidian-edition/README.md:19 and RECOMPILED.md:25 | nothing past the opening areas has been played on it | parts have, on 24 and 25 December: maps, talks and fights of the Isles and Draj, travel, a shop, some thirty spells |
| HOW-THE-GAME-WORKS.md:193 | Esc with nothing open asks EXIT GAME? in the sequel, as if it asked something else in the first game | both ask EXIT: SAVE GAME?, and EXIT GAME? only in a fight, where they can't save (read in both programs) |
| Recompiled CHANGELOG.md:374 | the helpers of 2.22.0 are 675060cf and 3bda9151 | e3e96303 and 184a9cd1 |

## 1. Redundancy

- A thief's read languages was told in full on three pages. The rule is in PLAYER-GUIDE now, the places in FEATURES (marked as spoilers)
  and the sequel's two in RAVAGER.
- areas/sl/DRAJ.md told walking out of the arena twice (lines 131 and 161), with the same quote. One section now.
- The two new stories were told act by act on five pages. Each page keeps its own part ([part 6](#6-patch-notes)).

## 2. Irrelevancy

- DEVELOPMENT-INTERNALS.md:538 kept nine days of byte counts in one paragraph of some 2,000 characters. It is a table now, one row a change.
- Recompiled's README listed what 0.2.0 to 0.2.7 had brought. It says what 0.3.0 brings, and links to the notes of the rest.

## 3. Bloat

Nothing was cut for length alone. The longest pages are the developers': PLAYTESTING (179 KB), DEVELOPMENT-CONTENT (174), -SCREENS (164),
-AREAS (152) and -RULES (136). The player's longest are CHARACTERS (86), GAME-BUGS (76) and PLAYING-WITH-THE-MOD (74), each with a list of contents.

## 4. Inconsistency

- American spelling in about 75 lines of 14 developer and play-testing pages, and in a few of the player's. British now.
- Hyphens for minus signs in three tables, and curly quotes on five pages.
- DEVELOPMENT-GRAPHICS.md:469 had planar figures cast no shadow; the same page said above that they do, since 28 November.
- One caption counted three characters named Aric (the picture shows two), and one named the wrong goods in Celgor's shop.

## 5. Clarity and reorganisation

- FEATURES' opening gave the page's order in one long paragraph. It is a list now, and "always on" names all that is.
- Sections missing from their page's own list of contents: three in PLAYER-GUIDE, two in CHARACTERS, one in PEOPLE, three in
  DEVELOPMENT-SCREENS, one in DEVELOPMENT-RULES. DEVELOPMENT-AREAS had three in the wrong place.
- Recompiled's WIDE-SCREENS kept the Journal, the world map and the keys under "Merchants' Calendar". The section is "The Loader's pages" now.
- PLAYING-WITH-THE-MOD.md:66 left it open at which end of the Journal's list the newest talk stands: at the end, where the list opens.

## 6. Patch notes

- **Spoilers.** The front page, PATCH-NOTES (lines 154 to 161), FEATURES and PLAYING-WITH-THE-MOD told who is behind the trouble on the
  Isles, who is back in Draj and whom the party fights last. They now say where each journey starts, what to bring and that a hard fight can
  be left alone. The rest is behind links marked "spoilers". PEOPLE, ITEMS, CREATURES and GAME-BUGS stay as they were: they say at their top that they spoil.
- PATCH-NOTES lacked three fixes of the sequel (#1630), and two blank lines cut lists in half.
- The two releases' notes were written anew the same evening. The new text was checked against the code: six remarks, all taken in.
- release-notes/README.md stopped at 2.21.1. Seven releases are added.
- CHANGELOG: everything since 24 December read. No fault but the dates under [Left open](#left-open).
- `patch-notes.html` and the manual are made again and match their pages.

## 7. The Loader

LOADER, DICE-LOG, ENGINES and README were read whole against the code. DICE-LOG lacked two lines the log can write: the Cloak of
Displacement's miss, and a creature that Prismatic Spray can't blind. README.md:137 asked for Tk for the calendar alone; over DOSBox
all of the mod's pages need it. LOADER's count of quests had moved (72, now 75): it says "more than 70".

## 8. The other documentation

Read in full: every page of the player's manual, all ten DEVELOPMENT pages, areas/sl (both pages), the root's README, AGENTS, CLAUDE and
PATCH-NOTES, every page of `playtest/` but its logs, the writing guide, the 25 pages of the class outfits, the pages of the Isles' art, the
prototypes' page, and of Recompiled the README, CHANGELOG's 0.3.0 and every page of `docs/` and `tools/`. The few that were not are under
[Not read whole](#not-read-whole).

The play-testing pages had drifted most. About eight places still clicked on the game's own small menu, which the new game menu took over
on 25 December: its buttons and windows were tried in both games ([the log](../playtest/logs/2026-12-25-docs-review-pictures.md)), and the
pages give today's places. Six smaller ones:

- F5 was said to do nothing but the sounds in the sequel. It is the quick save there too, on the bare map with the Loader attached.
- ROUTE sent the tester to a save whose defiler has been off the map since 20 December.
- The Options tab's sections went by the names of early December.
- Two of the scripts' long numbers were called free. They are the Loader's.
- The sequel's shop was said to be held open by a wait that went on 6 December.
- Five rows of TOOLS, the page a script writes, had been typed by hand. It is written again.

The stronger jaguars and soldier kanks (#1651) came in while this was written. Their pages were held against the code and the two books'
pages: the numbers are right in every place, and one fact was put right there, when the book's kank poison takes hold.

## 9. Missing

Written now:

- **For players**: travel in the sequel's table of features; the mod's own pages in RECOMPILED and Recompiled's PLAYING; two common
  questions (must I walk everywhere, where is the menu); the crowd's 500 ceramic; a map of your own on the world map.
- **In ITEMS**: the icons of Grey's Scale's chest and helm, the Court Guards among the carriers, the braxat's Spiked Club.
- **Credits**: Claude's maps, figures and icons, and ElWardoLoco's many finds, on the front page.
- **For developers**: `fasttalk.py` and `camp.py` in the module map; six keys in the list of what a layout can hold; the arena's song; `travel.INSIDE`; `travel_time` among the switchable rules.
- **For testers of Recompiled**: a step for the game menu and its pages in TEST-SESSION.

## 10. Screenshots

All 136 pictures of the player's pages and Recompiled's 20 were opened against their captions; the 819 icons and creature pictures are
drawn by scripts, which were run again and gave the same pictures. Five were old and are taken again
([the log](../playtest/logs/2026-12-25-docs-review-pictures.md)): Degula's Tear in Cedrilte's well (words from before a rewrite), the weapon
window (three old icons) and three of the area editor's pages (an old count of free numbers).

## 11. Tables

Every XP, level and THAC0 table of CHARACTERS and the kits' slots were compared with the code by script, and are right. So are the
thief-talk tables, the encounter chances, the travel hours, 19 and 30 figures for the area editor, and the item tables' carriers but for the two above.

## 12. Features

Each entry of FEATURES was held against the code's switches and RAVAGER's table. One was missing there: travel by the world map.

## Checked by script or test

- 13,348 links in the Markdown pages and 4,247 in the manual. Five are broken, all of them examples quoted in old reports.
- Some 600 tests that hold a page against the code or the games' files, all passing.
- Both helpers, assembled again: byte for byte the ones that ship, with 85 header offsets and every constant the developer pages give a value for.
- 621 patches, the saved numbers of all 20 added maps, and the script sizes DEVELOPMENT-CONTENT gives.
- The scripts' ability checks: 17 in the Loader's copy, 14 in the game's own, as DEVELOPMENT-INTERNALS says. And the talks the area editor's
  check remarks on: 15 of 116 today, where DEVELOPMENT-AREAS still gave 17 of 106 from before eleven of them were rebuilt.

**Style**: every changed line went through the writing guide's checks for docs: short sentences (1), the point first (3), no "X says so"
(9), spelling (11), no filler (12), only what the page can back (13), read aloud (14).

## Not verified

- What the developer pages mark "no log kept": seen in a play once, not played again.
- The steps for Windows and macOS: read, not run.

## Not read whole

- Not read again: the play logs older than 23 December, the older reports and release notes, and CHANGELOG-archive, which tell of their own
  day; and TOOLS, which a script writes from the tools' own headers.
- Not opened: the 319 review pictures of `docs/class-outfits/` (its first page says that they show the outfits of November), and those of the
  older reviews under `playtest/reviews/` and `reports/`.
- Of two of Recompiled's research pages (RAVAGER-REDRAW-WRITES and SL-WIDE-REDRAW-WRITES) the prose was read, not the lists of addresses.

## Left open

- Recompiled's install pictures 1, 3, 9, 11 and 12 show Windows and wait for the finished 0.3.0.
- The dates of the release: 21 December in Recompiled's CHANGELOG.md:7 and STATUS, and in the heading "Pull request #1206" of the mod's CHANGELOG.
- A comment in `dos/dsclog2.asm` (line 26140) still has planar figures cast no shadow. The code is right.
- The developer pages name the project's owner three ways ("the user", "the owner", "Daaki").

## Suggestions

1. **Give "Testing a map of ours" a page of its own** (46 KB of PLAYTESTING), as the fights and the spells have, once 2.22.0 is out and no
   branch is adding to it.
2. **Tests that would have caught what drifted**: every module has a row in the module map; the script sizes DEVELOPMENT-CONTENT gives are
   those of the built copies; a page's list of contents names all its sections; release-notes/README lists every file beside it; a name
   in code letters on a developer page is still in the code (on 26 December two weren't).
3. **Watch two scripts**: 12 bytes are left in the arena's second script and 21 in the Trustee's (146), of the 11,376 a script may have.
4. **The Journal** headed a talk in one of the game's own areas "Area 1Fh". Done on 26 December: it takes the world map's names, and the
   temple beneath Teaquetzl is "The buried temple", as its quests call it.
5. **An autosave's name** has room for 42 letters, so one made in the Tribe's Village ends "The Tribe's Villa". Without the hour, as in the
   sequel's names, it would fit.
6. **An old copy of the mod beside Dark Sun Recompiled 0.3.0** is started instead of the 2.22.0 in its download (`mod_place` in its
   `runtime/main.c`: a folder under a zip's name goes before its own, whatever its version). The guide long had players unzip both
   into `C:\Games`, so somebody who updates there played the old mod without being told. Tried with stand-in folders on 26 December and
   reported. Done the same night: the program asks which to play, and copies the player's files to the new one first.

## A new player's eyes (26 December)

An outside reviewer read both repositories and could not tell from the front pages which download to take, or which folder goes into
which. Both now begin with the same "Start here": one download, five steps with Windows' warning where it comes up, the backup first,
and a plain sentence on the two copies of a save slot. Dark Sun Recompiled's warning that it is an alpha stands before its features. The
mod's inner README, RECOMPILED.md and the patch notes' first lines say the same. Dark Sun Recompiled's front page is a quarter shorter
than it was, and the mod's no longer.

## The pieces that came in last (26 December)

While 2.22.0 waited, its last pieces were finished one by one. The pages of each were read against its code, then joined:

- **the mod**: both games needed, the druid's Shapeshift and the druid kits, a charmed companion at a fight's end, wyverns at 24, the
  save guards, the Loader's Start here panel, LOAD and Down in the load window, the area editor's questions before it drops what you typed,
  the beasts and people that move while they stand, a druid's change into a beast as it is seen;
- **Dark Sun Recompiled**: the wide map in fights, game controllers, the checks against tampered files, the question about an older mod.

Most of it was right. Mended:

| Where | It said | It is |
| --- | --- | --- |
| PLAYER-GUIDE, ITEMS and DICE-LOG on acid | the Babau's touch can destroy armour and weapons | with the mod it poisons instead, since 9 November (found in a play). The Rampager's acid can take armour; in the sequel Crystal Brittle can take a weapon or armour |
| PLAYER-GUIDE's common questions | the mod adds nothing for a game controller | Dark Sun Recompiled 0.3.0 plays both games with one; DOSBox doesn't |
| PATCH-NOTES and RAVAGER | nothing on the wyverns' new speed | 24, in Shattered Lands only |
| GAME-BUGS and PATCH-NOTES | nothing on **Down** in the load window with the first slot empty | the games' own fault: it stopped on the empty slot, and LOAD then began a broken game |
| LOADER's picture of the Options tab | Wake of the Ravager could be left out | the mod needs both games |
| DEVELOPMENT-MODULES | nothing on `idle.py` | a row for it |
| DEVELOPMENT-KITS and DEVELOPMENT-GRAPHICS on Shapeshift | `_faces` and `Shape._facing` | `Shape._stance`: both had become one routine |
| DEVELOPMENT-GRAPHICS on the moving figures | in a save opened in DOSBox some of them stand undrawn until they move | mended in the Loader before the release: they stand still there, and drawn |
| Shapeshift in PLAYER-GUIDE | Erdlu Claw and its like help every beast; a point on the sequel without Shattered Lands | they are better than a jaguar's claws alone; the mod starts with both games or not at all |
| Recompiled's PLAYING.md | nothing on a controller in the Journal and the world map | the D-pad, A and B do there what the keys do |
