# Midnight on the full day/night stack

Both games ran in DOSBox 0.74-3 from the same [reviewed #572 commit](https://github.com/daaki85/darksun-obsidian-edition/commit/b65022420bfa4676da54144b90da4ab00baba9a6). The Loader prepared disposable copies of the games. The clock fixture held midnight throughout. The item fixture equipped one carrier in each party, and camera and travel fixtures brought the original fires and NPCs into view. The screenshots are native game frames, cropped or enlarged with nearest-neighbour sampling.

## Three lights on one carrier

Read each strip from left to right. The first frame has no worn light. The next adds a torch in the left hand, then a lantern in the fifteenth square, then the Eternal Coin at the neck. Earlier items stay worn. The camera and carrier stay still. The native renderer reported one party light centre throughout the three lit frames, with successive torch, lantern and coin profiles. Their configured radii are 20, 29 and 40 game pixels.

![K’ratchek in the slave pens with no light, then torch, lantern and coin](img/2026-12-04-stack-sl8-radii.png)

Shattered Lands, slave pens. Watch the floor to K’ratchek’s right as the pool grows from warm torchlight to the coin’s wider, pale light. The centre stayed at screen (208, 144).

![Thy’rokh on a Tyr street with no light, then torch, lantern and coin](img/2026-12-04-stack-rav8-radii.png)

Wake of the Ravager, Tyr. The same sequence reaches progressively farther across the cobbles. The centre stayed at (160, 96).

![K’ratchek and Thy’rokh with a lantern under the girdle and a torch in the left hand](img/2026-12-04-stack-worn.png)

Shattered Lands on the left, Ravager on the right. These are the inventories at the lantern step. The torch occupies the hand and the lantern occupies the square below the girdle, slot byte 55.

## A fire and a neighbouring NPC

Each pair shows the same location with the source suppressed on the left and restored on the right. For the upper row the fixture toggled world-light rendering while leaving the flame or coal sprite in place. For the lower row it toggled only the selected NPC’s published light record.

![Pens brazier and the guard at (90, 28), each without and with its pool](img/2026-12-04-stack-sl8-sources.png)

Shattered Lands, slave pens. Above, light from the burning bowl (picture 870) reaches the wall behind it. Below, the guard at (90, 28), placement 110, lights up while his neighbours stay the same. His native centre at (112, 52) disappeared and returned. The other centre at (16, 77) remained. The guard comparison used a fresh Loader attachment at midnight after the first attachment showed no pool for him.

![Zorani’s live coals and the Tyr soldier at (94, 27), each without and with its pool](img/2026-12-04-stack-rav8-sources.png)

Wake of the Ravager. Above, Zorani’s live coals (region 3B, picture 2569) throw a small glow on the ground. Below, the Tyrian soldier at (94, 27), placement 296, lights the floor around him. His was the only native centre in view, at (120, 56).

## O and M on the street

Each strip shows three consecutive keypresses. O leaves the party and combat log on screen. M opens the overhead map. A second M returns to the street.

![Shattered Lands after O, M and M in the slave pens](img/2026-12-04-stack-sl8-map.png)

Shattered Lands, slave pens at midnight.

![Ravager after O, M and M on the Tyr street](img/2026-12-04-stack-rav8-map.png)

Wake of the Ravager, Tyr at midnight.

## The purse during an actual pick

The player selected Pick Pockets from the native Use menu, hovered over an NPC and clicked. In both games the helper’s armed byte changed from 2 after selecting the skill to 1 over the target and 0 after the pick. The left frame shows the purse on the target. The right frame shows the game’s outcome.

![Purse over Legcrusher and Gerakis’s pick result](img/2026-12-04-stack-sl8-pick.png)

Shattered Lands, slave pens. A thief-level fixture enabled the skill for Gerakis. He fumbled Legcrusher’s pockets and slipped away unnoticed.

![Purse over the Caravan Master and Ar’Anda’s pick result](img/2026-12-04-stack-rav8-pick.png)

Wake of the Ravager, Tyr. Ar’Anda used her own skill and lifted the remaining ceramic pieces from the Caravan Master.

## Combat log after an edge scroll

The left frame is before scrolling and the right frame is after moving the pointer to the right edge, letting the camera travel, then parking the pointer over the log. The panel stays in place. Neither game left a second pointer at the vacated edge or on the street.

![Slave pens before and after scrolling with the combat log open](img/2026-12-04-stack-sl8-scroll.png)

Shattered Lands. The camera moved from (1512, 240) to (1720, 224). The pick result stayed readable in the panel.

![Tyr street before and after scrolling with the combat log open](img/2026-12-04-stack-rav8-scroll.png)

Wake of the Ravager. The camera moved from (1080, 1280) to (1224, 1296). The log remained anchored as the street and wall moved underneath.
