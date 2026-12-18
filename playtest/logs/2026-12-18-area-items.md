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
