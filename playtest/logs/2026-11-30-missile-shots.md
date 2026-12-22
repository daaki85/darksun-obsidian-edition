# 2026-11-30: the sequel's lost shots, and the hover label on a thrown weapon

The halfling play ([2026-11-30-halfling-sling.md](2026-11-30-halfling-sling.md)) saw three shots in Wake of the
Ravager that drew an attack of opportunity and were never made. Followed here: the blows are not the cause.

## Set-up

`ravload.sh ravager-after-ambush`, the dice log (`ravdice.py`), test edits never saved: `ravsetitem.py 14
700::2 12 701::1:24 10 703::2:24` (Gerakis a Wooden Bow and 24 arrows, keeping his Dragonsbane; Thy'rokh's
chatkcha made the sequel's own Wooden Darts, type 38), `ravmem.py hp=0:250 ... hp=3:250`, then the thieves'
fight (arrow keys Up 8, Right 40, `ravgo.py x 1839 y 1224`, answer 2, Space). Shots with the attack pointer
(`ravclick.py X Y right` on bare floor until DS:1440h reads 4, then `ravclick.py X Y none` on the foe's body and
a slow press). The window was 640x480: `ravclick.py` reads the game's own pointer, so its clicks land.

For a look at the nested attack a throwaway probe in `aoo_shot` spun on a byte before and after `aoo_near` while
a poller copied the first megabyte of DOSBox's memory at each stop (not committed).

## What was found

| Round (game clock / 60) | Who, what | Blows first | Shots |
|---|---|---|---|
| 1 (5, odd) | Gerakis, Wooden Bow | one, a thug's | 3 (the bow's rate 2 + Wild Fighting) |
| 2 (6, even) | Thy'rokh, Wooden Darts | two, the thieves' | **none**, the turn gone |
| 2 (6, even) | Gerakis, Wooden Bow | one | 3 |
| 3 (7, odd) | Thy'rokh, Wooden Darts | one | 1 |
| an even round, an earlier fight | Thy'rokh, Wooden Darts | none drawn | **none** |
| the odd rounds either side | Thy'rokh, Wooden Darts | none | 1 each |

The memory before and after the nested blows differs in nothing the shooter's attack reads (the clock's
ticks, the stack, the striker's own turn bytes that `aoo_put` restores, the overlay stubs). The cause is the
game's swing (the sequel's combat overlay 2560h, file 5CE80h; SL's the same at 58780h): the shots a turn are
**(the weapon type's halves + 1 in an odd round) / 2**, the round from the fight's clock (selector 2E8h,
the load + 3C13h:035Bh, +60 a round). The sequel's darts (type 38, Darts and Darts +1), nets (71) and throwing
daggers (99), and its arrows' own type (6, used when the shot's item is the arrow), are rated 1: none in an
even round. Shattered Lands has no missile rated under 2. The sequel's bow (type 18) is 4.

## The change

DSCLOG2's `MISSILE_FLOOR` (from `OFF_HAND`) and DSCLOG's `MISSILE_LEAST` (in `PROBE_ATTACKS`): a missile's
halves at least 2, one shot a turn, in both games; `game.MISSILE_LEAST` for the dice log's figures. Seen:
round 2 (clock 371, even), Thy'rokh's darts thrown at a thug 4 squares off (`needs 6+ (75%)`, a hit).

## The sequel's darts at two a round (the user's choice)

The user chose the floor and the sequel's own darts at the darts' rate: `ravager.RAV_RATES` makes type 38's +7
(Darts, Darts +1) 4, two a round, as Shattered Lands' darts. Seen in the same fight on a fresh load
(`ravtypes.py 38` in the running copy: `+7 04`): round 1 (clock 312, odd) Thy'rokh threw twice at a thief; round 2
(clock 372, even), after walking two squares off (two blows of opportunity, both missed), twice again, `needs 12+
(45%)` each, the pointer's label over the thief the same ([picture](img/2026-11-30-darts-even-round.png)).
Ending a party member's turn: `Q`, then a click on END TURN in the menu it opens beside the member (the menu's
place moves with the member, so look first); Space and Q alone don't end it.

## The hover label

With the attack pointer on a far enemy the label gave the hand weapon's number for a thrown weapon (the
halfling play's `16+ (25%)` for Ar'Anda's dagger; here `3+ (90%)`, Thy'rokh's gythka): `hover.py` took the
shot only with something in the quiver. Now `quiver.loaded`: a missile weapon that shoots no ammunition
(its type's flag 08h clear: darts, a chatkcha, the sequel's slings) always, a bow with a stack in the quiver.
Seen: `6+ (75%)` over the thug for Thy'rokh's darts ([picture](img/2026-11-30-hover-darts.png)), the dice log's
`needs 6+ (75%)`.

Water: none new (Tyr's street, as before).
