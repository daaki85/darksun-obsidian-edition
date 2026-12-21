# Documentation review (2026-12-21)

Daaki's ask: "Start on reviewing and updating documentation (player manual, too)". A full pass by the
[documentation-review skill](../.claude/skills/documentation-review/SKILL.md) over everything merged since the
[20 December review](docs-review-2026-12-20.md): mod #1157-#1241, Recompiled #275-#307. Four reviewers by file
(release record, READMEs, LOADER and FEATURES; the player's pages; the developer pages, playtest guides and
pictures; Recompiled), their reports below, then cross-page fixes and the regenerated manual.

## The main findings

1. **The Grey Isles, Act 1 ships but had no player docs** beyond three Items rows and a patch-notes line. Now:
   [Playing with the mod](../obsidian-edition/PLAYING-WITH-THE-MOD.md#the-grey-isles) (spoiler-free), a
   FEATURES entry, a RAVAGER row (Shattered Lands only), both READMEs, and README's Updating, Uninstalling,
   Troubleshooting and Compatibility notes on a player's own layout for area 1, 19, 20 or 22 now clashing.
2. **Wrong facts fixed**: ITEMS gave Windlash and Arrowbane their old sellers (now the Far Sands crate and the
   Cliff locker, `areastory.gift_owner`); LOADER and DEVELOPMENT-SCREENS said 47 quests (49, `quests.QUESTS`);
   AREA-EDITOR and DEVELOPMENT-AREAS said 17 Isles figures (19, `isles.BASES`); DEVELOPMENT said `areas/` stays
   out of the zip (`.gitattributes` ships Act 1's layouts); Recompiled's STATUS said 23 regression cases (25).
3. **Missing**: GAME-BUGS lacked the sequel's Insect Plague (#1212); the night rule lacked the put-out lamp
   (#1193); the gear table and patch notes still said a bow is drawn for every shot (#1163); six modules lacked
   from DEVELOPMENT-MODULES; Recompiled's CHANGELOG lacked #293, #295, #301, #305 and four entry-list PRs.
4. **20 December leftovers closed**: DK slot tables and `ravfist`/`ravtexts` documented; DEVELOPMENT-AREAS cut to
   the developer's side; ROUTE's fire ring (872,808) and well (1048,808) told apart; stray pictures moved or removed;
   FEATURES' intro maps its headings to the Options sections (headings kept: `#rule-changes` has many links).

## Left open

- **Pictures to retake** (DEVELOPMENT.md's list): the four area-editor pictures of 20 December and
  `docs/area-editor/modal-sl-free.png` (areas 1, 19 and 22 are taken in every SL install now).
- **`playtest/areas` examples** all use area 1, which Act 1's Cliff takes, so the Loader leaves them out: move them
  to a free area.
- **`pointer.py`'s default point** is inside the docked combat log; seven guide lines give the bare form.
- **Recompiled's pictures in a release copy** link `main` on raw.githubusercontent (all 18): make
  `tools/stage_release_docs.sh` pin them to the tag or ship `docs/img`.
- **PEOPLE.md** has nothing on the Isles' people (Hadra, Toma, the Old Watcher).

## Not verified

Nothing was played. The Grey Isles section (whether a save past the Elven Slavers still reaches the cut, "one fight
wants magic weapons"), the in-hand missiles (#1163), the pointer, shelf and combat-log behaviour of Recompiled, the
DK slots, Bigby's Fist and the skin shading come from the code, the PRs and the play logs.


---

## Reviewer report: release: release record, READMEs, LOADER, FEATURES (docs review 2026-12-21)

**Files read:** root README, CHANGELOG (head and Unreleased in full), PATCH-NOTES (head, World, Graphics, QoL), obsidian-edition/README (intro, What it does, Running it, Files/Updating/Compat/Uninstall, Troubleshooting), LOADER (Characters, Journal, contents), FEATURES (contents, intro, In the game, Rule changes intro, More character customization, New content, engine to Saves, Graphics). Code checked: `areas.py` (install, LAYOUTS, FREE, clash and `requires` handling), `launch.py` (`left_out_line`, the unconditional `areas.install`), `quests.py`/`ravquests.py` (counts), `partyview.attacks_text`, `viewer.py` sections, the layouts in `areas/sl/*.json`, `manual.slug`. Diffs of every PR from #1157 to #1240. The release branch `origin/claude/release-2-21-8` (CHANGELOG, README, PATCH-NOTES) was compared, not changed.

### 1-5. Redundancy, irrelevance, bloat, inconsistency, placement
- **20 Dec leftover (FEATURES headings and the Options sections): fixed.** Other pages link to `#rule-changes` (README, GAME-BUGS, HOW-THE-GAME-WORKS, DEV-INTERNALS), so I kept the headings and rewrote the intro to map them: In the game = In fights, Rule changes + More character customization = Rules and characters, then the DOSBox section, and On the map's two switches told beside game speed. "In the game"'s own intro no longer claims On the map.
- LOADER:76 used the link text "In the game" for `#thac0-saves-and-thief-skills`, which is under Always on. Now names its target.
- Grey Isles naming: PATCH-NOTES and PLAYING say "Elven Slavers", while my lines and ITEMS say "elven slavers' camp". Harmless; left.
- Bloat (proposal): obsidian-edition/README is 66 KB, and its Dark Sun Recompiled section (~200 lines) could become a page of its own.

### 6. Patch notes
- The release branch already has CHANGELOG entries for every PR in #1157-#1240 that has none here (#1161/#1208/#1209 Act 1, #1220/#1221 art, #1226 skin, #1229, #1172, #1173, #1174, #1185, #1188/#1190, #1197, the Dev PRs), plus PR numbers on the Unreleased entries. **So I added nothing to CHANGELOG**: entries here would come out twice when it folds. The missing blank line before "**Fixed: an unlit lamp" (CHANGELOG:177) is also fixed there.
- PATCH-NOTES: the Grey Isles entry now says it has no switch and links to the new FEATURES entry. The Graphics line adds #1163 (a sling or thrown weapon in hand, not a bow).
- **Coordinator**: add a "Docs: weekly review over #1157-#1240" entry under Unreleased for all four reviewers.

### 7. The Loader
- LOADER Journal: "47 so far" is now **49**. `quests.QUESTS` has 49 (the two Grey Isles quests, #1228) and `ravquests` 43. **Not mine:** DEVELOPMENT-SCREENS.md:220 still says "47 quests".
- LOADER Characters tab: the attacks line shows each ready weapon "where their rates differ, by specialization or a bow's own rate" (#1167, `partyview.attacks_text`).
- README: Updating, Uninstalling and Troubleshooting now cover `areas/` (see 9).
- `.bat` names match the folder. `python3 -m dsloader --help` and `dsloader save` run. Since 6e13fa54, `viewer.py`, `settings` and the `.bat` files are unchanged. The Options table was not touched (`test_optionstable` passes).

### 8. Other docs: not in my remit.

### 9. Missing (fixed)
- **Grey Isles Act 1 was in no catalogue.** Added FEATURES "### The Grey Isles, Act 1" under New content: how to reach it, what is there, Always on, More: PLAYING-WITH-THE-MOD#the-grey-isles (another reviewer's new section), Items, How it works: DEVELOPMENT-AREAS#the-grey-isles, **Shattered Lands only**. It is in the contents line too. Also added README "More of Athas" and a line in the root README intro.
- **Updating could break a player's own areas.** Act 1's four layouts ship in `areas/sl` and take areas 1, 19, 20 and 22. Two layouts for one area can't both be built, and `areas.py` drops the clash and any layout whose `requires` is gone, then reports it in the "Started without ..." line. README Updating now says to copy only your own `.json` files and to move a clashing layout. Uninstalling keeps `areas`, and Troubleshooting's "Started without" lists an area.
- README Compatibility now says an older save gets the road too, and one made on the elven slavers' map must leave it and come back first. This is taken from AREA-EDITOR's step 3 and the route notes. **Not played.**

### 10. Screenshots: not in my remit.
### 11. Tables: LOADER's Options table is unchanged and its test passes. README's "What the mod writes" table is right as it stands.
### 12. Features
- FEATURES "What the party wears": a sling or thrown weapon is in hand as the figure attacks (#1163). Checked against CHANGELOG and PLAYING-WITH-THE-MOD's updated row.
- #1187 and #1212's spell changes are in PATCH-NOTES:108-109 and under FEATURES' "Spells and psionics as the manual describes them" link to MAGIC. Correct.
- **Proposal (not mine):** RAVAGER#every-feature-in-the-sequel needs a row "The Grey Isles: Shattered Lands only". PEOPLE.md has nothing on Hadra, Toma or the Watcher. README's page list calls PEOPLE "the slave pens and the arena": add a Grey Isles section, or leave it to PLAYING.

### Fixes made
FEATURES.md (intro, Contents, In the game intro, the new Grey Isles entry after Make your own area, What the party wears); PATCH-NOTES.md (Grey Isles line, Graphics line); README.md (intro); obsidian-edition/README.md (What it does, Updating step 3, Compatibility, Uninstalling step 2, Troubleshooting); LOADER.md:76-78 and :173.

### To regenerate
`manual/*.html`, `manual/search.js` (`python3 -m dsloader.manual`) and `patch-notes.html` (`python3 -m dsloader.patchnotes`). Until then `test_doclinks::test_links_to_the_online_manual_land` fails (it looks for the new `#the-grey-isles-act-1` in the old features.html; the slug was checked with `manual.slug`), and so do `test_patchnotes::test_up_to_date` and `test_manual`. Passing: test_optionstable, test_release, test_manualcheck, test_creationinfo, and test_doclinks apart from that one.

### Not verified
- Act 1 in play: the old-save note, "finds are plainer" with New items off, and the "Started without" wording for a clash (code read only).
- "the expansion SSI planned and dropped", the claim in PATCH-NOTES and PLAYING.

---

## Reviewer report: Player pages: docs review 2026-12-21 (reviewer: player)

**Files read** (whole or the parts the changes since 6e13fa54 touch): PLAYER-GUIDE, PLAYING-WITH-THE-MOD (in full from How the party looks on), MAGIC, ITEMS, GAME-BUGS (Wake's tables), HOW-THE-GAME-WORKS (changed rows), DICE-LOG, RAVAGER (rules, Every feature), PEOPLE (Celgor/Semyon), AREA-EDITOR diff, grey-isles/WRITING-STYLE (checklist, links). Checked against: dsloader/areastory.py (GIFTS, gift_owner), areas/sl/*.json + README, quests.py, festivals.PRIZES, sizes.blade_bonus, dicelog.py (Body Weaponry, doubled line), game.py descriptions, ravager.RAV_SPELL_FIXES, dsclog.asm SPELL_BLADES, spriterelease.py/#1163, #1180, #1193 commits.

### 1-4 Redundancy, irrelevancy, bloat, inconsistency
- Body Weaponry/Flame Blade/Spiritual Hammer/Entangle/Psychic Crush (#1187): PLAYER-GUIDE:627, MAGIC:283-387, HOW-THE-GAME-WORKS tables, DICE-LOG:55/83 agree with each other and with code (1d6+1 large, +1 per 6 levels max +3 = sizes.blade_bonus, +2 undead). OK.
- Bloat (not cut, proposal): CHARACTERS 83 KB, HOW-THE-GAME-WORKS 72 KB, GAME-BUGS 71 KB, ITEMS 71 KB, PLAYER-GUIDE 69 KB.
- WRITING-STYLE: consistent with CLAUDE.md/AGENTS.md (checklist 1-14, item 13 referenced at :257); no external links; nothing from the private repo.

### 5 Clarity / placement
- Grey Isles had NO player page (only three ITEMS rows, AREA-EDITOR's painting sections and a PATCH-NOTES line). Drafted a spoiler-free section in PLAYING-WITH-THE-MOD (see fixes). Spoiler detail (who, XP) is left to areas/sl/README (dev); a spoilers section in PEOPLE.md for Hadra/Toma/the Old Watcher would be the next step if wanted.

### 8 Other pages
- **ITEMS.md wrong since #1222/#1161** (areastory.gift_owner moves the item off its owner): Windlash still "sold by the Bowyer" (:107), Arrowbane "sold by Kel" (:187). Both now in the Grey Isles. Fixed.
- GAME-BUGS lacked the sequel's Insect Plague record fix (#1212, ravager.RAV_SPELL_FIXES "insect_plague_damage"). Added.
- PLAYING-WITH-THE-MOD's gear table said "the game draws the bow when shooting" for every shot; #1163 shows the thrown weapon/sling in hand on a class outfit (spriterelease.py, frames 9-11). Fixed; added #1180's brown wood/leather shields.
- PLAYER-GUIDE's night rule said any brazier/fire/candle lights a target; #1193 counts only lights on the draw list. Fixed.
- Checked, no change needed: ITEMS' Amulet/Great Sword +2/Lotulis +1 rows (#1210) match gift_owner; festival prize table = festivals.PRIZES; Tab section vs #1224 (a fix, text still right); Elven Leader cloak (#1216) ITEMS wording still true; Kalzith (#1184) not named on any player page (as Daaki wants); kreen body colour (#1173) and bare skin (#1226) need no player text.

### 9 Missing
- Grey Isles player docs (fixed: section above). **Not mine, proposed**: a FEATURES entry "The Grey Isles, Act 1 ... Shattered Lands only. More: PLAYING-WITH-THE-MOD#the-grey-isles"; PATCH-NOTES:149 could link to playing-with-the-mod.html#the-grey-isles; CHANGELOG has no entry for #1226 (bare Gladiator skin) — release reviewer.
- DICE-LOG had no example of Magical Stone's "(doubled: ...)" line (#1212). Added.
- Manual page list (dsloader/manual.py:58-77) includes every player page; there is no Grey Isles page to add (WRITING-STYLE is a writer's guide, rightly not in the manual).

### 11 Tables
MAGIC "As the AD&D books" table vs code: right. GAME-BUGS new row in that table's four-column style. Festival prizes: all 5 rows right. ITEMS carried-lights: lantern row gained the Far Sands crate.

### Fixes made
- ITEMS.md:107 Windlash: "in the crate at the camp in the Grey Isles' Far Sands, with the Skimmer Key and a Hooded Lantern" (far-sands.json gift; gift_owner 283 = Bowyer).
- ITEMS.md:187 Arrowbane: "in the locked locker by the wreck on the Grey Isles' Cliff (the Skimmer Key opens it, or a thief)" (cliff.json, gift_owner 107 = Kel).
- ITEMS.md:393 Hooded Lantern: + the Far Sands crate.
- GAME-BUGS.md:344 new row in "The sequel's own bugs": Insect Plague had no damage/no saving throw; now as SL (1 and Afraid on a failed save, no spells for a round).
- PLAYING-WITH-THE-MOD.md: gear table "Bows and slings" (#1163) and shield colours (#1180); new section "## The Grey Isles" (+ Contents link): how to reach (cut in the ridge east of the Elven Slavers), the three areas, Laussa's/the sage's answers, returning foes, rest/water, Journal's "The Grey Isles road", ends at the fall, new items off stand-ins, not in the sequel.
- PLAYER-GUIDE.md:178 lights: "a burning brazier, fire or candle ...; a lamp the game has put out gives none" (#1193).
- DICE-LOG.md:106 example `Zombie takes 6 from Magical Stone (doubled: Magical Stone against an undead), now 7/13 HP` (dicelog.py:2807).

### Needs regenerating
manual/*.html and manual/search.js (`python3 -m dsloader.manual`): tests/test_manual.py::test_up_to_date fails until then. test_doclinks, test_creationinfo pass; my own anchor/path check over all 16 files found no dead link.

### Not verified (game-only)
The Grey Isles section as a whole (not played here): especially that a game saved past the Elven Slavers can still reach it, and "one fight wants magic weapons" (taken from areas/sl/README's "+2 or better"). Which sage has the tunnel answer (menu 211/212) is not named. The #1163 in-hand missile look. Memory: none used.

---

## Reviewer report: dev: developer pages, playtest guides, READMEs (2026-12-21)

**Files read**: DEVELOPMENT-AREAS (all of it), DEVELOPMENT-MODULES (the area and sprite groups), the changed hunks since 6e13fa54 in
DEVELOPMENT, -CONTENT, -GRAPHICS, -INTERNALS, -SCREENS, -RULES (and RULES' Ravager slot paragraph), areas/sl/README,
grey-isles/areas/sl/README, art/grey-isles/README, PLAYTESTING (structure and the diff), ROUTE's water section,
logs/README, saves/README (checked against the folders), AGENTS and CLAUDE diffs. Code checked: areas.py (FREE, install, check_slot),
isles.py, ssiart.FACES, areastory (traps), tables.py, ravager.py (fist_chunks, slots_tenth, resources_fixed), dsclog2.asm (HS_SUMMON), ravtexts, ravfist, spriteskin, .gitattributes.

### 1-4 Redundancy, irrelevancy, bloat, inconsistency
- DEVELOPMENT-AREAS repeated AREA-EDITOR's player steps: "Make a first map", "Connect a doorway", the borrow-pictures steps, the reveal how-to. **Fixed** (below).
- "17 Grey Isles figures" stale: `isles.BASES` has 19 (wall-walker, Old Watcher added), plus 6 SL-only `SL_BASES`. Fixed in AREAS. **AREA-EDITOR.md:91 still says "the same 17 figures"** (not mine: say 19).
- art/grey-isles/README said "five additional talk faces" (six since the Watcher) and described the wall-walker in three places. Fixed.
- DEVELOPMENT-AREAS' trap paragraph said the disarm roll is always the party's best; since #1235 a thief rolls their own with `skill_xp`. Fixed.

### 5 Clarity and reorganisation
- DEVELOPMENT-AREAS: retitled "Development: areas", the developer pages' "Part of the development notes" line and a Contents list; player steps cut to links; "Make a first map" became "The editor and its files" (launch, decimal numbers, blocking bytes, placements, the free areas, saves); "Connect a doorway" became "Example layouts". MODULES' two links moved to the new anchor; no other file linked the removed anchors.
- PLAYTESTING: checklist (steps 1-7) and "After a play" are clean (no pasted recipes). The generic "Testing an area layout" recipe sat below five Act 1 recipes in Walking; moved first. "Private Act 1 route" renamed "Act 1 route" (Act 1 ships).

### 7 The Loader (developer side)
- DEVELOPMENT.md's release-zip paragraph said `areas/` is left out; `.gitattributes` ships Act 1's four layouts and leaves out `grey-isles/`, `areas/sl/README.md` and `trial.py`. Fixed.

### 8 Other documentation
- ROUTE's water notes: (872,808) is the fire ring, the well/fountain is at 1048,808 (round 7 follow-up log, lines 4 and 88). The two bullets are merged and corrected.
- logs/README lacked 3 logs (log-panel-edge-hold, hadra-goes, act-1-follow-ups): added. saves/README: every save is listed.
- CLAUDE.md summary: `pointer.py walk` with no point clicks inside the docked log panel (PLAYTESTING:543). The summary now says `pointer.py walk 60 150`. **Proposal**: change pointer.py's default 250,185 to a floor point. Seven guide lines still give the bare form.
- Strays: `reports/chitinward-*.png` are moved to `playtest/logs/files/2026-11-30-chitinward-*.png` and the link in 2026-11-30-chitinward-icons.md is fixed. `playtest/logs/files/2026-12-17-ravager-reverse-winds-tab.png` is deleted: nothing links to it, and it doesn't show the Tab line its name suggests.

### 9 Missing
- MODULES lacked `areaanswers`, `areaweather`, `areamap`, `spritemelee`, `spriterelease`, `spriteskin`. Added. Every dsloader module is now in the map (`sound-data/` is in DEVELOPMENT's table).
- `spriteskin` (#1226) had no developer docs. Added a paragraph to GRAPHICS "What the party wears". **#1226 has no CHANGELOG entry** (a change players can see: bare Gladiator skin, both games). The release owner should add one.
- 20 Dec leftovers are now done. RULES has the Dragon Kings' tables (`DK_WIZARD_TENTH`, `DK_PRIEST_HIGH`, `slots_tenth` at 693F3h, the old "to 20th, levels 1-9" corrected). CONTENT has a new section, "The sequel's own high spells" (HS_SUMMON's fix for Summoning VI/VII and the Fist, `fist_chunks`/`ravfist`, `ravtexts` SHARED 27 / OWN 21 / FIXED 10), and MODULES links to it.
- New tests and tools: TOOLS.md is current (I ran tools_index.py and nothing changed; drawlights, probecheck and unlist are listed). The new tests are not cited, but most tests aren't (236 of 391), so this is not a gap.

### 10 Screenshots
- Orphan script (`git grep` of every obsidian-edition/docs picture name across the repository): 1122 pictures, none orphaned.
- Opened: area-editor `sl-ground-1x`, `wotr-objects-2x`, `talk`, `trigger` (still out of date as listed), `modal-sl-free` (**newly out of date**: it shows area 1 used by desert.json and 19/22 free, but every SL install now has Act 1 on 1, 19 and 22). I added it to DEVELOPMENT.md's retake list. Also opened `celgor-pens.png` (its text matches kalzith.py) and the three new item icons (fine).
- **The SL examples (`playtest/areas/**/desert.json`) all use area 1, now Act 1's Cliff**: the Loader leaves them out ("it repeats area 1"). This is noted in AREAS' Example layouts. Proposal: move the examples to area 12.

### 11 Tables
Checked: AREAS' free areas against `areas.FREE`, the example door table against both JSON files, the face numbers against `ssiart.FACES`, Act 1's XP/chance/money claims in areas/sl/README against the layouts (35/50 chances, 100/250/1000/1500/2000/3000 XP, 300 cp), the RULES slot figures against `tables.py`.

### Not verified
DK slots in play, the Fist in play, and the skin look (all from code and logs). The thief-trap class test, read from the code comment.

### Tests
test_areas, test_grey_isles, the room tests, test_flagrange, test_quests, test_release, test_version and test_docicons pass. **test_doclinks fails on PATCH-NOTES.md:149**, which links `features.html#the-grey-isles-act-1`: that anchor doesn't exist (not mine; FEATURES or the patch notes need it). test_manual: 10 pages are stale from the player-page edits (regenerate `python3 -m dsloader.manual`). None of my pages are in the manual.

---

## Reviewer report: Recompiled docs review (reviewer: recompiled), 2026-12-21

Repo /home/user/darksun-recompiled, branch claude/docs-review-2026-12-21 (base 4eaa3d2). Scope: PRs #275-#307
(`git log 3ce24db..HEAD`; #285-#307 since the 0.2.6 review) and the player/contributor pages. Not committed.

### Files read
README.md, CHANGELOG.md (Unreleased + 0.2.7/0.2.6), AGENTS.md, CLAUDE.md, docs/PLAYING.md (whole), WIDE-SCREENS.md
(intro, pointer layer, inventory/shop board, window layer), POINTER-TESTS.md, STATUS.md (top), TEST-SESSION.md (mouse),
DESIGN.md (combat log panel), SHATTERED-LANDS-WIDE.md (pointer/panel lines), RELEASE.md/BUILDING.md (test mentions).
Checked against: runtime/wide.c (`wide_aside_point`, shop shelf), runtime/host.c (#301 `hand_move`), runtime/vga.c,
tools/lift.py, tools/stage_release_docs.sh, tests/cases/ (25 files), tests/pointer_check.py, .github/scripts/
branch_cleanup.py, PR bodies #291 #293 #295 #300 #301 #304 #305 (REST API). `python3 tools/check_doc_links.py`: clean
before and after.

### 1-4 Redundancy, irrelevancy, bloat, inconsistency
- PLAYING.md:276 named "issue #296" in a player sentence (process history): removed.
- STATUS.md said 23 regression cases / the creation board's six; tests/cases has 25 (`*-mod-board-class-change`,
  #287): fixed (both table rows, the count, "eight").
- README's feature list and PLAYING's "While you play" overlap by design (README short, PLAYING canonical). Nothing cut.

### 5 Clarity and reorganisation
- docs/POINTER-TESTS.md (added by #293) was an orphan: linked from WIDE-SCREENS' pointer layer, STATUS and README's
  documentation table. SHATTERED-LANDS-WIDE / RAVAGER-WIDE-MAP stay reached through WIDE-SCREENS (fine).

### 6 Patch notes (CHANGELOG Unreleased)
Missing before this pass: #293, #295, #301, #305 (all user-visible) and the entry lists #298 #299 #304 #306. Added five
entries, each from the PR body and code: pointer layer (#293, with the tests #291/#300), combat log beneath the pointer
(#295), no hover light left on off the picture + resize + INT 33h 04 (#301), wide shelf names goods (#305), entry lists
(ds1o-60d70fae; ds1o-c769a066/ds2o-66bf5d56; ds1o-d1f2965d/ds2o-bc55f902; ds1o-5c6cf0f8/ds2o-688864f0, with full mod
PR refs). Added the missing PR numbers to the title-bar entry (#285, Codex's) and pick-buttons entry (#290). Existing
entries not reordered. #294/#302/#307 are contributor rules (AGENTS/CLAUDE): no changelog entry, by the file's practice.

### 7 Loader / start
PLAYING's Obsidian section and Options-tab variable list unchanged since 0.2.6; mod README anchors
(#its-switches-on-the-options-tab, LOADER #the-options-tab-at-a-glance) exist. Nothing found.

### 8 Other documentation
- WIDE-SCREENS "The pointer layer" did not describe #301: added a paragraph (`wide_aside_point`: (160, GAME_EDGE)
  beside a screen, (160,100) in the map's bars; the title bar/grip move; `hand_move` after a resize and after INT 33h
  function 04; scripted points left alone) - checked line by line against wide.c:2466 and host.c.
- DESIGN "The combat log's panel" described only the 4:3 marks: one sentence now says the wide view draws panel then
  pointer on the canvas and restores the map (#295), with links.
- TEST-SESSION's mouse check said the game pointer should "sit under the Windows pointer"; in the wide view the system
  pointer is hidden over the picture and shows over bars/title bar: reworded (one arrow, Windows pointer only off the
  picture, nothing stays lit).
- WIDE-SCREENS' shop shelf (#305) and POINTER-TESTS' cells/answers (#300, #305) were already right.
- CLAUDE.md (#302/#307): WRITING-STYLE link resolves on obsidian-edition; AGENTS.md#pull-request-images exists; branch
  cleanup grace days (2/3) match branch_cleanup.py. No drift; not edited.

### 9 Missing (fixed)
PLAYING "The mouse" bullet: now says the program draws the pointer at the mouse over everything (combat log included),
the desktop pointer over the title bar/edges/black bars with nothing left lit, and the wide shelf naming the good under
the mouse. README: the wide-view bullet gains the pointer/shelf line; the PLAYING pointer mentions "its stone title bar".

### 10 Screenshots
Opened docs/img/picker-hover.png and install/6-picker.png: match their alt text (Exit button, headings, rows).
Other 16 pictures not opened. **Open item, not done (script, not mine)**: README and PLAYING link every picture as
`raw.githubusercontent.com/.../main/docs/img/...`, so the copies in the release zip show main's pictures (already the
title-bar retakes of #285, unreleased) and none offline. Proposal: `tools/stage_release_docs.sh` rewrites `/main/docs/img/`
to the release tag (`/v0.2.x-alpha/docs/img/`) and check_doc_links.py accepts tag URLs; or stage `docs/img` into the zip
and rewrite to relative paths. (I could not identify which "4 images" the coordinator meant; all 18 share the issue.)

### 11 Tables
STATUS' games table (case names vs tests/cases: fixed); README docs table (row added); PLAYING switching-engines table
unchanged. OK.

### 12 Features
README feature list vs CHANGELOG since 0.2.7: title bar (in PLAYING, now named in README's guide line), Linux plain
picker (PLAYING:274-276), pick buttons (board), pointer layer/hover/shelf (added). Nothing else user-visible missing.

### For other reviewers (mod side)
- Mod obsidian-edition/README.md "The inventory and shops in the wide view" has no word on the shelf naming the good
  under the mouse (Recompiled #305, both games). One bullet would do.

### Not verified
All pointer/shelf/combat-log behaviour is from code and PR bodies, not played here. #295's "no trail along the log's
edges" is marked in its PR as still needing a live look. TRANSLATING, BUILDING, RELEASE, PLAN, research/ only spot-read.

### Edits (all uncommitted)
CHANGELOG.md Unreleased (5 entries, 2 PR numbers); README.md:31-33, :121-122, docs table; docs/PLAYING.md:274-276,
:405-411; docs/WIDE-SCREENS.md:45-58; docs/DESIGN.md:380-385; docs/STATUS.md:20,22,29,37-38; docs/TEST-SESSION.md:30-32.

---

## Second pass (Daaki: "Did some docs not end up reviewed? Also screenshots were not checked or updated.")

The first pass read only what the merges since 20 December touched. The second pass:

- **Read in full**: CHARACTERS, KITS, OUTFITS, WEAPON-SPECS, PEOPLE, HOW-THE-GAME-WORKS, GAME-BUGS, FEATURES, LOADER;
  the eight DEVELOPMENT pages; Recompiled's BUILDING, RELEASE, TRANSLATING, PLAN, TEST-SESSION, WIDE-SCREENS, STATUS and
  research README. Fixes: PEOPLE has the Grey Isles road's people (Hadra, Garr, Toma, the Old Watcher); CHARACTERS gave a
  Wake preserver 9th-level spells at most (10th, `tables.py`); WEAPON-SPECS' example rate of fire could not happen;
  HOW-THE-GAME-WORKS said six champions (seven); FEATURES said three items move to the Isles (five, `gift_owner`);
  GAME-BUGS credited the Preserver Engine with three bugs (about forty rows); DEVELOPMENT free sites start at
  NS_IMAGE+156; INTERNALS' global numbers 147-197 belong to the area editor and Merzol's hay; broken or mislabelled
  links in CONTENT, GRAPHICS and SCREENS; Recompiled's parchment rows lacked Damage, and TEST-SESSION named the O key.
- **Every screenshot opened** (101 in `docs/`, 23 in `docs/outfits/`, 26 in Recompiled; the 998 gallery pictures
  regenerated or sampled): 50 out of date. **Retaken (39)**: 20 in the game (Shattered Lands and Wake of the Ravager:
  default-party-gerakis, gear, magic-glint, bonescale, the fountain fight's eight, semyon-escape, ravager-save-pages,
  dust, picture-modes, rings, shadows, whirlwind, steady-pace; log `playtest/logs/2026-12-21-docs-pictures-retake.md`),
  10 outfit pictures (#1226 skin, `docoutfits`), the Loader window, the five area-editor pictures, half-elves and two
  relabelled Ravager sheets. Creatures and items regenerate pixel-identical. CREATURES.md's hand edit moved into
  `doccreatures.py`. The class-outfits gallery is marked as November's design reviews.
- **Style**: every prose line this review added or changed went through WRITING-STYLE.md's checklist items 1, 3, 9,
  11, 12, 13 and 14 (sentences over about 25 words split; British spelling kept; quoted game lines word for word). The
  documentation-review skill now says to do this every time.

**Still to retake**: `floating-charges.png` (no hit landed on Gerakis while Armor lasted, in two waves),
`backstab-see-through.gif` (the trailer's own clip), the five Recompiled wide-view pictures (`wide-creation-sl`,
`wide-map-sl`, `wide-map-ravager`, `wide-zoom`, `recompiled-wide-view`: need a Recompiled build), and Recompiled's
`install/11-mod-extract.png` and `12-mod-folder.png` (the 2.21.5 folder; need Windows). `modal-wotr-free.png` still shows
the dialog's older, smaller look. Tools: `buildcheck.py`'s names-chunk size check is behind the copy's 10050-byte chunk.

**Recompiled's five wide-view pictures** were retaken on a fresh build (`wide-creation-sl` with SPELLS beside WEAPONS,
`wide-map-sl`, `wide-map-ravager`, `wide-zoom`, `recompiled-wide-view`; log `playtest/logs/2026-12-21-wide-pictures-retake.md`).
Found: since Recompiled draws its own title bar and border, `start_recomp.sh`'s 320x240 window no longer matches the
game's pixel positions, so `loadsave.sh` clicks a row too high on Recompiled (RESEARCH-CODE's "the recompiled program as the
target" still says it matches); `ravload_recomp.sh` still works.
