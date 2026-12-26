# 2026-12-22: elven evenings

The elves after dark (`elvenevenings.py`) at Shattered Lands' Elven Caravan (area 26) and in Tyr's Shadow Square (area
50 of Wake of the Ravager), played in DOSBox (stock engine, 320x240). The clock was moved with `gameclock.py` and
`ravclock.py`, and the party with `startat.py`. The saves were test saves, removed after.

| What | Elven Caravan | Shadow Square |
|---|---|---|
| Arrival at night | the line once, the fire lit on the ring, six dancers going round it | the line once, the fire, the dancers |
| Arrival by day | nobody, no fire | **a black screen**, missed in the first play; mended the same day, then nobody and no fire |
| Dancer clicked | the line, and back to the dance | the same script |
| Gambler | rules, dice question, bets of 5, 20 and 50, a win, a loss, goodbye; a bet the purse can't cover isn't offered | talk and bets |
| Night's own | Larissa's reading: 85 ceramic to 35, the oasis; too poor, no charge | Night Trader: talk, twelve goods on two pages, a potion bought for 175 |
| Dawn with the party there | the line, all gone | the line, all gone |
| Nightfall with the party there | seven come as it crosses the strip | not played |
| Save and load at night | the dance and the talks go on | the dance and the trader's talk go on |
| An attack | the line, all gone, the fire burns on, the caravan still friendly | on the trader: all gone, the fire burns on |

**The black screen**: the first play read who was on the map by day from memory and took no picture. A later play in
Dark Sun Recompiled showed it, and DOSBox did the same. The master script called ours with 14h, and ours ended with
31h, which ends both. The sequel's master scripts end by lighting the screen (22h 37 with 1), so it stayed dark. By
night the evening's own line lit it. With 19h at our script's end, Tyr shows by day and by night in both programs.

**Dark Sun Recompiled** (`main` at 44bcf95 with this mod built in, 320x240): the caravan by night (line, fire, dance, a dice
throw) and by day (nobody); Shadow Square by night (line, fire, four dancers, a dice throw, the trader's talk and shop)
and by day (nobody). No missing functions in its log.

Packs of two and four feyrs came the same nights, and there was room for them.

Not played: Day and night off (tests), the feyrs' fight after a load (tests), the
caravan's own place at (8, 88).

## Learned

- **End a script that another calls with 14h with 19h**: 31h and 15h end the caller too.
- **Look at the picture after every arrival**, by day as by night: the game runs on behind a black screen, and what is
  read from memory looks right.
- Dark Sun Recompiled reaches its title menu after one click, so `loadsave.sh`'s two start a new game: click once, wait
  8 s, then LOAD SAVED GAME.

- **The sequel's room for people**: its table of creatures (DS:19C9h far, 31h bytes a row) has 42 rows, 0-41, and the item
  types follow it. A script's 25h with no row left makes nobody and does no harm (15 more asked for, the row after the
  table unchanged). Character sheets are a pool of their own that runs out sooner: a person with none is left as a
  record that shows nobody. Sheets with the same own word (offset 14; Shattered Lands' 16) are shared.
- **Hooks set by a script need an entry point** (chunk GPLI 1), in both games, or a save loses them: the feyrs' of the
  same day lacked theirs, mended here.
- **Tyr's Pedestrians** (110-113) have parts in quests, so they can't be sent home for the night.
- `ravager-roost` is already in Tyr, so a jump inside it doesn't run the master script: go out to the forest (0x01,
  73 86) and back.
- Shattered Lands can't draw the sequel's PLNR pictures, and `art.decode_frame` reads them as empty: use
  `wotrart.decode_plnr`.
- Some caravan squares, (68, 27) and (72, 27) among them, give NO PATH in the original too.

Water: none noticed by the caravan's fire ring or in Shadow Square.
