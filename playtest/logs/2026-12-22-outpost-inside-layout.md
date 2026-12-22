# 2026-12-22: the new rooms inside the outpost

Under test: the staged inside of the outpost (area 24) in area 11's own house walls and floors, branch
`claude/outpost-inside-relief`. DOSBox, every staged map copied into `areas/sl/` for the test and taken out after.
Save `selling-junk-celgor`.

- **Rooms, by day**: `startat.py` to the hall (63,60), the barracks (35,53), the study (58,47), the family's passage
  (87,51) and the warehouse (97,60), where the pens' guard stops the party to talk.
- **The pens**: with `gameflags.py n164=4120` (the word known, the lock left open, the guard paid) down the steps to (96,65).
  Use on the door says the word and opens it. The young who talks stands at (95,71). "Go. You're free." sends all twelve off.
- **The warehouse fight**: on the way back up, the strip (92,61,9,1) called the house's guards at the first step. It used to
  be six squares wide and the party could pass it at (98,62). Fought out with `fightout.sh`.
  The captain and his four guards came round the wall by the pens' stair, and all fell.
- **On foot, by day**: from the warehouse up the aisle beside the hold and through the covered link.
- **On foot, at 23:00** (`clockset.py 140400`): the hall, the study, the family's passage, the link, the warehouse
  and down the steps, by arrow keys. One click also took the party along the passage, which is two squares wide.
  `route.py` can't plan a way in there, because it wants two free squares south of each click. The pens' guard is
  away at night. Braziers and wall torches light the rooms.
- **Jumps leave traps**: `startat.py` left its boxes on 24 from the day's jumps, and a later walk through (87,50) sent the
  party to the next spot. Load the save again before a walk.
- `click.py` takes game pixels (320 by 200). Read off a 320 by 240 picture, a y needs 200/240 of itself. A click at the
  very edge scrolls the view off the map.
- Water: the hold's trough (77,66), behind the locked bars.
- Not played: the audience, the matriarch's and the daughter's talks (their text and squares are unchanged) and the
  hold's lock. Not run in DOSBox-X or the recompiled program.
