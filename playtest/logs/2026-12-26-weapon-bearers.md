# Spears, staffs and an axe in the hand

2026-12-26. Dark Sun Recompiled at 1920x1080, both games. Seven figures: the House Guard, Cipac, the Silt Runner with a spear, Runner Leader,
the Shaman, the Druid and the Captain. Shattered Lands: save `selling-junk-celgor`, `startat.py tsalaxa-outpost 63 58`, five of the outpost's
Young turned into the figures by the test's layout. Wake of the Ravager: save `ravager-roost`, `startat.py --rav 53 76 88`, six foes added to
Tyr's street. Autosave and quick saves off.

Three copies of the mod, each with a game and a display of its own, filmed in the same scene with `walkfilm.py`: the game's own bodies (150,
280 and 2123) under the figures' names, the pictures as they were, and the new ones.

## What was seen

| | As it was | New |
|---|---|---|
| The weapon | Behind an open hand, or beside it | In a closed fist, from every side |
| The body in a blow | Up to 12 dots from where the original's is, 4 to 8 in the walk to the east | Where the original's is, all four ways |
| The end of each walk and blow | On the spot it began | The same |

## Learned

- **Both games stand a picture on the middle of its last row** unless its step has the flag 40h, whatever foot point the step names. A figure
  with a long weapon to one side is moved to the other. Pictures laid side by side on their foot points don't show it; the game does.
- **To the west the picture is turned round and the foot point isn't**: a step with the flag 40h names it from the turned picture's left edge.
  Without that the walks to the west were off by twice the distance of the body from the middle.
- **A figure shorter than the body it is drawn on floats** on that body's foot point: the Silt Runner by 3 dots, Runner Leader by 1. The
  row is their own feet's, the column the body's.
- **A breathing figure takes an order late**: what is left of its wait (three bytes after the frame) runs out first. Write 0 there.
- **Orders by the clock are lost**, and the figure ends a square away: wait for the running flags (+0, 21h) to clear.
- Wake's camera stands elsewhere in each run: measure how far each film's view lies from the first (72 and 24 dots here) before cutting.
- A map thing's position is at +9 and +11 in Shattered Lands, +10 and +12 in the sequel.
