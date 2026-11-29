# 2026-11-29: the docs review's leftover pictures (bonescale.png, the Loader's banner)

**Under test:** nothing in the game; two pictures the docs review (round five) found dated.

- **`docs/bonescale.png`** showed the game's bare half-giant on the inventory where the class painting has been
  since #285. `sh loadsave.sh pens-after-arena` (autosave and quick saves off in settings.json first), then
  `givebonescale.py 0` (new: the bone scale set given to Gerakis in memory, never saved: items 200-203 to cells
  14-17), I for his inventory, the pointer on the Bone Helm (195,80, `click.py ... none`), `shot.sh` (DOSBox's
  320x200 capture), cropped 180x180 at 50,0 and doubled as the old one was, PNG8. The game stopped by pid, no
  save made.
- **The Loader's banner** now names both games (`palette.SUBTITLE`). `docs/dicelog.png`, `dialogue.png` and
  `viewer.png` (1320x780) each had the old subtitle: the window was opened under Xvfb (`:58`, python3.12,
  `dsloader view`, a settings.json naming the game folder so the title is in the game's font) at 1320x780 at
  0,0 and its banner grabbed with the old subtitle and then the new: the old grab matched each picture's
  banner but for the text's colours (PNG8), rows 47 down the same, and the two grabs differed only where the
  subtitle's words changed. The new banner's rows 0-46 were pasted over each picture, PNG8 again.

Water: no area reached.
