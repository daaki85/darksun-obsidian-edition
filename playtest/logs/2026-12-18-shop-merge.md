# 18 December 2026 · Shop prices after the round 7 merge

DOSBox ran the Loader from #1101 (88006d4e) merged with 7001d8cb.
I repeated both routes after merging a33a0579. The results were identical.
The screenshots below are from the second run.

The guard gave the party the Fear Device and 35 ceramics. Both shops
refused the device and charged exactly 23 for the Taint Cure.

| Game | Opening balance | After Sell | After buying | Screens |
| --- | ---: | ---: | ---: | --- |
| Shattered Lands | 35 | 35 | 12 | [Price](../../reports/round-7/shop-check/sl-shop.png) · [Refusal](../../reports/round-7/shop-check/sl-sell.png) · [Purchase](../../reports/round-7/shop-check/sl-offer.png) |
| Wake of the Ravager | 5,035 | 5,035 | 5,012 | [Price](../../reports/round-7/shop-check/wotr-shop.png) · [Refusal](../../reports/round-7/shop-check/wotr-sell.png) · [Purchase](../../reports/round-7/shop-check/wotr-offer.png) |

## Repeat the check

1. Copy [SL](../../reports/round-7/sl-use.json) or
   [Wake](../../reports/round-7/wr-use.json) into an isolated game setup.
   Make the raider peaceful and remove his loot. Clear blocking at
   columns 53–62, rows 49–53. Place a matriarch at pixel (920,856) as
   a merchant. Add only the cure and use **Set price** to enter 23.
   Leave the cure's item value at 1. The guard and matriarch use the
   [book profiles](../../reports/grey-isles-stats/README.md) from
   AD&D 2e *Dune Trader* p. 95 and *City-State of Tyr* p. 26.
2. Start from fresh-sl or fresh-wotr before receiving the device.
   In SL use the test shortcut from area 41 to area 2 at column 106,
   rows 19–23, arriving at (61,60). Go north through the door at row
   57 to area 1. In Wake go west and then north through Tyr's door at
   row 83 to area 53. Both doors lead to (60,50).
3. If the log is visible, hide it with L. Look at the guard at (920,808), talk and
   choose “Thank you.” Talk to the matriarch to the south. With Gerakis
   or Thy'rokh selected, press S twice. Both logs reported no plain
   gear to sell. Pick up the device and click Sell. Both shops displayed
   “I COULDN'T SELL THAT” and left the device on the pointer.
4. Put the device back and click the bottle. Both screens showed
   “SOLD!” immediately. Put the cure beside the device, leave the
   shop and quicksave. No memory edits were used.

In both built object files the value word at +6 was 9999 for device
4601, 1 for cure 4603 and 23 for the copy in merchant 20008's pack.
The water crate is at (65,50) in both layouts. The shop had no water,
jugs or waterskins.
