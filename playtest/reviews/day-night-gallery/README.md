# Day and night in Dark Sun

A tour for Daaki on draft [#556](https://github.com/daaki85/darksun-obsidian-edition/pull/556). Shattered Lands comes first at each stop, followed by Wake of the Ravager.

These are DOSBox captures of the two games started with the Loader at `ecaf09d5`. The clock fixture supplies the indicated hour to the lighting and fuel logic. It leaves the games in control of movement, combat, trades and inventory. Stills use square pixels at 3× except for the labelled detail crops. The 2× GIFs were sampled at 12 frames per second.

Travel fixtures brought the party to Gedron and to the Serf. The games loaded their own maps and traders. The fixture gave Gerakis 100 coins before he visited Melkor. Other fixtures supplied equipment for the comparisons and spell slots for the Fireball casts. The two shop GIFs join excerpts from each uninterrupted visit.

Some GIFs contain a brief full-screen flash. It also appears in lossless captures of the DOSBox window before GIF encoding. In ten-second comparisons of the same scenes, the flash appeared with Day and night on during movement in the slave pens and while standing still in Tyr. Neither scene flashed with the switch off. These checks establish what this DOSBox build displays. The cause in the rendering code is still open.

## 1. A day on the street

![Watch the same street move through noon, dusk, midnight and dawn.](sl-day-passing.gif)

*Shattered Lands · slave pens · 08:00 → 12:00 → 18:00 → 00:00 → 06:00 → 08:00 (clock fixture). Watch the same street move through noon, dusk, midnight and dawn.*

![Watch the same street move through noon, dusk, midnight and dawn.](rav-day-passing.gif)

*Wake of the Ravager · Tyr · 08:00 → 12:00 → 18:00 → 00:00 → 06:00 → 08:00 (clock fixture). Watch the same street move through noon, dusk, midnight and dawn.*

## 2. Noon beside midnight

<img src="sl-noon.png" width="48%" alt="Daylight on the street."> <img src="sl-midnight.png" width="48%" alt="The same camera position under the midnight sky.">

*Shattered Lands · slave pens · 12:00 (clock fixture). Daylight on the street.*

*Shattered Lands · slave pens · 00:00 (clock fixture). The same camera position under the midnight sky.*

<img src="rav-noon.png" width="48%" alt="Daylight on the street."> <img src="rav-midnight.png" width="48%" alt="The same camera position under the midnight sky.">

*Wake of the Ravager · Tyr · 12:00 (clock fixture). Daylight on the street.*

*Wake of the Ravager · Tyr · 00:00 (clock fixture). The same camera position under the midnight sky.*

## 3. The interface after dark

![The combat log frame stays bright over the dark street.](sl-panel.png)

*Shattered Lands · slave pens · 00:00 (clock fixture). The combat log frame stays bright over the dark street.*

![The portraits, inventory menu and bottom controls retain their normal colours.](sl-menu.png)

*Shattered Lands · slave pens · 00:00 (clock fixture). The portraits, inventory menu and bottom controls retain their normal colours.*

![The combat log and turn panel remain legible over the dark battlefield.](ravfight-panel.png)

*Wake of the Ravager · Tyr, Draxan ambush · 00:00 (clock fixture). The combat log and turn panel remain legible over the dark battlefield.*

![The portrait column, lower controls and inventory still use the interface palette.](ravtransfer-transfer-slot.png)

*Wake of the Ravager · Tyr, Draxan ambush · 00:00 (clock fixture). The portrait column, lower controls and inventory still use the interface palette.*

## 4. Walking with a torch

![Follow the warm pool as the party changes direction.](sl-torch-walk.gif)

*Shattered Lands · slave pens · 00:00 (clock fixture). Follow the warm pool as the party changes direction.*

![Follow the warm pool as the party changes direction.](rav-torch-walk.gif)

*Wake of the Ravager · Tyr · 00:00 (clock fixture). Follow the warm pool as the party changes direction.*

## 5. Three lights at the same hour

These captures show the original radii in #556. The [follow-up comparison](../../../reports/light-sources/README.md#the-three-carried-lights) shows the wider Eternal Coin and smaller torch.

<img src="sl-torch.png" width="32%" alt="Torch in hand, with a warm pool around the carrier."> <img src="sl-lantern.png" width="32%" alt="Hooded lantern in the new square. Compare its reach with the torch."> <img src="sl-coin.png" width="32%" alt="Eternal Coin at the neck. Look close to the wearer for its small, cool blue-white light.">

*Shattered Lands · slave pens · 00:00 (clock fixture). Torch in hand, with a warm pool around the carrier.*

*Shattered Lands · slave pens · 00:00 (clock fixture). Hooded lantern in the new square. Compare its reach with the torch.*

*Shattered Lands · slave pens · 00:00 (clock fixture). Eternal Coin at the neck. Look close to the wearer for its small, cool blue-white light.*

<img src="rav-torch.png" width="32%" alt="Torch in hand, with a warm pool around the carrier."> <img src="rav-lantern.png" width="32%" alt="Hooded lantern in the new square. Compare its reach with the torch."> <img src="rav-coin.png" width="32%" alt="Eternal Coin at the neck. Look close to the wearer for its small, cool blue-white light.">

*Wake of the Ravager · Tyr · 00:00 (clock fixture). Torch in hand, with a warm pool around the carrier.*

*Wake of the Ravager · Tyr · 00:00 (clock fixture). Hooded lantern in the new square. Compare its reach with the torch.*

*Wake of the Ravager · Tyr · 00:00 (clock fixture). Eternal Coin at the neck. Look close to the wearer for its small, cool blue-white light.*

### All four carrying lights

The fixture equipped all four living members and set the lighting clock to midnight. The game placed and drew the figures. At the original 320×200 resolution, the outer radii are 40 pixels for a torch, 29 for a hooded lantern and 20 for the Eternal Coin. Where pools meet, the brighter band wins.

![Four equipped carriers at the fountain](sl-four-lights.png)

*Shattered Lands · slave pens, fountain ambush · 00:00 (clock fixture). Ester’s torch shines at the north end of the wall. Lex’s torch, Jenna’s lantern and Seneca’s coin overlap near the south end.*

![Four equipped carriers during the Draxan ambush](rav-four-lights.png)

*Wake of the Ravager · Tyr, Draxan ambush · 00:00 (clock fixture). Thy’rokh has walked northwest with a torch. Ar’Anda’s torch, Terrannus’s lantern and Gerakis’s coin light the group to the southeast.*

## 6. The last minutes of a torch

![The fixture starts this torch with two minutes of fuel. Its light goes out, then a fresh torch equipped in the inventory lights the scene again.](sl-burnout.gif)

*Shattered Lands · slave pens · 00:00 → 00:03 (clock fixture). The fixture starts this torch with two minutes of fuel. Its light goes out, then a fresh torch equipped in the inventory lights the scene again.*

![The fixture starts this torch with two minutes of fuel. Its light goes out, then a fresh torch equipped in the inventory lights the scene again.](rav-burnout.gif)

*Wake of the Ravager · Tyr · 00:00 → 00:03 (clock fixture). The fixture starts this torch with two minutes of fuel. Its light goes out, then a fresh torch equipped in the inventory lights the scene again.*

## 7. Rooms at noon and midnight

<img src="slged-room-day.png" width="48%" alt="Daylight through the south entrance."> <img src="slged-room-night.png" width="48%" alt="The same floor under the warm interior tint.">

*Shattered Lands · Gedron, the mayor’s building · 12:00 (clock fixture). Daylight through the south entrance.*

*Shattered Lands · Gedron, the mayor’s building · 00:00 (clock fixture). The same floor under the warm interior tint.*

<img src="slged-trader-day.png" width="48%" alt="The Serf’s trading site in daylight."> <img src="slged-trader-night.png" width="48%" alt="The night pass applies the warm indoor tint to this area even though the trader stands among crops.">

*Shattered Lands · the Serf’s trading field (area 26h) · 12:00 (clock fixture). The Serf’s trading site in daylight.*

*Shattered Lands · the Serf’s trading field (area 26h) · 00:00 (clock fixture). The night pass applies the warm indoor tint to this area even though the trader stands among crops.*

The Serf at 26h now follows the outdoor quarter-hour table. The image above
records the earlier build. The other all-outdoor exception found in this check
was the Gemfields (06h), whose surface has lava flows and geysers. The slave
pens (29h) already had an exception. The Sand Oasis (12h), Salt Oasis (21h), wagon train (08h),
slavers’ camp (14h), elven caravan (1Ah), desert lines (22h) and hot springs
(23h) already take the outdoor path. Gedron (03h), Teaquetzl (0Bh) and 0Dh
select the light from the leader’s floor tile.

**Shops.** The clue book describes the Teaquetzl armorer’s shop and its forge
at village location 19. His placed figure (284) stands at tile (11,82).
That square and its eight neighbours all have RMAP floor 45, which the current
Teaquetzl lighting rule classifies as outdoors. The Weapon Merchant (285)
stands on floor 6 at (42,53), the Bowyer (283) on floor 1 at (48,66), and
Gedron’s Melkor (233) on floor 9 at (78,75). None of those counters, or
their eight immediate neighbours, selects an indoor floor either. The shop
dialogue alone therefore cannot establish a roofed-light capture. Jark’s
caravan and the Serf’s field are open-sky trading sites.


A follow-up midnight capture at Teaquetzl (11,82) shows the armorer and
forge inside a walled shop with a south doorway. The current tile rule gives
this shop the blue outdoor table. This explains why a roofed shop can look
different from the warm Gedron room in the gallery. The follow-up capture
used Recompiled with this helper and the same midnight colour tables.

<img src="ravhome-house-day.png" width="48%" alt="The room in daylight."> <img src="ravhome-house-night.png" width="48%" alt="The same room takes the warm night tint.">

*Wake of the Ravager · Tyr, Fayina’s house · 12:00 (clock fixture). The room in daylight.*

*Wake of the Ravager · Tyr, Fayina’s house · 00:00 (clock fixture). The same room takes the warm night tint.*

<img src="rav-office-day.png" width="48%" alt="The room in daylight."> <img src="rav-office-night.png" width="48%" alt="The same room takes the warm night tint.">

*Wake of the Ravager · Tyr, Uhubito’s caravan office · 12:00 (clock fixture). The room in daylight.*

*Wake of the Ravager · Tyr, Uhubito’s caravan office · 00:00 (clock fixture). The same room takes the warm night tint.*

<img src="ravdead-roost-day.png" width="48%" alt="The room in daylight."> <img src="ravdead-roost-night.png" width="48%" alt="The same room takes the warm night tint.">

*Wake of the Ravager · Tyr, Harbinger’s Roost · 12:00 (clock fixture). The room in daylight.*

*Wake of the Ravager · Tyr, Harbinger’s Roost · 00:00 (clock fixture). The same room takes the warm night tint.*

<img src="ravtrade-office-day.png" width="48%" alt="The room where Boric conducts business."> <img src="ravtrade-office-night.png" width="48%" alt="The same office under the warm night tint.">

*Wake of the Ravager · Tyr, Boric’s office · 12:00 (clock fixture). The room where Boric conducts business.*

*Wake of the Ravager · Tyr, Boric’s office · 00:00 (clock fixture). The same office under the warm night tint.*

The caravan office uses the hand-marked building boundary. The Roost is a tavern. Notaku trades under an outdoor market awning.

## 8. Across the threshold

![The floor under the leader switches the whole view between street and interior light.](slged-threshold.gif)

*Shattered Lands · Gedron · 00:00 (clock fixture). The floor under the leader switches the whole view between street and interior light.*

![Follow the leader across the threshold and back. While inside, the visible street also looks warm. Outside again, it returns to midnight blue.](rav-threshold.gif)

*Wake of the Ravager · Tyr, Uhubito’s caravan office · 00:00 (clock fixture). Follow the leader across the threshold and back. While inside, the visible street also looks warm. Outside again, it returns to midnight blue.*

## 9. One square for the lantern, one for the girdle

![Open inventory, hover over the empty lantern square, equip the lantern, then put the belt on the girdle.](sl-lantern-and-belt.gif)

*Shattered Lands · slave pens · 00:00 (clock fixture). Open inventory, hover over the empty lantern square, equip the lantern, then put the belt on the girdle.*

![Open inventory, hover over the empty lantern square, equip the lantern, then put the belt on the girdle.](rav-lantern-and-belt.gif)

*Wake of the Ravager · Tyr · 00:00 (clock fixture). Open inventory, hover over the empty lantern square, equip the lantern, then put the belt on the girdle.*

## 10. A torch belongs in a hand

![The lantern square refuses the torch. The torch stays on the pointer until it reaches a hand.](sl-torch-refusal.gif)

*Shattered Lands · slave pens · 00:00 (clock fixture). The lantern square refuses the torch. The torch stays on the pointer until it reaches a hand.*

![The lantern square refuses the torch. The torch stays on the pointer until it reaches a hand.](rav-torch-refusal.gif)

*Wake of the Ravager · Tyr · 00:00 (clock fixture). The lantern square refuses the torch. The torch stays on the pointer until it reaches a hand.*

## 11. The empty square

![Full inventory at 3×. Look under the girdle for the empty lantern square.](sl-inventory-empty.png)

*Shattered Lands · slave pens · 00:00 (clock fixture). Full inventory at 3×. Look under the girdle for the empty lantern square.*

![The 18-pixel square at 10×, including its border and empty silhouette.](sl-square-10x.png)

*Shattered Lands · slave pens · 00:00 (clock fixture). The 18-pixel square at 10×, including its border and empty silhouette.*

![Full inventory at 3×. Look under the girdle for the empty lantern square.](rav-inventory-empty.png)

*Wake of the Ravager · Tyr · 00:00 (clock fixture). Full inventory at 3×. Look under the girdle for the empty lantern square.*

![The 18-pixel square at 10×, including its border and empty silhouette.](rav-square-10x.png)

*Wake of the Ravager · Tyr · 00:00 (clock fixture). The 18-pixel square at 10×, including its border and empty silhouette.*

## 12. From the merchant to the lantern square and back

![The merchant sells the lantern. It goes into the lantern square and is sold back from there.](slged-trade.gif)

*Shattered Lands · Gedron, Melkor’s shop · 12:00 (clock fixture). The merchant sells the lantern. It goes into the lantern square and is sold back from there.*

![The merchant sells the lantern. It goes into the lantern square and is sold back from there.](ravbuy-trade.gif)

*Wake of the Ravager · Tyr, Notaku’s stall · 12:00 (clock fixture). The merchant sells the lantern. It goes into the lantern square and is sold back from there.*

## 13. A fight at midnight

![Computer Control takes over in the fountain fight with Lex wearing the lantern.](slspell-computer.gif)

*Shattered Lands · slave pens, fountain ambush · 00:00 (clock fixture). Computer Control takes over in the fountain fight with Lex wearing the lantern.*

![Fireball flashes brightly against the midnight battlefield.](slspell-spell.gif)

*Shattered Lands · slave pens, fountain ambush · 00:00 (clock fixture). Fireball flashes brightly against the midnight battlefield.*

![The transferred party opens Computer Control and returns to the fight with Gerakis’s lantern equipped.](ravtransfer-computer.gif)

*Wake of the Ravager · Tyr, Draxan ambush · 00:00 (clock fixture). The transferred party opens Computer Control and returns to the fight with Gerakis’s lantern equipped.*

![Fireball flashes brightly against the midnight battlefield.](ravspell-spell.gif)

*Wake of the Ravager · Tyr, Draxan ambush · 00:00 (clock fixture). Fireball flashes brightly against the midnight battlefield.*

## 14. When the lantern carrier falls

The combat fixtures give the carrier 1 HP and strengthen the opposing weapons. The games resolve the attacks. The handovers use separate dead-owner saves so the inventory can be opened outside combat.

![Ester falls and the lantern pool goes dark.](slfight-fall.gif)

*Shattered Lands · slave pens, fountain ambush · 00:00 (clock fixture). Ester falls and the lantern pool goes dark.*

![The inventory opens with the lantern on Gerakis’s body. The same lantern is handed to K’ratchek and placed in the lantern square.](sldead-give.gif)

*Shattered Lands · slave pens · 00:00 (clock fixture). The inventory opens with the lantern on Gerakis’s body. The same lantern is handed to K’ratchek and placed in the lantern square.*

![Thy’rokh falls and the lantern pool goes dark.](ravfight-fall.gif)

*Wake of the Ravager · Tyr, Draxan ambush · 00:00 (clock fixture). Thy’rokh falls and the lantern pool goes dark.*

![The inventory opens with the lantern on Terrannus’s body. The same lantern is handed to Ar’Anda and placed in the lantern square.](ravdead-give.gif)

*Wake of the Ravager · Tyr, Harbinger’s Roost · 00:00 (clock fixture). The inventory opens with the lantern on Terrannus’s body. The same lantern is handed to Ar’Anda and placed in the lantern square.*

## 15. Taking the lantern from the pens to Tyr

![Gerakis wears the hooded lantern below his girdle before transfer.](slhome-transfer-slot.png)

*Shattered Lands · slave pens · 00:00 (clock fixture). Gerakis wears the hooded lantern below his girdle before transfer.*

![Gerakis lights the map before transfer.](slhome-transfer-map.png)

*Shattered Lands · slave pens · 00:00 (clock fixture). Gerakis lights the map before transfer.*

![Gerakis wears the hooded lantern below his girdle after the Loader’s party transfer.](ravtransfer-transfer-slot.png)

*Wake of the Ravager · Tyr, Draxan ambush · 00:00 (clock fixture). Gerakis wears the hooded lantern below his girdle after the Loader’s party transfer.*

![Gerakis lights the map after the Loader’s party transfer.](ravtransfer-transfer-map.png)

*Wake of the Ravager · Tyr, Draxan ambush · 00:00 (clock fixture). Gerakis lights the map after the Loader’s party transfer.*

## 16. With Day and night switched off

<img src="sl-off-map.png" width="48%" alt="The map uses its normal colours with the setting off."> <img src="sl-off-slot.png" width="48%" alt="The square remains available and the worn lantern stays in it.">

*Shattered Lands · slave pens · 00:00 (clock fixture). The map uses its normal colours with the setting off.*

*Shattered Lands · slave pens · 00:00 (clock fixture). The square remains available and the worn lantern stays in it.*

<img src="rav-off-map.png" width="48%" alt="The map uses its normal colours with the setting off."> <img src="rav-off-slot.png" width="48%" alt="The square remains available and the worn lantern stays in it.">

*Wake of the Ravager · Tyr · 00:00 (clock fixture). The map uses its normal colours with the setting off.*

*Wake of the Ravager · Tyr · 00:00 (clock fixture). The square remains available and the worn lantern stays in it.*

## 17. Gear on the map figure

![Seneca at 6×. Look at the raised flame beside the hand.](sl-gear-torch.png)

*Shattered Lands · slave pens, fountain ambush · 12:00 (clock fixture). Seneca at 6×. Look at the raised flame beside the hand.*

![Seneca at 6×. Look for the few bright pixels at the belt line.](sl-gear-lantern.png)

*Shattered Lands · slave pens, fountain ambush · 12:00 (clock fixture). Seneca at 6×. Look for the few bright pixels at the belt line.*

![Ar’Anda at 6×. Look at the raised flame beside the hand.](rav-gear-torch.png)

*Wake of the Ravager · Tyr, Draxan ambush · 12:00 (clock fixture). Ar’Anda at 6×. Look at the raised flame beside the hand.*

![Ar’Anda at 6×. Look for the few bright pixels at the belt line.](rav-gear-lantern.png)

*Wake of the Ravager · Tyr, Draxan ambush · 12:00 (clock fixture). Ar’Anda at 6×. Look for the few bright pixels at the belt line.*

The detail crops use daylight to separate equipment from the light pool. The neighbouring figures overlap Ar’Anda, so the silhouette is less distinct in Tyr.
