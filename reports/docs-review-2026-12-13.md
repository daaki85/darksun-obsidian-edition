# Documentation review, 2026-12-13

The weekly review (`/documentation-review`), over the pull requests merged since the last one
(#690, [docs-review-2026-12-08-evening](docs-review-2026-12-08-evening.md) and the 2026-12-09 night check): mod #691-#774.
Most of them are the Loader fixes from Codex's review findings (#709-#774); the player-visible ones are the
Thief hoods and shoulder caps (#752, #769), the non-human paintings (#733), the ceramic pieces carried into the
sequel, the named dialogue portraits, and the Journal and quests in a new game. Three reviewers split the pages by
owner (Loader and DEVELOPMENT pages; player pages; playtest guides and reports), then the diff was checked, the
manual and patch notes regenerated and the suite run (2,683 passed, game-file tests skipped here; CI runs them).

## 1. Redundancy

Nothing new found. The new material sits in one place each: the memory search in DEVELOPMENT-INTERNALS, the quests'
keeping in DEVELOPMENT-SCREENS, the ceramics in RAVAGER (FEATURES and DICE-LOG link or give one line). TOOLS.md
repeats the tools' headers by design (`tools_index.py` regenerated it with no change).

## 2. Irrelevancy

Nothing found in the changed pages.

## 3. Bloat

PLAYTESTING.md is 145 KB; no cut proposed this week (it was split in the 12-07/12-08 rounds).

## 4. Inconsistency

- DEVELOPMENT-SCREENS (four places) and DEVELOPMENT-RULES said the Loader reads the flags and numbers at DS:1352h/1356h
  and that the pointer is null "in the arena outside a script's run"; since the Journal fix it reads the game's own
  pointers (`game.flags_pointer`, `numbers_pointer`), and the null was the save table's copy in a new game
  ([log](../playtest/logs/2026-12-12-journal-new-game.md)). Fixed. The sequel's quests are read at `MONEY_SEG`'s offsets,
  not 15F2h/15F6h. Fixed.
- DEVELOPMENT-INTERNALS said a face only one person speaks with "always" has that name; the player's own name wins
  (`DiceLog.speaker`). Fixed.

## 5. Clarity and reorganisation

RESEARCH-CODE: #761's two bullets had been put inside the PT_WIDE_SHEETS bullet, splitting it, and a "- 32" started a
stray list item; "the same log" pointed at the wrong log. Put back in order. Everything new is on the right page
(recipes in the guide, research in RESEARCH-*).

## 6. Patch notes

CHANGELOG's Unreleased section has an entry for every pull request since #690 except #753 (attacking an object, a
play test) and #773 (Codex's audit workflow note): both added as a Dev line. PATCH-NOTES and `patch-notes.html`
regenerated with no change; the 2.21.4 release is being prepared on its own branches, so its heading is not touched here.

## 7. The Loader

Checked against `dsloader/` and the CLI help (`find-text`, `dump`, `search`, `next`, `launch`, `checks`):
- `--game-dir` is remembered by `launch` and `play` only, and a folder that isn't the game is refused (#708, #712). Fixed in DEVELOPMENT.
- The Memory tab's search: any case of CP437's letters, `hex:` exact bytes, overlapping matches, a letter outside
  the code page or an empty `hex:` refused, hits forgotten when the Loader lets go (#759, #765, #768, #771). Added to DEVELOPMENT-INTERNALS.
- The command line's defaults and refusal of negative counts (#710, #711, #771). Added.
- The quest reading kept at closing, a reconnect and a restart, with its game (#730, #734, #741). Fixed in DEVELOPMENT-SCREENS.
- LOADER's named saves now say the sequel's saves have a folder of their own.

## 8. The other documentation

- DEVELOPMENT: `speakers.py` was the only module missing from the module map (189 checked); added. `ravtransfer.py`'s row names the ceramics share.
- DEVELOPMENT-INTERNALS: the sequel's numbers the Loader uses (160-164, 198-199). Added.
- playtest: `logs/README.md`'s pictures table was split by a blank line (11 rows rendered as text); `ravinvfig.py`'s usage
  (`[RACE]`, `$WHO`); `reports/README.md` lists `thief-hoods/`. Every relative link and anchor in the playtest pages and the
  DEVELOPMENT pages checked by script: none broken, no `blob/main`.

## 9. Missing

- The ceramic pieces: no line in FEATURES (added), none in DICE-LOG (row added), RAVAGER did not say they are paid on the
  first day only (`ravlog.CERAMICS_DAYS`; added).
- #748 (process names on Linux) and #772 (file-name case) are internal and need no page.

## 10. Screenshots

Opened and compared with the paintings before and after #733 (pixel by pixel at the 63 filled pixels):
`docs/bonescale.png` (PLAYER-GUIDE) and `docs/default-party-gerakis.png` (CHARACTERS) still show the old holes;
`docs/dicelog.png`'s Characters cards very likely do. The fountain fight's pictures and `backstab-see-through.gif` show the
old Thief hood (#752), barely visible at their size. All put on DEVELOPMENT's release retake list; OUTFITS' pictures are
current (#769).

## 11. Tables

DICE-LOG's sequel row, DEVELOPMENT's module map and LOADER's Options table (`test_optionstable`) checked; the doc tests
(doclinks, tables, itemtables, docoutfits, docicons, doccreatures) pass.

## 12. Features

FEATURES' Wake of the Ravager entry now names the ceramics. RAVAGER's "Every feature in the sequel" table covers every
change in range, so "Nothing is missing now" holds. Speaker names, RESTART and the night rule's wording checked against the code.

## Is anything missing? Are items where they belong?

After the fixes, no player-visible change in range lacks its page, and the new material is where a reader would look.

## Left for the owner

1. Code comments as stale as the docs were: `game.py:1537-1538`, `dicelog.py:1949-1950` ("the arena outside a script's
   run"), `quests.py:5` and `ravlog.py:126-128` (DS:1352h/1356h, 15F2h/15F6h), `ravscripts.py:117` and `:136` (which numbers
   the Loader uses: 160-164 and 198-199). Not changed here, as a code change needs the start-up tests.
2. The retake list above, at the next release.
3. RAVAGER.md:95 "a game saved before this came in gets no money when loaded": a first-day save would still be paid. Minor.
4. `reports/thief-hoods/HANDOFF.md` links a tree on #737's branch, which Branch cleanup may delete.

## Not verified

Nothing was played in the game. The speaker counts (107 faces, 161 and 159 in the sequel) match the tables but were not
checked against the scripts (no game files here); "for Shattered Lands the party is found automatically" (INTERNALS) for
the sequel; the night's 18:00/06:00 bounds.
