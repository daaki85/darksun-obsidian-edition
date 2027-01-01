# Ready-made people, played (2027-01-01)

The area editor's **Ready-made** window (pull request 2050) made three things on a copy of the tutorial's Dry Well (area 62h), with nothing
written by hand. Played in Shattered Lands on DOSBox, `loadsave.sh selling-junk-celgor`, then `startat.py 0x62 56 87`. Nothing was saved.

| Step | Seen |
| --- | --- |
| The villager (**Wants an item brought back**, an axe) | "You there! Can you spare a moment?", the two replies, the request. "We'll see to it." ends with "Good! Come back when it's done." |
| Back without the axe | "Did you find my axe?" with only "Not yet. Goodbye." |
| Back with it (`giveobj.py 2 1183`) | "Here it is." is offered; the axe is taken, 500 XP go to **each** member, and the thanks name the 50 ceramic pieces |
| Once more | "Nobody steals my axe again!" |
| The chest (**Locked chest**, a thief's skill) | Gerakis, who is no thief, rolls and fails: "You cannot open it." Opened by a thief below |
| Walking west over the box (**Lies in ambush**) | Nobody in sight before. "Something moves behind you. It's an ambush!", then the defiler and two slave hunters fight |

## All six kinds, in both games

A second map with every kind on it, made by a script that presses the window's own buttons (`files/2027-01-01-ready-made-map.py`): Wake of the Ravager's Tyr
(area 5Bh, `ravload.sh ravager-roost`, `startat.py --rav 91 37 82`) and Shattered Lands' Cliffside land (area 62h, `startat.py 98 58 84`). The sword the villager
wants is in the thief's chest, and the key of the second chest is on one of the raiders. Hit points were put up by hand. Nothing was saved.

| Kind | Wake of the Ravager | Shattered Lands |
| --- | --- | --- |
| Wants an item brought back | Asked, brought back, paid: the sword goes, the axe, 50 ceramic pieces and 500 XP each come, and the last greeting follows | Played before, above |
| Wants a group beaten | Asked first, then "Are the raiders dead yet?", "They're dead." and the pay | The raiders dead before anybody asked: "They're dead." is offered at once, and pays |
| Lies in ambush | Nobody there before the box, both thugs after it. Won in 2 rounds | The same, two slave hunters |
| Shopkeeper | The goods and prices on the list, a dagger bought | The goods and prices on the list |
| Answers two questions | Each answer offers the other question | The same |
| Locked chest, a thief's skill | Thy'rokh (no thief) fails. Ar'Anda opens it: 53 of 74 | Cilla opens it: 11 of 55, after two failed rolls (the lock's memory in settings.json cleared for the test) |
| Locked chest, a new key and a trap | "You cannot open it." without the key. With it, the trap is disarmed and the chest opens | The trap sprung or disarmed by Cilla, then opened with Cermak's key |

## A blank map

**Start blank**, from Silt Sea north (Shattered Lands, area 62h) and from the forest (Wake of the Ravager, area 5Bh), each with one villager. Plain ground
everywhere, nobody else there, no trigger of the source map's. The party walked in the middle and into the top left corner of both, and the bottom right in
Shattered Lands. It stops at the edge, half out of the view, and walks back.

## On Dark Sun Recompiled

Recompiled's `claude/release-0-3-8` (db4edd9c) built with this editor, both games in the wide view. One map for each, started blank (Silt Sea south's sand in
area 62h, Tyr's streets in area 5Bh) with every ready-made kind on it. Plain ground to every side, and every person and chest in place.

| Step | Shattered Lands (`selling-junk-celgor`) | Wake of the Ravager (`ravager-roost`) |
| --- | --- | --- |
| Wants a group beaten | Asked, the raiders killed, "They're dead." pays 50 ceramic pieces | The raiders dead before anybody asked: "They're dead." is offered at once, and pays |
| Lies in ambush | "You walk into an ambush!", two slave hunters, won | The same, two thugs, won in 2 rounds |

**A freeze, not the map's**: twice in five Wake fights the game stood still for good on Ar'Anda's first strike at a foe further off, once with half-drawn figures
left on the ground. Nothing had the Loader's part here: `ravload_recomp.sh` starts the program alone, and the helper's `FOE_WAY` looks for the FFFFh that ends the
Loader's `FOE_WAYS` with no limit. Unwritten, the table is zeros: member 0's turn, and no end. With the dice log attached the same member struck and won. So attach
the log (`widedice.py`) before any fight on Recompiled.

## Found

- The Journal called the villager "Villager", as if it were a name. It says "the villager" now: a list of the games' one-word trades.
- **Give experience** in the Add window said "For the whole party". Each member gets that much, so it says so now.

- **Lies in ambush** began with "Something moves behind you. It's an ambush!", which is wrong whenever the foes stand in front. It is "You walk into an ambush!"
  now.
- A locked chest puts its items straight into the pack, and the player saw only "You open the chest." It says what was inside now: "You open the chest. Inside:
  Axe."

## For the next play

- A Wake map in `areas/wotr` has to be there before `ravload.sh`. After the jump the view stays where it was: an arrow key and **H** bring it to the party.
- Wake's log panel covers the lower right of the map. **L** puts it away, or a look at a chest under it does nothing.

- `click.py` takes the game's 320x200, not the 320x240 of a grab: a button at 92 in the picture is at 77. Missed, it opened the USE screen.
- `giveobj.py` says "no room" for a full pack: in `selling-junk-celgor` Cermak (member 2) has room.
- `talkface.sh` finds no talk beside a wall that holds the camera. Put the eye up with `pointer.py look` and click the person by hand.
