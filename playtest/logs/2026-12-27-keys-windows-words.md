# 2026-12-27: keys, windows, the log and words, both games

Under test: branch `claude/keys-windows-words` (with the death rules, the log's lines and the Draxan assault joined in), DSCLOG
5c1b4e95, DSCLOG2 80bca9db (md5), in DOSBox and on Dark Sun Recompiled lifted anew, 1920x1080. No game saved after a test edit.

## What was played

| What | Shattered Lands | Wake of the Ravager |
|---|---|---|
| A body with a thing put in | stays, with it, after leaving and coming back; the others go | the same |
| Escape, Space, Enter: a talk with one reply left, the Look box, the defeat window | each closes it | the same |
| 6 to 9 under MORE | the reply of that number | the same |
| Escape at a name being typed | the old name back, the sheet stays open | the same |
| LOAD at the title | the newest save's page | the same |
| CHOOSE A SPELL, LEVEL then CANCEL | the title and the row's words stay | the same |
| END MOVE, its member far off the view | DOSBox: the view centers first, then it opens; wide view: it opens at the edge | wide view: it opens at the left or right edge |
| Aid, Bless, a cone that reaches nobody | the log says so; Aid's hit points last its whole time | the same |
| Enter with no way to the foe | the log says why | the same |
| An attack click with no way to the foe | in code only | in code only |
| Tab behind the game menu | nothing happens | the same |
| EDIT after another character was made | a 95 shows 95/95, not the other's 99 | a 100 shows 100/100, not 98 |
| The eye pointer up and still | "Paused (right-click)" over the leader | the same |
| People who forgot | A'Poss: one way to ask how to free him, the other later | the Pickmen's man and Kimindi greet the party again as known |
| The Journal | speakers as the window shows them | the Lord Warrior and the torn tapestry listed |
| Gedron's well, looked at from its rim at 64,76 | asks to climb down (before: nothing) | |
| Number keys, Escape at the Look box, on Recompiled after its mend | 4, 4, 6 and 1 in A'Poss's talk; closes | 1 and 2 in Asquir's talk |
| Creation | | a ranger's sphere picked after the weapon: the weapon's mark stays (Recompiled's `tests/wide_creation.c`) |
| The death rules, a fight on Recompiled 4ca3bfb with mod 9ad739674 (played by the death rules thread, 12-28) | an 11 on 2 hit points starts at -9; bleeding, deaths and the defeat work | 19 on 12 starts at -7; the same |

## The lantern's light, looked at for the drawing thread

Square bites were seen in the light of a lantern on the move (Shattered Lands, area 0Bh, 72,60, midnight). Two walks filmed at 20
frames a second, the lantern on the leader and on another member: about 320 frames and no bite. Nothing changed for it.

## Left

- "Did he send you after me?" (A'Poss) has no answer for a party that says nothing of it, as in the original.
- A thing put down under an invisible patch (Wake, Hadro's "Dirt"): the eye finds the patch first, by the finder's own rule for such patches
  (29DBDh: kinds 5879 and 430 count by their box alone). Things that scripts wait for lie under them too, so the order stays. Alt and a click
  on the name takes it.
- SPELLS LEFT behind by one cast (once, of two): the USE screen paints the line once, and the Loader's number can come later. A sure mend
  has the helper read the count itself: for the next helper round.
- NO LINE OF SIGHT to Acar's door from 41,30: the game's own line test (0B0Bh:00A4h), not looked into.
- The bar under the inventory still says BACKPACK after a thing is put down, as in the original.

## Learned

- Recompiled's Journal stops the game while its window is up: the game's window then grabs black, and keys wait. Grab the root window,
  and close it with DONE before the next step.
- A number key in any talk ended Recompiled's build of this branch, both games ("Stack overflow!"). Its finder missed the talk window's
  new list of keys, since what a miss does stands between the search and its jump. Mended in Recompiled (`tools/find_funcs.py`, with a
  test). It had shown in no run: the automatic runs and the wide plays had clicked every reply. **After a change to a window's keys,
  press them on Recompiled too.**
- `import -window ""` waits for a click and holds the whole display: every other X tool then hangs. Look for the window's number first.
