# Draj's three side stories mended, and Alagorn on their items

Under test: branch `claude/alagorn-draj-items` (issues 1779 to 1792 and Alagorn's new stories). Shattered Lands on Dark Sun Recompiled at
1920x1080, save `war-won-A` (project files). Story flags set by hand to reach each beat, the three items given in memory, nothing saved after it.

| What | What was seen |
|---|---|
| Alagorn, with the three items in the pack | The Wyrm Silk Robe under clothes and Ular's Collar under necklaces, each with its story; Chimali's ring as a Ring of Protection |
| Citlali warned after Ydris's money | "Here's 900 ceramic.": 986 to 1,886 ceramic, then 5,000 experience. The Journal went from "House Tsalaxa paid you to keep quiet" to its ending |
| Ydris told of his brother, the tunnel earned with the tally and bricked up over the bodies | 3,000 ceramic, the tunnel open again, no second 5,000 experience |
| Ular after the party let the jaguar out | She can be asked about the next hunt, her cage and the collar. With full packs she keeps it for later |
| Chimali taught, everything asked of Ohtli | "One of your people told the templars." and the question about the templar are there |
| Cocoton with his healing used | "Is her spell getting better?" |
| The net in the clearing, held and pulled | Escape and a right-click do nothing at "Here it comes!", so nobody can leave between the throw and the pull (issue 1790), nor before "Thank you, Ular." (issue 1789): both left as they were |

Not played: the collar taken in the pens (the packs were full), the Journal after the Alliance has gone (tests/test_quests.py walks each stage).

**Learned.** `startat.py` run while a talk is open puts its triggers round a party that can't step, and in one game no jump worked after that: end the
talk first. For Alagorn use `startat.py 7 55 30 --clear`, or the badlands' foes attack, then `teleport.py` onto the place `whereis.py Sage` gives.

**Water.** None looked for.
