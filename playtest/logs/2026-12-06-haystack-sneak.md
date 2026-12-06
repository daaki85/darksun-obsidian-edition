# 2026-12-06: sneaking past the pens' guard to Merzol's hay

**Under test:** branch `claude/haystack-stealth-night`: the hay's script (GPL 137) with the sneak
(`haysneak.py`), the Loader writing the needs (the game's numbers 190, 191) and telling the rolls (192,
193); hiding by night and day (`stealth.sunlit`). Shattered Lands in DOSBox, `start.sh`'s build, window
320x240; save `pens-fire-count4`.

1. The built copy decoded (`GPLDATA=../obsidian-edition/dos/GPLDATA.GFF python3 dec.py 137 158 15a`):
   `0x158 100 [('n', 8335)]`, the guard's distance test a jump to the sneak. In place.
2. Loaded `pens-fire-count4` (the fire room, 08:24 on day 1: clock 1470 s). The Loader wrote 50 and 57 into
   numbers 190 and 191 at once: Cilla (thief, the Elven Shadow-walker: hiding not halved in daylight),
   the party's only thief, hide 50, move silently 57.
3. `route.py 1880 700`: the party beside the east hall's haystack (object 2264 at 1908, 675; the camera
   at 1664, 640, the hay on screen at about 244, 30). The pens' guard (object 180, map thing 271) stood
   at 1896, 728, among the party: within the script's 6.
4. The eye (`pointer.py look`), a slow press on the hay: its look box ("A haystack"), its third (green)
   button at 172, 69; "Search the haystack?", `y`.
   - Try 1: `Cilla sneaks to Merzol's hay, past the guard: hides in shadows: d100 = 84, needs 50 or less
     (50, the Elven Shadow-walker: not halved in daylight) -> seen`, then the guard's own "Hey -- stay
     away from that or I'll have to kill you!" and "Look in the hay anyway?": `n`. The script ended
     cleanly (no BAD GPL EXIT), nothing hostile.
     ![seen](img/2026-12-06-hay-sneak-seen.png)
   - Try 2 (`seen` again, 78), try 3: hidden (42) and unheard (6, needs 57): "Keeping to the shadows,
     you creep to the hay unseen and unheard while the guard looks away. You find a large sack of
     ceramic pieces. Beneath it, wrapped in a strip of old hide, is a slender bone dagger." (Hayneedle's
     line after it: both changes in one script.)
     ![unseen](img/2026-12-06-hay-sneak-unseen.png)
5. After the click: flag 502 set (the stash found), no fight, the numbers back to 50, 57, -1, -1 (the
   rolls told and cleared). Watchdog: no STUCK or GONE. Not saved (nothing edited, but the find is the
   test's).

Not seen in play: night (the save is morning; unit tests cover the hours, `test_stealth.py`), a party
with no thief (the needs 0: the guard warns as before, as the script's test reads them).
Water: nothing new (the pens, known).
