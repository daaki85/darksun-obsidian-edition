# 2026-12-22: three magic items moved into the Grey Isles

Under test: branch `claude/isles-item-moves` on `claude/isles-people-gear`, Shattered Lands in DOSBox 0.74 with the
Loader's patched game. Save `temple-saved`, autosave and quick save off, nothing saved.

**Greenbright, the burial court** (`startat.py 12 23 38`, `clockset.py 273600` for day). First try: a heap of bones of
the Isles' own. The Look box said "Animal Bones", wrong for a grave, so the find moved to the skeleton the court already
had (object 9902 at square 21,39). Second try: the eye never found the skeleton. Plain scenery has 0 in the first word
of its OJFF, and everything a player can look at has 10h; the builder now sets it. Third try: "Skeleton"
([img](img/2026-12-22-isles-item-moves/grave-look.png)), Use, the message
([img](img/2026-12-22-isles-item-moves/grave-find.png)), Greenbright +2 (type 122, value 41,600) in Cromwell's pack. A
second Use: "There's nothing here now but old bones."

**Boots of Speed, the maze's lost pack** (`startat.py 21 93 57`). The trap is now on a chest with an item in it:

- A fighter opens it: Cenna, the party's best, rolls ("You disarm the trap."), then the find
  ([img](img/2026-12-22-isles-item-moves/boots-find.png)) and the boots, no XP.
- Cenna (a thief, made leader with the face button) opens it: a failed roll sets off the trap (4d6: 16 and 13 to two
  members) and the find still comes. A roll of 53 against 67: "You disarm the trap.", the find, then "Cenna gains 250
  experience points!".
- The trap's own action rolls find/remove traps once more after a failed roll, so the log shows two rolls. A success there
  means no damage.

**A fault found: "You can't carry any more! You put everything back." with room to spare.** It came when the party already
had a pair of the boots, and the search gave another pair and stayed unused, so it could be repeated for ever. The query
that counted the copies (33h with one test) answers 1 or 0, not a count. The vase buyer's (GPL 71) has a second test, `(72, 3)`,
that makes it a count. With it, three opens in a row (the find's number 171 set to 0 between them) gave one, two and three
pairs, with no false message. The area builder's `quantity` condition had the same fault. Then a
truly full pack: the fourth open said "You can't carry any more! You put everything back.", gave nothing and left the
find unused.

**Headsman, the house captain** (`startat.py 24 96 64`, `gameflags.py n164=128` for "Pens freed", then a click up the
stairs). "Torches fill the warehouse. The captain shouts, 'Thieves in the pens! Kill them!'" `autoplay.py` played the
party: "Fight over: 6 rounds, 5 kills; the party dealt 214 damage and took 23." The captain attacked with "Headsman +2
(1d10+2)" three times and missed each time; he had 45 HP and fought at AC 2. `bodyitems.py`: Headsman +2 (worn 5, in
hand), Inixhide, arm and leg armour. Before, his pack had no weapon at all.

**A second Eternal Light Coin, the giants' cove** (`startat.py 37 110 44`, which lands past the silt spawn's strip, so no
fight). The skeleton (9902 at square 112,43) shows "Skeleton", then the find
([img](img/2026-12-22-isles-item-moves/coin-find.png)) and the coin (name 382, type 36, value 500) in Cromwell's pack. A
second Use: "There's nothing left here but bones." Not played: the cove's fight before it, and the coin worn at night
(it is the same item as Pehtucl's).

**Ring of Protection +1, Dirssa** (`startat.py 16 64 44`, `clockset.py 273600` for noon, `gameflags.py n178=16900` for
"Kivssan spoke" and "Tribe gathered"). Asked for a hunting song, he shows his true shape, with 5 mirror images. The log
counts the ring on his save: "d20 = 13 +1 Ring of Protection = 14". `autoplay.py` won in 3 rounds: "the party dealt 136
damage and took 46." The body holds the ring ([img](img/2026-12-22-isles-item-moves/dirssa-ring.png)). In the build
Pehtucl no longer has it and looks the same. Not played: a talk with Pehtucl, or Dirssa's trial by combat first.

**The wizards' bracers** (`startat.py 3 48 53`, `startat.py 13 83 96`, `npcgear.py`). Wyrmias and Balkazar each wear
Bracers/Defns +6 (AC 4). Dagolar's pair was read in the built file only (+5, AC 5): a script brings him, so a jump to his
rooms doesn't.

**The old owners.** In the built SEGOBJEX none of the first three still has the item. Arant (`startat.py 4 79 71`) stands with his
long sword and shield ([img](img/2026-12-22-isles-item-moves/arant.png)): giving up the short sword had put him back in his
bare stock figure, so the build now looks for a figure that fits what is left. Dagger keeps his lotulis figure (checked in
the build, not seen).

**Tricks.** The Look box opens beside the thing, so its third button moves: take a shot first. A figure standing on the thing
takes the click (the USE screen opens): walk off and come back. Computer Control stalled on an archer with no arrows
again: Space, then E.

**Not played.** The walk to any of the three places from the way in, a game with new items off, and Wake of the Ravager (the
Isles are Shattered Lands only).

**Water.** The burial court (area 12) has a small dark pot among the rubble. Nobody tried it.
