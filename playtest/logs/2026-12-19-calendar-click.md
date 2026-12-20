# 2026-12-19: opening the Merchants' Calendar from the combat log's date

Daaki asked how to open the calendar, then said a click on the date did nothing (2.21.6, Windows). Played on
`obsidian-edition` 927d21cb (Recompiled `main` 6df8690, the 0.2.6 release) on Linux, to show the click.

- Shattered Lands, DOSBox, `pens-after-arena`: a click on `15 Macro` (game 165, 126) opens the full-screen calendar;
  NEXT and DONE work. Opened every time.
- Wake of the Ravager, DOSBox, `ravager-roost`: game (160, 127) opens it, 4 of 4. One early try showed nothing:
  the dice log had been restarted without `DISPLAY`, and Tk failed ("The calendar needs Tk").
- Shattered Lands, Recompiled wide view: with the Loader's mailbox (PLAYTESTING's recipe) the calendar opens in the
  program's own window with the five festivals listed on the right. It opens with the attack pointer too.
- Not reproduced here: Daaki's Windows fault. It was found and fixed later the same day in Dark Sun Recompiled #288 (the calendar mailbox read through `SDL_getenv`, which Windows keeps in a short buffer).
- GIFs: project files `calendar/open-from-date/`.
- Water: no new area.
