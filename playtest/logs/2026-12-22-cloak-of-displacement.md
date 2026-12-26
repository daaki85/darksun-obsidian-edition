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

**The ruler's fight won.** `grate-user`'s party raised to levels 7 to 9 (`award.py`, a fight in the giants' cove, `levelup.sh`), the
face-binder shown to the ruler: over in 4 rounds, 292 damage dealt and 62 taken. The first attack on the ruler missed with the
cloak's line. The dead ruler ends Displacement, the last box gives 15,000 experience, and T on the body gives Cromwell the cloak.
The fight waits while the look pointer is up: put the walk arrow back (`pointer.py walk 60 150`) and it starts.

**The eight giants** against the same party (levels 7 to 9, about 330 HP together), under Computer Control. With four of the eight at
1 HP (left so by `fightout.sh`, which weakens everyone on the map: set the HP back after it) the party won in 4 rounds and took
138 damage. With seven at their full 63 HP the whole party was down in round 3, two of those giants dead. The chief who has paid his 800
ceramic for the silt spawn drops nothing more.

**The icon drawn again.** Daaki found the first one (the game's cloak with violet glints) too like the Cloak of Protection's. It
was then an upright cloak in pale cloth, which looked like a hoodie, and is now the game's own cloak shape in pale sand cloth with a
brown lining and blue glints. The pictures above show the first one, and the wide item box's picture the second.

**The first miss in Wake of the Ravager.** The Tyr ambush, on DOSBox. Thy'rokh's sling was made a cloak while it lay in the pack
(`ravitemset.py 10 28 14 250`). A thri-kreen can't wear one, so it went to Terrannus: "Displaced on Terrannus" in the log, AC 2 to 0.
The next Draxan rolled an 18 against a needed 12 and missed, with "Cloak of Displacement: the first attack on its wearer in a fight
misses" below it, and its second blow, a 14, hit for 11. `ravclick.py` does nothing while the X pointer stands outside the game's
window: move it in and click once first.

**Alagorn's story** ([img](img/2026-12-22-cloak-of-displacement/alagorn.png)). `giveobj.py 0 4620`, then `startat.py 0x07 71 30`
stands the party by him and he talks at once: 1, 1, Y, then 5 (Clothes), 3. A menu run through to its end needs a click before
the next.

**The wide item box** on Dark Sun Recompiled, its window 1024x576
([img](img/2026-12-22-cloak-of-displacement/wide-box.png)): `PT_WIDE_SHEETS=1`, I, a slow right-click on the item.
While another build ran, the title took longer than `loadsave.sh` waits, and its clicks were lost: LOAD SAVED GAME again by hand.

**The same box in Wake of the Ravager** ([img](img/2026-12-22-cloak-of-displacement/wide-box-wake.png)), on the mod's own build: the
full name, the note and every cloak's +10 to hide. A Longsword +1 was made the cloak by memory edits (type, slot, power, name), so the
picture and the value are the sword's. The Loader writes the item names as its log attaches, so a name edited in before that is lost.
The build's last two files (`recomp_033.c`, `recomp_036.c`) were still compiling at -O3 after 50 minutes with two at once; at -O0 they
took 13 seconds together, which is enough for a picture check.

**Water.** None looked for. The area's page has a trough in the erdlus' pen on the giants' isle (32,48).
