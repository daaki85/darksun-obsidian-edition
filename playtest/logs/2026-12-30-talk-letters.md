# One letter size in a talk (2026-12-30)

**Under test**: Dark Sun Recompiled's branch `claude/steady-talk-letters`, at 1920x1080, both games with the mod. The user saw the letters of a
talk change size. The wide talk box wrote long speeches in smaller letters.

| Step | Seen |
|---|---|
| Shattered Lands, `pens-after-arena`, the talk of script 190 from 1084h staged (`stagetalk.py`) | Before: the short line in 5x, the long one in 4x, the replies in 4x. After: all in 5x, the long one on two pages of five lines |
| Wake of the Ravager, `ravager-roost`, script 125 from A49h | The same, before and after |
| The pointer on the second reply | It alone lights, in both games |
| A click on it | Before: the box stayed up in the game's own letters. After: it stays in ours |
| A reply that goes on to more words (Shattered Lands) | The box goes at once and the next words come in 5x |
| The first fix had a taller box. The user asked for the original's second page | In 4:3 both games have MORE and a down arrow, then an up arrow; Page Down and Page Up turn the page, Down and Up go one line |
| The pages in the wide box, with replies up | MORE, the up arrow, Page Down and Page Up turn them; the arrow under the pointer lights; a click on a reply still picks it |
| With no replies up | A click on the map or Space turns the page first, then goes on. The original goes on at once and the second page is lost |

## Learned

- The longest speech in either game's scripts takes 11 lines of the wide box: three pages.
- MORE changes from orange to red by itself in Shattered Lands: its color is one of the game's moving ones.
- A staged talk whose script ends right at a pick keeps its boxes up: the game waits there. Real talks go on or close.
- Under `sh -c "..."` Recompiled holds the output of the shell that started it: send a run's output to a file, or the command never returns.
- `loadsave.sh` stopped at Shattered Lands' title menu on a display of 1960x1140. With the window at 1930x1113, held clicks on LOAD SAVED GAME
  (960, 617) and LOAD (1430, 305) load the first slot.
