# The tunnel after the bend

In an initial test with the old bend pair and the new return script,
the party entered 22 at (14,94), left immediately by (14,96) and
returned through the Cliff arch at (103,21). Word 154 stayed at 1
and word 152 at 0. I stopped that run to restore the elemental.

## Restoring the bend

I rebuilt the disposable install with the original e03b7a83 Stone
record and trigger. I used pens-after-arena with active levels set
to 8 in the test slot, autosave and quick save off. A test step
from the pens took us to (56,53) on 22. The game was 320 by 240,
the scripts decoded, and the installed figure banks and SCMD
matched the new art. PT_NO_EDIT=1 and KEEP_HP=1 for the fights.

From (61,59) I stepped east twice. This time only the Earth
Elemental appeared, with 63 HP. The attack set bit 3 of word 152.
I used itemplus.py with +3 on 188, 183, 182 and 177 for this fight.
The party won in two rounds, 95 dealt, 29 taken. Cilla went down.
Gerakis finished it. The log showed 10,000 base XP.
I restored all four weapon plus bytes to zero.

I walked to (93,62) by (77,65) and (88,65). Camera (1336,888).
Look at (128,133), choose the lips (146,163) and Continue
(21,157). The halfling thanked us. The third reply on this
visit asked about going back. He warned us about the east fork.
I closed Continue, restored the walking pointer and went west.
The bend stayed quiet on the way back to (61,59).

## Return hunts

At (14,90) word 152 was 8 and 154 was 1. Out through (14,96)
to (103,24) on the Cliff, they became 40 and 0. The arch at
(103,21) put us at (14,94). Word 154 went to 1 and we got
two Wall-Walkers at 27 HP each. I left immediately and returned.
Word 154 stayed at 1, with the same two hunters (44 and 46).

I went up the west path to (32,39) and (36,43). I scrolled south
to camera (424,680), then took two steps east and two south.
They came at us at (38,45). I recorded the approach and attack
at 30 frames per second. Using Tab and Return with the original
weapons we won in two rounds, 65 dealt, 19 taken. Gerakis had
2 HP left. Each kill earned 1,500 base XP. Only the party
and the Old Watcher remained in the combatant list.

The broken column stopped a walk east from (36,52). I panned
south and walked via (36,55), (32,61), (26,65), (24,70), (16,77),
(12,84) and (14,90). Out through the threshold, word 154 fell
to 0. Back through the arch it rose to 1. The second eligible
roll also hit. Two fresh hunters stood at (36,53) and (39,50)
with 27 HP each. The elemental stayed dead. Neither roll was forced.

## The shore

Back outside, I set the clock to 14400 and walked via (99,27),
(95,35), (86,41) and (76,47) to (64,46). At camera (864,624)
I captured noon, set 54000 and captured 23:00 without moving.
Stepping off and back started the fight with eight 13 HP floaters.
I restored the clock to 1865 before stopping. No save was written.

Slot 1 uses its own palette with stock area 2 TILE 12 here.
The ten indices in that tile become three at night. Of its
256 pixels, 218 map to 209, 25 to 208 and 13 to 210.
The diagonal ripples are faint but remain visible.

Check area on 22 counted 31 records, 213 draw rows, 45 pictures
and 115,009 picture bytes after the shading change. See PR #1161
for the screenshots.

## Figure comparison

I counted a visible pixel as an edge if one of its four immediate
neighbors was transparent or outside the frame. In the south stance
the old wall-walker had 137 black edge pixels out of 208. The Dark
Spider had 285 of 402, but the Thri-kreen had 2 of 139, the Dune
Reaper 3 of 271 and the Slig none of 154. I changed the walker to
use the colour of the limb at its edge. The same 208 edge pixels
now include 67 in the dark brown used on the Thri-kreen and Dune
Reaper. None are black. I checked all 26 poses for each game
against its area palettes and ran the SL build again from the pens.
