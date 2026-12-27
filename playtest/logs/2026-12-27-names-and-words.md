# Two names for one person, spelling slips, and the log's words, 2026-12-27

The playtests of 3.0.1 found people in Wake's Journal under two names ("Sirah / miner") or another person's, slips in the
talk of both games, and three wordings of the dice log.

## Played (DOSBox, the Loader's copies of both games)

| Test | Seen |
|---|---|
| Shattered Lands, `pens-fire-count4`, `ringrest.sh` twice | "Gerakis rests 8 hours: already at full health, now 54/54 HP", the other three the same way |
| Wake, `ravager-fayina`, flag 324 set in memory (not saved), Fayina's thanks | "In order to get into the templars' offices, ...": the mended line in the game's box and in the log |
| Wake, a Journal of five lines made for it, the game's own Journal, TALKS | `Citizen of Tyr`, `Sirah`, `Kalaobuta`, `Gripnens`, `Fayina` |

Not played: Shattered Lands' mended lines (the test reads all of them from the Loader's copy), the line of a level gained,
and a name that ends with a space (unit tests).

## Learned

- `ravclick.py`'s y is the game's (200 high), the picture is 240 high: a point read off a screenshot of 640x480 is x / 2,
  y / 2.4. With y / 2 the click on a Look box's lips lands under the box and only closes it.
- Fayina talks only with the party in her room: hold Up for 0.8 s after `ravager-fayina` loads. Then two right-clicks give
  the look pointer, (120, 54) is Fayina and (148, 81) the lips.
- Command 51h is the line break and 29h the last case of a choice (its text is another answer, not the next sentence).
  A search for sentences run together has to know both: only 15 joins of Wake's and 4 of Shattered Lands' were real.
