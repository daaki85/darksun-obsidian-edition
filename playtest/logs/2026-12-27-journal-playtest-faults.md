# The Journal's faults from the playtests, 2026-12-27

Four finds of the playtests of 3.0.1: answers left out, a letter as "BOOKBakula, ..." under "Narration", Arslan's quest
page that doesn't tell the errand, and "a 8th level" in the dice log.

## Played (DOSBox, the Loader's copies of both games)

| Test | Seen |
|---|---|
| Shattered Lands, `temple-open`, talk with Mikquetzl, a log made blind to every flash | all four answers in the Journal, in order, by the byte alone |
| Wake, `ravager-arslan`, talk with Arslan by keys | the byte grows by each answer's number |
| Wake, Bakula's letter on its parchment (Arslan's script made to call the letter's) | log and Journal: `A written page`, no mark, "Bakula," and "Matthias" on lines of their own; Arslan's own line an entry before it |
| Wake, the game's Journal, QUESTS | "Arslan wants proof of what Tyr's templars are planning. Look for it in their offices." |
| Shattered Lands, `pens-after-arena` with flag 579 and number 96 = 4 set in memory (not saved) | "Notaku needs a mastyrial's stinger for a client. It's worthless unless the mastyrial has eaten quirri birds." |

On Dark Sun Recompiled, built again with the patch (branch `claude/second-patch`): `temple-open`, Mikquetzl's talk by keys, five answers of five in
the log and the Journal; Wake, a new game's first talk, one answer: the byte held its number.

Not played: Notaku's terror bloom page (a unit test reads it).

## Learned

- Only Wake's scripts send `BOOK` (62 times) and `MAP` (once); a letter's empty lines are pieces of "\n".
- The game's clock stands still in a talk, so a letter and the talk around it have one time.
- Notaku tells his errands after the number that opens the quest is set: flags 199 (the bloom) and 579 (the stinger) are
  set as the party takes them on.
