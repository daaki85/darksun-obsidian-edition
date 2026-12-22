# Calendar of Tyr screen, 16 December 2026

Tested the Loader's date click on disposable copies with the development branch's
calendar. This branch still starts on 1 Dominary. The screen takes both dates
from the running game's clock and tyrcalendar.

* Shattered Lands, DOSBox, pens-after-arena. Clicking the date in the lower right
  opened the month. On the first run the pointer stayed trapped in DOSBox.
  Giving the calendar focus before stopping DOSBox released the pointer.
  Clicked Next for Sedulous, Today to return, then Done. The clock read 1398
  twice during navigation and 1402 after closing.
* Wake of the Ravager, DOSBox, ravager-roost. The same click opened the Year
  of Wind's Reverence. The clock read 2498 on both sides of Left, then 2501
  after Escape. Neither run entered a new area.
* Recompiled, both games on a private SDL display. Sent a wide calendar packet
  directly to each engine with a sample mid-season clock. The Next button
  changed the month, Home returned to the original page, Done restored the
  game. Timer delivery stopped while the pages were up and resumed on close.
* Shattered Lands, Recompiled with the mod, pens-after-arena. Clicked the date
  at (561,361) on the 960×540 map. The [wide calendar](img/2026-12-16-tyr-wide.png)
  opened in the game window. Between window clock readings 73912 and 89123 ms
  the game clock was 1298 and the timer count 8380, including after Next.
  Done resumed the clock to 1303. The leader stayed at (1672,344).
* Wake of the Ravager, Recompiled with the mod, ravager-roost. Clicked the
  combat log date at (560,361) on the 960×540 map. The [wide calendar](img/2026-12-16-tyr-ravager-wide.png)
  showed 1 Dominary, 08:41, in the Year of Wind's Reverence. Next showed
  Sedulous and Today returned to Dominary. All 233 samples over 23.25 seconds
  with the calendar open read 2487 game seconds and 95224 ticks. Done returned
  to the map. The next sample read 95277 ticks and the clock reached 2501
  seconds by the end of the run. The leader stayed at (1752,1384).
