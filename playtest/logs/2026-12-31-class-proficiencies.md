# What gladiators, rangers, thieves and fighters learn by level

Under test: branch `claude/class-proficiencies` (pull request 2035), both games on DOSBox at 320x240. The party of `fountain-user` and of
`ravager-after-ambush` remade in memory with `profset.py`, so no save was made. Every hit's worked-out damage was held against the hit points the
game took off, and every HIT or miss against its needed number (`profcheck.py`).

## Whole fights

| Fight | Shattered Lands | Wake of the Ravager |
|---|---|---|
| A | 75 attacks, 31 hits, none wrong | 56 attacks, 47 hits, one off: a protection took 18 of it, as the log said |
| B | 67 attacks, 30 hits, none wrong | 64 attacks, 65 hits, none wrong |
| C | 60 attacks, 24 hits, none wrong | 65 attacks, 49 hits, none wrong |
| D, by night | 42 attacks, 18 hits, none wrong | 56 attacks, 29 hits, none wrong (a lit hall, no night penalty) |
| E | 72 attacks, 23 hits, none wrong | |

Between them: levels 7 to 21, the Arena Champion, Twin-blade, Brute, Stalker, Justifier and Seeker, plain members of all four classes, a fighter/thief,
and members with scores of 3 whose checks failed.

## After Codex's review

Codex read the pull request and found nine faults. All were real, and what could be played was played again on the mended Loader.

| Tried | Shattered Lands | Wake of the Ravager |
|---|---|---|
| A taunt with two swings of one attack | The second has no +1, as the game counts it | Each swing is worked out by itself, and the second has it |
| An enraged foe: 2 worse to hit, 1 more damage, AC 1 worse | Right, 16 rounds | Right |
| A foe with WIS 14 | | "no effect", and no second try |
| The dice log stopped and started in the middle of a fight | Every bonus and the taunt go on, nothing is told twice | The same |
| The switch off and on in the middle of a fight | The rows and the taunt clear in a second, and come back | The same |
| Tumbling | Rolled anew in rounds 2, 6, 8 and 9 | Rolled |
| Tend Wounds as the fight ends | 3d3 at ranger level 9: Jenna +6, Ester +5, Seneca +8 | 3d3: +5, +5, +6, +3 |
| Camouflage under the open sky (the Tribe's Village) | A ranger/thief hiding as a thief: 63, halved in daylight, +10 = 41 | |
| Camouflage in the slave pens | Not rolled: the pens are not the wilds | |
| Hits after all that | 32, none wrong | 18, none wrong |

Also seen in Shattered Lands: Hunting with a sling (+4, no STR), and a Seeker of earth at level 12 with a wooden bow (Strong Draw +7 and Hunting +2).

## Learned

- `profset.py MEMBER cls=13 enemy=5`: a member made a ranger without a species enemy opens that window, and nothing on the map works under it
  (`startat.py` says "did not step"). In Wake its EXIT is at 210,158 for `ravclick.py`, and the box's EXIT at 124,93.
- A foe's saves and WIS put low in memory make a taunt certain: a templar saves on 6, and WIS 14 is immune.
- `pens-after-arena`, `startat.py 0x10 67 57`, `pointer.py attack` and a click on a Ssurran is a fight under the open sky.
- Two `fightout.sh` at once on one game press each other's keys. Wait for the first to end.
- A gladiator put at level 21 gains a level at the first kill, and the weapon window opens: `fightout.sh` stops there.
