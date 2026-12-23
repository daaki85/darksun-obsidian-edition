# 2026-12-23: the figures of Draj's people on film

Under test: the figures of Maxtlixoco, the Jaguar Warriors, Tionaca, Tlotipec, Cocoton and Chimali (`art/grey-isles/sl/`), and Count
Kalkin's again. No layout uses them yet, so five hostile copies of each stood round the party in test layouts, two people to a fight.
DOSBox, `figfilm.py`, the Loader's build of branch `claude/count-kalkin-figure`.

Filmed twice. On the first film the user saw at once that the queen's gold belt was the same straight strip in every frame. All 26
poses of all seven were then set beside the body they are drawn on and redrawn where something stood still, jumped or stuck out. Below
is the second film.

- **Shattered Lands** (save `selling-junk-celgor`, `startat.py 19 65 79`, Far Sands). Drawn as in the art (Maxtlixoco and the Jaguar
  Warriors but for two near-whites, below): Count Kalkin 0, 2 to 14 and 21 to 23; Chimali 2 to 6, 11 to 14, 21 and 23; Tionaca 0 to 2, 7
  to 14, 18, 19 and 21 to 23; Tlotipec 2, 7 to 14 and 21 to 23; Cocoton 2, 11 to 14 and 21 to 23; Maxtlixoco 0, 2 to 15, 17 and 21 to 23;
  the Jaguar Warriors 0 to 14 and 18 to 23. The strike down at a member (15 to 17) is partly hidden behind that member.
- **Wake of the Ravager** (save `ravager-roost`, `startat.py --rav 53 77 90`): drawn exactly: Count Kalkin 0 to 2, 7 to 14, 18 to 21 and 23;
  Chimali 2, 7 to 14 and 21 to 23; Maxtlixoco 2, 10 to 14 and 21 to 23; the Jaguar Warriors 2, 11 to 14 and 21 to 23; Tionaca 0 to 6, 10 to
  14 and 21 to 23; Tlotipec 1 to 14 and 18 to 23; Cocoton 0 to 14, 18 to 21 and 23. The rest were drawn too but partly behind somebody,
  or not called for.
- **Look at each frame, not at a still**: a belt, a hem, hair, a poncho or a shield that stays the same while the body moves shows at
  once in play ([what moves](../../obsidian-edition/art/grey-isles/README.md)). Two figures walking past are not enough to pass a film:
  cut it into frames and look at each one enlarged.
- 24 and 25 (hit, fallen) are never drawn, as for every foe ([why](2026-12-22-figures-on-film.md)). Asked for by hand (`figfilm.py
  --fallen record`), both came up for all seven in both games: every pixel right, Shattered Lands' Maxtlixoco (90 to 93 percent) and
  Jaguar Warriors (97) but for the same two near-whites. Judge these two beside the poses round them too: the first ones had other
  hair, a robe of another color in Wake, and no feather or crown.
- `figfilm.py` calls Maxtlixoco 91 to 98 percent right in Shattered Lands and the Jaguar Warriors 89 to 98: the game shows two near-whites (46 and 52: the blades and
  the bone) a shade warmer than their numbers in the palette file. The lower numbers are poses partly behind somebody.
- **A trap**: `ravload.sh` starts a new DOSBox and leaves the last one's window up on the same display. The film then shows the old game
  while the log reads the new one, and no picture matches. End the last DOSBox by its pid before the next load.
- **In Wake** a color goes to the nearest one that no map changes, and there are few teals, plums and dark blues among those. Look at a
  new figure in Wake's palette first; all seven got pictures of their own in `wr/`.
- Water: none seen that isn't in ROUTE.md already.
