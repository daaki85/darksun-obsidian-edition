# The Draxans' assault never ends (Wake of the Ravager, 2026-12-27)

- Recompiled 8d96f6d with the mod at 62587a85, in the wide view. Test copies of saves only, the last Draxan's hit points lowered by a tool.
- **Why**: the assault's scripts (GPL 162 at 29Dh) run on the game's "fight over" event, and the program raises it only in the routine that ends a
  fight (5E72Ah to 5E743h). A shot that kills from outside a fight starts none, so the event never comes. Read in the original DSUN.EXE, which has
  the same routine; not played in the original.

| What was done | Before | After |
| --- | --- | --- |
| A sling stone kills the last Draxan (1 HP) of the Lord Warrior's fight, no fight on | No reward, assault open | 25,000 XP each, once (2 of 2) |
| An arrow kills the last Draxan by the stairs, the playtester's party | No meeting (the playtester's find) | "we are holding a meeting" (1 of 1) |
| My stuck save, the leader onto the stairs | "Do you leave them to their fate?" (the stairs' script run by the tool) | The reward |
| The playtester's stuck save, the leader onto the stairs | Not tried | The meeting, assault closed |
| Finger of Death from outside a fight | Ends: the spell starts a fight | The same, paid once |
| Killed in a fight | Ends | The same |

- **From the script alone, not played**: the fights at the stairs' start (stage 1), beside Romila (4) and on the way back south (5).
- **Not looked at**: other scripts wait for the same event (GPL 30, 35, 45, 49, 56, 58, 74, 91, 187, 188, 232, 234, 246, 272, 324; MAS 50, 67,
  68). A last foe killed by one shot from outside a fight may hold those up too.

## The other kind of assault (2026-12-27, a review's find)

- **Two kinds** (GPL 183): once the party has left by the stairs (N85's bit 4000h), the assault's first Draxans are 208, 211 and 213, not 201 and 205.
  The first mend asked only about 201 and 205, so with the others alive it took the first fight as over. Stage 1 now asks about all five.
- Mod e54861215 with and without this mend, Recompiled's wide view. The assault was the game's own, begun with N85 set by a tool. To reach the
  stairs with no fight on, the Draxans were made neutral; for the shots, one or two were put on the map with 1 HP.

| What was done | 208, 211, 213 before | 208, 211, 213 after | 201, 205 after |
| --- | --- | --- | --- |
| The leader onto the stairs, the first Draxans alive | "shouts from the northwest", the next group comes | The stairs' question only | The stairs' question only |
| A stuck save: stage 1, nobody left, the leader onto the stairs | Not played | "shouts from the northwest" | "shouts from the southeast" |
| A sling stone kills the last Draxan, no fight on | Not played | "shouts from the northwest" | "shouts from the southeast" |
| The same, a 213 alive out of sight | Not played | Nothing, the assault waits | Not played |

- **The other mends of this sort, from their scripts**: Rhone's (GPL 232 at C0Eh), the Lord Warrior's (123 at E4h) and the keep's (5 at 1F8h) call
  scripts that look for themselves whether the foes are gone. 162 at 29Dh doesn't at stage 1, so whoever calls it has to.

Learned:

- When a death's script runs, the dying one still counts in the distance test (80h). To look after it, set a sight watch (1Bh) on the leader (local
  big number 37): it runs on the next pass, and only once the walk arrow is back.
- A box is set off by the leader's own step only, and by a step in from outside. The arrow keys walk the leader a square a press, which finds a
  narrow box (the stairs, 69,47 and 69,48) where clicks go past it.
- With a talk or a question open, `startat.py` says the leader did not step. Close it first.
- On the stairs' column (69) the leader steps in from 70,48 with the arrow key Left; from 70,47 the way is blocked.
