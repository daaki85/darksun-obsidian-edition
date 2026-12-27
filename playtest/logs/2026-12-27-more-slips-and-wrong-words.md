# More slips in the talk, and four wrong words on screen and in the log, 2026-12-27

The playtests' second look at Wake of the Ravager's talk (18 slips and two item names), and the finds 24 to 27 of its first half.

## Played (DOSBox, the Loader's copies of both games)

| Test | Seen |
|---|---|
| Wake, `ravager-roost`, `ravprobe.py 220017892500250000` (the tome's own command, effect 37 on the active member) before the change | "Ar'Anda gives Feebleminded to Thy'rokh"; the record: spell -1, caster 0 |
| The same for the whole party (target 32766), after it | "Feebleminded on Ar'Anda" and the other three |
| The Effects screen then | "Feeble" under each portrait ([picture](img/2026-12-27-feeble-wake.png)); "Dead" and "Okay" as before |
| The font's old command (22h request 46, 11120203) on the living Ar'Anda | "Message: Cannot raise" |
| The font's mended part (GPL 165 from 43Ch) on her | 1 to 47 of 48 HP, Feebleminded gone, no message |
| The same from 45Ch on the dead Terrannus | Raised, 63 of 64 HP |
| Shattered Lands, `pens-after-arena`, `addeffect.py` 0 to 3 with 19 | "Feeble" under all four portraits; "Paralyzed" and "Okay" after a fresh load as before |

Not played: the mended lines of talk and the two item names (tests read them from the Loader's copies), healing at rest by
several spells (a unit test), and Dark Sun Recompiled, which must be built again for the two games' `status_feeble`.

## Learned

- An effect put on by a script (22h request 23) has the spell -1 and the caster 0, the first member's number.
- Request 46 casts a spell: its last number ends in the spell (203 Raise Dead, 210 Heal). Request 40 takes an effect off.
- Fields of a combatant: 13 its hit points, 22 its status (1 Okay, 7 Dead in the sequel).
- The status under a portrait is copied with a length that counts the end too: 7 for six letters.
- In a probe, `16270f8201` once and then `168c3482018201` for each member walks the party in 8028h; 41h with it (`418928`) makes
  that member the active one, whom 802Ch means then. 09h doesn't.
- `ravprobe.py` works once a start: a second probe needs `ravload.sh` again. The dice log's panel covers Reyhan: `l` first.
