# 25 December 2026 · Release rehearsal: Dark Sun Recompiled 0.3.0 with Obsidian Edition 2.22.0

**Under test**: Dark Sun Recompiled on `claude/release-0-2-8-alpha` at f5b3437 (PR #303), which packs the mod at
db3b17127 (helpers DSCLOG 675060cf, DSCLOG2 3bda9151). The release's CI artifacts couldn't be downloaded here (their
blob storage is blocked), so the Linux program was built from that branch with `tools/build_all.sh` (about 12 minutes).
The game files came from the private installation repository. The game ran on a display and a work folder of its own
(Xvfb :58, `/tmp/rehrec/work`), with the window at 330x273 (a 320x240 picture) and `DS_WIDE=0` throughout. Pictures are
in [img/2026-12-25-rehearsal-0-3-0-recompiled/](img/2026-12-25-rehearsal-0-3-0-recompiled/).

The program's own page screens (Calendar, Journal, World map, Keys) need the Loader's `DS_CALENDAR` mailbox. The kit's
dice log doesn't make one, so it ran through a small wrapper that sets `pagescreen._session` and `_pid`. Without the
mailbox the Calendar opens in the Loader's Tk window instead; that happened in the first fight session, below.

## Results

| Check | Result |
|---|---|
| 1. The "needs Dark Sun Recompiled 0.3.0 or newer" question (#1606) on this build | **Pass**: not asked |
| 1b. The same question on 0.2.7 with the new mod | **Pass**: asked |
| 2. Shattered Lands: Tab menu, Journal, Calendar, Log, World map, Keys, Saves left with Escape, ADD card, F5 and F9 | **Pass** |
| 2. Wake of the Ravager: the same | **Pass** (F9 needed the kit's copy folder accounted for, below) |
| 3. A fight at 4:3 with the menu opened during it | **Pass** |
| 4. The update path: a 0.2.7 + 2.21.7 save loaded and played on 0.3.0 + 2.22.0 | **Pass** |
| 5. A talk changed by #1607 | **Pass** |

No `no function` or `Stack overflow` line came in any `dsun.log`, and the program never stopped by itself.

## 1. The #1606 question

`oldrecompiled.too_old()` reads `builder/tools/build_game.py` and `entries_carry.py` beside the program. A program built
in place has no `builder/` folder and always counts as new enough, so each version's two builder files were copied into
a folder laid out as a release zip is. The real flow (the Loader starting a packed program) needs the packing tools'
downloads and wasn't run.

- **0.3.0 (f5b3437)**: `too_old` False; `go_on` returned True and showed nothing.
- **0.2.7 (v0.2.7-alpha)**: `too_old` True; the question came up with its text in full: `1606-question-0.2.7.png`.

## 2. The new menu in both games

**Shattered Lands** (`pens-after-arena`):

- The menu: `sl-43-menu`.
- Journal ("No quests yet.", since this setup has no Loader journal history): `sl-43-journal`.
- World map (Lands of Draj, Draj known): `sl-43-worldmap`.
- Keys: `sl-43-keys`.
- Calendar, closed with DONE: `sl-43-calendar`.
- Log, on and off: `sl-43-log`, `sl-43-log-again`.
- Saves: `sl-43-saves`. Escape went back to the menu: `sl-43-after-saves-escape`.
- F5 made "Quick - 15 Macro, 08:22". F9 opened LOAD on the QUICK page and Return loaded it: `sl-43-quickload-window`, `sl-43-after-quickload`.
- ADD card: title, CREATE CHARACTERS, a right-click on a slot, ADD. The card showed the picture, sex, race, class, level,
  scores, HP and PSI, and changed with the row: `sl-43-add-card-1`, `sl-43-add-card-2`.

**Wake of the Ravager** (`ravager-after-ambush`, through `ravload_recomp.sh`):

- The menu: `wr-43-menu`.
- Journal: `wr-43-journal`.
- Calendar (Year of Wind's Reverence, 15 Octavus): `wr-43-calendar`.
- World map (the Tablelands): `wr-43-worldmap`.
- Keys: `wr-43-keys`.
- Log, which toggles the panel: `wr-43-log-off`, `wr-43-log-on`.
- Saves: `wr-43-saves`. Escape went back to the menu: `wr-43-after-saves-escape`.
- ADD card (RAV_MENU=1, CREATE CHARACTERS, right-click, ADD): Thri-kreen druid, then the mul gladiator: `wr-43-add-card-1`, `wr-43-add-card-2`.
- F5 wrote "Quick - 15 Octavus, 08:05" to the folder the game runs from, `ravr/SAVQ01.SAV`. F9 answered "Quick load: no
  quick save or autosave yet" twice. **A setup artifact, not a fault of the release:** `ravload_recomp.sh` runs Wake from
  a copy (`$WORK/ravr`), while the Loader's quick load looks in its own Wake folder (`$WORK/rav`). With the save copied
  there, F9 opened LOAD with it and Return loaded it: `wr-43-quickload-window`, `wr-43-after-quickload`. A player has one
  folder, so this can't happen to them. The kit could point the dice log at the copy one day.

## 3. A fight at 4:3

`fountain-user`, `DS_WIDE=0`, before the mailbox was set up.

- The menu opened during the fight: `sl-43-fight-menu`.
- Calendar from it (in the Tk window, since there was no mailbox): `sl-43-fight-calendar`.
- Options from it: `sl-43-fight-options-from-menu`.
- `PT_NO_EDIT=1 sh fightout.sh` finished "DONE after 28": 7 rounds, 6 kills (`sl-43-fight-end`). The autosave after it was written (SAVQ06).

## 4. The update path

Recompiled 0.2.7 was built from `v0.2.7-alpha` with the mod at v2.21.7 (60519b2d4), in a game folder of its own.

1. On 0.2.7 + 2.21.7, `pens-after-arena` was loaded and the party walked a step. F5 made "Quick - 15 Macro, 08:21": `up-027-quicksave`.
2. In the same folder, 0.3.0 + 2.22.0 started. At the title, LOAD's QUICK page listed the 0.2.7 save: `up-030-load-027-quicksave`.
   It loaded with the leader where the save left him, (1688, 344): `up-030-after-load`.
3. The party walked and the menu opened: `up-030-menu`. F5 saved to slot 2, and F9 with Return loaded it: `up-030-after-quickload`.

Not run: the Loader's own update button, since a release zip couldn't be made here. The update was the program and the
mod changed under the same game folder.

## 5. A talk changed by #1607

On `pens-after-arena` with the autosaves off, `startat.py 46 61 41` moved the party to Draj's market. The Fruit Seller's
list had #1607's new "Who buys all this fruit?" (`sl-1607-fruit-seller-talk`). The answer: "The templars. They send a
slave, and I can hear his stomach growl while he pays." (`sl-1607-fruit-seller-answer`). Nothing was saved after the move.
`tests/test_talk_side_people.py` passed: 4 tests, 6,986 subtests.

Not tried: a #1609 talk (Grey Isles), and a fight in Wake.
