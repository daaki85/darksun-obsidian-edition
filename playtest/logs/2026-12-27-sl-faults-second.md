# Shattered Lands' playtest faults, second batch (2026-12-27)

DOSBox, the Loader's patched game. Memory edits where named; nothing saved after one.

- **The computer's turn that never ends** (the endings playtest's save by the bottle in Korbnor). HookBoldt's darts had slot 2
  (missile) but lay in the backpack's list (+0Ch). Computer Control on, Weakened, Move made 0 at the turn's start, a psurlon two
  squares off: 54,415 changes of target in one turn, no blow. With `weapons_out_of_the_pack` the log says as the save loads that the
  darts are held, and the same turn throws them and ends. Set Computer Control before Move is 0, or the END MOVE window stops it.
- **A dead member's number key**: member 2 made dead in memory; key 2 left the lead where it was, twice, and 1, 3 and 4 gave it.
- **Toonuu's price**: the script's own commands run with 1,800 as the price (`startat.py --run`). As the game has them the purse
  stayed; mended, 1,800 were taken. His whole talk was not played.
- **G while aiming**: Lex aims, G twice: "Lex GUARDS" twice, still aiming, still their turn. Mended: Jenna aims, G twice: nothing;
  the aim cancelled, G: she guards and the next turn comes.
- **Somebody Stuck who can't strike a neighbour: not seen**, in four tries on this build. The blow was struck with Stuck on and "can
  walk" (bit 0 of 37BDh:1D5h) off and Move 0; with the squares around marked as a Web's; with the walk to the foe cut short by Stuck
  (the order at 3972h:08AAh left at 13h, clean again by the next turn); and earlier with a Web really cast. The sight line never
  tests a neighbour's square. A spot of the foe's picture that is see-through gives the no-go sign, Stuck or not.
