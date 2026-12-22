# Test log: the main hand swings first (2026-12-06)

Under test: branch claude/main-hand-first. The game's weapon picker (the sequel's 5D73Bh, SL's 5900Ah) written again
so the right hand's weapon swings first (gamepatch.main_hand_first). Daaki's log: Ar'Anda's backstab in the Draxans'
ambush was made with her Obsidian Dagger (left hand) and Shadowseeker swung second.
Save: ravager-after-ambush, loaded with the Loader's copies (ravload.sh, RAV_LOADER=1), the dice log attached
(ravdice.py). No memory edit; the fights' autosaves went to the work folder's copy only.

## Before the fight
- `ravitems.py 0`: Ar'Anda's item 1 Obsidian Dagger (type 72) slot 10, the left hand, listed BEFORE item 2 Shadowseeker
  (type 102, made from the Longsword +1 by the Loader on load) slot 3, the right hand. The game's picker took them in
  that order: the cause.

## Run 1: the street thieves' fight, Computer Control
- `ravgo.py x 1841 y 1253` from the save stopped at (1265, 1259) against a wall in the second run;
  `ravgo.py y 1224 x 1835 y 1253 x 1841` walks there (the thieves' "Hey, sewer-scum!" at about (1793, 1285)).
  Answer 2, Space; Computer Control for all four (USE: game 22,17; the small icons 47,52 / 100,52 / 47,112 /
  100,112), Escape.
- Round 2: "Ar'Anda attacks Thug with Shadowseeker +1 ... HIT", then "Ar'Anda attacks Thug with Obsidian Dagger ...
  HIT". The main hand first. (She failed to hide both turns: no backstab.)

## Run 2: the same, RAV_STEALTH_ROLL=1 (every hiding roll a 1)
- Round 2: "Ar'Anda attacks Thief BACKSTAB with Shadowseeker +1 (1d6+1): d20 = 3 ... miss", then the dagger plainly.
- Round 3: "Ar'Anda attacks Thug BACKSTAB with Shadowseeker +1 ... HIT", "1d6 = [2] +1 weapon +4 STR 18 +4 backstab
  (the dice 2 x3 = 6)", then "Ar'Anda attacks Thug with Obsidian Dagger ... HIT".

## Shattered Lands
Not played: its picker is the same routine with SL's records, and test_main_hand_first runs both games' pickers (the
game's and the new) in the emulator: the game's gives the left hand's weapon first when it was got first, the new
one the right hand's, with the same weapons and count otherwise.

## Result
The main hand swings first in the sequel, and a hidden thief's backstab is the main hand's (Shadowseeker).
