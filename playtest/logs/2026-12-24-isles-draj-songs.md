# The Isles' and Draj's songs, and the music after a fight (2026-12-24)

Under test (branch `claude/isles-draj-songs`): thirteen of our maps play another song, their fights have fight music, and it ends
with the fight. DOSBox at 320x240 and Dark Sun Recompiled (narrow view), save `pens-after-arena`, nothing saved. "Before" is a
second copy of the mod from the branch's base. `buildcheck.py` names the same three differences on the base as on the branch.

## The song on each map

`startat.py MAP --clear`, then the song playing (DS:3D75h):

| Map | Song | Map | Song |
|---|---|---|---|
| Far Sands | 5 | Curse Ruins | 16 |
| Collapsed Tunnel | 13 | Fear Maze | 21 |
| Merchants' Isle | 6 | The Skimmer | 18 |
| Tsalaxa Outpost | 14 | Market of Draj | 9 |
| The Tribe's Village | 10 | House Tsalaxa | 14 |
| Druid's Isle | 23 | The Pyramid | 20 |
| Giants' Isle | 8 | | |

All thirteen as their layouts ask.

## A fight in the Collapsed Tunnel

`startat.py tunnel 63 56`, a step down to the earth elemental, `musicwatch.py` running:

| | Song | Part asked in the fight | After it |
|---|---|---|---|
| Before, DOSBox | 23 | 0 (the step asked for isn't in the song: calm) | |
| The new songs, DOSBox | 13 | 8, the fight's | |
| The new songs, Recompiled | 13 | 8 | **still 8, the latch at 1** |
| And `fight_music_ends`, DOSBox | 13 | 8, the latch 8 | 1, the latch 1 |
| And `fight_music_ends`, Recompiled | 13 | 8, the latch 8 | 1, the latch 1 |

The fight music going on is the original's own fault, on the list of bugs left alone until now ([its first
study](2026-12-15-preserver-quirks.md)): the fight's end (63004h) asks for the walking music only when the latch (DS:0D9Ah) isn't 1,
and the fight's level (62F2Ah) was asked of the driver without the latch. No script asks for music on our maps, so every fight met it.

- The foes were killed in memory (`killfoes.py`) and the turn then ended by hand.
- Which steps a song has: controller 120 (78h) in its XMIDI score. Every map of the game's own asks for one its song has.
- `passn.sh` looks for a window named dosbox: on Recompiled its click opens the END menu, and E goes to the game's window by hand.
- Recompiled needed no new lists: `no function` 0 in its log.
- Water: none seen, the visits were a few seconds each.
