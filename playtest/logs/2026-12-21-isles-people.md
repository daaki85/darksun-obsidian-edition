# 2026-12-21: Grey Isles Act 1's people, the raid and the Journal

Under test: branch `claude/grey-isles-act-1-people`. The salt traders' camp in the Far Sands (19), Toma on the
Cliff (1), the tally cord that links them, the silt runners' daytime raid, and the Journal's two Isles quests.
DOSBox 0.74 with the Loader's patched game, `selling-junk-celgor`, jumps with `kalprobe.py` (the 5Eh move
`5e7ffe 1300 1f00 23 8f00` for the Far Sands camp, `5e7ffe 0100 2f00 39 8f00` for the Cliff near Toma). Never saved.

## Toma

- The Cliff by day: Toma lies on his bedding by the wreck with his own face. Look box: level 3, 18 HP, AC 10.
- First talk: "Stay back! Show me your hands...." through the bite and the halfling sign, then "We'll tell Hadra
  you live." gives "The party gains 1,000 experience points!" and his last line, "Take her my tally cord".
- **Found: a full pack swallowed the cord without a word.** The save's leader (Gerakis) carries 12 items; the
  game's 39h give goes to the one talking and drops the item when the pack is full. The talk now counts the
  party's copies after the give and says "You can't carry any more!" with none
  ([img](img/2026-12-21-isles-people/toma-full-pack.png)). Talking again offers "We'll tell Hadra you live."
  while the party has no cord, with no XP the second time.
- One item dropped from the leader's pack (DROP on the inventory screen), talk again, answer 2: the cord arrives
  (`itemlists.py`: a new item in the leader's backpack), Toma says his line
  ([img](img/2026-12-21-isles-people/toma-tally.png)). A third talk no longer offers the answer.

## The way back and Hadra

- West out of the Cliff (its west edge, rows 50-61) to the Far Sands' east edge. `walkto.py` stalls on this map:
  its clicks sit at the screen's edge while the camera stays. `scroll.py` to move the view, then one click at a
  time (`/tmp/go.sh`-style: click the map point less the camera). The route from the east edge goes round the
  mesa's south side (y 1,040 below its foot at x 800-950), then north on x 420-470 to the camp.
- Hadra with the cord: "We found Toma. He sent this." is the fourth answer
  ([img](img/2026-12-21-isles-people/hadra-offer.png)); her line, the salt money and "The party gains 1,500
  experience points!" ([img](img/2026-12-21-isles-people/hadra-reward.png)). K'ratchek went up a level (the
  psionic pick window opened; EXIT). The cord left the pack. Talking again: "Toma's alive! I'll wait here for
  him, whatever he says." ([img](img/2026-12-21-isles-people/hadra-after.png)).

## The Journal

`quests.read_state` on the live game, then `quests.status`: "Hadra's brother" FINISHED (1 of 1), "The road to
the Grey Isles" not given (this save never asked Hadra about Toma, and never reached the tunnel). Numbers 151 =
10 (bits 1, 3), 150 = 2 (bit 1).

## The raid

- By day, four jumps into the Far Sands: no raid, raid, no raid, raid. `viewto.py 1424 560` shows the band
  waiting east of the camp ([img](img/2026-12-21-isles-people/raid-runners.png)). The first raid run had 7 "Silt Runner" (four runners
  and three spearmen) and the "Runner Leader" at the map's east, with the five soldier kanks of the 35% brood
  roll the same visit ([img](img/2026-12-21-isles-people/raid-day.png), the camp on arrival).
- By night (`clockset.py` to 22:00 while the jump's talk was open; the Loader's dice log set the Night word,
  number 147, to 1 before the move): four jumps, no runners in any, the kanks' own roll came twice
  ([img](img/2026-12-21-isles-people/night-no-raid.png)). Four misses could be luck at 50% (1 in 16);
  `test_grey_isles` holds the roll behind the Night word.

## Learned

- A talk's give (39h) is as silent as a search's with a full pack. The builder now says so.
- `selling-junk-celgor`'s leader has a full pack: free a cell first for any give test from that save.
- `walkto.py` doesn't scroll on the Isles maps: drag the view with `scroll.py`, then click.
