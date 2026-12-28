# Shattered Lands' second half on 3.0.2

Played 2026-12-28 in Recompiled at 1920x1080, mod 2c01a1c06, Recompiled a869caf. Foes were set to 1 hit point in most
fights, so this says nothing of difficulty. The ruins, the Wyrm Belly and the School were reached with `startat.py`.

## Played

- The last battle, the victory film, the credits, Teaquetzl afterwards.
- Undermountain (2Bh to the cliff): the peace between spiders and folk, the portcullis opened without a fight.
- Dagolar's castle, lower (1Dh) and upper (1Ch): the Black Maze, the pens, Chaero's trap, the Wyvern Master, the druid, Tara
  and both uses of the Wind Potion.
- The Ssurran ruins (0Fh), the Wyrm Belly's talks (0Eh), Balkazar in the School (0Dh) refused, mocked and killed.

## Found

- **Joining Balkazar stops the game** in Recompiled when he says "Vrock, you are dismissed!" in the temple (2Ch). The original
  and the mod in DOSBox go on (no Loader was following that DOSBox game). The figures that move while they stand
  (`stepper.asm`) read a figure whose pictures aren't loaded.
- **BAD GPL EXIT at every step in the fungus grove**: a trigger tied to a thing follows that thing, and this one was tied to
  thing 0, the leader. Tied to the fungus now (`scriptfixes.py`).
- Four gifts said nothing with every pack full (`gifts.py`).
- T takes nothing from the Black Maze's ceramic pot (1Dh, 26,49): the boots hang on the pot's NEXT (+4), and `loot._contents`
  reads only the list of contents (+8). Not mended.

## Learned

- A look at a person reads out the look page first and waits for 1, Continue. The talk comes only after that.
- In Recompiled the picture keeps its own place: press H before a click near its edge, or the walk stops short.
- A slab door opens and closes by the eye on the slab itself, from a square beside it, not from right under it.
- The Rogue Shaman (ruins) walks up by himself. After "I'm here to destroy the old spirits." he takes about four seconds
  to (32,36), and the party must be close behind when he gets there, or he attacks. Wait inside the arch, at (24,47), and
  click (28,42) at once.
- Balkazar speaks at (82,85), the door of his room. His mirror is at (93,86): the attack pointer on it, three blows that land.
- `startat.py 0x0D 50 50` puts the party on the edge of the abyss, where nobody can step: use (79,82).
- To compare with the original, copy the save into a stock folder and start that in DOSBox on another display. A save
  from the mod loads there.

## Water

- Undermountain: bowls at the Outcast's home and by the rebels' fire, about (33,78).
- Dagolar's castle, upper: no water noticed; a ring for resting in the druid's room, about (7,10).
- The Ssurran ruins, the Wyrm Belly and the School: none noticed.
