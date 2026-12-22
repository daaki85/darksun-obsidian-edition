# Documentation review before 2.21.6 / 0.2.6 alpha (2026-12-17)

Daaki's ask: "Do a documentation review for all the changes made." Scope: everything merged since 2.21.5 and
0.2.5 were published, mod pull requests #903 to #1003 and Recompiled #235 to #270, plus the release drafts (mod
#920/#919, Recompiled #248), read only. Method: `.claude/skills/documentation-review/SKILL.md`, four reviewers by
file (release record and READMEs; player pages and pictures; developer and playtest pages; Recompiled), every
changed claim checked against the code. Fixes: mod branch `claude/docs-review-before-2-21-6`, Recompiled branch
`claude/docs-review-before-0-2-6`.

## Fixed: wrong statements

- LOADER.md named the Spells and Dialogue tabs, which #1002 removed (the intro and the Save... line), and said the
  game's font is used only for the title (since #984 the cards' names and short readings use it too).
- RAVAGER.md: "The Loader's Dialogue and Journal tabs": the Journal tab only.
- PATCH-NOTES.md showed the combat log's date as `Day 47, 14:20`; since #945 it is `16 Fortuary, 14:20`.
- CHARACTERS.md: "5000 rests make a party 5 to 9 years older". At 8 hours a rest, 5000 rests are about 1,667
  days: 4 or 5 years of 375 days.
- CHANGELOG: "with *Ages and magical aging* on": ages have no switch.
- DEVELOPMENT-RULES and -GRAPHICS counted the clock from "08:00 of day 1". `tyrcalendar.START_DAY` puts the clock's 0
  at 08:00 of 15 Macro (day 105) in Shattered Lands, 15 Octavus (day 230) in the sequel. The same fix went into
  `playtest/clockset.py`'s header (TOOLS.md regenerated), RESEARCH-PICTURES' autosave name and
  `dsloader/quicksave.py`'s docstring.
- Recompiled: the picker's transfer buttons are **Obsidian Loader** and **SSI transfer** under the heading
  *Transfer a party* (`runtime/main.c:601,605`, `picker.c:199`), not "a fifth, Transfer a party" (README, PLAYING,
  TEST-SESSION, BUILDING, START-HERE). The build window is the program's own since #265, titled "Dark Sun Recompiled -
  Building", and Escape hides it while the build goes on (PLAYING, DESIGN). The failed-build message is **The build
  stopped** with **Show the log** (`build.c:719`), not "... could not be built". The build question's hover
  brightens the stone (#270), not "a double gold edge".

## Fixed: missing documentation

- PATCH-NOTES had nothing on the Calendar of Tyr, festivals, birthdays on the 375-day year or lights lifted by day
  only.
- CHANGELOG had no entry for #985, #949 or #953.
- RAVAGER's "Every feature in the sequel" had no Festivals row (in the sequel: the days, the log line, the shops'
  10% off and three greetings in Tyr; no arena, no prizes).
- LOADER.md didn't mention the connection light (green attached, amber while Recompiled builds, dark otherwise).
- Developer pages: new sections for the Calendar of Tyr opened from the log's date (DEVELOPMENT-SCREENS) and for the
  festivals' scripts and objects (DEVELOPMENT-CONTENT); the For developers switch in INTERNALS' Mapping memory;
  `calendarboard` and `calendarscreen` rows in DEVELOPMENT-MODULES.
- Recompiled: the calendar and the Loader transfer need Obsidian Edition 2.21.6; `DS_CALENDAR`, `DS_PROGRESS_SHOT`
  and `DS_METER_EXE` added to DESIGN.
- Credits: Codex's Loader stone look and calendar picture (mod README), and its Recompiled stone art (Recompiled
  README, whose issue list "#179 to #183, #187" was long out of date).

## Fixed: structure

- FEATURES' Festivals entry had grown to 25 lines and a table, against the catalogue rule. The text and table moved
  to PLAYING-WITH-THE-MOD's new Festivals section; FEATURES keeps four lines, **Always on**, with More: and How it
  works: links.
- The start days were told in four places; CHARACTERS and Day and night now link to the Calendar of Tyr section.
- DEVELOPMENT-MODULES listed five outfit modules twice; `aoo.py` sat under Docs generation (now Rules).
- The two loose artwork lines in each README merged into the licence paragraph.
- "Says so" wording removed in PLAYTESTING, RESEARCH-CODE, RESEARCH-PICTURES, logs/README, CLAUDE.md, an older
  CHANGELOG entry and HOW-THE-GAME-WORKS, and in Recompiled's CHANGELOG, DESIGN, PLAYING and STATUS-HISTORY.

## Pictures

- Recompiled `docs/img/picker-hover.png` and `build-question-hover.png` showed the flat picker of before #266-#270
  (five rows, no headings). Replaced with Codex's current captures from `docs/stone-buttons/` and alt texts rewritten.
- Mod `docs/wide-creation-sl.png` (#907) predates birthdays: it shows AGE but no BORN line, which CHARACTERS.md
  describes. Needs a retake on Recompiled 0.2.6 (left open).
- Every picture the mod's pages reference exists; none in `obsidian-edition/docs/` is an orphan. Opened and matching
  their text: calendar-of-tyr, calendar-in-game-sl, calendar-in-game-ravager, celgor-shop, pens-asks,
  pens-asks-dead, journal, dicelog, options.

## Left open (not docs fixes)

- The Loader's labels "GOG's DOSBox 0.74, which comes with the game" and the speed "GOG's own (...)" have GOG in a
  label. They are `viewer.py` texts that LOADER's Options table must copy, so this needs a code change.
- Recompiled `docs/stone-buttons/`, `picker-polish/`, `meter-polish/`, `picker/`, `progress/`: about 24 MB of pull
  request before/after pictures on `main`, linked from nothing outside themselves, 16 of them byte-identical
  duplicates (all `picker-polish/before-*` = `picker/after-*`; `meter-polish/before-ds*` = `progress/after-ds*`),
  and `picker/`, `picker-polish/` show looks since replaced. Proposal: delete them from `main` (the pull requests
  keep them at their commits).
- Recompiled: the SmartScreen text and the picker's description are each in three or four places (README, PLAYING,
  START-HERE, TEST-SESSION); PLAYING should be the one home.

## Release drafts (sent to the release thread; not edited here)

Mod #920: PATCH-NOTES needs this branch merged in; CHANGELOG lacks #985/#949/#953 (added here); the notes'
"though it weighs 20" should say 2 lb and read as by day only; "The memory tabs and Memory tools" should be "The All
fields and Memory tools tabs"; the helm-band line is narrower than the change (no-outfit poses too); "hit points set
anew (Celgor at the start and end of the opening show)": the CHANGELOG and test cover the end only.

Recompiled #248: the notes tell players to Allow a Defender alert, against README and PLAYING (#261: don't
override, report it); "Transfer a party (marked OBSIDIAN EDITION) ... the second button" should name **Obsidian
Loader** and **SSI transfer** (CHANGELOG lines 18 and 23 too, the latter also "said so"); the Born date is on the
THAC0/AGE row, not under it; no CHANGELOG entry for #261; the README summary leaves out the calendar, the transfer
and the new picker and build window; "a build now has a window" should say its own window with the real progress; on
Linux the log goes to standard error.

## Checked and correct

Calendar facts (`tyrcalendar.py`: 375 days, festivals on days 121, 246, 371, Highest Sun day 1, Lowest Sun 188,
start days 105 and 230, years Priest's Defiance and Wind's Reverence); calendar keys (`calendarscreen.py`, and
Recompiled's Left, Right, Home, Escape); festival prizes, greeters and discounts (`festivals.py`); pickpocket lights
(`pickpocket.py`); transfer (`__main__.cmd_transfer`, Recompiled `loader_transfer`); LOADER's Options table
(`test_optionstable`), tab order and keys (`viewer.py`); helper limits (`test_dsclog_room`, `test_dsclog2_room`);
DEVELOPMENT-MODULES against `ls dsloader/`; TOOLS.md against `tools_index.py`; logs and saves READMEs complete; every
link and anchor (`test_doclinks`, Recompiled `tools/check_doc_links.py`); no game or walkthrough links.

Not verified in play: the calendar and festivals' behaviour in game (the new developer sections are from the code),
the prizes landing in front of the hut's chests, and the new Recompiled windows on Windows.
