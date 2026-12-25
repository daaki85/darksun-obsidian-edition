# 2026-12-25: the faults of Wake of the Ravager found against Crimson Sands, played

DOSBox 0.74, `ravager-after-ambush` and a new game (`ravstart.sh`), the Loader's copy, a folder of its own (`rav` copied). All item
and hit point edits in memory, nothing saved.

| Fault (file offset in the 1.10 program) | Seen |
|---|---|
| A missile's picture (8FD43h) | Gerakis, a bow, a Draxan nearly straight above him: the arrow lay left to right. With `shot_facing` it points up ([picture](img/2026-12-25-ravager-arrow-before-after.png)) |
| A new half-elf druid and preserver (6C303h) | The creation screen: classes 2, 5, 0, XP 40,000, levels 6, 6, 1 (the patches left out by `RAV_SKIP`); 7, 6, 0 with them. Dark Sun Recompiled (preserver first): 6, 7, 0, XP 40,000 |
| SPLIT with a full backpack (753A7h) | Without the fix nothing seen, the 10 arrows on the pointer kept, three presses; the game reads the word 259 cells into a table of 26. With `split_no_room` three presses are refused: 10 on the pointer, 10 in the pack |
| Buying with every backpack full (909F5h) | Paid 300, the thing on the pointer; still there after the shop and the talk. No refusal found that a player can meet |
| Losing a level (95D45h) | Not played: a spell can't be aimed at a member (INVALID TARGET), and no creature casts the two drains |

## Learned

- **On Dark Sun Recompiled no arrow is seen in flight at all** (Wake, this branch's build, the wide view on and with `DS_WIDE=0`; a 60 a
  second grab shows the bow drawn, then nothing between him and his target). Read, not measured: the flight's loop (8EC58h) has no
  timer, so it is over between two pictures. The turned picture could therefore not be seen there. Shattered Lands not looked at.
- **To shoot on Recompiled, or in any window**: a right-click brings the bow pointer; with the walk arrow the same click walks the
  archer up to the foe and he strikes.
- **A pack filled in memory must go through the game's free lists** (`ring.FREE_ITEMS`, `pickpocket.give`): records written into
  items that only look free (their number 0) were handed out again by the game, and the pack's list ran in a circle.
- **The flight of an arrow** lasts three or four frames of a 60 a second grab: `ffmpeg -f x11grab`, the press in the middle.
- **The arrow keys' walk** to Notaku's stall (Up y 1224, Left x 296, Up y 936) takes about a minute.

Water: none new.

## Shots seen in flight on Dark Sun Recompiled (its pull request 374), the same evening

The builds are the mod's (this branch) with and without the fix; films of 60 frames a second, looked at frame by frame.

| Shot | Before | With the fix |
| --- | --- | --- |
| Gerakis's arrow, Wake's Tyr ambush, wide view | Bow drawn, then the hit, nothing between | Seen the whole way, pointing where it flies |
| The same in 4:3 (`DS_WIDE=0`) | Nothing between | Seen |
| Gerakis's chatkcha (`ravsetitem.py 14 733:15:2`), wide view | Not filmed | Seen, turning, 43 damage |
| Magic Missile, Shattered Lands' fountain ambush, wide view | The ball at Lex's hands, then 25 damage | The bolt crosses |
| The guards' arrows there, wide view | Not filmed | Seen |

SPLIT with a full pack in Wake on Recompiled: 20 split into 10 and 10, the next three presses refused, nothing lost.

- **Why none was seen**: the flight (Wake 8EC58h, Shattered Lands 81ED5h) steps 4 pixels with no timer, so it ran between two
  pictures; the wide view also looks at the game's screen again only after 60 ms of quiet. The fix gives a step 2 ms.
- **A thrown weapon reaches 9 squares**: the pointer stays barred on a foe 10 off. Aim the pointer's TIP at the figure; the
  picture beside it hides what it points at.
- **The pointer near the window's top or side scrolls the map**: take a new grab before each aim.
- **A spell's target that stays solid black during the cast is the game's own drawing**, in DOSBox as on Recompiled (Shattered
  Lands, Magic Missile at the Templar beside the party). While you aim, the game blinks the figure under the pointer
  (1E126h, its state DS:0BCDh). At the cast it flips that mark three times more, so the figure ends in the opposite state:
  clicked black it is in color (five DOSBox casts), clicked in color it stays black till something redraws it (one), a scrap
  on the head longest. A comparison of a blinking thing needs a click in both halves of the blink.
- **Seen once in about eight shots, not looked into**: a dark square of 16 pixels at the name box's corner after a hit.

Water: none new.
