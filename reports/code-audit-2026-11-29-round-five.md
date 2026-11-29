# Code audit, round five (2026-11-29)

The project's thermo-nuclear code quality review (`.claude/skills/thermo-nuclear-code-quality-review`),
followed in full, over everything merged since round four ([its report](code-audit-2026-11-29-round-four.md),
PR #379): the mod's #376 to #421 into `obsidian-edition` (808b1a62), read-only, with the coordinator's
brief on top of the skill: correctness bugs, breaks of the both-games rule, the helpers' memory and the way
back of their sites, tests that look green without testing, and the mod's tie to Dark Sun Recompiled. Many
threads are changing this code tonight (attacks of opportunity, helper memory, psionic windows, the sequel's
gaps, THAC0 and saves, the party on NPCs' feet), so what overlaps their work is listed for them, not fixed.

## What was read and run

- The diff of `obsidian-edition/dsloader`, `dos` and `.github` from round four's merge to #421: 3,837 lines
  in, 587 out (77 files). The new `prepcache.py`; the changes to `ravager.py`, `dicelog.py`, `ravlog.py`,
  `game.py`, `gamepatch.py`, `launch.py`, `viewer.py`, `tracker.py`, `defaultparty.py`, `cahulaks.py`,
  `ravgear.py`, `ravobjects.py`, `ravscripts.py`; `dsclog.asm` (202 lines changed), `dsclog2.asm` (+715) and
  `shared_routines.inc` (+322); the tests workflow and `ci_games.sh`.
- Every new skip of a site's way back (`add word [bp + 2], ...`) in both helpers, checked against
  DSUN.EXE's bytes with `ndisasm` (SL and the sequel, unpacked from the private installers).
- `python -m unittest discover -s tests` with both games' files under `xvfb-run`: **3,427 tests, OK**
  (36 skipped: the window's tests, this Python has no tkinter). pytest: 3,673 passed, the same 36 skipped.
- The tests workflow's last runs on GitHub, and Dark Sun Recompiled's entry lists against the mod's helpers.

## Findings, most severe first

### 1. Serious: the party-formation sites (#414) come back to the wrong place, both games

Both site dispatchers leave a site's way back just past its number byte (the site's start + 3: DSCLOG's
`probe_cr_spells` and `rl_sites`, DSCLOG2's `site_int`, "the way back past the byte"), and every other skip
in both helpers counts from there (`WD_SKIP`, `CE_SKIP`, `ARM_OUT`, `F10_TO_MOVE`...). #414's two skips were
counted from the site's **end**, taken from Dark Sun Recompiled's image addresses:

- `FR_OUT_SKIP equ 3` (`shared_routines.inc:1821`, both helpers), at the loop's last "cmp si,4 / jge" once SI
  is 4, which is the end of **every** run of the routine. SL: way back 20CE2h + 3 = 20CE5h, the middle of the
  "jmp" back (E9 F9 FD), so the game runs F9 FD = **STC; STD**, then pop di, pop si, leave, retf. The sequel:
  245ACh + 3 = 245AFh, FB FD = STI; STD. The direction flag is left set as the routine returns, every frame
  the party moves; any string instruction after it without its own CLD copies backwards. It should be 5 in
  both (the routine's "pop di" at 20CE7h and 245B1h).
- SL `FR_SKIP equ 0x239D1 - 0x23992` (`dsclog.asm:13203`, 3Fh): from 20C8Fh it lands on 20CCEh, the "add
  sp,4" after the goal's two pushes and call, which are skipped. SP is then 4 too high, and the routine's
  pop di / pop si hand its caller wrong SI and DI, each time `formation_pick` gives CF (a member kept on its
  goal beside a creature standing between squares). It should be 42h (20CD1h - 20C8Fh).
- The sequel's `FR_SKIP equ 0x2749B - 0x2745C` (`dsclog2.asm:19149`, 3Fh): from 2455Ah it lands on 24599h,
  inside the "add sp,4" (83 C4 04): C4 04 runs as LES AX,[SI], and SP happens to stay right. It should be 41h
  (2459Bh - 2455Ah).

The mapping was checked twice: the image addresses in the comments are DSUN.EXE's offset + 2D00h (233BDh is
SL's routine start, 206BDh, "push bp / mov bp,sp"), so 23992h is the 6-byte site's end, 20C92h. No other skip
since round four is counted so (`git diff | grep "add word \[bp + 2\]"`: these three alone). This may be
behind the recompiled arena crash after #414. **Sent to the thread that owns #414** ("Stop party spawning on
NPCs") with the numbers; not fixed here. A unicorn test of `formation_out` and `formation_site` that checks
SP and DF after the routine's tail would have caught both; that thread should add one.

### 2. High: Dark Sun Recompiled has no entry lists for the current SL helper

Recompiled's lists are keyed by the md5 of the helper (`entries/ds1o-<8 hex>`). The mod's DSCLOG.EXE at #421
is `00bf6e62` (#414's), DSCLOG2.EXE `8abfc0a6`. Recompiled `main` has neither; its open PR #33
(`claude/entries-newest-helpers`) adds `ds1o-05c6d69b` (#402's SL helper), `ds2o-372a9eb5` and `ds2o-8abfc0a6`,
so **SL's current helper still has none**, and finding 1's fix will change both helpers again. The CI check
that flags a helper without lists (asked for on 2026-11-29) is still the way to stop this recurring. For the
coordinator to route to the thread with recompiled #33.

### 3. Fixed here: the game-file tests could still pass without running

The tests workflow's `game-files` job skipped every step, green, when the `INSTALL_FILES_TOKEN` secret was
missing, on any event. That is what happened on the push of #421's merge (run 46308053471, 20:42 UTC): the
secret was set a few minutes later, and the PR's second attempt then ran the suite. A fine-grained token
expires, so this would come back silently. Now only a pull request (one from a fork gets no secret) skips
with a notice; a push or a run by hand **fails** with "no INSTALL_FILES_TOKEN secret", so `obsidian-edition`
can't show green with these tests unrun. DEVELOPMENT.md's sentence on it is being changed by #423 ("skips,
passing, without the secret"); that PR or a later one should add "a push fails".

### 4. Medium: the sequel's starting party gets full spell slots on any load where its rules are new

`defaultparty.rav_ready` (#399) fills a member's slots (`rav_fill_slots`) whenever it sets their weapon
kinds or kit, meant for "a game just begun". It also runs on a mid-game save of the sequel's own party made
with weapon specialization or kits off, once they are turned on: a free rest for that load. Small, rare and
player-friendly; a check of the game's day or a "new game" mark would make it exact. For the sequel-gaps
thread if the user wants it.

### 5. Structure (the skill's own concerns)

- **`ravager.py` keeps taking object mends** (2,621 lines; +233 this round): `bracers_objects` and
  `box_copies` are OBJEX.GFF mends like those `ravobjects.py` was split out to hold (#340). They belong in
  `ravobjects.OBJECT_MENDS` (the bracers) and beside `ravicons` (the box pictures), so `objects_fixed` stops
  growing a special case per feature. Its `"mod_types" not in skip and BRACERS_OBJECTS_SKIP not in skip`
  branch is exactly the ad-hoc gate the skill warns of.
- **The halfling's +1 is read three ways**: `game.halfling_shot` is now the rule (good), but the item-type
  flag read before it is copied in `dicelog.py`'s to-hit parts and `ravlog.py` (`RavDiceLog`), with the
  range test spelled `mode > 1` in one and `mode > HALFLING_RANGE` in the other. One `GameData.type_flags`
  reader and the one range constant would make them a single line each.
- **`DiceLog._creation_quiet` keeps its state with `self.__dict__.setdefault("_creating_seen", {})`**
  (`dicelog.py`): state made on first use, invisible in `__init__`, where every other field of the class is
  declared. Belongs in `__init__` (dicelog is being edited by other threads tonight, so not touched here).
- **Five held site numbers** (DSCLOG 133-137, `site_held`) cost the segment 10 bytes of table now, for the
  attacks of opportunity's sites; fine while that branch is live, but it should take them or give them back
  when it merges.
- No mod file crossed 1,000 lines this round. `dicelog.py` (4,787), `game.py` (2,841), `ravlog.py` (2,732),
  `ravager.py` and `viewer.py` (2,071) were already past it; round one's later stages of the per-game layout
  split are still deferred.

### 6. Checked and sound

- **Both games' rule**: every SL game fix of the round has its sequel side or a reason in the patch comment:
  free attacks, the order's X, the halfling's sling and thrown weapon, the spell area over figures, the EXP
  label, the talk menu's paging, the formation; SL alone for the recent psionic panel, Extra Hit Points'
  record and the thri-kreen bite, where the sequel's code is right.
- **`prepcache`** (#387): the key covers the mod's code (every file of `dsloader`), the game files the
  writers read (both folders for SL's objects, the SL folder for the sequel's), the switches and the party
  transfer's file. The Loader writes nothing inside `dsloader` (the journal, named saves and settings are
  beside it), so the code digest doesn't change between starts. A failed build leaves no record.
- **Memory margins**: `test_dsclog_room` and `test_dsclog2_room` build the helpers with nasm and read the
  map: real tests, and they pass.
- The skipped tests are not hollow: with the games present here only the 36 window
  tests skip, for lack of tkinter.

## Fixed in this branch

1. `.github/workflows/tests.yml`: the `game-files` job fails, instead of skipping, on a push or a manual run
   without the secret (finding 3).

## For the coordinator to route

| # | What | To |
|---|------|----|
| 1 | FR_OUT_SKIP 3 -> 5 (both), SL FR_SKIP 3Fh -> 42h, sequel FR_SKIP 3Fh -> 41h, a unicorn test of the tail | "Stop party spawning on NPCs" (sent) |
| 2 | Entry lists for DSCLOG 00bf6e62 (and the helpers after finding 1's fix); the missing-lists CI check | recompiled #33's thread |
| 3 | DEVELOPMENT.md: "a push fails" beside "skips, passing" | #423 |
| 4 | rav_fill_slots on a mid-game load | sequel gaps thread, if the user wants it |
| 5 | bracers_objects / box_copies out of ravager.py; one type-flags reader; `_creation_quiet`'s state in `__init__` | a later quiet window |
