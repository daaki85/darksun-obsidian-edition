# 2026-12-31: the Isles' harder creatures

The creatures of `claude/creatures-by-the-book` played in Shattered Lands (DOSBox) and Tyr's Great Feyr in Wake of the Ravager
(DOSBox), all on Computer Control. The Isles' party: Cromwell 8/8, Balthbeorn 8/10, Finster 8/8, Cenna 8/9, 365 hit points, full
at the start of each fight. The target: 10 to 25% of them lost in a wandering fight, 25 to 45% in a story one.

| Fight | With the book's hit dice | As merged |
|---|---|---|
| Cove: the white horror's ten tentacles | 2 rounds, 41 and 53 (11 to 15%) | 3 to 4 rounds, 106 and 83 (23 to 29%) |
| Curse Ruins, east yard: the red horror (four black ones joined in) | 2 rounds, 0 | 3 to 4 rounds, 22 and 105 (6 to 29%) |
| Curse Ruins, street: black horrors | four: 2 rounds, 0 to 4 | six: 2 to 4 rounds, 15 and 60 (4 to 16%) |
| Far Sands: the mastyrial | 1 round, 0 and 7 | 2 rounds, 50 and 29 (8 to 14%) |
| Far Sands: three dune reapers | not played | 2 rounds, 76 (21%) |
| Far Sands: twelve silt runners | 2 to 3 rounds, 2 and 5 | 3 rounds, 26 (7%) |
| Cliff at night: four floaters and four razorwings | 2 rounds, 13 | 2 rounds, 21 (6%) |
| Giants' Isle: the four giants of the causeway | not played | 3 rounds, 59 (16%) |
| The village's champion, the shaman and two ssurrans | not played | 2 rounds, 5 (1%) |
| Tyr: the Great Feyr, against `ravager-roost`'s party | the game's | 8 rounds, 64; one dead |
| Tyr: the same, against `ravstage.py pyramid`'s party | the game's | 2 rounds, 53 |

- **Paralysis**: the black horror's bite held Cromwell (needed 10, rolled 4) for the fight. One save a round, as meant.

## Learned

- **An encounter for certain**: a copy of the mod's folder for the game (`PLAYTEST_WORK` and `PT_DISPLAY` of its own) with the
  layouts' `chance` set to 100 there, and an hour for each group's `if`, so one place gives each fight in turn.
- **A copied game folder keeps the lock** (`game.lock`, `obsidian-edition.lock`) of the one it came from: the dice log doesn't
  attach until both are taken out.
- **A jump inside one area doesn't roll its encounters again.** Load the save before each fight.
- **An `ambush` group isn't on the map before its scene**: go in over the scene's square with its flags clear.
- **Tyr's master script doesn't set its street boxes on a jump straight from the Roost**: `startat.py --rav 0x01 73 86` first,
  Space through the two talks, then `0x32 89 79` and walk east.

Water: none new.
