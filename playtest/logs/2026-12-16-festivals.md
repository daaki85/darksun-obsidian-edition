# Festivals of the Calendar of Tyr in both games, 16 December 2026

PR #971 (`claude/tyrian-festivals`) played together with the calendar, #977 with #978 merged in
(local branch `local-test-977`, never pushed), on DOSBox with the Loader's dice log. The saves
were `pens-fire-count4` (Shattered Lands) and `ravager-roost` (Wake of the Ravager). The clock was
set with `clockset.py` (memory edits; autosave and quick save were off, and nothing was saved).

## Shattered Lands, 1 Dessalia

- The clock was set to 1353500, then 1353560, then 1353620 (1 Dessalia 00:00 is 1353600 from the
  15 Macro start). The dice log gave "Today is 1 Dessalia, the first day of the festival.", and the
  combat log header read "1 Dessalia, 00:02". The jump also brought Kurzak's arena call.
- The calendar opened from the log date (the dice log ran under a Python with Tk). It showed the
  Year of Priest's Defiance, 1 Dessalia, Day 121 of 375, and the Dessalia strip with day 1 marked:
  ![calendar](img/2026-12-16-festivals-sl-calendar.png)
- **The arena** (`toarena.sh`, Y, the gate route in ROUTE.md). Before his own speech, the
  Announcer said "Citizens of Draj! Today is Dessalia, and the city keeps the festival!..." and then
  "In honour of Dessalia, the merchant houses have sent our gladiators prizes: Dunesong, a fine
  bow, and a Leather Helm +1!". Game numbers: n140 = 2 (Dessalia), n142 = 1 (Dessalia's prizes
  given), n146 = 0.
- **Found**: a quick win ends with the game's other crowd money ("The crowd is awed by your awesome
  fighting ability..."). That is script 2's 0x130C path, taken when flag 13 is set: action 16 drops
  local 8 purses, 1 or 3. It wasn't doubled and had no festival line, because only the 0x192 path
  ("The crowd throws money down to you.") was. Fixed: script 2 at 0x139E now jumps to a tail that
  calls script 225's new part "awed" and doubles local 8. Replay (flag 13 set in memory so the
  path is sure to run): "...tossing money down to the arena floor. It is a festival day, and the
  crowd throws down twice the money it would.", and six money piles on the floor (the game's 3,
  doubled): ![purses](img/2026-12-16-festivals-sl-awed-purses.png)
- A replay without the flag lost the party (a run of bad rolls in the waves). Nothing to do with
  the festival.

## Wake of the Ravager, 1 Assalia

- `RAV_LOADER=1 ravload.sh ravager-roost`. The clock was set to 1353500, then 1353620 (with
  `--sequel`; 1 Assalia from the 15 Octavus start). The dice log said "Today is 1 Assalia, the
  first day of the festival.", shown in the combat log:
  ![log](img/2026-12-16-festivals-rav-log.png)
- **Found 1**: the save had already met Reyhan, so his talk went by a later welcome ("Gracious,
  look at you!" to a hurt party). Only his first talk's welcome had the greeting. Now every welcome
  of the sequel's three greeters has it: Reyhan's "Hello,", "Gracious..." and "Good day,", the Tyr
  shop's "Hello. How can I help you?" and Zhur's "Good day, friends.".
- **Found 2**: game number 165 stayed 0. RavDiceLog's guest is read-only and dropped
  `festivals.mark`'s write. It now writes through `_writable`. (`ravdice.py` is read-only too, so it
  can't set it either: test the greetings with `python3 -m dsloader dicelog --pid RAVPID`.)
- With both fixes, Reyhan said "A happy festival to you! The whole city keeps it, and the shops
  sell a tenth cheaper today. Gracious, look at you!...":
  ![Reyhan](img/2026-12-16-festivals-rav-reyhan.png)
- Not played: the shop discount on a purchase (tests emulate DSCLOG's and DSCLOG2's price routine
  with the festival bit), and the Shattered Lands greetings (Jark, Kel, Melkor; the number was set
  in that game, n140 = 2).

## The calendar (#977), found and sent to Codex

- After DONE, DOSBox no longer had the mouse: the game's pointer stuck until a click in the window.
  The time lost let Kurzak's arena call run out ("Help! Somebody sound the alarm!"), and the guards
  attacked.
- A dice log on a Python without Tk gave "ModuleNotFoundError: No module named 'tkinter'".
- Codex fixed both on #977 (18015a7b: opens on release, returns DOSBox's input, a "The calendar
  needs Tk" line).
