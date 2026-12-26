# 25 December 2026 · The program ending after a load

**Under test**: `obsidian-edition` at 53aa7571 (before) and `claude/exit-save-mark` (after), both games in DOSBox. Times are UTC.

On the playthrough Dark Sun Recompiled ended by itself, with code 0, seconds after a quick save was loaded. The cause
is the game's own. SAVE in EXIT: SAVE GAME? sets a mark, "quit after the save" (Shattered Lands' DS:54FEh, the sequel's
DS:627Ch). The save window reads it after a save or a load, and nothing ever cleared it.

**The play, the same each time**: Escape, SAVE, the save window left (Escape or EXIT), then a save loaded and 25 seconds waited.

| Game | Window left by | Mark after it | After the load |
|---|---|---|---|
| Shattered Lands, before (`pens-after-arena`) | Escape | 1 | the program ended 11 s later |
| Shattered Lands, after | Escape | 0 | plays on |
| Shattered Lands, after | EXIT | 0 | plays on |
| Wake of the Ravager, before (`ravager-arslan`) | EXIT | 1 | the program ended as LOAD was clicked |
| Wake of the Ravager, after | Escape | 0 | plays on |
| Wake of the Ravager, after | EXIT | 0 | plays on |

- 00:19 Shattered Lands, after: SAVE in EXIT: SAVE GAME?, a row, a name, SAVE. The save was written and the game quit, as it should.

**Learned**

- A tester's own Escape and SAVE, cancelled, was enough to end the program many minutes later. It had been put down to a stray click.
- `RAV_SKIP=save_exit_answer,save_exit_left,save_exit_clear` with `ravload.sh` gives the sequel without the fix.
- `ravclick.py` waits for ever when the game ends under it: give it a `timeout`.
