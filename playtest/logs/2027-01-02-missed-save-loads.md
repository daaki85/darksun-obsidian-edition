# A missed load with a clock on the hour

The rest of mod issue 2122, from Codex's review of #2110. On Dark Sun Recompiled 0.3.9, both games in the small window, after [round 5](2027-01-02-round-five-faults.md).
The dice log stopped with SIGSTOP as the second save loads: 6 seconds in Wake, 14 in Shattered Lands. The second save's clock was changed in its file (SAVE chunk
40 in Wake, 39 in Shattered Lands), so that by the clock alone the load looks like a road or a wait. Its file was dated an hour back.

| Saves | The second save's clock | Before | With the fix |
|---|---|---|---|
| Wake, the Crypt then Cosmos | 8 hours and a minute ahead | Ashara +1,051,760 XP (+95,614 bonus), and bonuses for the other three | the save's 1,820,712 / 886,586 / 2,413,502 / 1,150,437, no line |
| Wake, the same | 5 seconds past an hour | the same bonuses | the same as above |
| Shattered Lands, `pens-after-arena` then `pens-after-scar` | 24 hours and a minute ahead | Gerakis +1,510 XP (+137 bonus), level-up and hit point lines | the save's 8,806 / 4,091 / 5,806 / 4,091, no XP or level line |

What must stay, in Wake: with the log stopped, 10,000 XP and eight hours were written into the running game, which no save has. All four got their bonus (Ashara +11,000).

Not played: Shattered Lands on the hour, a load in a fight, and one whose map's reading was seen. `test_a_missed_load_told_by_its_file` has the last two.

What it still can't tell: a save deleted or written over in the same seconds, or dated less than 3 seconds before the Loader's last look.

For a test the save must be older than the log's last look: `touch -d "1 hour ago"` after copying it in.
No water seen: no new area.
