# The playtests' first finds of 3.0.1, 2026-12-27

Dark Sun Recompiled in the wide view, two programs side by side: 3.0.1 as it stood and one built with the changes, branch
`claude/playtest-finds` in both repositories.

## Played

| Test | Before | After |
|---|---|---|
| A new character in both games, DONE, a second click where the last pick stood | the die under the window rolls the character anew; Wake of the Ravager wrote 946/33 HP | the board's hit points stay (SL 16/16, Wake 21/21), VIEW CHARACTER whole |
| Shattered Lands, preserver, spells and P-KINESIS' powers picked on the board, DONE | the powers asked for again | every spell and power in |
| Both games, SPELLS, a level turned to that isn't asked for yet | "IS LEARNED!", then forgotten; the highest level shows after each pick | refused, with PICK 1ST LEVEL SPELLS FIRST; the window opens at the level to pick from |
| Shattered Lands, `fountain-user`, the hand on a foe beyond the game's own view | "Unseen 5+ (80%)", another guard's | no chance until the view has come nearer |
| Wake, a reply list with no words above it (a script of the test's own) | small, no numbers | as wide as the others, numbered |
| Wake, the playtester's save after Tyr's ambush, the look pointer on a body | the body a second time, larger, under the loot window | once, where it lies |
| Shattered Lands, a window opened while the view moves | the bright map round it | the map as it is lit |

## Not played, or not seen

- The hit label in Wake and the reply list in Shattered Lands: the same code for both games.

## Learned

- To see whose chance to hit is shown: the thing under the pointer (DS:0BCBh in Shattered Lands) in both programs, with
  the camera set to the same place.
- A reply list for a test in Wake needs no walk: `ravprobe.py` with a few bytes of script on a talk that can be reached.
- In Wake's `ravager-roost`, Reyhan rents the room by the replies 1, 1, 2; the bed is in the room at the far right.
- The second body shows only when the game's own small view (its corner: DS:1408h and 140Ah in Wake) has the body near its middle, so the window
  opens at its upper left. Scroll there with the pointer at the picture's edge; a camera written into memory leaves stale pictures behind.
