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

## On Dark Sun Recompiled, the wide view at 1920x1080

The program built from this branch. The foes were put on Tyr's street with a script (below); the party's hit points were raised to 300 in the first fight.

| Case | Seen |
|---|---|
| Wake, an Air Drake (415) | "Move : 30" in the box, 300 points; it reaches the party in round 1 and fights on for 10 rounds |
| Wake, an earth elemental (424) 10 squares north and a zombie (479) 11 south | Movement 6, 60 points each. Round 1 they walk and stop short, in round 2 they arrive and strike |
| Wake, a dwarf in all of Promere's Armor | "Move : 1", 10 points. A step to any side, diagonals too, leaves 0. After it he still makes both of his attacks on a foe beside him |
| The same dwarf, a second step | The game's END menu opens, as it does for anybody with no movement left |
| `fountain-user`, the party made dwarf, half-giant, thri-kreen and halfling | "Move : 6", 17 (a Stalker's 2 more), 18 and 6; Arena Guards 12, the half-giant Guard 15 |
| The wide inventory, both games | It shows no movement, before this change or after: the fight's box is the only place |
| `dsun.log` | No "no function" line in either game |

Not played: Wake's water and fire elementals and the verini, whose numbers are checked in the Loader's copy of OBJEX.GFF.

**Learned**

- A ranger without a species enemy, which a race changed in memory brings about, gets the picking window first: choose one and EXIT before the fountain's speech.
- A new game of Wake by `ravstart.sh` is in the ambush at once, so a dice log attached to it sees no moment outside a fight.
- An old `ravdice.py` stays on after the next `ravstart.sh`: kill it by pid first, or two write at once.

- **Foes on Wake's street**: `startat.py --rav 0x32 COL ROW --run` with `2591HHHH8f018fXX8fYY8f068f00` for each (HHHH the object's number in hex, XX and YY the
  square in hex), all in one call. Then their side (+15h) 7, `ravfight.py begin` for the crossed swords, and a click on one of them by hand in the wide view.
- On Recompiled the `rav` tools need its pid in `rav.pid` too.

No water, jugs or waterskins but the pens' fountain.
