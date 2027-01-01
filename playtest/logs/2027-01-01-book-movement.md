# Movement by the books (2027-01-01)

Branch `claude/book-movement-rates`, DOSBox 320x240 (Shattered Lands) and 640x480 (Wake of the Ravager). Races were changed in memory to have all four on
one party; nothing was saved.

| Case | Seen |
|---|---|
| `pens-after-arena` loaded | The dice log: "Gerakis now has a half-giant's movement of 15 squares a round. It was 12.", K'ratchek 18 |
| `fountain-user`, the party made dwarf, half-giant, thri-kreen and halfling | Points at the turn's start: 60, 170 (a Stalker's 2 more), 180, 60. The name box says "Move : 6" for Seneca |
| The same fight's foes | The half-giant Guard 150, Arena Guards and the Templar 120 |
| `ravager-aurumvorax` loaded | Thy'rokh 15 to 18, Gerakis 12 to 15 |
| The Draxans' ambush, a new game of Wake | Halfling 60, half-giant 150, Draxans 120. The mend skipped fights at first, and this game opens with one: it no longer does |
| Promere's Armor, all three pieces, on a dwarf there | Movement 1 once an item was picked up in the inventory, 10 points on the turn (255 without `item_moves`) |

Not played: the Wake creatures with new numbers (elementals, zombies, Air Drakes, verini), which are checked in the Loader's copy of OBJEX.GFF; Dark Sun
Recompiled, whose build needs the new patch lifted.

**Learned**

- A ranger without a species enemy, which a race changed in memory brings about, gets the picking window first: choose one and EXIT before the fountain's speech.
- A new game of Wake by `ravstart.sh` is in the ambush at once, so a dice log attached to it sees no moment outside a fight.
- An old `ravdice.py` stays on after the next `ravstart.sh`: kill it by pid first, or two write at once.

No water, jugs or waterskins but the pens' fountain.
