# No to "Do you plant the seed?"

A playtest of Shattered Lands' second half: in the Sand Oasis, No to the question a Seedpod asks stopped the game, 3 of 3 on Dark Sun
Recompiled and 1 of 1 in the unmodded game in DOSBox. Under test: branch `claude/second-patch` on Recompiled, the playtest's own save
from just before it.

| Answer | Result |
|---|---|
| No, by the key 2 | The box closes at once, 1 of 1 |
| No, by a click | The box closes, the seedpod is still in the pack, the party walks on, 1 of 1 |
| Yes | As before: the plant grows and Arantari thanks the party (the first time), 500 experience points each, 2 of 2 |

**The cause** is the game's own (GPL 109, 801h): No jumps to the question's end. Every other end of the talk prints the two closing texts
first (text 134's 3 and 2), and without them the box waits for ever. `QuestionsClosedTests` reads every yes or no question of both games for
the same fault: only this one had it.

**The way.** A seedpod is object 30118: `setitem.py ITEM obj=30118` on an item in the pack (the inventory closed, never save after). In the
inventory a right-click on it opens its box, and the blue icon at the box's top right uses it. Click No on the lower half of its row: a click by
`xdotool` near the row's upper edge takes Yes.

Water: the Sand Oasis (area 12h) is a large pond, 95 to 120 squares across the map and 70 to 100 down it.
