# Docs review, round seven (2026-11-29)

A full review of the documentation of both repositories, following `.claude/skills/documentation-review`, by one
reviewer who read the player pages in full and across each other (rounds one to six were split by area, so nobody
read across areas). Branch `claude/docs-review-round-seven` in each repository: the mod's on
`origin/obsidian-edition` at fab30f6f (pull requests #375 to #410 are in it: #393 to #410 were merged while the
round ran, and are [caught up below](#the-merges-that-came-in-during-the-round); #411 was open at the last fetch and
is not in it), darksun-recompiled's on `origin/main` at b3d8aa9 (#19 to #31).

How to read it: **FIXED** is done in the branch. **PROPOSED** is the owner's call, with a recommendation. **LEFT FOR
THE RELEASE** is what the release still wants and this round could not do (a pull request still open, a picture that
needs a play). The 2.20.0 thread owned the changelog's Unreleased section and `release-notes/v2.20.0.md` while most
of the round ran; it finished, and both files were handed to this round at its end ([the release
notes](#the-release-notes-and-the-changelogs-missing-entries)). Line numbers are of the tree after the fixes, unless
they say "was".

## After the review: what the thread added

The reviewer's last fetch was at fab30f6f (#410). Before the branch went up, the thread that ran the review brought
it level with `origin/obsidian-edition` at 47d0cd75 (#420) and read the reviewer's changes against the code and the
data. Where this section and the report below differ, this section is the later word; the report below is left as
the reviewer wrote it, and the line numbers it cites are of the reviewer's tree (the merges and the changes here
moved some).

**Merged in.** #412, #417, #418 and #419 (the trailer's cuts; nothing a player sees), #413 (a play log), #416 (the
tests workflow on every pull request), and three that change the game or the Loader: #414 (party members kept off
people's feet, both games), #415 (Gerakis's gythka in his weapon hand, Shattered Lands' own party) and #420 (the dice
log after RECALL on the creation screen, both games). #411's one commit (the item box test's list of the Loader's
steps) is merged from its own branch, so the suite passes at this head and #411 closes with this branch's pull
request. That settles Left for the release, 1.

**Pages for them.**

- `PATCH-NOTES.md`: the own-party line says which hand Gerakis's gythka is in, and "Screens and memory" has the
  members' line. `GAME-BUGS.md` had #414's row from its own merge; DICE-LOG.md had RECALL's row from #420's.
- `release-notes/v2.20.0.md`: a bullet each for #414 and #415, the dice log's line says what RECALL gives, and the
  plays' sentence counts the thirty pull requests merged after the release's play (#385, #390, #392 to #410, #412
  to #420), where the report below says twenty.
- `CHANGELOG.md`: this review's entry (Left for the release, 9), entries for #413, #414 and #416 (merged with none),
  and #419 on the trailer's line. darksun-recompiled's changelog has the review's entry and #29's.
- The owner's online copy of the notes (Left for the release, 2) is level with the file: sixteen bullets added, the
  summary changed, and its "Known gaps" written again (the eight things the sequel lacks, where it said "nothing
  now"; the speed on Windows as measured; macOS; what was checked by tests and not played).

**The helpers' sizes** in DEVELOPMENT-INTERNALS.md are the committed builds' after #414, measured with
`tests/test_dsclog_room.build_map`:

- `dos/DSCLOG.EXE` 70,912 bytes; `kept_end` 64,816, so 720 bytes spare in the segment, 464 past the margin. Its
  upper memory once installed, `UMB_KEPT`, is 8,148 of 8,182 paragraphs: 34 spare, 2 past the 32 that
  `test_dsclog_room` keeps. The next change that adds to DSCLOG has to free upper memory first.
- `dos/DSCLOG2.EXE` 82,192 bytes; `IMAGE_END` 63,408, so 2,128 bytes free in the segment, 80 past its margin.

#415 and #420 change no helper byte.

**Dark Sun Recompiled's speed on Windows** (the later word on [the release
notes](#the-release-notes-and-the-changelogs-missing-entries)' bullet for it and on Left for the release, 7).
darksun-recompiled #29 is merged, and the thread read its workflow's logs: three runs on GitHub's machines, which
differ from run to run.

| | The first start's build | Timer polls a second on the title screen | Against the Loader's 35,000 cycles |
|---|---|---|---|
| Windows, GCC (the zip's compiler) | 2 to 3.7 minutes | 95,100 to 121,900 | 5.4 to 7 times the work |
| Windows, TinyCC (the fallback) | 8 to 13 seconds | 28,000 to 41,000 | 1.6 to 2.3 times |
| Linux, GCC | | 103,500 to 138,700 | |
| Linux, TinyCC | | 36,700 to 50,700 | |

A poll is 2,000 loop jumps, and DOSBox at 35,000 cycles runs 35 million instructions a second. The release notes
and darksun-recompiled's changelog give the ranges. The single figures the report below has (121,900 and 41,000,
"at least 7 times" and "at least twice") were the best run's. darksun-recompiled's PLAYING.md and DESIGN.md said
TinyCC's program runs "about half as fast" as GCC's; they say a third now, as measured.

**Windows** (the later word on "Wake of the Ravager is not confirmed there", which the report below and five pages
said). The owner plays both games under DOSBox-X on Windows. Shattered Lands was confirmed on 29 November
("Dosbox-x works fine with Shattered Lands"). In the sequel the wheel that walked the party (#366) and the combat
log left on screen after L (#373) were found in the owner's plays there, and the L key's fix was confirmed there
the same day. The README's known issue, FEATURES' engine section, DEVELOPMENT.md, DEVELOPMENT-SCREENS.md and the
release notes say so now; macOS alone is untried.

**The reviewer's changes, read again**, by sampling against the code and the data, not in full: GAME-BUGS.md's new
column and rows against the patches and DSCLOG2's sites; the patch notes' game tags against that table; the guide's
sequel spell lists, now given as differences, by a script over both games' lists (exact); RAVAGER's list of eight
against DSCLOG2; the contributor pages' site numbers and addresses in `dsloader/ravager.py` and `dos/dsclog2.asm`;
the pictures made new. Nothing was found wrong. One cut the owner may want back: the guide's table of the room left
for a new class by the old class's level (eleven rows by seven), replaced by the rule and two worked examples.
(Answered 2026-11-30: it stays out.)

**Tests at the final head** (both games' files in `/tmp/playtest/inst` and `/tmp/playtest/rav`):

- The whole suite, from `obsidian-edition/`, with the six variables the workflow's job sets (`DSUN_SL`, `DSUN_EXE`,
  `DSUN_GPLDATA`, `DSUN_OBJECTS`, `DSUN_RESOURCE`, `DSUN_WOTR`): `python3 -m pytest tests -q`: 3,673 passed, 36
  skipped, 876,473 subtests passed, in under five minutes; none failed. The 36 skipped are the window's tests, for
  which this Python 3.13 has no tkinter.
- The window's tests under Python 3.12 with a display from `xvfb-run` (the command is under [Tests and checks
  run](#tests-and-checks-run)): 97 tests, OK. So all 3,709 tests pytest collects pass; the count wants reading again
  at the release, as later merges add tests.
- After the merge the owner set the `INSTALL_FILES_TOKEN` secret, and the tests workflow's `game-files` job was run
  again on the pull request's head (#421, run 46307622504, its second attempt): the installers checked out, both
  games unpacked, "Ran 3427 tests in 225.776s", OK. Its first attempt, with no secret, had skipped every step and
  ended green all the same. 3,427 is the count of the repository's own command (`python -m unittest discover -s
  tests`); pytest's 3,709 counts 282 more because it also runs the tests a class inherits from another file's class
  and the imported classes that the files' own `load_tests` leave out. The release notes give 3,427 now, and
  DEVELOPMENT.md says which command counts.
- From the mod's root: `DSUN_SL=/tmp/playtest/inst DSUN_WOTR=/tmp/playtest/rav python3 -m pytest
  obsidian-edition/tests/test_start_files.py`: 3 passed (both games' patched copies made with no problem).
- The generated pages written again (`python3 -m dsloader.manual`, `python3 -m dsloader.patchnotes`, `python3
  tools_index.py`): nothing left to commit.
- No play in DOSBox was made by the thread either. #414, #415 and #420 were each played by their own threads
  (`playtest/logs/2026-11-29-party-formation-npc-feet.md`, `2026-11-29-gerakis-gythka-hand.md`,
  `2026-11-29-dicelog-recall.md`).

**The last sweep, level with #427** (branch `claude/helper-sizes-in-docs`). Four pull requests merged in the half
hour after the follow-up: #424 (the trailer's eighth cut), #425 (both helpers' header room), #426 (Shattered Lands'
helper counted against the upper memory the Loader really gets) and #427 (the fifth code audit). #425 changed both
helpers and #426 rewrote the limits' table from the build before, so DEVELOPMENT-INTERNALS.md gave DSCLOG.EXE as
70,912 bytes with 720 of its segment spare, where the committed build had 70,880 and 1,440. At #427's head
(7cbf9d70) the builds were as follows; the page has the figures from then on:

- `dos/DSCLOG.EXE` 70,880 bytes; `kept_end` 64,096, so 1,440 bytes spare in the segment, 1,184 past the margin;
  `UMB_NEED` 6,524 of 8,182 paragraphs (`UMB_PLAIN`), and `UMB_KEPT` 8,146 of 9,718 (`UMB_ROOM`, the block as
  `UMBPLUS.COM` moves it): 1,572 spare. Upper memory is no longer the limit that binds; the segment is.
- `dos/DSCLOG2.EXE` 80,768 bytes; `image_end` 61,984, so 3,552 bytes free in the segment, 1,504 past its margin.

The figures carry no date now, and two tests keep them the committed builds' (`test_dsclog_room` and
`test_dsclog2_room`, `test_the_page_gives_this_builds_room`): a helper changed without its page fails, and the
message says what to write. The Loader's new line for upper memory too small for the see-through tables (#426)
said "figures behind walls aren't seen through"; the tables are the see-through figures', so it says the hidden
and the invisible are drawn solid, and it names Dark Sun Recompiled beside another DOSBox (its image keeps upper
memory for the sequel's tables only, `tools/build_image.py`'s `UMB_WANT`: read, not played; whether Shattered
Lands' see-through figures are drawn there is the recompiled play-test's to see, and no page says they aren't).
Also brought level: DICE-LOG.md names #426's memory line, DEVELOPMENT.md says a push
with no installers' secret fails (#427), the changelog has entries for #424, #426 and #427, and the 2.20.0 notes say
"more than 3,400 tests" and "the pull requests from #392 on" where they gave a count and a list that every merge
made stale.

#422 (one pick window at a time) merged while this was up, and the new test earned its place at that merge: #422's
page gave DSCLOG.EXE as 71,120 bytes with a segment's image of 64,848 and a tail of 6,240, where its build has
71,104, 64,144 and 6,928, and the test's message named each figure, which the page now has. The pull requests open
then that change a helper (#428, #429 and #430 among them) each bring the limits level with their own build as
they merge.

**The credit to Shattered Lands Enhanced** (the later word on Open for the owner, 6). The owner asked whether the
project was credited properly. What the pages said of it was true and exact (its list of the bugs it keeps, as
leads; none of its code or text), but none of them linked the project or said whose it is, where yuan-ti and
OpenDS are linked in the same sentence and yuan-ti's author named; only
[the report on its list](enhanced-kept-bugs-2026-11-29.md) had the link. Now the root README's Research credit and
GAME-BUGS.md's opening link [Dark Sun Shattered Lands Enhanced](https://github.com/Arkana-Mechanika-Studios/dark-sun-shattered-lands-enhanced) and name its makers,
Arkana-Mechanika-Studios (the name as the project's address gives it: its own page could not be read that day),
the 2.20.0 notes link it at both mentions, as the 2.13.4 and 2.14.0 notes linked the other two, DEVELOPMENT.md's
Acknowledgements has its entry (it had none), and the patch notes' line on who found the bugs links the credits.
Left to the owner: whether to tell the project (nothing was sent). The owner then asked for a note to its makers,
drafted beside the notes for OpenDS and yuan-ti: [what we found on its list](community/2026-11-29-enhanced-kept-bugs.md).
It is a draft, and still nothing was sent. The project's page, read that evening, shows the makers' name as its
address has it and names no person.

## Summary

**Wrong statements fixed** (evidence in [the ranked findings](#ranked-findings)):

- RAVAGER said nothing of the mod is missing from the sequel. DSCLOG2 lacks eight things DSCLOG does: six after
  DUAL, in the weapon window and at EDIT; a dual-classed human's weapon specs past its new class's limits; and the
  inventory panel's numbers as they stand, where FEATURES said a plain "yes". The page lists them now, and KITS,
  WEAPON-SPECS, FEATURES and the guide say each where its rule is. The list was still short by one: the owner found
  that the gear that raises thief skills did nothing in the sequel's own rolls, panel and item boxes, and #403
  mended it while the round ran.
- WEAPON-SPECS said the sequel's own party has no weapon specs (the Loader gives it some); the player's guide said
  hair does not grey in the sequel yet (#375 did it); the README counted 45 quests (47, and 43 in the sequel).
- ITEMS showed no material for the sequel's clubs, bows and slings (wood and leather with the mod, which decides
  which cleric may wield them); WEAPON-SPECS said the sequel's Rock does no damage (1d4).
- The contributor pages told how to make the sequel's item pictures from the wrong file, so three pictures had gone
  stale unnoticed (#404 and #407 have since drawn those three anew); they counted 62 swaps and 11 redraws after #392
  made them 65 and 12.
- The contributor pages still said the sequel has no kits, weapon specs, fitted starting gear, creation dice in the
  log, Restore Youth, new spells or Healer's cosmos. It has them all; the pages now say so, and where.
- DEVELOPMENT-INTERNALS' sizes of both helpers were behind the committed builds, DSCLOG2's again after #403 and both
  again after #402; its memory map gave DSCLOG the size it had at 2.19.2.
- The creatures generator wrote a stale link and drew the Tarrasque's tail half.
- Both repositories now say the first start on Dark Sun Recompiled the way the program itself does ("a few minutes,
  once").
- GAME-BUGS' new row for the EXP line (#401) put it on the inventory screen; it is View Character's.
- #403 was merged with the marker lines of an unresolved conflict in the play logs' index
  (`playtest/logs/README.md`); they were taken out here, and #404's merge then mended the file itself.
- After #404 made the sequel's bracers Bracers of Defense, ITEMS still called the green pairs "its Bracers +1" (the
  sequel's Bracers +1 is the AC 4 pair now, water blue), and ITEMS, FEATURES and a contributor page counted four
  pairs where there were five. #407's AC 9 pair makes six tiers, and its merge left the same sentence wrong; the
  pages say "each tier" now where both games are meant.
- After #402, DEVELOPMENT-CONTENT gave the item box's small pictures as 2900-2966; they are 63, 2900-2962.
- After #410 gave the tests workflow a job that runs the tests with both games' files, DEVELOPMENT.md still said
  they never run in CI and that 43 more tests run with the game's files. Its command set three of the six variables,
  so the sequel's tests and the start-up test were skipped by anyone who followed it; two test files' docstrings
  said CI has no game files.

**Structure done, not proposed** ([sizes and where each fact
went](#structural-changes-sizes-and-where-each-fact-went)): RAVAGER's "The mod in the sequel" cut to what differs
(15.2 KB to 9.2 KB); the player's guide's six cuts (3.6 KB); FEATURES' intro, stub and section order; the patch
notes' sequel section grouped and each bug-fix group tagged with its game; the changelog's releases 2.12.1 to 2.17.1
moved to the archive (284 KB to 127 KB; 130 KB with the entries added at the round's end); a section of their own
for the shine and the item pictures in DEVELOPMENT-CONTENT; GAME-BUGS with a column that says how each of the
sequel's bugs stands in Shattered Lands; contributor detail and history off the player pages.

**The bug fixes list** was checked merge by merge ([below](#the-bug-fixes-list)): six things the mod mends were
missing and are added (five rows and a clause), and no row leaves "which game" open. Three merges that came in while
the round ran fixed bugs of the games and left the pages behind. The seven rows of #395 and the two of #401 were in
GAME-BUGS alone: the patch notes, the guide and the dice log page have them now, and #401's EXP row names the right
screen. The sequel's opening party's spell slots (#399) had no row and no patch notes line; both are added. The
sequel's thief gear (#403) is the mod's own rule reaching the sequel, no bug of either game: it has no row, and its
patch notes line reads **[New]** now. The sequel's bracers (#404) are the mod's own choice too: no row, and a
**[Changed]** line in the patch notes, which the merge had not given it. #407 widened that choice to the sequel's
plain Bracer (AC 9), and the line says so. #402 (the item box's dice kept clear of INFO, both games) mends the mod's
own longer line: it has its changelog entry and, rightly, no row.

**Missing and added:** the game's own rule that a thri-kreen's bite paralyses from 5th level, which no player page
had; a halfling's +1 with a sling or a thrown weapon; Helmine's Net +1 in RAVAGER and the patch notes; the
contributor accounts of the sequel's weapon picks, new spells, kits' gear and starting gear, and of how the sequel's
own party is fitted to the rules; the guide's word on the sequel under Hiding in shadows and the contributor account
of the sequel's thief gear (#403); the sequel's bracers (#404) in RAVAGER, FEATURES' and the guide's lines on the
sequel, the patch notes and Kalzith's goods in PEOPLE, with a row for the AC 8 pair in ITEMS' table of the sequel's
worn items, and after #407 the plain pair's AC 9 in each of them; for contributors, how the sequel's item box line
is made, that DSCLOG2's tail holds code as well as tables, and a test command that sets both games' folders
(`test_start_files`, the test to run before any change to the Loader goes in, was on no contributor page).

**The release notes, the changelog and the play on Windows**
([below](#the-release-notes-and-the-changelogs-missing-entries)): at the round's end `release-notes/v2.20.0.md` was
swept against every merge since 2.19.2. Eleven bullets are added (the sequel's thief gear, its bracers and its own
party's spell slots, Helmine's net, Kalzith's bracers and the bracers' price, the nine bugs found from Shattered
Lands Enhanced's list in two bullets, the item box and INFO, the USE screen's spell lines, the Dialogue tab on Dark
Sun Recompiled), six lines changed, and the closing part on what was checked is true today: one test of 3,705 fails
until #411 is merged, the release's play came before the last twenty pull requests, Dark Sun Recompiled was built
and timed on Windows, and Shattered Lands has been played on Windows under the DOSBox-X that comes with the mod (the
owner, 29 November). The README's known issues, FEATURES' engine section and three contributor pages still said that
play was under way, or untested; they say what the owner found. The changelog's Unreleased section has the entries
thirteen merges lacked.

**Not done, and why:** DICE-LOG's "in more detail" bullets are not folded into its tables (they carry formulae the
rows lack: a smaller cut is proposed); the Tarrasque is shown as its front half, not whole (the two halves' place is
not in the Loader's data); the human inventory gallery sheet is dated, not rendered again (no generator in the
repository); the game's free attacks are in no player page, and are left to the thread working on them
(`claude/attacks-of-opportunity`, not merged).

## Open for the owner

1. **Code question, the sequel's gaps.** RAVAGER's list is written from DSCLOG2's code, not from a play, and has
   eight items. Six are in the helper's own notes: no weapon picks right after DUAL, no second sphere for an
   Elementalist taken after DUAL, the DUAL window not greying the classes a kit bars, the sphere menu not narrowed
   to water for a Healer, a pick left unmade not going to the kit's own weapon, EDIT not giving a kit back. The
   seventh came from running both helpers' equip tests side by side: a human who has changed class is refused the
   weapons it specialized in before, which Shattered Lands lets past once the new level passes the old (ranked
   1.16). It reads as an oversight, not a choice, so it is in a commit of its own ("The sequel's gap list: a
   dual-classed human's weapon specs past its new class's limits"), to take back alone if the helper gets the rule.
   The eighth is in DSCLOG2's header and the Loader's own list of what it leaves out: the inventory panel and View
   Character show the sheet's THAC0, saves and thief skills, not the numbers as they stand (1.15). The changelog
   (#375, #386) calls the list closed. Either the helper is to get them, or the owner accepts them as they are and
   the list says so. The list had six items when this report was first written and two more turned up in a second
   sweep. It was still short: the owner found that the gear that raises thief skills did nothing in the sequel's own
   rolls, panel and item boxes, which no reading here had caught, and #403 mended it while the round ran (the eighth
   item now says the panel's thief skills count what is worn, but not what a kit or a spell changes). So it may be
   short yet. The release notes' closing part says the sequel still lacks a few small things and links the list,
   where this round was told to say that the list is empty ([the release
   notes](#the-release-notes-and-the-changelogs-missing-entries)).
2. **Code question, the rest's cures in the sequel.** DSCLOG2's `RP_FIND` (`dos/dsclog2.asm` l.9456-9477) gives a
   rest's cure to any priest with a slot of the spell's level; DSCLOG's asks `RP_KNOWS` first (`dos/dsclog.asm`
   l.15436-15467). DSCLOG2's comment says the sequel has no spheres (`dos/dsclog2.asm` l.9265-9266), which was the
   belief on 22 November; the sequel does sort priest spells (62B45h), and its Neutralize Poison, Cure Serious and
   Critical Wounds and Heal are a druid's and a Healer's (sphere byte 20h, read from the sequel's program). In that
   day's play (`playtest/logs/2026-11-22-ravager-rest.md` l.36-39) Terrannus, an earth cleric, cast Neutralize
   Poison and Cure Serious Wounds at a rest. It is on no player page as a rule; DEVELOPMENT-RULES.md l.1471-1476
   says what the helper does and that it is open.
3. **Code question, Darts +1 in the sequel** takes the mod's drawn darts (17 by 16), while the sequel's plain Darts,
   and Shattered Lands' Darts +1 when the sequel is found, are the sequel's own drawing (15 by 11). Was the sequel's
   own picture with the green shine meant? (Answered 2026-11-30: yes. Branch `claude/sequel-darts-own-picture` gives
   it the sequel's own darts, their points and flights in the green, the same in both games. Read for it: the
   sequel's own plain Darts, object 703, have no picture either and no play meets them; the drawing is that of its
   objects 790 and 791, and what a party brings from Shattered Lands shows.)
4. **Code question, stale comments.** `dos/dsclog2.asm` says "not here", "not ported" or "the sequel has none" of
   things DSCLOG2 has: l.3832 (Whirlwind and Restore Youth "once they are in the sequel"), l.9645 (the Spellarcher's
   arrows, against l.9705), l.10123 (weapon specs), l.10359 (`KF_SPEC`, against l.26619-26621), l.12377 (no one
   picks weapon specs), l.13761-13762 (poison, arrows, gear, the Effects lines), l.17774-17776 (the THAC0 shown
   again, the age, weapon specs), l.26197-26198 (the kits' weapon kinds, the starting weapon of the kind picked
   first); l.636-638 says the AC's features "aren't ported yet", where the helms' and the protection items' AC are
   in the sequel by other sites. `dsloader/ravlog.py` l.2711 (`PASS_LEFT_OUT`) says "the sequel has no class
   outfits" (the list of steps has `dress`), and `tests/test_ravrestrict.py`'s docstring that the sequel has no
   kits. The contributor pages had copied several of these (1.17). Two more came with the last merges:
   `dos/dsclog.asm` l.14386 still says of `SIZE_LINE_SITE` "a weapon's damage line drawn: its large dice", a site
   #402 no longer patches (l.16799 says so), and `dsloader/ravgear.py` l.142-143 says the bracers the sequel's
   people carry "stay leather", which #407 changed.
5. **Two small differences in the sequel that are not on the gap list.** Reflected Image has no icon of its own on
   the sequel's Effects screen (`dos/dsclog2.asm` l.28180, "Not ported"), where FEATURES.md l.820 says the new
   spells have their own icons and Effects screen entries; and the USE screen's hover shows a kit power's table
   cost, not the kit's (`playtest/logs/2026-11-26-ravager-kit-psp-hd.md` l.150). Is the list to carry differences of
   that size?
6. **A credit added.** The root README's Research credit (l.84-88) now names Shattered Lands Enhanced, as GAME-BUGS'
   nine new rows do ("found by"). The credits are the owner's own words to the public: say if it should go or read
   otherwise.
7. **A bug row added for #399.** The changelog files #399 as a fix of the USE screen's lines. This round also gave
   it a row in GAME-BUGS ("The opening party's spell slots", l.244) and a line in the patch notes (l.279), because
   the sequel's own data starts its party with spell slots spent and the Loader now fills them, as it puts
   Terrannus's sword in his weapon hand (the row above it). If the owner reads the opening data as meant, the row
   and the line go, and RAVAGER's sentence (l.107-108) stays. One thing in the code beside it:
   `defaultparty.rav_ready` fills the slots whenever it fits a member, and it fits the party of a game saved without
   the mod at its first load too, so such a game has its slots filled once in mid-game.
8. **A tag changed in the patch notes.** #403's line was "**[Fixed]** Thief gear works … *(the sequel's own rolls
   and screens counted none of them)*". The same gear in Shattered Lands is the mod's own, tagged **[New]**
   (PATCH-NOTES.md l.115), and the legend keeps **[Fixed]** for a bug of either game or a rule it got wrong (l.24).
   The line reads "**[New]** Thief gear as in Shattered Lands" now (l.205), in the sequel's Rules group. If the
   owner counts it as a fix, the tag and the clause go back.
9. **Code question, the two shops' leather Bracer (after #407).** This item asked who was meant to wear the sequel's
   plain leather bracers, which its own list gives to preservers alone and the mod's class restrictions refuse to a
   preserver with no other class. #407 answered it for the pairs the sequel's people carry: they are Bracers of
   Defense AC 9 now (`ravager.bracers_objects`). It leaves the pair the two shops sell (in sellers 152 and 154) to
   `ravgear.REPLACED`, which makes it the AC 8 pair only with the new items' switch on and Shattered Lands' folder
   set. The Loader's copy of the sequel was built three ways in a scratch folder and its item records read: with the
   defaults no item of the sequel's type 20 (its leather bracers) is left; with the new items off, or with no
   Shattered Lands folder, the two shops still sell the sequel's own leather Bracer, type 20 with no plus, the only
   one left in the game. And a game saved before keeps the bracers it holds as they were. Should `bracers_objects`
   make the shops' pair AC 9 when `ravgear` does not run? DEVELOPMENT-CONTENT.md l.1142-1145 says what the code does
   and calls it "the one case left open", not a rule; the player pages say what the defaults give, and RAVAGER.md
   l.381-382 names the switch and the folder.
10. **Two things written for #404 and #407 that the merges did not say.** The patch notes had no line for either:
    one is added in the sequel's Rules group, tagged **[Changed]**, for all three of the sequel's pairs and the
    shops' AC 8 pair (PATCH-NOTES.md l.206). And RAVAGER.md l.382-383 says what a game saved before gets: the AC 8
    pair in the two shops beside their plain one (`shopstock.SELLERS`), while the bracers it already holds stay the
    sequel's own, in the new pictures. The second half is read from the code (the sequel makes its people as a new
    game starts, by `ravgear`'s and `shopstock`'s own headers; the pictures are changed in place), not played. #407
    has no play log: its AC 9 pair was read here from the Loader's built copy (each of the eight objects: plus 1,
    price 3,000) and its picture opened, not worn in a game. If the owner wants a saved game's bracers changed too,
    that is code, and the sentence follows it.
11. **Proposals**, each with its recommendation, are in the ranked findings: a keyed list for DICE-LOG's detail
    bullets (about 3 KB), the Tarrasque whole, FEATURES' "Always on" lines made alike, a check that the docs' item
    pictures match the Loader's, the gallery sheet rendered again, `ravager-portrait-resample.png` relabelled, Dark
    Sun Recompiled's packed README's links, a test of the sequel's equip limits for dual-classed humans (1.16), and
    a check for conflict marker lines in the pages (4.9).

## Coverage

- **Read in full:** the skill, both repositories' CLAUDE.md and the mod's AGENTS.md, rounds six, five and four's
  reports; the root README, PATCH-NOTES, `release-notes/v2.20.0.md`; `obsidian-edition/` README, FEATURES,
  PLAYER-GUIDE, KITS, WEAPON-SPECS, HOW-THE-GAME-WORKS, ITEMS, DICE-LOG, PEOPLE, GAME-BUGS, RAVAGER; the Loader's
  seven start files and its command line's help; darksun-recompiled's README, CHANGELOG, `docs/PLAYING.md`,
  `RELEASE.md`, `TEST-SESSION.md`, `START-HERE.txt`; `reports/enhanced-kept-bugs-2026-11-29.md` and
  `playtest/trailer/README.md`, new with #395 and #394.
- **Read in part:** CREATURES (the prose; its 381 rows are the generator's, checked by its tests); DEVELOPMENT.md,
  DEVELOPMENT-INTERNALS, DEVELOPMENT-CONTENT, DEVELOPMENT-RULES, DEVELOPMENT-KITS and DEVELOPMENT-SCREENS (the
  sections changed and those beside them); the changelog's Unreleased section (today's entries in full, l.93-293;
  below them every entry labelled Fixed and every entry's headline, to l.930); `dsloader/viewer.py` (lines 1 to 700
  of 2,385: the window's top and the Options tab) and the messages of `launch.py` and `__main__.py` by search;
  darksun-recompiled's `docs/STATUS.md`, `PLAN.md`, `DESIGN.md`; of #393 to #410, every paragraph they changed in
  the pages and the playtest guides, and of their new play logs #399's, #401's, #402's, #403's, #404's and #405's
  alone; #404's and #407's code and tests in full; of #402's code the Loader's two lists of pictures and both
  helpers' new routines, by their comments; #410's job in the tests workflow and its script.
- **A second sweep, after the report's first writing,** for what the pages say the sequel lacks or has: every "not
  ported", "not in the sequel" and "the sequel has no" of the contributor pages and the playtest research pages,
  DSCLOG2's own "not here", "not ported" and "what differs" comments, and `ravlog.PASS_LEFT_OUT`, each held against
  the code. It found the seventh and eighth gaps, seven stale statements and one stale research line. FEATURES' 87
  lines on the sequel were held against the Loader's list of steps (`RavDiceLog.PASS`) and `ravager.RULES_PORTED`,
  and searched in DSCLOG2 only where one looked doubtful: they were not each proven in code.
- **At the round's end,** when the release notes and the changelog's Unreleased section were handed over: the notes
  line by line against the Unreleased entries and the pages; the play logs of the merges #390 to #405 for what each
  saw in a game (#407 has none); the tests workflow's run on the base's head; and both repositories searched for
  what they say of DOSBox-X on Windows (the pages, the playtest guides, the Loader's text and the start files).
- **By script or search only:** the rest of the DEVELOPMENT pages; `playtest/` (PLAYTESTING, ROUTE, the RESEARCH
  pages, HISTORY, `saves/README.md`, the logs) but for the paragraphs #388 to #410 changed; `reports/` but for the
  ones cited here; CHANGELOG-archive; the older release notes; darksun-recompiled's `docs/FIGURES.md`,
  `docs/RAVAGER-FIGURES.md` and `tools/proto/`. The scripts: every link and anchor of every `.md` in both
  repositories and the `PAGE.md#anchor` and `page.html#anchor` references in the code (8,827 links and 26
  references); every table's shape (540 tables, 5,993 rows); every file name the pages cite; 2,771 constants and
  module names the contributor pages cite, against the code.
- **Pictures:** all 68 at the top of `obsidian-edition/docs/` opened and compared with their text. `docs/items`: all
  283 compared byte for byte with a fresh run of the generator on the Loader's copies of both games, the last time
  at the final head; the four new ones of #392, the daggers, and after #404 the five pairs of Bracers of Defense and
  the sequel's three bracers opened, and after #407 all six tiers and the sequel's three again, on one sheet
  (`wotr-bracers.png` is the AC 9 pair's plain hide bands now). `docs/creatures`: by the generator's tests, and the
  Tarrasque opened. `docs/class-outfits`: `human-inventory.png` opened and its sixteen paintings compared with the
  Loader's layers of today. `view-character.png` and `inventory.png` opened again for #401's EXP line. Of #403's
  five play log pictures two were opened (the belt and cloak, the boots): they show the log's numbers. #404's one
  (the AC 8 pair's box in the sequel) shows the log's price, name and AC line; `kalzith.png` and `kalzith-body.png`
  were opened again for his new pair, which neither shows. #402's three play log pictures were not opened; the docs'
  seven pictures of an item box (`large-dice.png`, `hit-line-box.png`, `shadowseeker-box.png`, `tome.png`,
  `wand-charges.png`, `elvenkind.png`, `gear-boxes.png`) show items whose picture that merge did not make small (by
  picture number, in the Loader's copy; the last one's belt, boots and cloak by their type).

## 1 Redundancy

- FIXED. RAVAGER.md "The mod in the sequel" (l.141-249) repeated, bullet by bullet, what each FEATURES entry's *In
  Wake of the Ravager* line, KITS, WEAPON-SPECS, DICE-LOG and GAME-BUGS say. It now opens by pointing to those and
  keeps only what differs in the sequel.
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
  WEAPON-SPECS.md l.333; FEATURES.md l.475, l.1406 and the DOSBox-X test line; GAME-BUGS.md l.112;
  HOW-THE-GAME-WORKS.md l.253; DICE-LOG.md l.260 (a bug of two days of an unreleased build); RAVAGER.md's
  "Closed on 2026-11-29" paragraph and "(the owner's choice)"; two picture captions that told when the picture was
  taken (RAVAGER.md l.311, l.316).
- FIXED. Source and file names on player pages: RAVAGER.md (`dsloader/shopstock.py`, `dsloader/ravgear.py`,
  `dsloader/ravquests.py`, DS:15F6h and DS:15F2h, the save's chunk numbers, DSCLOG2 by name); ITEMS.md
  (`namedicons.py`, the generator's command, `OBJEX.GFF`'s record, `ITEMS.BIN` in the prose); WEAPON-SPECS.md's
  last line (the sheet's bytes, now DEVELOPMENT-RULES.md l.1692-1695).
- FIXED. GAME-BUGS.md: the legend's "Not yet: still to port", which no row used after #388; PATCH-NOTES.md's
  "which are still to come".
- Left, on purpose: GAME-BUGS.md l.275 names `ITEMS.BIN` in a row's title (the bug is in that file, and the row
  is the only place a player would meet the name); FEATURES' "Picking pockets" names the Trustee (FEATURES is not
  the spoiler-free page; the guide's section does not).

## 3 Bloat

| Page | Before | After | What went |
|---|---|---|---|
| RAVAGER.md | 39,153 | 35,413 | "The mod in the sequel" to what differs; the gap list's history |
| PLAYER-GUIDE.md | 141,286 | 138,411 | the six cuts of [1](#1-redundancy) |
| FEATURES.md | 125,714 | 125,719 | the intro's defaults, the stub, two repeated sequel sentences |
| CHANGELOG.md | 283,918 | 130,290 | releases 2.12.1 to 2.17.1, to the archive (2,918 came back: the missing entries) |

- PROPOSED. DICE-LOG.md (59,345 bytes): the fold the brief asked for is not done. Read against the tables, the 76
  bullets carry what the rows do not (formulae, the order of modifiers, what a word in the line means); what
  repeats is each bullet's first clause, which names the line it explains. Folded into the cells they would make
  cells of 600 to 900 characters. Recommendation: keep the bullets, key each by the line's first words and drop
  the clause that restates the row (about 3 KB).
- PROPOSED. PLAYER-GUIDE.md is still 138 KB. What is left is rules and tables looked up one at a time; no further
  cut was found that loses nothing. A split (the classes; fights; spells and psionics) would need a new player
  page, which is the owner's call. Recommendation: leave it.
- Grew, with reason: GAME-BUGS.md (50,306 to 54,142: a column, five rows, a clause and the word on where the nine of
  #395 and #401 came from), HOW-THE-GAME-WORKS.md (84,491 to 85,707: the sequel's note and keys),
  DEVELOPMENT-CONTENT.md (139,341 to 147,007), DEVELOPMENT-RULES.md (164,072 to 171,820), DEVELOPMENT-KITS.md
  (74,263 to 75,539), DEVELOPMENT.md (60,997 to 64,644) and DEVELOPMENT-INTERNALS.md (75,234 to 76,044): see the
  structural list. RAVAGER.md, the guide and FEATURES each took back a few hundred bytes after their cuts, for the
  two more gaps, the two races' notes, Helmine's net, the party's spell slots, the sequel's thief gear, its bracers
  and the play on Windows.

## 4 Inconsistency

- FIXED. The sequel's gaps: RAVAGER said none, KITS.md (was l.611-614) named one (EDIT), WEAPON-SPECS.md (was
  l.269-270) two more, and FEATURES' "THAC0, saves and thief skills" said a plain "yes" for the sequel's panel. One
  list now (RAVAGER.md l.400-423), linked from each.
- FIXED. Three pages gave Shattered Lands' rule for a dual-classed human's weapon specs as both games' (ranked
  1.16).
- FIXED. The contributor pages against the code, and against each other, on what the sequel has (1.17).
- FIXED. PATCH-NOTES' Bug Fixes against GAME-BUGS after #395: seven rows with no line, and the group headings' word
  on which game ([the merges that came in](#the-merges-that-came-in-during-the-round)).
- FIXED. The EXP line's screen. GAME-BUGS' new row (#401) said the inventory screen; FEATURES' entry, its picture
  and the Loader's own comment on the patch that adds the next level's XP to the line say View Character
  (GAME-BUGS.md l.164). FEATURES' example of the line had no space after the colon, which #401 put there
  (FEATURES.md l.1562).
- FIXED, after #403. The patch notes tagged the sequel's thief gear **[Fixed]**, "(the sequel's own rolls and
  screens counted none of them)"; the same gear in Shattered Lands is the mod's own, **[New]** (PATCH-NOTES.md
  l.115), and the legend keeps **[Fixed]** for a bug of either game (l.24). It reads **[New]** now (l.205; Open for
  the owner, 8). FEATURES' line on the sequel's panel and RAVAGER's gap list still said gear is left out of the
  panel's thief skills (FEATURES.md l.1602-1605, RAVAGER.md l.419-423). ITEMS' two cells read "+10 to climbing walls
  held (the mod's: drake claws)" and "(the mod's: other boots +10)"; reworded (ITEMS.md l.671, l.673).
- FIXED, after #404. ITEMS said the Bracers of Defense are "green for AC 8, AC 6 and AC 5 (its Bracers +1), water
  blue for AC 4 and AC 2 (its Bracers +3)", where the same merge's rows make the sequel's Bracers +1 the AC 4 pair
  (l.466; ranked 1.20). "Four tiers", "the four pairs" and "the four Bracers of Defense" stood in ITEMS.md (l.456,
  l.494), FEATURES.md (l.1777-1778) and DEVELOPMENT-CONTENT.md (l.1534) beside the new fifth. The two new rows of
  ITEMS' sequel table had "none" for the material where every other row without one has "—" (l.669, l.670); the new
  paragraph said "the Salesperson" where the table has "a Salesperson" (the sequel has several; l.422-423);
  Raenika's Life Stealer row still named her "Bracers +3" (l.577). KITS' Spellarcher was let wear "bracers", which
  in the sequel also names leather armour: "Bracers of Defense" (KITS.md l.532).
- FIXED, after #407. The merge made the sequel's plain Bracer the AC 9 pair and wrote ITEMS and a contributor
  paragraph. Its colours sentence kept the brackets 1.20 had taken out, with AC 9 among the green pairs ("green for
  AC 9, AC 8, AC 6 and AC 5 (its Bracers +1)"): ITEMS.md l.466 names all three of the sequel's pairs now. Its
  paragraph said "its magic bracers" of a list that starts with the plain pair, and "the Salesperson" again
  (l.421-424); its three rows had "none" for the material again (l.668-670). With a sixth tier the counts read "each
  tier" where both games are meant (ITEMS.md l.456, FEATURES.md l.1777-1778, DEVELOPMENT-CONTENT.md l.1534-1535; the
  five pairs of ITEMS.md l.494 are Shattered Lands'). RAVAGER, FEATURES, the guide and the patch notes, written here
  for #404, still had the plain pair as leather: each gives it AC 9 now (RAVAGER.md l.377-383, FEATURES.md l.964,
  PLAYER-GUIDE.md l.2183-2186, PATCH-NOTES.md l.206).
- FIXED, after #402. DEVELOPMENT-CONTENT.md l.996 gave the item box's small copies as pictures 2900-2966;
  `icons.BOX_TALL` holds 63 and `BOX_SMALL` is 2900, so they are 2900-2962.
- FIXED, after #410. DEVELOPMENT.md said of the tests with the games' files "they never run in CI" and "43 tests
  more run than without them" in the release's step 3, a page below the merge's own paragraph on the workflow's
  `game-files` job (l.278-283), and the folders table's row for `tests.yml` named Windows alone (l.147). Step 3
  (l.336-342) and the row say it now. `tests/test_start_files.py` l.7-8 and `tests/test_item_weights.py` l.9-10 said
  in their docstrings that CI has no game files.
- FIXED. Quests: README 45, RAVAGER 43 for the sequel, the code 47 and 43 (README.md l.472).
- FIXED. The sequel's item pictures: 62 and 11 in the contributor pages and the generator's header, 65 and 12 in
  the code after #392 ([the new icons](#the-new-icons-392)). The player pages' "62 of the same item and 11
  redrawn" stay right: the four more are pictures for items that had none, said beside them.
- FIXED. The first start on Dark Sun Recompiled: "a minute or so" (README, the Loader's comment), "a minute or
  two" and "a few minutes" (recompiled's pages); the program's own box says "a few minutes, once", and every page
  now does.
- FIXED. Switch wording for rules that have no switch ("with weapon specialization on", "with Thieves as in AD&D",
  "with the stealth rule", "with ages on", "without it"): PLAYER-GUIDE.md (several places), KITS.md (eleven),
  WEAPON-SPECS.md (three), DICE-LOG.md (six), HOW-THE-GAME-WORKS.md l.1003, ITEMS.md l.512, PEOPLE.md l.46,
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
- FIXED, at the round's end. The changelog's entry for #393 and the release notes wrote "Stalker Cloak"; the item is
  one word in the sequel's data, the Stalkercloak of ITEMS.md l.674 (CHANGELOG.md l.137, the release notes l.29).
  The changelog's entry for #404 said "the Armorer and the Salesperson" (l.95-96: "a Salesperson"). Left: "Stalker
  Cloak" in an older entry (CHANGELOG.md l.373), a contributor page (DEVELOPMENT-CONTENT.md l.1583), the icons'
  report and the code's comments, none of which a player reads.
- FIXED, at the round's end. What had been tried under DOSBox-X on Windows (ranked 1.23): six places said the game
  had started there and a fuller play was under way, or "untested". Each says what the owner found, the player pages
  in the same words (README.md l.806-809, FEATURES.md l.1033-1034, the release notes l.85) and the contributor pages
  with the date (DEVELOPMENT.md l.24-26, DEVELOPMENT-SCREENS.md l.2039-2042, DEVELOPMENT-INTERNALS.md l.699-700).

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
  (l.1586).
- DEVELOPMENT-CONTENT: five bullets on the shops' shine, the sequel's item pictures and the glow sat under "The
  game's spells"; they are a section, "Magic items' shine and item pictures" (l.1530).
- DEVELOPMENT: "How each part works" has a starting point for the sequel's side (l.677-690). A page of its own
  (DEVELOPMENT-RAVAGER) was weighed and not made: the sequel's internals are written beside Shattered Lands' in
  each DEVELOPMENT page, and a new page would copy or split them. PROPOSED only if the owner wants one place.
- The changelog's archive holds 2.17.1 and older; DEVELOPMENT.md l.364-369 says how it is kept.

## 6 Patch notes

Read: PATCH-NOTES.md and `release-notes/v2.20.0.md` in full, the changelog's Unreleased section as under
Coverage; `patch-notes.html` and `manual/changes.html` are generated and were regenerated (their test passes).

- FIXED. PATCH-NOTES.md l.24: the tag legend said **[Fixed]** is a bug of the game; it is used for the sequel's
  too ("a bug of either game").
- FIXED. l.186-220: the sequel's section, 26 bullets in a row, is grouped; l.146: one line on the glow, with
  Graphics.
- FIXED. l.222-283: Bug Fixes. Each group's heading says which game (l.226, 238, 249, 259, 265, 274); the line
  "Most of the fixes above that touch the engine … which are still to come" is replaced by those tags.
- FIXED. l.277: the sequel's pictureless items (five with the crystal rod) are named.
- FIXED, the catch-up of #393 and #395, which were merged with no patch notes line: l.235, l.246-247 and l.263 name
  the seven fixes found from Shattered Lands Enhanced's list; the headings at l.226, l.238 and l.259 say which of
  them the sequel never had; l.224 credits the list; l.207 is Helmine's Net +1. #399 the same: l.279, the sequel's
  own party starting with every spell slot. #401 the same: l.236, a spell's area over creatures' squares, and l.263,
  View Character's EXP line. #403 came with its line, set at the end of the sequel's section where the four
  **[Fixed]** bullets had stood: it is in the Rules group, tagged **[New]** (l.205; [4
  Inconsistency](#4-inconsistency)). #404 came with none: l.206, **[Changed]**, the sequel's bracers as Bracers of
  Defense (Open for the owner, 10). #407 changed what that line must say and came with none either: l.206 gives the
  plain pair's AC 9 now. #402 has no line and wants none: it mends the mod's own longer dice line, and the patch
  notes' Bug Fixes are the games' own bugs (FEATURES and the guide have the clause on what the box shows).
- FIXED, at the round's end. `release-notes/v2.20.0.md`: eleven bullets added, six lines changed and its closing
  part rewritten ([its section](#the-release-notes-and-the-changelogs-missing-entries)).
- Checked: the version is 2.19.2 in PATCH-NOTES and the root README, as `tests/test_version.py` wants; the typo
  counts (32 and 75) are the code's (`scriptfixes.TEXT_FIXES`, `ravscripts.TEXT_FIXES` less the one line that is no
  typo); every merge #375 to #410 with a user-visible change has an Unreleased entry, six of them since the round's
  end ([the release notes](#the-release-notes-and-the-changelogs-missing-entries)).
- The mod's own bugs (#377, #382, #384, #398, #402 and the half of #399 that is the USE screen's lines) are in the
  changelog (#382, #384, #402 and #399's half in the release notes too) and not in GAME-BUGS, which is right: the
  page is the original games' bugs.

## 7 The Loader

Read: the Options tab's code and the window's top (`viewer.py`), `launch.py`'s and `__main__.py`'s messages by
search, all seven start files (six at the top and `dsloader/find-python.bat`), `python -m dsloader -h` and each
subcommand's help against DEVELOPMENT.md l.376-388 and the README.

- FIXED. README.md l.3-7: the intro named neither the sequel nor DOSBox-X.
- FIXED. README.md l.614 and l.618: the Options table lacked two of the tab's buttons, **Take the party to Wake of
  the Ravager...** and **Wake of the Ravager's** (the sequel's named saves). `tests/test_optionstable.py` passes.
- FIXED. `dsloader/__main__.py` l.531: `launch --ravager`'s help said "with the mod's fixes ported so far".
- FIXED. `Start Obsidian Edition.bat` l.2 named only the Shattered Lands button; `Play Wake of the Ravager
  (in-game rolls).bat` l.3 left the thief skills out of what the game shows.
- FIXED. README.md l.277 and `dsloader/launch.py` l.88: the first start on Dark Sun Recompiled.
- Checked and right: every label of the Options tab against the README's table (the test); the nine sections' order;
  "all closed" for which sections are open (`settings.get("options_open", [])`); the banner's subtitle names both
  games; `RECOMPILED_ENGINE_NOTE` and README.md l.283-285 and l.302 (an engine chosen wins over a found program:
  `launch.recompiled_now`, which closes round six's code question); `PREPCACHE.JSON` (#387); all eleven subcommands
  are documented.
- Not read: `viewer.py` past line 700 (the tabs' own code and status lines) but by search.

## 8 The other documentation

- FIXED. CREATURES.md l.437 and `dsloader/doccreatures.py` l.157-160, l.302, l.320: see ranked finding 1.9.
- FIXED. DEVELOPMENT-INTERNALS.md l.274-284 and l.457-492: both helpers' sizes as built; the sequel's paragraph lost
  the figures of branches long merged.
- FIXED. DEVELOPMENT.md l.210-226: the creatures generator takes the sequel's folder too and drops the sequel's
  tables without it; the icons generator needs the Loader's copy of the sequel's objects.
- FIXED. `playtest/TOOLS.md` is `tools_index.py`'s page; `whereis.py`'s row had been written by hand, out of order.
  The tool's header now carries the row's words (`playtest/whereis.py` l.2-3) and the page is generated again.
- FIXED. `reports/ravager-item-icons/README.md` l.8-10: a dated word on #392's four more pictures.
- FIXED. `obsidian-edition/docs/class-outfits/README.md` l.29: the gallery sheet's date, and that all sixteen
  paintings changed after it.
- FIXED. DEVELOPMENT-RULES.md, DEVELOPMENT-KITS.md and `playtest/RESEARCH-RAVAGER-RECORDS.md`: eight statements that
  the sequel lacks what it has (ranked 1.17). DEVELOPMENT-SCREENS.md l.611-616: the sequel's panel (1.15).
- FIXED. Four contributor accounts of the sequel's side added (2.7). DEVELOPMENT-CONTENT.md l.282-300 lists #395's
  patches with their report; DEVELOPMENT.md l.592: `ravscripts.py` holds Helmine's gift too.
- FIXED. `playtest/trailer/README.md` l.19 named the film file CIN.GFF (it is `CINE.GFF`). The root README's credits
  (l.84-88) name Shattered Lands Enhanced.
- FIXED, after #397 to #401. DEVELOPMENT-RULES.md l.590-591 gave the sequel's AGE row as 2Dh, which #398 made
  Shattered Lands' 2Bh; l.2077-2094 is new, how the sequel's own party is fitted, which no contributor page said
  (2.10); DEVELOPMENT-SCREENS.md l.698-704: the USE screen's lines keep a level a kit empties but WIS fills (#399);
  DEVELOPMENT-CONTENT.md l.1729-1731: the thri-kreen's picture with no class picked (#397); DEVELOPMENT.md l.464:
  the module's row. After #401: DEVELOPMENT-INTERNALS.md l.1037, the new section's link to its report was a GitHub
  address, the only one in the DEVELOPMENT pages, and is relative now; DEVELOPMENT.md l.640-642, the contributor
  checklist has the rule the merge wrote into CLAUDE.md alone (fix a bug left alone before a change that could reach
  it); DEVELOPMENT-CONTENT.md l.282-300 counts nine and names the two patches.
- FIXED, after #403. `playtest/logs/README.md` was merged with the three marker lines of an unresolved conflict
  round its newest rows (was l.414, l.418, l.420); the lines were taken out here, and #404's merge then mended the
  file itself, so the branch no longer changes it. DEVELOPMENT-INTERNALS.md l.488-492: DSCLOG2's figures again
  (1.10); l.478-481: the four tables the merge moved to the tail; l.460: the upper memory left. DEVELOPMENT-RULES.md
  l.2211-2226, new: the sequel's thief gear, beside Shattered Lands' paragraph (2.13). DEVELOPMENT-SCREENS.md
  l.611-616: the sequel's panel counts what is worn. DEVELOPMENT.md l.683-684: the starting point's link.
- FIXED, after #404. DEVELOPMENT-CONTENT.md: Kalzith's gear paragraph lacked his new pair (l.1239-1242); the
  bracers' section (l.1136-1152) says the switch and the folder the shops' pair needs, what a game saved before
  gets, the play log and the tests; the drawn icons count five tiers and the Leather Bracer (l.1534-1535).
  `reports/ravager-item-icons/README.md` l.10-12: a dated word that the three bracers no longer share a picture.
- FIXED, after #402. DEVELOPMENT-INTERNALS.md: both helpers' figures again, each from a build that is the committed
  program byte for byte (l.274-284, l.460, l.488-492; 1.10); the memory map's row for DSCLOG, which still had the
  size of 2.19.2 (l.245); and l.482-487, new: DSCLOG2's tail holds code as well as tables (the file's `TAIL CODE`: a
  stub in the segment, `TAIL_CALL`, `SEG_CALL`, `SEG_GS`), which no page said though Whirlwind's routines have run
  from there since 28 November (2.15). DEVELOPMENT-RULES.md l.812-819, new: how the sequel's item box line is made,
  after the sequel's weapons' dice (2.16). DEVELOPMENT-CONTENT.md l.996: the box's small pictures' numbers.
- FIXED, after #407. DEVELOPMENT-CONTENT.md l.1136-1152: the merge's sentence on the people's plain Bracer kept,
  with what it leaves open in the two shops when `ravgear` does not run (Open for the owner, 9), the saved game's
  side, the log and the tests; l.1534-1535: "each tier", the AC 9 pair among the drawn icons.
  `reports/ravager-item-icons/README.md` l.10-12: the dated word names #407's plain hide bands.
- FIXED, after #410. DEVELOPMENT.md: the tests' command sets all six variables the workflow's job sets (l.238-246);
  `DSUN_SL`, `DSUN_WOTR` and `DSUN_EXE` join the list of what the tests need (l.269-274; 2.17); the release's step 3
  and the folders table's row ([4 Inconsistency](#4-inconsistency)). #408 (the Pages workflow in two jobs) and #409
  (the trailer's fifth cut) change no page; DEVELOPMENT.md's words on the online manual hold.
- Checked: `reports/ravager-walkthrough-bugs-2026-11-28.md` quotes nothing of the walkthrough and links nothing; no
  page of either repository links the games or the walkthrough, or `blob/main` in the mod (the test); every cited
  file exists but 44 names, all explained (scratch scripts of research pages, the player's own files, generated
  files, Python's and third parties' own); of 2,771 constants and module names in the contributor pages 27 are
  not in the code letter for letter: 22 are the helpers' labels, which the pages write in capitals, three are the
  system's or DOSBox's names, and two are code the page itself says was removed (`WP_RULES`, `WAR_KIT_OF`:
  DEVELOPMENT-RULES.md l.91-92).
- Not read through: see Coverage.

## 9 Missing

- FIXED. GAME-BUGS.md lacked six things the mod mends: Bloodletter's curse (#383; l.263), a click on a spell's icon
  on the Effects screen (l.162; it was a sentence under "Rules it got wrong"), Cilla's figure (l.174; the same), the
  four magic items with no picture (#392; l.265), Dragonsbane's material in the transfer's row (l.275), and the
  sequel's opening party's spell slots (#399; l.244).
- FIXED. Both games (the owner's rule 1): HOW-THE-GAME-WORKS.md had no word on the sequel at page level (l.16-26)
  nor for the game's keys (l.194-197); the guide's cleric's sphere weapons (l.730-734) and WIS bonus slots
  (l.1648-1650) had none; KITS' three DUAL sections had none (l.906, l.916, l.941); GAME-BUGS' table of the
  sequel's bugs did not say how each stands in Shattered Lands (l.235-276).
- FIXED. ITEMS.md l.692: the Crystal Rod's row had no icon though the Loader gives it one (`docicons.RAV_ICONS`
  has its line now, and `docs/items/wotr-crystal-rod.png` is the generator's).
- FIXED. DEVELOPMENT-CONTENT.md l.1328-1329: the script buffer's change is in the sequel's copy too; l.1587-1599:
  the four pictures of #392.
- FIXED, darksun-recompiled: its changelog had no entry for six merges ([its heading](#dark-sun-recompiled)).
- FIXED. The player's guide's race table: a halfling's +1 to hit with a sling or a thrown weapon, which #395 made
  real (PLAYER-GUIDE.md l.171), and a thri-kreen's paralysing bite, the game's own rule in both games (l.173; ranked
  2.9). DICE-LOG.md l.72: the `+1 halfling` part of an attack's THAC0.
- FIXED. Helmine's Net +1 (#393) was in ITEMS alone: RAVAGER.md l.385-387 and PATCH-NOTES.md l.207.
- FIXED. The guide's Hiding in shadows had no *In Wake of the Ravager* line, though the sequel's places under the
  open sky are its own and, since #403, two of its items do more than any gear of Shattered Lands (PLAYER-GUIDE.md
  l.1373-1375). The contributor pages had nothing on the sequel's thief gear (2.13).
- FIXED. The sequel's bracers (#404) outside the pages their merge touched (ranked 2.14): RAVAGER.md l.377-383,
  FEATURES.md l.964, PLAYER-GUIDE.md l.2183-2186, PATCH-NOTES.md l.206, PEOPLE.md l.47-48, and a row for the AC 8
  pair in ITEMS' table of the sequel's worn items (l.681). After #407 the first four give the plain pair's AC 9 too.
- FIXED, after #402 and #410. For contributors: how the sequel's item box line is made (DEVELOPMENT-RULES.md
  l.812-819; 2.16); that DSCLOG2's tail holds code (DEVELOPMENT-INTERNALS.md l.482-487; 2.15); and the tests with
  both games' folders (DEVELOPMENT.md l.238-246, l.269-274; 2.17). `test_start_files`, which CLAUDE.md wants run
  before any change to the Loader goes in, was on no contributor page, and neither were `DSUN_SL`, `DSUN_WOTR` and
  `DSUN_EXE`.
- FIXED. The contributor accounts of the sequel's weapon picks, new spells, kits' gear and starting gear (2.7), and
  of how its own party is fitted (2.10).
- Left to another thread: the game's free attacks (an enemy beside a creature that walks away strikes it) are in no
  player page but GAME-BUGS' new row. The unmerged branch `claude/attacks-of-opportunity` changes them, so nothing
  was written here.
- FIXED, at the round's end. Six merges with a change a player or a contributor meets had no changelog entry (#388,
  #390's fix in the Loader, #395, #397, #401 and #405), nor had #408, #410 and the trailer's five: CHANGELOG.md
  l.62-91. The release notes had no line for eleven things merged after they were written ([their
  section](#the-release-notes-and-the-changelogs-missing-entries)).
- Looked for and found present: every Options switch has a FEATURES entry and a README row; each of FEATURES' 87
  entries has its word on the sequel (by script); every command line subcommand is documented; every picture a page
  shows exists, and no picture at the top of `docs/` is shown by no page.

## 10 Screenshots

All 68 pictures at the top of `obsidian-edition/docs/` were opened. The 23 the release thread retook (#391) match
their captions. Of the pictures the brief asked a judgement on: `show-usable.png` is right as it is (the caption
names what is ringed, and none of the party need be in it); `weapon-picker.png` and `creation-weapons.png` both
earn their place (one is the window over the creation screen with its title, the name and the picks left; the
other shows the greying for a multiclass and the pointer's naming line); `magic-glint.gif` and `dust.png` taken in
the slave pens show what their captions say.

- FIXED. `docs/developers/ravager-small-portraits.png`: half of it was the message box before the empty frame got its emblem,
  and its caption said so; cut to the talk box (969 by 136). `docs/developers/ravager-shop-panel.png`: the middle panel was a
  first try no longer in the Loader; now Shattered Lands' panel and the sequel's with the Loader (572 by 600).
- FIXED. `docs/items/wotr-bracers.png`, `-plus1.png`, `-plus3.png` showed the Bracers of Defense as they were before
  the mod redrew them; regenerated. #404 then drew all three anew (the plain one's leather cuffs, the AC 4 and AC 2
  pairs' pictures), and the committed ones are the generator's again. #407 drew the plain one once more, as the AC 9
  pair's plain hide bands; that picture is the generator's too. `docs/creatures/ravager/tarrasque-monster.png`: the
  front half.
- LEFT FOR THE RELEASE (not on the retake list; each wants a play, and this round made none): `squares-in-reach.png`
  was last taken before both rounds of outfit colours; `dicelog-readable.png` shows the Tab line without the ",
  needs N+ (..%)" the chance option adds (`targeting.py` l.89-90); `semyon-escape.png` may show the party before the
  outfits (not certain); `ravager-shop-panel.png`'s sequel panel dates from 27 November, before the sequel's item
  pictures were swapped, so its icons may be dated; `view-character.png` shows `EXP:6799 (8000 F)`, without the
  space #401 gave the line; `kalzith.png` (his shop) and `kalzith-body.png` (his body's goods) were taken before
  #404 and show no Bracers of Defense AC 8, which a new game's Kalzith wears and sells (the captions name what the
  pictures show, and PEOPLE's text has the pair).
  RETAKEN after the round (logs/2026-11-29-docs-pictures-bracers.md): all but `semyon-escape.png`, whose runners
  are Scar's gladiators, not the party; the sequel's bracers then played as What's New says.
- Checked, after #402: no picture of the docs shows the item box of an item whose picture the merge made small
  (Coverage), so none went stale with it; `large-dice.png` shows a line that fits (`1D8-1/1D12-1`).
- PROPOSED. `ravager-portrait-resample.png` (linked, not shown) has "(in PR #274 now)" written in the picture.
  Recommendation: move it to `reports/` with the comparison it belongs to, or cut the label.
- PROPOSED. `docs/class-outfits/human-inventory.png` and `human-inventory-fittings.png` (27 November): all sixteen
  human paintings differ now. Nothing in the repository renders the sheet. Recommendation: render it again with
  the next painting round; until then the page says its date.
- PROPOSED. The Tarrasque whole: needs the two map things' positions in its fight (a play, or the region's data).

## 11 Tables

- FIXED. ITEMS.md: the sequel's magic and plain weapon tables showed "—" for the material of the Toothed Club, the
  Beast Club, Bow/Accuracy, Sling +2 and the plain club, bow and sling (l.594, l.609, l.614, l.720, l.742, l.744);
  `ravager.RAV_MATERIALS` makes them wood and leather, and l.710 says the sequel by itself gives them none.
- FIXED. PLAYER-GUIDE.md l.1057-1075: one table for the XP left over at the cap (was three); l.319-328: the
  classes' digest for the sequel without the highest-level columns, which are in one table (l.1080); l.1310-1324:
  the chance before a swing as a table of what Tab and the pointer each count; l.1841-1853: the sequel's priest
  spells as what it has more.
- FIXED. GAME-BUGS.md l.239: a fourth column, **In Shattered Lands**, for the sequel's own bugs.
- FIXED. README.md l.614, l.618: two rows.
- FIXED, after #404. ITEMS.md: a row for the AC 8 pair in the sequel's worn items, as the Bone Helm's (l.681); "—"
  for the material of the two bracers rows above it (l.669, l.670). After #407: "—" for its AC 9 row too (l.668),
  and the acid table's AC 9 row says whose pair it is (l.838).
- Checked against the data: the sequel's spell lists by level and sphere (the guide, against the sequel's program
  and the mod's sphere patch); both games' WIS bonus slots; the sequel's highest levels; KITS' and WEAPON-SPECS'
  generated tables (their tests); CREATURES' rows (its tests); the four new rows of #392 in ITEMS; every table
  renders (the script: no row with a wrong count of cells).
- Not checked row by row: ITEMS' Shattered Lands tables (their icons are; their stats were round six's),
  PEOPLE's, DICE-LOG's examples.

## 12 Features

- FIXED. FEATURES.md: the section order (The engine), the stub, the intro, two sequel sentences said twice
  (What the party wears, Picking pockets), two links pinned to old commits (l.1372-1374), dates.
- FIXED, after #404. FEATURES.md l.964: the new items' line on the sequel names the Bracers of Defense; l.1777-1778:
  each tier of Bracers of Defense has an icon of its own (five after #404, six with #407's AC 9 pair, which l.964
  gives too).
- Checked, after #402: FEATURES' entry on creature size and the guide carry the merge's clause that a line too long
  for the row beside INFO shows the first dice alone (FEATURES.md l.539-540, PLAYER-GUIDE.md l.2063-2064), right
  against `BOX_FIT`.
- Checked: every switch of the Options tab has its entry, in the tab's order; each entry's "Switch:" words are the
  Loader's (the test reads the README's table; FEATURES' were compared by script); the README's feature list, the
  patch notes' and FEATURES name the same features for #375 to #392 (the grey hair, the second member in its own
  outfit, the Journal's 47 and 43, faster starts, the Recompiled note, the four pictures).
- PROPOSED: the two under [4 Inconsistency](#4-inconsistency).

## Is anything missing?

For a player, after this round: no feature, switch, key or fixed bug that the code and the changelog have was found
without its place in the pages, but one rule of the game itself was: a thri-kreen's paralysing bite, which is in the
race table now. What is still missing is listed: the game's free attacks (another thread's), a whole picture of the
Tarrasque, a current gallery sheet, seven pictures to take again ([left for the release](#left-for-the-release)).
What was missing and is added: six things in the bug list, how each of the sequel's bugs stands in Shattered Lands,
the sequel in HOW-THE-GAME-WORKS and in six places of the guide and KITS, two buttons of the Options table, the
sequel's real gaps, the halfling's +1, Helmine's net and the sequel's bracers outside the pages their merges
touched, the contributor accounts of eight parts of the sequel's side (the item box's line and the code in the
helper's tail the last two), the tests with both games' files, seven merges in darksun-recompiled's changelog,
thirteen merges in the mod's, and eleven bullets in the release notes.

Two cautions. The gap list was written with six items and has eight after a second sweep, and the owner found one
more that no sweep here had (the thief gear, mended by #403); there may be others, since only a play of each rule in
the sequel would close it. And what this round did not read line by line (Coverage) may still hold gaps.

## Are items where they logically belong?

Yes, with the moves made here. Player pages no longer carry the sheet's bytes, memory addresses, module names or
the generator's commands (they are in the DEVELOPMENT pages); the sequel's differences are in RAVAGER and each
rule's own word on the sequel is with the rule; the bugs of the original games are in GAME-BUGS and the mod's own
are in the changelog; the shine and the item pictures have their own contributor section; the old releases are in
the archive. Left where a reader might not look, and proposed above: the sequel's facts in the body of two
FEATURES entries, and a comparison picture with a pull request's number in it under `docs/`.

## Ranked findings

### 1 Wrong or contradicted statements

1.1 **The sequel's gaps.** RAVAGER.md "Not in the sequel yet" said nothing is on the list (the changelog's #375 and
#386 entries call it closed), KITS.md (was l.611-614) named one gap and WEAPON-SPECS.md (was l.269-270) two others.
Evidence, `obsidian-edition/dos/dsclog2.asm`: l.18716-18718 "Not here (DSCLOG's): an Elementalist's second sphere
(DK_SECOND), a new warrior's weapon kinds (LV_CHECK), the DUAL window greying the classes a kit bars"; l.26197 "a
kit's own weapon as a default pick … the picks after DUAL"; `call dk_second` and `call lv_check` are only in
`dsclog.asm` (l.8163, l.8168); `kit_bans` is called once in DSCLOG2 (l.18863) and three times in DSCLOG (l.8244,
l.11174, l.11280); DSCLOG's `ed_same` and `ed_keep` (l.21371, l.21392) have no like in DSCLOG2. Two more were found
later (1.15, 1.16). FIXED: RAVAGER.md l.400-423 lists all eight; KITS.md l.611, l.906, l.916, l.941 and
WEAPON-SPECS.md l.268-271 say each where its rule is and link the list. Written from the code, not played
([unverified](#unverified)); also a code question for the owner.

1.2 **The sequel's own party's weapon specs.** WEAPON-SPECS.md (was l.324): "The sequel's own characters have no
specs, so they fight as the sequel has them." The Loader gives them some, once (`dsloader/ravlog.py`, the
`own_party` pass; RAVAGER.md "The sequel's own party"). FIXED: WEAPON-SPECS.md l.326-328 names them (Gerakis the
long sword, the gythka and the trikal; Thy'rokh the gythka; Terrannus the long sword).

1.3 **Grey hair in the sequel.** PLAYER-GUIDE.md (was l.225-226): "the grey hair on the map not yet". #375 did it
(CHANGELOG.md l.184-186; FEATURES' ages entry). FIXED: l.217.

1.4 **The quests' count.** README.md l.472 said 45. `len(quests.BY_KEY)` is 47 and `len(ravquests.QUESTS)` 43
since #386. FIXED.

1.5 **The sequel's clubs, bows and slings have a material** with the mod (`ravager.RAV_MATERIALS`: the club, the
toothed club and the bow wood, the sling leather), which is what lets an earth or water cleric wield them
(PLAYER-GUIDE.md l.730-734). ITEMS.md showed "—". FIXED: l.594, l.609, l.614, l.720, l.742, l.744, and l.710.

1.6 **The Rock.** WEAPON-SPECS.md l.312 (written by #392): "The Net and the Rock … neither does damage of a
weapon". The sequel's type records (`OBJEX.GFF`, 15 bytes a type) give the Net 0d0 and the Rock 1d4. FIXED: the
Net does no damage; a thrown Rock, 1d4, is none of the twenty-two kinds.

1.7 **Where the sequel's item pictures come from.** DEVELOPMENT-CONTENT.md said the `wotr-*.png` pictures "come from
the sequel's own `OBJEX.GFF`", and DEVELOPMENT.md gave the command with the game's folder. They are the pictures the
mod shows, so the generator must read the Loader's copy (`dos/OBJEX2.GFF`); and no test compares the committed
pictures with a fresh run. Evidence: run on the Loader's copies of both games, the generator gives all 282 committed
pictures byte for byte but the sequel's three bracers, which still showed the Bracers of Defense as they were before
`namedicons` redrew them. FIXED: DEVELOPMENT-CONTENT.md l.1110-1120 and DEVELOPMENT.md l.217-219 say which folder;
the three pictures are regenerated (and were drawn anew by #404: at the final head all 283 committed pictures are a
fresh run's, byte for byte). PROPOSED: a `--loader-copy` way in `docicons` (it makes the copy itself) and a test
that compares the committed pictures when the games' files are there, so they cannot go stale again. Recommendation:
do it with the next change to an icon.

1.8 **The count of the sequel's swapped and redrawn pictures** after #392: 65 and 12 (`len(ravicons.SWAPS)`,
`ravager-item-icons.txt`). DEVELOPMENT-CONTENT.md and the header of `dsloader/ravicons.py` said 62 and 11. FIXED:
DEVELOPMENT-CONTENT.md l.1114, l.1587-1599; `ravicons.py` l.7-8; `docicons.py` l.58-61.

1.9 **The creatures page's generator.** `dsloader/doccreatures.py` l.302 wrote the sequel's intro with a link to
`RAVAGER.md#the-mod-in-the-sequel` for the redrawn figures (the page had been corrected by hand, so the next run
would have put the stale link back); l.157-160 drew the Tarrasque from picture 11001, which with today's data is the
tail half of its fight's figure (the committed picture was older than the data). The figure is two map things, set
side by side by the fight and not by the pictures' scripts. FIXED: the link; the front half (11002: the head, the
tusks and the claws), and CREATURES.md l.437's Drawn cell says it is a half. `tests/test_doccreatures.py` passes.

1.10 **The helpers' sizes.** DEVELOPMENT-INTERNALS.md gave DSCLOG's figures 16 bytes behind the committed build and
DSCLOG2's tail 21 paragraphs behind. Evidence: both helpers assembled from source with a map file are the committed
programs byte for byte (DSCLOG.EXE 70,128 bytes: the segment 64,032, 1,504 free, `UMB_NEED` 6,477, `UMB_KEPT` 8,099;
DSCLOG2.EXE 80,720 bytes: the tail 16,512, `UMB_NEED` 5,076, `UMB_KEPT` 5,360). FIXED: l.274-284, l.457-492;
`tests/test_dsclog_room.py` and `test_dsclog2_room.py` pass. After #403 the same again for DSCLOG2, built from
source to the committed program byte for byte: 81,216 bytes, `IMAGE_END` 63,488 (so the segment's 2,048 free bytes
are its room test's margin exactly), the tail 16,848, `UMB_NEED` 5,107, `UMB_KEPT` 5,391. FIXED: l.488-492. After
#402 both again, each built from source to the committed program byte for byte. DSCLOG.EXE is 70,176 bytes: the
segment's image 64,080, so 1,456 free (1,200 past its room test's margin of 256), the tail 6,064, `UMB_NEED` 6,480
and `UMB_KEPT` 8,102 paragraphs of 8,182. DSCLOG2.EXE is 81,440 bytes: `IMAGE_END` 63,440, so 2,096 bytes of the
segment free, 48 past the margin (the merge put `BOX_FIT` and `BOX_PICS` in the tail), the tail 17,120, `UMB_NEED`
5,121, `UMB_KEPT` 5,405. And the memory map's row still gave DSCLOG 70,560 bytes and `KEPT_PARAS` 112Ah, the figures
of 2.19.2: it is 70,400 and 1120h. FIXED: l.245, l.274-284, l.460, l.488-492.

1.11 **The first start on Dark Sun Recompiled.** README.md l.277 and a comment in `dsloader/launch.py` (l.88) said
"a minute or so"; the program's own box says "a few minutes, once" (darksun-recompiled `runtime/build.c`), and
its pages said three different things. FIXED in both repositories.

1.12 **The Loader's own words:** `dsloader/__main__.py` l.531, and two start files' comments (7 The Loader). FIXED.

1.13 **Stale legend and promise:** GAME-BUGS' "Not yet: still to port" and PATCH-NOTES' "which are still to come":
no fix is left to port since #388. FIXED (GAME-BUGS.md l.227-231).

1.14 **The human inventory gallery** (`docs/class-outfits/README.md`) showed a sheet of 27 November as what the
game shows; all sixteen paintings have changed since (#385 the last). FIXED: l.29 says so. PROPOSED: render it
again.

1.15 **The inventory panel's numbers in the sequel.** FEATURES.md "THAC0, saves and thief skills" said "In Wake of
the Ravager: yes." DSCLOG2's panel and View Character print the sheet's THAC0 and saves, and a thief's skills from
the tables (`dos/dsclog2.asm` l.2098-2110, whose comment read "the numbers are always the sheet's … the Loader's
STATS, with equipment and effects, and a ranger's stealth aren't ported" until #403; l.2144-2209, l.2266-2270,
l.3160-3169). It has no like of DSCLOG's `PROBE_WEAPON` (`dos/dsclog.asm` l.2891-2898), which puts a weapon's own
THAC0 on its line; `ravlog.PASS_LEFT_OUT` names `answer_stats` and `write_stats` as left out; and the play of 20
November says the same (`playtest/logs/2026-11-20-ravager-inventory.md`). #403 then gave the panel's thief skills
what is worn (`TH_GEAR`, `dos/dsclog2.asm` l.16102), still without a kit's changes or an effect's (`KIT_SKILL` is
called from `BELT_SITE` alone, l.9774). FIXED: FEATURES.md l.1602-1605, RAVAGER.md l.419-423, DEVELOPMENT-SCREENS.md
l.611-616, each as it stands after #403. From the code and the two merges' logs, not seen in a game now
([unverified](#unverified)).

1.16 **A dual-classed human's weapon specs in the sequel.** The guide, WEAPON-SPECS and KITS gave Shattered Lands'
rule for both games: the weapons a human specialized in before are its own again once the new class's level passes
the old. DSCLOG's equip test ends with `SPECIALIZED_BACK` (`dos/dsclog.asm` l.4663, l.4735-4793). DSCLOG2's has its
bow part alone (`ranger_bow`, `dos/dsclog2.asm` l.10094, l.10121-10124), written on 22 November, three days before
the sequel had weapon specs, and `tests/test_ravrestrict.py` leaves dual-classed humans out. Evidence: that test's
own emulator harness, run for a human fighter turned psionicist or cleric of each sphere, every weapon kind, the two
levels both ways round, with and without the spec. Of 560 cases 85 differ, every one a weapon the character
specialized in with the new level past the old: `restrict.allowed` (the rule) allows it and DSCLOG2 refuses it.
FIXED on the pages: RAVAGER.md l.410-413, PLAYER-GUIDE.md l.378-381, WEAPON-SPECS.md l.268-271, KITS.md l.893-894,
DEVELOPMENT-RULES.md l.168-176. A code question first (Open for the owner, 1). PROPOSED: a test of the sequel's
equip limits for dual-classed humans, with whichever way the owner decides.

1.17 **What the contributor pages said the sequel lacks.** Each against code that has the thing.
DEVELOPMENT-RULES.md: "The sequel has no kits, weapon specs, robes, bracers or cloak of protection" (now l.168-176:
`ARMOUR_TYPE`, `KIT_ALLOWS`, `KIT_FORBIDS`, `ARROWS_FORBID`); "Not ported: a new character's starting gear"
(l.180-183: `weaponchoice.class_gear` from `RavDiceLog._gear_pass`); "RL_TRY … is not ported" (l.289-290: site 81);
"The kits' parts aren't ported (the sequel has no kits)" (l.425-431: `DUAL_KIT` and `DK_BANNED` are there, five
parts are not, each named); "Not ported: Restore Youth" (l.592-595: `ravspells.RESTORE_YOUTH`). DEVELOPMENT-KITS.md:
"`PSP_SCORES` … not ported" (l.758); "A Healer's cosmos would go the same way" and "while the sequel has no new
spells" (l.801-807: `HEALER_COSMOS`, `NS_KNOWN_AT`). `playtest/RESEARCH-RAVAGER-RECORDS.md` l.361-363 listed the
Shinobi's READ LANG. line as not ported (`RL_LINE_OF`). FIXED. One more is not a stale page but a code question
(Open for the owner, 2): the rest's "A priest knows every priest spell (the sequel has no spheres)";
DEVELOPMENT-RULES.md l.1471-1476 now says what the helper does and that it is open.

1.18 **Two contributor statements the last merges made stale.** DEVELOPMENT-RULES.md said DSCLOG2 writes the age at
`AGE_Y` 2Dh; #398 moved it to Shattered Lands' 2Bh with the thief skills (`dos/dsclog2.asm` l.2143) and left the
page. DEVELOPMENT-CONTENT.md said the creation screen's picture with no class picked is the stock painting for every
figure; #397 made the thri-kreen's its one painting in both games (`inventoryart.KREEN`). FIXED:
DEVELOPMENT-RULES.md l.590-591, DEVELOPMENT-CONTENT.md l.1729-1731.

1.19 **The EXP line's screen.** GAME-BUGS.md's new row (#401) said the line is on the inventory screen. It is on
View Character: `docs/view-character.png` shows it and `docs/inventory.png` has none, FEATURES' entry says so, and
so does `dsloader/gamepatch.py`'s comment on the patch that adds the next level's XP to it (l.1141). FIXED: l.164.
The comment on #401's own patch (`gamepatch.py` l.568) says "the inventory's" too; left, since it is the Loader's
code.

1.20 **The colours of the sequel's bracers (after #404).** ITEMS.md said the Bracers of Defense take the sequel's
own bracers' colours, "green for AC 8, AC 6 and AC 5 (its Bracers +1), water blue for AC 4 and AC 2 (its Bracers
+3)". The brackets told where each colour came from, and #404 made them wrong to read: the sequel's Bracers +1 is
the AC 4 pair now and is drawn in water blue (`ravicons.SWAPS`: `Swap(2344, "Bracer +1 (AC 4)", "mod:Bracers of
Defense AC 4", WATER)`; `docs/items/wotr-bracers-plus1.png`), as the same page's new rows say (l.669). FIXED: l.466
gives the two colours by tier. #407's merge then wrote the brackets back with AC 9 among the green ("green for AC 9,
AC 8, AC 6 and AC 5 (its Bracers +1)"); the sentence now says that the sequel's plain Bracer, the AC 9 pair, shines
green (`Swap(2241, "Bracer (AC 9)", "mod:Bracers of Defense AC 9", GREEN)`) and its Bracers +1 and +3 both water
blue.

1.21 **The item box's small pictures (after #402).** DEVELOPMENT-CONTENT.md gave the numbers of the copies the box
shows as 2900-2966. `icons.BOX_TALL` holds 63 pictures (53 weapons' and 10 other carried items') and `BOX_SMALL` is
2900, one copy for each: 2900-2962. FIXED: l.996.

1.22 **The tests with the games' files and CI (after #410).** DEVELOPMENT.md's release list said of those tests
"they never run in CI: the game isn't in the repository" and "43 tests more run than without them". #410 gave the
tests workflow a `game-files` job that runs the whole suite with both games' files once its secret is set (at the
last run seven of its ten steps were skipped: the secret is not set yet), and with the six variables that job sets
267 more tests run here than with none ([tests](#tests-and-checks-run)). FIXED: l.336-342, the folders table's
row (l.147), and the docstrings of `tests/test_start_files.py` and `tests/test_item_weights.py`.

1.23 **DOSBox-X on Windows (at the round's end).** The README's known issues were headed "DOSBox-X on Windows and
macOS is still being tried" and said "on Windows the game starts under it with its music, and a fuller play there is
under way"; FEATURES' engine section, DEVELOPMENT.md, DEVELOPMENT-SCREENS's engine section and the release notes
said the same, and DEVELOPMENT-INTERNALS called the memory file's mapping there "untested". The owner played
Shattered Lands on Windows under the DOSBox-X that comes with the mod on 29 November: "Dosbox-x works fine with
Shattered Lands." FIXED: README.md l.806-809, FEATURES.md l.1033-1034, DEVELOPMENT.md l.24-26,
DEVELOPMENT-SCREENS.md l.2039-2042, DEVELOPMENT-INTERNALS.md l.699-700 and the release notes l.85. Each keeps what
is still not known: Wake of the Ravager on Windows, which the answer did not name, and macOS, where nothing has been
run. What of the mod was tried in that play is not known here ([unverified](#unverified)).

### 2 Missing documentation

2.1 The bug list's five rows and the column **In Shattered Lands** (9 Missing; [the bug fixes
list](#the-bug-fixes-list)). FIXED.
2.2 Both games: the sequel at page level in HOW-THE-GAME-WORKS, and in six places of the guide and KITS. FIXED.
2.3 The Options table's two buttons; the README's intro. FIXED.
2.4 A contributor's way into the sequel's side (DEVELOPMENT.md l.677-690); how the changelog's archive is kept
(l.364-369); the creatures generator's second argument (l.211, l.222-226); #392's four pictures and the script
buffer in the sequel (DEVELOPMENT-CONTENT.md). FIXED.
2.5 darksun-recompiled's changelog and status for #19, #20, #22, #26, #27 and #30. FIXED.
2.6 Changelog entries for #388, #390, #395, #397, #401 and #405, and the release notes' lines for what was merged
after they were written. FIXED at the round's end, when both files were handed over ([their
section](#the-release-notes-and-the-changelogs-missing-entries)).
2.7 Contributor accounts of the sequel's side that no page had: the weapon picks at creation and at a level up
(DEVELOPMENT-RULES.md l.1747-1760), the kits' gear limits (DEVELOPMENT-KITS.md l.745) and their test (l.788-790),
the fitted starting gear (l.794-797), the new spells (DEVELOPMENT-CONTENT.md l.890-907; DEVELOPMENT.md l.590,
l.682-685). Written from the modules' and the helper's own comments and the tests' names, not from a reading of each
routine ([unverified](#unverified)). FIXED.
2.8 The fixes of #395 and the net of #393 outside the pages their merges touched ([their
section](#the-merges-that-came-in-during-the-round)). FIXED.
2.9 **A thri-kreen's paralysing bite.** The new row of #395 names it, and no player page said the rule. The game has
it in both games: a thri-kreen of 5th level or more whose bite hits casts a power that paralyses for 2d8 rounds,
with a saving throw against paralysis, poison and death (Shattered Lands' program at 7A7A5h to 7A7C2h and power
189's record; the sequel's at 652A4h to 6530Bh and power 305's; `reports/spells-against-the-manual.md` l.265 had
found it). FIXED: PLAYER-GUIDE.md l.173.
2.10 **How the sequel's own party is fitted.** The contributor pages told of Shattered Lands' own party
(DEVELOPMENT-RULES.md "The game's own party") and nothing of the sequel's: how its four are known, their weapon
specs, Terrannus's Crusader and the others' features, the slots filled, the hands swapped. FIXED: l.2077-2094,
written from `dsloader/defaultparty.py`, `kits.py` and `ravlog.py` ([unverified](#unverified)); DEVELOPMENT.md
l.464.
2.11 **The sequel's opening party's spell slots (#399).** The merge gave the fix a changelog entry and two research
lines; no player page said the party now starts with every slot. FIXED: GAME-BUGS.md l.244 (a row), PATCH-NOTES.md
l.279, RAVAGER.md l.107-108.
2.12 **The two fixes of #401 outside the bug list.** PATCH-NOTES.md l.236 and l.263; FEATURES.md l.1562 (the line's
example); the bug list's intro, the root README's credits and DEVELOPMENT-CONTENT.md l.282-300 said seven fixes came
from Shattered Lands Enhanced's list, and say nine; DEVELOPMENT.md l.640-642 (the rule for contributors). FIXED.
2.13 **The sequel's thief gear (#403) outside the pages its merge touched.** The merge wrote RAVAGER, FEATURES'
hiding entry, two rows of ITEMS and a patch notes line. Missing: the guide's word on the sequel under Hiding in
shadows (PLAYER-GUIDE.md l.1373-1375); FEATURES' and RAVAGER's word that the sequel's panel now counts gear (1.15);
and for contributors how it works: DSCLOG2's `THIEF GEAR` (`PROT_SCAN`'s `P_GEAR`, `BELT_BONUS` at `BELT_SITE`,
`TH_GEAR`, `IB_SKILLS`) and the Loader's `RavGameData.boots_quiet` and `climb_gear` (DEVELOPMENT-RULES.md
l.2211-2226, beside Shattered Lands' paragraph; DEVELOPMENT.md l.683-684). Written from the helper's routines and
comments, the merge's test and its play log ([unverified](#unverified)). FIXED.
2.14 **The sequel's bracers (#404) outside the pages its merge touched.** The merge wrote ITEMS (the rows, the
price, a paragraph, the acid table), the guide's two lists and a contributor paragraph. Missing: RAVAGER, the page
for what the mod changes in the sequel, had no word of it (l.377-383: what the sequel's bracers were, what they are,
who sells the AC 8 pair and with which switch, what a game saved before gets); FEATURES' and the guide's lines on
the sequel under the new items still said only the weapons and the Bone Helm are there (FEATURES.md l.964,
PLAYER-GUIDE.md l.2183-2186); the patch notes had no line (l.206); PEOPLE's list of what Kalzith sells lacked his
pair (l.47-48); ITEMS' table of the sequel's worn items had the AC 4 and AC 2 pairs and not the AC 8 pair its shops
sell (l.681); the contributor page lacked Kalzith's pair in his gear, the saved game's side, the log and the tests
(DEVELOPMENT-CONTENT.md l.1136-1152, l.1239-1242). Read against `ravager.bracers_objects`, `ravgear.REPLACED`,
`shopstock.SELLERS`, `kalzith.gear`, `worldgear.bracers_price` and the merge's tests and play log
([unverified](#unverified)). #407 then made the plain pair AC 9 and wrote ITEMS and the contributor paragraph alone:
RAVAGER's paragraph, FEATURES' and the guide's lines and the patch notes' line give it now, held against the
Loader's built copy (Open for the owner, 9 and 10). FIXED.
2.15 **DSCLOG2's tail holds code.** DEVELOPMENT-INTERNALS told of the tail as tables and buffers, and of how to move
a table there. Since 28 November routines run from it too (`dos/dsclog2.asm` l.1709-1715, `TAIL CODE`: a site's
routine in the tail has a stub in the segment, "push word ROUTINE / jmp tail_site"; `TAIL_CALL`, `SEG_CALL`,
`SEG_GS`), and #402 put `BOX_FIT` and `BOX_PICS` there, which is what keeps the segment past its room test's margin.
FIXED: DEVELOPMENT-INTERNALS.md l.482-487, written from the file's own comment and from where the routines stand in
the build's map, not from a reading of each ([unverified](#unverified)).
2.16 **The sequel's item box line.** DEVELOPMENT-RULES told how Shattered Lands' box gets both dice (`SIZE_PRE`) and
how the sequel's weapons' dice differ, and nothing of how the sequel's box line is made. #402 changed both helpers
there: the line is made before the game draws it, `SIZE_LINE`'s redraw is gone, and one routine for both games,
`BOX_FIT`, cuts a line that would reach INFO to its first dice. FIXED: DEVELOPMENT-RULES.md l.812-819, written from
DSCLOG2's routine and its comments, `ravager.py`'s patch, the merge's test and its play log
([unverified](#unverified)).
2.17 **The tests with both games' files.** DEVELOPMENT.md's command set three variables, all Shattered Lands' files.
Nothing told a contributor of `DSUN_SL` and `DSUN_WOTR`, which the sequel's tests and `test_start_files` need, nor
of `DSUN_EXE`, though CLAUDE.md has the start-up test as a rule before every push that touches the Loader and #410's
job sets all six. FIXED: DEVELOPMENT.md l.238-246, l.269-274, l.336-342.

### 3 Duplicated facts and structure

All of [1 Redundancy](#1-redundancy) and [5 Clarity](#5-clarity-and-reorganisation), FIXED but DICE-LOG's bullets
(PROPOSED as a smaller cut). The list with sizes follows the ranked findings.

### 4 Broken links, paths, anchors, commands

4.1 FEATURES.md l.1372-1374: two links to `docs/class-outfits/README.md` were pinned to commits, one of them on no
branch any more. FIXED: `blob/obsidian-edition`.
4.2 GAME-BUGS.md: three links went to RAVAGER.md's top where a section was meant (l.75 the new spells; the
messages; the level cap). FIXED.
4.3 RAVAGER.md l.398: "its interface art" linked the wrong section of its own page. FIXED.
4.4 `doccreatures.py`'s anchor (1.9). FIXED.
4.5 CHANGELOG.md l.837 (inside the Unreleased section): the link to FEATURES' folded stub now goes to
`obsidian-edition/RAVAGER.md#taking-the-party-to-wake-of-the-ravager`. FIXED (the section was the release thread's
then, and the thread was told).
4.6 The archive move: the release list's seventeen links for 2.17.1 to 2.12.1 go to `CHANGELOG-archive.md`. No
other file of either repository linked a moved anchor (searched `.md`, `.py`, `.html`, `.bat`, `.txt`).
4.7 The docicons and doccreatures commands as documented (1.7, 2.4). FIXED.
4.8 darksun-recompiled `docs/PLAYING.md` ships at the zip's root, where its relative links to DESIGN, STATUS and
the README are dead. FIXED: absolute links. PROPOSED: `tools/package_release.sh` also copies README.md to the
zip's root with links to `docs/…` that are dead there. Recommendation: rewrite those links at packing, or ship
`docs/` whole.
4.9 `playtest/logs/README.md` (was l.414, l.418, l.420): #403 was merged with the three marker lines of an
unresolved conflict in the play logs' index. FIXED here at that base (the lines out, the four rows kept); #404's
merge then mended the file itself, so the branch no longer changes it. PROPOSED: a check for such lines in
`tests/test_doclinks.py`, which reads every `.md` already. Recommendation: add it.
After the fixes: 8,827 links and 26 references in the code checked, none broken (13 reported are the tests' own
placeholders).

### 5 Screenshots, tables, feature lists

See [10](#10-screenshots), [11](#11-tables) and [12](#12-features): three pictures made current (FIXED: two of
RAVAGER's and the Tarrasque; the sequel's three bracers too, until #404 and #407 drew them anew), seven left
for the release's retake list, three proposals; the items tables' materials, the guide's merged tables, the bug
list's column and the Options table's rows (FIXED).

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

Sizes in bytes, the branch's base (fab30f6f) to its head.

| Page | Before | After |
|---|---|---|
| CHANGELOG.md | 283,918 | 130,290 |
| CHANGELOG-archive.md | 178,212 | 335,097 |
| PATCH-NOTES.md | 49,800 | 52,401 |
| release-notes/v2.20.0.md | 12,562 | 17,171 |
| README.md (the root's) | 6,106 | 6,387 |
| obsidian-edition/README.md | 64,640 | 65,454 |
| FEATURES.md | 125,714 | 125,719 |
| RAVAGER.md | 39,153 | 35,413 |
| PLAYER-GUIDE.md | 141,286 | 138,411 |
| KITS.md | 57,054 | 57,273 |
| WEAPON-SPECS.md | 25,748 | 25,773 |
| HOW-THE-GAME-WORKS.md | 84,491 | 85,707 |
| ITEMS.md | 89,144 | 89,774 |
| DICE-LOG.md | 59,591 | 59,345 |
| GAME-BUGS.md | 50,306 | 54,142 |
| PEOPLE.md | 14,220 | 14,284 |
| DEVELOPMENT.md | 60,997 | 64,644 |
| DEVELOPMENT-CONTENT.md | 139,341 | 147,007 |
| DEVELOPMENT-RULES.md | 164,072 | 171,820 |
| DEVELOPMENT-KITS.md | 74,263 | 75,539 |
| DEVELOPMENT-SCREENS.md | 145,378 | 146,275 |
| DEVELOPMENT-INTERNALS.md | 75,234 | 76,044 |

1. **RAVAGER.md, "The mod in the sequel"** (15,151 to 9,188 bytes; heading and anchor kept, since seven FEATURES
   entries and the patch notes link it). Kept, as differences: the kits (the Spellarcher needs Shattered Lands
   found), the weapon specs (the Twohand Sword and Crystal sword; the starting weapon), fuller starting gear, the
   first spells and powers and the level cap (both word for word), hiding's daylight places and (#403) the two
   items of the sequel's own that add more to a thief skill, picking pockets'
   three differences, a ranger's two weapons, the weapon traits and the Double Spear's range, the weights,
   Tasarla's discount, Focus Heat and the Tome, Tab, T S and M, END MOVE and F10, scrolling, the scene pointer and
   the messages (word for word), the Look box, the Loader's tabs. Cut, with the home of each fact:
   - the combat log's panel and its clicks: FEATURES.md l.46-88 (its *In Wake of the Ravager* line is "yes");
   - what a kit does there, the Effects screen's `KIT:` line, a Ravager's shield and bow: KITS.md l.807-862 and
     l.596;
   - the weapon window after DONE, the weapon in the weapon hand: WEAPON-SPECS.md "In Wake of the Ravager",
     GAME-BUGS.md l.242;
   - the new wizard spells, Notaku's prices: RAVAGER.md "The mod's gear in the sequel" (l.371);
   - STORE and RECALL, the DAM lines, the creation screen's THAC0, the Effects screen, Tab and the ring, the
     chance to hit, thieves as in AD&D, a lock a thief failed, the squares in reach, Alt, the shops' 60% and the
     buyback, the two weapons' numbers, a spell's charge floating its count: each FEATURES entry's own *In Wake of
     the Ravager* line;
   - how the mod's items work (who wields them, their spells, the Elvenkind cloak's and boots' 95% and 90%): ITEMS.md
     (l.866-868 and the items' rows); the spell arrows: KITS.md l.516-526 (the old bullet's "shot by a member with
     no preserver class they are plain arrows" was stale: another member is refused them);
   - Shattered Lands' fixes that the sequel shares (most PSP, the walls, the thri-kreen's claws, the gladiator's
     armour, Berserk, Psionic Blast, a held member under Cannot Move): GAME-BUGS.md, each row's last column (l.58,
     l.82, l.99, l.143);
   - the Double Spear's fault told in full, and the items that weighed nothing: GAME-BUGS.md "The sequel's own
     bugs" (l.273 and the weights' row);
   - the dice log's lines there (effects starting and ending, PSP, the kills, the saving throws' modifiers, the
     creation rolls, the THAC0's parts, what T takes): DICE-LOG.md "In Wake of the Ravager" (l.339-346). One
     example line (`Controlled ends on Draxan`) is dropped; the line's kind is there;
   - "six more bytes" on each sheet: RAVAGER.md l.29 and l.139 say the sheet is longer; the bytes are
     DEVELOPMENT-RULES.md's;
   - #403's sentence on what a cloak, boots and a belt add, on the inventory and in the item's box: the same in both
     games, so FEATURES.md l.1315-1317 and PLAYER-GUIDE.md l.1362-1364 have it, and RAVAGER keeps "as in Shattered
     Lands" (l.178-179);
   - DS:15F6h, DS:15F2h and the save's chunks 31 and 30: DEVELOPMENT-SCREENS.md l.261-262.
2. **RAVAGER.md, "Not in the sequel yet"** (1,034 to 1,916 bytes): the history of what was closed is out (it is the
   changelog's); the list is the code's, eight items (1.1, 1.15, 1.16).
3. **PLAYER-GUIDE.md** (141,286 to 138,411; the cuts took 3,619 bytes, and 744 came back for the two races' notes,
   the gap's link, the sequel's line under Hiding in shadows and the bracers in the new items' line on the sequel):
   - "XP stops at the cap" (3,201 to 1,696): three tables to one (l.1057-1075). Each figure of the two left-over
     tables is in it; the "room left" table (every cell was 749,999 less the XP table's entry) is the rule in a
     sentence, with the two fighter examples;
   - "The chance shown before the swing" (3,809 to 3,653): a table of what Tab and the pointer each count
     (l.1310-1324) and two short lists; no fact dropped;
   - picking pockets: "in more detail" folded into the bullets (l.1518-1551), weights in pounds;
   - "Ages" (3,227 to 2,802): the intro no longer says what the bullets say;
   - the highest levels in the sequel: out of the classes' digest (l.319-328), in the one table (l.1080);
   - the sequel's spell lists (l.1828-1853): the preservers' levels 1 to 5 as what differs from Shattered Lands',
     a table for 6 to 9; the priests' as what the sequel has more; the spheres' table whole. Checked by a script
     against both games' lists before and after.
4. **FEATURES.md** (125,714 to 125,719; 325 of it the longer line on the sequel's panel, 1.15, 154 the bracers in
   the new items' line on the sequel and in the icons' line, and 18 the play on Windows in the engine section): the
   intro's defaults are the README's Options table's (l.16-21 link it); the stub "Taking the party to Wake of the
   Ravager" is one sentence of its parent section (l.1150-1152), and RAVAGER.md's section of that name is the home;
   "The engine" moved whole before "Game speed" (l.976), no word changed but a date.
5. **PATCH-NOTES.md** (49,800 to 52,401; 1,538 of it the seven bullets and a clause for #393, #395, #399 and #401
   and their headings' words, and 398 the line for #404 and #407; #403's line is 65 shorter for its tag): the
   sequel's bullets under four group names; four **[Fixed]** bullets (weights, weapons keeping their material, score
   items, the speech) moved from the sequel's features to the sequel's bugs (l.280-283); the glow's line to Graphics
   (l.146); the tags on the Bug Fixes groups.
6. **GAME-BUGS.md** (50,306 to 54,142; the base has the seven rows of #395 and the two of #401): the column; five
   rows and a clause in the transfer's row ([9 Missing](#9-missing)); the two-row table "Not in the tables above"
   gone (the click on a spell's icon is l.162; the script buffer, no bug of either game, is DEVELOPMENT-CONTENT.md
   l.1328-1329 with the sequel's figure).
7. **CHANGELOG.md to CHANGELOG-archive.md**: pull requests #94 to #74 (the releases 2.17.1 to 2.12.1; 156 KB) moved
   whole to the archive's top, headings and anchors as they were. CHANGELOG.md keeps the Unreleased section and
   2.18.0 to 2.19.2. The headers of both files and the release list's links follow. At the round's end the
   Unreleased section got the entries thirteen merges lacked, as a block at its top (l.62-91; 2,918 bytes).
8. **KITS.md and WEAPON-SPECS.md**: the sheet's bytes for the four more weapon specs went to DEVELOPMENT-RULES.md
   l.1692-1695; `weapon-of-choice.png` is shown once (KITS).
9. **DEVELOPMENT-CONTENT.md** (139,341 to 147,007; 3,794 of it are the sequel's new spells, l.890-907, the patches
   of #395 and #401, l.282-300, and the thri-kreen's picture, l.1729-1731, and 997 what #404's and #407's catch-up
   added): the five bullets (83 lines) moved from "The game's spells" (was l.281) to "Magic items' shine and item
   pictures" (l.1530), with an introduction that names their modules, and #392's bullet added. DEVELOPMENT.md's
   module map links the section (l.526, l.598).
10. **ITEMS.md**: the generator's command is DEVELOPMENT.md's (l.210); nothing else moved.
11. **DEVELOPMENT-RULES.md and DEVELOPMENT-KITS.md** (164,072 to 171,820; 74,263 to 75,539): nothing moved. The
    stale statements of 1.17 are replaced where they stood, and the accounts of 2.7, 2.10, 2.13 and 2.16 added
    beside the Shattered Lands text they belong to.
12. **RAVAGER.md, "The mod's gear in the sequel"** (2,737 to 3,722 bytes): Helmine's Net +1, a paragraph at its end
    (l.385-387); the fact's other homes are ITEMS.md l.620 and PATCH-NOTES.md l.207. Before it, the paragraph on the
    sequel's bracers (#404 and #407; l.377-383); that fact's other homes are ITEMS.md l.421-424 and its rows
    (l.668-670, l.681), FEATURES.md l.964, PLAYER-GUIDE.md l.2183-2186 and PATCH-NOTES.md l.206.
13. **RAVAGER.md, "The sequel's own party"** (1,697 to 1,828 bytes): the party's spell slots, one sentence
    (l.107-108); the fact's other homes are GAME-BUGS.md l.244 and PATCH-NOTES.md l.279.
14. **PATCH-NOTES.md, the sequel's thief gear** (#403): the merge set its line at the end of the sequel's section,
    where the four **[Fixed]** bullets of item 5 had stood; it is in the Rules group (l.205), after the spells and
    before Helmine's net.
15. **DEVELOPMENT.md** (60,997 to 64,644): nothing moved. Added where their subject stood: the sequel's starting
    point in "How each part works", how the changelog's archive is kept, the generators' folders, the contributor
    checklist's rule on the game's bugs left alone, and after #410 the tests' command with both games' folders and
    the three variables the list lacked (819 bytes); at the round's end the play on Windows in the page's second
    paragraph (73).
16. **DEVELOPMENT-INTERNALS.md** (75,234 to 76,044): nothing moved. The helpers' figures are replaced where they
    stood (three times, as #403 and #402 changed the builds), and the code in DSCLOG2's tail is a few sentences in
    the paragraph on what the tail holds (l.482-487). The last 69 bytes are the word on the memory file's mapping on
    Windows (l.699-700).
17. **`release-notes/v2.20.0.md`** (12,562 to 17,171): one fact moved, Helmine's net, out of the middle of the
    look's bullet into a bullet of its own (l.29). Eleven bullets added in the groups the notes had, six lines
    changed where they stood, and the closing part rewritten ([its
    section](#the-release-notes-and-the-changelogs-missing-entries)).
18. **README.md, FEATURES.md, DEVELOPMENT.md, DEVELOPMENT-SCREENS.md, DEVELOPMENT-INTERNALS.md**: the play on
    Windows, each where its sentence on what was tried stood (1.23); README.md 65,356 to 65,454,
    DEVELOPMENT-SCREENS.md 146,123 to 146,275.

No page file was renamed or deleted, and no heading that anything links was renamed. The one heading removed is
FEATURES' stub; its one inbound link is fixed (4.5).

## The bug fixes list

GAME-BUGS.md is the list; PATCH-NOTES.md "Bug Fixes" (l.222-283) is its summary; the manual's pages are generated
from both. A bug of the original games belongs there; a bug of the mod itself belongs in the changelog and the
release notes; a bug of Dark Sun Recompiled in that repository's CHANGELOG and STATUS. Every row now names its
game: Shattered Lands' tables in their last column, **In Wake of the Ravager**; the sequel's own bugs (l.233-276)
in theirs, **In Shattered Lands**.

- **#380**, script bugs round two. Both games: in the sequel, two crafts' clocks, the Sorrows' bags and chests and
  19 more typos; in Shattered Lands, 7 more typos. Recorded: GAME-BUGS.md l.260-262, l.255 (75 typos), l.207 (32);
  PATCH-NOTES.md l.271, l.277; CHANGELOG.md l.177; release notes l.25, l.44. Changed: the rows' cells for Shattered
  Lands ("The sequel's alone"; the typos link each other).
- **#382**, EDIT on the creation screen quit the game. Both games; a bug of the mod (the kits' panel), so not in
  GAME-BUGS. Recorded: CHANGELOG.md l.229; release notes l.39. Changed: nothing.
- **#383**, Bloodletter's curse. The sequel. Recorded: GAME-BUGS.md l.263 (new row); ITEMS.md l.598; PATCH-NOTES.md
  l.277; CHANGELOG.md l.175; release notes l.19. Changed: the row added. The changelog labels it "Changed", not
  "Fixed"; it is on the list because the game's record lacks the curse its own clue book gives the sword.
- **#384**, the prime requisite's XP bonus lost at an area change. Both games; a bug of the Loader
  (`dsloader/tracker.py`). Recorded: CHANGELOG.md l.158; release notes l.40. The game's bug it serves is
  GAME-BUGS.md l.128, unchanged. Changed: nothing.
- **#385**, the human Preservers' inventory paintings. Both games; the mod's own art. Recorded: CHANGELOG.md l.247.
  Changed: the gallery page says its sheet is older (`docs/class-outfits/README.md` l.29).
- **#386**, the Journal's last unknown awards. Both games; a feature. Recorded: CHANGELOG.md l.165; release notes
  l.66; RAVAGER.md l.243. Changed: README.md l.472 (47 quests; 43 in the sequel).
- **#388**, the sequel's last eight engine fixes checked in play. The sequel. Recorded: GAME-BUGS.md, those rows'
  last cells (six say "played" now, two were reworded). CHANGELOG.md l.83-87 (this round, at its end). Changed: the
  legend's unused "Not yet" and the patch notes' "still to come" are out.
- **#389**, Kurzak at the slave pens' main door. Shattered Lands alone. Recorded: GAME-BUGS.md l.192; PATCH-NOTES.md
  l.267; CHANGELOG.md l.163; release notes l.41. Changed: nothing.
- **#390**, the sewers played on Dark Sun Recompiled, and the Loader's fix that the Dialogue tab keeps every reply
  there. Both games; a bug of the mod, so not in GAME-BUGS. Recorded: darksun-recompiled `docs/STATUS.md` l.481-503
  (this round). In the mod: CHANGELOG.md l.73-77 and release notes l.64 (this round, at its end).
- **#391**, the release prepared: no fix.
- **#392**, four magic items with no picture. The sequel; a bug of the game's data. Recorded: GAME-BUGS.md l.265
  (new row); PATCH-NOTES.md l.277; ITEMS.md l.552-554; RAVAGER.md l.286-287; CHANGELOG.md l.149; release notes l.28.
- **#393**, Helmine gives a Net +1. The sequel; the mod's own change to her talk, not a bug of the game, so not in
  GAME-BUGS. Recorded: ITEMS.md l.620; CHANGELOG.md l.135; release notes l.29 (a bullet of its own since the round's
  end); RAVAGER.md l.385-387 and PATCH-NOTES.md l.207 (both this round).
- **#394** and **#396**, the trailer's tools: no fix.
- **#395**, seven bugs found from Shattered Lands Enhanced's list. Four in both games (a free attack, a halfling's
  +1 with a sling or a thrown weapon, a creature sent to someone, a talk menu's paging) and three in Shattered Lands
  alone, which the sequel's program has right (Extra Hit Points' renewal, a monster's thri-kreen bite, the recent
  spells' panel). Recorded: GAME-BUGS.md l.86, l.101-103, l.111, l.165-166, each row with its word on the sequel;
  PATCH-NOTES.md l.235, l.246-247, l.263 (this round). CHANGELOG.md l.63-72 and release notes l.42 and l.57 (this
  round, at its end).
- **#397**, the thri-kreen keeps its one painting on the creation screen with no class picked. Both games; the mod's
  own art, no bug of either game. Recorded: FEATURES.md l.1374 and RAVAGER.md l.295 (the merge's own);
  DEVELOPMENT-CONTENT.md l.1729-1731 (this round). CHANGELOG.md l.78-79 and release notes l.48 (this round, at its
  end).
- **#398**, the sequel's inventory drew the thief skills 3 pixels below their abilities, and the age close above
  STR. The sequel; a bug of the mod's helper, so not in GAME-BUGS. Recorded: CHANGELOG.md l.130;
  DEVELOPMENT-RULES.md l.590-591 (this round). No release-notes line, and none wanted: the sequel's panel is new in
  this release.
- **#399**, spell slots on USE at the sequel's start: two fixes. The sequel's own party began with slots spent,
  which is the game's data: the sequel alone (Shattered Lands' party starts with every slot). Recorded: CHANGELOG.md
  l.111; GAME-BUGS.md l.244 (new row), PATCH-NOTES.md l.279 and RAVAGER.md l.107-108 (all this round). And the USE
  screen's lines hid a level a kit empties but WIS fills: both games; a bug of the Loader's own lines, so not in
  GAME-BUGS. Recorded: CHANGELOG.md l.111; DEVELOPMENT-SCREENS.md l.698-704 (this round). Release notes l.26 and
  l.59, one bullet for each fix (this round, at its end).
- **#400**, the trailer's third cut: no fix.
- **#401**, two more bugs found from Shattered Lands Enhanced's list, both in both games: a spell's area was laid
  out with a gap at each square where a creature stood, and View Character's EXP label lost its space. Recorded:
  GAME-BUGS.md l.87 and l.164 (the merge's own rows; the second named the inventory screen, corrected this round);
  PATCH-NOTES.md l.236 and l.263 (this round). CHANGELOG.md l.63-72 and release notes l.57 (this round, at its end).
  By the merge's own log the area fix is read from the code: one cast looked the same with and without it, and the
  sequel's two patches were not played.
- **#402**, a weapon's dice ran into the item box's INFO button. Both games: in the sequel a tall weapon picture
  pushed the box's text down a row, onto INFO's; every carried item's tall picture is now shown small in the box (63
  pictures in each game), and a dice line that would still reach INFO shows the weapon's own dice alone. A bug of
  the mod (the line with a large target's dice is the mod's own), so not in GAME-BUGS and with no patch notes line.
  Recorded: CHANGELOG.md l.119-128; FEATURES.md l.539-540 and PLAYER-GUIDE.md l.2063-2064 (the merge's own);
  DEVELOPMENT-RULES.md l.812-819, DEVELOPMENT-INTERNALS.md l.482-492 and DEVELOPMENT-CONTENT.md l.996 (this round).
  Release notes l.58 (this round, at its end).
- **#403**, thief gear in the sequel: a belt's 5 to picking pockets and opening locks in the game's own rolls, a
  cloak's and boots' 10 on the inventory, the item box's lines, and two of the sequel's own items that do more. The
  sequel; the mod's own rule (Shattered Lands' since 1.1.0) reaching the sequel, no bug of either game, so not in
  GAME-BUGS. Recorded: CHANGELOG.md l.103; RAVAGER.md l.177-180, FEATURES.md l.1322-1323, ITEMS.md l.671 and l.673
  and PATCH-NOTES.md l.205 (the merge's own, the last tagged **[New]** this round); PLAYER-GUIDE.md l.1373-1375 and
  the gap list's eighth item (this round). Release notes l.22 (this round, at its end).
- **#404**, the sequel's bracers made Bracers of Defense: its Bracers +1 and +3 the AC 4 and AC 2 pairs, an AC 8
  pair in two of its shops and, in Shattered Lands, on Kalzith; every pair 3,000 a point of AC. Both games; the
  mod's own choice, no bug of either game, so not in GAME-BUGS. Recorded: CHANGELOG.md l.93-101; ITEMS.md l.210,
  l.370, l.421-424, l.669-670 and the acid table, PLAYER-GUIDE.md l.2165 and l.2253, DEVELOPMENT-CONTENT.md
  l.1136-1152 (the merge's own); RAVAGER.md l.377-383, FEATURES.md l.964, PATCH-NOTES.md l.206, PEOPLE.md l.47-48
  and ITEMS.md l.681 (this round). Release notes l.23, l.43, l.50 and l.93 (this round, at its end).
- **#405**, the thri-kreen portrait's two folded arms restored. Both games; the mod's own art, no bug of either
  game. Recorded: its play log and `reports/thri-kreen-portrait/` alone. CHANGELOG.md l.80-82 (this round, at its
  end); no release-notes line, and none wanted: the painting is new in this release. Changed: nothing; FEATURES' and
  RAVAGER's words on the thri-kreen's one painting hold.
- **#406**, the trailer's fourth cut: no fix.
- **#407**, the sequel's plain Bracer made Bracers of Defense AC 9 on the people who carry it. The sequel; the mod's
  own choice, no bug of either game, so not in GAME-BUGS. Recorded: CHANGELOG.md l.93-101 (#404's entry, reworded by
  the merge); ITEMS.md l.370, l.421-424, l.668 and l.838 and DEVELOPMENT-CONTENT.md l.1136-1152 (the merge's own,
  with this round's corrections kept); RAVAGER.md l.377-383, FEATURES.md l.964, PLAYER-GUIDE.md l.2183-2186 and
  PATCH-NOTES.md l.206 (this round). No play log. Release notes l.23 (this round, at its end). One case is left open
  in the code (Open for the owner, 9).
- **#408**, the online manual's workflow in two jobs: no fix of either game or of the mod. No page changed.
  CHANGELOG.md l.88-90 (this round, at its end).
- **#409**, the trailer's fifth cut: no fix.
- **#410**, the tests in CI with both games' files: no fix. Recorded: DEVELOPMENT.md l.278-283 (the merge's own) and
  l.147, l.238-246, l.269-274 and l.336-342 (this round). CHANGELOG.md l.88-90 (this round, at its end).
- **darksun-recompiled #27**, the hang on PLEASE WAIT going down into the sewers. Shattered Lands, on that
  program; its own bug. Recorded: its CHANGELOG.md l.130-135 and `docs/STATUS.md` l.481-503 (both this round).
- **darksun-recompiled #30**, the palette's 6-bit values to 8 bits as DOSBox does. Both games, on that program.
  Recorded: its CHANGELOG.md l.136-138 and `docs/STATUS.md` l.86-90 (both this round).
- **darksun-recompiled #31**, Shattered Lands with the mod quit with "Stack overflow!" at the cahulaks' tangle: the
  mod's helper comes back from one routine by a jump through a register, which the lifted program took for a return
  elsewhere. Shattered Lands with the mod, on that program; its own bug. Recorded: its CHANGELOG.md l.139-144 and
  `docs/STATUS.md` l.504-512 (both this round).

Beyond those merges, every entry labelled Fixed in the changelog's Unreleased section was read against the page:
each fix of a bug of the original games has its row, but the three added here (the click on a spell's icon, Cilla's
figure, Dragonsbane's material). The mod's own bugs (#363, #373, #377, the mouse wheel) are rightly not on it. The
trailer's five merges (#394, #396, #400, #406, #409) have one line between them (CHANGELOG.md l.91).

## The new icons (#392)

Checked after the rebase onto d1cf2dce:

- **The four pictures**, opened beside their neighbours: `wotr-net-plus1.png` (30 by 28),
  `wotr-metal-dagger-plus1.png` and `-plus2.png` (20 by 20, as the stone daggers'), `wotr-darts-plus1.png` (34 by
  32). Each is RGBA at twice the icon's size, as the folder's others, on its own row (ITEMS.md l.565, l.566, l.610,
  l.620), and the same bytes as a fresh run of the generator. Nothing points at a missing or older picture.
- **Counts**: `ravicons.SWAPS` holds 65 and the art file 12. The player pages say "62 … and 11 redrawn" of the
  pictures changed in place and name the pictureless items beside that (ITEMS.md l.550-554, PATCH-NOTES.md l.214
  and l.277, RAVAGER.md l.286-287), which is right. Wrong and FIXED: DEVELOPMENT-CONTENT.md and two module
  headers (1.8).
- **The glow's colour** against the owner's rule: the Metal Dagger +1 fire and +2 violet are the colours of the
  sequel's own stone Dagger +1 and +2, whose look they copy (`ravobjects.PICTURELESS`), not a default; Darts +1 is
  green in both games; the Net +1, which Shattered Lands has not, has violet knots. Judged to keep the rule. The
  +1 dagger's fire is the one to look at if "no fire by default" is read strictly.
- **The net**: every mention agrees (PATCH-NOTES.md l.124; WEAPON-SPECS.md l.36 and l.312; DEVELOPMENT-RULES.md;
  ITEMS.md l.620): not in Shattered Lands, in the sequel as the Net +1, no weapon spec in either. Its row matches
  the type's record (no damage, thrown) and #392's play log. Wrong and FIXED: the Rock in the same sentence (1.6).
- **Missing and added**: the row in GAME-BUGS (l.265) and the patch notes' words (l.277); the Crystal Rod's icon in
  ITEMS (l.692), since it is the fifth of the kind; RAVAGER's bullet (l.286-287); the contributor section
  (DEVELOPMENT-CONTENT.md l.1587-1599); a dated word in `reports/ravager-item-icons/README.md`.
- **Screenshots**: no top-level picture shows these four items. `ravager-shop-panel.png`'s sequel panel predates
  the swaps (10 Screenshots).
- **#385's paintings**: no page describes the old ones in words. The gallery sheet shows them as they were on 27
  November: dated in place (1.14).
- **Code question**: Darts +1 (Open for the owner, 3).
- **After #404**: the three bracers pictures this round had regenerated were drawn anew by that merge, with one new
  picture for the AC 8 pair (`bracers-of-defense-ac-8.png`). A fresh run of the generator on the Loader's copies at
  that head gave all 283 committed pictures byte for byte (175 of Shattered Lands, 108 of the sequel). It also made
  three that no page shows, which are rightly not committed (`tests/test_docicons.py` refuses a picture no page
  uses): `burning-arrows.png`, `great-axe.png` and the new `leather-bracer.png` (the sequel's plain Bracer as
  Shattered Lands' palette draws it; the page shows the sequel's own, `wotr-bracers.png`). `ravicons.SWAPS` still
  held 65: the three bracers' swaps changed their source, not their number.
- **After #407**: the merge drew the sequel's plain Bracer once more, as the AC 9 pair's plain hide bands
  (`wotr-bracers.png`), and the Loader's own picture changed its name (`icons.ICONS`' "Bracers of Defense AC 9" for
  "Leather Bracer"). A fresh run at the final head gives all 283 committed pictures byte for byte again; the three
  it makes that no page shows are `bracers-of-defense-ac-9.png` (the page shows the sequel's, `wotr-bracers.png`),
  `burning-arrows.png` and `great-axe.png`. `ravicons.SWAPS` holds 65 still.

## The merges that came in during the round

Eighteen pull requests were merged while the round ran, #393 to #410, and the branch was rebased onto each new head
(beec5f92, 3490b8be, fd7760f1, e4271a14, d940a282, 13111644, 8d7cc4ae, fab30f6f). What they changed in the pages and
the playtest guides was read in full (of their new play logs, #399's, #401's, #402's, #403's, #404's and #405's
alone), and the pages they did not touch were caught up. #411 was open at the last fetch and is not in the branch's
base.

- **#393, Helmine gives a Net +1.** The sequel; the mod's own change to her talk (`ravscripts`' `helmine_net`), so
  no bug row. It was in ITEMS.md l.620, the changelog (l.135) and the release notes (a clause in the look's bullet
  then; l.29 now). Added: RAVAGER.md l.385-387, PATCH-NOTES.md l.207, DEVELOPMENT.md l.592.
- **#394 and #396, the trailer's tools.** `playtest/` only. `playtest/trailer/README.md` l.19 named the film file
  CIN.GFF where PLAYTESTING.md has `CINE.GFF`, the file's name: FIXED. `playtest/TOOLS.md` says it lists every tool
  in `playtest/` but lists the top folder's alone, so the trailer's seven were not to be found from it: its first
  paragraph now points to the trailer's page and to the VGA test programs' (`playtest/tools_index.py` writes it).
  The trailer's page says the finished video is kept out of the repository, and links nothing outside it.
- **#395, seven bugs found from Shattered Lands Enhanced's list.** GAME-BUGS.md has a row for each, every one with
  its word on the sequel, and each word agrees with `gamepatch.PATCHES` and `ravager.PATCHES`: Extra Hit Points'
  renewal (l.86; Shattered Lands alone), a free attack (l.101; both), a halfling's +1 (l.102; both), a monster's
  thri-kreen bite (l.103; Shattered Lands alone), a creature sent to someone (l.111; both), the recent spells' panel
  (l.165; Shattered Lands alone), a talk menu's paging (l.166; both). They were nowhere else. Added: PATCH-NOTES.md
  l.235, l.246-247 and l.263, and its three group headings' exceptions; the race table (PLAYER-GUIDE.md l.171) and
  the dice log page (DICE-LOG.md l.72) for the halfling's +1, a rule a player meets; GAME-BUGS.md l.10-13 and the
  root README's credits (l.84-88) for where the seven came from; DEVELOPMENT-CONTENT.md l.282-300 for the patches.
  The merge's report, `reports/enhanced-kept-bugs-2026-11-29.md`, was read in full: its counts added up (4, 8, 19, 5
  and 1 made its 37 entries; #401 changed the last two), and its one outside link is to that project's repository
  (not opened here).
- **Found on the way:** the bite's row names a rule no player page had (ranked 2.9).
- **Left alone:** the free attack. `origin/claude/attacks-of-opportunity` (not merged) changes how free attacks work
  in Shattered Lands, so the rule's place in the guide and in HOW-THE-GAME-WORKS is that thread's to write, and
  GAME-BUGS.md l.101 and PATCH-NOTES.md l.247 will want reading again when it merges.
- **#397, the thri-kreen's painting with no class picked.** Both games; the mod's own art. The merge changed
  FEATURES.md l.1374, RAVAGER.md l.295 and PLAYTESTING.md itself, each right against `dsloader/inventoryart.py` and
  its test. DEVELOPMENT-CONTENT.md still said the class-less picture is the stock painting for every figure: FIXED
  (l.1729-1731). No picture of the docs shows that screen with a thri-kreen. The merge had no changelog entry
  (CHANGELOG.md l.78-79 now).
- **#398, the sequel's thief skills line up.** The sequel; the mod's helper drew PICK to CLMB 3 pixels below STR to
  CHR, and the age close above STR. A bug of the mod, in the changelog and rightly not in GAME-BUGS.
  DEVELOPMENT-RULES.md gave the age's row as 2Dh: FIXED (l.590-591; it is Shattered Lands' 2Bh). DSCLOG2.EXE is
  80,720 bytes as before, and DEVELOPMENT-INTERNALS' figures hold (`tests/test_dsclog2_room.py`). No picture of the
  docs shows the sequel's inventory panel.
- **#399, spell slots on USE at the sequel's start.** Two fixes in one entry. The sequel's own data starts its party
  with spell slots spent, and the Loader now fills them when it fits the party to the rules. No player page said so:
  RAVAGER.md l.107-108, a row in GAME-BUGS.md (l.244) and a line in PATCH-NOTES.md (l.279) are added (the row is a
  question for the owner, above). And the USE screen's lines left out a level a kit empties but WIS fills, in both
  games: the Loader's own bug, and DEVELOPMENT-SCREENS.md l.698-704 has the new rule. Looking for where the
  contributor pages tell of the sequel's own party found that none did (ranked 2.10): DEVELOPMENT-RULES.md
  l.2077-2094.
- **#400, the trailer's third cut.** `playtest/trailer/` only; the one row its README changed was read.
- **#401, spell areas over creatures and the EXP line.** Two more bugs of the Enhanced list, fixed in both games
  (`area_over_figures`, `label_end`), each with its row in GAME-BUGS.md (l.87, l.164) and nothing else. Added:
  PATCH-NOTES.md l.236 and l.263; "nine" for "seven" in GAME-BUGS.md l.10-13, the root README's credits and
  DEVELOPMENT-CONTENT.md l.282-300. Wrong and FIXED: the EXP row's screen (ranked 1.19) and FEATURES' example
  (l.1562). The merge also wrote a section of the game's bugs left alone into DEVELOPMENT-INTERNALS.md (l.1033 on)
  and a rule on it into CLAUDE.md; the section's link is relative now and DEVELOPMENT.md's contributor checklist has
  the rule (l.640-642). The merge's report (`reports/enhanced-kept-bugs-2026-11-29.md`) was read again: its counts
  are 4, 8, 19, 4 and 2 now. `docs/view-character.png` shows the line without the space. The merge had no changelog
  entry (CHANGELOG.md l.63-72 now).
- **#403, thief gear in the sequel.** The sequel; the mod's own gear rule, which the sequel lacked in the game's own
  rolls, on the panel and in the item boxes (the owner found it; the gap list here did not have it). The merge wrote
  RAVAGER, FEATURES' hiding entry, two rows of ITEMS, a patch notes line, a research paragraph and a play log, each
  right against DSCLOG2's `THIEF GEAR`, `ravager.py`'s four numbers and `tests/test_ravthiefgear.py`. Wrong and
  FIXED: the marker lines of an unresolved conflict left in `playtest/logs/README.md` (4.9; #404's merge mended them
  upstream too); the patch notes line's tag, **[Fixed]** (**[New]** now, l.205; Open for the owner, 8); FEATURES'
  line on the sequel's panel and the gap list's eighth item, which still said gear is left out of the thief skills
  (1.15); DEVELOPMENT-INTERNALS' figures for DSCLOG2, which the merge made 81,216 bytes with its segment at the room
  test's margin exactly (1.10); DEVELOPMENT-SCREENS.md l.611-616. Added: the guide's line under Hiding in shadows
  (PLAYER-GUIDE.md l.1373-1375) and the contributor account (DEVELOPMENT-RULES.md l.2211-2226; 2.13). Reworded:
  ITEMS' two cells (l.671, l.673). In RAVAGER the merge's sentence met this round's cut of "The mod in the sequel":
  what is the same in both games is left to FEATURES and the guide, and the two items that differ stay (l.177-180).
- **#404, the sequel's bracers made Bracers of Defense.** Both games; the mod's own choice. The sequel's Bracers +1
  and +3 (leather arm armour for preservers alone) are the mod's Bracers of Defense AC 4 and AC 2
  (`ravager.bracers_objects`), its Armorer and one Salesperson sell an AC 8 pair in place of the plain leather one
  (`ravgear.REPLACED`, with the new items' switch and Shattered Lands' folder), Kalzith wears and sells that pair in
  a new game of Shattered Lands (`kalzith.gear`), and every pair costs 3,000 a point of AC
  (`worldgear.bracers_price`; 5,000 before). The merge wrote ITEMS, the guide's two lists, a contributor paragraph,
  a playtest recipe and a play log, each right against the code and `tests/test_ravager.py`, `test_ravgear.py`,
  `test_kalzith.py`, `test_worldgear.py` and `test_shopstock.py` (run here). Wrong and FIXED: the colours sentence
  (ranked 1.20); four pairs for five in ITEMS, FEATURES and DEVELOPMENT-CONTENT; "none" for "—" and "the
  Salesperson" in ITEMS; Raenika's row. Added (2.14): RAVAGER's paragraph, FEATURES' and the guide's lines on the
  sequel, the patch notes' line, Kalzith's goods in PEOPLE, the AC 8 pair's row in ITEMS, the contributor page's
  saved-game side, log and tests. No stale "5,000 a point" was left in any page. The merge's three sequel pictures
  and its new one are the generator's ([the new icons](#the-new-icons-392)). Two pictures of PEOPLE show Kalzith's
  goods without the pair (10 Screenshots). One code question came of it (Open for the owner, 9).
- **#405, the thri-kreen portrait's folded arms.** Both games; the mod's own art
  (`dsloader/inventory-garments.zip`). It changed one line of PLAYTESTING.md, the logs' index and a play log, and
  added three pictures under `reports/thri-kreen-portrait/`, which the log links. No page describes the old arms,
  and no picture of the docs shows the thri-kreen's painting (the galleries under `docs/class-outfits` are the map
  figures'). The merge had no changelog entry (CHANGELOG.md l.80-82 now).
- **#406, the trailer's fourth cut.** `playtest/trailer/` and its play log only; no page text changed.
- **#402, the item box's dice kept clear of INFO.** Both games; the mod's own bug. In the sequel a tall weapon
  picture pushed the box's text down a row, so the mod's line with both dice ran into the INFO button. The merge
  shows every carried item's tall picture small in the box (63 pictures in each game: `icons.BOX_TALL`,
  `ravager.BOX_TALL`; DSCLOG2's `BOX_PICS`), makes the box's line before the game draws it (`SIZE_PRE` in both
  helpers; `SIZE_LINE`'s redraw is gone) and cuts a line that would still reach INFO to the weapon's own dice
  (`BOX_FIT`). It wrote FEATURES' and the guide's clause, a playtest recipe and a play log, each right against the
  code. Wrong and FIXED: the copies' numbers in DEVELOPMENT-CONTENT (1.21); both helpers' figures in
  DEVELOPMENT-INTERNALS, with the memory map's row (1.10). Added: how the sequel's box line is made (2.16), and that
  DSCLOG2's tail holds code (2.15). No picture of the docs shows a box the merge changed. It has its changelog entry
  and, rightly, no patch notes line.
- **#407, the sequel's plain Bracer is Bracers of Defense AC 9.** The sequel; the mod's own choice, and the answer
  to this round's question on who was to wear its leather bracers. The merge changed `ravager.bracers_objects` (the
  eight objects its people carry: plus 1, 3,000), the pictures (`icons.ICONS`, `ravicons.SWAPS`,
  `wotr-bracers.png`), #404's changelog entry, ITEMS and a contributor paragraph, each right against the code and
  `tests/test_ravager.py` and `test_ravicons.py` (run here). The rebase met this round's catch-up of #404 in ITEMS
  and DEVELOPMENT-CONTENT: the merge's facts were taken and the earlier corrections kept. Wrong and FIXED: the
  colours sentence again (1.20), "its magic bracers", "the Salesperson", "none" for "—". Added: AC 9 in RAVAGER's
  paragraph, FEATURES' and the guide's lines, the patch notes' line and the icons report's dated word. One case is
  left open in the code (Open for the owner, 9), and the merge has no play log.
- **#408, the online manual's workflow in two jobs.** `.github/workflows/pages.yml` only; DEVELOPMENT.md's words on
  the online manual hold.
- **#409, the trailer's fifth cut.** `playtest/trailer/spec.json` and its play log only. The log notes two figures
  on one square in Reyhan's inn, passed to a thread of its own (`claude/party-spread-free-squares`, not merged).
- **#410, the tests in CI with both games' files.** `tests.yml` has a `game-files` job on Linux that unpacks the
  owner's installers from the private repository with a secret and runs the suite with six variables set; it skips,
  passing, without the secret, and its script says that nothing it unpacks may go into an artifact or the log. The
  merge wrote DEVELOPMENT.md's paragraph on the workflow and CLAUDE.md's rule. Wrong and FIXED: the release list's
  step 3 and the folders table (1.22), two test docstrings. Added: the tests' command and the three variables
  (2.17).
- **In the release thread's two files:** #395, #397, #401 and #405 had no changelog entry; #390, #395, #397, #399,
  #401, #402, #403, #404 and #407 had no line in the release notes (#398 and #405 want none); the notes' Helmine
  clause sat inside the "Shattered Lands' look" bullet; "Stalker Cloak". All done at the round's end, when the files
  were handed over ([the release notes](#the-release-notes-and-the-changelogs-missing-entries)).

## The release notes and the changelog's missing entries

The 2.20.0 thread finished and merged while the round ran, and the owner found its "what's new" page behind the
merges. `release-notes/v2.20.0.md` (that page's twin in the repository) and the changelog's Unreleased section were
handed to this round at its end. The notes were read line by line against today's Unreleased entries and against the
pages (12,562 bytes to 17,171). The line numbers here are the notes' own, after the edits.

**Added to the notes**, each with the pull request it comes from:

- l.22, Wake of the Ravager: "Thief gear as in Shattered Lands" (#403).
- l.23, Wake of the Ravager: "The sequel's bracers are Bracers of Defense" (#404, and #407 for the plain pairs' AC
  9).
- l.26, Wake of the Ravager: "The sequel's own party starts with every spell slot" (#399).
- l.29, Wake of the Ravager: "Helmine gives a Net +1" (#393), a bullet of its own for what was a clause in the
  middle of the look's bullet.
- l.42, Shattered Lands: "Three more of the game's bugs fixed", the three found from Shattered Lands Enhanced's list
  that the sequel never had (#395).
- l.43, Shattered Lands: "Kalzith wears and sells Bracers of Defense AC 8" (#404).
- l.50, both games: "Bracers of Defense cost 3,000 a point of AC" (#404).
- l.57, both games: "Six more bugs of the original games fixed", the six of that list fixed in both games (#395's
  four and #401's two).
- l.58, both games: "The item box's text stays clear of its INFO button" (#402).
- l.59, both games: "The USE screen's spell lines" (#399).
- l.64, the Loader: "The Dialogue tab keeps every reply you choose" on Dark Sun Recompiled (#390).

**Changed in the notes:**

- l.28, "Shattered Lands' look": "pictures for four magic items the game left without one (the Net +1, two metal
  daggers and Darts +1)" is "pictures for the five items the game left without one (the Crystal Rod, the Net +1, the
  Metal Dagger +1 and +2 and Darts +1)", as the patch notes count them (#392, and the rod's mend before it).
  Helmine's clause is out of the bullet, with its "Stalker Cloak".
- l.44: "32 more typos fixed." is "32 typos fixed in the game's text." None of the 32 was in 2.19.2
  (`scriptfixes.TEXT_FIXES` is not in that tag), and "more" read only against the sequel's 75 above (#380 and the
  typo rounds before it).
- l.48, the inventory's painting: "(306 pictures, and Cilla's)" has "a thri-kreen has one painting for all its
  builds", and the creation screen's sentence says a thri-kreen keeps it with no class picked (#397).
- l.49: "the four Bracers of Defense have redrawn icons" is "each tier of Bracers of Defense" (six after #404 and
  #407).
- l.63, Dark Sun Recompiled: "Its releases build the game from your own copy on first start." is "Its releases carry
  none of the game: they build it from your own copy at the first start, which takes a few minutes, once.", the
  wording both repositories use (ranked 1.11).
- l.93, "Your saved games": one sentence more, what a saved game gets of the bracers, in the words of #404's
  changelog entry (the AC 8 pair in the sequel's two shops beside their plain pair; Kalzith's pair in a new game of
  Shattered Lands).

Nothing was taken out but the words replaced above and in the closing part. Checked and left: the sequel's 75 typos,
the 306 paintings and Cilla's, the 62 item pictures and 11 redrawn, the quests (47 and 43) and the sequel's cap of
5,625,000 XP are the pages' and the code's. #398 (the sequel's thief skills in line) and #405 (the thri-kreen's
folded arms) mend what is new in this release and want no line; #388, #408 to #410 and the trailer's merges change
nothing a player sees.

**The closing part**, "What was checked, and what was not" (l.78-88), was made true today:

- The tests. "All 3,674 tests pass with both games' files" counted an earlier head. 3,705 are collected at this one,
  and with both games' files one fails: `tests/test_ravitems.py`'s `GameTests.test_trap_user_every_item` holds a
  list of the Loader's steps that lacks #402's `box_pictures`. The branch touches neither that test nor the code it
  runs, and pull request #411 (open) mends the line. The notes say so (l.80), and that the tests which need no game
  files pass on Windows too, on GitHub's machines. Once #411 is merged the sentence can read "All 3,705 tests pass
  with both games' files (the window's too), and both games' patched copies are made with no problem" again.
- The plays. "on the final build" is out: the release's play (#391) came before the last twenty pull requests (#390,
  #392 to #410). The notes say that, and a new bullet (l.87) names what of those is checked by the tests and in the
  games' data and code but was not played, from each merge's own play log: the sequel's bracers on its people and in
  its two shops (#404, #407), the sequel's own lock and climbing rolls with a belt or the Gloves +3 (#403), three of
  the four new item pictures (#392: the Net +1's was seen), Helmine handing over her net at the nest (#393: her
  talk's new lines were run from another talk), the sequel's side of the spell areas and of the EXP line (#401), and
  most of the nine fixes found from the Enhanced list (a talk menu's paging and the EXP line were seen).
- Dark Sun Recompiled on Windows. "how long its first start's build takes there is not measured" is replaced by a
  paragraph (l.82) with what another thread measured today on GitHub's Windows machines, from the release zip: 2 to
  3.7 minutes for the first start's build with GCC (8 seconds with TinyCC), then 121,900 timer polls a second with
  GCC and 41,000 with TinyCC, against 103,500 and 36,700 on Linux. The figures reached this round through the lead;
  that thread's pull request (darksun-recompiled #29) is open and was not read here, so they are given as measured,
  not as merged pages ([unverified](#unverified)). The bullet that stays says nobody has played it there (l.86).
- Windows. The bullet read: "Windows itself. Every check was on Linux. On Windows, Shattered Lands was seen to start
  with its music under the bundled DOSBox-X, but a fuller play there is not confirmed yet. macOS has not been
  tried." The owner's answer of 29 November: "Dosbox-x works fine with Shattered Lands", played on a Windows
  computer under the DOSBox-X that comes with the mod. It reads now (l.85): "Wake of the Ravager on Windows, and
  macOS. The plays in the logs were on Linux. On Windows, Shattered Lands was played under the bundled DOSBox-X by
  the mod's owner on 29 November, and works; Wake of the Ravager is not confirmed there yet. macOS has not been
  tried." The answer did not name the sequel, so nothing is claimed of it.
- The sequel's gaps (l.88). This round was told that the sequel's gap list is empty, and to say so in the fewest
  words. RAVAGER.md's "Not in the sequel yet" has eight items in this branch (ranked 1.1; Open for the owner, 1), so
  the notes say instead that Wake of the Ravager "still lacks a few small things the mod does in Shattered Lands,
  after DUAL, at EDIT, in the weapon window and in the inventory's numbers", and link the list. If the owner accepts
  the eight as they are, or the helper gets them, the bullet goes or says so.

**The play on Windows in the pages.** Five more places said what the notes had said, or less (ranked 1.23):
README.md l.806-809 (the known issue was headed "DOSBox-X on Windows and macOS is still being tried"), FEATURES.md
l.1033-1034 ("On Windows it has started … a fuller play there is under way"), DEVELOPMENT.md l.24-26,
DEVELOPMENT-SCREENS.md l.2039-2042 and DEVELOPMENT-INTERNALS.md l.699-700 ("untested"). The two player pages now say
that Shattered Lands has been played on Windows under the DOSBox-X that comes with the mod and works, that Wake of
the Ravager is not confirmed there, and that nothing has been run on macOS, with no date and no name; the
contributor pages give the date and the owner's words. The manual's pages made from the README and FEATURES follow.
Looked at and left: PATCH-NOTES.md says only that DOSBox-X comes with the mod on Windows (l.168); the playtest
guides, the Loader's own text, the start files and darksun-recompiled say nothing of what was tried there;
DEVELOPMENT-SCREENS.md l.2056 keeps its "untried" for the configuration's code page, which the answer does not
settle; the changelog's dated entries, the play logs and the older release notes are history.

**The changelog's Unreleased section** has a block at its top, "Entries missing from this section until now"
(CHANGELOG.md l.62-91), each in short: the nine bugs found from Shattered Lands Enhanced's list (#395, #401), the
Dialogue tab on Dark Sun Recompiled (#390), the thri-kreen's painting with no class picked (#397) and its folded
arms (#405), the sequel's last eight engine fixes checked (#388), the tests in CI and the online manual's workflow
(#410, #408), and the trailer's tools and cuts in one line (#394, #396, #400, #406, #409). Two words of today's
entries were put right: "a Salesperson" (l.96, #404's entry) and "Stalkercloak" (l.137, #393's). This review's own
entry is not in the section; its text went to the lead with the report.

## Dark Sun Recompiled

Its own repository, two commits on `claude/docs-review-round-seven` (CHANGELOG.md 8,584 to 12,178 bytes;
`docs/STATUS.md` 38,211 to 41,220; `docs/PLAYING.md` 22,891 to 23,361; README.md, `docs/TEST-SESSION.md`,
`docs/PLAN.md` a few lines each).

- Wrong, FIXED. CHANGELOG.md said "Not yet working: the sequel's LOAD SAVED GAME window with 374's page buttons";
  #26 and the mod's #377 mended it (l.86-96).
- Missing, FIXED. No changelog entry for #19 (the helpers' moved selectors and their entry lists), #20 (a picker
  window of its own, the Obsidian Edition buttons that start through the mod's Loader, one XMS pool), #22 (entry
  lists after the mod's #368), #26, #27 (the sewers) and #30 (the palette): l.44-54, l.86-96, l.122-138.
  `docs/STATUS.md`: the picture check against DOSBox (l.86-90), "Into the sewers" (l.481-503), the sequel's message
  box, save pages and LOAD window (l.605-614). After #31 came in (a jump through a register in the mod's helper,
  which quit Shattered Lands with the mod at the cahulaks' tangle): CHANGELOG.md l.139-144 and `docs/STATUS.md`
  l.504-512, written from the commit and the comment in `tools/lift.py`.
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

## Left for the release

The changelog's Unreleased section and the release notes were the 2.20.0 thread's while most of the round ran, and
this list was written for that thread. Both files came to this round at its end, and what the list asked of them is
done ([the release notes](#the-release-notes-and-the-changelogs-missing-entries)). What is left:

1. **#411** (open). One test fails with both games' files until it is merged (`tests/test_ravitems.py`,
   `GameTests.test_trap_user_every_item`: its list of the Loader's steps lacks #402's `box_pictures`). The release
   notes say so (l.80); once it is merged their sentence can read "All 3,705 tests pass with both games' files (the
   window's too), and both games' patched copies are made with no problem."
2. **The owner's online copy of the notes** is not in the repository. It wants the lines of
   `release-notes/v2.20.0.md` listed [above](#the-release-notes-and-the-changelogs-missing-entries); the lead
   mirrors them.
3. **The sequel's gap list** (Open for the owner, 1). The release notes' last bullet says the sequel still lacks a
   few small things and links RAVAGER's list of eight. If the owner accepts them, or the helper gets them, the
   bullet and the list change together.
4. **Pictures to take again**, each of which wants a play (none is on DEVELOPMENT.md's retake list):
   `view-character.png` (the EXP line without the space #401 gave it), `kalzith.png` and `kalzith-body.png` (his
   goods without the Bracers of Defense AC 8), `dicelog-readable.png` (the Tab line without the chance),
   `squares-in-reach.png` (taken before the outfit colour rounds; the list's sentence should say whether it was
   judged current), `semyon-escape.png` (to look at), `ravager-shop-panel.png`'s sequel panel (its icons).
5. **Not played** (the release notes name them, l.85-87): the sequel's bracers on its people and in its two shops, a
   belt's and the Gloves +3's bonus in the sequel's own lock and climbing rolls, the Metal Dagger +1's and +2's and
   Darts +1's new pictures, Helmine's gift at her nest, the sequel's side of the spell areas and the EXP line, most
   of the nine fixes found from the Enhanced list; Wake of the Ravager on Windows, anything on macOS, and Dark Sun
   Recompiled on Windows in a person's hands.
6. **When `claude/attacks-of-opportunity` merges**: the free attack's row (GAME-BUGS.md l.101), the patch notes'
   line (l.247) and the release notes' "Six more bugs" bullet (l.57) should be read together, and the rule wants a
   place in the guide.
7. **Dark Sun Recompiled's speed on Windows** is in the release notes as measured (l.82) while its pull request
   (darksun-recompiled #29) is open. When it merges, the notes' figures should be read against its pages.
8. **CHANGELOG.md's release list**: 2.17.1 and older link the archive, so adding 2.20.0's line may conflict by a
   line; DEVELOPMENT.md has a paragraph after the release steps on how the archive is kept (l.364-369).
9. **This review's changelog entry** is not in the Unreleased section (the lead has its text, one for each
   repository). The entry for #392 (CHANGELOG.md l.149) does not say that the Crystal Rod's row has its icon; this
   review's entry does.
10. **The patch notes' tags** for #403 (**[New]**) and for #404 with #407 (**[Changed]**) are this round's (Open for
    the owner, 8 and 10). The release notes file neither as a fix, and should follow whichever the owner keeps.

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
- `docs/items`: 283 pictures the same as a fresh run at the final head (#404's four and #407's one among them).
- Round six's open items: its code question is closed by #381; the generator's two faults and its structural
  proposals are done here, but DICE-LOG's fold (a smaller cut is proposed) and a page for the sequel's internals (a
  starting point in DEVELOPMENT.md instead); DSCLOG2's segment had 2,208 bytes free, 160 past its room test's 2 KB,
  as round six said, until #403 took the 160; #402 then put two routines in the tail, and it has 48 to spare (1.10).
- The merges #393 to #410 have [a section of their own](#the-merges-that-came-in-during-the-round).
- The merges #375 to #392: each user-visible change is in the pages that should say it (the second member with
  the same figure, the hair, Sunstroke, the cahulaks' sparing, the chatkcha's throws; the short notices; the
  page buttons; the Recompiled note and the greyed engine choices; faster starts and `PREPCACHE.JSON`; the
  Journal's counts; Kurzak; the net and the four pictures).

## Unverified

- The sequel's gaps in a game (1.1, 1.15, 1.16). The first six are read from DSCLOG2's code and its own comments.
  The seventh is proven only in the emulator, on the helper's equip test alone. The eighth is from the helper's
  code, the Loader's list and a play of 20 November, and as #403 left it from that merge's code and play log; not
  seen today. The plays that would settle them: DUAL a kitted human into a warrior class and look for the weapon
  window; DUAL into a cleric as an Elementalist and look for the second sphere's menu; EDIT a kitted character's
  class away and back; make a fighter specialized in the long sword a psionicist, level it past its fighter level
  and hand it a long sword; read the inventory panel's THAC0 with and without a +1 weapon in hand.
- The rest's cures in the sequel (Open for the owner, 2) in a game of today: from the code and a play log of 22
  November.
- The four contributor accounts added (2.7): from comments, docstrings and the tests' names.
- A thri-kreen's bite (2.9) in a game: from both programs' code and the two powers' records. Whether a large
  creature is immune to it was not read.
- The seven fixes of #395 as GAME-BUGS words them: held against the patches' own comments and the merge's report,
  not read again in the programs (but the bite's routine, in both).
- The sequel's opening party's spent slots (#399): from the merge's play log of a new game, not read from the
  sequel's files and not seen here. That Shattered Lands' party starts with every slot is from a comment in the
  Loader's code (`defaultparty._add_slots`).
- The contributor paragraph on the sequel's own party (2.10): from `defaultparty.py`, `kits.py` and `ravlog.py` and
  their comments, and the two play logs it links. DSCLOG2's `OWN_DRUID`, `OWN_LIGHT` and `EF_OWN_LINES` were found
  by name, not read through.
- The two fixes of #401: taken from the merge's rows, report and log. By that log one cast looked and saved the same
  with and without the area fix, whose effect on a lasting area's later rounds and on walls is read from the code,
  and the sequel's two patches were not played. Neither was read again in the programs here.
- The sequel's thief gear (#403): from the merge's code, its tests (run here) and its play log, which saw the panel
  and the item boxes (two of its five pictures were opened). By that log the game's own lock and climb rolls with a
  belt or the gloves were not played. The contributor paragraph (2.13) is written from DSCLOG2's routines and their
  comments.
- The sequel's bracers (#404): from the merge's code, its tests (run here) and its play log. By that log Kalzith's
  pair was bought in Shattered Lands, and in the sequel an AC 8 pair made by a memory edit was worn (the two shops
  are far from any save); the sequel's Bracers +1 and +3 as Bracers of Defense were read from the Loader's built
  copy, not worn. That a game saved before keeps the magic bracers it holds as the sequel's own, in the new pictures
  (RAVAGER.md l.382-383), is read from the code, not played. #407's AC 9 pair: from the merge's code and tests and
  the Loader's built copy (eight objects, each plus 1 and 3,000); the merge has no play log, and the pair was not
  worn in a game.
- The two shops' leather Bracer with the new items off or with no Shattered Lands folder (Open for the owner, 9):
  read from the item records of three built copies, not seen in a shop. Who can wear a leather pair with the mod was
  run in the emulator before #407 (DSCLOG2's `CLASS_FORBIDS`, ten sheets), not tried in a game.
- What was written here after #402: the sequel's box line (2.16) from DSCLOG2's routine and comments, the Loader's
  patch, `tests/test_ravsizeline.py` (run here) and the merge's play log, whose three pictures were not opened; the
  code in DSCLOG2's tail (2.15) from the file's own comment and the build's map.
- Which tests each variable feeds (2.17): from runs of the suite with none, two and six variables set and the tests'
  own skip messages, not from a reading of each test.
- `reports/enhanced-kept-bugs-2026-11-29.md`'s outside link was not opened: whether that repository holds anything
  of the game was not looked at.
- Reflected Image's icon on the sequel's Effects screen and the USE screen's hover cost (Open for the owner, 5):
  from one comment and one play log. Whether Shattered Lands' USE screen shows a kit's cost was not checked.
- The rest of `playtest/RESEARCH-RAVAGER-RECORDS.md` l.361-363's "Not ported" (armour and effects in read languages;
  a preserver-thief Shinobi) was left as it stood, unchecked.
- The Tarrasque's two halves' place beside each other.
- Whether `squares-in-reach.png` and `semyon-escape.png` show dated figures, and the sequel shop panel's icons in a
  game of today (a retake would settle each).
- The four new icons in a game: only the net was played (#392's own log).
- Whether the large pixel differences of the human inventory paintings since 27 November are repaints or the move to
  fixed colours; either way the sheet is older than the game.
- DSCLOG2's "far block 768 bytes free" (DEVELOPMENT-INTERNALS), and the narrative figures of its build beyond the
  ones recomputed here.
- How long the first start's build takes on Windows, and the game's speed there: the release notes give what another
  thread measured today on GitHub's Windows machines (l.82). The figures reached this round through the lead;
  darksun-recompiled #29, which carries them, is open and was not read here. "A few minutes, once" in the pages is
  the program's own text.
- The owner's play on Windows (1.23): the owner's words of 29 November, passed on by the lead. What of the mod was
  tried in it is not known here. This round ran nothing on Windows; GitHub's run of the tests that need no game
  files, on the base's head, passed there (its `game-files` job skipped, the secret not being set).
- The release notes' bullet on what was not played (l.87): this round's reading of the last merges' own play logs
  (#392's, #393's, #395's, #401's, #403's and #404's say what they did not play; #390's, #397's, #398's, #399's,
  #402's and #405's show theirs played; #407 has none), not a list that was played against. That the release's play
  came before #390 and #392 to #410 is from the order of the merges.
- The release notes' lines added at the round's end: each is worded from its merge's changelog entry and the pages,
  which were held against the code earlier in the round. None was played here.
- darksun-recompiled's new changelog and status entries are written from its commits and the mod's play logs, not
  replayed.
- Everything in the pages listed under Coverage as checked by script or search only.

## Tests and checks run

With both games' files (`/tmp/playtest/inst` and `/tmp/playtest/rav`; nothing of them is committed):

- At the branch's head, from `obsidian-edition/`: `DSUN_SL=/tmp/playtest/inst DSUN_WOTR=/tmp/playtest/rav python3 -m
  pytest tests/test_doclinks.py tests/test_manual.py tests/test_patchnotes.py tests/test_kitpages.py
  tests/test_ravkitpages.py tests/test_version.py tests/test_doccreatures.py tests/test_docicons.py
  tests/test_manualcheck.py tests/test_optionstable.py tests/test_ravgamebugs.py -q` (the brief's list): 82 passed,
  1 skipped (it wants `DSUN_RESOURCE`), 3,903 subtests passed.
- At the head, from the mod's root: `DSUN_SL=/tmp/playtest/inst DSUN_WOTR=/tmp/playtest/rav python3 -m pytest
  obsidian-edition/tests/test_start_files.py`: 3 passed.
- The whole suite, from `obsidian-edition/`, `python3 -m pytest -q`, at 2e57cb54 (the commits after it change pages,
  the two manual pages made from them and this report, and no code). With the same two variables: 1 failed, 3,546
  passed, 158 skipped, 873,864 subtests passed, in four and a half minutes. With the six the workflow's job sets
  (`DSUN_SL`, `DSUN_EXE`, `DSUN_GPLDATA`, `DSUN_OBJECTS`, `DSUN_RESOURCE`, `DSUN_WOTR`): 1 failed, 3,668 passed, 36
  skipped, 876,466 subtests passed, in five minutes. The one failure, in both runs, is
  `tests/test_ravitems.py::GameTests::test_trap_user_every_item` (l.205): the test's list of the Loader's steps
  lacks #402's `box_pictures`. This branch touches neither the test nor `ravager.py`; pull request #411 (open, one
  line) mends it. The 36 skipped are the window's tests, for which this Python 3.13 has no tkinter.
- The window's tests under Python 3.12, which has tkinter, with a display from `xvfb-run` and the six variables:
  `xvfb-run -a /usr/bin/python3.12 -m unittest tests.test_find tests.test_journal tests.test_partyview
  tests.test_quests tests.test_theme tests.test_viewer_options tests.test_viewer_settings`: 97 tests, OK. So of the
  3,705 tests collected all pass but the one.
- With no variable set, earlier in the round: 3,402 passed, 303 skipped; 267 more run with the six (1.22).
- The generated pages written again (`python3 -m dsloader.manual`, `python3 -m dsloader.patchnotes`, `python3
  tools_index.py`): no change left to commit.
- Both helpers assembled from source with nasm, to a scratch folder: `dos/DSCLOG.EXE` and `dos/DSCLOG2.EXE` are the
  same bytes as the builds (DSCLOG2 after #403, both after #402, the last merge to touch either).
- The items' pictures: the Loader's copies of both games made in a scratch folder, the generator run on them, and
  its 286 pictures compared with `docs/items` byte for byte, after #407 (the last merge to touch a picture): the 283
  committed are the same, and the three more are ones no page shows ([the new icons](#the-new-icons-392)).
- The Loader's copy of the sequel built three ways in a scratch folder (the defaults; the new items off; no
  Shattered Lands folder) and its item records read (Open for the owner, 9).
- The reviewer's own scripts (not in the repository): links and anchors, 8,827 in the pages and 26 in the code, none
  broken (the 13 it reports are the tests' own placeholders); tables, 540 with 5,993 rows, none misshapen; 2,771
  constants and module names the contributor pages cite, 27 not in the code letter for letter, each explained under
  [8](#8-the-other-documentation).
- The comparison of 1.16, a scratch script on the harness of `tests/test_ravrestrict.py` (DSCLOG2's equip test in
  the emulator against `restrict.allowed`): 560 cases, 85 differ, the same after #403 and at the final head. A
  second scratch script on that harness, for who the mod kept from the sequel's leather bracers before #407.
- GitHub: the tests workflow's run on the base's head (fab30f6f) passed on Windows, without the games' files; its
  `game-files` job skipped, its secret not being set. The state of pull request #411 was read at the round's end:
  open.
- No play in DOSBox was made. What a play would settle is under [Unverified](#unverified).
