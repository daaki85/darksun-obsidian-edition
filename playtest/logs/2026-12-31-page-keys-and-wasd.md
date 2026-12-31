# Keys for the mod's pages, and W, A, S and D to walk

Daaki's idea: J opens the Journal, C the calendar, O the world map and K the Keys page, each closes with its key, and W, A, S and D walk. Under
test: branch `claude/journal-and-wasd-keys` in both repositories, both games, DOSBox at 320x240 and Dark Sun Recompiled at 1920x1080. No save was made.

| Tried | Shattered Lands | Wake of the Ravager |
|---|---|---|
| J, C, O and K open their pages and close them | Both programs | Both programs |
| J held for 3 or 4 seconds: the Journal stays open | Both | Both |
| W, A, S and D walk, and a held key walks on | Both | Both |
| U opens and closes USE; C, J and W do nothing on USE | Both | DOSBox |
| "wasd jock" typed as a save's name | Both | Recompiled |
| In a fight: S, A and D don't move, Down does, W is Wait, J and K open and close | Both | Recompiled |
| A in a fight turns the animations off, as before | Not looked at | Recompiled ("ANIMATIONS OFF") |
| RT and the D-pad's right open the Journal (a pretend controller) | Recompiled | Not tried (the same code) |
| The Loader's log stopped: O opens the overhead map, as in the original game | DOSBox | The tests have it |

Recompiled missed no function in either game.

**Found and mended in the play.**

- Recompiled missed about one page in ten: the Loader wiped the page's number from the game's memory before the program had looked. It now waits
  20 ms. Then J opened and closed the Journal 30 times out of 30.
- A held arrow key took one step in Recompiled and stopped, before this change too. It now takes a step each 220 ms, as DOSBox's repeat does.
- Two arrow keys held together make no diagonal step in either program, so W and D held together make none. Home, End, PgUp and PgDn do.

**Saves.** `pens-after-arena`, `fountain-user` (Return, 1, then Space start the fight), `ravager-roost`, `ravager-after-ambush` (W for 2.4 s, D for 11 s,
then 2 and Space start the thieves' fight).

Water: nothing new, all places are known.

**After the merge: a quick second tap** (Codex's finding; branch `claude/page-key-second-tap`, Shattered Lands in DOSBox, `pens-after-arena`). Each key tapped to
open its page and again 0.2 s after the page came: J, C, O and K three times each, 12 of 12 closed. The first try of the mend left O's open each
time: the world map takes longer to draw, so the tap came before the first look at the key. J held for 2.5 s still leaves the Journal open.
