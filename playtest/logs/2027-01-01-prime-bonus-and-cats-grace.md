# The prime requisites' 10% and Cat's Grace, both games, 2027-01-01

The question: does a thief with DEX under 16 get the 10% while Cat's Grace holds it at 16 or more? No. `tracker.prime_bonus` reads the
sheet's scores. A spell changes only the creature record's. Nothing was changed in the game. The build was `obsidian-edition` at 9142b96e, in
DOSBox, with quick saves and autosaves off.

Gerakis was made a thief with a sheet DEX of 15, in memory. Cat's Grace was cast from the USE screen by a party member. Each award was 1,000
written to the sheets (`award.py`, and the same by hand in the sequel).

| Gerakis's DEX: sheet, now | Shattered Lands (`pens-after-arena`) | Wake of the Ravager (`ravager-after-ambush`) |
|---|---|---|
| 15, 15: no spell | +1,000 | +1,000 |
| 15, raised by Cat's Grace | +1,000 (now 17) | +1,000 (now 23) |
| 16, raised by Cat's Grace | +1,100 | +1,100 |
| 16, now 10 (written in the creature record) | +1,100 | +1,100 |

To cast Cat's Grace out of a fight:

- **Shattered Lands**: `sheetbyte.py 3 0x45 or0x70` teaches Cilla the new spells and `sheetbyte.py 3 0x24 6` raises her preserver level. Write
  her casts at DS:4B08h + 1Eh a member. Then U, her portrait (108,108), LEVEL to 2, the paw (177,59) and the target's portrait.
- **Wake**: `logs/files/2026-12-14-new-spells-sheet.py teach 0 0xF8 0x80` and `ravmem.py wslots=0:2:5`. Then U, Ar'Anda's portrait (66,60),
  LEVEL to 2, the paw (176,60) and the target's portrait (Gerakis 112,113).
