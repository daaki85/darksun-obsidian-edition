# Docs review, 2026-12-06 (evening)

The project skill `documentation-review`, over `origin/obsidian-edition` at #622: what merged since this morning's
review ([docs-review-2026-12-06.md](docs-review-2026-12-06.md), #602), #603 to #622, and that review's leftovers.
Three reviewers split by file: the release record and the Loader's pages; the player pages; the contributor
pages, the pictures and the links. Dark Sun Recompiled's docs were reviewed in the same pass (its own pull
request). Nothing was played.

## Fixed

1. **Wrong or stale**
   - PATCH-NOTES: "L shows the combat log" (twice): since #620 the panel is shown from the first start and **L**
     hides it (`dicelog.py` `combat_log_open is not False`).
   - PATCH-NOTES and DEVELOPMENT-RULES: "past the pens' guard" / "the guard warns": Merzol since #604
     (`haysneak.GUARD`).
   - FEATURES (Day and night off): "a fire cleric" casts a level higher: every fire priest since #605
     (`daynight.FIRE_PRIESTS`).
   - PLAYER-GUIDE: backstab "a light one, as a short sword or a dagger" against the same page's "no heavier than a
     long sword".
   - RAVAGER: the open-sky maps "count as daylight" (hiding is halved only by day now); Thorns of Binding "1 turn +
     1 a level" (1 turn + 1 turn a level, `RAV_SPELL_FIXES`); Bestow Curse "until removed" (it no longer wears off
     after a turn a level; Shattered Lands' Remove Curse doesn't end it, HOW-THE-GAME-WORKS). CHANGELOG and
     PATCH-NOTES worded the same.
   - obsidian-edition/README Recompiled section and DEVELOPMENT module map: the item parchment's rows are DSI4
     since #616, with full names, traits and blurbs (`widesheet.item_rows`).
   - `daynight.py` docstring: SUN_ONLY holds three maps, not the pens alone (morning leftover 8).
2. **Missing**
   - CHANGELOG: no entries for #607 (hiding ends with the fight), #608 (the sequel's combat log letters), #613 (the
     sequel's spells by its own manual); a Dev line for #610 and #617.
   - PATCH-NOTES: Recompiled's wide view's words from the Loader (#605, #606, #616); the freeze report writing itself
     on Recompiled (#622); the thief's sounds in both games (#611); a [Fixed] item for the sequel's spell records
     (#613).
   - FEATURES and PLAYER-GUIDE: #607; the purse's jingle on S; the haystack is Shattered Lands' alone; a pointer to
     the wide view's words; with a ring of protection, leather +1 gives plain leather's AC (Inixhide log, #617).
   - obsidian-edition/README: a row for the combat log's panel (shown, seven lines, remembered); DICE-LOG: the
     line the Loader writes when it makes a freeze report itself (`freeze.Watch`).
   - DEVELOPMENT-RULES: #607's contributor note; DEVELOPMENT-CONTENT: the arena prisoner's script repair (#614);
     DEVELOPMENT module map: `freeze.py`'s status record and automatic report.
   - playtest/logs/README.md said it lists every log; 84 were missing. Now every log has a row.
   - Both READMEs' first lines name Dark Sun Recompiled beside DOSBox (morning leftover 6).
3. **Duplicated**: RAVAGER repeated three "as in Shattered Lands" sound sentences in a section that lists only what
   differs; cut.
4. **Tables**: PLAYER-GUIDE magic-weapon table, psionicist row (morning leftover 4): right as it was. Greenbright and
   Shadowseeker are metal short swords, whose type's class list (0x1672, `npcitems.TYPES`) has no psionicist bit;
   the row now says why.

## The twelve parts

- **Redundancy**: the RAVAGER sound sentences. Checked: lights, hiding, the combat log default across README,
  FEATURES, PLAYER-GUIDE, PATCH-NOTES, CHANGELOG.
- **Irrelevancy, bloat**: nothing new this round; #616's changelog entry cut to the file's short style.
- **Inconsistency**: the fire priests, Merzol, backstab weight, Bestow Curse and Thorns of Binding, above.
- **Clarity and placement**: the wide view's words have a pointer from FEATURES; the README stays their home.
- **Patch notes**: CHANGELOG and PATCH-NOTES agree with every merged change since #602; HTML rebuilt.
- **The Loader**: Options table against `viewer._build_options` (order and defaults); freeze report (8 s, 15 s)
  against `freeze.Watch`; `.bat` names.
- **The other documentation**: helper figures (`test_dsclog_room`, `test_dsclog2_room` pass); "The game's bugs left
  alone": #609's new picker doesn't reach the 58019h entry; TOOLS.md and saves/README list everything.
- **Missing**: above.
- **Screenshots**: all 1,099 images under `docs/` and `manual/` referenced, none missing. Opened `options.png`
  (still stale, on the retake list) and `combat-log.png` (current: panel open, as #620). No docs picture shows the
  wide parchment, the wide creation panel or the sequel's log colours.
- **Tables**: the psionicist row, the race table, the Options table, FEATURES' Day and night list.
- **Features**: every player-visible change since #602 is in FEATURES or its proper page.

Links: a script over every .md file and `test_doclinks`: no broken link or anchor, no link to the game, the sequel
or the walkthrough.

## Left for the owner

1. `dsloader/spelltexts.py:105` (the mod's Bestow Curse text) says "can be reversed with dispel magic or remove
   curse"; HOW-THE-GAME-WORKS says Shattered Lands' Remove Curse doesn't end it. One is wrong: needs a check in the
   game.
2. GAME-BUGS's and RAVAGER's `blob/obsidian-edition/reports/...` links (morning leftover 5) stay: shipped pages may
   not link outside the zip (`test_shipped_pages_stay_in_the_zip`), and `manual.py` turns them into the release
   tag. Side effect: a report added since the last release (`ravager-spells-against-the-manual.md`) is a 404 in the
   online manual until the next release.
3. RAVAGER's open-sky map list leaves out Limbo, which `ravlog.RAV_OUTDOORS` has.
4. PATCH-NOTES' Options item says the switches, the combat log's level and the red ring are "all on by default";
   the red ring's default is "under the enemy".
5. About 85 images in `playtest/logs/img/` and `reports/` that nothing names (outside the zip).
6. `docs/options.png` still lacks Day and night and GUS patches (retake list).

## Not verified

The sequel's thief sounds on T and S (from #611's entry), #608's colours, each #613 value against its byte (from the
code's comments and the report), the prisoner's reply being the leader's name.
