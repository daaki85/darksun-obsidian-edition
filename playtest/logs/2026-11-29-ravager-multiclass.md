# Wake of the Ravager's classes by race and multiclass combinations, against Shattered Lands' (2026-11-29)

**Under test:** whether the sequel's creation screen offers each race the same classes and multiclass
combinations as Shattered Lands (the owner's parity rule; the docs audit's open question, PR #357).

**Build:** `claude/docs-audit-round-five` (af8c254d), the sequel started as the Loader starts it
(`RAV_LOADER=1 RAV_MENU=1 sh ravstart.sh /tmp/playtest/rav`), CREATE CHARACTERS, the roster's first slot, NEW.
A fresh container: `apt-get install dosbox xdotool imagemagick nasm` first (the setup script hadn't run).

**Shattered Lands' side, from its program:** the classes by race are a word a race at DSUN.EXE 3E300h (a bit a
class, cleric 80h to thief 1); the combinations follow at 3E310h, 72 bytes a race (8 rows of 9, a row a first
class: byte 0 the second classes allowed, byte N the third classes allowed with N). Decoded, they are
classoutfits' role lists exactly (half-giant 10, halfling 21, elf 37, half-elf 48, mul 18).
The sequel has the same class-by-race words at 43880h; the combinations table isn't after them (other data
there) nor anywhere in its program, so they were asked of the screen.

**The sequel's side, in play:** `ravmulticlass.py` (new) steps the portrait to each race, clicks each class on,
each later class, each later one again, reads the sheet being made (far DS:1429h: race +12h, classes +1Bh) after
each click and clicks off what it put on. About 25 minutes for the seven races.

| Race | Classes and combinations offered | Against Shattered Lands' |
|---|---|---|
| Dwarf | 12 | the same |
| Elf | 37 | the same |
| Half-elf | 48 | the same |
| Half-giant | 10 | the same |
| Halfling | 21 | the same |
| Mul | 18 | the same |
| Thri-kreen | 16 | the same |

(Each list in full: the tool's output, printed by race.) A human takes one class at a time in both. **No code
change needed.** The player's guide's grid and multiclass table now say so for the sequel.

Water: no area reached (the creation screen only).
