# Grey Isles in DOSBox, 18 December 2026

I combined 82dfa43c with the heads of #1072 and #1085 in a disposable
checkout. The Loader sources at the integration commit matched the eventual
merge a03c38a4. I used private installations, disabled saves and made no
changes to the stock areas in place.

## Market and maze retest

The views below are the revised art at game size, day on the left and
23:00 on the right. The full galleries and combat GIFs later in this log
record the earlier art.

![Shattered Lands](../../reports/grey-isles-assets/live/sl-carvings.png)

![Wake of the Ravager](../../reports/grey-isles-assets/live/wr-carvings.png)

I repeated the doorway routes below with a smaller layout centred on
(60,50). The only two ETAB rows were the stalls at (894,763) and
(1040,763). Both live lists had six rows and both stall pictures matched.
I hid the panel with L and moved the pointer clear of the awnings.

The repeated fanged mask on the left and the fork on the right replace
the circular carvings. Each uses tiles 13–16 of its own set, laid in
reading order. The small eyes mark walls and the slashes mark the floor.
At 23:00 the night switch was on and the local lights switch off in both
games. The eyes, mask and cuts stayed visible. Wake kept the fruit
awning teal and the pottery awning red under the warm tint. I restored
1350 seconds in SL and 319 in Wake, then quit without saving.
The jars in the earlier run were decorative. No drinking water here.

## Original gallery runs

* Shattered Lands, pens-after-arena. In the private save I linked the exit
  at (106,19) to the return to area 2, then went right twice into 2 and up
  three times through the doorway to free area 1 (template 28).
* Wake, ravager-after-ambush. I linked the saved trigger in area 50 to
  the generated door at (74,83), went left twice and up four times into
  free area 53 (template 56).

Both doors targeted (60,50). I cleared the templates' objects, painted a
walkable strip and hid the log with L. The three views centre on columns
40, 60 and 80. Each has three bands with tiles 1–20 in order on rows
44, 48 and 52 and mostly floor variants between. The left view has
market, house and giant stonework. The middle has ruins, maze and tunnel.
The right has tribe, Druid and shore. The test used one destination
palette per game. Wake's market fabrics lose much of their colour and
the stone turns warmer. The maze marks are faint at night.

| Game | Day (08 and 10) | Night (23) | Change, slowed |
|---|---|---|---|
| Shattered Lands | [Day](../../reports/grey-isles-assets/live/sl-day.png) | [Night](../../reports/grey-isles-assets/live/sl-night.png) | [Reveal](../../reports/grey-isles-assets/live/sl-reveal.gif) |
| Wake | [Day](../../reports/grey-isles-assets/live/wr-day.png) | [Night](../../reports/grey-isles-assets/live/wr-night.png) | [Reveal](../../reports/grey-isles-assets/live/wr-reveal.gif) |

## What loaded

Both live lists had 35 rows on arrival, including four party members.
I walked west and east before comparing the picture numbers. Fourteen
offscreen rows initially had no resolved picture. After the walk the
picture counts matched all 31 ETAB rows in each game, with no extras.

* 23 scenery pieces. Both stalls, skimmer, jars, crate, bed, table, chest
  and strongbox in the west. Obelisk, both rubble states and three pairs
  of fixtures in the middle. Both huts, totem, drying rack and standing
  stones in the east. No usable water or waterskins seen.
* Four figures. The ruler and giant flank the obelisk. The guard and
  disguised ruler stand near the entrance.
* Four test-only static figures below the huts. I applied the shipped
  300/Warrior walk layers to the matching body in the private build.
  From left to right they wear Grey's Scale and floater hide, then carry
  the harpoon and staff. This exercises the appearance of one pose.
  Inventory equipping and changing outfits remain untested.

I set the hour in memory with gameclock and ravclock. At 23 both night
and world light switches read 1. The brazier (8100) and pit (8101)
cast warm light and the orb (8102) cast cool light. Their live profile
and offset pairs were (1,8), (1,9) and (3,5). Only those three emitted
light. The matching unlit objects to the left stayed dark. By day both
switches and all three profile pairs were zero. I restored the original
clock readings (1540 and 488 seconds) before stopping. I repeated the
SL entry to record the change and restored its clock to 1340. No saves made.

## Talking and fighting

[Dialogue captures](../../reports/grey-isles-assets/live/dialogue.png)
show the guard and Dirssa in each game. In Look mode I chose the lips.
The guard used installed portrait 34 in SL and the Isles captain in Wake.
Dirssa needed Continue in SL. Both games showed the ruler's face above
"You found my maze." Choosing "Show yourself!" and returning to Walk
started combat. The live count stayed at 35 and just one picture changed,
5000 to 5004 in SL and 5016 to 5020 in Wake. Those final numbers match
the crowned figure already on the map. The change is quick. The GIFs
hold the start and finish for comparison.
