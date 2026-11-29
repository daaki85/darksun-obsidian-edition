# Docs review, round seven (2026-11-29)

A full review of the documentation of both repositories, following `.claude/skills/documentation-review`, by one
reviewer who read the player pages in full and across each other (rounds one to six were split by area, so nobody
read across areas). Branch `claude/docs-review-round-seven` in each repository: the mod's on
`origin/obsidian-edition` at d1cf2dce (pull requests #375 to #392 are in it), darksun-recompiled's on `origin/main`
at f39ffa4 (#19 to #30).

How to read it: **FIXED** is done in the branch. **PROPOSED** is the owner's call, with a recommendation. **FOR THE
RELEASE THREAD** is in a file the 2.20.0 thread owns (the changelog's Unreleased section,
`release-notes/v2.20.0.md`, the release retake list), which this round did not rewrite. Line numbers are of the tree
after the fixes, unless they say "was".

## Summary

**Wrong statements fixed** (evidence in [the ranked findings](#ranked-findings)):

- RAVAGER said nothing of the mod is missing from the sequel. DSCLOG2 lacks six things DSCLOG does after DUAL, in
  the weapon window and at EDIT; the page lists them now, and KITS and WEAPON-SPECS say each where its rule is.
- WEAPON-SPECS said the sequel's own party has no weapon specs (the Loader gives it some); the player's guide said
  hair does not grey in the sequel yet (#375 did it); the README counted 45 quests (47, and 43 in the sequel).
- ITEMS showed no material for the sequel's clubs, bows and slings (wood and leather with the mod, which decides
  which cleric may wield them); WEAPON-SPECS said the sequel's Rock does no damage (1d4).
- The contributor pages told how to make the sequel's item pictures from the wrong file, so three pictures had gone
  stale unnoticed; they counted 62 swaps and 11 redraws after #392 made them 65 and 12.
- DEVELOPMENT-INTERNALS' sizes of both helpers were behind the committed builds.
- The creatures generator wrote a stale link and drew the Tarrasque's tail half.
- Both repositories now say the first start on Dark Sun Recompiled the way the program itself does ("a few minutes,
  once").

**Structure done, not proposed** ([sizes and where each fact went](#structural-changes-sizes-and-where-each-fact-went)):
RAVAGER's "The mod in the sequel" cut to what differs (14.8 KB to 8.9 KB); the player's guide's six cuts (3.6 KB);
FEATURES' intro, stub and section order; the patch notes' sequel section grouped and each bug-fix group tagged with
its game; the changelog's releases 2.12.1 to 2.17.1 moved to the archive (279 KB to 123 KB); a section of their own
for the shine and the item pictures in DEVELOPMENT-CONTENT; GAME-BUGS with a column that says how each of the
sequel's bugs stands in Shattered Lands; contributor detail and history off the player pages.

**The bug fixes list** was checked merge by merge ([below](#the-bug-fixes-list)): five rows were missing and are
added, and no row leaves "which game" open.

**Not done, and why:** DICE-LOG's "in more detail" bullets are not folded into its tables (they carry formulae the
rows lack: a smaller cut is proposed); the Tarrasque is shown as its front half, not whole (the two halves' place
is not in the Loader's data); the human inventory gallery sheet is dated, not rendered again (no generator in the
repository).

## Open for the owner

1. **Code question, the sequel's gaps.** RAVAGER's list is written from DSCLOG2's code, not from a play: no weapon
   picks right after DUAL, no second sphere for an Elementalist taken after DUAL, the DUAL window not greying the
   classes a kit bars, the sphere menu not narrowed to water for a Healer, a pick left unmade not going to the
   kit's own weapon, EDIT not giving a kit back. The changelog (#375, #386) calls the list closed. Either the
   helper is to get them, or the owner accepts them as they are and the list says so.
2. **Code question, Darts +1 in the sequel** takes the mod's drawn darts (17 by 16), while the sequel's plain Darts,
   and Shattered Lands' Darts +1 when the sequel is found, are the sequel's own drawing (15 by 11). Was the
   sequel's own picture with the green shine meant?
3. **Code question, stale comments** in `dos/dsclog2.asm`: l.25938-25939 lists as "not here" two things DSCLOG2 has
   (the kits' weapon kinds, the starting weapon of the kind picked first), and l.17515-17517 the THAC0 shown again.
4. **Proposals**, each with its recommendation, are in the ranked findings: a keyed list for DICE-LOG's detail
   bullets (about 3 KB), the Tarrasque whole, FEATURES' "Always on" lines made alike, a check that the docs' item
   pictures match the Loader's, the gallery sheet rendered again, `ravager-portrait-resample.png` relabelled, and
   Dark Sun Recompiled's packed README's links.

## Coverage

- **Read in full:** the skill, both repositories' CLAUDE.md and the mod's AGENTS.md, rounds six, five and four's
  reports; the root README, PATCH-NOTES, `release-notes/v2.20.0.md`; `obsidian-edition/` README, FEATURES,
  PLAYER-GUIDE, KITS, WEAPON-SPECS, HOW-THE-GAME-WORKS, ITEMS, DICE-LOG, PEOPLE, GAME-BUGS, RAVAGER; the Loader's
  seven start files and its command line's help; darksun-recompiled's README, CHANGELOG, `docs/PLAYING.md`,
  `RELEASE.md`, `TEST-SESSION.md`, `START-HERE.txt`.
- **Read in part:** CREATURES (the prose; its 381 rows are the generator's, checked by its tests); DEVELOPMENT.md,
  DEVELOPMENT-INTERNALS, DEVELOPMENT-CONTENT and DEVELOPMENT-RULES (the sections changed and those beside them);
  the changelog's Unreleased section (its first 150 lines, every entry labelled Fixed, and every entry's label);
  `dsloader/viewer.py` (lines 1 to 700 of 2,385: the window's top and the Options tab) and the messages of
  `launch.py` and `__main__.py` by search; darksun-recompiled's `docs/STATUS.md`, `PLAN.md`, `DESIGN.md`.
- **By script or search only:** DEVELOPMENT-SCREENS, DEVELOPMENT-KITS and the rest of the other DEVELOPMENT pages;
  `playtest/` (PLAYTESTING, ROUTE, the RESEARCH pages, HISTORY, `saves/README.md`, the logs) but for the paragraphs
  #388 to #392 changed; `reports/` but for the ones cited here; CHANGELOG-archive; the older release notes;
  darksun-recompiled's `docs/FIGURES.md`, `docs/RAVAGER-FIGURES.md` and `tools/proto/`. The scripts: every link
  and anchor of every `.md` in both repositories and the `PAGE.md#anchor` and `page.html#anchor` references in the
  code (8,688 links); every table's shape (529 tables, 5,883 rows); every file name the pages cite; 2,599
  constants and module names the contributor pages cite, against the code.
- **Pictures:** all 68 at the top of `obsidian-edition/docs/` opened and compared with their text. `docs/items`:
  all 282 compared byte for byte with a fresh run of the generator on the Loader's copies of both games; the four
  new ones of #392, the bracers and the daggers opened. `docs/creatures`: by the generator's tests, and the
  Tarrasque opened. `docs/class-outfits`: `human-inventory.png` opened and its sixteen paintings compared with the
  Loader's layers of today.

## 1 Redundancy

- FIXED. RAVAGER.md "The mod in the sequel" (l.140-250) repeated, bullet by bullet, what each FEATURES entry's
  *In Wake of the Ravager* line, KITS, WEAPON-SPECS, DICE-LOG and GAME-BUGS say. It now opens by pointing to those
  and keeps only what differs in the sequel.
- FIXED. PLAYER-GUIDE.md: the highest levels were in three tables and the sequel's in two; the left-over XP in two
  tables and a third of sums ("room left"); the sequel's spell lists repeated Shattered Lands' for levels 1 to 5;
  a ranger's slots in the sequel twice; the ages' intro said what its bullets say; picking pockets had its rules
  once in short and once "in more detail".
- FIXED. FEATURES.md l.16-21: the intro repeated the README's defaults; it links the README's Options table. The
  one-paragraph stub "Taking the party to Wake of the Ravager" is folded into its parent section.
- FIXED. PATCH-NOTES.md: "the kits" twice in the sequel's section, two lines on the glow, four **[Fixed]** lines in
  the sequel's feature list that belong with its bugs.
- FIXED. `weapon-of-choice.png` was shown twice with the same words (KITS and WEAPON-SPECS); it stays with the kit
  (KITS.md l.184-196) and WEAPON-SPECS.md l.224 points there.
- FIXED. DICE-LOG.md l.74: one bullet's "other lines of the kind" repeated its own row's example.
- PROPOSED, not done. DICE-LOG.md's "The lines above, in more detail" bullets (76 of them under 113 rows): see
  [3 Bloat](#3-bloat).
- Checked and left: FEATURES gives a summary and links the guide's section as "Rules"; KITS and WEAPON-SPECS are
  the homes of their tables; the guide's weapon spec paragraph is a summary with a link.

## 2 Irrelevancy

- FIXED. History, dates and "the owner's choice" on player pages: KITS.md l.150, l.319, l.611, l.789;
  WEAPON-SPECS.md l.332; FEATURES.md l.475, l.1404 and the DOSBox-X test line; GAME-BUGS.md l.103;
  HOW-THE-GAME-WORKS.md l.253; DICE-LOG.md l.260 (a bug of two days of an unreleased build); RAVAGER.md's
  "Closed on 2026-11-29" paragraph and "(the owner's choice)"; two picture captions that told when the picture was
  taken (RAVAGER.md l.308, l.313).
- FIXED. Source and file names on player pages: RAVAGER.md (`dsloader/shopstock.py`, `dsloader/ravgear.py`,
  `dsloader/ravquests.py`, DS:15F6h and DS:15F2h, the save's chunk numbers, DSCLOG2 by name); ITEMS.md
  (`namedicons.py`, the generator's command, `OBJEX.GFF`'s record, `ITEMS.BIN` in the prose); WEAPON-SPECS.md's
  last line (the sheet's bytes, now DEVELOPMENT-RULES.md l.1657-1660).
- FIXED. GAME-BUGS.md: the legend's "Not yet: still to port", which no row used after #388; PATCH-NOTES.md's
  "which are still to come".
- Left, on purpose: GAME-BUGS.md l.262 names `ITEMS.BIN` in a row's title (the bug is in that file, and the row
  is the only place a player would meet the name); FEATURES' "Picking pockets" names the Trustee (FEATURES is not
  the spoiler-free page; the guide's section does not).

## 3 Bloat

| Page | Before | After | What went |
|---|---|---|---|
| RAVAGER.md | 38,779 | 33,089 | "The mod in the sequel" to what differs; the gap list's history |
| PLAYER-GUIDE.md | 141,179 | 137,560 | the six cuts of [1](#1-redundancy) |
| FEATURES.md | 125,441 | 124,931 | the intro's defaults, the stub, two repeated sequel sentences |
| CHANGELOG.md | 279,338 | 122,792 | releases 2.12.1 to 2.17.1, to the archive |

- PROPOSED. DICE-LOG.md (59,280 bytes): the fold the brief asked for is not done. Read against the tables, the 76
  bullets carry what the rows do not (formulae, the order of modifiers, what a word in the line means); what
  repeats is each bullet's first clause, which names the line it explains. Folded into the cells they would make
  cells of 600 to 900 characters. Recommendation: keep the bullets, key each by the line's first words and drop
  the clause that restates the row (about 3 KB).
- PROPOSED. PLAYER-GUIDE.md is still 137 KB. What is left is rules and tables looked up one at a time; no further
  cut was found that loses nothing. A split (the classes; fights; spells and psionics) would need a new player
  page, which is the owner's call. Recommendation: leave it.
- Grew, with reason: GAME-BUGS.md (46,855 to 49,990: a column and five rows), HOW-THE-GAME-WORKS.md (84,491 to
  85,707: the sequel's note and keys), DEVELOPMENT-CONTENT.md (137,964 to 140,839) and DEVELOPMENT.md (60,536 to
  62,742): see the structural list.

## 4 Inconsistency

- FIXED. The sequel's gaps: RAVAGER said none, KITS.md (was l.611-614) named one (EDIT), WEAPON-SPECS.md (was
  l.269-270) two more. One list now (RAVAGER.md l.385-399), linked from both.
- FIXED. Quests: README 45, RAVAGER 43 for the sequel, the code 47 and 43 (README.md l.472).
- FIXED. The sequel's item pictures: 62 and 11 in the contributor pages and the generator's header, 65 and 12 in
  the code after #392 ([the new icons](#the-new-icons-392)). The player pages' "62 of the same item and 11
  redrawn" stay right: the four more are pictures for items that had none, said beside them.
- FIXED. The first start on Dark Sun Recompiled: "a minute or so" (README, the Loader's comment), "a minute or
  two" and "a few minutes" (recompiled's pages); the program's own box says "a few minutes, once", and every page
  now does.
- FIXED. Switch wording for rules that have no switch ("with weapon specialization on", "with Thieves as in AD&D",
  "with the stealth rule", "with ages on", "without it"): PLAYER-GUIDE.md (several places), KITS.md (eleven),
  WEAPON-SPECS.md (three), DICE-LOG.md (six), HOW-THE-GAME-WORKS.md l.1003, ITEMS.md l.507, PEOPLE.md l.46,
  FEATURES.md. Checked against `game.ALWAYS_ON` and `RULE_SETTINGS`.
- FIXED. Weights: the guide's picking pockets gave the game's tenths ("weighing 10 or less … a long sword 30")
  where ITEMS and RAVAGER give pounds; now pounds (`pickpocket.MAX_WEIGHT` is 10 tenths).
- FIXED. "cluebook" and "clue book" (ITEMS.md, eight places; DEVELOPMENT.md).
- FIXED. FEATURES says its sections follow the Options tab's order, but "The engine" came after "Picture and
  music"; it is before "Game speed", as on the tab (`viewer._build_options`).
- PROPOSED. FEATURES.md's "**Always on** (no switch)" line: 35 entries have it, and four entries that are always
  on have none (Two weapons says it inside a sentence; Fire, cold and electricity; Staff sling stinkpots; Buying
  back magical items). Recommendation: the same line on every always-on entry.
- PROPOSED. FEATURES.md: "The Effects screen" and "What a scroll says" give the sequel's facts in their body and
  again in the *In Wake of the Ravager* line. Recommendation: move them to the line, as the other entries have it.

## 5 Clarity and reorganisation

Done, each listed with sizes under [structural changes](#structural-changes-sizes-and-where-each-fact-went):

- RAVAGER's "The mod in the sequel" grouped as Characters, Rules, Screens keys and the mouse, The Loader's window.
- PATCH-NOTES' sequel section grouped as The party and its saves, Rules, Look, Quality of life; each Bug Fixes
  group says which game it is for; the sequel's own bugs are one group.
- GAME-BUGS: the two-row table "Not in the tables above" is gone (one row is in "Numbers and pointers on screen",
  the other was no bug of either game and is in DEVELOPMENT-CONTENT).
- KITS: the sequel's paragraph on slots sat between the slots table and the bullets that explain it; it is after
  them (l.778-784).
- PLAYER-GUIDE: Shattered Lands' sentence on a ranger's slots sat under the sequel's table; it is before it
  (l.1581).
- DEVELOPMENT-CONTENT: five bullets on the shops' shine, the sequel's item pictures and the glow sat under "The
  game's spells"; they are a section, "Magic items' shine and item pictures" (l.1467).
- DEVELOPMENT: "How each part works" has a starting point for the sequel's side (l.662-673). A page of its own
  (DEVELOPMENT-RAVAGER) was weighed and not made: the sequel's internals are written beside Shattered Lands' in
  each DEVELOPMENT page, and a new page would copy or split them. PROPOSED only if the owner wants one place.
- The changelog's archive holds 2.17.1 and older; DEVELOPMENT.md l.352-357 says how it is kept.

## 6 Patch notes

Read: PATCH-NOTES.md and `release-notes/v2.20.0.md` in full, the changelog's Unreleased section as under
Coverage; `patch-notes.html` and `manual/changes.html` are generated and were regenerated (their test passes).

- FIXED. PATCH-NOTES.md l.24: the tag legend said **[Fixed]** is a bug of the game; it is used for the sequel's
  too ("a bug of either game").
- FIXED. l.186-217: the sequel's section, 26 bullets in a row, is grouped; l.146: one line on the glow, with
  Graphics.
- FIXED. l.219-274: Bug Fixes. Each group's heading says which game (l.223, 233, 242, 252, 257, 266); the line
  "Most of the fixes above that touch the engine … which are still to come" is replaced by those tags.
- FIXED. l.269: the sequel's pictureless items (five with the crystal rod) are named.
- Checked: the version is 2.19.2 in PATCH-NOTES and the root README, as `tests/test_version.py` wants; the typo
  counts (32 and 75) are the code's (`scriptfixes.TEXT_FIXES`, `ravscripts.TEXT_FIXES` less the one line that is
  no typo); every merge #375 to #392 with a user-visible change has an Unreleased entry, but two
  ([for the release thread](#for-the-release-thread)).
- The mod's own bugs (#377, #382, #384) are in the changelog (#382 and #384 in the release notes too) and not in
  GAME-BUGS, which is right: the page is the original games' bugs.

## 7 The Loader

Read: the Options tab's code and the window's top (`viewer.py`), `launch.py`'s and `__main__.py`'s messages by
search, all seven start files (six at the top and `dsloader/find-python.bat`), `python -m dsloader -h` and each
subcommand's help against DEVELOPMENT.md l.364-376 and the README.

- FIXED. README.md l.3-7: the intro named neither the sequel nor DOSBox-X.
- FIXED. README.md l.614 and l.618: the Options table lacked two of the tab's buttons, **Take the party to Wake of
  the Ravager...** and **Wake of the Ravager's** (the sequel's named saves). `tests/test_optionstable.py` passes.
- FIXED. `dsloader/__main__.py` l.531: `launch --ravager`'s help said "with the mod's fixes ported so far".
- FIXED. `Start Obsidian Edition.bat` l.2 named only the Shattered Lands button; `Play Wake of the Ravager
  (in-game rolls).bat` l.3 left the thief skills out of what the game shows.
- FIXED. README.md l.277 and `dsloader/launch.py` l.88: the first start on Dark Sun Recompiled.
- Checked and right: every label of the Options tab against the README's table (the test); the nine sections'
  order; "all closed" for which sections are open (`settings.get("options_open", [])`); the banner's subtitle
  names both games; `RECOMPILED_ENGINE_NOTE` and README.md l.283-285 and l.302 (an engine chosen wins over a found program:
  `launch.recompiled_now`, which closes round six's code question); `PREPCACHE.JSON` (#387); all eleven
  subcommands are documented.
- Not read: `viewer.py` past line 700 (the tabs' own code and status lines) but by search.

## 8 The other documentation

- FIXED. CREATURES.md l.437 and `dsloader/doccreatures.py` l.157-160, l.302, l.320: see ranked finding 1.9.
- FIXED. DEVELOPMENT-INTERNALS.md l.273-282 and l.457-481: both helpers' sizes as built; the sequel's paragraph
  lost the figures of branches long merged.
- FIXED. DEVELOPMENT.md l.210-226: the creatures generator takes the sequel's folder too and drops the sequel's
  tables without it; the icons generator needs the Loader's copy of the sequel's objects.
- FIXED. `playtest/TOOLS.md` is `tools_index.py`'s page; `whereis.py`'s row had been written by hand, out of order.
  The tool's header now carries the row's words (`playtest/whereis.py` l.2-3) and the page is generated again.
- FIXED. `reports/ravager-item-icons/README.md` l.8-10: a dated word on #392's four more pictures.
- FIXED. `obsidian-edition/docs/class-outfits/README.md` l.29: the gallery sheet's date, and that all sixteen
  paintings changed after it.
- Checked: `reports/ravager-walkthrough-bugs-2026-11-28.md` quotes nothing of the walkthrough and links nothing;
  no page of either repository links the games or the walkthrough, or `blob/main` in the mod (the test); every
  cited file exists but 44 names, all explained (scratch scripts of research pages, the player's own files,
  generated files, Python's and third parties' own); of 2,599 constants and module names in the contributor pages
  27 are not in the code letter for letter: 22 are the helpers' labels, which the pages write in capitals, three
  are the system's or DOSBox's names, and two are code the page itself says was removed (`WP_RULES`,
  `WAR_KIT_OF`: DEVELOPMENT-RULES.md l.91-92).
- Not read through: see Coverage.

## 9 Missing

- FIXED. GAME-BUGS.md lacked five things the mod mends: Bloodletter's curse (#383; l.250), a click on a spell's
  icon on the Effects screen (l.153; it was a sentence under "Rules it got wrong"), Cilla's figure (l.162; the
  same), the four magic items with no picture (#392; l.252), and Dragonsbane's material in the transfer's row
  (l.262).
- FIXED. Both games (the owner's rule 1): HOW-THE-GAME-WORKS.md had no word on the sequel at page level (l.16-26)
  nor for the game's keys (l.194-197); the guide's cleric's sphere weapons (l.729-733) and WIS bonus slots
  (l.1643-1645) had none; KITS' three DUAL sections had none (l.903, l.913, l.938); GAME-BUGS' table of the
  sequel's bugs did not say how each stands in Shattered Lands (l.223-262).
- FIXED. ITEMS.md l.685: the Crystal Rod's row had no icon though the Loader gives it one (`docicons.RAV_ICONS`
  has its line now, and `docs/items/wotr-crystal-rod.png` is the generator's).
- FIXED. DEVELOPMENT-CONTENT.md l.1265-1266: the script buffer's change is in the sequel's copy too; l.1523-1535:
  the four pictures of #392.
- FIXED, darksun-recompiled: its changelog had no entry for six merges ([its heading](#dark-sun-recompiled)).
- FOR THE RELEASE THREAD: two merges with no changelog entry (#388, and #390's fix in the Loader).
- Looked for and found present: every Options switch has a FEATURES entry and a README row; each of FEATURES' 87
  entries has its word on the sequel (by script); every command line subcommand is documented; every picture a page shows
  exists, and no picture at the top of `docs/` is shown by no page.

## 10 Screenshots

All 68 pictures at the top of `obsidian-edition/docs/` were opened. The 23 the release thread retook (#391) match
their captions. Of the pictures the brief asked a judgement on: `show-usable.png` is right as it is (the caption
names what is ringed, and none of the party need be in it); `weapon-picker.png` and `creation-weapons.png` both
earn their place (one is the window over the creation screen with its title, the name and the picks left; the
other shows the greying for a multiclass and the pointer's naming line); `magic-glint.gif` and `dust.png` taken in
the slave pens show what their captions say.

- FIXED. `docs/ravager-small-portraits.png`: half of it was the message box before the empty frame got its emblem,
  and its caption said so; cut to the talk box (969 by 136). `docs/ravager-shop-panel.png`: the middle panel was a
  first try no longer in the Loader; now Shattered Lands' panel and the sequel's with the Loader (572 by 600).
- FIXED. `docs/items/wotr-bracers.png`, `-plus1.png`, `-plus3.png` showed the Bracers of Defense as they were
  before the mod redrew them; regenerated. `docs/creatures/ravager/tarrasque-monster.png`: the front half.
- FOR THE RELEASE THREAD (not on its retake list): `squares-in-reach.png` was last taken before both rounds of
  outfit colours; `dicelog-readable.png` shows the Tab line without the ", needs N+ (..%)" the chance option adds
  (`targeting.py` l.89-90); `semyon-escape.png` may show the party before the outfits (not certain);
  `ravager-shop-panel.png`'s sequel panel dates from 27 November, before the sequel's item pictures were swapped,
  so its icons may be dated.
- PROPOSED. `ravager-portrait-resample.png` (linked, not shown) has "(in PR #274 now)" written in the picture.
  Recommendation: move it to `reports/` with the comparison it belongs to, or cut the label.
- PROPOSED. `docs/class-outfits/human-inventory.png` and `human-inventory-fittings.png` (27 November): all sixteen
  human paintings differ now. Nothing in the repository renders the sheet. Recommendation: render it again with
  the next painting round; until then the page says its date.
- PROPOSED. The Tarrasque whole: needs the two map things' positions in its fight (a play, or the region's data).

## 11 Tables

- FIXED. ITEMS.md: the sequel's magic and plain weapon tables showed "—" for the material of the Toothed Club, the
  Beast Club, Bow/Accuracy, Sling +2 and the plain club, bow and sling (l.589, l.604, l.609, l.713, l.735, l.737);
  `ravager.RAV_MATERIALS` makes them wood and leather, and l.703 says the sequel by itself gives them none.
- FIXED. PLAYER-GUIDE.md l.1056-1074: one table for the XP left over at the cap (was three); l.319-328: the
  classes' digest for the sequel without the highest-level columns, which are in one table (l.1079); l.1309-1323:
  the chance before a swing as a table of what Tab and the pointer each count; l.1836-1848: the sequel's priest
  spells as what it has more.
- FIXED. GAME-BUGS.md l.227: a fourth column, **In Shattered Lands**, for the sequel's own bugs.
- FIXED. README.md l.614, l.618: two rows.
- Checked against the data: the sequel's spell lists by level and sphere (the guide, against the sequel's program
  and the mod's sphere patch); both games' WIS bonus slots; the sequel's highest levels; KITS' and WEAPON-SPECS'
  generated tables (their tests); CREATURES' rows (its tests); the four new rows of #392 in ITEMS; every table
  renders (the script: no row with a wrong count of cells).
- Not checked row by row: ITEMS' Shattered Lands tables (their icons are; their stats were round six's),
  PEOPLE's, DICE-LOG's examples.

## 12 Features

- FIXED. FEATURES.md: the section order (The engine), the stub, the intro, two sequel sentences said twice
  (What the party wears, Picking pockets), two links pinned to old commits (l.1370-1372), dates.
- Checked: every switch of the Options tab has its entry, in the tab's order; each entry's "Switch:" words are the
  Loader's (the test reads the README's table; FEATURES' were compared by script); the README's feature list, the
  patch notes' and FEATURES name the same features for #375 to #392 (the grey hair, the second member in its own
  outfit, the Journal's 47 and 43, faster starts, the Recompiled note, the four pictures).
- PROPOSED: the two under [4 Inconsistency](#4-inconsistency).

## Is anything missing?

For a player, after this round: no feature, switch, rule, key or fixed bug that the code and the changelog have
was found without its place in the pages. What is still missing is small and listed: two changelog entries (the
release thread's), a whole picture of the Tarrasque, a current gallery sheet. What was missing and is added: five
rows of the bug list, how each of the sequel's bugs stands in Shattered Lands, the sequel in HOW-THE-GAME-WORKS and
in six places of the guide and KITS, two buttons of the Options table, the sequel's real gaps, six merges in
darksun-recompiled's changelog. What this round did not read line by line (Coverage) may still hold gaps.

## Are items where they logically belong?

Yes, with the moves made here. Player pages no longer carry the sheet's bytes, memory addresses, module names or
the generator's commands (they are in the DEVELOPMENT pages); the sequel's differences are in RAVAGER and each
rule's own word on the sequel is with the rule; the bugs of the original games are in GAME-BUGS and the mod's own
are in the changelog; the shine and the item pictures have their own contributor section; the old releases are in
the archive. Left where a reader might not look, and proposed above: the sequel's facts in the body of two
FEATURES entries, and a comparison picture with a pull request's number in it under `docs/`.

## Ranked findings

### 1 Wrong or contradicted statements

1.1 **The sequel's gaps.** RAVAGER.md "Not in the sequel yet" said nothing is on the list (the changelog's #375
and #386 entries call it closed), KITS.md (was l.611-614) named one gap and WEAPON-SPECS.md (was l.269-270) two
others. Evidence, `obsidian-edition/dos/dsclog2.asm`: l.18457-18459 "Not here (DSCLOG's): an Elementalist's second
sphere (DK_SECOND), a new warrior's weapon kinds (LV_CHECK), the DUAL window greying the classes a kit bars";
l.25938 "a kit's own weapon as a default pick … the picks after DUAL"; `call dk_second` and `call lv_check` are
only in `dsclog.asm` (l.8163, l.8168); `kit_bans` is called once in DSCLOG2 (l.18604) and three times in DSCLOG
(l.8244, l.11174, l.11280); DSCLOG's `ed_same` and `ed_keep` (l.21378, l.21399) have no like in DSCLOG2.
FIXED: RAVAGER.md l.385-399 lists them (after DUAL; the weapon window; EDIT); KITS.md l.611, l.903, l.913, l.938
and WEAPON-SPECS.md l.269 say each where its rule is and link the list. Written from the code, not played
([unverified](#unverified)); also a code question for the owner.

1.2 **The sequel's own party's weapon specs.** WEAPON-SPECS.md (was l.324): "The sequel's own characters have no
specs, so they fight as the sequel has them." The Loader gives them some, once (`dsloader/ravlog.py`, the
`own_party` pass; RAVAGER.md "The sequel's own party"). FIXED: l.325-327 names them (Gerakis the long sword, the
gythka and the trikal; Thy'rokh the gythka; Terrannus the long sword).

1.3 **Grey hair in the sequel.** PLAYER-GUIDE.md (was l.225-226): "the grey hair on the map not yet". #375 did it
(CHANGELOG.md l.104-106; FEATURES' ages entry). FIXED: l.217.

1.4 **The quests' count.** README.md l.472 said 45. `len(quests.BY_KEY)` is 47 and `len(ravquests.QUESTS)` 43
since #386. FIXED.

1.5 **The sequel's clubs, bows and slings have a material** with the mod (`ravager.RAV_MATERIALS`: the club, the
toothed club and the bow wood, the sling leather), which is what lets an earth or water cleric wield them
(PLAYER-GUIDE.md l.729-733). ITEMS.md showed "—". FIXED: l.589, l.604, l.609, l.713, l.735, l.737, and l.703.

1.6 **The Rock.** WEAPON-SPECS.md l.311 (written by #392): "The Net and the Rock … neither does damage of a
weapon". The sequel's type records (`OBJEX.GFF`, 15 bytes a type) give the Net 0d0 and the Rock 1d4. FIXED: the
Net does no damage; a thrown Rock, 1d4, is none of the twenty-two kinds.

1.7 **Where the sequel's item pictures come from.** DEVELOPMENT-CONTENT.md said the `wotr-*.png` pictures "come
from the sequel's own `OBJEX.GFF`", and DEVELOPMENT.md gave the command with the game's folder. They are the
pictures the mod shows, so the generator must read the Loader's copy (`dos/OBJEX2.GFF`); and no test compares the
committed pictures with a fresh run. Evidence: run on the Loader's copies of both games, the generator gives all
282 committed pictures byte for byte but the sequel's three bracers, which still showed the Bracers of Defense as
they were before `namedicons` redrew them. FIXED: DEVELOPMENT-CONTENT.md l.1066-1076 and DEVELOPMENT.md l.217-219
say which folder; the three pictures are regenerated. PROPOSED: a `--loader-copy` way in `docicons` (it makes the
copy itself) and a test that compares the committed pictures when the games' files are there, so they cannot go
stale again. Recommendation: do it with the next change to an icon.

1.8 **The count of the sequel's swapped and redrawn pictures** after #392: 65 and 12 (`len(ravicons.SWAPS)`,
`ravager-item-icons.txt`). DEVELOPMENT-CONTENT.md and the header of `dsloader/ravicons.py` said 62 and 11. FIXED:
DEVELOPMENT-CONTENT.md l.1070, l.1523-1535; `ravicons.py` l.7-8; `docicons.py` l.58-61.

1.9 **The creatures page's generator.** `dsloader/doccreatures.py` l.302 wrote the sequel's intro with a link to
`RAVAGER.md#the-mod-in-the-sequel` for the redrawn figures (the page had been corrected by hand, so the next run
would have put the stale link back); l.157-160 drew the Tarrasque from picture 11001, which with today's data is
the tail half of its fight's figure (the committed picture was older than the data). The figure is two map things,
set side by side by the fight and not by the pictures' scripts. FIXED: the link; the front half (11002: the head,
the tusks and the claws), and CREATURES.md l.437's Drawn cell says it is a half. `tests/test_doccreatures.py`
passes.

1.10 **The helpers' sizes.** DEVELOPMENT-INTERNALS.md gave DSCLOG's figures 16 bytes behind the committed build and
DSCLOG2's tail 21 paragraphs behind. Evidence: both helpers assembled from source with a map file are the
committed programs byte for byte (DSCLOG.EXE 70,128 bytes: the segment 64,032, 1,504 free, `UMB_NEED` 6,477,
`UMB_KEPT` 8,099; DSCLOG2.EXE 80,720 bytes: the tail 16,512, `UMB_NEED` 5,076, `UMB_KEPT` 5,360). FIXED: l.273-282,
l.457-481; `tests/test_dsclog_room.py` and `test_dsclog2_room.py` pass.

1.11 **The first start on Dark Sun Recompiled.** README.md l.277 and a comment in `dsloader/launch.py` (l.88) said
"a minute or so"; the program's own box says "a few minutes, once" (darksun-recompiled `runtime/build.c`), and
its pages said three different things. FIXED in both repositories.

1.12 **The Loader's own words:** `dsloader/__main__.py` l.531, and two start files' comments (7 The Loader). FIXED.

1.13 **Stale legend and promise:** GAME-BUGS' "Not yet: still to port" and PATCH-NOTES' "which are still to come":
no fix is left to port since #388. FIXED (GAME-BUGS.md l.215-219).

1.14 **The human inventory gallery** (`docs/class-outfits/README.md`) showed a sheet of 27 November as what the
game shows; all sixteen paintings have changed since (#385 the last). FIXED: l.29 says so. PROPOSED: render it
again.

### 2 Missing documentation

2.1 The bug list's five rows and the column **In Shattered Lands** (9 Missing; [the bug fixes
list](#the-bug-fixes-list)). FIXED.
2.2 Both games: the sequel at page level in HOW-THE-GAME-WORKS, and in six places of the guide and KITS. FIXED.
2.3 The Options table's two buttons; the README's intro. FIXED.
2.4 A contributor's way into the sequel's side (DEVELOPMENT.md l.662-673); how the changelog's archive is kept
(l.352-357); the creatures generator's second argument (l.211, l.222-226); #392's four pictures and the script
buffer in the sequel (DEVELOPMENT-CONTENT.md). FIXED.
2.5 darksun-recompiled's changelog and status for #19, #20, #22, #26, #27 and #30. FIXED.
2.6 FOR THE RELEASE THREAD: changelog entries for #388 and #390 (below).

### 3 Duplicated facts and structure

All of [1 Redundancy](#1-redundancy) and [5 Clarity](#5-clarity-and-reorganisation), FIXED but DICE-LOG's bullets
(PROPOSED as a smaller cut). The list with sizes follows the ranked findings.

### 4 Broken links, paths, anchors, commands

4.1 FEATURES.md l.1370-1372: two links to `docs/class-outfits/README.md` were pinned to commits, one of them on no
branch any more. FIXED: `blob/obsidian-edition`.
4.2 GAME-BUGS.md: three links went to RAVAGER.md's top where a section was meant (l.72 the new spells; the
messages; the level cap). FIXED.
4.3 RAVAGER.md l.383: "its interface art" linked the wrong section of its own page. FIXED.
4.4 `doccreatures.py`'s anchor (1.9). FIXED.
4.5 CHANGELOG.md l.757 (inside the Unreleased section): the link to FEATURES' folded stub now goes to
`obsidian-edition/RAVAGER.md#taking-the-party-to-wake-of-the-ravager`. FIXED, and told to the release thread,
since the section is theirs.
4.6 The archive move: the release list's seventeen links for 2.17.1 to 2.12.1 go to `CHANGELOG-archive.md`. No
other file of either repository linked a moved anchor (searched `.md`, `.py`, `.html`, `.bat`, `.txt`).
4.7 The docicons and doccreatures commands as documented (1.7, 2.4). FIXED.
4.8 darksun-recompiled `docs/PLAYING.md` ships at the zip's root, where its relative links to DESIGN, STATUS and
the README are dead. FIXED: absolute links. PROPOSED: `tools/package_release.sh` also copies README.md to the
zip's root with links to `docs/…` that are dead there. Recommendation: rewrite those links at packing, or ship
`docs/` whole.
After the fixes: 8,688 links checked, none broken (13 reported are the tests' own placeholders).

### 5 Screenshots, tables, feature lists

See [10](#10-screenshots), [11](#11-tables) and [12](#12-features): five pictures made current (FIXED), four for
the release thread's retake list, three proposals; the items tables' materials, the guide's merged tables, the
bug list's column and the Options table's rows (FIXED).

### 6 Reader-task gaps

6.1 A contributor following the documented command for the sequel's item pictures got the wrong pictures (1.7).
FIXED.
6.2 A contributor running the creatures generator without the sequel's folder lost the page's sequel tables with
no word of it. FIXED: DEVELOPMENT.md l.222-226.
6.3 darksun-recompiled `docs/TEST-SESSION.md` l.12-23 told a tester the zip holds a built game (a `build` folder)
and offered buttons the picker no longer has. FIXED: the `builder` folder, the first start's build, the picker's
buttons as `runtime/picker.c` draws them.
6.4 The first start's length on Dark Sun Recompiled (1.11). FIXED.

### 7 Bloat, irrelevance, writing

History, dates, source names and switch wording off the player pages ([2](#2-irrelevancy),
[4](#4-inconsistency)). FIXED. DICE-LOG's bullets: PROPOSED.

## Structural changes: sizes and where each fact went

Sizes in bytes, the branch's base (d1cf2dce) to its head.

| Page | Before | After |
|---|---|---|
| CHANGELOG.md | 279,338 | 122,792 |
| CHANGELOG-archive.md | 178,212 | 335,097 |
| PATCH-NOTES.md | 49,331 | 50,061 |
| obsidian-edition/README.md | 64,640 | 65,356 |
| FEATURES.md | 125,441 | 124,931 |
| RAVAGER.md | 38,779 | 33,089 |
| PLAYER-GUIDE.md | 141,179 | 137,560 |
| KITS.md | 57,054 | 57,091 |
| WEAPON-SPECS.md | 25,748 | 25,661 |
| HOW-THE-GAME-WORKS.md | 84,491 | 85,707 |
| ITEMS.md | 87,899 | 88,040 |
| DICE-LOG.md | 59,591 | 59,280 |
| GAME-BUGS.md | 46,855 | 49,990 |
| DEVELOPMENT.md | 60,536 | 62,742 |
| DEVELOPMENT-CONTENT.md | 137,964 | 140,839 |
| DEVELOPMENT-RULES.md | 163,677 | 163,914 |
| DEVELOPMENT-INTERNALS.md | 71,791 | 71,628 |

1. **RAVAGER.md, "The mod in the sequel"** (14,817 to 8,949 bytes; heading and anchor kept, since seven FEATURES
   entries and the patch notes link it). Kept, as differences: the kits (the Spellarcher needs Shattered Lands
   found), the weapon specs (the Twohand Sword and Crystal sword; the starting weapon), fuller starting gear, the
   first spells and powers and the level cap (both word for word), hiding's daylight places, picking pockets'
   three differences, a ranger's two weapons, the weapon traits and the Double Spear's range, the weights,
   Tasarla's discount, Focus Heat and the Tome, Tab, T S and M, END MOVE and F10, scrolling, the scene pointer and
   the messages (word for word), the Look box, the Loader's tabs. Cut, with the home of each fact:
   - the combat log's panel and its clicks: FEATURES.md l.46-88 (its *In Wake of the Ravager* line is "yes");
   - what a kit does there, the Effects screen's `KIT:` line, a Ravager's shield and bow: KITS.md l.807-862 and
     l.596;
   - the weapon window after DONE, the weapon in the weapon hand: WEAPON-SPECS.md "In Wake of the Ravager",
     GAME-BUGS.md l.230;
   - the new wizard spells, Notaku's prices: RAVAGER.md "The mod's gear in the sequel" (l.368);
   - STORE and RECALL, the DAM lines, the creation screen's THAC0, the Effects screen, Tab and the ring, the
     chance to hit, thieves as in AD&D, a lock a thief failed, the squares in reach, Alt, the shops' 60% and the
     buyback, the two weapons' numbers, a spell's charge floating its count: each FEATURES entry's own *In Wake of
     the Ravager* line;
   - how the mod's items work (who wields them, their spells, the Elvenkind cloak's and boots' 95% and 90%): ITEMS.md
     (l.858-860 and the items' rows); the spell arrows: KITS.md l.516-526 (the old bullet's "shot by a member with
     no preserver class they are plain arrows" was stale: another member is refused them);
   - Shattered Lands' fixes that the sequel shares (most PSP, the walls, the thri-kreen's claws, the gladiator's
     armour, Berserk, Psionic Blast, a held member under Cannot Move): GAME-BUGS.md, each row's last column (l.55,
     l.79, l.94, l.134);
   - the Double Spear's fault told in full, and the items that weighed nothing: GAME-BUGS.md "The sequel's own
     bugs" (l.260 and the weights' row);
   - the dice log's lines there (effects starting and ending, PSP, the kills, the saving throws' modifiers, the
     creation rolls, the THAC0's parts, what T takes): DICE-LOG.md "In Wake of the Ravager" (l.339-346). One
     example line (`Controlled ends on Draxan`) is dropped; the line's kind is there;
   - "six more bytes" on each sheet: RAVAGER.md l.29 and l.138 say the sheet is longer; the bytes are
     DEVELOPMENT-RULES.md's;
   - DS:15F6h, DS:15F2h and the save's chunks 31 and 30: DEVELOPMENT-SCREENS.md l.261-262.
2. **RAVAGER.md, "Not in the sequel yet"** (1,034 to 1,027 bytes): the history of what was closed is out (it is the
   changelog's); the list is the code's (1.1).
3. **PLAYER-GUIDE.md** (141,179 to 137,560):
   - "XP stops at the cap" (3,201 to 1,696): three tables to one (l.1056-1074). Each figure of the two left-over
     tables is in it; the "room left" table (every cell was 749,999 less the XP table's entry) is the rule in a
     sentence, with the two fighter examples;
   - "The chance shown before the swing" (3,809 to 3,653): a table of what Tab and the pointer each count
     (l.1309-1323) and two short lists; no fact dropped;
   - picking pockets: "in more detail" folded into the bullets (l.1513-1546), weights in pounds;
   - "Ages" (3,227 to 2,802): the intro no longer says what the bullets say;
   - the highest levels in the sequel: out of the classes' digest (l.319-328), in the one table (l.1079);
   - the sequel's spell lists (l.1823-1848): the preservers' levels 1 to 5 as what differs from Shattered Lands',
     a table for 6 to 9; the priests' as what the sequel has more; the spheres' table whole. Checked by a script
     against both games' lists before and after.
4. **FEATURES.md** (125,441 to 124,931): the intro's defaults are the README's Options table's (l.16-21 link it);
   the stub "Taking the party to Wake of the Ravager" is one sentence of its parent section (l.1149-1151), and
   RAVAGER.md's section of that name is the home; "The engine" moved whole before "Game speed" (l.975), no word
   changed but a date.
5. **PATCH-NOTES.md** (49,331 to 50,061): the sequel's bullets under four group names; four **[Fixed]** bullets
   (weights, weapons keeping their material, score items, the speech) moved from the sequel's features to the
   sequel's bugs (l.271-274); the glow's line to Graphics (l.146); the tags on the Bug Fixes groups.
6. **GAME-BUGS.md** (46,855 to 49,990): the column; five rows; the two-row table "Not in the tables above" gone
   (the click on a spell's icon is l.153; the script buffer, no bug of either game, is DEVELOPMENT-CONTENT.md
   l.1265-1266 with the sequel's figure).
7. **CHANGELOG.md to CHANGELOG-archive.md**: pull requests #94 to #74 (the releases 2.17.1 to 2.12.1; 156 KB) moved
   whole to the archive's top, headings and anchors as they were. CHANGELOG.md keeps the Unreleased section and
   2.18.0 to 2.19.2. The headers of both files and the release list's links follow.
8. **KITS.md and WEAPON-SPECS.md**: the sheet's bytes for the four more weapon specs went to DEVELOPMENT-RULES.md
   l.1657-1660; `weapon-of-choice.png` is shown once (KITS).
9. **DEVELOPMENT-CONTENT.md** (137,964 to 140,839): the five bullets (83 lines) moved from "The game's spells"
   (was l.281) to "Magic items' shine and item pictures" (l.1467), with an introduction that names their modules,
   and #392's bullet added. DEVELOPMENT.md's module map links the section (l.514, l.586).
10. **ITEMS.md**: the generator's command is DEVELOPMENT.md's (l.210); nothing else moved.

No page file was renamed or deleted, and no heading that anything links was renamed. The one heading removed is
FEATURES' stub; its one inbound link is fixed (4.5).

## The bug fixes list

GAME-BUGS.md is the list; PATCH-NOTES.md "Bug Fixes" (l.219-274) is its summary; the manual's pages are generated
from both. A bug of the original games belongs there; a bug of the mod itself belongs in the changelog and the
release notes; a bug of Dark Sun Recompiled in that repository's CHANGELOG and STATUS. Every row now names its
game: Shattered Lands' tables in their last column, **In Wake of the Ravager**; the sequel's own bugs (l.221-262)
in theirs, **In Shattered Lands**.

- **#380**, script bugs round two. Both games: in the sequel, two crafts' clocks, the Sorrows' bags and chests and
  19 more typos; in Shattered Lands, 7 more typos. Recorded: GAME-BUGS.md l.247-249, l.242 (75 typos), l.195 (32);
  PATCH-NOTES.md l.263, l.269; CHANGELOG.md l.97; release notes l.23, l.38. Changed: the rows' cells for Shattered
  Lands ("The sequel's alone"; the typos link each other).
- **#382**, EDIT on the creation screen quit the game. Both games; a bug of the mod (the kits' panel), so not in
  GAME-BUGS. Recorded: CHANGELOG.md l.150; release notes l.35. Changed: nothing.
- **#383**, Bloodletter's curse. The sequel. Recorded: GAME-BUGS.md l.250 (new row); ITEMS.md l.593; PATCH-NOTES.md
  l.269; CHANGELOG.md l.95; release notes l.19. Changed: the row added. The changelog labels it "Changed", not
  "Fixed"; it is on the list because the game's record lacks the curse its own clue book gives the sword.
- **#384**, the prime requisite's XP bonus lost at an area change. Both games; a bug of the Loader
  (`dsloader/tracker.py`). Recorded: CHANGELOG.md l.78; release notes l.36. The game's bug it serves is GAME-BUGS.md
  l.119, unchanged. Changed: nothing.
- **#385**, the human Preservers' inventory paintings. Both games; the mod's own art. Recorded: CHANGELOG.md l.167.
  Changed: the gallery page says its sheet is older (`docs/class-outfits/README.md` l.29).
- **#386**, the Journal's last unknown awards. Both games; a feature. Recorded: CHANGELOG.md l.85; release notes
  l.55; RAVAGER.md l.240. Changed: README.md l.472 (47 quests; 43 in the sequel).
- **#388**, the sequel's last eight engine fixes checked in play. The sequel. Recorded: GAME-BUGS.md, those rows'
  last cells (six say "played" now, two were reworded). No changelog entry (FOR THE RELEASE THREAD). Changed: the legend's unused "Not yet" and the
  patch notes' "still to come" are out.
- **#389**, Kurzak at the slave pens' main door. Shattered Lands alone. Recorded: GAME-BUGS.md l.180; PATCH-NOTES.md
  l.259; CHANGELOG.md l.83; release notes l.37. Changed: nothing.
- **#390**, the sewers played on Dark Sun Recompiled, and the Loader's fix that the Dialogue tab keeps every reply
  there. Both games; a bug of the mod, so not in GAME-BUGS. Recorded: darksun-recompiled `docs/STATUS.md`
  l.481-503 (this round). No changelog entry and no release-notes line in the mod (FOR THE RELEASE THREAD).
- **#391**, the release prepared: no fix.
- **#392**, four magic items with no picture. The sequel; a bug of the game's data. Recorded: GAME-BUGS.md l.252
  (new row); PATCH-NOTES.md l.269; ITEMS.md l.547-549; RAVAGER.md l.283-284; CHANGELOG.md l.69; release notes l.25.
- **darksun-recompiled #27**, the hang on PLEASE WAIT going down into the sewers. Shattered Lands, on that
  program; its own bug. Recorded: its CHANGELOG.md l.130-135 and `docs/STATUS.md` l.481-503 (both this round).
- **darksun-recompiled #30**, the palette's 6-bit values to 8 bits as DOSBox does. Both games, on that program.
  Recorded: its CHANGELOG.md l.136-138 and `docs/STATUS.md` l.86-90 (both this round).

Beyond those merges, every entry labelled Fixed in the changelog's Unreleased section was read against the page:
each fix of a bug of the original games has its row, but the three added here (the click on a spell's icon,
Cilla's figure, Dragonsbane's material). The mod's own bugs (#363, #373, #377, the mouse wheel) are rightly not
on it.

## The new icons (#392)

Checked after the rebase onto d1cf2dce:

- **The four pictures**, opened beside their neighbours: `wotr-net-plus1.png` (30 by 28), `wotr-metal-dagger-plus1.png`
  and `-plus2.png` (20 by 20, as the stone daggers'), `wotr-darts-plus1.png` (34 by 32). Each is RGBA at twice
  the icon's size, as the folder's others, on its own row (ITEMS.md l.560, l.561, l.605, l.615), and the same
  bytes as a fresh run of the generator. Nothing points at a missing or older picture.
- **Counts**: `ravicons.SWAPS` holds 65 and the art file 12. The player pages say "62 … and 11 redrawn" of the
  pictures changed in place and name the pictureless items beside that (ITEMS.md l.545-549, PATCH-NOTES.md l.211
  and l.269, RAVAGER.md l.283-284), which is right. Wrong and FIXED: DEVELOPMENT-CONTENT.md and two module
  headers (1.8).
- **The glow's colour** against the owner's rule: the Metal Dagger +1 fire and +2 violet are the colours of the
  sequel's own stone Dagger +1 and +2, whose look they copy (`ravobjects.PICTURELESS`), not a default; Darts +1 is
  green in both games; the Net +1, which Shattered Lands has not, has violet knots. Judged to keep the rule. The
  +1 dagger's fire is the one to look at if "no fire by default" is read strictly.
- **The net**: every mention agrees (PATCH-NOTES.md l.124; WEAPON-SPECS.md l.36 and l.311; DEVELOPMENT-RULES.md;
  ITEMS.md l.615): not in Shattered Lands, in the sequel as the Net +1, no weapon spec in either. Its row matches
  the type's record (no damage, thrown) and #392's play log. Wrong and FIXED: the Rock in the same sentence (1.6).
- **Missing and added**: the row in GAME-BUGS (l.252) and the patch notes' words (l.269); the Crystal Rod's icon in
  ITEMS (l.685), since it is the fifth of the kind; RAVAGER's bullet (l.283-284); the contributor section
  (DEVELOPMENT-CONTENT.md l.1523-1535); a dated word in `reports/ravager-item-icons/README.md`.
- **Screenshots**: no top-level picture shows these four items. `ravager-shop-panel.png`'s sequel panel predates
  the swaps (10 Screenshots).
- **#385's paintings**: no page describes the old ones in words. The gallery sheet shows them as they were on 27
  November: dated in place (1.14).
- **Code question**: Darts +1 (Open for the owner, 2).

## Dark Sun Recompiled

Its own repository, one commit on `claude/docs-review-round-seven` (CHANGELOG.md 8,584 to 11,645 bytes;
`docs/STATUS.md` 38,211 to 40,604; `docs/PLAYING.md` 22,891 to 23,361; README.md, `docs/TEST-SESSION.md`,
`docs/PLAN.md` a few lines each).

- Wrong, FIXED. CHANGELOG.md said "Not yet working: the sequel's LOAD SAVED GAME window with 374's page buttons";
  #26 and the mod's #377 mended it (l.86-96).
- Missing, FIXED. No changelog entry for #19 (the helpers' moved selectors and their entry lists), #20 (a picker
  window of its own, the Obsidian Edition buttons that start through the mod's Loader, one XMS pool), #22 (entry
  lists after the mod's #368), #26, #27 (the sewers) and #30 (the palette): l.44-54, l.86-96, l.122-138.
  `docs/STATUS.md`: the picture check against DOSBox (l.86-90), "Into the sewers" (l.481-503), the sequel's message
  box, save pages and LOAD window (l.605-614).
- Inconsistent, FIXED. The first start's build: "a minute or so" (README.md l.26), "from a few seconds to a minute
  or two", "a minute or a few", "a minute or two" (`docs/PLAYING.md` l.30, l.170, l.326); all "a few minutes", the
  program's own words. Both repositories now say the release the same way: the built program is never published;
  a release carries the project's code and a compiler, and builds each game from the player's own copy at its
  first start.
- Wrong, FIXED. `docs/PLAYING.md` l.259-262 said AdLib is "always" chosen and MT-32 "not supported", above its own
  section on giving the program an MT-32's ROMs; l.351-353 and l.399-401 said a missed routine needs a newer
  release, where the next start now builds the game again with it; l.367-370 said the sequel was "seen headless
  to Tyr", where it has been played in Tyr to Fayina's key.
- Reader's task, FIXED. `docs/TEST-SESSION.md` l.12-23 (6.3); README.md l.102 and `docs/PLAYING.md` l.191, l.289
  (the picker, not a message box).
- Links, FIXED and PROPOSED (4.8).
- Checked: `docs/START-HERE.txt` goes only into the private test zip (`tools/package_windows.sh`) and matches the
  picker's code; `docs/RELEASE.md` matches `tools/package_release.sh`; README's status line against STATUS.
- Not read through: `docs/DESIGN.md`, `FIGURES.md`, `RAVAGER-FIGURES.md` (links and cited names only).

## For the release thread

Files the 2.20.0 thread owns, not edited here but for one link.

1. CHANGELOG.md, Unreleased: no entry for **#390's fix in the Loader** (the Dialogue tab keeps every reply on Dark
   Sun Recompiled, both games), and no line for it in `release-notes/v2.20.0.md`.
2. CHANGELOG.md, Unreleased: no entry for **#388** (the sequel's last eight engine fixes seen in play; a Dev entry).
3. CHANGELOG.md l.757: one link changed by this branch (4.5).
4. CHANGELOG.md's release list: 2.17.1 and older now link the archive, so adding 2.20.0's line may conflict by a
   line; DEVELOPMENT.md has a new paragraph after the release steps (l.352-357).
5. `release-notes/v2.20.0.md` l.38: "32 more typos fixed" under Shattered Lands. All 32 are new in 2.20.0; "more"
   reads only against the sequel's 75 above. Suggest "32 typos fixed".
6. `release-notes/v2.20.0.md` l.69: "All 3,674 tests": 3,678 are collected at this base (this branch adds none).
7. `release-notes/v2.20.0.md` l.25 names four pictureless items; the patch notes say five, with the crystal rod,
   which was mended earlier in the same release. Either is right.
8. The CHANGELOG's entry for #392 (l.69) does not say the three bracers pictures were regenerated nor that the
   Crystal Rod's row has its icon; this review's entry does.
9. Pictures not on the retake list (DEVELOPMENT.md): `squares-in-reach.png` (before the outfit colour rounds),
   `dicelog-readable.png` (the Tab line), `semyon-escape.png` (to look at), `ravager-shop-panel.png`'s sequel
   panel (its icons). The list's sentence should say whether `squares-in-reach.png` was judged current.

## Checked and found correct

- The version: 2.19.2 in PATCH-NOTES and the root README (`tests/test_version.py`); no page speaks of 2.20.0 as
  out.
- The repository rules: no link to either game or the walkthrough and nothing quoted from them; no `blob/main` in
  the mod; shipped pages link `blob/obsidian-edition`; `playtest/` is outside `obsidian-edition/`; the release
  leaves out the DEVELOPMENT pages, the tests and `docs/class-outfits` (`tests/test_release.py`).
- The Options tab: every label and each row's "takes effect" against the README's table
  (`tests/test_optionstable.py`), and the nine sections and their order against the code. The defaults' column
  was read, not compared row by row with `launch.SWITCH_DEFAULTS`.
- Both games' spell lists by level and sphere, the WIS bonus slots, the sequel's highest levels, the typo counts
  (32 and 75), the quest counts (47 and 43), the sequel's weapon materials and type dice: against the games'
  files and the code.
- The 23 pictures the release thread retook, `show-usable.png`, `weapon-picker.png` beside
  `creation-weapons.png`; `viewer.png`, `dialogue.png`, `options.png`, `dicelog.png` against the Loader's window.
- `docs/items`: 282 pictures the same as a fresh run (after the three regenerated).
- Round six's open items: its code question is closed by #381; the generator's two faults and its structural
  proposals are done here, but DICE-LOG's fold (a smaller cut is proposed) and a page for the sequel's internals
  (a starting point in DEVELOPMENT.md instead); DSCLOG2's segment has 2,208 bytes free, 160 past its room test's
  2 KB, as round six said (unchanged).
- The merges #375 to #392: each user-visible change is in the pages that should say it (the second member with
  the same figure, the hair, Sunstroke, the cahulaks' sparing, the chatkcha's throws; the short notices; the
  page buttons; the Recompiled note and the greyed engine choices; faster starts and `PREPCACHE.JSON`; the
  Journal's counts; Kurzak; the net and the four pictures).

## Unverified

- The sequel's gaps (1.1) in a game: read from DSCLOG2's code and its own comments, not played. The plays that
  would settle them: DUAL a kitted human into a warrior class and look for the weapon window; DUAL into a cleric
  as an Elementalist and look for the second sphere's menu; EDIT a kitted character's class away and back.
- The Tarrasque's two halves' place beside each other.
- Whether `squares-in-reach.png` and `semyon-escape.png` show dated figures, and the sequel shop panel's icons in
  a game of today (a retake would settle each).
- The four new icons in a game: only the net was played (#392's own log).
- Whether the large pixel differences of the human inventory paintings since 27 November are repaints or the move
  to fixed colours; either way the sheet is older than the game.
- DSCLOG2's "far block 768 bytes free" (DEVELOPMENT-INTERNALS), and the narrative figures of its build beyond the
  ones recomputed here.
- How long the first start's build takes on Windows ("a few minutes" is the program's own text, not measured).
- darksun-recompiled's new changelog and status entries are written from its commits and the mod's play logs, not
  replayed.
- Everything in the pages listed under Coverage as checked by script or search only.

## Tests and checks run

On the branch's head, with both games' files:

- From `obsidian-edition/`: `DSUN_SL=/tmp/playtest/inst DSUN_WOTR=/tmp/playtest/rav python3 -m pytest
  tests/test_doclinks.py tests/test_manual.py tests/test_patchnotes.py tests/test_kitpages.py
  tests/test_ravkitpages.py tests/test_version.py tests/test_doccreatures.py tests/test_docicons.py
  tests/test_manualcheck.py tests/test_optionstable.py tests/test_ravgamebugs.py tests/test_dsclog_room.py
  tests/test_dsclog2_room.py tests/test_release.py tests/test_unblock.py tests/test_ravicons.py
  tests/test_ravitems.py tests/test_ravager.py -q`: 178 passed, 1 skipped, 4,194 subtests.
- From the mod's root: `DSUN_SL=/tmp/playtest/inst DSUN_WOTR=/tmp/playtest/rav python3 -m pytest
  obsidian-edition/tests/test_start_files.py`: 3 passed.
- The generated pages written again (`python3 -m dsloader.manual`, `python3 -m dsloader.patchnotes`,
  `python3 tools_index.py`): no change left to commit.
- The reviewer's own scripts (not in the repository): links and anchors, 8,688 checked, none broken; tables, 529
  with 5,883 rows, none misshapen.
- No play in DOSBox was needed.
