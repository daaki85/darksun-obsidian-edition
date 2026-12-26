# Travel by the world map (2026-12-25)

Branch `claude/world-map-travel`, on DOSBox and on Dark Sun Recompiled (wide). Saves: `pens-after-scar` (Shattered Lands),
`ravager-after-ambush` (Wake of the Ravager). Trips by `echo "trip PLACE" > $WORK/page` (`pagedice.py`) and by clicks on the map.

| Check | Seen |
|---|---|
| Wagon Train, Sand Oasis, Elven Pens and back; Red Sands to the Wagon Train; White Sands to the Wagon Train and back | the party arrives, the clock moves by the hours in the bar, one line in the log |
| Random foes near the way in (thri-kreen in the Red Sands) | the trip ends there, the fight starts, the log gives the hours so far |
| The bones at the fields' east end, whole and broken | the way round by the White Sands and the Red Sands from the west; through them once broken |
| Hot Springs at work for the slavers, the ledge at the ssurran camp, warriors on their way to the Wagon Train, the ssurran leader with the party, Wyrmias's challenge, a captive at the Elven Pens, the war | refused with the reason; allowed again once it is over |
| On foot from the Messenger Route to the ssurran camp, Hototo's band not met | Dagger's flag stays clear: the band and Dagger still come |
| Wake: Tyr to Humbleton, the caravan to the Jann, the Temple, the Mines | the same; no caravan ready: refused |
| Wake: Humbleton's tree houses, the Jann's tents | refused: open ground first |
| Wake: inside the walls of El's Temple, by the tunnel's hole (issue #1631) | before the fix the trip ended in Humbleton; refused now, and from the south side of the wall it still goes |
| Wake: robbers at Tyr's gate, on the way from Humbleton to the Jann | the trip ends in Tyr after 2 hours |
| F5 and F9 beside a trip, with the final helpers | save and load as before, the LOAD window on the QUICK page |
| The film's trips on Dark Sun Recompiled, wide: some fourteen between the White Sands and the Wagon Train | one stopped by foes in the Red Sands, the others through |

Travel with **Travel time** off was played in the review of #1642: the party arrives, no hours, no line in the log.

Learned:

- **`gameclock.py` set back looks like a loaded game to the dice log** for a few seconds: a trip chosen then waits.
- **A message box still open blocks `startat.py`**: click it away first. A talk on arrival (Ssurran Camp) needs a fresh start.
- Clicks low on the map hit the log's date and open the calendar, and the game stands still until it is closed.
- **A Recompiled build must be of the mod commit under test**: an older `build/ds1o` still asked EXIT: SAVE GAME? on Escape.
- `teleport.py` wants map points (column x 16 + 8), not squares.
- **A new script of the Loader's needs a number nobody else has.** Wake's road scripts first took 3900 to 3907, where the letters
  a party brings from Shattered Lands keep their words (`carried.py`), and those letters wouldn't have opened. The roads are 3910
  to 3917 now; `test_scriptnumbers.py` checks both games. Tyr to Humbleton, and the refusal in Humbleton's bushes, played again with the new numbers on DOSBox; both ways on Dark Sun Recompiled.
