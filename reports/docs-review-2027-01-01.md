# Documentation review, 1 January 2027

The ask (Daaki): a full review of the player's manual for redundancy, irrelevancy, bloat, inconsistency, clarity and order, "focus on clarity, grace, and
readability. Would a human reader understand what is being said? Are items in places where they logically should be?" Then the patch notes, the Loader, the
other documentation, what is missing, the screenshots, the tables and the features. Made on `claude/release-3-0-8` and Recompiled's `claude/release-0-3-8`,
branch `claude/full-docs-review` in both.

Seven reports came first: a newcomer's read of the whole manual, two checks of its facts against the code, every picture, the developers' pages in two
halves, and Recompiled's documents. Every finding was checked against the code or the game before a line was changed.

## The manual's order (Daaki's choice, 2027-01-01)

- Six menus. **Magic** moves from How to play to Your characters. The new menu **Mod features** has the features in eight groups, each a table of its own.
- Two new pages: **Saves, updating and trouble** (`SAVES.md`), from what stood on the front page, the Loader's page and Playing with the mod; and **The Grey
  Isles and Draj** (`ISLES-AND-DRAJ.md`).
- Sections stand where a player needs them: poison first in what goes wrong, the common questions with their answers, each page in the order of play.
- A section that moved left its old anchor behind, so old links still work.

## Size

| Page | Words before | Words now |
|---|---|---|
| README | 4,372 | 1,943 |
| PLAYER-GUIDE | 9,592 | 7,457 |
| PLAYING-WITH-THE-MOD | 5,797 | 4,655 |
| HOW-THE-GAME-WORKS | 13,557 | 11,846 |
| ITEMS | 14,038 | 13,339 |
| CHARACTERS | 13,216 | 12,733 |
| MAGIC | 9,580 | 12,243 |
| KITS | 8,643 | 9,384 |
| SAVES, ISLES-AND-DRAJ | none | 3,291 |

MAGIC and KITS grew: every wizard spell is explained now, and each kit says what is harder or easier and by how much.

## Facts that were wrong

The commits name each one. The ones a player could trip on:

- the class limits and the race and class combinations, which are now as the code has them, and no gladiator has a cleric class;
- by how much a kit makes a check harder or easier (2), and who can take which kit;
- keys and numbers in the patch notes, and features that the notes left out;
- links in the patch notes and the Loader that led to the wrong page.

## Pictures

- 16 were taken again or are new, on Recompiled's wide screen from the 3.0.8 build: see "Retakes of 2027-01-01" in
  [RESEARCH-PICTURES.md](../playtest/RESEARCH-PICTURES.md).
- 43 that no player's page needs are gone. The 14 that only developers use moved to `docs/developers/`, which the release's zip leaves out.
- The wide creation screen's kit texts for the Brute and the Ghetto Fighter now fit the board in full-size letters.

## The developers' pages

Every DEVELOPMENT page, the map maker's guide, the playtest guides and the research recipes have headings where they had walls of text, and lists and tables
where they had long sentences. History that no longer helps is out. The playtest logs' index has every log in its table of dates.

Tools mended: `buildcheck.py` took a good build with the Isles' or Draj's maps for a wrong one, and `arenatrip.sh` didn't answer the fire ring's menu (read in
the code, not played).

## Recompiled's documents

PLAYING.md starts with what a player needs on the first evening. The detail follows: the build, the picker, the CD, the download's contents. The wide view's
pages have lost their dated history, and the contributors' pages and the changelog are in order.

## Checks

- The style guide's checklist on each new or changed line.
- The tests that read the pages while writing. The whole suite, with both games' files: 643 files, 8,737 tests, none failed,
  5 skipped.
- The kit texts on the wide creation board, one of them seen in the game.

## Left

- Ten features have no developer's note: elves' weapons, weapon traits, missile weapons, the four great cleric spells, House Gazit's quest, life in the slave
  pens, Shattered Lands' screens in the sequel, the sequel redrawn, the W, A, S and D walk, and Dark Sun Recompiled.
- `playtest/ravtone.py` works on builds of 22 November alone. `loadsave.sh` can't load a save in the wide window.
- Recompiled's own faults found on the way (a file that never ships, no version shown, advice in two messages) are in the thread's report, not mended here.
- Recompiled's install pictures 1 to 5 and 10 to 12 need Windows.
- DEVELOPMENT pages keep their length where it holds facts. A map's or a bug's record wasn't cut for size.
