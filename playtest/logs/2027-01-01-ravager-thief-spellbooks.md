# 2027-01-01: spellbooks read by a thief of 21st level and by a Shinobi (Wake of the Ravager)

Asked: does a thief past 20th learn from a spellbook as a Shinobi does? Build: `obsidian-edition` at 9142b96e, DOSBox
(`ravload.sh ravager-roost`, `ravdice.py`). Test edits only, never saved.

## Set up

- Terrannus (member 1, human): thief 21, no kit (`ravkits.py set 1 0x40 1 17`, `levels 1 21`, `flags 1 0x0400`). Gerakis (member 3,
  half-giant): thief 21, Shinobi (`set 3 3 5 17`, `levels 3 21`, `flags 3 0x0400`). Both INT 14, no spells known.
- Their items made spellbooks with `logs/files/2026-11-26-ravager-new-spells-scroll.py ITEM POWER 58`, then `slot ITEM 20` (to 23): the
  pack's right column, top to bottom. Items 4-7 are Terrannus's, 11-13 Gerakis's.

## What was seen

- **As a player has it, neither can read a spellbook.** The box opens, but a click on the spell's icon only closes it: no roll, no message,
  the book kept. Spellbooks (type 77) allow classes 0880h, preserver and wizard, and a thief's sheet has 0400h. The game's test is
  at 75BE6h (`test es:[bx+0Ch],ax`). Shattered Lands' same test (6D3B9h) has the patch `scroll_use`, which lets a Shinobi through. The
  sequel has none.
- **With the preserver's class bit added to the sheet** (`flags N 0x0480`), so that the icon takes the click, both go through the same rolls:

| Who | Book | Dice log |
|---|---|---|
| Thief 21 | Color Spray | read 27, needs 80; 47, needs 60: learnt |
| Thief 21 | Wall of Fog | read 12, needs 80; 61, needs 60: not learnt, book used up |
| Thief 21 | Invisibility | read 44, needs 80; 71, needs 60: not learnt, book used up |
| Thief 21 | Charm Person | not on a thief's list, book kept. The message is THAT IS NOT A SHINOBI SPELL, wrong for a thief with no kit |
| Shinobi 21 | Wall of Fog | read 97, needs 80: can't read it, book used up |
| Shinobi 21 | Wall of Fog, a second book | read 55; 6, needs 60: learnt |
| Shinobi 21 | Charm Person | read 75; 94, needs 60: not learnt, book used up |
| Psionicist 20, thief 21 | Blur | read 59; 47, needs 60: learnt |

- Effects (4:3) shows the Shinobi READ LANG. 80%.

## Learned

- After a sheet's class edit, write its class bits too (`ravkits.py flags`): the item box tests them, and old bits hide a fault.
- The spell's icon in the box is at x 177, 13 above the book's cell.
- No water: the Roost only.
