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

Looked for again on c1af6ff0d's Loader, in Wake:

- F5 seventy times, one every 2 to 3 seconds, the last 35 with eight busy programs beside the game: each counted by DSCLOG2, each a save and a line.
- F5 twice in a row: up to half a second apart, the second is dropped while the first is being made (one save, one line). From 0.8 seconds on, two
  saves and two lines.

F5 and F9 pressed while a save is being made, on 514d3fb8d's helpers (Wake) and 0a47d31d7 (Shattered Lands), the second key 0 to 0.5 seconds after F5:

- Wake 21 of 21 and Shattered Lands 12 of 12 right. F5 F5: one save, one line. F5 F9: the save, then the LOAD window with that save chosen. No
  F5 or F9 of the player's reaches the game any more while the Loader's own save is made. The lost F5 above was one of those.
- In every F5 F9 of Shattered Lands (6 of 6) a patch of map covers part of the LOAD window, the rows' ends and the page buttons, until it is closed:
  the words "Quick save" end while the window is up. Seen in the recompiled program too. Left for the version after 2.22.0.

## Learned

- An F5 pressed while a quick save is being made counts as that save, with no line of its own. An F9 then waits for the save and opens the window after.
- `game.lock`'s engine line needs the folder mounted over the game's as well (`dosbox ""` for none): `notegame.py` writes it so since #1806. With
  `dosbox` alone, quick saves are off.
- F5, F9 and the autosaves need the game's folder in the Loader's lock file: `start.sh`, `ravstart.sh` and `start_dosboxx.sh` run `notegame.py` for
  it. A DOSBox started any other way needs it by hand: `python3 notegame.py PIDFILE FOLDER`.
- With F9 off, Escape right after it opens the game menu, and the keys are the game's until it is closed.
- After `start.sh` the menu takes no `click.py` until one real click has given DOSBox the mouse.
