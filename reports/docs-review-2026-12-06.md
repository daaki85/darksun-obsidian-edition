# Docs review, 2026-12-06 (weekly)

The weekly documentation review by the project skill `documentation-review`, over `origin/obsidian-edition`
at #600, focused on what merged since round seven (2026-11-30 01:08 UTC): pull requests #446 to #600, above all
#529 to #600 (2.20.1 to 2.20.4, then day and night, the lights, the night rules, psionic defence modes, the elf
bonus, Recompiled's wide view). Three reviewers split it: the release record and the Loader's pages; the player
pages; the contributor pages, the pictures and the links. Fixes on branch `claude/docs-review-2026-12-06`.

## Fixed

1. **Factually wrong**
   - `README.md` (Dark Sun Recompiled): said DOSBox's window size and full screen don't apply to Recompiled. Since
     #593 the **Game window** choice does (`launch.recompiled_window_env`, `DS_WINDOW`, `DS_FULLSCREEN`).
   - `FEATURES.md` (Day and night): a fire cleric's sun bonus said "or in the roofless slave pens". It holds in
     three Shattered Lands maps (`stealth.SUN_ONLY`: the pens, the Gemfields, the serfs' field), none in the sequel.
   - `PLAYER-GUIDE.md` (races): "with Day and night on" read as if the fire cleric's bonus needs the switch; off,
     every hour is day (`stealth.night`), so it always holds under the sky.
   - `PATCH-NOTES.md` (Improved Thieving): "halved in daylight (by day only, whole at night)" replaced by what the
     code does: halved by day under the sky, at night by a lit light (`stealth.carried_light`), drowsy people at
     night +10 (`pickpocket._drowsy`, `haysneak`); the hay marked Shattered Lands only.
   - `DEVELOPMENT-INTERNALS.md` (DSCLOG's header): the field list stopped at +1893 and gave +1901 as next; it now
     names `NIGHT_OFF` +1901 and `FIRE_SUNS` +1903, next +1904 (`dos/dsclog.asm`).
   - Root `README.md` "What's new" linked `reports/light-sources/npcs/README.md`, a file only on an unmerged Codex
     branch, and called merged work "in testing". Now a short line on what the next release brings.
   - `FEATURES.md` linked the unmerged branch `codex/world-light-trial`: removed.
2. **Missing**
   - `CHANGELOG.md` Unreleased had no entry for #563, #571, #576/#582/#598 (Recompiled's wide-view text), #586,
     #587, #589, #593, #595. Added, short, in the file's style; the #580 stack's bulleted "New in both games" and
     "Dev" blocks rewritten in the same style.
   - `PATCH-NOTES.md`: day and night, the lights and the hour's rules were an untagged block (the generator only
     reads tagged items) in a marketing tone; now three **[New]** items. Added: the lights to carry and where they
     are, the Eternal Light Coin in Pehtucl's chest, Recompiled's 16:9 window sizes, Ar'Anda's Shadowseeker, the
     floor drawn a row short (#592).
   - `README.md` Options table: no **Day and night** row and no **GUS patches** row (`viewer.py:470`, `:641`);
     Restore defaults keeps the GUS patches (said now).
   - `FEATURES.md`: Day and night had no **Switch** line and no sequel line; the elf's +1 (#585) had no entry (now
     "Elves' weapons", in the list of the mod's own choices).
   - `DEVELOPMENT.md` module map: eight modules missing (`nighttint`, `lightslot`, `torchfuel`, `lightart`,
     `worldlights`, `npclights`, `widesheet`, `creationinfo`).
3. **Duplicated**
   - The psionic defence table and its rules were in full in both FEATURES and the player's guide: the table now
     lives in PLAYER-GUIDE#psionics (with the sequel line), FEATURES links it.
   - FEATURES' carried-lights paragraph and the lantern square's notes were word for word in ITEMS#carried-lights:
     FEATURES keeps the radii and links ITEMS; a second "a rest refills every torch" paragraph cut.
4. **Pictures**
   - Orphan `docs/class-outfits/equipment-staged-map.png` (flagged in round seven too; it shipped in the zip):
     moved to `playtest/logs/img/`, beside the one log that uses it.
   - Stale, put on DEVELOPMENT.md's release retake list: `docs/options.png` (no Day and night switch, no GUS
     patches row) and `docs/bonescale.png` (inventory without the lantern square).
   - Checked current: `inventory.png`, `inventory-ranger.png` (crops leave the square out),
     `creation-store-recall.png` (no lantern square, as #591), `use-slots.png`, `dicelog.png`, `gear.png`,
     `rings.png`, `weapon-of-choice.png`, `outfits/cilla.png`. No picture yet shows day and night or the lights.
5. **Writing**: `ITEMS.md` carried lights' contributor wording ("another resource modification ... its empty
   frame") made plain.

## The twelve parts

- **Redundancy**: the two above. Checked: lights (FEATURES, ITEMS, PATCH-NOTES), psionic defence (FEATURES,
  PLAYER-GUIDE, HOW-THE-GAME-WORKS: the last is the game's rule with a link, fine).
- **Irrelevancy**: the trial-branch links above. Nothing else found in the pages read.
- **Bloat**: the duplicate blocks cut (about 2 KB). No other cut proposed this week.
- **Inconsistency**: the sun bonus maps, the hiding rule wording, Recompiled's window, all above.
- **Clarity and reorganisation**: lights belong in ITEMS (what and where), the switch in FEATURES, rules in the
  guide; done. Open: no contributor page explains the light system (below).
- **Patch notes**: above; release notes v2.20.4 agree with the changelog's #560; version 2.20.4 everywhere.
- **The Loader**: Options table against `viewer.py` (order, defaults, when a change counts); Recompiled's
  window and GUS options against `launch.py`. One code bug found (below).
- **The other documentation**: the limits table matches the build (`test_dsclog_room`, `test_dsclog2_room` pass);
  "The game's bugs left alone": none of the 19 fixed since; `playtest/TOOLS.md` lists every tool; branch cleanup
  docs match `branch_cleanup.py`.
- **Missing**: above.
- **Screenshots**: above (1,104 images checked by name for orphans and missing files).
- **Tables**: Options table, the psionic defence table (against `PSI_DEFEND` in `dsclog.asm`, `pd_modes` in
  `dsclog2.asm`), the module map; no "n/a" in kit slots; every table in the pages touched has a sequel line.
- **Features**: FEATURES against the changelog since 2.20.4: day and night, lights, night rules, elf bonus,
  psionic defence, Poisoner and spell weapons, Shadowseeker, thri-kreen bodies, two-handed weapons, hay sneak.

Links: `test_doclinks` and a script over all 673 .md files: no broken link or anchor. No `blob/main` link in a
doc, no link to the game, Ravager or the walkthrough.

## Left for the owner

1. **Loader bug** (fixed in the follow-up, branch `claude/docs-review-leftovers`): turning Day and night on or off changes the light at once but not the day-only hiding rule,
   which keeps the old setting until the next start: `viewer._options_changed` sets `dice.night_tint` but not
   `stealth.CLOCK` (`dicelog.py:1153` sets it only in `use_settings`). A one-line fix; a Loader change, so it wants
   the start-up tests. The docs say "next start" for that rule until then.
2. **A contributor section on the lights** (written in the follow-up: DEVELOPMENT-CONTENT#day-and-night-and-lights) (carried and world lights, the lantern square's frame, torch fuel in
   the charges byte, the sites 244 to 255): none exists; the module map points to FEATURES for now.
3. **PLAYER-GUIDE race table**: its sequel line added in the follow-up (the score adjustments checked byte for byte in both executables).
4. **PLAYER-GUIDE magic-weapon table**, psionicist row (Shattered Lands): Searing Blade but not Shadowseeker,
   while the thief's row has both. Unchecked whether the game's item list leaves it out on purpose.
5. **GAME-BUGS.md:265, :277** link `blob/obsidian-edition/reports/...`; that branch is deleted at each release,
   so a relative link would last longer.
6. **READMEs' first lines** describe the mod as running in DOSBox only; Dark Sun Recompiled could be named.
7. **PATCH-NOTES** leaves out fixes to the mod's own work (#594 shields, #581 bodies, #600 Poisoner, #565-#568,
   the dice log): changelog only, by the page's rule. Say if any should be there.
8. `dsloader/daynight.py`'s docstring says SUN_ONLY is the slave pens only; it holds three maps.

## Not verified

The helpers' 2,000 and 2,496 spare bytes in the #580 entry (taken from it); the light sellers and the coin's
places beyond the code's object numbers; the Gemfields' and serfs' field's map numbers (from code comments);
Recompiled's F11 / Alt+Enter (from its docs). Nothing was played.
