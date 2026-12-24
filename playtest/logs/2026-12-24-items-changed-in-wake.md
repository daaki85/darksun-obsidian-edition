# 24 December 2026 · Items that became something else in Wake

**Under test**: the branch `claude/items-changed-in-wake`. Every item of Shattered Lands (1,053 objects, the mod's and the areas'
with them) was first put through the Loader's transfer by a script and compared by name, place on the body, material, power and plus.
Then a party with eight of the changed ones (a save edited for it) was taken across twice, with the code before and after.

## In DOSBox

- **Before**: the ring on Lex's finger has the box "Rod", the wand in the pack is an "Obsidian Chatchka", the Lime a "Fruit", the Rope a
  "Grappling hook", A'poss's Heart a "Gem".
- **After**: "Light of Dawn", "Dagolar's Wand", "Lime", "Rope", "A'poss's Heart", each with its own picture, and the spell's icon in the box
  (Dispel Magic on the Lime, Control Body on the wand, Produce Fire on the chatkcha).
- The heart goes in the neck's slot. The Lime is eaten at a click on its icon and gone; in a fight that takes the turn.
- Dagolar's Wand on a Draxan: "Lex gives Controlled to Draxan". The Chatkcha +1 thrown from seven squares: the hit, then Produce Fire
  on all around it.

## In Dark Sun Recompiled

Its main branch (fef5c14) built with this branch's mod, the same roster, a new game:

- The seven boxes as in DOSBox, and the wide one in the fight: "LIGHT OF DAWN", 30,000 ceramic pieces, Dismissal's icon.
- A'poss's Heart worn at the neck. The Chatkcha +1 thrown at a Draxan: 4 points, then Produce Fire on all around.
- The ring's icon puts Dismissal on the pointer, and a click on a member's portrait takes it off again. Nobody here is from another plane, so
  what it does was not seen. In a fight, leaving the inventory with it on the pointer only drops it.

## For the next play

- **The spell icon in an item's box**: game coordinates are window pixels halved across, but divided by 2.4 down. A click beside the icon only
  closes the box. Its place moves with the item: (160,79) for the ring's slot, (288,50) and (289,63) for the pack's third and fourth rows.
- **A left click at (110,170)**, on the figure's parchment, closes a box; a right-click on the next item with a box open only closes it.
- **The new game's opening fight** (tell Fayina "I'm not going anywhere with you!") is there in under a minute: four Draxans, good for trying
  an item's power. Raise the party's hit points first.
- **A thrower beside a foe fights bare-handed.** Walk off, then right-click for the sword pointer and click the foe.
- Water: no new area.

## The Drake Shield, afterwards

Branch `claude/drake-shield-in-wake`. The same save with a Drake Shield in Lex's left hand, taken across with the code before and after.

- **DOSBox, before**: "Leather Drake Shield+1, AC BONUS:2", Lex's AC 2. **After**: "AC BONUS:3", Lex's AC 1.
- **Recompiled, after**: the same box and AC 1. Without the dice log attached the box has no name ("Leather +1"), as before for the mod's names.
- `ravload_recomp.sh` takes the roster of the save folder it is given: use the crossed game folder's CHARSAVE.GFF, not its `.42H` backup (that is
  the roster from before the crossing).
