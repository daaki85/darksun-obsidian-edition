# Arslan leaves the party behind (Wake of the Ravager, 2026-12-29)

- Obsidian Edition 3.0.2 (05ab9afcb) on Recompiled 0.3.2 (91f9b52), in the wide view, with a new party played from the start. No test edits: memory was only read,
  to time the walk. Every try starts from one save, made in Reyhan's inn with Arslan ready to go.
- **Why**: GPL 147 takes him from 75,75 or 83,77 by 55,77 to 19,94. There he looks whether the leader is within 10 squares, and else waits until long number 3 plus
  300 seconds. Other scripts write that number (GPL 17, 21, 123, 124, 126, 162, 185, 299), and nothing cleared it as he set off: it held 124589 with the clock at 154168. And at
  every stop a check before all that (at 109h) sent him home if the party was more than 15 squares off.

| What was done | Before | After |
| --- | --- | --- |
| Talk to him, "Yes, let's go", follow him, animations off | Home again within two seconds, no word | Waits at the bath house, comes over, tells of the stairs (2 of 2) |
| The same, animations on | About ten tries: home from the first stop, or from the bath house as the party came near | The same as with them off (1 of 1) |
| Nobody follows him | Home at once | Stands at 75,75 for five minutes of the game's clock, then goes home; he can be asked again |

Played on from there: the basin's button opens the cabinet, the stairs lead down, and Matthias, Aleka, Nnamdi, Silvain and Tasarla's password go as they should.
