# Shattered Lands weapon grid after a pick, 13 December 2026

Under test: PR #797's compact weapon grid in Shattered Lands (DSCLOG 5d0a3237), checked after a pick in the game
itself, since the art comparison (2026-12-13-weapon-art.md) looked at the window only. DOSBox 0.74, window 320x240.

1. `kitbegin.sh`'s first steps by hand (the game's own roster, title, CREATE CHARACTERS, NEW in slot 1), then
   GLADIATOR (250,37), KITS, NO KIT, VIEW PSIONICS, P-KINESIS, DONE. A 3rd-level human gladiator: three
   powers, then PICK A WEAPON SPECIALTY with two picks.
2. The weapon window: all 22 kinds, six a row. The pointer at (123,62), the second row's second tile: "SPECIALIZE IN
   PICK", the pick's icon, the counter 2.
3. A click there took the pick. The grid closed up to 21 tiles (three in the last row); the same tile now shows the
   quarterstaff, the line "SPECIALIZE IN QUARTERSTAFF", the counter 1. A second click there took it and closed the
   window.
4. `sheetinfo.py`: specs `['pick', 'quarterstaff']`; the dice log: "starts with a plain stone pick". Icon, line
   and pick agree before and after the reflow.

![Before and after the first pick](files/2026-12-13-sl-weapon-reflow.png)

Careful: the powers window and the weapon window open one after the other at DONE, and a click meant for a power
lands in the weapon window once the powers are done. Count the powers (three for this gladiator) before clicking on.
No memory was edited, nothing was saved, and the roster was put back from `__support/save`.
