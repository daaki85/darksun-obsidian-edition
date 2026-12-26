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

## Items renamed with Edit stock (#1574, #1575)

Branch `claude/edited-items-in-wake`, helpers unchanged. A scratch map gave five stock items new names; Lex had them all, and the party was taken
across. The same in both games:

- **Lemon ("Isle Lemon")**: the box has its icon again. With Lex's PSP set to 5, a click on it gave 21 in DOSBox and 25 (the most Lex has) in
  Recompiled, and the Lemon was gone.
- **Light of Dawn ("Isle Dawn")**: at 23:00 the blue-white light is around Lex.
- **Messenger's Scroll ("Isle Scroll")**: USE opens the letter to Count Kalkin.
- **Arrows ("Isle Arrows")**: the box says 24, not one.
- **Lime ("Isle Lime")**: keeps its place and icon. Not eaten in this play.

For the next play:

- **`killfoes.py` is for Shattered Lands only.** Run on Wake it writes in the wrong places, and the game has to be started again.
- **In Recompiled the opening talk starts by itself** soon after the map appears, so the inventory can't be opened first. Win the fight: party hit
  points up, the foes' down to 1, then `ravfight.py tabfight`.
- **After that fight a level-up can ask for a spell.** EXIT there asks "You haven't chosen"; its first line leaves. Until then `i` does nothing.
- **In Recompiled a click at the panel's bottom left doesn't close an item's box.** A right-click on the next item with no box open does show it.
- Water: no new area.
