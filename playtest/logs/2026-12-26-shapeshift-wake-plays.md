# Shapeshift in Wake of the Ravager, play by play (2026-12-26)

Wake's side of [the druid's Shapeshift](2026-12-26-shapeshift-plays.md), whose table holds the faults found and their fixes. Three games in
DOSBox side by side from `ravager-after-ambush`, Terrannus made a single-class druid in memory, most fights the four thieves of Tyr (area 50).
Dark Sun Recompiled only for the film. How to repeat it: [the recipe](../RESEARCH-RAVAGER.md#a-druids-beast-in-the-sequel).

Before each change the creature record, the sheet, the map thing and the carried items were kept, and compared with those after the way back.
"The same" below means all of them, hit points and place aside.

## The beasts and the kits (helpers of 6e74179fe and 650f7c85a)

- Wyvern, mastyrial, fire drake, jaguar: change, healing, AC, Move, attacks and change back. The same each time.
- A fall as wyvern, mastyrial and fire drake, wins, leaving the area in mid-fight, a save and load afterwards, a level won as a beast: the same.
- The Shapeshifter's six changes, and a save from the fourth; Lifebinder, Grove Warden, Wilderness Avenger, Wild Fury and Wasteland Seer.
  Thy'rokh's AC 1 as a wyvern is no fault: the beast's 3, less the Grove Warden's 2.
- Two druids changed in one fight. Flame Blade ends with the change.
- A fight ended by the story while a jaguar: "The fight is over, and Terrannus is no longer a jaguar", the same.
- A save loaded in the middle of a fight as a beast: the druid as the save has it.
- A party brought from Shattered Lands with two druids: both changed and back, the same.
- Strength 23, beast 16, spell ended 12, back 19: the druid's own again. Haste stays on the beast.

## Gear

A foe's weapon was made to cast the power on each hit (the recipe says how).

- The druid in its own shape lost a longsword and three pieces of leather to Crystal Brittle (103), 275 and Detonate (235).
- A wyvern hit 5 to 8 times by each of 103, 275, 283, 284 and 235 lost nothing, and was the same after the change back.
- Finster, from Shattered Lands with a full pack, took Detonate for two rounds and Crystal Brittle as a beast: nothing lost.

## The last helpers (d53e258ee, DSCLOG2.EXE bf9decd7)

- **The sting's save**: `d20 = 16, needs 8 (65% to save) -> saved`, as before. With `STING_SAVES = {"wyvern": ((7, 4),)}` set for the test
  only: `d20 = 6 +4 a druid's sting = 10, needs 8 (85% to save) -> saved`, a save the bonus made, and `d20 = 3 +4 a druid's sting = 7, needs 11 (70% to save) ->
  failed`. Ar'Anda's own Poison spell on the same foes got no +4. Daaki kept the sting
  without a bonus.
- **A spell aimed, Escape, USE, Shapeshift**: the turn passes, the pointer is the walk arrow then and on the next turn, nothing is cast, no slot spent.
- **The waylaid banner**, left by the tool for area 50 and not by a trip's own roll, then the thieves walked into: up once before round 1, its
  text cleared, eight rounds after it with no hang.
- In that fight Terrannus became a fire drake, killed all four and ended it as a beast: the same. A fall as a wyvern: the same.

## The mastyrial and crushing weapons (f3223a968, #1693)

One fight of a druid of level 12 as a mastyrial against two Thugs with clubs and two Thieves with obsidian swords and knives, the weapons' plus set in memory.

| Struck by | Seen |
|---|---|
| clubs, plain, +3, +5 | nothing every time (the +5: `Terrannus takes none of the 53 damage: crushing weapons can't hurt a mastyrial`) |
| a sword and knife of +3, of +5 | in full (`Thief hits Terrannus for 13: 1d8 = [8] +5 weapon`, 13 HP gone) |
| fists, claws, a bite | in full (11 and 12, 1 to 4, up to 8) |

It healed 3 HP each round. The Look text reads NO CRUSH, and in full "Crushing weapons can't hurt it.", with no plus named. That was read from
the Loader's own `monster_lines`: the look pointer is barred on a party member, so the box itself opens only on a foe.

![The banner over the thieves of Tyr](img/2026-12-26-shapeshift-wake-waylaid.png)

## The change's animation, and LOAD (e25ad4edd and be374c122, DSCLOG2.EXE f6804429)

Each change filmed at 20 frames a second, the figure's picture, script step and whose turn it is read from memory beside it.

- **Wyvern, mastyrial, jaguar, fire drake**, there and back: steps 1 to 12, then 13 to 24, about 115 ms each; the turn stays the druid's
  throughout and passes once, 0.4 seconds after the last. The Shapeshifter's stays after the change. The same druid each time.
- **The fire drake jumped at the last frame**: the frames had a drake with gray stripes and its head low, its own picture (11006) has none. Reported, and being
  drawn again.
- **Four druids in one fight**: Terrannus and Thy'rokh play it. Ar'Anda and Gerakis, an elf and a half-giant who can't be druids in play, change without.
- **Computer Control** put on and the change pressed on one USE screen: one turn passed, then three rounds of bite and sting. **Haste**: one turn each way.
- **A win in the round after the change, a fall at the next blow**: the same druid.
- **At 15000 cycles with the "attacks of opportunity" label up** a step takes 0.35 to 0.6 seconds, and the turn passes at the helper's limit, about step 10.
  The rest plays on and nothing sticks. At the Loader's 35000 it takes its 1.1 seconds, label or not.
- **LOAD with slot 1 empty**: gray until row 2 is chosen by a click or Down, then it loads. **Found**: from the last save Down went to the empty first row with
  LOAD lit, and LOAD began the game in Tyr with no party. Mended in be374c122 (`load_down`): with a save in 2 alone, in 2 and 5, and on an
  empty page, Down and Up stay on saves and LOAD stays gray where there is none.

![Terrannus becomes a wyvern, every second frame](img/2026-12-26-shapeshift-wake-animation.png)

## Not played

- The banner from a trip that rolls foes itself, on these helpers: the trips tried from areas 1 and 59 met none.
- A fall on Dark Sun Recompiled: in the build used for the film a fallen druid stayed a beast, for want of one helper routine in its lists.
- Balance: my damage totals read 0 (the parser missed the foes' lines), so no number from these fights is used.
  [The 442 fights](2026-12-26-shapeshift-balance.md) are Shattered Lands' own.
