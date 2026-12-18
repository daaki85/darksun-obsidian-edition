# Wall of Ash in Tyr

Preserver 20, spell 114 alone added, temporary combat edits on a fresh copy, saves disabled.

I ran [the high spells script](files/2026-12-17-ravager-stock-high-spells-run.sh) with LIST=114 and 20,6,7.
The running DSCLOG2 tables matched the build in ravtail.py. I gave Draxans 21, 23, 26 and 27 effect 69,
set `ravmem.py wslots=0:10:3` and pressed LEVEL three times. LEVEL 10 had just the one icon.

## First run

I clicked near (155,80) and then (156,45). Thy'rokh saved against 70 damage. On Ar'Anda's next turn
USE reopened at LEVEL 10. I cast from (106,90) to (226,74) across the street. Terrannus and Gerakis
saved against 35 and 67 damage. Both walls persisted into round three.

The first build refreshed the rectangle enclosing the walls. With two walls up a stale pointer remained
after aiming. Even though the frame counter advanced, only a 26×19 patch of the 640×480 window changed
between grabs on Gerakis's turn. Requesting a map refresh through the helper's view_redraw word
restored movement across both walls.

## Repeat with the map refresh

I rebuilt DSCLOG2 to request that refresh every four BIOS ticks while ash is visible and checked the
running tables again. At 35,000 cycles I cast beside the party from (182,94) to (201,44). Six grabs
showed flakes shifting over the bank, with the first and last frames matching after a cycle.

For the second wall I started at (70,73). I got NO LINE OF SIGHT toward (158,78), then a valid cast at
(128,99). One level 10 slot remained. The fight ended in round three. I dismissed the experience
message with Space and shrank the log with its minus button. Both walls still moved. Comparing the
six grabs again showed changes across 274×190 pixels of the window and a return to the first frame.

The images show the full 320×200 game screen. Click either for a 3× enlargement.

[![Beside the party](files/2026-12-17-ravager-ash-party-1x.png)](files/2026-12-17-ravager-ash-party-3x.png)
[![Across the street](files/2026-12-17-ravager-ash-street-1x.png)](files/2026-12-17-ravager-ash-street-3x.png)
