# A full pack puts everything back (2026-12-28)

Shattered Lands, Dark Sun Recompiled, wide view, the released 3.0.2 and then this mend in it. Party of four at the
healer's bones in the Fear Maze (square 4,35), Khamarr at the front with 11 of 12 cells filled.

- **Before**: "The fruit inside has dried, but it's still good.", then "You can't carry any more! You put everything
  back." Khamarr had a Grapes all the same (cell 22, object 31018), its word at +2 now 69 where the game's own has 70:
  another spell. The bones stayed unused, so each freed cell would bring one more.
- **Cause**: the put-back took "1" with the game's TAKE, which reads the word at +2 as a count. A fruit keeps its spell
  there, as a scroll does.
- **After**: the same save and the same Use: the two messages, and 11 cells filled, no Grapes. With a cell freed and the
  bones used again: both fruits, 31018 with 70 and 31019 with 95.

Only this search in the shipped maps gives two or more things of which one has more than 1 there. No map of Wake of the
Ravager ships with a layout, so nothing there gives through this code.
