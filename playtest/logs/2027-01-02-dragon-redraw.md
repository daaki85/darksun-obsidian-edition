# The Obsidian dragon

Using private test maps, no original import installed. Save and quick save disabled. No campaign edits.
From pens-after-arena, use startat.py 98 61 61 to reach an open copy of area 2 with the new figure at (65, 60). From ravager-roost, use startat.py --rav 91 22 70 to see it at (26, 69) on a copy of area 50.

## Shattered Lands

Used `{"art":"obsidian/dragon"}` at (1048, 968), fill 1, open ground and a hostile actor on area 98. The pens loaded at 320 by 240. All 126 vectors were at their handlers. SEGOBJEX held the new base and movement script at 6502 and combat bank at 6503, all identical to the expected data.

The party arrived at (984, 984) and the fight opened. Hid the log and moved the pointer away. Cilla had the turn, fight_on 1, turn 3. The profile, hands and feet were clear beside the party.

Ran `figfilm.py --every record DIR 28`, then `figfilm.py check DIR Dragon=green-dragon`. The recorder printed a capture warning at startup and delivered all 1,680 grabs. Frames 0 to 25 each scored 1.00 within the tool's colour tolerance. The tool requests the poses directly, including recoil and fall. Ordinary deaths still use the games' effects. Hit points and PSP were temporary in memory.

## Wake of the Ravager

Loaded the Roost at 640 by 480. The helper and five tables matched the build. OBJEX2 held the expected pictures and script at 6502. The party arrived at (360, 1128) on 5Bh. The dragon faced forward east of the path, clear of the party and the buildings. This check covered the standing figure and the built data. The combat film covers Shattered Lands.

Each game uses 31 distinct palette entries for these pictures. All were constant across the 32 Shattered Lands and 19 Wake area palettes checked and outside the cycling ranges. Neither test placement had visible water, jugs or waterskins. Barrels lay to the west in Wake. Closed both test sessions without saving.
