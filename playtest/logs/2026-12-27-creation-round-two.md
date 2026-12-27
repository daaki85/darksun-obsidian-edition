# The creation screens' finds, round two, 2026-12-27

Dark Sun Recompiled in the wide view, a program from before the changes beside one with them, branch `claude/playtest-finds` in both
repositories. The finds are those of the playtest of character creation in both games, and the resting light from the playtest of Wake's first half.

## Played

| Test | Before | After |
|---|---|---|
| Wake, `ravager-roost`: DROP, NEW, a preserver, DONE, every window closed, a click on the ground | nobody walks, and a click where DONE stood begins DONE anew | the party walks |
| Both games, a second NEW after DONE and after EXIT | round one's build: a board that takes no click | takes them |
| Wake, a preserver made in a dead member's place | no CHOOSE A SPELL | asked for its spells |
| Wake, a psionicist's and a P-KINESIS' powers | Detonate given unasked | 17 and 4 picks, Detonate among them |
| Wake, picks given up with EXIT, and a full set looked at again | the first came back at DONE, the second was lost | the first gone, the second kept |
| Shattered Lands, an Elementalist's second sphere, then the page turned | the first sphere lost | both kept |
| Wake, a room at the inn from 19:00 | awnings and walls at the sides stay bright in the dark, then a moment of the old hour's light | the whole picture dark and light together |
| Wake, the windows after a character made in mid-game | the game's small map bright round them and round VIEW CHARACTER | the dimmed map |
| Shattered Lands, 26 rounds of WEAPONS and SPELLS on one board | not tried | no fault: "Failed to open window" was not found again |

## Not found again

- The weapon in the chest slot after DROP and ADD (3 tries, 3.0.0 and the new build).
- "Failed to open window" after a long visit to the creation screens.

## Learned

- The list of windows says more than the screen: its count and first window are at DS:A12Dh and A12Fh in Shattered Lands, A103h and A105h in Wake (a
  window's id is at +8, the next one at +EEh). On the map only one is left (19501 in Wake). A board that stayed in it took every click.
- The window on show (DS:11A4h; 1431h) is only the last one opened. What a routine finds there after another window has been up is not its own.
- CHOOSE A SPELL and the powers of a new character stand at the same places as the board's buttons: click slowly, and look at the list after each.
