# What a click in a shop buys (2026-12-30)

Under test: `claude/shop-shelf-order` on `claude/release-3-0-5` (0608ce58f), DSCLOG2 4f56de5e, and Recompiled built with it. Found while a line for purchases was
tried in the log. The price paid, the thing on the pointer and the trader's list were read from memory. Money was given in memory, and nothing was saved.

| Game and step | Before the fix | With it |
| --- | --- | --- |
| Shattered Lands, `selling-junk-celgor`, Celgor's shop left open for some seconds, a click on the cloak for 24 | a scroll worth 3,000 | the cloak |
| The Leather Inixhide +1 sold for 3,600, then a click on a scroll for 9,000 | the Inixhide, worth 6,000 | the scroll clicked, in DOSBox and on Recompiled |
| Wake of the Ravager, `ravager-after-ambush`, the ranged-weapon stall: the Obsidian Chatchka +1 sold for 972, then a click on the arrows +1 for 1,512 | the plain staff sling, worth 2 | the arrows, in DOSBox and on Recompiled |
| The chatchka bought back from the shelf's second page | not tried | the chatchka, for 1,890 (DOSBox) |

Recompiled met no missing function in either play. The sale and the click are the changed code; no fight or rest was played on this build.

## Why

- The shop makes its shelf as it opens. A click takes the price from there, then lists the trader's things again and hands over the one at the same place.
- The mod put a magical item sold first in the trader's list: `buyback.to_pack` in Shattered Lands, DSCLOG2's `SELL_KEEP` in the sequel. All the others moved on by one. It goes last now.
- Celgor's gear is mended while he is near (`pickpocket.mend_npc_lists`). The shop writes 1, 2, 3 into its goods' slot bytes, so they looked like things he wore, and the
  mend moved them between his lists. It leaves an open shop alone now.
- 3.0.4 has the same code. That was read, not played.

## Getting there in Wake

From `ravager-after-ambush`: `ravgo.py x 1200 y 1170 x 800 y 1193 x 560 y 1141 x 537` (y 1185 if the wall at x 1143 stops it). Two right-clicks bring the eye.
Click the seller in purple, then 1. On Recompiled press H if the view stays behind.
