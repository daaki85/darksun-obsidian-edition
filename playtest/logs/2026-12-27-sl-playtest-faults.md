# 2026-12-27: the faults Shattered Lands' second half showed

The finds of the playtest in the project files (`playtest-2026-12-27/sl-second-half.md`), each seen in the running game
and then seen mended, on Recompiled's wide screen (1920x1080) first. What was mended is in the CHANGELOG's "Smaller
faults from the playtests"; this page keeps what was learned.

## Left as they are, and why

- **The slavers' guard "outruns" the party** (area 14h, GPL 46 at 17Dh: he walks to square (12, 23), and GPL 94 at 296h
  starts the fight once he is ten squares ahead). His pace is the computer's in both: about 40 map dots a second each way
  on Recompiled, 52 in DOSBox at the kit's 15000 cycles, less at a slower setting. With the party standing still that is
  3 seconds. Clicks on his feet every 0.6 s, from the moment his box closed, kept the party 12 to 108 dots behind him all the way
  to the pens in 18 s, at the first try (the limit is 160).
- **The five tohr-kreen's bite** paralyses by the mod's own mend (`kreen_bite_race`), with its saving throw.
- **The log panel that came up by itself**: only L, the panel's L and the game menu's Log open it. Not seen again.
- **NO PATH for a half-giant leader in White Sands**: 4 of 4 walks by clicks went up and down the pass.
- **Dark words in the pick windows**: the game's own inks.

## Learned

- **One number for two places**: a look click that picks a thing up with another on the pointer laid the held one at
  (x, x). Both games; `swap_place` gives the picker's feet.
- **A new flag for a quest belongs to one layout**, and a word of flags to one layout alone. GPL 78 (Laussa) is near the
  size limit a script has (`pensasks.LONGEST`): the start-up tests say so, the layout's own tests don't.
- **Named wrongly at first**: object 1505 has the coins' type (60) and is the Announcer's green gem. Look at an item's picture before
  naming it by its type.
- **A give in a test**: `startat.py AREA COL ROW --run` with a test of 39h (`gifts._give`) puts an item in the leader's pack. More
  than one is too long for the tool's scripts.
- **A window's leftovers on the wide screen**: the program's kept picture can be cleared with gdb in an open window to see the
  fallback, which a play seldom shows.
