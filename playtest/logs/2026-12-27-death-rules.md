# Bleeding and Raise Dead by the book, both games (2026-12-27)

Built on `claude/death-rules`, played in DOSBox with the Loader's dice log. Autosave and quick saves were off for every
memory edit (hit points, a status, a CON, a level and slots for the caster).

## Shattered Lands

`fountain-user`, the ambush clicked in, party turns ended with Q, then E:

- Jenna fell at 0, lost a point at each round's start and died at -10 after ten rounds (status 5, "Dead").
- Ester fell and bled to -8. Lex, put beside her, let a turn pass: "Lex binds Ester's wounds: Ester stays at -8". She lost nothing
  in the rounds after.
- With Lex and Seneca down too the game said YOUR PARTY HAS BEEN DEFEATED, as before.

`rest-no-call-user`, Raise Dead cast through the USE screen:

- Cenna, CON 17: d100 = 88 of 98, raised, 31 hit points at most to 28. Then CON 3: d100 = 82 of 40, Gone.
- Cromwell raised, saved and loaded: the helplessness was still there. He could lead the party on the map all the same. A rest took it off, and healed him to the new
  most (23).
- Finster, an elf, stayed dead; the spell was spent.

## Wake of the Ravager

`ravager-after-ambush`, Thy'rokh made a 14th-level druid, Raise Dead on Gerakis: raised at CON 16 (27 of 96); at CON 2 a
98 failed twice over, once by the game's own words "Blew Con roll, permanantly dead"; a 28 worked.

The first ambush in Tyr: Terrannus fell to a blow before the first round and bled to -10. Ar'Anda bound Gerakis's wounds.
The fight was won by Thy'rokh alone: Gerakis woke with 1 hit point, the two dead stayed dead.

## Found and mended on the way

- The line "falls" came before the hit's own "now 0/28 HP": the rules' lines wait one pass.
- Wake's d100 and the raising it belongs to are read a pass or more apart: a failure had no line, and a roll the book fails
  could have passed. They wait for each other now.
- One who fell in an ambush, before "Round 1", was told as fallen twice.
- A walk can end on the fallen one's own square, and a turn spent there didn't bind the wounds: it does now.
- Out of a fight the combat log's panel showed the survival roll alone. It now has "is raised with 1 less CON" or "is gone for good" too.

## Learned

- `click.py`'s and `ravclick.py`'s y is the 240-line grab's x 200/240: the LOAD window's row at 160 is y 133.
- The USE screen in Shattered Lands opens on the first member with spells, on the level page last shown. Read the bar's
  text under the pointer before a click.
- The pens' fire ring answers the eye at (200, 54) with the camera at (1728, 800); a few pixels off gives the barred eye.
- Raise Dead on an elf spends the slot and says nothing in the log.
- For a fall that bleeds, the last hit points must be within 9 of the blow: the opening's Draxans do 9 to 15, so 7 works and 2 is a death
  at once (10 below 0, the games' own rule).
- In a fight in the sequel the arrow keys walk the one whose turn it is a square at a time: surer than a click in the wide view.
- The new game's fight (`RAV_MENU=1 ravload_recomp.sh`, START GAME, 70 s of film, 3, Return x4) numbers its Draxans anew each time:
  find them by side 7.
- Filmed on Dark Sun Recompiled's wide view, both games: a fall, the bleeding, a death, wounds bound, the waking, Raise Dead working and
  failing.

## Damage past 0 (branch `claude/death-rules-past-zero`)

With the helpers of `claude/keys-windows-words` 0b66ea03d (`OVER`), in DOSBox. Shattered Lands: a 6 on Ester's last 2 started her
at -4, then -5 and -6. The sequel, each at 12: a 15 started Thy'rokh at -3, a 13 Ar'Anda at -1, an 18 Gerakis at -6, a 12 Terrannus at 0.
This branch must not go in before those helpers do: older ones have other data at those places.
