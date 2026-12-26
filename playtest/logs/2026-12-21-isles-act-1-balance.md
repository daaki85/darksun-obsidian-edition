# 2026-12-21: Grey Isles Act 1's fights at levels 5 to 10

Under test: Act 1 as merged (`f2acecca`), for balance. Nothing in the game was changed. Four copies of DOSBox 0.74 with
the Loader's patched game ran side by side, each with its own work folder and display.

**The parties.** `temple-saved`'s four (Cromwell fighter/preserver, Balthbeorn fighter/druid, Finster fighter/cleric,
Cenna fighter/thief), raised by the game's own awards to 5/6, 7/8, 8/10 and 9/12 at most, with their own gear. Their
best weapons are +1 and Cromwell's axe is plain. They own nothing +2. The raised saves aren't in the repository.

**The play.** The game's Computer Control played the party
([recipe](../PLAYTESTING-FIGHTS.md#a-whole-fight-played-by-the-game)). It cast no spells, so these numbers are for weapons
alone. One or two runs a case: enough to show which side wins, not a chance of winning.

## The easy fights

Rounds and damage taken by the whole party, from the dice log's `Fight over:` line.

| Foes | Level 5 | 7 | 8 | 10 |
|---|---|---|---|---|
| Soldier kanks (5) | 1 round, 0 and 2 | 2, 0 | not played | not played |
| Silt runners (7 to 10 kills) | 3, 0 | 2, 47 | 2, 0 | 2, 6 |
| Cliff floaters (8, night) | 2, 5 | 2, 10 | 2, 0 | 2, 0 |
| Wall-walkers (2) | 1, 5 | 1, 0 | 1, 0 | 1, 0 |

## The greater earth elemental

63 HP, AC 1, THAC0 7, 4d12 a hit, hurt only by +2 or better weapons. A flood fill of the layout's floor from (56,57)
without the trigger's squares [63,53,2,12] never gets past column 69, so the fight can't be walked round.

| The party's weapons | Won | Runs |
|---|---|---|
| Its own (+1 at best) | 0 of 6 | level 5, 7, 8 twice, 10 twice; 6 to 12 rounds, the elemental at 63 HP in five and 43 in one (poison) |
| Cromwell's axe made +2 | 0 of 6 | 7, 8 and 10 twice each; 9 to 14 rounds, 7 to 39 HP left |
| Balthbeorn's cahulaks made +2 | 6 of 6 | 7, 8 and 10 twice each; 1 or 2 rounds |
| Both made +2 | 6 of 6 | 5 twice, 7, 8 twice, 10; 1 or 2 rounds, up to 108 damage taken |

![The party down, the elemental standing](img/2026-12-21-isles-act-1-balance/elemental-wins.png)

**With spells and no +2 weapon.** Slots filled as after a rest; Cromwell cast Lightning Bolt, then Ice Storm, each turn, the
rest under Computer Control. Won 0 of 2 at level 7, 1 of 2 at 8, 1 of 2 at 10. The dice log shows its magic resistance as
40%: 25 from its sheet and 15 from the Amulet of Magic Resistance it carries as loot. The book gives greater elementals
resistance to priests' spells only (Terrors of the Desert, PDF p. 35). With the sheet's 25 set to 0 in memory: 0 of 2,
0 of 2 and 2 of 2.

**Hurt by +1 weapons** (kind 8 in memory): won in 1 round at 5, 7 and 8. The 18 HD version's 81 HP and THAC0 5, also hurt
by +1: 1 round at 7 (twice), 8 and 10. Either change would leave no fight.

**Which +2 weapons a party can have by then** (the walkthrough's order and [ITEMS.md](../../obsidian-edition/ITEMS.md), not
played): Swiftbite in Teaquetzl's house, Glasshewer and the Gythka +2 at the elven slavers' camp on the doorway's own map,
Headsman from the Announcer in the Sand Oasis if he isn't spared, and Dag's Dagger +3 from Dagolar. A party can miss them all by
[the shortest route](2026-12-20-isles-wall-walkers.md#earliest-route-checked-separately).

## Experience and loot

- The dice log's kill awards are right: 10,000 for the elemental and 1,500 a wall-walker, shared by four, halved between
  two classes, 10% more for a prime requisite.
- Act 1's deeds give 1,000 to 3,000. The game's own scripts give the party 500 to 6,000 for most deeds, with one each of
  12,000 and 20,000.
- The act's only +2 weapon, the Great Sword +2, lies past the elemental.

## Seen on the way

- **Not Act 1's**: a member under Computer Control with a bow and no arrows spun 69 rolls and stopped with END MOVE up.
  Pressing E went on. Seen once, cause not looked for.
- **A false item report**: after one of the many jumps the dice log said Balthbeorn's Leather Bag was gone. Both his bags were
  there. Seen once.
- **Test mistakes, not bugs**: kanks that never came (their flags aren't cleared by a jump), and wall-walkers that never
  fought (the party had been put inside a wall). Both are in the recipe.
- No new area, so no new water.
