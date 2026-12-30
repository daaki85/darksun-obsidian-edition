# Every talk face and inventory painting in richer colors on Recompiled (2026-12-30)

Under test: `paints.py` with its three groups and Recompiled's `runtime/paints.c` (both on `claude/richer-paintings-all`), after
[the first nine](2026-12-30-richer-paintings.md). Dark Sun Recompiled built from that branch, in a window of 1920x1080, with the Loader's copies
made by each game's normal start. `PAINTS.DAT` has 486 frames, `PAINTS2.DAT` 483. The Loader takes about 0.7 seconds more at a start.

**Shattered Lands**, `pens-after-arena`:

- Talk faces 63, 93, 119, 193, 236 and 240, by their scripts: `--run 14019f0247`, `14001100eb`, `142a260002`, `14001b03b8`, `140031040b`,
  `1400310475`.
- The paintings of the half-giant man as Gladiator and Cleric, the elf woman as Ranger, Preserver and Thief, the human man as Psionicist and Thief,
  each member's class set in memory (`sheetbyte.py`).

**Wake of the Ravager**, `ravager-roost`:

- Talk faces 17, 131, 145 and 163: `--rav`, `--run 141f2b0076`, `14006200f9` (it goes on to 131), `14149900ce`, `1406d400f9`.
- The paintings of the elf woman as Psionicist and Gladiator, the human man as Cleric and Ranger, the half-giant man as Fighter.

Each was compared with its painting, the middle of every dot. All are right in every dot, off by at most 1 of 255. Face 193 is off by up to 4
in under 2 of 100 dots, those whose color changes from area to area. With `DS_WIDE_PAINT=0` the old colors are back.

Learned:

- A script's `54h` followed by `4Fh` shows its face with a line. Wake keeps a talk begun by `--run` until the one before it is closed, so a
  picture may show the talk before.
- The painting keeps the race and sex the member had when the game loaded. Setting them in the sheet changes nothing on it; the classes show at once.
- A member made a Ranger in memory brings the species enemy window at the next step. Take one class for each member that isn't Ranger, or pick.

Not seen: a session long enough to fill all 48,640 places of `paints.c` (its test does), a fade with such a picture up, Windows.
