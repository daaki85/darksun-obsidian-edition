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

## Mended and played again

`BOOK_USE` (75BE6h) lets the icon take the click; branch `claude/thief-spellbooks`. Class bits as a thief has them (0400h), both thief 21, INT 14:

| Who | Book | What came of it |
|---|---|---|
| Thief 21 | Charm Person | YOU CAN NOT LEARN THAT SPELL, book kept |
| Thief 21 | Color Spray | read 81, needs 80: can't read it, used up |
| Thief 21 | Wall of Fog | read 17; 85, needs 60: not learnt, used up |
| Thief 21 | Invisibility | read 48; 48, needs 60: learnt |
| Shinobi 21 | Magic Missile | THAT IS NOT A SHINOBI SPELL, book kept |
| Shinobi 21 | Wall of Fog | read 66; 54, needs 60: learnt |
| Shinobi 21 | Charm Person | read 27; 87, needs 60: not learnt, used up |

A one-use scroll's icon still does nothing for the thief, as it should.

**Shattered Lands** (`pens-after-scar`, `scrolltest.py shinobi give`, Gerakis an 8th-level Shinobi, INT made 18, read languages 45%): as before.
Spook read 27, then 99 of 85, not learnt; Reflected Image read 74, can't read it; Fogbolt read 42, then 66, learnt; Magic Missile refused, scroll kept.

**Dark Sun Recompiled** (1920x1080, `ravload_recomp.sh ravager-roost` with `PT_WIDE_SHEETS=1`, then `widedice.py`), Gerakis a thief 21 with no kit, INT 13:
the inventory's Skills show READ 80. Charm Person refused, book kept; Invisibility read 99, YOU CAN NOT READ THE BOOK; Color Spray read 40, then 21 of 55, learnt.
No "no function" line in `dsun.log`.

## Learned

- After a sheet's class edit, write its class bits too (`ravkits.py flags`): the item box tests them, and old bits hide a fault.
- The spell's icon in the box is at x 177, 13 above the book's cell.
- In the wide view at 1920x1080 a pack cell of the right column is at (872, 192) and 72 down for each row, and the box's icon at (1796, 180).
- Wake's message is up for one to three frames of a fast burst: take the screenshots straight after the click.
- No water: the Roost only.
