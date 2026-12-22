# Shattered Lands: is Detonate offered at a psionicist's level up? (2026-11-28)

Under test: whether Shattered Lands has Wake of the Ravager's bug, where the level-up's power list skipped
power 0, Detonate (fixed in the sequel by `detonate_listed`, #323). Shattered Lands' list routine is other
code (the sequel's bytes aren't in its DSUN.EXE), so the audit (round three) left it open. Build:
`obsidian-edition` at 5dc6ccf1 (#335), the Loader's patched game, autosave and quick saves off.

1. `loadsave.sh fountain-user`, `buildcheck.py` OK.
2. A test edit (`files/2026-11-28-sl-detonate-setup.py`, never saved): Seneca (member 3) a psionicist 10 with
   599,990 XP, Detonate (power 0) not known. Her powers: 8, 11, 16, 17, 30.
3. Pehtucl's speech dismissed (`dismiss.sh`), `fightout.sh 40`: it stopped (STUCK) at PICK A PSIONIC POWER,
   Seneca, on the **Kinetics** page with 2 to pick. The page showed six powers, the first (Detonate's icon)
   among them.
4. A click on the first power (121, 62): the count went to 1 and `powers.py` listed **Detonate** for Seneca.

**Result:** Shattered Lands offers Detonate at a level up. The bug is the sequel's alone; nothing to port.
GAME-BUGS.md's sequel row says so.

![The Kinetics page, six powers](img/2026-11-28-sl-detonate-kinetics-page.png) ![Detonate picked: 1 left](img/2026-11-28-sl-detonate-picked.png)

For the guide: a psionicist's level up from `fightout.sh` shows as STUCK with PICK A PSIONIC POWER up
(`$WORK/stuck-fightout.png`); the first power's icon is at (121, 62) in the 320x240 grab, the next at
about 140, 159, 177 and 196 on the same row, and a second row starts at (121, 80).
