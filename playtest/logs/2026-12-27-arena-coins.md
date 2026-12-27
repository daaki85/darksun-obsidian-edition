# The arena's crowd money

Under test: branch `claude/arena-crowd-coins` (`festivals.arena_script`), Shattered Lands in DOSBox and in Dark Sun Recompiled's
wide view. Wake of the Ravager has no such arena script. Daaki's report, on 3.0.0: "Winning the arena fight, it said the crowd
throws money at you but non was thrown", and a later win that did pay.

## The cause

Script 2 counts the purses into a local (192h), says the crowd's line, then sets the purses down one by one. Since 2.21.6 the
line is said by script 225, for the festivals, and **a 14h call to another script clears the caller's locals**: the count was 0
when the purses came. A win over a second wave (flag 13) says "The crowd is awed..." instead and never took that call, so it paid.

The purses are counted after the words now, in a part of ours at the script's end, called at both places.

## Played

- **3.0.0's script, Recompiled, 1920x1080**: Daaki's save, the end of a won bout run by `startat.py 0x2A 30 12 --run
  140b69000231`: "The crowd throws money down to you.", 0 piles on the map. The same in DOSBox.
- **The fix, the same run**: 3 piles in Recompiled, 3 in DOSBox, and the Announcer goes on to "Yell something back at the
  Announcer?".
- **A real bout, DOSBox, the fix**: a new game, the first bout and a second wave won with Computer Control: "The crowd is awed by
  your awesome fighting ability...", 6 piles.
@@BOUT@@
- **Not played**: a festival day (twice the purses); `test_festivals.py` runs its code at every roll. The 5,000th visit, which throws
  money too, was neither played nor tested.

Learned:

- **61h outside a switch ends the script** ("BAD GPL EXIT", no message, no coins). Our first try left the game's old code as 61h
  filler behind a call that returns; the end code jumps past it now, and the test's runner refuses such a 61h.
- Flag 13 means a second wave was sent, not a quick win, as an older note said. Nothing in script 2 sets it back to 0.
- Recompiled's title in the wide view: `loadsave.sh` can stop at the menu. Click LOAD SAVED GAME (170, 109), the save (100, 46)
  and LOAD (253, 46) again, then start the dice log anew.

Water: none seen in the arena.
