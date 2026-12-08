# Code audit, memory pass and documentation review, 8 December 2026 (the second)

Daaki's ask: "do a code audit, a memory pass, and a documentation review, per repository instructions.
Then, prepare for a new release." The code audit follows `.claude/skills/thermo-nuclear-code-quality-review`,
the docs review `.claude/skills/documentation-review`. Branch `claude/audit-2026-12-08-morning` in both
repositories.

**Scope.** Everything merged since the morning's first audit ([audit-2026-12-08.md](audit-2026-12-08.md),
mod #659, Recompiled #148): mod #660, #661, #662, #663, #664, #665, #666, #667; Recompiled #132, #149,
#150, #151, #152, #153, #154. Read: every changed line of `dsloader/` (art, champions, combatlog, dicelog,
game, immunity, inventoryart, journal, nighttint, partyview, ravlog, sizes, worldgear), `playtest/live.py`
and `toarena.sh`; Recompiled's `build.c`, `build.h`, `host.c`, `main.c`, `picker.c`, `runtime.h`, `wide.c`,
`wide_pointer.c/.h`, `wide_screens.c`; and every doc those pull requests touched, with the pages on the same
features.

## Code audit

### Fixed on this branch

**Recompiled**

1. **`main.c` crossed 1,000 lines** (1,000 before #152 and #154, 1,092 after): the skill's presumptive
   blocker. The picker's Obsidian Edition handed to the mod's Loader (`find-python`'s check, the start on
   Windows and Linux, the game-busy test) is `runtime/loader_start.c` of its own with `loader_start.h`
   (211 lines); `main.c` is 916. `log_move_to` is `main.c`'s, named in the header for Windows.
2. **Copied messages.** "The game starts now without the Loader: no kits, shadows, dust or scrolling" was
   written three times (two Windows cases, one Linux): one `tell_no_loader`. "Not in this copy" was written
   three times in `main.c`: one `tell_not_in_copy`.
3. **Two tests of "is this build current", and the picker's was weaker.** `game_built` (the picker's
   Launch, #154) asked the module's format, its completeness, the routines found since and the mod's helper;
   `build_module`'s second-slot test asked the helper, the patched game and the translation's text. So the
   picker showed **Launch** for a mod game whose patched game had changed, or a game whose translation had,
   and the start then asked to build. Both now ask one `slot_matches(dir, tag, helper, patched, game_dir)`;
   `strings_changed` takes the game's folder rather than reading the global (the picker runs before
   `g_game_dir` is set). `patched_name` joins `helper_name` (the patched game's name was written out twice).
4. **A dead wrapper.** `say()` had no caller left after #152 (every message is `tell_player`): removed, with
   its declaration and the picker's comment that named it. `host.c` declared `tell_player` itself, twice,
   inside functions: it includes `build.h` now.

**The mod**

5. **Three copies of one table.** The class group of each class 1-17 (cleric, druid, fighter, gladiator,
   preserver, psionicist, ranger, thief) was `ravager.CLASS_ROWS` (the sequel's XP rows), #664's
   `inventoryart.CLASS_GROUP` (the same numbers less the leading 0) and three bounds checks around them.
   One `game.CLASS_GROUP` and `game.class_group(cls)` now, used by `ravager.xp_share`, `ravager.level_room`,
   `ravtransfer` and `inventoryart.sheet_classes`.
6. **Two clocks.** #663 gave `combatlog.clock_line` and `journal.time_of` the same arithmetic in two
   places: `clock_line` is `journal.time_of` now. `nighttint.START` (an alias of `game.CLOCK_START` left by
   #663) is gone; `nighttint`, `stealth`, `playtest/gameclock.py` and the docs name `game.CLOCK_START`.
7. **"None" spelled 0 and −1.** `immunity.Rules` said a rule a game lacks with 0 (the globe, Spell
   Invulnerability, Absorbing Spells, the fire cleric, the level table), `(0, 0)` (Graft Weapon) or −1
   (Disintegrate): 0 is a number the tests then compared effect ids and class numbers with. They are
   `Optional[...]` with `None` and an explicit `is not None` test.

### Looked at and left as they are

- `immunity.py` (#660): one data class per game and one function; the switch `immunity.RULES` follows the
  Loader's existing pattern (`ravlog.apply_layout` swaps module constants and restores them). Sound.
- `dicelog`'s `DODGE_RETURN` (#666): the same mechanism as `HEAT_RETURN`, the sequel's bytes in `ravlog`.
- `art.GameArt.figure` (#664) imports `inventoryart` inside the method: `inventoryart` imports `art`, so the
  late import is the honest way round; the dressed figure is cached by race, sex and classes.
- `wide_pointer.one_copy` (#150): a flood fill over the pointer's mask each picture, bounded by the few
  marked pixels; its static arrays (about 450 KB of the host's memory, none of the guest's) are fine.
- `picker.c`'s `dialog` (#152): one window for the question and the message, buttons counted from the right.
  A real simplification over #141's three-button arithmetic.

### Proposals, not done (each a change of its own)

- **`wide_screens.c` is 1,709 lines** (1,612 before #151 and #153). The wide sheet (reading the Loader's
  party file, the class line with its sphere colours, the kit line's fitting) is a module of its own:
  `wide_sheet.c`. #153's `character_names` grew a class-line parser and a three-step kit fitter in one
  function; as their own functions they would read as what they are. Not done here: the wide inventory is a
  visual change to prove in both games (the project's rule), and best done with the open `wide.c` split.
- Still open from the first audit: split `wide.c` (2,119 lines), drop `DS_WIDE_LIVE_CENTRE`, Build both
  twice in the mod.

## Memory pass

- **The helpers have not changed** since 2.21.1 (`dos/dsclog.asm`, `dos/dsclog2.asm`: no commit after
  #659). Their figures in DEVELOPMENT-INTERNALS.md still match the build: `test_dsclog_room.py` and
  `test_dsclog2_room.py` pass with both games' files (unicorn installed, so none skipped). DSCLOG's segment
  has 1,696 bytes spare (1,440 past the test's margin), its far block 36 bytes; DSCLOG2's segment 3,328.
- **Nothing in scope spent helper memory**: #660's immunity lines and #666's dodge line are the Loader's
  alone, read from the game's memory at the cast and the roll, as their changelog lines say.
- **Recompiled's Shattered Lands** keeps the first audit's figure: about 70 bytes of room for the helper to
  grow (its file sits at B000h with nothing to spare below video memory). The free lever is still there and
  still not taken: `UMB_WANT_SL` asks 66Ch where 664h would do, 128 bytes, which needs a `curse_memory.py`
  run and a see-through check in the game.
- The host program's new memory (#150's three 64,000-entry arrays, #151's 4 KB buffer) is the host's, not
  the guest's 640 KB.

## Documentation review

1. **Redundancy.** The immunity list is in DICE-LOG.md (in full) and PLAYER-GUIDE.md (the player's
   summary, pointing to the line): right, one canonical. The Chitinward's new places are said in ITEMS
   (three rows and the set's section), PEOPLE, PATCH-NOTES and DEVELOPMENT-CONTENT, all alike. Nothing to
   cut.
2. **Irrelevancy.** Nothing found in the pages touched.
3. **Bloat.** DEVELOPMENT-CONTENT.md said the Tohr-kreen wears the Chitinward's chest "on its chest":
   fixed.
4. **Inconsistency.** After #663 the clock's day 1 starts at 08:00, but RAVAGER.md and
   RESEARCH-RAVAGER-RECORDS.md gave an autosave name `Auto Day 1, 00:06` that can no longer be made: now
   `08:06`. A test's docstring still said "from day 1 at 00:00": fixed. Recompiled's STATUS.md and PLAYING.md
   said **Not now** plays a build missing routines; since #154 that button is **Just launch**: fixed.
5. **Clarity and placement.** The new pages' material is where the layout of 7 December puts it (rules in
   PLAYER-GUIDE, lines in DICE-LOG, the catalogue untouched). Nothing to move.
6. **Patch notes.** CHANGELOG has every pull request in scope. PATCH-NOTES had the Chitinward's move but not
   the dice log's new lines (why a spell does nothing, a thri-kreen's dodge): added to its dice log line;
   `patch-notes.html` and the manual rebuilt. The online what's-new page is level with #661.
7. **The Loader.** README's Characters cards now say the class paintings (#664): checked against
   `partyview.py` and `art.figure`. Correct.
8. **Other docs.** DEVELOPMENT-SCREENS's `clock_line` and DEVELOPMENT-GRAPHICS's hour colours name
   `game.CLOCK_START`, now the only name. Recompiled's DESIGN.md names `loader_start.c`.
9. **Missing.** The two dice log lines in PATCH-NOTES (above). Nothing else: every changed behaviour has its
   page.
10. **Screenshots.** **`docs/dicelog.png` is out of date twice over**: its Characters cards show the stock
    creation-screen figures (the cards show the class paintings since #664), and its autosave line reads
    `Auto - Day 1, 00:02` (08:02 since #663). It needs retaking in the game (the playtest guide's "Pictures
    for the docs"); left open here. `combat-log.png` shows no clock: fine. Recompiled's new README picture
    (#149) was checked against its caption.
11. **Tables.** DICE-LOG's two new rows, ITEMS' Chitinward rows, PEOPLE's champions table, PLAYER-GUIDE's
    Races row: checked against `immunity.py`, `worldgear.MAGIC`, `champions.SLOTS` and `champions.DEX`.
    Correct.
12. **Features.** FEATURES.md is a catalogue; none of the changes in scope is a new feature entry (they are
    dice log lines and changes to existing ones). Nothing to add.

**Is anything missing?** The retake of `docs/dicelog.png`. **Are items where they belong?** Yes.

## Checks

- Mod: the whole suite with both games' files (`DSUN_SL`, `DSUN_WOTR`), and the start-up tests
  (`tests/test_start_files.py`).
- Recompiled: built for Linux and for Windows (mingw, as the release is), no new warning; `tests/unit` and
  `tests/wide_units.sh` pass. The game runs (`tests/run.py`, `curse_memory.py`) are CI's, with the games.
