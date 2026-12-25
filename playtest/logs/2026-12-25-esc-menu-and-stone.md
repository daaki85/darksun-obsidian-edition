# Escape for the game menu, one stone, and the Journal's wheel (2026-12-25)

Branch `claude/journal-page-tour`, on DOSBox and on Dark Sun Recompiled (4:3 and wide). Saves: `pens-after-arena`,
`fountain-user` and `temple-saved` (Shattered Lands), `ravager-after-ambush` and `ravager-aurumvorax` (Wake of the Ravager).

| Step | Shattered Lands | Wake of the Ravager |
|---|---|---|
| Escape on the map | opens the menu; again closes it; four quick presses end on the map | the same |
| Tab on the map | nothing | the same |
| Escape with a window open (inventory, LOAD/SAVE, the exit question) | closes it, no menu | the same |
| Escape in a talk | nothing | nothing (the beggar in Tyr) |
| Escape in a fight | opens the menu; the turn as it was | the same, in the Draxans' turns (the templars' offices); the fight goes on |
| Escape while aiming a spell | leaves the aim | not tried |
| Escape with an item on the pointer | not tried | the menu opens and closes, the key still in hand |
| F3 | asks EXIT: SAVE GAME? as before | the same |
| Journal, Keys, Calendar, World map | the stone runs on behind the parchment, no line across it | the same |
| Mouse wheel in the Journal | moves through the quests | one talk only: nothing to move to |
| TALKS with a talk held just before | not tried | the beggar's face, his lines and the answers given, on two pages |

Learned:

- **A page left open holds DOSBox**: killing the dice log then leaves the game suspended, and it can't be stopped until
  `kill -CONT PID`. Close the page first.
- **`shot.sh` takes the first DOSBox window**: with two games running it may be the wrong one. Stop the other, or grab the
  root window.
- `ravdice.py` keeps no journal unless `RAV_JOURNAL=1`, and a page says "needs Tk" when `DISPLAY` isn't set.
- In `ravager-aurumvorax` the sword pointer on a templar's guard beside the party starts a fight at once.
- The manual's calendar, world map and Keys pictures can be drawn by the pages' own code (`Board.page`, `WorldMap.page`,
  `Keys.rows`): with the code of the day before it gave the committed pictures to the pixel.

No water seen: no new area was played.

## A page opened as a Journal answer lands (issue #1621), 17:10 UTC

Dark Sun Recompiled, wide, both games (`pens-after-arena`, `ravager-roost`). The timing was made certain from the
Loader's side only: the dice log ran under a small wrapper whose `journalscreen.View.ask` waits until the mailbox holds a
new opening, and whose `gff.write_atomic` stops the game's process for a second at each opening, so the answer is always
written before the game reads it. Then by hand: Esc, Journal, TALKS, Escape at once, Esc, Calendar.

- Before the fix (Shattered Lands): the answer was written over the opening and the calendar never came up.
- After it (both games): the answer was drawn and dropped, and the calendar opened.
- With nothing slowed (Wake of the Ravager), TALKS was answered as before.

For the next one: the program writes its ready mark (`WP`, `CP`) into the mailbox only as it starts and as it closes a
page, so restarting the dice log must leave the mailbox's file alone. Reset to `?`, the pages fall back to the Tk window.
