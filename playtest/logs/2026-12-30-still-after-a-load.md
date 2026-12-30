# The party still after a load, and the order of a fight begun by surprise (2026-12-30)

Dark Sun Recompiled, 1920x1080, except the original game in DOSBox. Issues 1992 and 1993, both from Codex, with Codex's saves (`pr-assets`, `playtest-3-0-5`, part 4). No helper change.

## Loading beside a wall of fire (1993)

Ashes.SAV: the party in the pyramid's Garden, walked west, a wall of fire to the south. The members' squares and HP read from the game's memory 50 times a second, nothing pressed after LOAD.

| Game | After the load |
| --- | --- |
| the original Wake (`dsloader.ravager narrow` on a copy, `RAV_MENU=1 ravstart.sh`), DOSBox | the three behind the leader step to other squares 3 s on. Zontorra 114 to 101, Lanthazla 54 to 38 |
| the mod before | the same: Zontorra to 101, 102, 95 and 97, Lanthazla to 32, 38 and 39 |
| with the fix, from the title | nobody moves, 114, 114, 54, 54 as saved |
| with the fix, from the load window in play, after a walk north, four times | the same |

- The cause: the squares follow the way the leader last stepped (`DS:19BFh`, SL `DS:165Bh`), and no save has it. It is 0, north, at the title.
- After a load in play the places are read a fifth to two fifths of a second before the map is up. A pass of the main loop can take 0.6 s then, so the Loader's stats thread does it.
- Wake's memory is read-only for the shared code until `allow` names the address (`ravlog.ReadOnlyGuest`): the first try wrote nothing and said nothing.
- The fire hurts whoever steps into it. Nobody was hurt again while standing in it for 30 s. So other lasting areas can't hurt a party that doesn't move; none was played.

Shattered Lands, Grate.SAV: before, all three stepped to other squares 2 s after the map came up. With the fix nobody moved.

## Surprise (1992)

North.SAV, west to the fire ring. Wake's initiative routine (5B710h) has a side that surprises the other, set by the script that begins the fight: it rolls nothing and gets 30 + DEX, with 200 as its tie-break. The log listed only those who rolled. Now:

    Round 1: Skel. Warrior 30, Skel. Warrior 30, Skel. Warrior 30, Skel. Warrior 30, Pethius 30, Zontorra 29, Khamarr 27, Lanthazla 25
        Skel. Warrior 30 = 30 for surprise, no roll
        Pethius 30 = 20 + 7 (0-9 roll) +3 DEX, tie broken by 160 (0-199 roll)

The warriors took the first turns, as listed. Shattered Lands has no such rule.
