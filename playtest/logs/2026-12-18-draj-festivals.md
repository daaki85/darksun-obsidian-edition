# Draj's own customs in the arena's festival lines, 18 December 2026

Branch `claude/draj-arena-festival-lines` (the Announcer's festival openings and prize lines in
Shattered Lands' arena reworded with Draj's customs from the books, on Daaki's ask after ElWardoLoco's
Draj notes). DOSBox with the Loader's dice log, save `pens-fire-count4`, autosave and quick save off,
the clock set with `clockset.py` (memory edits; nothing saved).

## Highest Sun

- `clockset.py 23385500`, then `23385660` (Highest Sun, day 1 of the next year, from the 15 Macro start).
  The dice log: "Today is Highest Sun, the first day of the Year of Wind's Reverence.", and Kurzak's call.
- A first try ran out of time: `toarena.sh`'s `panel.sh hide` found the combat log panel hidden while it
  was up (two festival lines made it taller, its frame at about y 145, not at the pixel the tool reads), so
  the click on the gap hit the panel, and Kurzak's patience ran out ("Help! Somebody sound the alarm!").
  Hiding the panel with L right after the clock lines (before toarena.sh) worked.
- In the arena (the gate route in ROUTE.md: scroll twice, the gap's click, `viewto.py 504 360`, clicks at
  (144, 145)) the Announcer opened with the new line, five lines, all shown:
  ![opening](img/2026-12-18-draj-festivals-highest-sun.png)
  then the prizes, from the Master of the Two Moons:
  ![prizes](img/2026-12-18-draj-festivals-highest-sun-prizes.png)
  then the game's own Scar speech (the save's fourth visit).

## Zenalia

- Reloaded; `clockset.py 22953500`, then `22953660` (1 Zenalia): "Today is 1 Zenalia, the first day of
  the festival." and Kurzak's call. The Moon Priests' rite line:
  ![opening](img/2026-12-18-draj-festivals-zenalia.png)
  and the noble clans' prizes:
  ![prizes](img/2026-12-18-draj-festivals-zenalia-prizes.png)

Not played: Dessalia, Lowest Sun and Assalia (shorter lines than Highest Sun's, the longest at 172
letters, which fits). Wake of the Ravager has no arena, and its festival words are unchanged.

## The prizes unnamed (Daaki's ask, the same day)

- The arena's prize lines and Chahl's line in Teaquetzl no longer name the items. Replayed 1 Zenalia
  (the same steps): "In honour of Zenalia, the noble clans have sent our gladiators prizes!"
  ![unnamed](img/2026-12-18-draj-festivals-zenalia-prizes-unnamed.png)
  Chahl's line ("The village has left you gifts for it in your hut.") was not played.
