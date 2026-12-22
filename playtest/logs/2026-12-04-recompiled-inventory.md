# Inventory and input in Recompiled, 4 December 2026

## Gerakis’s backpack

Daaki’s Windows recording shows the letters “FHZ” beside the fourth portrait throughout the inventory sequence. The following Linux comparisons used the pens inventory, with item 21 (Gerakis’s gythka) tracked in the game’s worn, held-weapon and backpack lists. The last backpack cell is slot 25. The earlier empty cell used in the second move is slot 17.

| Linux host and mod | Click to pick up and place | Mouse drag |
| --- | --- | --- |
| Recompiled 0.1.3 and mod 2.20.4 | Slot 10 to 25, then 25 to 17 | The item stayed in 17 |
| Recompiled 0.1.3 and obsidian-edition | Slot 10 to 25, then 25 to 17 | The item stayed in 17 |
| Held Recompiled #76 and mod #578 | Slot 25 accepted the item on a later click. At 960×720, picking it up removed it from the pack, and clicking 17 did not place it there. | The subsequent drag did not put it back in the pack |

A second replay at 960×720 reproduced the reported snap. Starting with item 21 in cell 17, click it, move across empty cell 14 with the button up, continue to 25, then click. The table records the item’s slot byte after each event (255 means on the pointer).

| Event | Released host and mod | Held #76 and #578 | With hover fix |
| --- | ---: | ---: | ---: |
| Click cell 17 | 255 | 255 | 255 |
| Move over cell 14 without clicking | 255 | 14 | 255 |
| Move over cell 25 without clicking | 255 | 14 | 255 |
| Click cell 25 | 25 | 14 | 25 |

Moving directly to empty cell 25 on the held build could place the item there before the click. The next click then picked it up again. This accounts for why clicks seemed to do nothing in the initial replay. The Linux inventory captures did not show “FHZ”.

The guest write trace puts the premature drop in the stock inventory event handler at 983E:2532. Four hover branches push a complete text pointer and jump to a shared NOP. The lantern label patch replaced that NOP with PUSH AX, leaving an extra word on the stack after a stock label. The fixed branches enter the status writer one byte later in both games. On the rebuilt Shattered Lands game the gythka stayed in slot 255 across both empty cells until the click placed it in 25.

![Gerakis’s gythka in the chosen last backpack cell after passing over the first one](../reviews/eternal-light-coin/gerakis-pack.png)

In Wake of the Ravager, Thy’Rakh’s right-hand gythka (item 9) likewise kept slot byte 255 when carried across the first empty cell in Tyr. Clicking the last cell set it to 25. A single press-drag-release from that last cell to 17 left the weapon in 25 in both corrected games, as on the released Shattered Lands baseline. Click to pick up and click again to place.

![Thy’Rakh’s gythka in the last backpack cell in Tyr](../reviews/eternal-light-coin/ravager-pack.png)

## The Trustee in the slave pens

On held Recompiled #76 with mod #578, loading Daaki’s slot 2 left the “Cilla! Get up here!” speech on screen. The dice log was attached. After dismissing the speech, the log printed “Trustee walks on (a walk saved halfway had left them standing)”. Thing 43, creature 20, moved from (1464, 984) to (1464, 1320) and resumed order 15. This checks the Loader’s write against the position in the running game.

## Keypad and shop

On Linux with the Recompiled input changes, physical keypad 1 selected the first numbered reply in Kalzith’s and Notaku’s conversations with Num Lock on. In both games the keypad digit appeared in a save name, and keypad Enter wrote a new slot 2 save. Kalzith’s conversation also advanced on keypad Enter.

At the slave pens’ “Enter the arena?” and Notaku’s “Are you willing to trade?”, keypad Enter and main Enter both left the Yes/No prompt on screen. In the pens, N dismissed it. The disposable SL run set arena-call flag 509. The Ravager fixture started Notaku’s stock trade question from his greeting. The game’s dialogue, Yes/No choices and input handler were used in both runs.

The shop replay records the crash on both Linux baselines and the trade screen opened from the same save after correcting the price formatter’s instruction decoding. [Kalzith’s shop replay](https://github.com/daaki85/darksun-recompiled/blob/codex/day-night-runtime-review/docs/playtest/kalzith-shop.md)
