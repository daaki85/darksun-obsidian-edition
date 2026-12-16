# 2026-12-16: torches and lanterns picked by day only, both games

**Under test:** branch `claude/pickpocket-lights-by-day`: `pickpocket._carried` takes a torch or a hooded lantern
(`_light`, by its picture past `stealth.LIGHT_OFFSET`) by day only, the lantern though it weighs 20; at night it is
left, and with nothing else on the person the thief comes away empty-handed (no coins, so not the last try). The
Loader only: no helper change. Start-up tests on both games' files passed first.

## Shattered Lands

**Set-up:** `loadsave.sh pens-after-scar`; walkto (1816,408), (1704,408), (1592,440), `viewto.py 1592 470`, `panel.sh
hide`; Kurzak given a Hooded Lantern in memory ([the script](files/2026-12-16-pocket-lights-kurzak.py): `npcitems.add_to`
with `worldgear.LANTERN_ITEM`, never saved). Kurzak then carries his Shadowseeker (liftable by type) and the lantern.
Cilla is the thief: her USE portrait is at game 115,112 in this save's party (bottom right), the purse 157,145.
The tries: [pocketshot.sh](files/2026-12-16-pocket-lights-pocketshot.sh) (`pocket.sh` with a grab of the result
before Continue).

**A trap:** `gameclock.py 23` from 08:57 day 2 moves the clock forward and Kurzak's call fired ("Gerakis! Get up
here! It's your turn in the arena!"). `gameclock.py 5` (05:00 of the same day, backwards) gave the night without it,
and `gameclock.py 9` brought the day back.

**At night (05:00):**

```
Cilla picks Kurzak's pocket: d100 = 34, needs 80 or less (+10, drowsy at night) -> success
  Cilla lifts Metal Shadowseeker +1 from Kurzak unnoticed.
Cilla picks Kurzak's pocket: d100 = 33, needs 80 or less (+10, drowsy at night) -> success
  Cilla finds nothing to lift but the Hooded Lantern Kurzak has in use at night.
```

![night](img/2026-12-16-pocket-sl-night-lantern-left.png)

(Before the empty-handed message was added, the same second try took 7 coins and ended the tries on Kurzak, the
lantern lost for good: that is why the night now gives no coins while a light is left.)

**By day (08:57, a fresh load):** `liftable now: [41, 151]` (the sword and the lantern); the first try:

```
Cilla picks Kurzak's pocket: d100 = 41, needs 70 or less -> success
  Cilla lifts Hooded Lantern from Kurzak unnoticed.
```

![day](img/2026-12-16-pocket-sl-day-lantern-lifted.png)

## Wake of the Ravager

**Set-up:** `ravload.sh ravager-after-ambush`, `RAV_NO_SAVES=1 ravdice.py` (nothing saved). The Caravan Master (the
2026-11-26 pick test's person) is now refused from the street with the sequel's own `NO LINE OF SIGHT`: he stands
inside the stall. Notaku instead: `ravgo.py y 1224 x 296 y 936`, then he is behind his counter at game 159,17. The
Loader's top-up gives a save from before the lights his torch and lantern ("Notaku stocks 5 of the mod's new items"):
a real seller, no edit. U, Ar'Anda's portrait 67,56, the purse 156,145, a click on him
([ravtry.sh](files/2026-12-16-pocket-lights-ravtry.sh)). `ravclock.py 5`, then 10.

**At night (05:00):** nine tries took two spellbooks, a Wooden Arrow +2, a Stone Dagger +2, Dye, a One-use Scroll,
another spellbook and a Bracelet (never a light; his armour stayed too), then:

```
Ar'Anda picks Notaku's pocket: d100 = 8, needs 95 or less (+10, drowsy at night) -> success
  Ar'Anda finds nothing to lift but the Hooded Lantern Notaku has in use at night.
```

![night](img/2026-12-16-pocket-ravager-night-lantern-left.png)

**By day (10:00):**

```
Ar'Anda picks Notaku's pocket: d100 = 74, needs 90 or less -> success
  Ar'Anda lifts Hooded Lantern from Notaku unnoticed.
Ar'Anda picks Notaku's pocket: d100 = 27, needs 90 or less -> success
  Ar'Anda lifts Torch from Notaku unnoticed.
...
  Ar'Anda lifts 23 ceramic pieces from Notaku's purse, all there was to take.
```

![day](img/2026-12-16-pocket-ravager-day-lantern-lifted.png)

## The night line reworded (branch `claude/pickpocket-night-wording`)

Daaki found "finds nothing to lift but the Hooded Lantern Kurzak has in use at night" awkward: the reason is that the
lantern is lit and its owner would see the light go. Replayed in Shattered Lands as above (`pens-after-scar`, Kurzak
given a lantern, 05:00). A fresh load's USE screen opens on Cilla's mage page; the purse is at game 157,145 there all
the same (a slow press closes the screen and arms the pick):

```
Cilla picks Kurzak's pocket: d100 = 21, needs 80 or less (+10, drowsy at night) -> success
  Cilla lifts Metal Shadowseeker +1 from Kurzak unnoticed.
Cilla picks Kurzak's pocket: d100 = 31, needs 80 or less (+10, drowsy at night) -> success
  Kurzak's Hooded Lantern is lit, and Kurzak would see the light go: Cilla can't take it unseen. Try again by day.
```

Three lines in the narration box: ![night](img/2026-12-16-pocket-sl-night-lit-wording.png)

Daaki's own words then (2026-12-16 09:32 UTC): "Kurzak's Hooded Lantern is lit, and Cilla is unable to take it unseen."
That is the line now (shorter than the one pictured, so it fits the same box).
