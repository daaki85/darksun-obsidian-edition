# Calendar festivals in both games, 16 December 2026

Played #977 with #978 and the pending #971 (3e355c9d) on Linux. Each picture
is a live calendar opened with the date on the docked combat log. The saves
were sewers-worshipper and ravager-roost. An arena call interrupted the first
attempt in pens-after-arena. No edited game was saved.

## Screens

| Date | DOSBox | Recompiled 4:3 | Recompiled wide |
|---|---|---|---|
| Shattered Lands, 1 Dessalia | ![Shattered Lands, 1 Dessalia in dosbox](img/2026-12-16-tyr-dessalia-dosbox.png) | ![Shattered Lands, 1 Dessalia in classic](img/2026-12-16-tyr-dessalia-classic.png) | ![Shattered Lands, 1 Dessalia in wide](img/2026-12-16-tyr-dessalia-wide.png) |
| Shattered Lands, Lowest Sun | ![Shattered Lands, Lowest Sun in dosbox](img/2026-12-16-tyr-lowest-dosbox.png) | ![Shattered Lands, Lowest Sun in classic](img/2026-12-16-tyr-lowest-classic.png) | ![Shattered Lands, Lowest Sun in wide](img/2026-12-16-tyr-lowest-wide.png) |
| Ravager, 15 Octavus | ![Ravager, 15 Octavus in dosbox](img/2026-12-16-tyr-octavus-dosbox.png) | ![Ravager, 15 Octavus in classic](img/2026-12-16-tyr-octavus-classic.png) | ![Ravager, 15 Octavus in wide](img/2026-12-16-tyr-octavus-wide.png) |
| Ravager, Highest Sun | ![Ravager, Highest Sun in dosbox](img/2026-12-16-tyr-highest-dosbox.png) | ![Ravager, Highest Sun in classic](img/2026-12-16-tyr-highest-classic.png) | ![Ravager, Highest Sun in wide](img/2026-12-16-tyr-highest-wide.png) |

Clock zero showed 15 Octavus, 08:00, Year of Wind's Reverence. For the three
midnights I set the clock one minute before and then one minute after each
boundary. Dessalia followed Macro and its strip marked day one. Lowest Sun
marked 3 Morrow. Highest Sun followed 5 Zenalia and marked 1 Dominary in
the Year of Dragon's Agitation.

## Pause checks

Each pair gives the clock in game seconds while open and after Done. The
clock stayed fixed across two samples while open. Recompiled also held the
same timer count across both samples and resumed ticking on close.

| Date | DOSBox | Recompiled 4:3 (ticks while open) | Recompiled wide (ticks while open) |
|---|---|---|---|
| Dessalia | 1353664 → 1353668 | 1353665 → 1353670 (15580) | 1353664 → 1353670 (12617) |
| Lowest Sun | 7142464 → 7142468 | 7142465 → 7142470 (16651) | 7142466 → 7142471 (13769) |
| Octavus | 4 → 7 | 2 → 5 (74547) | 2 → 6 (38602) |
| Highest Sun | 12585664 → 12585668 | 12585663 → 12585666 (79541) | 12585662 → 12585663 (44312) |

## Mouse and Tk

Reproduced the lost click in Ravager even with DOSBox focused and X reporting
a pointer grab. Opening on release let the helper finish its press. In both
games Done returned focus and capture to DOSBox. The next date click opened
the second calendar without an intervening click.

With tkinter unavailable in the Ravager dice log, the date click left the
game running and showed [the one-line notice](img/2026-12-16-tyr-no-tk.png).
