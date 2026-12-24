# Isles people a quest needs, killed (issues 1483, 1484, 1492), 2026-12-23/24

Build: branch claude/isles-quest-deaths at c50594780, the Loader's patched SL from `start.sh`. Save `temple-saved`,
then `startat.py` to each map (autosave off). Nothing was saved after a memory edit.

## 1484: Dirssa killed in the ssurran village
- `startat.py tribe-village`, the attack pointer on Dirssa, one blow: **the whole village turned on the party, the
  shaman stayed friendly**. `fightout.sh` ended it.
- n178 = 16: *Dirssa unmasked* set by his `killed` handler. The death line ("Dirssa's scales peel away like a shed skin
  as he dies...") came up and was caught only with a frame loop: `fightout.sh` clicks narration away at once.
- Talking to the shaman then gave the relic, with 4,000 XP: n178 = 2064, *Relic given* set. The main quest goes on.

## 1483: the Ruler killed in disguise in the maze
- `startat.py fear-maze`, attacked the Ruler while it still wore a stolen face; `fightout.sh`.
- n177 = 4096: *Ruler fight* set by the new `killed` handler, so the fight counts though it never began by the script.
- Walking on to row 79 showed "The thing on the floor changes face after face..." and set *Ruler fallen*: n177 = 4160.

## 1492: the old gardener on the giants' isle (not finished)
- **`startat.py giants-isle 53 26` lands on a blocked square** (the cliff beside the stairs, 64 in the layout's grid): the
  party stood in place and every walk said NO PATH FROM HERE. The stairs up to the flower bed are columns 48-51:
  `startat.py giants-isle 49 28` lands on them.
- Attacked from the stairs, the gardener fought. **His AC is 0** (his body is the Watcher's sheet, base 114), so
  each blow needs 16+ (25%), and `fightout.sh` went round with Tab + Return reporting STUCK: Tab chose him but Return
  did nothing on some turns. A click on him with the attack pointer did attack.
- My own click loop then walked the party down the stairs, where the giants' trigger stopped them ("A giant puts his
  hand across the steps. 'See the chief first,' he rumbles.") and the camera went off to the map's corner. I stopped
  the play there with the gardener at 1 HP; *Gardener dead* (n187 bit 4) was never set by a kill.
- What this leaves unplayed: his `killed` handler (the same one-flag handler that worked for Dirssa and the Ruler)
  and the bloom trigger by the bed. Both are covered by tests/test_quest_deaths.py and the layout checks.
- A mistake to avoid: `gameflags.py n187=17` WRITES (any `=`); I meant to read. Undone at once with `n187=1`.
- A second: pressing Escape with nothing open brought EXIT: SAVE GAME?; Escape again closed it (never Save).

## Not played
1485, 1486, 1487 and 1493 (the outpost's deaths, the grove's deaths, the full pack): the check and the layout tests
cover them; no play reached them in the time.

## Water
No new area reached.
