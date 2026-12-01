# 2026-12-01: a purse on the pointer while a pick is ready

**Under test:** branch `claude/pickpocket-purse-pointer` (on obsidian-edition after #536 and #537). The user's ask:
"can we make it so the mouse icon carries the pick pocket icon when a player pick pockets?"

**Set-up:** SL from `pens-after-arena` (`thief.py 0 9`: memory only, nothing saved); the sequel from
`ravager-after-ambush` (`RAV_NO_SAVES=1 ravdice.py`). The DOSBox lock held.

## How it is made

- The pointer over someone in the talk mode is the game's boxed face, ICON 6007 (SL; the sequel's 19107, SL's own
  face there with Shattered Lands' interface on), chosen in the routine that picks the talk pointer: SL 1D757h
  `mov si,1777h`, the sequel's 20586h `mov si,4AA3h`. Over nobody: the red ring (6008, 19108), left as it is.
- The Loader adds ICON 6011 (SL) and 19123 (the sequel: after ravui, from the face the copy shows): the face's
  frame with a purse in its window (`icons.pick_pointer`), in colours every region's palette has as the
  interface's does (SL's as they are, the sequel's the nearest of `ravitems.stable_colours`). The game's picture
  loader takes any ICON number ([icons](img/2026-12-01-purse-pointer-icons.png)).
- DSCLOG's PP_POINTER (site NS_IMAGE+144) and DSCLOG2's (site 127, free till now) give the purse's number while
  `pp_armed` is set, else the face's.

## Results

- SL: armed, over Legcrusher the purse shows; the pick then rolled and lifted 29 coins; `pp_armed` 0 after, the
  face back ([picture](img/2026-12-01-purse-pointer-sl.png)). The figure under the pointer blinks black now and
  then in the talk mode: the game's own (it does with the look pointer after USE and Escape too).
- The sequel: armed, over the Caravan Master the purse shows ([picture](img/2026-12-01-purse-pointer-rav.png)); a
  right click disarmed (`pp_armed` 0).' A pick made with it on, earlier in the day: "Ar'Anda fumbles Caravan Master's pockets, but
  slips away unnoticed" (the dice's failure, as the game words it).

**Room:** DSCLOG +16 bytes (1,216 past the margin after #539), DSCLOG2 +16 (2,128).

## Learned for the guide

- The sequel's window is 640x480 in DOSBox: crop at twice the game's x and 2.4 times its y.

## Water

No new area.
