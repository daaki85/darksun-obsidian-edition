# 2026-12-23: Prismatic Spray with its seven rays (Wake of the Ravager)

Under test: branch `claude/prismatic-spray`. Up to three games beside each other, each with a work folder, a display and a copy of the
mod's folder and the kit of its own. All edits in memory, nothing saved.

## Ar'Anda casts it

Tyr's street, the Draxans' fight. Ar'Anda (preserver 18 and the spell known, in memory) cast it on her turns; the Draxans' hit
points were put back to 400 and the party's to 250 before each cast. The ray's d8 was forced in the helper's memory for most casts,
so that each ray was seen, and left to the game for the first four.

| Ray | Seen |
|---|---|
| Red, yellow | 20 and 80 points on Draxans held by Paralyzed (no save, as the game has it for them) |
| Green | three saves, 20 points each |
| Blue | saved three times; failed: `turned to stone`, and the Draxan has no turn from then on |
| Indigo | saved (d20 14, 16 and 17 against 12) |
| Violet | failed twice: a Draxan of 400 hit points gone and its XP given, and Terrannus, standing in the cone, gone too |
| An 8 | two rays, a red and a green |
| Blindness | Terrannus (7 hit dice) blinded 4, 5 and 8 rounds, with no save; the Draxans, of more hit dice, never |

- **The cone strikes friends too**, as the game's areas do: Terrannus beside a Draxan got a ray of his own each time.
- **The USE screen** shows the new description whole, and the panel in Short says `A blue ray strikes Draxan#26`.

Two faults the play found, mended before the rest:

1. **The green ray did 40 points to a Draxan and never killed**: the game's loop hands the damage's kinds on from a copy of the record on its
   stack, so "death" in the record itself was not seen. The row goes into the copy too now.
2. **A Draxan turned to stone went on fighting.** The game gives Petrified and takes it off after a fight, but no code asks for it:
   only Paralyzed is tested. Three of those tests take Petrified as well now.
