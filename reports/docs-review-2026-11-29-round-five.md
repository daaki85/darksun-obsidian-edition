# Documentation review, round five (2026-11-29)

The fifth pass, after round four (`docs-review-2026-11-28-round-four.md`, PR #344) and its catch-up (#353).
Scope, as asked: the manual (the web pages), the patch notes, the Loader's own text, every other page of this
repository, and Dark Sun Recompiled's docs. Weight on what round four left unread (PLAYER-GUIDE, the
DEVELOPMENT pages, the Loader's words) and on what #345 to #355 changed. Branch `claude/docs-audit-round-five`
here, the same name in `darksun-recompiled`. The thread adding the sequel's items and monsters to the manual
(#355) owned ITEMS, CREATURES and their pages; this pass only read them.

**Read in full:** PATCH-NOTES.md, both READMEs (root and `obsidian-edition/`) up to the Options tables, RAVAGER.md's
start, saves and gap list, KITS' sequel section, FEATURES' Wake of the Ravager part and the chance to hit,
recompiled's README, CHANGELOG, PLAN, RELEASE, PLAYING's start, mod and gaps, STATUS's head and Next.
**By outline and search:** FEATURES, PLAYER-GUIDE, DEVELOPMENT, GAME-BUGS, DICE-LOG, PEOPLE, WEAPON-SPECS,
HOW-THE-GAME-WORKS, CHANGELOG's unreleased head. **The manual:** `manual.py` and its page list; every page is
made from its Markdown and `test_manual` holds them in step, so the manual's findings are its Markdown's.
**The Loader's text:** the viewer's Options labels and status lines, `launch.RAVAGER_NO_LOG`, `palette.SUBTITLE`,
`patchnotes.py`'s page frame. **Pictures:** all 66 in `docs/` listed with their date, size and users; 12
opened. **Run:** `test_doclinks`, `test_manual*`, `test_patchnotes`, `test_optionstable`, `test_viewer_options`
(under Xvfb, Python 3.12 with tkinter), `test_docicons`, `test_doccreatures`, and the start-up tests on both
games' files.

## 1. Redundancy

- **The sequel's glow colours told three times** in the patch notes' sequel part (one line for the colours,
  one for "alike in both games", one for worn gear's glint), and the colours aren't the sequel's alone. Now one
  Graphics line and one sequel line (fixed).
- **The sequel's worn gear twice** in the patch notes (once "not yet", once done). One line (fixed).
- **Quick saves twice** in the patch notes' sequel part (the rules line and the quality-of-life line). Once
  (fixed).
- **The chance to hit under the pointer** told in full in FEATURES and in PLAYER-GUIDE. FEATURES keeps two
  sentences and links the guide (fixed). FEATURES and the guide share more like it (squares in reach, F10,
  hiding): FEATURES' rule is "one short entry each" and most entries keep to it; these three are the longest
  overlaps (left: each is under 2.5 KB).

## 2. Irrelevancy

- The patch notes' "the mod's magic items **no longer** glow fire by default" compared the mod with its own
  older version, in notes that compare with the original game. Rewritten as the feature (fixed).
- Recompiled's PLAYING said the Loader's recompiled start was "in the main branch, not yet in a release"
  (it shipped in 2.12.4). Fixed.

## 3. Bloat

- CHANGELOG's unreleased section is now 87 KB (round four: 79 KB). Its trim stays a release step (DEVELOPMENT,
  #345).
- No page grew past its job since round four. The largest are DEVELOPMENT-RULES (164 KB), PLAYER-GUIDE
  (129 KB), DEVELOPMENT-SCREENS (144 KB) and FEATURES (124 KB); FEATURES' 140 entries average under 1 KB.

## 4. Inconsistency

- **KITS' sequel table** said what "in part" and "not yet" mean, but every row is "whole" since the kit
  sweep (#352). Its opening now says every kit works there (fixed). RAVAGER said "nearly all whole" (fixed).
- **The patch notes** said "the kits, nearly all whole ... the Wanderer's half damage from fire and cold still
  to come": KITS and DSCLOG2 (`wander_dmg`, #352) have it. Fixed.
- **Typing a command**: the README says the pages' commands are typed `py -3-64 -m ...` (a plain `python` can
  be 32-bit); RAVAGER's convert-back command said `python -m`. Fixed, with Linux's form.
- **Counts checked alike everywhere:** 749,999 and 5,625,000 XP, 40 save slots, 29 stored characters, the
  sequel's 40-place roster, 22 magic weapons, 37 kits, 45 quests (`quests.BY_KEY`), the sequel's 42
  (`ravquests.QUESTS`).

## 5. Clarity and reorganisation

- The README's "What it does" listed eight families and left out the sequel, now the mod's largest part:
  a ninth, linking RAVAGER and its gap list (fixed).
- The README told the manual as offline only; it is online too, built from `obsidian-edition` (#355). Both
  READMEs say so, and DEVELOPMENT says how it is published (fixed).
- Placement checked and right: the sequel's gaps in one list (RAVAGER), which kits work there in one table
  (KITS), the Options in one table (README, tested), the always-on list in FEATURES, the furniture detail in
  its report.

## 6. Patch notes

Against the changelog from #343 to #355: every user-visible change is in. **Wrong, fixed:** the Wanderer and
the kits (above); "the worn gear over the outfits not yet" beside a line saying it is done; a link to FEATURES'
stub for taking the party across (now RAVAGER). **Moved:** the glow colours into Graphics. The page's own
frame (`patchnotes.py`) said the mod runs "in DOSBox": it now names DOSBox-X, which comes with it, GOG's
DOSBox, and the sequel. `patch-notes.html` and `manual/changes.html` made again.

**Open (owner's call; the online manual's copy fixed since by #358): the patch notes' links go to `blob/main`**, which lags `obsidian-edition`: until the
release, RAVAGER.md and the newer FEATURES anchors are a 404 or a miss on GitHub (the zip's and the online
manual's copies rewrite them and are fine). Pointing the Markdown's links at the online manual would fix it
between releases; it is a `patchnotes.py` and `manual.py` change, so left for a decision.

## 7. The Loader

- **The dice log's line at a sequel start** (`launch.RAVAGER_NO_LOG`) sent the player to "FEATURES.md: Taking
  the party to Wake of the Ravager", a stub since RAVAGER.md took the sequel. It names the manual's Wake of the
  Ravager page now (fixed; `test_viewer_options` passes).
- **The Options tab's Wake of the Ravager line** said only that the 6th-level priest spells use its art; not
  found, it didn't say Play Wake of the Ravager needs it. Both lines now do (fixed).
- **The banner's subtitle** (`palette.SUBTITLE`) still says "starts Shattered Lands with your options".
  Not changed: every Loader picture shows it, so it is for the next Loader retake (release step).
- The Options tables against `launch.SWITCH_DEFAULTS` and the labels: `test_optionstable` passes. Every switch
  is on by default, as the README says (the six non-boolean settings checked by hand).
- The README's Characters tab said its figure is "as on the creation screen": the creation screen shows the
  class paintings since #294, the card the game's own figure. Reworded (fixed). A card showing the painting
  would match: an idea, not a doc fix.

## 8. The other documentation

- **Dark Sun Recompiled** (its own PR): the README said the sequel is "planned" and the mod "to be carried
  over", and its status stopped at the arena: both run, with the mod, to Fayina. PLAN had no phase marked past
  0: a line now says where each stands. PLAYING's "Read this first" and gap list, DESIGN's "Plans recorded so
  far" (185 patch sites, routes and figures since done) and STATUS's Next and test count (ten, now fifteen)
  brought up to date; the CHANGELOG gained #16 (Whirlwind on the mod's sequel).
- DEVELOPMENT's page list and generator text: right (thirteen pages, `manual.PAGES`).
- GAME-BUGS' sequel table: "not yet seen in play" rows are honest records; not re-played.

## 9. Missing

- The online manual and how it is published (added).
- The sequel among the README's families (added).
- CHANGELOG: #348 and #354 are playtest-only and #345 docs-only; no entry needed. #346 to #355 are in.
- Nothing else found: every changelog line since #343 is in the patch notes or a page.

## 10. Screenshots

- **Newly found dated:** `bonescale.png` (FEATURES' New items): Dream's inventory still shows the game's bare
  half-giant where the class painting is now (since #285). Add it to the release's retake list.
- **Still dated, already on the release list (#345):** the map pictures of 2026-11-27, the three Effects
  pictures (`effects-charges`, `effects-weapons`, `new-spells-effects`: old small figures in the party column).
- **Opened and current:** `inventory.png`, `use-slots.png`, `view-character.png` (crops with no figure),
  `dual-kit-menu.png`, `show-usable.png`, `pens-asks.png`, `vulture-meal.png`, `semyon-escape.png` (people,
  not the party), `half-elves.png` (its caption says the figures are shown bare), `dicelog.png` (today's bar).
- **Orphans:** 12 stills in `docs/class-outfits/` that no page shows (round four counted 3), each the still of a
  GIF a gallery shows or a study a prototype writes: `elf-first-pass.png`, `fighter-shoulder-colors.png`,
  `elf-mantle-fold-study.png`, `elf-male-poses.png`, `half-giant-shoulder-fit.gif`, `body-detail-comparison.png`,
  `cloak-hem-audit.gif`, `elf-human-reference.png`, `half-elf-study.png`, `half-giant-belt-tab.png`,
  `elf-female-poses.png`, `half-elf-singles.png`. The folder is out of the zip; left for the owner.
- No picture referenced and missing.

## 11. Tables

- KITS' sequel table: every row whole, its legend fixed (above).
- The README's requirements table (game speed) against `SWITCH_DEFAULTS['cycles']` 35,000: right.
- The Options tables: tested.

## 12. Features

The README's feature families, FEATURES' sections, the patch notes' parts and the root README's line agree;
the sequel now in all four. Every "In Wake of the Ravager: not yet" in FEATURES is on RAVAGER's gap list
(hair greying, Sunstroke's heat, a second member with the same figure). Whether each of the list's other
lines is still open was not re-checked in the code.

## 13. The tables and Wake of the Ravager (the owner's note: "a lot of the tables don't show Ravager information")

Every table of the player's pages read for whether it holds in the sequel. **The layout, now alike everywhere:**
a page that has a sequel section keeps it (KITS, WEAPON-SPECS, DICE-LOG, RAVAGER); a table that holds there as
it is gets nothing; one where the sequel differs or goes further gets an *In Wake of the Ravager* line under it,
or a continuation table (as THAC0's already had); a table of fixes gets a column.

- **GAME-BUGS:** each Shattered Lands table gains an "In Wake of the Ravager" column, filled from the old sequel
  table, which repeated the rows in a second place; that section keeps its legend, the two fixes with no SL row
  and the sequel's own bugs (fixed).
- **PLAYER-GUIDE:** an opening paragraph says its tables hold in the sequel unless a line says otherwise, and
  lines for the hit points, saves, ages (the hair greying not yet), the leader's CHA (the shopkeeper's discount on
  top), psionics (the same 34 powers and costs: the sequel's table at 478F1h is Shattered Lands' byte for byte),
  new items. **Added:** the sequel's spell slots, 12th to 30th, from `tables.RAV_*` (the long bullet that gave
  some of them now links the table), and the sequel's own spell lists: wizard 1st to 9th, priest 1st to 7th by
  every priest, druids only and sphere, read from its RESOURCE.GFF names, its level starts and its sphere bytes
  (with the mod's sphere patch), with the 10th-level and 8th-to-10th priest spells noted as the monsters'. The WIS
  table's "no 7th-level spells" now says Shattered Lands has none (the sequel has).
- **KITS:** the opening still said "nearly every kit ... the few that work only in part" (fixed, and FEATURES'
  "nearly all"); the sphere weapon limits gain a sequel line.
- **Checked, already covering the sequel:** THAC0 (21-30), XP and levels (its own section), thieves' skills (to
  17th), What each class may use and the sphere weapons (the sequel's kinds in the rows), equipment, magic weapons
  by class, KITS' slots, Past 13th level and sequel table, WEAPON-SPECS' sequel tables, DICE-LOG's sequel section.
- **Classes by race:** the sequel's table (DSUN.EXE 43880h, one word per race, a bit per class) is
  Shattered Lands' (3E300h) byte for byte, so the guide's grid gains a line saying so. The multiclass
  combinations: Shattered Lands keeps them in a 576-byte table straight after that grid (per race and first class,
  the second classes allowed and each pair's third); the sequel holds them some other way (none of the table's rows
  is in its program), so every class, pair and triple was tried on its creation screen for each race
  (`playtest/ravmulticlass.py`, `playtest/logs/2026-11-29-ravager-multiclass.md`): all the same as Shattered
  Lands' (dwarf 12, elf 37, half-elf 48, half-giant 10, halfling 21, mul 18, thri-kreen 16). No code change.
- **Shattered Lands' graphics in the sequel** (the owner's question): told in eight bullets inside "The mod in the
  sequel", a list of 34 rules and features, with the item pictures (62 swapped, 11 redrawn, #328) in no player's
  page and the outfits and worn gear on the map only on the gap list. RAVAGER now has one section, "Shattered
  Lands' look in the sequel", with those eight moved in and the two added; CREATURES, FEATURES and the patch notes
  link it.
- **Not given a line:** the races' scores (the sequel's adjustment table is Shattered Lands' 96 bytes) and the
  status effects. The opening paragraph covers them, as FEATURES' "Characters: yes" does.
- **HOW-THE-GAME-WORKS** is the original game's rules; its few sequel notes stay as they are.

## Is anything missing? Are items where they belong?

After these fixes nothing a player needs is missing. Items are where they belong, with two left for a
decision: the patch notes' links to `main` between releases, and the Loader's subtitle with the next Loader
retake.

## Ranked findings

1. **Wrong:** patch notes' Wanderer "still to come" and worn gear "not yet"; KITS' and RAVAGER's "not yet" and
   "nearly all whole"; the Loader's start line naming FEATURES' stub; the patch notes' page saying "in DOSBox";
   recompiled's README, PLAYING, PLAN, DESIGN and STATUS behind the work. All fixed.
2. **Missing:** the sequel in the README's families; the online manual; recompiled's #16 entry. Fixed.
3. **Structure:** the glow colours in three sequel lines; worn gear and quick saves twice. Fixed.
4. **Links:** the patch notes' `blob/main` links between releases (owner's call). None broken in the zip
   (`test_doclinks`, `test_manual`).
5. **Pictures:** `bonescale.png` newly dated; 12 orphan stills.
6. **Reader's task:** the convert-back command typed as on Windows. Fixed.
7. **Bloat:** CHANGELOG's unreleased section, at the release.

**Not verified:** GAME-BUGS' "not yet seen in play" rows; HOW-THE-GAME-WORKS' numbers (unchanged since round
three's checks); recompiled's STATUS past its head, Next and the mod's sections.

## Afterwards (2026-11-29, `claude/docs-release-leftovers`)

The four items left for the owner, done at the coordinator's ask: the Loader's banner names both games and its
three pictures carry it; the patch notes link the online manual's pages (never behind, as `main`'s copies are
between releases); `bonescale.png` retaken with the class painting; the 12 orphan stills removed (no page,
script input or test named them; the prototypes that wrote three of them write them again if run).

