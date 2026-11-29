# 2026-11-29: the sequel's Net +1 in a fight

**Under test**: what Wake of the Ravager's Net +1 (object 735: type 71, power 89h Hold Person, plus 1;
Helmine carries two, in the Clouds) does in a fight, and the Loader's new pictures for the four
pictureless magic items (branch `claude/net-mentions`).

**Setup**: `ravager-after-ambush`, the dice log (`ravdice.py`). A memory edit for the test, never saved:
Gerakis's long sword (his item 13) made a Net +1 in slot 2, the bow's place
([givenet.py](files/2026-11-29-givenet.py) `13 2`). Then `ravgo.py` to the thieves before the Harbinger's
Roost (east along the alley: at y 1236 the party stuck at x 1360, so Down 3 and on at y ~1284 to x 1809),
answer 2, Space.

**Seen**:
1. View Character shows the net in the first hand box with the new picture; the inventory's weapon
   lines read "+1 Net 0.5x0D0+1". The weapon hand refuses the net ("ILLEGAL PLACEMENT"): it lives in the
   bow's place only.
2. With a long sword in the hand too, Gerakis's attack on a foe beside him was the sword. With the sword
   in the pack, the right-click cycle is sword, eye, arrow (no bow pointer); the sword on a foe in reach
   but not beside him shows the chance ("12+ (45%), behind 6+") and throws the net. On a foe right beside
   him the sword is barred: the net is not thrown at an adjacent foe (as a bow isn't).
3. Throws: `Gerakis attacks Thief with Wooden Net +1 (0d0+1)`: a miss, then a hit for 4 (the +1 and Wild
   Fighting's +3), followed by `Thief's saving throw vs Hold Person from Gerakis (spell): d20 = 20 ->
   saved`. So **a hit casts Hold Person** on the target, as the arrows' powers do, with its saving throw.
4. After both throws the net was still in Gerakis's bow place (`ravitems.py 3`): not used up.

![The net's chance to hit](img/2026-11-29-ravager-net-throw.png)

**Ended** by killing DOSBox and the dice log by pid, unsaved.
