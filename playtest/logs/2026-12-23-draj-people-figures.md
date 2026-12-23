# 2026-12-23: the figures of Draj's people on film

Under test: the figures of Maxtlixoco, the Jaguar Warriors, Tionaca, Tlotipec, Cocoton and Chimali (`art/grey-isles/sl/`), and Count
Kalkin's again. No layout uses them yet, so five hostile copies of each stood round the party in test layouts, two people to a fight.
DOSBox, `figfilm.py`, the Loader's build of branch `claude/count-kalkin-figure`.

FILMTEXT
- 24 and 25 (hurt, fallen) are never drawn, as for every foe ([why](2026-12-22-figures-on-film.md)).
- `figfilm.py` calls Maxtlixoco 97 percent right and the Jaguar Warriors 98: the game shows two near-whites (46 and 52: the blades and
  the bone) a shade warmer than their numbers in the palette file. Every other pixel is exact.
- **A trap**: `ravload.sh` starts a new DOSBox and leaves the last one's window up on the same display. The film then shows the old game
  while the log reads the new one, and no picture matches. End the last DOSBox by its pid before the next load.
- **In Wake** a color goes to the nearest one that no map changes, and there are few teals, plums and dark blues among those. Look at a
  new figure in Wake's palette first; `kalkin`, `tlotipec` and `maxtlixoco` got pictures of their own in `wr/`.
- Water: none seen that isn't in ROUTE.md already.
