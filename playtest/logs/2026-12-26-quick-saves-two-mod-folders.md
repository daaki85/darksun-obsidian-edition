# Quick saves: two mod folders on one game, and a game whose folder nobody names

**Under test**: branch `claude/plain-save-copies`, both games in DOSBox 0.74 on copies of their own. Items 1 to 4 on f0533a3d7's
code, item 5 on c1af6ff0d (the lock's new `game.lock` joined). Saves: `pens-after-arena` and `ravager-after-ambush`. No memory edits.

1. Seven F5s in Shattered Lands: slots 1, 2, 3, 4, 5, 1, 2. F9 and F1 together open one window.
2. The game's own Loader closed, and the dice log of a **second mod folder**, whose Options tab names another copy of the game, joins it:
   four F5s take slots 3, 4, 5, 1, the right ones, in the game's own folder. (2.21.7 went by the other copy and wrote over the newest.)
3. `game.lock` emptied, as in a game started by hand: after ten seconds the log says that quick saves and autosaves are off, and says so again at F5
   and F9. The five quick saves keep their bytes.
4. The folder named again (`notegame.py`): F5 works within two seconds, with nothing restarted.
5. Shattered Lands again (three F5s in turn) and Wake of the Ravager (six F5s in turn, F9, F9 with F1, F5 with F2 at seven intervals and a load
   right behind): every "saved" has its new file, every "busy" none.

One F5 in Wake, in a run on f0533a3d7, 2.5 seconds after another, gave no save and no line. Not seen again in the six after it; not explained.

## Learned

- F5, F9 and the autosaves need the game's folder in the Loader's lock file: `start.sh`, `ravstart.sh` and `start_dosboxx.sh` run `notegame.py` for
  it. A DOSBox started any other way needs it by hand: `python3 notegame.py PIDFILE FOLDER`.
- With F9 off, Escape right after it opens the game menu, and the keys are the game's until it is closed.
- After `start.sh` the menu takes no `click.py` until one real click has given DOSBox the mouse.
