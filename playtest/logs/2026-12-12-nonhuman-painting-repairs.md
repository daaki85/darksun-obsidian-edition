# The non-human inventory paintings (Codex's repairs, PR #494's roster), both games (2026-12-12)

**Under test**: the roster from PR #494 at bbddbe4c imported with `python3 -m dsloader.inventoryart
import-roster` (branch `claude/nonhuman-painting-repairs`), seen as the creation screen's big picture,
which is the inventory's painting for the classes picked.

**Build**: DOSBox with the Loader (`start.sh`; `ravcreation.sh 0` for the sequel), no save, no memory edits.

## Steps

1. Shattered Lands: title, CREATE CHARACTERS, a right-click on the first slot, NEW.
2. Portrait clicks (40,60), then the classes (x 250): half-giant woman Cleric/Fighter, mul
   Fighter/Psionicist, half-giant man Cleric/Ranger, half-elf woman Cleric/Ranger/Thief, elf man
   Cleric/Ranger. Each painting showed whole: the lap, the panels and the apron filled, no parchment
   through the cloth, the mul's blue collar, the elf's staff in front.
3. Wake of the Ravager: `ravcreation.sh 0` (it stops with a ZeroDivisionError after NEW with no rolls:
   harmless, the screen stays up), the same five through `ravclick.py` (classes at x 255). The same
   paintings in the sequel's colours; the pale cloth stays cream, the cyan collar stays blue.

Picture: project files `portrait-fixes/pr494/2026-12-12-in-game-both-games.png` (top SL, bottom Ravager).

## Learned

- The portrait clicks go round 14 figures (human man 0 ... mul 12, thri-kreen 13) and wrap: from any
  figure, (target - current) mod 14 clicks.
- `ravcreation.sh 0` is a quick way to the sequel's creation screen; `import -window` on the DOSBox
  window (640x480) grabs it, the picture at `220x290+0+0`.
