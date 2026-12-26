# Chests left on the ground, both games

Under test: branch `claude/chests-keep-contents` (gamepatch and ravager "chest_kept"). An old report had chests in the slave
pens losing what was put in them.

## The cause

An area's things are made as the party comes near them. There is room for 272 (thing numbers 48 to 319). When the room is
gone, a loop (SL 242ACh-243A2h, Wake 27D09h-27E1Ah) drops every thing out of sight that matters no more than the one
wanted (the map entry's flags, bits 0 to 2). A dropped thing is made again from its object, so a chest came back with its
**first** contents. Both games as SSI made them do it. A container that holds something is passed over now.

Leaving the area and coming back, a save and a load, and the slavers' capture lose nothing.

## Played

- **Shattered Lands, DOSBox, the pens (29h), before the fix**: six items put in the chest at square 106,22 and jumps between eight
  far places: 137 things made, 272, then 82. Back at the chest, the six were gone and its first four were there again.
- **The same with the fix**: the room filled several times. The hardest round, at 6,22, took 267 things to 95. The chest kept its
  six items.
- **Dark Sun Recompiled, 1920 x 1080**: the same walk. 272 things fell to 127 at square 87,30. The chest still held six bows,
  seen in its own window.
- **What the kept chests cost**: counted for every area. The most crowded of Shattered Lands' is 27h (163 things never dropped and
  39 containers, 202 of 272). Walked with the fix: 268 fell to 143, nothing in view was left unmade, five full chests kept.
  Its last four places were not reached.
- **Wake of the Ravager, DOSBox, the Templars' offices (32h)**, save `ravager-offices-chest`, the coins in the chest at 72,93
  marked by a memory edit. Places in order: 8,92; 20,85; 8,78; 104,12; 18,55. Before the fix (`RAV_SKIP=chest_kept`) the last
  took 270 things to 226 and the chest was dropped; back at 70,95 none of its things were there. With the fix 270 fell to 227 and
  the chest kept them all.
- **Not played**: Wake on Recompiled (the same patched bytes), and Wake's two areas with more things than room (33h, 45h).

## Left as it is

- A chest the player has **emptied** can still be dropped and come back with its first contents, as in the original.
- A single stack dropped on the floor is still dropped with its number.
- One character who changes areas keeps at most 77 things (the list at 20ECDh, Wake 249CBh). That takes about nine full chests on
  one character: 94 things were carried over an edge in play and 19 were lost.

## Learned

- To fill an area's room, jump (`startat.py REGION X Y`) between far places and count the things whose word at +1 isn't -1.
  A thing of weight 4 or 5 goes only when one of that weight is wanted while the room is full, so keep a place with one for last.
- On Recompiled, a pointer left at the window's edge scrolls the wide view away from the party. Park it in the middle.
- Two chests on one square: the look pointer takes the top one. Lift it into a pack to reach the other.
- `ravload.sh` ends no DOSBox started before it. End the one in `rav.pid` first.
- Water: none, no new area visited.
