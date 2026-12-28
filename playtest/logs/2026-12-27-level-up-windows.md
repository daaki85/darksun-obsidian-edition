# 2026-12-27: a level up's windows on Recompiled's wide view, both games

Under test: Recompiled's pull request [#460](https://github.com/daaki85/darksun-recompiled/pull/460) (9888b1c8) with the mod 3.0.0. Daaki saw no
pointer over CHOOSE A SPELL on a ROG Ally, and the window too large. Window 1930x1113 on Xvfb 1940x1130, dice log attached, nothing saved.
The pictures are in the pull request.

## Steps and results

1. **Before the fix**, `selling-junk-celgor`, the talk award below: the scroll fills the screen, LEARN SCARE lights up, no pointer.
2. **Shattered Lands, the award in a talk**: the pointer shows. Mirror Image lit under it, LEVEL turned to 1, EXIT asked YOU HAVEN'T CHOSEN,
   and its EXIT closed the pick with no spell learned. (The [earlier log](2026-12-21-party-award-pause.md) says that EXIT can't.)
3. Gerakis made a gladiator 5 at 35,300 XP and K'ratchek a psionicist 3 at 8,000 (test edits): one award brought the weapon specs, then
   PICK A PSIONIC POWER. Two-hand sword picked, Detonate enhanced.
4. **In a fight**, `fountain-user`, Lex a preserver 3 at 9,700: CHOOSE A SPELL came with the fight still on. Fog Cloud learned.
5. **Wake of the Ravager**, `ravager-roost`, the same award from Reyhan's talk: Flaming Arrow learned (Ar'Anda), the weapon specs (Gerakis,
   gladiator 8), a power (Thy'rokh, psionicist 5).
6. **A pretend controller** in both: the stick brings the pointer onto a spell, A learns it.

No "no function" line in either game's `dsun.log`.

Not played: the dual-class window, and a level up from a fight in Wake.

Water: none new.
