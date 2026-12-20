# Weekly documentation review (2026-12-20)

Routine run. Scope: everything merged since the last review (`reports/docs-review-2026-12-17.md`, base
`e42eb1d2`), mod pull requests #1004 to #1156, which take in the published 2.21.6 and 2.21.7 releases. Method:
`.claude/skills/documentation-review/SKILL.md`, three reviewers by file (release record, READMEs and the Loader's
page; player pages and pictures; developer pages, playtest guides and reports), every changed claim checked against
the code. Branch `claude/docs-review-2026-12-20`. The published release notes were read, not changed.

## 1-4. Redundancy, irrelevancy, bloat, inconsistency

- DEVELOPMENT-AREAS repeats AREA-EDITOR's player steps almost one for one ("Make a first map", "Connect a doorway",
  "Borrow pictures", the reveal paragraph, "What goes in a layout" / "Writing lines"). **Left for the owner**
  (proposal below).
- CHANGELOG's 2.21.6 section used `**Fix:` on 11 headings; the preamble's label is `**Fixed:`. Fixed.
- The connection light's off state is "dark" (LOADER), "hollow" (2.21.6 notes). Harmless; left.
- No "says so" wording, no `blob/main` link, no American spelling found in the changed pages.

## 5. Clarity and reorganisation

- PLAYTESTING: Codex's area-test blocks sat inside the checklist (between step 7 and "After a play"), between the
  Controls heading and its list, and at the end of "Pictures for the docs". Moved, as bullets, beside the other
  area-test recipes before Walking; the Kraxis bullet moved to the end of Loading and saving. No anchor pointed at
  the removed headings.
- DEVELOPMENT-CONTENT: "Restored people and answers" (#1131/#1138) had been put at the top of "The game's script
  bugs", so the older script-bug notes read as part of it. Moved to the section's end.
- PLAYER-GUIDE: the "Make your own area" line broke the intro between the Wake paragraph and "These four pages";
  moved below it.
- AREA-EDITOR described the screenshots' own layouts as "this folder", as if the reader had them; now "in the
  picture".
- **Left**: FEATURES' headings still follow the Loader's old sections (In the game, Rule changes, More character
  customization) while the intro promises the Options tab's order. Renaming breaks anchors other pages link to:
  rename with the links, or soften the intro.

## 6. Patch notes

PATCH-NOTES had nothing on six 2.21.6 changes; added, each checked against its CHANGELOG entry and the 2.21.6 notes:
looking round in the enemies' turns (#1058), Make your own area (#1041 and the editor rounds), the restored
conversations and visitors (#1083, #1093), script slips in Shattered Lands and in the sequel (#1075), spell slots past
20th with the thief's illusions (#1053, #1063). CHANGELOG coverage: every PR since `e42eb1d2` has an entry or is a
release fold-in, playtest-only or a Codex test PR. Version 2.21.7, the status line, README's What's new and the
release headings agree with GitHub. `patch-notes.html` and `manual/` regenerated.

## 7. The Loader

Checked LOADER's Options table against `viewer.py` after #1151 (sections, the red ring box, aoo_count, the wide
view greying smooth scrolling, zoom and map edge, Restore defaults asking first, the connection light in `theme.py`).
Fixed: "Settings Restore defaults leaves alone" still said the squares "with their switch on" (the switch is gone;
`dicelog.show_squares` is always on); README said only the engine choices are greyed in a Loader opened from
Recompiled (the whole DOSBox section is: `engine_controls`), and "The DOSBox section has two choices for DOSBox" now
names Picture and Music. The `.bat` names (#1057, `Area Editor.bat` #1148) match the folder.

## 8. The other documentation

- DEVELOPMENT-MODULES lacked 21 modules (`areaart`, `areacheck`, `areaeditstory`, `areaitems`, `arealimits`,
  `areapowers`, `areas`, `areasheet`, `areastory`, `editor`, `editormenu`, `isles`, `islesart`, `islesrules`,
  `regionmap`, `ssiart`, `kraxis`, `ravfist`, `ravtexts`, `storyitems`, `manualsearch`). Added, with a new group
  "The area editor and the Grey Isles".
- DEVELOPMENT: folder table (`art/`, `grey-isles/`, `areas/`, `Area Editor.bat`, AREA-EDITOR), twenty manual pages
  with `area-editor.html` and the search box, the release zip's contents and left-out list.
- DEVELOPMENT-AREAS: an absolute `tree/` link made relative; "808 native flags" (the game's stop at 755; 0-807 is
  the game's and the Loader's).
- reports/README and playtest/logs/README: the unlisted reports (area limits, Grey Isles creatures, assets, stats,
  round 7, spells review, cut content) and four logs added.
- The Grey Isles art READMEs ship in the zip but linked `../../../reports/...`, which doesn't: now GitHub links at
  `obsidian-edition`.
- The skill's page list now names AREA-EDITOR, DEVELOPMENT-AREAS, the area editor pictures and the search index.

## 9. Missing

Fixed: player docs for the people's weapons (#1137: PLAYING-WITH-THE-MOD, FEATURES, RAVAGER row), the restored
conversations (#1083/#1093: GAME-BUGS section), the enemies'-turn look round in RAVAGER's sequel table, the Draj
customs and prize senders (#1077), the two spell icons (#1055), a FEATURES entry for the area editor, the Dragon
Kings' slots past 20th in RAVAGER's class-tables row. **Left for the owner**: developer docs for `tables.DK_WIZARD_TENTH`
/ `DK_PRIEST_HIGH` (#1053) in DEVELOPMENT-RULES, and a CONTENT section for the sequel's own high spells and Bigby's
Fist (`ravfist.py`, `ravtexts.py`, #1022).

## 10. Screenshots

To retake (added to DEVELOPMENT.md's release retake list; not retaken here):
`docs/area-editor/sl-ground-1x.png` and `wotr-objects-2x.png` (no **Free areas** / **Scripts** buttons, no Isles or
unused SSI art panes), `docs/area-editor/talk.png` and `trigger.png` (no **Items** button or rest options; the talk
pane shows an item list). Still right: `modal-sl-free.png`, `modal-wotr-free.png`, `merchants-calendar.png`,
`calendar-in-game-sl.png`. Stray: `playtest/logs/files/2026-12-17-ravager-reverse-winds-tab.png` (referenced
nowhere), `reports/chitinward-*.png` at the reports root.

## 11. Tables

Checked: MAGIC's slot table 20-30 against `tables.py` (`RAV_*_SLOTS`, `DK_*`), the thief's illusion slots and spells
(`kits.ROGUE_SLOTS`, `RAV_ROGUE_SPELLS`), KITS' Shinobi (23 spells, slots 7 7 7 7 6 5 3), CHARACTERS' thief XP to
30th, AREA-EDITOR's door, item, gythka and face numbers against `tests/test_areas.py` and the modules, the Festivals
prize table against `festivals.PRIZES`, DEVELOPMENT-AREAS' limits against `areastory`/`areaitems`/`arealimits`.
GAME-BUGS' Kraxis row rewritten in the table's style (the sequel column said "No Kraxis.").

## 12. Features

FEATURES: Day and night is under **On the map** since #1151 (said In the game, twice); entries added for the area
editor and the people's weapons. PLAYER-GUIDE no longer says the squares have a switch.

## Is anything missing? Are items where they belong?

Missing after this pass: the two developer sections in 9 and the four pictures in 10. Placement: right after the
moves above, except DEVELOPMENT-AREAS' overlap with AREA-EDITOR (cut its player steps to links, keep the layout JSON,
compiler, GPL, limits and offsets; give it the developer pages' "Part of the developer's guide" line and a contents
list) and ROUTE's water notes, which call (872,808) both a fire ring and a well.

## Not verified

Steady pace on Recompiled (not played); DEVELOPMENT-AREAS' DS addresses, stock offsets and bank byte totals (measured
in a game); AREA-EDITOR's "class 17 is reserved for intellect devourers" and the lit fire at night; the restored
content's details (taken from CHANGELOG and DEVELOPMENT-CONTENT, not a play).

## Tests

Full suite: 4444 passed, 592 skipped; 2 subtests of `test_codex_832_835` fail and `test_party_zoom_reset` can't
import tkinter here, both as on the base branch.
