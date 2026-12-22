# Test log: a psionicist kit's PSP under the pointer on the USE screen (2026-11-29)

Under test (branch `claude/kit-psp-hover`): DSCLOG2's PSP_HOVER (site 109, 97135h) and DSCLOG's (site
`PSP_HOVER_SITE`, 890A1h), the line under the pointer giving the kit's cost for the character on show.

## In Wake of the Ravager (about 22:45 UTC; nothing saved)

`ravload.sh ravager-roost`, then the dice log (`ravdice.py`: it writes DSCLOG2's rules; without it the rules
word is 0, kits off, and the line shows the table's cost whatever the kit). A test edit: Ar'Anda made a single
psionicist (`ravkits.py set 0 1 3 12`, kit byte 1: Mind Bender, psychokinesis 2 PSP more). USE (22,17), the kind
button (151,171) to PSIONIC Kinetics, the pointer on each icon (175/194/213/232, 59) with no click.

- No kit (byte 0), left: Detonate 18, Disintegrate 40, Control Body 8, Inertial Barrier 7 (the table's).
- Mind Bender, right: **20, 42, 10, 9**, each 2 more, as a use takes it (kits.psp_cost).
  ![no kit, then a Mind Bender](img/2026-11-29-kit-psp-hover.png)

Shattered Lands' side: the emulated test (test_dsclog `test_psp`), not played.

Ended: DOSBox by pid (the dice log stops with it). Water: nothing new.
