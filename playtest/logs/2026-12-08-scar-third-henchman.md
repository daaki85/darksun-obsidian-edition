# 2026-12-08: Scar's third henchman (Daaki's report: his bout had two)

Under test: branch `claude/scar-third-henchman`. The Loader gave one of Scar's three henchmen an
object of his own (2611, a clone of 229, entity 306 of the pens' `RGN29.GFF` pointed at it) for a
two-handed sword, kept when all three were given the bone great axe (2026-12-05). The game's scripts
name the henchmen as "object 229" (script 137 at CC4h moves them to the arena, 2Ah, for Scar's bout;
script 3 to the pens at the escape), so the clone was left behind. The fix (`worldgear.mend_kin`, a
dice-log watch) gives every person of a clone's object their kind's number back, and the henchmen's
entity is no clone any more. No watchdog was run in this play (a slip: the checklist's step 6).

## The old build (2.21.0's worldgear), a new game
- `start.sh`, `topartyfight.sh`, `arenawaves.sh`, `leavearena.sh` in the background: 5 minutes to the
  pens (1816, 440).
- `kincheck.py` (new) in the pens: things of 229 **[242, 243]** at (98,80), (96,79); of **2611 [257]** at
  (96,70); gladiators 181 [268, 301], the trikal one **2610 [273]**. The bug is there from the pens' first load.
- Kurzak's talk: down arrow (311,187), Goodbye (30,189); `follow.py 29` to his stop (1592, 520).
- `qsave.py 1` gave "no answer (1) in 20 s"; the autosave after the area change (SAVQ07) wrote no
  CHARSAVE/DARKSAVE. Saved with F1 (row 1, the name, SAVE): `saves/pens-scar-clone-old`.

## The fix, first version (the thing's number only)
- `loadsave.sh pens-scar-clone-old` with the branch: things of 229 [242, 243, 257], 181 [268, 273, 301]:
  the trikal gladiator still holds his Wooden Trikal, the third henchman his Bone Great Axe (`npcgear.py`).
- `setcount.py 4`, to the fire room, rests, Kurzak's call, `toarena.sh`, Y: in the arena **only two
  henchmen** (things 254, 255 at the arena's (11, 32)). The save holds each creature's object too (its
  record's +6, negated: SAVE chunk 5 had -2611 at creature 26's +6), and the script's move to another
  region looks for that one.

## The fix, second version (thing and creature)
- `loadsave.sh pens-scar-clone-old`: creatures 26, 28, 29 all "Scar's henchman object 229"; the
  gladiators 16, 17, 19 object 181.
- `setcount.py 4`, `route.py 1592 584`, `walkto.py 1600 600`, `route.py 1832 856` (twice: a slave's
  talk box stopped the first). The door with the eye at (198,112), in at (240,160); the ring at
  (275,136) (camera 1656,720): Kurzak called after the first rest. `toarena.sh`, Y.
- In the arena: things of 229 **[254, 255, 257]**, all at (11, 32), creatures 7, 8, 9 object 229.
- `walkto.py 488 264` (stopped at 216), `scroll.py 0 -100` twice, the gap at (176,104), `viewto.py 504
  360`, clicks at (144,145): Scar's talk; 5 "No more talk".
- **Scar's bout: Scar and three henchmen** (`npcgear.py`: each Leather Arm and Chest Armor, Bone Great
  Axe; Scar's helm, legs, chest, arms and Obsidian Cahulaks). Picture: [files/2026-12-08-scar-bout-three-henchmen.png](files/2026-12-08-scar-bout-three-henchmen.png)
  (the three at the left).
- `fightout.sh 120`: "This makes Cilla king of the pens!", Scar killed, **Scar's henchman killed three times**.

## Water
Nothing new: the pens and the arena only.
