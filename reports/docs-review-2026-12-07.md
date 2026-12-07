# Docs review, 2026-12-07

The project skill `documentation-review`, over `origin/obsidian-edition` at #648: what merged since the evening
review of 2026-12-06 ([docs-review-2026-12-06-evening.md](docs-review-2026-12-06-evening.md), #624), #625 to #648,
and that review's leftovers. Three reviewers split by file (the release record and the Loader's pages; the player
pages; the contributor pages, the pictures and the links), and Dark Sun Recompiled's docs in the same pass (its own
pull request). Nothing was played. Daaki asked that the review also cover the changes still to come before 2.21.0:
mod #649 and recompiled #141 (Build both, the build question's hover) are swept when they merge.

## Fixed

1. **Wrong or stale**
   - PATCH-NOTES: the Options were "all on by default", but the combat log starts in short and the red ring under
     the enemy chosen with Tab (`dicelog.combat_log_level`, `rings.mode`).
   - PATCH-NOTES (sequel rules) and the CHANGELOG fragment: Bestow Curse "wears off by the target's next turn":
     until Remove Curse ends it since #632.
   - PLAYER-GUIDE status table: Bless and Curse "cancel each other": a curse ends a Bless, only Remove Curse ends
     a curse (`gamepatch.bless_keeps_curse`).
   - FEATURES: a sphere "for a priest" on the creation screen: for a cleric, druid or ranger.
   - FEATURES Dark Sun Recompiled: "in Wake of the Ravager: yes, all of them": GUS patches change nothing there (its
     music is the CD's; Recompiled's PLAYING.md).
   - RAVAGER: the open-sky list lacked Limbo (`ravlog.RAV_OUTDOORS`).
   - DEVELOPMENT-INTERNALS: four `TAIL_GO` stubs folded by #633 were still listed as `X_FAR` stubs.
   - The Loader's New spells switch didn't say it also holds the sequel's nine 8th and 9th-level spells
     (`ravager.py` reads the same setting): label and README row.
2. **Missing**
   - CHANGELOG: #648, #646/#647 (Dev), #636, #626, #619, and the calm stand's try and revert (#634, #637, #644).
     #628 and #640 moved to their merge-order places.
   - PATCH-NOTES: the Options tab's Dark Sun Recompiled section (replacing the GUS-only line), the nine high spells,
     the Eternal Light Coin kept to buy back.
   - FEATURES, PLAYER-GUIDE: the light coin kept to buy back; ITEMS: the Ring of Protection +1's armour rule as on
     the sequel's +3 row. DICE-LOG: #636's kill line. README: the headless Loader's `play.log` in the freeze report.
   - DEVELOPMENT: `ravhigh.py` in the module map, `ring.py`'s item-list helpers, a `prototypes/` row; SCREENS: the
     Options tab's Recompiled section and its variables. New `prototypes/README.md` (58 of 79 scripts were named
     nowhere). RESEARCH-RAVAGER-SCREENS: what the calm-stand revert found.
   - `playtest/logs/README.md` rebuilt: 2 logs and 44 files had no row, rows were duplicated and split over several
     headerless tables. Now one log table (every log once) and one files table.
3. **Pictures**: the README's Dark Sun Recompiled section had none, and no page showed the 16:9 wide view: it now
   has `docs/recompiled-wide-view.png` (the temple fight taken 2026-12-07 for Recompiled's own README, #122).
   PLAYTESTING's options.png recipe has the retake's window size.

## The twelve parts

- **Redundancy**: the nine high spells are in a FEATURES table and the guide's spell list, as the six wizard
  spells are (kept: the guide lists by level, FEATURES says what each does). The guide's status table repeats
  HOW-THE-GAME-WORKS in short; both now agree.
- **Irrelevancy, bloat**: nothing new.
- **Inconsistency**: "Eternal Light coin" made "Coin" everywhere; "Silt Sea Islands", "the Clouds" as elsewhere in
  RAVAGER.
- **Clarity and placement**: `prototypes/` gets a README and a row in DEVELOPMENT's folders table.
- **Patch notes**: every merged change #625-#648 is in the CHANGELOG, every player-visible one in PATCH-NOTES;
  HTML rebuilt.
- **The Loader**: the Options table against `viewer._build_options` (order, labels, defaults, #648's section) and
  `launch.recompiled_switches_env`; the six `.bat` files unchanged and right.
- **The other documentation**: helper figures (`test_dsclog_room`, `test_dsclog2_room` pass); "The game's bugs left
  alone" still right (#625-#648 reach none); TOOLS.md lists all 252 tools; saves/README every save.
- **Missing**: above. `playtest/maps/` is named by PLAYTESTING but not made yet: the first map picture brings its
  README.
- **Screenshots**: 1,100 images under `docs/` and `manual/`, every one referenced, none missing. Opened:
  options.png (has the Recompiled section), combat-log.png (panel open), dicelog.png, creation-store-recall.png
  (a recalled roll with a class: right for its text), creation-weapons.png, look-box.png. No picture shows the
  reverted calm stand.
- **Tables**: the Options table, the nine spells' levels and dice (`ravhigh.py`), the light coin's 500, the sky
  kits' figures (`kits.sky_level`). Not checked: the ITEMS price table's figures against data.
- **Features**: FEATURES, the README and the guide agree on #626, #628, #632, #633, #648.

Is anything missing? After the fixes, no: #649 and recompiled #141 are not merged yet and get their lines when they
are. Are items where they belong? Yes; the one homeless folder (`prototypes/`) has a page now.

## Dark Sun Recompiled (its pull request)

CHANGELOG entries for #134, #139 and #140; PLAYING.md: `DS_WIDE_ZOOM`, edge and wheel scrolling, the glide, the
program drawing the pointer in the wide view, and the Loader's Options section with its seven variables;
tools/proto/README names every script; three orphan pictures removed (SSI's logo, the TSR screen, an empty VIEW
CHARACTER screen). For its README rewrite (#122, held for the 0.2.0 release): add the glide and point to the
Loader's Options section for the wide view and zoom. Unverified: SHATTERED-LANDS-WIDE.md's night-tint sentence
"the live centre has already passed through its own drawing path" after #139 drew the centre from passes.

## Structure (a second pass, for placement, duplication and size)

**Done in this pull request** (safe moves, no fact lost):
- CHANGELOG 225 KB to 59 KB: #487 (2.20.0) and older moved to CHANGELOG-archive.md, the release links pointed
  there. Five headings (#520-#531) got the "(merged DATE)" link the file's own rule asks for.
- PLAYTESTING: the creation screen's "figure at the top" recipe was split in two by two unrelated bullets; joined
  again, and the sequel's Roost rest moved to RESEARCH-RAVAGER beside its resting notes.
- FEATURES' Engine section repeated the README's words on the wide view: now a link. The README's Recompiled
  section lost the 0.1 alphas' history. RAVAGER and FEATURES lost "Daaki's ask/rule/choice" attributions (the
  changelog keeps them).
- New indexes: `reports/README.md` (every report, the reviews newest first) and `release-notes/README.md`.

**For Daaki to decide** (bigger reorganisations, each a few hours and many links):
1. **Which page holds the rules.** FEATURES (143 KB) says "the player's guide has the rules"; the guide (162 KB)
   says "the features page has every rule in full". Both do: weapon traits (FEATURES:461-569 against the guide's
   2253-2317), thieving (FEATURES:1449-1536 against 1389-1681), backstab three times (with HOW-THE-GAME-WORKS).
   Proposal: the guide holds the rules, FEATURES shrinks to a catalogue of at most four lines a feature (what, its
   switch, the sequel, a link): about 20-25 KB less, and the 98 "In Wake of the Ravager" lines go into one table.
2. **The README's Options table** (15 KB, 66 rows) describes every switch again: keep the label, default and when
   it applies there and the description in FEATURES (about 5 KB less).
3. **HOW-THE-GAME-WORKS** says it covers the original game but holds a mod change, "Spells and psionics as the
   manual describes them" (14 KB, lines 829-986): move it to the guide's Magic section.
4. **Contributor pages by subject**: DEVELOPMENT-RULES (195 KB) into rules and characters (creation, starting
   gear, thief skills, hiding); DEVELOPMENT-CONTENT (162 KB) splitting off graphics; DEVELOPMENT-SCREENS' engine and
   memory-file part (19 KB) to INTERNALS.
5. **PLAYTESTING (199 KB)**: its 251 "before DATE it did X" sentences to HISTORY.md, as its own rule says, and its
   research recipes under "Pictures for the docs" (night probe, shimmer, dust, palette) to RESEARCH-PICTURES:
   about 35-50 KB less.
6. **CHANGELOG's Unreleased entries**: 32 of 66 break the file's "kept short" rule (symbol and test names, byte
   counts); rewrite them to a few lines each before 2.21.0.

**All six made** (Daaki chose "All six", 2026-12-07; pull request `claude/docs-restructure`):
1. The guide holds the rules; FEATURES is the catalogue (143 KB to 122 KB): 34 rule entries cut to a few lines,
   every fact only FEATURES had moved into the guide. The sequel's "In Wake of the Ravager" lines (98) became one
   table, RAVAGER's [Every feature in the sequel](../obsidian-edition/RAVAGER.md#every-feature-in-the-sequel); each
   FEATURES entry ends "Both games" or "Shattered Lands only".
2. README's Options table: a short link column in place of descriptions (about 2 KB: the labels must stay the
   Loader's own words, `test_optionstable`).
3. "Spells and psionics as the manual describes them" moved from HOW-THE-GAME-WORKS to the guide's Magic section.
4. New DEVELOPMENT-CHARACTERS.md (from RULES: weapon specialization to pockets) and DEVELOPMENT-GRAPHICS.md (from
   CONTENT); the engine section moved from SCREENS to INTERNALS. Every heading kept, links rewritten.
5. PLAYTESTING 199 KB to 187 KB: its "before DATE it did X" history to HISTORY.md, research with pictures to
   RESEARCH-PICTURES. Most of its dates are log citations, which stay; moving the sequel's recipes to the
   RESEARCH-RAVAGER pages would take another 20-25 KB.
6. CHANGELOG's Unreleased entries rewritten to a few lines each (36 KB to 25 KB), none dropped.
