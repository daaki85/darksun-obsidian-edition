# The Jann's oasis on the world map (2026-12-27)

Branch `claude/jann-camp-place`. ElWardoLoco compared the two maps, ours and their own, and pointed to the clue book.

**What the sources say**

| Source | Words |
|---|---|
| Magnolia, GPL 40 (1787, 1833) | "I come from an oasis east of Tyr." "Take a caravan out of Tyr." |
| Magnolia, GPL 41 (478) | "Go to the edge of the Silt Sea, my tribe is there near an oasis." |
| Wake's clue book, p. 67 | the jann "are far closer to Ur Draxa than Tyr" |
| The map of Valley of Dust and Fire (1992, 10 miles a hex) | Ur Draxa about 540 miles east of Tyr, measured from Ket |

**The place.** It stood about 50 miles from Tyr. It is now on the easternmost point of the mainland shore on that side, about 250 miles
from Tyr and 295 from Ur Draxa. No shore on the way east is nearer the city, so the clue book's "far closer" can't be
met on the books' maps by a place a caravan reaches. ElWardoLoco's map has it at 224 miles.

**Seen**

- `draw.py` run before the change gives the committed pictures exactly; after it only Wake's sheets change.
- Every name is still drawn and touches nothing, wide and 4:3 (`test_worldmap.py`).
- In DOSBox: `ravager-roost`, `startat.py --rav 0x3B 43 82`, then the map by `pagedice.py`: the oasis on the shore, the
  marker over it, the bar "Jann Oasis". Not played on Recompiled this time: the wide page was drawn from its own code.
- `docs/world-map-ravager.png` is drawn from the page's code, which gave the old picture exactly.

**Left as it is.** The caravan takes two days (DSCLOG2's `roads`). At the books' 30 miles a day for a mekillot caravan, 250
miles would take eight.

No water seen: nobody walked in the oasis.
