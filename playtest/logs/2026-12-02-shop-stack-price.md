# A stack sold offered at its total, both games; a big stack bought charged in full (2026-12-02)

Under test: branch `claude/shop-stack-price`. The Preserver Engine's find (OpenDS issue #33): selling a stack,
the shop's offer showed one item's price, and TAKE IT paid the price times the count; buying in Shattered Lands,
the price times the count was worked out in a word, so a total past 65,535 was charged what was left of it.
Fix: DSCLOG's SELL_COUNT (83CE8h) and DSCLOG2's site 249 (90F83h) make the offer the stack's total (and the count
paid for 1); SL's charge `mul bx` into EAX (838ACh, 838C1h) and its price under an item `%u$` (DS:2EF8h).

## Shattered Lands (`selling-junk-user`, `openshop.sh`)

- Gerakis's Wooden Arrows (item 198, 24 of them, slot 19: the pack's bottom left cell at 193,116) made price 10
  in memory (never saved): the mod's 60% is 6 each.
- Picked up, SELL: **"I'll give you 144$"** (6 x 24; [picture](img/2026-12-02-sl-stack-offer.png)); TAKE IT:
  SOLD!, the money **85$ -> 229$** (+144). Before the fix the offer read 6$ and paid 144.
- Buying (the save loaded again): Kalzith's Leather Cloak (item 203) made arrows in memory (`setitem.py 203 62`,
  count byte 24, price 9000) and the money 300,085 (`gd.add_money`): the list shows **19392$** under it (216,000
  in 16 bits: the price shown stays a word, `%u$` now so never below 0), and a click on it (254,136) charged
  **216,000** (300,085 -> 84,085). The game's own sum charged 19,392.
- Codex's review then found the price under the item still a word (19392$ for 216,000, in both games): with
  PRICE_LINE the list shows **216000$** ([picture](img/2026-12-02-sl-stack-list.png)), the other prices as
  before (1$, 9000$, 5000$, 6000$), and the click charged 216,000 again (300,085 -> 84,085).

## Wake of the Ravager (`ravager-after-ambush`, Notaku's stall)

- The walk: [the walk helper](files/2026-11-25-ravager-shops-tab-join-walk.py) Up y 1224, Left x 296, Up y 936;
  the eye (two right clicks), Notaku at game 160,14, the Look box's first button (180,66), keys 3, 1, 3, 2.
- Gerakis's item 12 made a stack in memory: type 6 (one of the sequel's stacking types, its +0Bh bit 2: 6, 14, 23,
  36, 38, 43, 70, 88, 96, 99, 151, 153, 154, 157-159, 162, 170, 173, 175, 176, 183, 184, 186, 189-192, 195, 198),
  count 20, price 50, slot 14. His portrait (27,165), the pack's first cell (196,27), SELL (292,64): **"I'll give
  you 1000$"** ([picture](img/2026-12-02-ravager-stack-offer.png)); TAKE IT (145,92): SOLD!, **5,000 -> 6,000**.
  Notaku's Gloves of the stack type (item 119, type 6, count 6 at 650) made count 24 at 9000 in memory before
  the talk: his list's second page (MORE at 272,164, not 254: the button's middle) shows **216000$** under
  them ([picture](img/2026-12-02-ravager-stack-list.png)); the game's own showed 19392$. The other prices
  as the shops log has them (300, 250, 175, 45000, 15000, 25000; 6000, 300, 9000, 5000).
  No dice log attached (`ravdice.py` not run), so the helper's rules words were 0 and the price was the game's
  50, not the mod's 60%: the fix doesn't depend on the rules.

## After Codex's second review (not replayed)

The sequel's list added the shopkeeper's flat markup (370h:36h, 914A5h) once to a stack's total, where
the purchase marks up one item and pays it times the count: 24 at 9,000 with +10 listed 216,010 and
charged 216,240. The list now marks up one item and `shelf_price` multiplies it by the count, so it shows
216,240. Checked by the emulated test (`test_ravsellcount.py`, `test_price_line`) on the helper's code
with the game's row and item tables laid out as the list reads them; Notaku's markup is 0, so the play
above (216000$) reads the same either way.

## Learned

- The sequel's rules words stay 0 until the dice log (`ravdice.py`) attaches: `ravshop.py helper` shows them. A
  shop test without it runs the game's prices.
- SL's shop list: the third row's left item is clicked at 254,136 (its price under it at y 151).
- The sequel's MORE in Notaku's shop is pressed at 272,164 (254,164, the guide's, missed in this play).
