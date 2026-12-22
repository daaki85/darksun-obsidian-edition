# The champions' bout with the dwarf, the half-giant's great sword and the Tohr-kreen's chatkcha (2026-12-01)

Build: branch `claude/kreen-champion-chatkcha` (PR #509), at df4d86b. Save: `pens-after-scar`, then
`PT_NO_EDIT=1 sh arenatrip.sh` (no memory edit) and the walk onto the platform.

## Steps
1. `pens-after-scar`, `PT_NO_EDIT=1 sh arenatrip.sh`: two rests, Kurzak's call, the arena (488, 200), the
   autosave "Auto - Day 2, 17:01 - The arena". No water seen beyond ROUTE.md's.
2. `viewto.py 500 380`, clicks at (144, 140) and (150, 185): the party went to (472, 392), then a click
   onto the platform put it at (488, 472), and walking up to (488, 424) and back down did **not** start
   the bout. `walkto.py 504 360` (stopped at 504, 408), `viewto.py 504 360`, a click at screen (144, 145)
   (map 488, 425): the Announcer's champions' speech and `fight_on 1`.
3. Round 1's initiative: seven Champions: three +4 DEX (the Tohr-kreen, halfling, elf), three +2 (mul,
   defiler, **the dwarf, DEX 18**), one none (the half-giant).
4. `foeset.py`: the dwarf is combatant 39, creature 12: race 2 (dwarf), fighter level 7, 35 HP, scores
   19/18/12/12/12/12. `npcgear.py`: creature 12 worn Bone Helm, Bone Scale Leg/Arm/Chest Armor, held
   Metal Great Axe; creature 7 (the half-giant) held **Metal Great Sword**, its leather shield and bone
   scale worn; creature 6 (the Tohr-kreen) held **Obsidian Chatkcha** and Kreenfang +1, the Chitinward worn.
   The dwarf is drawn with Krikor's figure.
5. The champions renamed in memory (Dwarf, HalfGiant, Kreen...: no save made after) and the party's turns
   passed (`passn.sh 1`, `healparty.py`):
   - `Dwarf attacks Cermak with Great Axe (1d10): d20 = 2, needs 5+ (80%), hits AC 9, target AC 6 -> miss`
     (THAC0 14, STR 19's +3).
   - `HalfGiant attacks Cermak with Great Sword (1d10): ... -> HIT`, `hits Cermak for 15: 1d10 = [7] +8 STR 20`.
   - The Tohr-kreen, beside Cilla, struck with Kreenfang twice and its natural attack: the chatkcha is
     thrown only at range, which this short look didn't reach.
6. Stopped in round 2 (DOSBox and the dice log killed by pid; nothing saved).

Seen: the seven-champion bout starts and runs; every champion's gear is where it should be; the dwarf's
level, HP, STR and DEX are as built. Not seen: a chatkcha throw (no range), the bodies after the bout.
Stall: a loop of `passn.sh 1` + `healparty.py` passed nothing for three rounds of the loop on Gerakis's turn
(the END menu not found?); `passn.sh 1` run on its own straight after passed the turn.
