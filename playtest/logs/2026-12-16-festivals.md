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

## Teaquetzl's festival prizes (claude/teaquetzl-festival-gifts), 16 December 2026, evening

- Save `selling-junk-user` (Kalzith's pen, so `kalprobe.py` works), flags 135=1 and 650=1 (the party took
  up the alliance, told of the hut's gifts), the clock to 1 Dessalia (`clockset.py 1353540`, then `1353660`;
  the dice log set n140=2). Kalzith's talk made the jump `5e7ffe000b003e00258f00` (5Eh: the party to region
  0Bh, square (62, 37), before the council hall): the eye on Kalzith (144,46) and Talk (166,86).
- Walking up to Chahl (`route.py 952 424`) brought his talk: "Welcome back, honorable heroes. Today is
  Dessalia, and all Teaquetzl keeps the festival. The village has left you gifts for it in your hut:
  Dunesong, a fine bow, and a Leather Helm +1." n142 became 1.
  ![Chahl](img/2026-12-16-festivals-teaquetzl-chahl.png)
- A second talk (630=0 again) gave the festival line alone: no second pair.
  ![again](img/2026-12-16-festivals-teaquetzl-chahl-again.png)
- `kincheck.py 2594 2756`: both at square (107, 61), on the floor in front of the hut's west large chest
  (object 1326 at (107, 59) and (114, 59)), as the cluebook puts the council's rewards ("in the large chests
  along the north wall"). Alt rings them with their names. The large chest's own window was empty: the
  rewards lie in front of it, not in it.
  ![the hut](img/2026-12-16-festivals-teaquetzl-hut.png)
- Taken: the eye on the bow from the next square (pointer mode 3), into Gerakis's hand: "+1 Dunesong,
  2x1D8+1". ![Dunesong](img/2026-12-16-festivals-teaquetzl-dunesong.png)
- Not seen: the game's own alliance reward (n72 = 4 and 16 tried, flag 652 stayed 0). Nothing saved.
