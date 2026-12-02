# Carrier lighting and interiors in both games

Ran the patched games on private installations with quick save and autosave off. No game was saved. The test Loader supplied noon, dusk and midnight to the lighting calculation while the game continued on its own clock. Test lights came from the prepared object records and were equipped in free slots in memory. The normal Loader polled equipment and the DOS helpers drew the results.

| Scene | Noon, 18:00 and midnight |
|---|---|
| Shattered Lands, down the grate in the sewers | [Three views](../reviews/carrier-lighting/sl-interior.png) |
| Ravager, Ptar’s cave | [Three views](../reviews/carrier-lighting/ptar-interior.png) |
| Ravager, Uhubito’s caravan office in Tyr | [Three views](../reviews/carrier-lighting/tyr-interior.png) |

In the sewers, loaded `sewers-entry` and walked with Balthbeorn’s torch. In the slave pens, loaded `fountain-user`, dismissed Pehtucl’s speech and equipped Lex with a lantern during the ambush. In Ravager, used Reyhan’s travel fixture to reach the forest, walked up to the cave mouth and answered Yes to “Use the tunnel?”. The interior classification changed at the cave entrance. Ar’Anda wore the Eternal Coin. In Tyr, walked Thy’rokh from the street into Uhubito’s caravan office and back outside. At midnight the street was blue, the office warm, and the torch followed Thy’rokh back out. Notaku’s open market stall is outdoors.

[Lantern in the fountain fight, coin in the cave, torch at the caravan office](../reviews/carrier-lighting/carriers.png)

In Ravager’s opening ambush, Thy’rokh’s torch lit the street around him while the other three characters were off screen. Ending his turn moved the camera back to the party. On her turn Ar’Anda walked with her lantern from world (1184, 1459) to (1186, 1410). The light moved with her, leaving her companions behind. Ar’Anda also wore the coin during this check. The lantern was the stronger of her two sources.

[Two turns and the moving lantern in Ravager](../reviews/carrier-lighting/ravager-combat.png)

## Walking cost

DOSBox 0.74, dynamic core, 35,000 cycles, steady pace enabled. Each row compares the night tint alone with the same tint and one equipped torch. The Shattered Lands test clicked between two targets in the sewer corridor for 15 seconds per pass. The Ravager test walked Thy’rokh north and south along the street at Uhubito’s for 20 seconds per pass, measuring his own map record. Compilation and tests were also running on the host. These are individual runs.

| Game | Displayed frames/s without / with torch | Map units/s while walking without / with torch |
|---|---|---|
| Shattered Lands | 16.3 / 16.1 | 126 / 106 |
| Wake of the Ravager | 19.7 / 15.6 | 59 / 58 |

An earlier Shattered Lands build measured 12.1 / 8.2 displayed frames/s using individual VGA reads and writes on lit rows. The measured build above groups four bytes of a VGA plane in each read and write. The helper keeps its palette tables and scratch space in upper memory.

## USE screen transition

Opened and closed USE at midnight in the Shattered Lands sewers under DOSBox 0.74 and DOSBox-X 2025.02.01. Recorded two seconds of each transition with X11 capture and compared the top 18 display rows with the settled map. In each recording the USE bar gave way directly to the tinted map. About 0.3% of those pixels differed between the first map frame and the settled frame. Neither recording showed the day-coloured strip seen in the earlier Fireball capture. This check covers dismissing USE with Escape.

## Eternal Coin at midnight

Thy’rokh wore the coin on an open street in Tyr. Ar’Anda wore it inside Ptar’s cave after entering through the Roost tunnel. The wearer is near the centre of each view and carries the only active light. Each comparison shows the ambient map on the left and the coin on the right at the same visual hour and camera position. The detail panels enlarge the original pixels twofold. In the cave the red ground stays dark while the lighter pixels around Ar’Anda pick up the cold colour.

[Tyr street comparison](../reviews/carrier-lighting/coin-tyr.png) · [Ptar’s cave comparison](../reviews/carrier-lighting/coin-ptar.png)

## Ravager torch profile

Both games already grouped four VGA plane bytes per read and write. In Tyr the sequel also searched an 875-entry draw list for the party on each redraw, rebuilt the light mask for each affected row on each plane, and enlarged the native damage rectangle even for unrelated moving figures. Ravager now looks up the four party slots through their map records, checks each entry’s identity, and extends damage for moving carriers. For one visible source it reuses a palette-selection pattern while the item type stays the same. Overlapping lights still use the shared renderer.

The instruction counts below measure the native tint hook under Unicorn with one centred torch, 875 draw entries, and a warm pattern cache. All three original and revised torch outputs matched pixel for pixel. The counts exclude the game's own drawing of the affected rectangle.

| Redraw in pixels | Ambient only | Original torch | Revised torch |
|---|---:|---:|---:|
| 64 × 40 | 11,554 | 94,110 | 22,246 |
| 176 × 98 | 63,466 | 229,134 | 96,928 |
| 320 × 200 | 222,754 | 442,782 | 275,338 |

For the revised build, Thy’rokh walked north and south on the Tyr street from the after-ambush save. DOSBox 0.74 ran at 35,000 cycles with steady pace enabled and the visual clock held at midnight. Across six interleaved 16-second walks the ambient-only rates were 18.0, 18.3 and 18.6 displayed frames/s. With one torch they were 16.7, 17.2 and 17.4. The medians were **18.3 and 17.2** (6.0% lower with the torch). The original 21% and the Shattered Lands 1.2% figures above came from individual runs. The sequel still has more overhead than the Shattered Lands reference.

A mixed indoor/outdoor view would need to select the ambient palette at roof boundaries within a redraw. The existing leader-square lookup runs once for the whole view. A per-square version would also need a rule for tall sprites crossing a boundary. Its cost on a busy Tyr street is unmeasured.
