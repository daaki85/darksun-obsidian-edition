# 2026-12-22: the last wide-view pictures, Armor's charges and the backstab

Eight docs pictures that the last two passes left out of date: the party's weapons (#1163), skin (#1226) and class
outfits (#1322). A game of its own: `PLAYTEST_WORK=/tmp/pics2`, display :91 (1960x1200), an export of the mod at
3d6fee27, `autosave` and `quick_save` false. Nothing saved. Recompiled built from `origin/main` at e226374
(`tools/build_all.sh`, about 8 minutes beside a play).

| Picture | How | Seen |
| --- | --- | --- |
| floating-charges.png | DOSBox, `arena-celgor-user`, Armor cast before the arena, everyone on Guard, the play recorded by ffmpeg | A Slig hits Gerakis for 1, "Armor: 5 left" (it was "9 left" from a Screamer Beetle) |
| backstab-see-through.gif | DOSBox, `skull-temple-attack`, `clockset.py 273600` | Cenna solid, see-through, "Backstab 2+ (95%)", 23, solid; 143 frames, 246 KB |
| wide-inventory-sl.png | `pens-after-arena`, both views | Every number as before; the figures new |
| wide-inventory-ravager.png | `ravager-after-ambush`, both views | The same |
| wide-inventory-thief.png | Cilla and Ar'Anda, both views | The same |
| wide-creation-panels.png | The wide board, both games | The mul's small figure in the druid's outfit; names and scores rolled anew |
| wide-arena-night-fight.png (Recompiled) | `arena-celgor-user`, `gameclock.py 23` | Round 2, three Sligs and a Screamer Beetle on the party at the platform |
| wide-tyr-day-night.png (Recompiled) | `ravager-after-ambush`, `ravclock.py 23` and `12`, `lightprobe.py 3 0 0 0` by night only | The old framing; the day half has no trace of the coin's light now |

- **Mikquetzl's fight is no place for the backstab**: the party stands in the doorway and Cenna behind it ("NO PATH
  FROM HERE" each hidden turn). The Skull Temple's fight worked at once.
- **With `DS_WIDE=0`, `loadsave.sh` started a new game twice**: load by hand ([the
  recipe](../RESEARCH-PICTURES.md#the-docs-pictures-one-by-one)). Wide, it loads as it should.
- **A script outside `playtest/`** that sources env.sh must set `PT` and `REPO` itself, or the dice log does not start and
  the inventory lacks AGE and the THAC0s.
- **Tyr at night**: the white sacks in the shop turn bright blue, as in the old picture.
- Water: no new area.
