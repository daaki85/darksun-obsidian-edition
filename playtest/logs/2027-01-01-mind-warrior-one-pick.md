# A Mind Warrior's 1 power pick a level (2027-01-01)

Under test: branch `claude/mind-warrior-one-pick` on top of the lotulis and the thieves' new proficiencies, DSCLOG d43acb0a and DSCLOG2 6c8d4f8d. Both
games on DOSBox at 320x240 and on Dark Sun Recompiled at 1920x1080, started there by the Loader. Quick saves were used in throwaway copies only.

| Tried | Shattered Lands | Wake of the Ravager |
|---|---|---|
| A new human Mind Warrior | 9 picks at 3rd level | 13 picks at 7th level |
| A new psionicist with no kit | 10 picks | 17 picks |
| PSP on the creation screen, the kit on and off | 44 and 44 | 82 with no kit; another roll with the kit had 118 |
| Recompiled's board: PSIONICS, all the picks, DONE | 9. The mark over the button comes after the ninth, then "Learning power 6 of 9" | 13, then "Learning power 13 of 13" |
| A level up, a Mind Warrior beside a psionicist with no kit | 5th level: 1 and 2 | 9th level: 1 and 2 (the second only on Recompiled) |
| 4th level, where the game gives 2 | 1 for the Mind Warrior | Not played |
| A Mind Warrior with a fifth of the PSP missing, as in an older save, and XP that brings no level | 54 to 67 | 60 to 131, and 60 to 97 for another |
| The same in a quick save, the game started again and the save loaded | 54 after the load, 67 at the next XP | Not played |
| XP again for those with their PSP back | 67 stays 67 | Not played |

No "no function" line in either game's log on Recompiled. A kit that sleeps after DUAL wasn't played: `test_mind_warrior.py` runs it in both helpers.

Party members were made psionicists of a level in memory (`profset.py`, `ravkits.py set`, `ravlevel.py set`), and the XP came from a talk
(`kalprobe.py` and `ravprobe.py 217ffe03e8`), as in [the level up's windows](2026-12-27-level-up-windows.md).

## Learned

- The PSP comes back at the next XP, not at the load: the game works the most PSP out only in its level-up check.
- On the creation screen a second click on a marked kit unmarks it. The character then has no kit, and DONE takes it.
- The picks left are at DS:4AECh in Shattered Lands and DS:43ECh in the sequel. The weapon window uses the same word.
- `openshop.sh` runs the defiler's talk once. To run it a second time, load the save again.
- In the sequel the dice log adds 10% of any raise in the XP, so `ravlevel.py set` ends above the number given (199,500 became 214,891). A level
  needs the game's award all the same, so the test still works.
- On `ravager-roost` the second member is dead and gets no XP: use the first, third and fourth.
- On Recompiled at 1920x1080, Reyhan is at (960, 590) in `ravager-roost`. The wide creation board has the psionicist at (1060, 354), KITS at (950, 694), the
  kits from (1030, 566) every 32 down, and PSIONICS at (1440, 988) beside WEAPONS, or (1745, 988) alone. In PICK A PSIONIC POWER the first icon is at
  (760, 350) and the discipline's button at (740, 742).
- A script of one's own named `dis.py` beside a test script hides Python's module, and the Loader's imports fail.

Water: none new.
