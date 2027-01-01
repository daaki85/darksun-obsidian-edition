# 3.0.5's final build in Wake of the Ravager (2026-12-30)

Under test: the mod's 86d8200c3 and Dark Sun Recompiled built from 1b62fba, with DSCLOG2 4f56de5e, on Linux in the 4:3 picture. The shop fix had
changed DSCLOG2, and no fight or rest had been played on it. `ravload_recomp.sh` loaded the saves, and nothing was saved after them.

| What | Save | What happened |
| --- | --- | --- |
| A fight | `ravager-after-ambush` | The thieves in the alley, by Tab and Enter: won in round 3 with four kills. The log had the rolls, a hiding check, the bleeding, the gythka's trait and each member's XP. |
| A rest | `ravager-roost` | A room for one night, then a look at the fire ring: eight hours, with the healing first, then each member's hit points and PSP. |
| A sale | `ravager-after-ambush` | The ranged-weapon stall: the Obsidian Chatchka +1 for 972. The money went from 5,000 to 5,972 and the log told the sale. |
| A purchase after it | the same | A click on the arrow for 1,512: the arrow on the pointer, 4,460 left, and the next thing in its place on the shelf. |

The program's log had no missing function in any of them.

Learned:

- **The combat log gone after `ravroute.py`**: one of its clicks can land on the log's **L** button, which puts the log away. **L** on the keyboard
  brings it back. It looks like a fault and isn't one.
- **Reyhan, the innkeeper**, stands half behind the log's window after the load: the eye goes on him at game 151, 116.
- Water: none seen in the alley, the inn's rooms or at the stall.
