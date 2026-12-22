# Helper memory pass: both helpers' moved code in play (2026-11-29)

Under test: branch `claude/helper-memory-pass-2` (reports/memory-pass-2026-11-29.md). DSCLOG2: `SPEC_OF_SHEET`,
`FIG_OF`, `GHOST_DRAW` moved into its header's room (+360 to +1813), `LOOK_FULL` to the tail's start. DSCLOG:
`LOOK_FULL` to the tail (the Loader writes it at the header's +1834 segment; `PROBE_UNLOOK` sets `SHOW_TAIL`),
`SHADOW_OF` and `WAR_HIT` into the header room it left. Builds: DSCLOG2 cf4809e1 (old 8abfc0a6), DSCLOG built
from the branch (buildcheck.py OK, every vector at its handler).

## Wake of the Ravager: the Draxans' ambush, the Loader's way (three runs)

Each run: `RAV_LOADER=1 ravstart.sh`, the opening talk (3, Return x4), the party up the street, `ravdice.py` with
`RAV_STEALTH_ROLL=1 RAV_NO_SAVES=1`, `ravfight.py fight 320`.

| Run | Build | Dice log lines | See-through draws (`ghost_draws`) | Specialized hits (`spec_hits`) | Shadows |
|---|---|---|---|---|---|
| 1 | new | 86: stalled on a Draxan's turn (turn 27) inside the house, "NO PATH FROM HERE" | 20 (Ar'Anda hidden: d100 = 1) | 0 (no party blow landed) | drawn |
| 2 | old | 419, three foes left at the end | (old build: not read) | - | drawn |
| 3 | new | 365, the fight on to the end of the 320 s | 17 | 1 (`spec_damages` 1) | drawn |

Run 1's stall is the game's pathing, not the helper: the timer kept running, run 3 on the same build went on,
and the old build had 13 "NO PATH FROM HERE" lines of its own. `ravfight.py tabfight` didn't free it either.
Terrannus's hit in run 3: "THAC0 16, +3 STR, +1 weapon, +2 Crusader (a warrior's THAC0) = 10".

## Shattered Lands: fountain-user, the Look box's whole description from the tail

`loadsave.sh fountain-user`, the speech clicked away (fight), a few Tab + Return turns, END TURN from Seneca's menu.
The look pointer on the Guard at the view's left edge (game 14,118): the box's short lines (LEVEL 3, HP 50/50 AC 10,
THAC0 17 AL CG). A plain Guard has no second sentence, so no window as the box closes (as before: the window only
when there is more than the box's line). **Test edits** (never saved, DOSBox killed after): `foeset.py 30 mr=30`
(still one sentence: magic resistance goes in the first line) then `foeset.py 30 race=9` (undead: two more
sentences). Closing the box (its fourth button, game 100,152) then showed the whole description in the dialogue
window, PRESS CONTINUE: "Guard: HP 50/50, AC 10, THAC0 17, 3/2 attacks a round, magic resistance 30 pct, chaotic
good. Immune to poison, draining. Undead: mind-affecting spells, charms and holds don't work on it." The figures'
shadows were drawn all through (SHADOW_OF). No kit warrior in that party, so WAR_HIT ran only as the plain case
(the emulator tests cover its kits).

`helpervars.py --sl look_on stats_off look_full_off show_tail` on the loaded game: 1, 918, 1170 (the tail's), 0.

Water: no new area.
