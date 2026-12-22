# 2026-12-07: the freeze a few steps out of a slave pens room (an empty item list)

**Under test**: Daaki's freeze report `freeze-2026-12-06-212239.zip` (Obsidian 2.21.0 test package
4f026a8f, Recompiled main, Shattered Lands) and video: SAVE04 "crash on door" loaded, the party walks
left out of the room with the plant and bench in the slave pens (29h) and stops for good after a few
steps; the pointer still moves, sounds play, the clock runs.

**The report**: Recompiled's status record (DSRSTAT1): 17.8 M functions entered in a second, the
timer striking, the map's main loop 0 times; the last functions entered went round fn_08C69,
fn_1ACD4, fn_09296: the game's thread in a loop, not waiting. memory.bin: leader at (1112, 1512).

**DOSBox, the test build** (a worktree at 4f026a8f, its own kit): the save (`saves/crash-on-door-user`)
loaded with `loadsave.sh`, `walkto.py 1112 1512`: arrived, then nothing moves; `qsave.py state`'s
main_ticks stays 27633. So not Recompiled's: the game itself. The freeze report's text read from the
live DOSBox (`freeze.report_text` with `freeze._watch`): the timer's notes all in 09C8:0000-06A4 (the
game's 0826, DSUN D684h-DD04h) and 1BAC:0234, the 1A2:36D1 copy.

**The loop**: 0826:0344h goes through a creature's three list heads (object 0, Gerakis: +08h 518,
+0Ah 519, +0Ch 517) and 0826:040Bh down each (a stack of up to 32 objects, `[si]` its count, 9999 the
end). Thing 517 is kind 1 with first item 9999: an empty list. The game reads its "item 9999" at the
item table + 9999 x 21 (0x343B in the segment's words: the middle of items 637-638), whose words led to
object 0 and on through 556 and back: the stack full of 0, 556, 0... for good.

**Where it came from**: the saves in the zip (SAVE 3 the things, SAVE 5 the creatures): SAVQ10
(16:00) Gerakis's +0Ch list 517 held item 98; SAVE04 (16:08) 517 with 9999. (the whole backpack gone in those 8 minutes: most likely S's sale, new in this build.) Tonight's new game's
autosave SAVQ06 has Cilla's +0Ch (513) empty too (her druid armour taken). The Loader's `ring.unlink`
with `empty=True` (S's sale, a druid's armour, kit gear, torches, arrows...) wrote 9999 into the
list's thing and left the head; the game frees an emptied list and writes 9999 in the head
(1A0A:0391h frees a thing; pickpocket's `_take` already did so).

**The fix** (branch `claude/freeze-empty-item-lists`): `ring.release_list` (heads and containers' words
holding the empty list made 9999, the thing freed as the game frees one), from `unlink` and buyback's
`_empty`; the dice log's `empty_lists` step gives back the empty lists a loaded save has
(`ring.mend_empty_lists`).

**Played with the fix** (DOSBox, the branch's kit): the save loaded; the heads then
Gerakis (518, 519, 9999); `walkto.py 1112 1512` and on to (1000, 1512): arrived, main_ticks moving
(5634, 6287); the party walked back east. Not played on Recompiled (the same Loader runs both; the
loop was the game's code on the save's data).

**Water**: no new area.
