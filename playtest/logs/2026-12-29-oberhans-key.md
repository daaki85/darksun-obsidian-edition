# Oberhan's key on his east door, both games

DOSBox 0.74-3, 320x240, the branch claude/oberhans-key, its helpers assembled for the play. Nothing saved.

**Wake of the Ravager**, `ravager-aurumvorax`: the key picked up with the eye, the party walked to the door (a click at map 1712,134), then a click on the
door at map 1723,104. The door's box there is 1717,65 to 1729,117 and the thri-kreen's 1690,91 to 1750,136, drawn in front. The eye finds the door at
that spot (THE DOOR WON'T OPEN).

| Build | The key |
|---|---|
| before | goes into the thri-kreen's pack, the door stays shut |
| the mend | opens the door |

A click on Ar'Anda's figure still gives her the key, and one on bare floor puts it down.

**Shattered Lands**, `pens-after-arena`, the party put by `teleport.py` at the door at map 1535,447, a piece of armour on the pointer, a click at 1535,430 on
the door, inside the thri-kreen's box: before (the Loader's list emptied by hand) the thri-kreen gets it, with the mend it stays on the pointer, since that
door takes nothing. The empty water pot on the basin (map 1910,1441) with the leader before it asks WOULD YOU LIKE TO FILL UP THE WATER JUG either way: `covered.py`
has small things already.

Learned:

- **An early build missed**: it put the pointer's mode at 1 while the finder ran, the Loader read that 1 and wrote the other list. Now 103h.
- **A plain chest isn't in the list**: a held thing put on one in Shattered Lands takes its place and lifts the chest onto the pointer.
- After a step with an item on the pointer the mode is back at 1 with the item still held; right-clicks on bare floor go round to it (mode 3).

**Dark Sun Recompiled** (the branch claude/release-3-0-4 at a27649fac, both helpers lifted anew, `ravager-aurumvorax`): the key picked up with the eye,
the party put at the door (square 107,8), three right-clicks to have the key back on the pointer, and a click on the door at map 1723,104 opens it.
A click on the figures then gives the key to a member. Shattered Lands' side was not played there.
