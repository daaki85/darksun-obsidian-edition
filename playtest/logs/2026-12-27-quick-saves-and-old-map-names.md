# Quick saves in the cloud, in turns and after a restart, and a friend's map: played (2026-12-27)

The mends of `claude/later-list-saves` (with the F9 window's and the quest list's branches merged in for the play), each beside
3.0.0, in both games. DOSBox-X 2025.02.01, and Dark Sun Recompiled where a case needs it. Saves used: `pens-after-arena` and
`ravager-after-ambush`. In the cloud case the quick saves were compared by checksum before and after F5.

| Case | 3.0.0 | The branch |
|---|---|---|
| F5 with five quick saves, four only in the cloud (listed, but they can't be read) | Both games: the new save goes over the newest, the one save that can be read | Both: no save is made, the log says why, all five stay. With three of them in the cloud, the older of the other two goes |
| F5 with the folder of the saves gone (Shattered Lands' `cloud_saves`, the sequel's whole folder) | Both: the message blames `quick-saves.json` | Both: the message names the folder. With the folder back, F5 and F9 work again without a restart |
| F9 with that folder gone | Both: "no quick save or autosave yet" | The same at first. **Found here**, mended, and seen right in both |
| RecompLauncher (a saves folder of its own) and DOSBox in turns, then F9 and F5 | Both: F9 marks slot 4, the older one; F5 then goes over slot 5, the newest | Both: F9 marks slot 5, F5 goes over slot 1, the oldest |
| The start after such a turn | | **Found here**: the Loader told of `DARKRUN.GFF`, the running game's own file, as an older save to be put in a slot. Mended |
| Quit to DOS and a second start in the same DOSBox-X window | F5 and F9 work in both games | The same. So the fault the mend is for was seen only in its unit test, not in a play |
| A friend's map put in under your own map's old name, while you carry an item of your map | Both: Old Kank Prod becomes the friend's Rusty Hook | Both: it stays Old Kank Prod, and the friend's item gets a number of its own |

![F9's pick after the turns: 3.0.0 on the left, the branch on the right](img/2026-12-27-f9-in-turns.png)

![The item after the friend's map came in: 3.0.0 on the left, the branch on the right](img/2026-12-27-friend-map.png)

## Seen on the way

- **The messages are in the Loader's log alone.** A player in full screen sees that F5 made no save only by the missing "Quick
  save" line in the combat log.
- **The sequel's shadows over F9's window**: figure and wall shadows stood over the LOAD window in one of 3 runs, then in one of 12.
  Handed to the thread that keeps the issues.
- **A sequel whose saves can't be read doesn't start at all**, in 3.0.0 as well, and the message names the file. The cloud case
  there was played with the files going out of reach after the start.
- **DOSBox-X's own restart of its machine (F12+R)** in the middle of a game stops with "DSCLOG: interrupts in use" and a stack
  overflow, in both builds. Quit to DOS first.

## Not played

- A real OneDrive or Dropbox folder: [a small library](files/2026-12-27-cloud-only-saves.c) made the named files unreadable.
- Windows.
- Water: no new area reached.
