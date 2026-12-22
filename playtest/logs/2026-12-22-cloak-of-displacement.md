# 2026-12-22: the Cloak of Displacement and the giants' chief

Under test: branch `claude/cloak-of-displacement`, both games in DOSBox 0.74 with the Loader's patched games. Saves
`grate-user` (Shattered Lands) and `ravager-after-ambush` (the sequel), nothing saved.

**Worn by the party** (the cloak given in memory, then put on by hand). Its icon is the game's cloak with violet glints. On
Cromwell AC 4 became 2, every save 2 better, and the effect Displacement went on
([img](img/2026-12-22-cloak-of-displacement/worn.png)).

**Worn by the maze's ruler.** Balthbeorn's first attack on the ruler was a natural 20, and it missed: "Cloak of
Displacement: the first attack on its wearer in a fight misses". The first attack on Cromwell, in a second cloak, missed
too, and the next went on as rolled. The ruler unbound is AC -8 (his own -6 and the cloak's 2), so only a 20 hits, and AC 0
once bound. The game doesn't cast a worn item's spell when the Loader puts the item on: without `wornpower.py` the cloak
lay on his back and did nothing.

**The giants' chief struck** (`startat.py 37 64 36`, Goodbye, `pointer.py attack 60 150`, a click on him at 176,30). He
shouts "I let you sit by my fire! Everybody! Step on them!" ([img](img/2026-12-22-cloak-of-displacement/chief-shout.png)).

| Try | Who fought in round 1 |
|---|---|
| Three `fight` actions, one a group | the chief alone: a script's later ones bring nobody |
| One `fight` with the three groups | the chief and the camp's three: the causeway's four aren't on the map until their ambush |
| The four spawned as foes first | the chief and all seven |

The herder and two of the four have a fruit in the pack.

The chief brought down (every giant's HP set to 1 first): "The ground shakes as the chief falls. His pouch splits, and 800 ceramic
pieces roll out!" ([img](img/2026-12-22-cloak-of-displacement/chief-falls.png)), and the party's 986 ceramic became 1,786
once the box was closed.
The fight goes on after the box.

**In Wake of the Ravager.** A save with the cloak put through the party transfer gives the Loader's object 24620 with the
sequel's power 250. An item of that power put on Ar'anda's cloak slot took AC 4 to 2.

**Tricks.** The eight giants beat this party twice under Computer Control. Cromwell's archer stall (Space, then E) came again
and looks like a freeze: the log says only "rolls came too fast to record". The sequel's window is 640x480 for the game's 320x200: a picture's y times 200/480 is the y `ravclick.py`
wants. A click on the wrong slot says "ILLEGAL PLACEMENT" and the item stays in hand.

**Not played.** The ruler's fight to its end with the last build, the fight against all eight giants to its end, their
bodies searched, and the sequel's first attack missed (tested on the helper's own code only).

**Water.** None looked for. The area's page has a trough in the erdlus' pen on the giants' isle (32,48).
