# 2026-12-22: docs pictures, the last pass

Under test: every picture in `obsidian-edition/docs/`, against what merged since 2026-12-21's retake (#1322's
outfits, #1347's engine list, #1163's weapons and #1226's skin on the small figures). A game of its own:
`PLAYTEST_WORK=/tmp/pics`, display :83, its own copy of the game and of the kit, `autosave` and `quick_save` false.
No save after a memory edit.

- **The first load ran without the settings above** and played in the shared `/tmp/playtest/inst` on :55. It wrote
  `SAVE01.SAV`, `CHARSAVE.GFF`, `DARKSAVE.GFF` and `DARKRUN.GFF` there. Put back from a clean copy (`diff -r`: no
  difference). A shell's exports don't last from one command to the next: start every tool through a small wrapper
  script that sets them.
- **Retaken, 640x400 (320x200 at 200%) unless said**:
  - `inventory.png`, `inventory-ranger.png`, `view-character.png`: `pens-after-arena`. THAC0 is 19 for Cilla and 17
    for the ranger now (the pictures had 17 and 12).
  - `effects-charges.png`, `new-spells-effects.png`, `effects-weapons.png`: the party's small figures.
  - `celgor-pens.png`, `celgor-shop.png`, `pens-asks.png`, `pens-asks-dead.png`, `celgor-body.png`: the figures in the
    pens. Dinos's list has Merzol too. `celgor-own-figure.png`: the right half only (below).
  - `default-party-armor.png`: a new game's first fight, Cilla's turn.
  - `options.png`: the Loader alone, as [the recipe](../RESEARCH-PICTURES.md) says. The window's sash is at x 620 now:
    crop 696x3433 at (620,100). Only the DOSBox-X label differs from the old picture.
- **New**: `isles-far-sands.png` (`startat.py 0x13 124 56`) and `isles-village.png` (`startat.py 0x10 60 57`), from
  `temple-saved` with `clockset.py 273600` for daylight. Park the pointer at (304,195): at x 317 the map scrolls away.
- **Celgor's stocked things**: an old save has global 763 set, so his body lacked the bracers. His lists emptied and
  763 set to 0 in memory stock him again.
- **An Escape too many** on the map opens EXIT GAME?, and the next click quits.
- **Celgor's own figure is missing in the opening show** (put right the same day, [the log](2026-12-22-celgor-dagger-figure.md); `celgor-wins.png` shows it as it is now). He wears the stock brown Defiler there and on the walk to
  the party (the thing's picture stays 7540, read live). `celgor.py`'s `own_figure` waits for 2123, and the
  show's Defiler has had 7540 since npcgear gave him a dagger. With 7540 let through in a scratch copy, his own figure
  (3150) came from the fight's start. In the pens it is right. The left half of
  `celgor-own-figure.png` is the older picture, which has his own figure.
- **Checked and the same**: `half-elves.png` (all 30 figures, by pixel), `docs/outfits/` (docoutfits.py's output is
  byte for byte the same), `creation-store-recall.png`'s fighter (32 pixels' shades).
- **Still to retake**: `floating-charges.png` ("Improved AC on Gerakis: one charge used, 9 left" came once, and the
  next run deleted its captures: copy them away first), `backstab-see-through.gif`, and four that need a Recompiled
  build: `wide-inventory-sl.png`, `wide-inventory-ravager.png`, `wide-inventory-thief.png`, `wide-creation-panels.png`.
- Water: nothing new.
