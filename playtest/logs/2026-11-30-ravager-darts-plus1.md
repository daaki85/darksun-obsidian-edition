# 2026-11-30: the sequel's Darts +1 picture in the game

**Under test**: Wake of the Ravager's Darts +1 (object 732: no picture in the game's data) with the picture of
branch `claude/sequel-darts-own-picture`: the sequel's own darts, their points and their flights in the green
(`ravicons.OWN`), where it had the Loader's stand-in drawing (17 by 16). Its picture had not been seen in a game
before (the 2.20.0 notes say so).

**Build**: the branch's working tree on `origin/obsidian-edition` 1dd60bb9; no helper change (the committed
DSCLOG2.EXE). The sequel started with `sh ravload.sh ravager-after-ambush` (the Loader's copies, Shattered Lands
found). Checked before the look: `ravcopied.py` (the game had opened `OBJEX2.GFF`) and the copy's picture 3992
decoded (15 by 11, 16 pixels in the green run, none in another; object 732's icon 3992). No dice log, no watchdog
(four short steps, each its own command). No save made; DOSBox stopped by its pid.

**Steps and what was seen**

1. `ravitems.py 0`: Ar'Anda (member 0) holds items 0 to 3 (the chest piece, the dagger in slot 10, the Longsword
   +1 in slot 3, the sling in slot 2, the bow's place). Test edit: `ravsetitem.py 3 732`, the sling made the
   Darts +1 (type 38, plus 1, slot kept).
2. `I`, then her portrait (game 25,25): the bow's place (game 65,51) shows **the new picture**, two darts with
   green points and green flights; the weapon lines read "+1 Darts 0.5x1D2+1".
3. A burst of 51 grabs in 3 seconds (`ravburst.sh darts 3 110 100 44 44`): 76 window pixels of the slot change
   from grab to grab (16 game pixels, each 2 by 2.4 window pixels), every one through the green run's colours
   alone: the points and the flights shimmer green, nothing else moves.
4. A right click on it: the item box shows the same picture, "20000$" (ten of them), "10 Wooden +1 Darts",
   "1D2+1" and INFO; the bar reads WOODEN DARTS. A second right click shuts it.
5. View Character (the inventory bar's first icon, 170,187): her three weapon boxes show the darts, the long
   sword and the dagger.
6. For comparison, `ravsetitem.py 1 703`: the dagger made the sequel's **plain** Darts (object 703, which has no
   picture either, and no fix). Back on the inventory its slot is an empty cell, while the weapon lines read
   "Darts 0.5x1D2". In the game's data one thing holds them: the body 2204 (a quarterstaff, a scroll, sandals,
   robes, 24 darts and a ring), which is in the Limbo region's entity table alone (`RGN0FF.GFF`), and the one
   script that names it, GPL 137 at 3629, sends it to region 255 (Limbo) with its sandals and scroll. So no play
   should meet them; were one to, the slot would look empty.

![The Darts +1 in the inventory, its item box, and the slot enlarged](img/2026-11-30-ravager-darts-plus1.png)

**Not played**: Shattered Lands' Darts +1 (the same drawing, two pixels more in the green): its picture is
checked in the Loader's built copy and by the tests (`tests/test_ravicons.py`, `tests/test_sequelicons.py`). Nor
the darts on the ground or thrown.
