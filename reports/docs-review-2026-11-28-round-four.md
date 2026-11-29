# Documentation review, round four (2026-11-28)

The fourth pass over the documentation, after rounds of 2026-11-27 (`docs-review-2026-11-27.md`,
`docs-review-full-2026-11-27.md`) and 2026-11-28 (`docs-review-2026-11-28.md`, round three in
`audit-2026-11-28-round-three.md`). Scope: every page, with the weight on what changed since round three
(#319, #328, #331 to #342) and on what the class paintings (#285, #294), the small party figures (#286),
the outfit colours (#305, #326) and the sequel's item pictures (#328) made stale. Branch
`claude/docs-audit-round-four`.

**Read in full:** PATCH-NOTES.md, CHANGELOG.md's unreleased section, RAVAGER.md's "The mod in the sequel"
and "Not in the sequel yet", KITS.md's sequel table and Spellarcher entry, ITEMS.md's sequel section, the
root README, the Options tables of obsidian-edition/README.md, FEATURES.md's Graphics part, the playtest
guide's start-up procedure and "Pictures for the docs". **Searched, not read whole:** PLAYER-GUIDE,
DEVELOPMENT*, HOW-THE-GAME-WORKS, CREATURES, PEOPLE, DICE-LOG, GAME-BUGS (each page's claims on the
sequel, the outfits and the paintings, by search). **Pictures opened:** 12 of the 69 in `docs/`, the 36
sequel item icons old and new side by side. **Run:** the doc tests (`test_doclinks`, `test_manual*`,
`test_docicons`, `test_doccreatures`, `test_optionstable`), and a play for the pictures
(`playtest/logs/2026-11-28-docs-audit-pictures.md`).

## 1. Redundancy

- **The sequel's furniture told twice in full.** RAVAGER.md's figures entry held about 40 lines of
  furniture detail (each table, basket and jar), the same as CHANGELOG's entries. Cut to a summary on the
  player page and a link to `reports/ravager-furniture/README.md`, which has each region (fixed).
- **The patch notes' sequel fixes in two places.** "The sequel's own bugs players report" and Terrannus's
  hands were under "Wake of the Ravager", while "Bug Fixes, Wake of the Ravager" had the rest of the
  sequel's own bugs. Moved under Bug Fixes (fixed).
- Checked and single: the Options tab (README only, tested by `test_optionstable`), the always-on list
  (FEATURES), the kits in the sequel (KITS' table, linked from RAVAGER and the patch notes).

## 2. Irrelevancy

- RAVAGER's "The air and fire drakes have been seen fighting on their own maps": a test note, cut with the
  furniture text (fixed).
- Nothing else found in the pages read.

## 3. Bloat

- **CHANGELOG's unreleased section is 79 KB (875 lines)** against its own rule ("entries are kept
  short"). The longest are the furniture bullets (one 900-character line) and the Ravager port entries.
  Not changed here: proposed for the release step, when the section becomes the merge's entry (owner's
  choice, below).
- RAVAGER.md's furniture paragraph, about 6 KB to 1 KB (fixed).

## 4. Inconsistency

- **The Spellarcher in the sequel**: KITS' table said "in part", its own entry says the arrows work "as
  above, with one difference" (Shattered Lands must be found, for the pictures). The table now says whole,
  with that condition, and RAVAGER's kits line says the same (fixed).
- **The Scholar**: KITS' table says whole (#270), the patch notes still said "its extra spells and its −1
  to hit still to come" (fixed).
- **The furniture**: the patch notes said "Tyr's furniture lowered"; #265, #289 and #319 lowered every
  region's (fixed).

## 5. Clarity and reorganisation

- The patch notes' Wake of the Ravager part pointed for "what it lacks" to the kits page and the bugs page;
  the one list is RAVAGER's "Not in the sequel yet" (now linked there, fixed).
- The gap list left out the kits' two gaps, which only KITS' table showed: the Wanderer's half damage from
  fire and cold, and the Shinobi's READ LANG. line (added, fixed).
- A blank line split the patch notes' sequel list in two (fixed).

## 6. Patch notes

Compared with the changelog from #256 to #342. **Missing, added:** the class paintings and the dressed
small figures (Shattered Lands, Graphics); in the sequel the party's outfits and paintings (#292, #298,
#287, #294), the item pictures (#328), the saves, mouse, view, pace, talk portraits and quests (#295,
#299, #302, #308, #274), and the score items kept (#337). **Wrong, fixed:** the Scholar, the furniture.
`patch-notes.html` and the manual's `changes.html` made again from the Markdown (tests pass).

## 7. The loader

The Options tables against `launch.SWITCH_DEFAULTS` and the window's labels: `test_optionstable` passes.
The start scripts and the dice log pages were not changed in this range; no finding.

## 8. The other documentation

- **The playtest guide** said the inventory, Effects and USE screens never need a retake for the outfits.
  Since #285, #286 and #294 their paintings and party column do (rewritten, with the Effects pictures'
  set-ups, fixed).
- ITEMS.md's sequel section said "Icons are the sequel's own pictures": stale since #328 (below).
- GAME-BUGS' sequel tables were checked in round three and by #342; not read again.

## 9. Missing

- **CHANGELOG entries** for #256 and #305 (outfit folds and colours, round one), #338 (room in both
  helpers), #339 (Shattered Lands' Detonate played), #336, #259, #261, #284 and #258 (added, fixed).
- **The sequel's item pictures (#328)** were in the changelog only: now in the patch notes and ITEMS.md.
- **Not documented, in progress:** the nine broken furniture joins open PR #333 found (Tyr's banquet table,
  four market stalls, three barrel stacks, one in the Pyramid). They wait for Codex's repairs; once fixed
  they need no player text, and if they ship unfixed they belong on the gap list.

## 10. Screenshots

- **Retaken in play:** `creation-store-recall.png` (the game's own picture at the top left, now the
  fighter's painting), `creation-weapons.png` (the old window had sixteen weapon specs, now twenty-two, and
  the game's picture behind it), `default-party-gerakis.png` (the game's painting and the old small
  figures), `gear.png` (Gerakis now in the Fighter's dark leather). Captions updated.
- **Made again from data:** ITEMS.md's 36 sequel icons that #328 changed (34 swapped to Shattered Lands'
  picture, Life Stealer and the Stalker Cloak redrawn), from the Loader's copy of `OBJEX.GFF`.
  `docicons` couldn't read the swapped pictures (Shattered Lands' form): it can now.
- **Dated, not retaken** (owner's choice, below): the map pictures of 2026-11-27 taken before the colour
  rounds (`magic-glint.gif`, `see-through.png`, `shadows.png`, `dust.png`, `rings.png`,
  `default-party-armor.png`, the combat log's four, `whirlwind.gif`, `steady-pace.gif`: Gerakis lighter
  than now), and the three Effects pictures (`effects-charges.png`, `effects-weapons.png`,
  `new-spells-effects.png`: the old small figures in the party column; each needs its own set-up).
- **Orphans:** three outfit studies in `docs/class-outfits/` (`fighter-shoulder-colors.png`,
  `half-elf-singles.png`, `half-elf-study.png`; the folder isn't in the release zip). Left for the owner.

## 11. Tables

- KITS' sequel table, every row against RAVAGER's lines and DSCLOG2 (`KIT_WANDERER`'s AC and saves are
  there, no half damage): the Spellarcher row fixed.
- ITEMS.md's sequel tables: icons fixed; the rows were checked by #337.
- The Options tables: tested.

## 12. Features

FEATURES' "What the party wears" already describes the paintings and the creation picture (#294) and the
sequel's party. The root README's feature line is current. The patch notes now list every feature of the
range.

## Is anything missing? Are items where they belong?

After these fixes, the one missing piece is the nine broken joins of PR #333 if they ship unfixed. Items
are where they belong: the furniture detail in its report, the sequel's gaps in one list, its bug fixes
under Bug Fixes.

## Ranked findings

1. **Wrong:** the patch notes' Scholar "still to come" and "Tyr's furniture"; KITS' Spellarcher "in part";
   the playtest guide's "never needs a retake"; ITEMS' "the sequel's own pictures". All fixed.
2. **Missing:** nine changelog entries; the sequel's item pictures, outfits, paintings and quality of life
   in the patch notes; the kits' two gaps on the gap list. All fixed.
3. **Structure:** the furniture detail on the player page, the sequel's fixes split in the patch notes.
   Fixed.
4. **Links:** none broken (`test_doclinks`).
5. **Pictures:** four retaken, 36 icons made again; 13 dated ones left (owner's choice).
6. **Bloat:** CHANGELOG's unreleased section (owner's choice).

**Not verified:** the gap list's other lines in play; PLAYER-GUIDE and the DEVELOPMENT pages beyond
searches; the release notes draft (an artifact outside the repository).
