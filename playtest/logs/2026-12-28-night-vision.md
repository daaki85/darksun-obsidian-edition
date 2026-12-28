# 2026-12-28: Night Vision, both games

Under test: branch `claude/night-vision` (DSCLOG 34420209, DSCLOG2 b502bc88) in DOSBox. Recompiled's wide view was not played: it needs the
new entry lists. Kits, classes, races and Wisdom were edits in memory (`kitset.py`, `ravkits.py`, the race byte at sheet +18h), with quick saves
and autosaves off. Nothing was saved.

## Shattered Lands

Save `fountain-user`, `gameclock.py 1` (KIT_OUTDOORS F0h, starlight), Pehtucl's speech clicked away.

| Who (all human) | Roll | Attacks at 01:00 |
|---|---|---|
| Assassin, Shinobi, Stalker | none | no penalty |
| Ranger with no kit, WIS 18 | 13 against 16: made | no penalty |
| Thief with no kit, WIS 14 | 16 against 12: missed | -3 starlight |
| Arena Guards | none | -3 starlight |

Seneca, a ranger who missed the roll, clicked an Arena Guard in no light with the sling: 14+ over the guard, and the shot wasn't made. Made a Stalker
on the same turn, the same click shot, at 11+.

![Jenna makes the roll, Seneca misses it](img/2026-12-28-night-vision-sl.png)

## Wake of the Ravager

Save `ravager-after-ambush`, `ravclock.py 1`, Tyr's thieves (`ravgo.py y 1224 x 1835 y 1253 x 1841`, answer 2, Space), fought to the end and won.

| Who (all human) | Roll | Attacks at 01:00 |
|---|---|---|
| Terrannus, a Stalker, and Thy'rokh, a Shinobi | none | no penalty |
| Ar'Anda, a thief with no kit, WIS 6 | 4 against 4: made | no penalty |
| Gerakis, a ranger with no kit, WIS 18 | 20 against 16: missed | -3 starlight |

No shot was tried in the sequel (its helper's shot is covered by `test_unseen_helpers.py`).

![Ar'Anda makes the roll, Gerakis misses it](img/2026-12-28-night-vision-wake.png)

**Learned**: `hoverlabel.py foe N` can stop a few dots above a figure and say "nothing". Move the pointer 5 to 10 dots up from the feet that
`shotinfo.py` gives (`click.py X Y none`) until `hoverlabel.py` names the foe, then press with `xdotool mousedown 1`, 0.15 s, `mouseup 1`.
Edit kits and Wisdom before the fight: the roll is made as it starts.
