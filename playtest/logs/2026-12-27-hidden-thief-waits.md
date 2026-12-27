# 2026-12-27: a hidden thief who waits

A player's report on 3.0.0: "Waiting removes hidden from a thief in the round". Under test: branch
`claude/hidden-thief-waits` (the Loader alone, no helper change). A turn put off with WAIT keeps the thief hidden
until it comes round again.

**Read first**: WAIT makes the initiative 10, or 1 less when it is 10 already (59208h, the sequel's 5D93Dh). END TURN
and GUARD make it -1 (59288h, 5D9BDh). So "is the turn over" is the sign of the initiative.

| Where | What was done | What was seen |
|---|---|---|
| SL, DOSBox, `fountain-user` | Seneca hid and waited; a Guard attacked Seneca before the turn came back | hidden through three turns, then "Seneca is found, and hidden no longer"; no second try when it did |
| SL, Recompiled, 1920x1080, midday | Seneca hid (26 against 47), waited, attacked the Templar | hidden through four turns, "still hidden", BACKSTAB for 27 |
| Wake, Recompiled, 1920x1080 | Ar'Anda hid (the roll made 1), waited, attacked a Tyrian Soldier | hidden through five turns, "still hidden", BACKSTAB for 23; the next swing, no longer hidden, an ordinary one |
| Wake, the same fight | Ar'Anda waited as the last in the round | the turn comes straight back, still hidden, with no line of its own; BACKSTAB for 11 |
| Wake again, after #1856's fix (the attack read before the turn change) | Ar'Anda waited with a Draxan next, then waited in round 2 with nobody attacking | round 1: "is found, and hidden no longer" at the first blow, no second try; round 2: still hidden when the turn came back |

HP were raised and other foes killed in memory, so nothing was saved.

**Not played**: a waiting thief's attack of opportunity (the tests cover the bit it leaves), a ranger.

**Learned**

- W waits, G guards and Tab then Return attacks in both games: a whole fight can be driven by keys, reading `gd.whose_turn()`,
  `gd.fight_on()`, `gd.initiative(4)` and the helper's STEALTH word (header +204).
- A thief can't hide with an enemy beside them. In Wake's soldiers' house (`startat.py --rav 0x32 91 13`, then the sword on a
  guard) eleven foes come: kill all but the two Tyrian Soldiers with `aging.kill` in the first round, and the rest once a
  foe stands by the thief.
- Wide pictures in Recompiled: load at the kit's small window, then `xdotool windowsize $W 1930 1113` (the frame is 5 and
  28 pixels), and crop to 1920x1080+5+28.
