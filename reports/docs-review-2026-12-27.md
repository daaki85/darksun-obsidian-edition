# Documentation review (2026-12-27): what 3.0.1 changes

The weekly review, two days after [the last one](docs-review-2026-12-25.md), which read every page and opened every picture. This one read
what changed after it: the changes since 3.0.0 and those gathered for 3.0.1 (`claude/second-patch` at `325211aa`, 221 files of the docs,
code and tests). What joined that branch in the next half hour was read too. One reader. Line numbers are those of that commit.

**In short**: the pages had kept up with the code. Ten things were wrong or missing, and all are mended but one picture.

**Is anything missing?** The release notes of 3.0.1 lack what joined the release last ([part 6](#6-patch-notes)). They are written with the
release. **Are items where they belong?** Yes.

## The faults, gravest first

| Where | It said | It is |
| --- | --- | --- |
| PATCH-NOTES.md | nothing on some fifteen bugs of the games that 3.0.1 mends | twelve lines more, each in its group |
| PATCH-NOTES.md, picking pockets | a thief who fails is attacked | one who is caught is: a failed pick may go unnoticed since 27 December |
| DEVELOPMENT-CONTENT.md:733, 1834 and CHANGELOG.md:267 | the Trustee's script has 21 bytes left; it is 11,210 bytes long; 166 bytes are left | 11,237 bytes long, 139 left (measured in the copy a start makes) |
| DEVELOPMENT-CONTENT.md:2077, DEVELOPMENT-AREAS.md:390 | the arena's second script is 11,364 bytes, or 11,302 | 11,349, with 27 left |
| PLAYTESTING.md:313 | F9 soon after F5 draws map tiles over the LOAD window, "left for after 2.22.0" | mended for 3.0.1 |
| DEVELOPMENT-MODULES.md | no row for `idlewhole.py` | a row, and a test that every module has one |
| CHANGELOG.md, "Unreleased" | nine headings stood right under the list before them, so GitHub showed each as the end of that list's last point | a blank line before each |
| PLAYING-WITH-THE-MOD.md:69, RECOMPILED.md:99 | the controller's Keys pages come "after 3.0.0", or with no version | from 3.0.1 and Dark Sun Recompiled 0.3.1 |
| README.md:48, obsidian-edition/README.md:421 | "the mod's 3.0.0 needs" Recompiled 0.3.0 | from 3.0.0 on |
| docs/wide-creation-sl.png | the Battle Mage's box as it was in 3.0.0 | shorter now: on [DEVELOPMENT's list](../obsidian-edition/DEVELOPMENT.md) of pictures to retake |

## 1. Redundancy

Nothing new. The slipping away of a thief is told in full in PLAYER-GUIDE alone; the other pages have a line and a link.

## 2. Irrelevancy

PLAYTESTING's note on the mended F9 is taken out.

## 3. Bloat

Nothing to cut in what changed. The kits' boxes were made shorter by their own branch.

## 4. Inconsistency

The versions in the table above. Names, numbers and keys agree between the pages that tell of one change.

## 5. Clarity and reorganisation

Two sentences were hard to follow and are written again: Semyon's in FEATURES, and what Kalaobuta leaves behind in RAVAGER.

## 6. Patch notes

- PATCH-NOTES has the main fixes of 3.0.1 now. GAME-BUGS had them all.
- CHANGELOG has an entry for each branch that joined.
- **Left for the release**: `release-notes/v3.0.1.md` and the front page call 3.0.1 "a quick patch". They tell nothing yet of the names in the
  Journal, clicking the name of a thing behind somebody, the hidden thief who waits, the night's rules for claws and bites, the zombie's
  secret door, asking about a dead Celgor, Celgor's own strength, or the festival crowd's purses.

## 7. The Loader

LOADER's Options table and its picture show the same switches, *Show FPS* among them. The Journal tab's section matches `speakers.py`: 47 faces
that several people share, 24 in Shattered Lands and 23 in the sequel.

## 8. The other documentation

The changed parts of the player's and developer's pages and of the play-testing guides were read. The numbers of the helpers' room are held by tests.

## 9. Missing

The row for `idlewhole.py`. Every other module has its row, and every play log its line in the logs' index.

## 10. Screenshots

Opened, for what the new changes touch: both parts of the Keys page's new picture, the Options tab, the two of the load window and the three
of the wide creation screen. One is out of date (in the table). The rest of the pictures were opened on 25 December and nothing since touches them.

## 11. Tables

The rows added to GAME-BUGS, ITEMS-RAVAGER, KITS, DICE-LOG and LOADER have the columns of the rows beside them.

## 12. Features

Each new thing a player can see has its line in FEATURES, or in the entry it belongs to.

## Checked by script or test

- 13,743 links and anchors in the Markdown pages. Five are broken, all of them examples quoted in old reports.
- The scripts' sizes, from the copies that a start of Shattered Lands makes from the game's files.
- The controller's list of buttons against `keysscreen.py`, a thief's chances against `pickpocket.py` and `stealth.py`, the wait at the end of
  a walk against `idle.py`, and the autosaves' names against `quicksave.py`.

**Style**: every changed line went through the writing guide's checks for docs: short sentences (1), the point first (3), no "X says so"
(9), spelling (11), no filler (12), only what the page can back (13), read aloud (14).

## Not verified

- The game was not played for this review. What the pages tell of plays rests on the play logs.
- The addresses in the new developer sections were read, not looked up again.
- The new play logs were checked for their line in the index, not read.
- Pages and pictures that no change touched since 25 December were not read again.

## Suggestion

**A test for the scripts' sizes.** They went stale in this review and in the last one. The start-up tests build the copies already, so they could hold
DEVELOPMENT-CONTENT's numbers against them.
