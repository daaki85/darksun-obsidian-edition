# Isles people a quest needs, killed (issues 1483, 1484, 1492), 2026-12-23/24

Build: branch claude/isles-quest-deaths at c50594780 (1484, 1483) and 32cacb85f (1492), the Loader's patched SL from `start.sh`. Save `temple-saved`,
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

## 1492: the old gardener on the giants' isle, played to the end (32cacb85f)
- **`startat.py giants-isle 53 26` lands on a blocked square** (the cliff beside the stairs, 64 in the layout's grid): the
  party stood in place and every walk said NO PATH FROM HERE. The stairs up to the flower bed are columns 48-51:
  `startat.py giants-isle 49 28` lands on them.
- **His AC is 0, from the book**: he is a raaig like his twin, and *Terrors Beyond Tyr* p. 84 gives AC "as in life, or 0",
  at least 8 HD, a 1d8 diseasing touch and harm only from +1 weapons. With plain weapons each blow needed 16+ (25%) and
  `fightout.sh` went round with Tab + Return reporting STUCK. A first try left him at 1 HP when my own click loop walked
  the party down the stairs (the giants' "See the chief first" stopped it there) and the camera went to the map's corner.
- The run that worked: `itemplus.py 40 3` on Cromwell's axe (memory only, never saved), the attack pointer on him from the
  stairs, `foeset.py 13 hp=1` as `fightout.sh` does, then a click on him on each party turn (coordinates from `foepos.py`,
  fields 5 and 6: the name is two words). Finster's +1 arrows killed him in one round, 3,000 XP.
- n187 = 21: *Gardener dead* (bit 4) and *Camp roused* (bit 2) set by his `killed` handler.
- Walking up to the bed (808,376) showed "You cut the stem gently and pack the flower in moss from the bed." (picture on the
  PR), gave the Halfling Bloom and set *Bloom taken*: n187 = 53.
- The cure: n189 bit 3 (*Flower wanted*) set by hand, `startat.py druids-isle 57 25`, the look pointer on the Druid and the
  look box's first icon (183,85) opened his talk: "That's the one!..." Keys 2 then 1 ("Can you brew the cure now?",
  "We'll wait."), then clicks on the narration: the night passed, *Cure brewed* set (n189 = 24), the bloom taken and a
  Halfling Cure given. The quest goes on with the gardener dead.
- Mistakes to avoid: `gameflags.py n187=17` WRITES (any `=`); and Escape with nothing open brought EXIT: SAVE GAME?
  (Escape again closed it; never Save).

## Not played
1485, 1486, 1487 and 1493 (the outpost's deaths, the grove's deaths, the full pack): the check and the layout tests
cover them; no play reached them in the time.

## Water
No new area reached.
