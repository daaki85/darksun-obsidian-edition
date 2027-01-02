# Acid Arrow's burns, 2027-01-02

**Under test**: branch `claude/acid-arrow-burns` (on `claude/cloudkill-blade-by-book`), and the build before it. DOSBox, both games as the Loader starts them, the dice log on.
Memory edits for the test only, nothing saved. The book: 2d4 on the hit, then 2d4 in each later round, one round for every three caster levels.

## Shattered Lands (`loadsave.sh fountain-user`; Lex a preserver of level 11, `spellsetup.py 0=11 hp=500 18`, every foe 500 HP)

| Build | Target | Burns after the hit |
|---|---|---|
| Before | A Guard, paralyzed in memory | 4, one at each round's start: the game gives a paralyzed creature no turn, so its burn never came |
| Before | The same Guard, free | 8: 5, 3, 4, 3, 7, 4, 6, 7. In each round one as his turn started (not named in the dice log) and one at the next round's start |
| Mended | The Templar, free | 3: 5, 5, 8, one at the start of rounds 2, 3 and 4, then `Acid ends` |

**A Sentinel's save** (mended): the Templar made a level 11 Sentinel (`kitset.py 30 9 11 2`), Spook cast at him: d20 = 13, `-1 Sentinel` among his numbers, 11 where 12 was needed.
He was Afraid after it, so the game counted the 1 too: without it he would have saved.

## Wake of the Ravager (the Draxans' fight, `logs/files/2026-12-27-ravager-spell-casts-start.sh` and `-fight.sh`, LIST="18"; Ar'anda a preserver of level 9)

| Build | Burns after the hit |
|---|---|
| Without the mod's Acid (`RAV_SKIP=acid_rounds,acid_burn,acid_once,acid_use,acid_round`) | 4: 6, 5, 4, 5, as each of the Draxan's turns started, the cast's round too |
| Before | Two a round: 5 at a round's start, 5 at his turn, 4, 5, 7, 4 (watched until round 4) |
| Mended | 3: 3, 6, 6, one at the start of rounds 3, 4 and 5 (cast in round 2), then `Acid ends` |

**A Sentinel's save** (mended): the same Draxan's sheet made a Sentinel's (class 9, kit byte 2), Fogbolt cast at him: d20 = 11, `-1 Sentinel`, 10 where 13 was needed;
DSCLOG2's `kit_saves` went from 0 to 1. Before his sheet was changed the same cast listed nothing.

## Not played

The Ashen Robe against one of the mod's spells (the same `SAVE_SPELL`, run in an emulated CPU by `test_dsclog` and `test_ravprotect`), and both on Recompiled.
