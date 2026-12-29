# Legcrusher in the arena's gate (2026-12-29)

Shattered Lands on Dark Sun Recompiled at 1920x1080 (the 620c6e3 build with the mod's 3.0.2, and the fix's `kurzak.py`
put in: scripts only, so the program is the same). A party of level 4 rests at the camp fire before a fight; Kurzak calls
at once, and sends Legcrusher 60 game seconds later. Read twice a second: the call's number (136), the doorway's square,
everybody's square and order.

- **The fault, 1 try of 1 with the party waiting in the hall at 104, 36**: it runs for the gate as Legcrusher is sent.
  Kurzak meets it ("I had to send Legcrusher after you"), the call goes to 11, and Legcrusher stops at 99, 33, order 0, for
  good. NO PATH FROM HERE at every click; 60 game seconds later "I saw them just a second ago", then the alarm.
- **Warned first, then Kurzak met at once** (the party a little later): he stops at 100, 35, beside the way, order 0 for good.
- **The same quick save with the fix**: he sets off home in the same half second as the party gets its orders back, and is at
  112, 18 four seconds later. The party walks through the gate and into the arena.
- **His fetch with the fix, the party waiting in the hall**: his warning, his walk home, and the alarm 60 game seconds after
  the warning, as without it.
- **The party met by Kurzak and standing still in the gate, with the fix**: Legcrusher is home, and the alarm comes 60 game
  seconds after Kurzak's words, as without it.

Not played in DOSBox. Wake of the Ravager has no such scene. Water: none new.
