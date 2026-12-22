# Docs review, 2026-12-08

Daaki's ask: a full review for redundancy, irrelevancy, bloat, inconsistency, clarity and placement; the patch notes
and the Loader; anything missing; screenshots, tables and features. Redundancy, irrelevancy and bloat first.
Seven reviewers split by file ownership (release record and Loader; the guide, FEATURES, RAVAGER and
HOW-THE-GAME-WORKS; the reference pages; the DEVELOPMENT pages; playtest/; every picture; Dark Sun Recompiled),
each editing only its own files, then a cross-page pass. Nothing was played. The whole test suite passed with both
games' files (3,977 passed, 163 skipped).

## The short answer

- **Redundancy is low between pages, high inside a few.** A 10-word overlap check found the DEVELOPMENT pages
  barely repeat each other or the player pages. The repeats that were there are cut: the README's Options-table
  surroundings, the dice-log example, the sequel's numbers in each of the guide's eight classes, KITS' 27-row
  sequel table, RAVAGER's lost-items table (now ITEMS only), PATCH-NOTES' double "main hand first", HISTORY's 6 KB
  duplicated block. 62 links that went through a FEATURES entry to reach a rule now go straight to the rule.
- **The bloat is size by design, not filler.** The shipped pages lost about 17 KB, the DEVELOPMENT pages 12 KB
  (history and old measurements), and PLAYTESTING.md 30 KB (170 to 140 KB; history to HISTORY.md, long recipes
  to the RESEARCH pages behind stubs, every anchor kept). Real further cuts need structure: see "Decisions".
- **Wrong facts fixed (12):** the Loader "never changes Shattered Lands' files" (it sets the sound volume in
  `CHARSAVE.GFF` each start); "every switch on by default" (Recompiled's Full log is off; README and FEATURES);
  DOSBox-X's full-screen key (F11+F on Windows, F12+F elsewhere, not Alt+Enter); the combat log header's clock
  (counts from 08:00, #663); Scar's henchmen's weapons (all three the bone great axe); Pehtucl's chest (also the
  Eternal Light Coin); CHANGELOG's "2.17.1 and older in the archive" (2.20.0); release-notes/README lacked 2.21.0
  and 2.21.1; DEVELOPMENT's next free header offset (+1904, not +1901); 20 FEATURES "How it works" labels and two
  in OUTFITS/WEAPON-SPECS naming the wrong DEVELOPMENT page since the split; Recompiled: the night tint's "live
  centre" sentence (wrong since #139), `DS_RAV_RIM_HZ` called a trial, stale patch counts and release lines.
- **Missing, added:** the thri-kreen's missile dodge (#666) in the guide; the Characters cards' paintings (#664) in
  OUTFITS; the Merzol haystack sneak in FEATURES; six modules in DEVELOPMENT's module map (`immunity.py`, the
  `classoutfits` data); Recompiled's wide inventory board, the Loader's text for the wide view, "A game is already
  running" (#152).

## The twelve parts

1. **Redundancy**: above. Kept on purpose: the status-effects overlap (settled 12-07), KITS' "Past 13th level"
   lookup table.
2. **Irrelevancy**: PR-by-PR narration, "before X it did Y", first-version stories and dated timings cut from the
   DEVELOPMENT pages (traps kept as rules); a playtest-log link and an empty stub out of HOW-THE-GAME-WORKS;
   developer clauses out of ITEMS, RAVAGER and OUTFITS.
3. **Bloat**: sizes in the reviewers' notes; the shipped .md pages went from 1,056 KB to 1,039 KB.
4. **Inconsistency**: "warrens" not "sewers" (FEATURES to DEVELOPMENT-SCREENS); `py -3-64 -m dsloader` in
   Recompiled's PLAYING and TEST-SESSION as in the mod README. Open: Darts +1 is starred as the mod's in the
   guide's class table but not in ITEMS:118/160.
5. **Placement**: INTERNALS' ring-entry offsets moved to the ring entry; Recompiled's settings got their own
   subsection; PLAYTESTING's misplaced lines moved to their recipes. Open: HOW-THE-GAME-WORKS:679-722 holds the
   mod's AD&D turning table (3.5 KB) though the page is the original game only (move with DICE-LOG:134's link).
6. **Patch notes**: PATCH-NOTES, CHANGELOG and release notes agree up to 2.21.1. For the 2.21.2 draft (#669), not
   touched here: #662 and #670 have no changelog lines; the Chitinward and Characters-cards lines are out of merge
   order; release-notes/README needs 2.21.2; the front page's "What's new" lists eight releases.
7. **The Loader**: checked against `dsloader/` and the tests (Options table, Show Save, the `.bat` files, named
   saves, the cards). Fixed as above.
8. **The other documentation**: every link and anchor checked (`test_doclinks`, plus a crawl); every playtest
   tool named exists and every tool is in TOOLS.md. reports/README.md now lists the morning audit and the picture
   folders.
9. **Missing**: above. Still missing: `immunity.py` has no DEVELOPMENT section (its docstring is thorough);
   `dsclog.asm`'s entry-layout comment lacks +190; `test_release` doesn't check that nothing shipped imports
   `docoutfits`.
10. **Screenshots**: all 83 top-level pictures opened, icons spot-checked; no orphans, none missing. Three changes
    since the last retake date many: Cilla's own outfit (#503), the human paintings' repaint (#495), the cards'
    paintings and the clock (#664, #663). Must retake: `dicelog.png`, `dialogue.png`, `creation-store-recall.png`,
    `creation-weapons.png`, `ravager-save-pages.png`, `gear.png` (its caption calls Cilla the game's own figure),
    `picture-modes.png`, `default-party-armor.png`, `effects-charges.png`, `new-spells-effects.png`. Should retake
    (old Cilla small, or smoothed pixels): `shadows.png`, `rings.png`, `floating-charges.png`, `dust.png`,
    `steady-pace.gif`, `magic-glint.gif`, `default-party-gerakis.png`, `effects-weapons.png`, `kalzith.png`,
    `new-spells.png`, `wand-charges.png`, `scene-pointer.png`. PLAYTESTING's "Which pictures the class outfits
    change" now names #503, #495 and #664. Recompiled: `docs/img/picker-hover.png` and `build-question-hover.png`
    are orphans.
11. **Tables**: the doc-parsing tests hold the class, slot, attack, Options, item, kit, creature and outfit tables;
    all pass. KITS' sequel table became a paragraph (the creation panel doesn't read it).
12. **Features**: every player-visible change since 12-06 is in FEATURES or the page it links; the labels now name
    the right page.

**Is anything missing?** Nothing a player needs; the gaps left are contributor-side (above, part 9).
**Are items where they belong?** Mostly. The exceptions are the turning table, and the four large pages below.

## Decisions for Daaki (structure; not done)

1. **Split PLAYER-GUIDE.md (228 KB)** by task: characters (~80 KB), rules of play (~63 KB), magic (~44 KB),
   playing with the mod (Quality of life, ~37 KB). `creationinfo.py` reads the guide by name; ~80 FEATURES links
   move. Quality of life is the safe first cut.
2. **Split obsidian-edition/README.md (80 KB)**: the Loader's window, the Options table and Accessibility (30 KB)
   to a new LOADER.md, leaving install, run, engines, update and troubleshooting.
3. **ITEMS.md**: the sequel's items (37 KB) to a page of their own.
4. **DICE-LOG.md**: fold "The lines above, in more detail" (29 KB) into the tables' rows (4-6 KB less).
5. **PATCH-NOTES.md**: relative links made absolute by `dsloader.patchnotes` (13 KB less); it overlaps FEATURES.
6. **reports/ is 312 MB** (`ravager-figure-redraws/` 255 MB, `ravager-furniture/` 42 MB): move out of the
   repository and archive the 11-27..11-29 review rounds.
7. **playtest/**: PLAYTESTING's spell-by-spell findings to a RESEARCH page (~14 KB more); the four
   RESEARCH-RAVAGER pages (284 KB) into one recipe page and one internals page.
8. **DEVELOPMENT-SCREENS.md (133 KB)**: its combat-log part (25 KB) to a page of its own; both DOSBoxes' picture
   tables together.

## What could not be verified

The race and DEX thief adjustments, psionic costs and the system shock table (game data, no play); every sequel
item fact; whether the torch goes only in the off hand (the code accepts either); "the PENS save" in
RESEARCH-PICTURES.
