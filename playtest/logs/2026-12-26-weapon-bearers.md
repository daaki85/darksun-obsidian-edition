# The House Guard's spear in his hand

2026-12-26. Dark Sun Recompiled at 1920x1080, both games. Shattered Lands: save `selling-junk-celgor`, `startat.py tsalaxa-outpost 63 58`,
the outpost's Young turned into the figures by the test's layout. Wake of the Ravager: save `ravager-roost`, `startat.py --rav 53 76 88`, foes
added to Tyr's street. Autosave and quick saves off.

Three copies of the mod, each with a game and a display of its own, filmed in the same scene with `walkfilm.py`: the game's own body (150),
the guard as he was, and the guard with his new colors.

## What was seen

| | As it was | New |
|---|---|---|
| The spear, front and side | Behind an open hand | In front of the arm, the fingers over it |
| The spear from behind | His arm hides the shaft | The same, with spots along the shaft |
| The body in a blow | Up to 7 dots from where the original's is, 1 to 5 in the walk to the east | Where the original's is, all four ways |
| The end of each walk and blow | On the spot it began | The same |

## Learned

- **Change colors before drawing anything.** Seven redraws of the arms were turned down, as each changed how the body moves. What was
  accepted as the model keeps every dot: the shaft in front of the arm it ran behind, spots along it, and fingers from the dots of the hand.
- **From behind an arm in front of the shaft is right**: he holds the spear before him. Those pictures needed nothing but the
  shaft's spots (Daaki's word), and one a hand that closes on the spear.
- **A shaft goes under the wrist and into the fist.** Drawn over the band at the wrist, it lies on the arm and isn't held.
- **Both games stand a picture on the middle of its last row** unless its step has the flag 40h, whatever foot point the step names. A figure
  with a long weapon to one side is moved to the other. Pictures laid side by side on their foot points don't show it; the game does.
- **To the west the picture is turned round and the foot point isn't**: a step with the flag 40h names it from the turned picture's left edge.
  Without that the walks to the west were off by twice the distance of the body from the middle.
- **A breathing figure takes an order late**: what is left of its wait (three bytes after the frame) runs out first. Write 0 there.
- **Orders by the clock are lost**, and the figure ends a square away: wait for the running flags (+0, 21h) to clear. With three games
  filming at once some were lost all the same: film one at a time.
- **A figure put on its spot by a memory edit can leave its old picture standing** for a few steps: film a second time.
- Wake's camera stands elsewhere in each run: measure how far each film's view lies from the first before cutting.
- A map thing's position is at +9 and +11 in Shattered Lands, +10 and +12 in the sequel.
