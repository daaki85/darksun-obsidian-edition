# The caravan to the Jann takes ten days (2026-12-27)

Branch `claude/jann-caravan-ten-days`, for the release after 3.0.1. Daaki asked whether the days fit the oasis's new place by the
Sea of Silt ([the place](2026-12-27-jann-camp-place.md)) and picked ten.

**The way**, measured on the 1991 region map: 250 miles in a straight line, 257 to 320 by the known roads and then open desert.

| Going at | Miles a day | Days | Book |
|---|---|---|---|
| a mekillot caravan's best | 30 | 9 to 11 | The Wanderer's Journal, p. 48 |
| the caravan of a published adventure | 18 by road, 9 in desert | 23 to 24 | Merchant House of Amketch, PDF p. 64 |
| kank riders | 40 | 6 to 8 | The Wanderer's Journal, p. 47 |
| on foot | 20 | 13 to 16 | The Wanderer's Journal, p. 46 |

A trip's hours are one byte in the helper (`roads`), 255 at most: ten days (240) fit, three weeks would not.

**Played** in DOSBox on a copy with DSCLOG2's 48 made 240 (one byte of the assembled helper differs), from `ravager-roost`:

- The map's bar: "Jann Oasis: 10 days".
- With no caravan ready the trip is refused, as before.
- With one ready (number 84's first bit, by `startat.py --run 160001875431`): the clock went from 15 to 25 Octavus, and the log
  says "The party traveled 10 days with the caravan."

Not played: Recompiled, the way back, a birthday on the way (`test_ravlog.py` covers it).

The helper itself is another branch's. Until it is joined, `test_travel.py`'s hours and two tests of `test_travel_time.py` fail here; with
the changed byte all pass.

No water seen: nobody walked in the oasis.
