# The hair repaint's colour options on the creation screen, both games (2026-12-13)

**Under test**: a hair-only repaint of the inventory paintings of the five figures whose painted
hair differs from their map figure's (human man 8 pictures, elf man 37, half-elf man 48, half-elf
woman 48, halfling woman 21), three colour options a figure (A, B, C), each imported with
`python3 -m dsloader.inventoryart import-roster` into the working tree's archive on branch
`claude/fable-hair-repaint`. Candidate art: nothing of it is committed. The map figures are not
changed. Against today's art (obsidian-edition at b510823e).

**Outcome**: the user saw the pictures and chose to leave the hair as it is (2026-12-13), so none of
the repaint went in. The options, their rosters and the tools that made them stay in the project
files (`portrait-hair/fable/`).

**Build**: DOSBox with the Loader (`start.sh`; `ravcreation.sh 0` for the sequel), no save, no
memory edits. Five states of the archive, each through both games: today's art, all A, all B, all
C, and the suggested mix (A for four figures, B for the halfling woman).

## Steps

1. Each state: the archive put back as it was, the state's roster imported, the game started (the
   start's copies are built again whenever the archive changes: `prepcache`'s key holds dsloader's
   files).
2. Shattered Lands: the two title clicks, 38 s, CREATE CHARACTERS (165,92), a right click on the
   first slot (64,52), NEW (110,57). Portrait clicks (40,60) to figures 0, 4, 6, 7 and 11; for each,
   three builds (Fighter; Preserver, Cleric/Psionicist, Cleric/Fighter, Fighter/Psionicist or
   Cleric/Ranger; Thief, whose hood leaves a fringe), a shot of each. The sheet read back race 1, 3,
   4, 4, 6 and the classes asked at every shot.
3. Wake of the Ravager: `ravcreation.sh 0`, the same figures and builds through `ravclick.py`, the
   window grabbed and brought back to 320x200.
4. The first four states by scratch drivers, the mix by the new `paintshots.py` (the same figures,
   with the no-class picture of each too): its pictures of 24 builds equal the drivers' of the same
   option inside the painting, pixel for pixel, in both games.

## Seen

- Every option shows in both games as painted: the hair's shading kept, the face, ears, hood and
  outfit as before. Inside the painting (110x120 at the top left) a run's picture differs from
  today's art only in a box at the head: 8 pixels (the human man's fringe under the Thief hood) to
  232 (the halfling woman Fighter's curls), the same box for A, B and C and in both games. The rest
  of the screen differs between any two runs (the rolled scores, the name), so compare the painting
  alone (`paintshots.py diff`).
- Shattered Lands shows each option in its own colours. A: blue-black, golden blond, golden brown,
  warm golden blond, ginger. B: soft black, honey, dark blond, the map's oranges, a softer ginger
  blond. C: raven, pale straw, chestnut, a paler blond, copper.
- **The sequel converts a painting's colours by another rule than the map figure's**: its
  paintings are made the nearest steady colour by plain RGB distance (`ravitems.picture`, from
  `inventoryart.rav_chunks`), its map figures by distance in Lab (`ravdress.Colours`); the two give
  another colour for 72 of the 156 steady entries. Shattered Lands' golds 181, 182 and 183 are the
  sequel's 178, 177 and 176 in a painting, red-orange to orange (on the map figure 181 is the tan
  205). So in the sequel option A's ginger is a loud orange and B's softer ginger a natural one; the
  half-elf woman's B (the map's oranges) is red-orange; the elf man's B (honey) is a tan close to his
  skin, where A stays a sandy blond; the blonds' lightest levels (66, 67, 185 to 187) become the
  parchment's own two colours (192, 193), which pales C's straw and cream.
- With no class picked, both games show the game's own picture of the figure, another drawing
  altogether, hair as stock (the elf man, the half-elf man and the halfling woman black-haired, the
  half-elf woman blond, the human man in his horned headband): a repaint of the class paintings
  alone changes the hair's colour at the first class click for the first three.

Pictures: project files `portrait-hair/fable/in-game/` (`in-game-before-after.png`,
`in-game-options.png`, `in-game-builds.png`; `grabs/` every shot).

## Learned

- `paintshots.py` (new) does these checks in either game from a list of figures and builds, reads
  the sheet back after each, and its `diff` counts the painting's differing pixels between two
  pictures.
- `ravcreation.sh 0` has the sequel's creation screen up in about 30 s when the start's copies are
  kept, about 45 s when they are built again (its two minutes are the rolls').
- This session had no Monitor for the watchdog's log: each scripted stage checked DOSBox by its
  pid before and after instead, and printed the sheet at every shot.
