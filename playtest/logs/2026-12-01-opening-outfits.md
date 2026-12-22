# 2026-12-01: the party's outfits in the new game's opening

**Under test:** the user's report (Dark Sun Recompiled with the mod): Gerakis at the arena gate in the stock half-giant
figure as the new game opens ("This day the mage Celgor will battle a fearsome rampager").

**Seen in DOSBox too** (start.sh, START GAME, the ready-made party): the same stock figure through the announcer's
messages and the show fight; dressed (Gladiator: strap and kilt) from "Gladiators: Step forward" on. The Loader's copy
already held Gerakis's dressed pictures (2466/2467) while the gate showed the stock one.

**Timing** (thing 0 at DS:6694h, polled every 0.1 s from START GAME): at 22.8 s the party things appear, Gerakis on
picture 2072 (the stock model), its slot loaded; the main loop's one pass comes at 24.5 s (DSCLOG's VIEW_REDRAW, +242,
taken); the Loader repointed him to 2466 only at 26.5 s, because Shattered Lands' `dress` step was LOADED-gated
(LOAD_SETTLE, 3 s after the party changes). After that nothing draws the gate again: the messages hold the view, the
show fight runs in computer turns (no main-loop pass), thing 0's CHANGED flag stays set.

**Fix:** the `dress` step runs every pass, as the sequel's always did. Repointed at 22.9 s, the slot loaded by 23.1 s;
the opening shows Gerakis dressed behind the first message, in DOSBox and on the recompiled program (build of
darksun-recompiled main, ds1o for the current DSCLOG; repointed 0.1 s after the things appear, about 43 s in there).

**Left:** the ready-made party's extra starting gear (sling, chest and leg armour) is given about 3 s later; it is drawn
from "Step forward" on, as before.

**Water:** nothing new (the arena opening).
