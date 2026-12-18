# Area items in DOSBox

I used private game copies, separate displays, autosaves and quick saves
off. I added the entrance event to the private starting saves' saved
doorway lists. No stock map was replaced in place. No live inventory,
clock or HP edits. I used Tab and the disk to save in the empty second
slot as Round and loaded that slot again.

| Game | Route | Layout | Screens |
| --- | --- | --- | --- |
| Shattered Lands | pens-after-arena, 41 to 2, then 1 from template 28 | [SL](../../reports/round-7/sl.json) | [SL](../../reports/round-7/sl.png) |
| Wake | ravager-after-ambush, 50 to 53 from template 56 | [Wake](../../reports/round-7/wr.json) | [Wake](../../reports/round-7/wr.png) |

Both had five ETAB rows and all five live, plus the four party members.
The screens group the two conversations, chest and worn Look boxes,
search and second use, shop, reload and corpse by feature. They cover
several builds. SL used the early 4100 series. Wake already used a
prepared picture there, so the builder now begins at 4600. A Wake
trial froze in Tyr after the item names were written to a row offset.
I corrected the helper table destination and repeated the route in a
fresh process. The regression test checks the exact address and bytes.

* Look at the guard at 920,808. Choose Thank you. Talk again. Both
  greetings changed from “Take this device” to “You hold the device”.
* Take Grey's Scale at 1000,808. Put it on Gerakis, replacing his
  armour. Both games showed the item and AC bonus 4. Wake 2201 had
  looked like a chest but had no openable list. After changing the
  copy to the type used by crate 5164 the six cells opened. Both
  games still showed the piece equipped after loading Round.
* Look at the merchant at 968,760. SL refused the first purchase at
  zero money. I sold the bone long sword for 27 and bought the cure.
  Wake began with 5000, went to 4999 and returned to 5000 on selling
  the cure. I used the shop's Sell button. The S shortcut needs its own check.
* Use the crate at 1016,760 twice. One hidden cache message and one
  harpoon. The early SL test used a gem as a script host, visible in
  Look. The builder now uses Junk in SL and Crate in Wake.
* Walk east to Raider. Leave the HP alone and attack with Tab and Enter.
  In SL, Cilla rolled 12 against 12, hit AC 4 and dealt 10 (4 - 1 bone
  + 7 STR), killing the 4 HP foe in the second round. In Wake, Ar'Anda
  rolled 14 against 9 and dealt 26 (7 + 1 weapon + 4 STR + 14 backstab)
  in the first round. Look at the body. Both held a Bone Harpoon.

The screenshots establish equipped inventory state. Neither killing
blow was by Gerakis. They do not establish that his fitted layer showed
in every pose. The test foe carried the harpoon as loot. The sheet Gear
tab and the skill guard were added after this run. No locked door, rest,
healing or water claims from these runs.

## Second route with eight placements

| Game | Layout | Screens |
| --- | --- | --- |
| SL | [area 1](../../reports/round-7/sl-use.json) | [Use](../../reports/round-7/sl-use.png) |
| Wake | [area 53](../../reports/round-7/wr-use.json) | [Use](../../reports/round-7/wr-use.png) |

I repeated the doorway route in fresh copies. Eight ETAB rows matched
eight live object pictures and there were four party members. Read the
sheets left to right, two pictures per row.

1. The guard has Grey's Scale and a harpoon on the Gear page. The
   first answer gave the device. On the second visit the greeting with
   `if count @device >= 1` ran. The guard is small and equipment is hard
   to distinguish. The test proves the check for one, not a larger stack.
2. The door refused Use, then accepted the device. I saw no swing in
   either game. In Wake the lever changed the live door record, still
   without a visible swing. Passage remains unverified.
3. I chose the healer's first answer. The party returned to the map.
   I did not measure the HP or money difference. Use on the well
   displayed the drinking text. Wake's stock fountain went pink in
   this palette. I used a crate in the second layout.
4. With the key, Use on the trapped chest ran the opening line.
   SL also showed the trap effect. Look called it Junk or Crate in
   these runs. The writer now retains the chest name and a regression
   test reads the built records. The last frame shows the camp area.
   After walking close and using Look, SL time advanced from 1,389
   to 30,203 including walking, hour 8 to 16. A second rest reached 59,013 at midnight. Wake advanced from
   295 to 29,095 and on a second rest to 57,895, hour 0.

## Per-shop prices and the device

I repeated both routes with nine placements and a guard offering
the device and 35 ceramics. The patriarch at 968,760 now opens a shop.
The cure is worth 1 and its individual shop entry is 17. With the
standard settings the price under the bottle was 17 in both games.
SL went from 35 to 18, Wake from 5,035 to 5,018. I put the cure in
the backpack and pressed S. The stock screen stayed up, showed
"Nothing to sell" and the dice logs said Gerakis and Thy'rokh had no
plain gear to sell. The cure and the device remained.

I then picked up the device and pressed Sell. Both games offered zero
and took the device when I accepted. Setting a price of zero in the
quest item's record in #1089 had been wrong. I changed the word at +6
to the games' refusal value 9999 and started fresh processes from the
same earlier saves.

This time both screens showed "I COULDN'T SELL THAT" with Fear Device
still on the pointer. The last frame on each sheet is from this run.
The other three show the asking price, purchase and S test above.

| SL | Wake |
| --- | --- |
| ![SL shop](../../reports/round-7/sl-shop.png) | ![Wake shop](../../reports/round-7/wr-shop.png) |

The test also included paired doors and a lever. The SL lever moved
but left the four test cells at 192. Both leaf records were touched
together. The Wake leaves from 2485 and 2486 picked up pink. These
runs did not establish a working gate.

## Gerakis in Grey's Scale

A previous run put item 4600 in slot 9 in both games but the dresser's
walking and combat pictures matched **zero** of its painted pixels.
Repacking the object file had dropped the spare room for the live
dressers. For SL 2466 and 2467 this left 11,413 and 10,280 bytes.
The outfit needed 12,170 and 11,177. I kept the prepared file's room
at repack and set both folders in Options for the isolated installations.
In the previous Wake setup the renderer could not find the second game.

I repeated the nine-placement route from the two early saves, talked
to the guard and used the keyed chest. Its Look name now says Chest in
both games. Watch the trap difficulty. In SL it took Gerakis to 0 HP
and CON regeneration brought him back. In Wake Thy'rokh saved against
Disintegrate (10 plus 1 against 7). I put the chest piece on Gerakis at
173,70. In SL I rested at the fire ring before heading east.

| Game | Chest, pack and Look | Walking and combat |
| --- | --- | --- |
| SL | [Game screens](../../reports/round-7/sl-equipped.png) | [Walk and turn](../../reports/round-7/sl-equipped.gif) |
| Wake | [Game screens](../../reports/round-7/wr-equipped.png) | [Walk and turn](../../reports/round-7/wr-equipped.gif) |

With the games running I compared the Loader's object copies with
308/Gladiator/grey-scale, skipping transparent pixels. SL 2466 and
Wake BMP 598 matched 129 of 129 pixels across 15 walking frames.
SL 2467 and Wake CBMP 598 matched 101 of 101 across 14 combat frames.
The films use the game view at 320 by 200, sampled at 12 fps and
played at 10. SL cuts from the walk to Gerakis's turn. He missed with
the bone long sword twice (3 and 8 against 12) and the gythka (13
against 18). In Wake he rolled 12 against 12, hit AC -4 and killed
the Raider for 24 (3 + 4 weapon + 2 specialization + 3 Wild Fighting
+ 12 STR). The equipment is subtle at this scale and the figures
overlap during the fight.

[Raider and harpoon](../../reports/round-7/raider.png) shows SL Look
and the detailed combat readout above the Wake corpse inventory and
the weapon's Look box. In SL the level 9 Raider had 4/4 HP, AC 4,
THAC0 19 and the +1 Bone Harpoon. The detailed readout also reported
one attack per round and half damage from fire. In Wake the corpse
contained the two-handed +1 Bone Harpoon. The bright pink door posts
behind the inventory are a palette problem in this test area.
