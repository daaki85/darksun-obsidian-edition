# 2026-12-06: S on a shop's screen shows the sell box (both games)

Daaki's ask: S at a merchant shut the shop; it should give the game's own sell box with the total offered.
Branch `claude/shop-s-sell-offer`. Never saved after a memory edit.

## Shattered Lands (Kalzith's shop, `selling-junk-user`, `openshop.sh`)

- S with Gerakis on show: `I'll give you 95$`, TAKE IT, LEAVE IT ([offer](img/2026-12-06-sell-sl-offer.png)).
- LEAVE IT: the box gone, the money 85 as before, the backpack untouched ([left](img/2026-12-06-sell-sl-leave.png)).
- S, TAKE IT: 9 things sold for 95, the dice log's line, the money 180, SOLD! under the figure, the backpack drawn
  anew ([sold](img/2026-12-06-sell-sl-sold.png)).
- S again: NOTHING TO SELL under the figure ([nothing](img/2026-12-06-sell-sl-nothing.png)). The game's message box
  (4D0h:2Ah) was tried first: it is gone at once, so the words go where the game says SOLD!.
- K'ratchek: 98$, 12 things, money 278. Items moved by hand after it and the game's own SELL (Bone Cahulaks, 6960)
  still work; Escape goes back to Kalzith's talk.
- No Loader (the dice log killed, over 5 s): S does nothing harmful (SELL_ASK waits 9 ticks, then returns).

Redraw found by trial: 1587h:2C8Dh (1) alone left the old backpack and money; 4265h's A7h drew frames only;
4265h's 25h (member) reloads the lists and draws the cells and items, then 6Bh the money, 70h the words.

## Wake of the Ravager (Notaku's shop, `ravager-after-ambush`, `ravdice.py`)

- Thy'rokh (nothing in the backpack): NOTHING TO SELL.
- A test edit to give Gerakis backpack gear: setting items' slots to 14/15 is NOT enough, they stay in the worn list
  (+08h) and S reads only the backpack's (+0Ch). `pickpocket.place(gd, member, item, cell)` inside
  `log._items_writable()` moves them properly (outside it RavDiceLog's read-only guest drops the writes silently).
- S with Gerakis on show: `I'll give you 42$` on the sequel's box ([offer](img/2026-12-06-sell-rav-offer.png)).
  LEAVE IT: nothing sold, money 5,000.
- S, TAKE IT: `Gerakis sells 2 things for 42 ceramic pieces: Bone Brigandine Armor x2 42`, money 5,042, SOLD!, the
  backpack empty ([sold](img/2026-12-06-sell-rav-sold.png)).
- S again: NOTHING TO SELL; Escape: Notaku's "Thank you, your business is appreciated."
  ([both](img/2026-12-06-sell-rav-nothing-escape.png)). No crash.
- Not done in the sequel: S with no Loader (same code shape as SL's, checked there).

## The vulture

The cooked vulture (object 0A4Ch, item type 60) has no weapon, armour or shield flag and no worn place, so
`sell.plain_gear` never counts it: S won't sell it.

## The memory on Dark Sun Recompiled, and the shorter SELL_ASK

Recompiled's Curse check (`tests/curse_memory.py`) had 16 B to spare with the SL helper before this change. The
first SELL_ASK grew DSCLOG by 320 B, and Recompiled's `build_image.py` then puts 20 more paragraphs of overlays below
the video memory (top of DOS 9816h -> 9802h): the Curse would fail. So SELL_ASK was made shorter (its waits and far
pointers in two small routines, the box's words 24 bytes: DSCLOG 48 B smaller than the first version), and Recompiled's
`UMB_WANT_SL` (680h) was found 1Ch paragraphs above what DSCLOG asks there (pool 2EFh + see-through 375h; the runtime's
upper memory is a bump allocator, no headers): at 66Ch the top of DOS is 9819h, 3 paragraphs ABOVE before this change.

Played again with the shorter DSCLOG (md5 704aeb3a) in Kalzith's shop: LEAVE IT, the offer, TAKE IT (85 -> 180, SOLD!,
the backpack redrawn), NOTHING TO SELL, Escape to the talk ([shots](img/2026-12-06-sell-sl-compact.png)).

## On Dark Sun Recompiled (Shattered Lands)

Built from these helpers (DSCLOG 704aeb3a, DSCLOG2 70038e4f), UMB_WANT_SL 66Ch; both lists converged clean in round
one (`entries/ds1o-704aeb3a`, `entries/ds2o-70038e4f`). `tests/curse_memory.py`: 2,112 B after the reserve (2,064
before this change; it needs 2,048).
- Classic view (`DS_WIDE=0`, `openshop.sh` works): the offer, LEAVE IT, TAKE IT (SOLD!, 180), NOTHING TO SELL
  ([shots](img/2026-12-06-sell-recomp-classic.png)). No "no function" in dsun.log.
- Wide view: `openshop.sh`'s map click misses (the wide map's places differ), so Kalzith by hand: the window made
  960x540, look pointer, his figure at 458,195, Talk at 493,237, 1, the boxes clicked at 500,90. The box over the wide
  inventory, TAKE IT at 330,240: SOLD!, the money and the backpack redrawn, then NOTHING TO SELL
  ([shots](img/2026-12-06-sell-recomp-wide.png)).
- Wake of the Ravager not played on the program: its SELL_ASK (C46B2h) is in the lifted functions.
