# What psionicists learn by level

Under test: branch `claude/psionicist-proficiencies`, on top of [the other classes'](2026-12-31-class-proficiencies.md), both games on DOSBox at
320x240. Party members were made psionicists in memory with `profset.py`; the saves made after that were in throwaway copies.

| Tried | Shattered Lands | Wake of the Ravager |
|---|---|---|
| The rolls after a rest, made and failed, one line each | Right | Right |
| Harness Subconscious | 60 of 50 PSP | The same |
| Rest again and again | 60 each time, it doesn't add up | The same |
| Waiting hours with 55 or 60 of 50 PSP | Stays 55 or 60; the others stop at 50 | The same |
| Quick save, then load, with Meditative Focus on and 60 PSP | Both kept | Both kept |
| Saves made before all this | Load and play | Load and play |
| Power Manipulation at level 9, each for 5 PSP more | Detonate 4d10, Project Force, Ballistic Attack and Life Draining 4d6, Psychic Crush 4d8 | The same |
| Power Manipulation's check failed | The plain power at its plain cost | The same |
| Mind Bender | Telepathy 2 better, psychokinesis nothing | The same |
| Mind Warrior | No Power Manipulation, Harness 2 easier | The same |
| Rejuvenation at level 9 | 18 PSP back, and no more than the most | The same |
| Two rests one after the other, the second with all PSP full (after Codex's review) | One roll of each kind a rest | Not played again: the same code |
| A level 9 gladiator dropped at VIEW CHARACTER, then a fight | No line of its checks | Not played again: the same code |
| A rest, a quick save, then the switch off (after Codex's full review) | 60 of 50 PSP and the focus become 50 and none; on again gives nothing back | The same |
| That save loaded with the switch off, then with it on | Off: 50 PSP, no focus. On: 60 PSP and the focus | The same |
| Rejuvenation after a fight, with the changed end of a fight | 18 PSP back | 18 PSP back; a failed roll gives none |
| Two arena waves one after the other (`arena-celgor-user`) | One roll and 18 PSP back for each of two psionicists after each wave | Has no arena of this kind |

A most of 60 PSP on the sheet for a member given scores of 25 is the game's sum at its level-up check, not this.

## Learned

- Quick saves work in a test of the sequel without `RAV_NO_SAVES=1`: F5, then F9 opens the LOAD window, and LOAD is at 252,47 for `ravclick.py`.
- The ring in `rest-no-call-user` is clicked at 208,116: at 205,120 the click falls on the log's panel.
- Class 12 is the psionicist and 13 the ranger: a member made 13 by mistake opens the species enemy window.
- `ravkeys.py effect OBJECT 69` holds a foe in the sequel. It takes the object's number, not the creature's.
- VIEW CHARACTER in a 320x240 window: DROP is at 120,69 and its YES at 120,57 for the first place. In `fountain-user` the species enemy
  window has to be answered first, or I doesn't open the inventory.

- The sequel's Alliance house (`startat.py --rav 51 8 63`) has a fire pit to rest at: the look pointer on it at game 150,96, then key 1. A 480-row
  picture has 2.4 rows for each of the game's, so a y read off it is divided by 2.4, not 2.
- `arena-celgor-user`: its first bout began after about two minutes of clicks south at 160,165 with the panel hidden and the leader alone (6).
  With the panel up those clicks land on it. A first try, made with the party remade before the walk, didn't start the bout in four minutes.
- `profdice.py` keeps quick saves when `quick_save` is on, so the switch (`$WORK/profoff`) can be tried across a real save and load.

## Dark Sun Recompiled, before its lists were made

Recompiled's trial runs of the arena fight ended with "Stack overflow!" as the first damage spell rolled its dice in Shattered Lands. The patch
at 76E70h had the helper's INT in its middle, and Recompiled looks for one only where a patch starts, so it ran the byte after the INT as code. The
patch is now two, `prof_dice_room` and `prof_dice`, with the same bytes in the game as before. DOSBox never had the fault.

## Dark Sun Recompiled, with its lists

Shattered Lands at 1920x1080 (`rest-no-call-user`, the party remade as four psionicists): a rest at the ring rolled Meditative Focus for all four and
Harness Subconscious for the three who know it. Two woke with 60 of 50 PSP, and the third, whose roll was a 20, with 50. In the wide view the ring takes
a real click with the look pointer at 1556,608 of the picture.
