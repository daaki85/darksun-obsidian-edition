# The druid's Shapeshift, its balance (2026-12-26)

[Wake of the Ravager's fights](#the-same-in-wake-of-the-ravager) are below. Shattered Lands, DOSBox 0.74, branch `claude/druid-shapeshift` from 6e74179f to 5f01efcf. 442 fights by a script, one druid (Cermak) alone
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

## The same in Wake of the Ravager

Helper build 4af8ad2d, 133 fights: Terrannus (`ravager-after-ambush`) as a druid with no kit, 64, 88 and 98 HP at levels 7, 12 and 17, in his own armor
(+0, +1, +3) with a longsword +1, +2 or +3; STR 19, his own, or 13. One foe put down beside the party in Tyr. The rest as above. Won (rounds, the wins' mean):

| Level | Foe | Beast | Longsword, STR 19 | Longsword, STR 13 |
|---|---|---|---|---|
| 7, wyvern | Treasure Guard | 8 of 9 (3.8) | 9 of 9 (5.3) | 0 of 3 |
| 7, wyvern | Revenant | 9 of 9 (7) | 8 of 8 (5.4) | 0 of 3 |
| 7, wyvern | Thug | 0 of 4 | 0 of 3 | |
| 12, mastyrial | Magma Golem | 7 of 10 (8.1) | 5 of 6 (6.6) | 1 of 2 (9) |
| 12, mastyrial | Yuan-ti | 2 of 9 (10.5) | 0 of 9 | 0 of 2 |
| 17, fire drake | Obsidian Golem | 10 of 11 (4.2) | 11 of 11 (7.1) | 3 of 3 (10.3) |
| 17, fire drake | Beasthead Giant | 1 of 9 (5) | 2 of 10 (8.5) | 0 of 3 |

- **The fire drake** deals about one and a half times as much a turn as the sword at STR 19 (15 to 22 HP, against 12 to 14), but is hit far more: its AC is -3,
  the druid's in armor +3 is -9. So it wins as often and sooner, or loses sooner.
- **The wyvern's sting** failed 8 of the Treasure Guard's 10 saves, a death each. The undead Revenant takes no poison: bite and tail alone won.
- **The mastyrial** has THAC0 14 with nothing added, and the Yuan-ti's AC is -4 in a fight: 36 of 241 attacks hit. The Magma Golem takes no poison.
- Left out: 11 fights with the wrong sword, 7 where the script's own key guarded a turn away.

**Found on the way** (d53e258e, Wake): under Computer Control a changed druid went on casting its own spells (Slay Living, Charm Mammal). Mended in
4af8ad2d: 26 turns as a beast with every slot full and none cast, while the unchanged druid, and Thy'rokh beside the beast, cast as before.

Water: none seen at the place of the fights.
