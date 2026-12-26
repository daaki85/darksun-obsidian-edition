# 2026-12-23: Count Kalkin's figure on film

Under test: Count Kalkin's own figure (`art/grey-isles/sl/kalkin`), drawn for Draj's villa. No layout uses him yet, so five
hostile copies stood round the party in test layouts. DOSBox, `figfilm.py`, the Loader's build of branch `claude/count-kalkin-figure`.

- **Shattered Lands** (save `selling-junk-celgor`, `startat.py 19 65 79`, Far Sands): frames 0 to 14 (standing and walking) and
  18 to 23 (the sword sideways and up) all drawn, every pixel exact. Frames 15 to 17 (the sword down, at a member straight below) were drawn
  too, but that member hides more than half of him: seen by eye, not matched.
- **Wake of the Ravager** (save `ravager-roost`, `startat.py --rav 53 77 90`): frames 0, 2, 7 to 17 and 21 to 23 drawn, in
  Wake's own colours (`wr/colours.json`): the turquoise is greener there. He walked and struck sideways and down in this fight.
- 24 and 25 (hurt, fallen) are never drawn, as for every foe ([why](2026-12-22-figures-on-film.md)).
- `figfilm.py --rav check` stopped on him for want of a file in `wr/`: the jaguar's branch has the mended tool, used here.
- Water: none seen that isn't in ROUTE.md already.

**Filmed again the same day**, with the game's own way of drawing a face, his eyes a pixel higher and the cloak's folds taken from the
game's cape. Five of him and five of Chimali round the party.

**A third film**, after his trousers, sword, feather and hair were set right frame by frame, is in [the others'
log](2026-12-23-draj-people-figures.md).
