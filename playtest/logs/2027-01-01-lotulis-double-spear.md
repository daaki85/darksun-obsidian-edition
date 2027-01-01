# The lotulis and the double spear apart (2027-01-01)

Under test: the book's dice in Wake of the Ravager, the double spear's extra attack and twirl, and the lotulis' parry (branch
`claude/lotulis-double-spear`). In DOSBox, the gear, weapon specs and hit points set in memory, nothing saved.

## Shattered Lands (`fountain-user`, the gate guards)

Jenna as a 9th-level Gladiator with a spec in the double spear, a guard on each side.

| What | Seen |
| --- | --- |
| The twirl | Each guard at -1 to hit and damage in the round it was first attacked and the next, the line in both; gone after that, and no second twirl |
| The extra attack | The round's 2 attacks on the first guard, then 1 on the other at -1 damage (-2 in a round of Identify Weakness, which doubles it) |
| One guard beside Jenna | 2 attacks, no extra |
| An attack of opportunity | 1 attack; it twirls, and gives no extra attack |
| The lotulis, Jenna's and then a guard's | Its holder's AC 1 better in the attack line; the guard's last attack went to a second of the party |

## Wake of the Ravager (the Draxans' ambush)

Gerakis with a wooden double spear and his longsword, the specs double spear, gythka and lotulis; then a stone lotulis.

| What | Seen |
| --- | --- |
| The item boxes | Stone Lotulis 1D10-1/1D12-1, Wooden Double Spear 1D8-2 |
| The dice in the log | 1d10, 1d12 on a half-giant (a large target), 1d8 |
| The Draxans, specialized in the lotulis | AC 1, 1 better = 0 against every melee attack; their last attack on a second of the party |
| The twirl and the extra attack | As in Shattered Lands |
| Gerakis with the lotulis | AC 7, 1 better = 6 |
| Terrannus with a lotulis | No parry: a Crusader has weapon expertise, and the parry asks for a weapon spec |

## Dark Sun Recompiled, 1920x1080

| What | Seen |
| --- | --- |
| Wake (`ravager-after-ambush`, the soldiers' house) | The extra attack, the twirl, the parry, and the lotulis' last attack on a second soldier |
| Draxans' arrows at Gerakis with the lotulis | AC 7, as without it: arrows are not parried |
| Shattered Lands (`fountain-user`, 19 rounds) | The extra attack and the twirl; both weapons' wide item boxes |
| `dsun.log` | No "no function" in either game |

## Learned

- **Attach `ravdice.py` before the ambush begins.** Attached in the middle of round 1, the log counts its rounds from the next one, so it is one behind
  the helper: what lasts some rounds (the twirl, Arena Acting) is then named a round too long, with "+1 weapon" or "in bonuses" making up the rest.
- **The sequel's inventory takes no click until the mouse is caught**: `xdotool mousemove --window W 320 240 click 1` once, then `ravclick.py` works. The right
  hand is at (64,92), the fourth portrait at (28,165).
- **`buildcheck.py` names two differences that are none** here: `label_put` (its `panel_dirty` is a variable) and the tail's `kit_names` (the Loader writes it).
- `heads.py` prints the helper's three tables in both games: who is too dull for the twirl, who parries, and the round each was twirled at.
- **Keep the pointer away from the screen's edge in a fight on Recompiled.** At the top edge (y 8 of 1080) the map scrolls all the time, in foes' turns too.
  Once the game stood for good in an Arena Guard's turn, in the arrow's flight. That code keeps the arrow inside the view, so a view that scrolls away can keep it from its target (read in the
  code, not proved). It didn't come again in 19 rounds.
- **`live.py` sets `DISPLAY` from `PT_DISPLAY`** (`paths.py`): a script that runs it and then sends keys with xdotool sends them to display :55 unless `PT_DISPLAY` is set.
- `placefoe.py THING 1 0 1` and `THING -1 0 1` on Jenna's turn put a foe on each side of her: the extra attack comes at once.
