# The druid's Shapeshift, its balance (2026-12-26)

Shattered Lands, DOSBox 0.74, branch `claude/druid-shapeshift` from 6e74179f to 5f01efcf. 442 fights by a script, one druid (Cermak) alone
against the same foes, as itself and as the beast. The kits, gear and faults of the same day: [the plays](2026-12-26-shapeshift-plays.md).

## How they were played

- Area 0x01 at 103,24, the foes 4 to 9 squares off. A druid with no kit: 16, 46 and 66 HP at levels 2, 7 and 12 (the jaguar a Shapeshifter's);
  base AC 9, 7 and 5; a quarterstaff, +0, +1 and +2; STR 19, or 13 for an ordinary druid. The other three were killed in memory as the fight began.
- The beast changed on its first turn, which costs that turn (not the jaguar's). Computer Control did the rest of the fighting.
- "Lost" is the druid's own HP gone: 1000 HP more in memory let a fight be counted without the party's defeat.
- Left out: a fight with a foe over from the one before, and one that ended with nobody killed (fewer than 20).

## Fights won (rounds, the wins' mean)

| Level | Foe | Beast | Staff, STR 19 | Staff, STR 13 |
|---|---|---|---|---|
| 2, jaguar | Slig | 5 of 18 (5.8) | 3 of 20 (8.3) | 0 of 7 |
| 2, jaguar | Sand Howler | 1 of 17 (8) | 1 of 12 (4) | 0 of 10 |
| 7, wyvern | Tribesman | 16 of 18 (4.9) | 14 of 17 (5.3) | 2 of 11 (11.5) |
| 7, wyvern | Otyugh | 8 of 11 (3.8) | 5 of 10 (6.8) | 0 of 11 |
| 7, wyvern | two Tribesmen | 6 of 21 (5.8) | 2 of 24 (6.5) | 0 of 17 |
| 12, mastyrial | two Tribesmen | 11 of 11 (6.5) | 12 of 12 (6.2) | 0 of 5 |
| 12, mastyrial | Giant | 3 of 12 (5.3) | 2 of 12 (7) | 0 of 12 |
| 12, mastyrial | Dune Reaper | 4 of 11 (3.2) | 0 of 12 | 0 of 12 |
| 12, mastyrial | Earth Elemental | 0 of 12 | 4 of 10 (7) | 0 of 5 |

- Hasted, level 12: the mastyrial beat the Giant 6 of 8 and the Earth Elemental 4 of 11; the staff with STR 19, 5 of 6 and 5 of 5.
- The Earth Elemental needs a +2 weapon: a beast's attacks aren't magical, so only its poison hurts it.
- Spells (16 fights, elementals summoned and Hold Person, by `castfight.py`): 1 won, many out of time. Too few to go by.

## The stings

- Wyvern, 50 fights: 159 made, 83 hit, 40 saved, 35 killed. Mastyrial (30 damage on a failed save), 46 fights: 146 made, 70 hit, 43 saved, 22 failed.
- One strong foe at level 7, played on past the druid's own HP to the foe's death: Jaguar-Warrior (90 HP) 5.6 rounds as the wyvern and 6.2 with the
  staff at STR 19, Elite Guard (90 HP) 9.3 and 10.7, Braxat (147 HP) 26 (3 to 68) and 28. The mean is no better than a strong arm; the luck is: a
  90 HP foe dead in round 3.
- A sting's chance to kill, worked out from the log's numbers: Tribesman 27%, Jaguar-Warrior 16%, Giant 11%, Elite Guard 10%, Braxat 1.5%.

Water: none seen at the place of the fights.
