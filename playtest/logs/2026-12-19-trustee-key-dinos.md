# 2026-12-19: the Trustee's key when the way to Dinos is asked in the same talk

Build: branch `claude/trustee-key-dinos` (`pensasks.key_kept`), in DOSBox, the Loader's copy of
GPLDATA checked first (`dec.py 146`: the jumps at 94h and 1D88h). Autosave and quick save off
(memory edits). Daaki's report: a key picked, then "How can I get to Dinos?" in the same talk, and
he keeps the key, with no pick offered again.

## Why
Script 146 gives the key (39h, to the one talking; dropped at their feet if that fails) and the 250
XP only after the talk's menus return, at A2h. The yes to "Would you like to meet Dinos?" sets flag
52, calls his rounds (8 at 3767) and ends the talk (31h at 1D97h), so it never gets there; flag 55
(key stolen) is set, and the pick line wants it 0. The game's own bug.

## Played
From `pens-after-arena`, Gerakis (member 0) made a 12th-level thief in memory (`thief.py 0 12`). The
Trustee caught with the eye, the party put beside him (`teleport.py`), his figure clicked, Talk.
1. Picked, then Dinos in the same talk: "(PICK THE TRUSTEE'S POCKETS)" (d100 33 of 95, "You find a
   key!"), Who else is in the slavepens?, What can you tell me about Dinos?, How can I get to
   Dinos?, Yes. "Gerakis receives 250 experience points!" straight after; `carried.py`: the
   Slavepen key in Gerakis's backpack, the Trustee carrying nothing. With the walk arrow back he
   walked to Dinos's door: "Okay, it's open...", 200 XP, as the game has it.
2. Talked to again after: no pick line (the key gone from him).
3. A game the bug already caught: loaded again, flag 55 set by hand (`gameflags.py 55=1`), the key
   still his. The pick line was offered; picked, Goodbye: the key in Gerakis's backpack, 250 XP.

Pictures: the project's trustee-key folder. Not saved (memory edits).
