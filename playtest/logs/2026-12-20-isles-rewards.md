# 20 December 2026 · The last crossing, locker and pack kanks

I used two disposable Shattered Lands installs in DOSBox with the
[staged maps](../../obsidian-edition/grey-isles/areas/sl/), the Loader
and `PT_NO_EDIT=1`. No quick saves or autosaves. I used the temporary
pens move and level 8 travel party from the [ridge test](2026-12-20-isles-crossing.md).
I targeted (122,40) in 20 for the first run and (37,71) in 19 for
the two fresh camp starts. I checked the 320×240 windows and decoded
all 297 scripts in each corrected build. No change to the roll or HP.

## Far Sands

* On the first east crossing, area 20's flag 189 went from set to clear.
  Five kanks appeared. I crossed west and east again. Five remained.
  This first build failed to take the east exit to the Cliff. The
  encounter call ended the master before it installed the remaining
  walk triggers. I changed the return to 19h and started fresh.
* The party without the key rolled a miss. Word 153 was 1 and bit 1 of
  word 151 was clear. I walked across (60,74) with no pack. The east
  exit at (126,56) took the party to (3,56) in 1, resetting 153.
  The next two entries from the Cliff missed. The following one
  created five kanks. These are observations of individual rolls.
  The compiled test checks the threshold of 35 on a roll of 0–99.
* From (124,56) I walked through (100,55), (86,70), (78,76) and
  (74,76). At (71,76) they spotted us. All five had 10 HP.
  With `KEEP_HP=1` and `fightout.sh` the party finished in two rounds,
  five kills, 98 damage dealt and none taken. The log showed AC 5
  and base XP 35. No treasure assigned.
* I left for the Cliff, returned and walked back to (65,76).
  No fight. Word 151 remained 2 and 153 stayed 0. I used the camp
  fire at (38,72) from (40,71). Time went from 08:30 to 16:30
  without a fight. I returned to the Elven Slavers. Flag 189 was set
  there and cleared on crossing back to the Far Sands. Word 151
  still held 2. No second pack.

## Camp and wreck

* On a separate start the roll succeeded. From (37,71) I used the
  crate at (34,70), took the key and Hooded Lantern and followed the
  high trail via (43,35), (70,32), (88,35) and (109,40). I bypassed
  the pack and crossed into the Cliff by day.
* For both parties I stood at (56,50) north of the skimmer. I dragged
  the view until the locker at (56,53) was clear of the date bar.
  A click on the date opened the Merchants' Calendar. I closed that
  window with Escape and returned to the game. Look at the crate and
  press the third button. The key opened it. A repeat did not give
  another sling. Gerakis's inventory showed Skimmer Key, Hooded
  Lantern and Leather Windlash +1.
* Without the key Gerakis failed (60 against 0). I selected Cilla
  with 4. She rolled 49 against Open Locks 79 and got Windlash +1.
  The failed attempt had left the contents intact. I switched back
  to Gerakis with 1 for the return trip.

## The last crossing

The key party entered the tunnel through the arch at (103,21).
Stepping onto (25,65) showed the boat and sledge marks and set
bit 2 of word 152. From (93,62) I looked at the Watcher, chose
the lips, continued past the Look text and chose the new third
answer about the boat. After the broken runner I asked whether
the traders had made it. The Watcher recalled the bell from the
merchants' isle before the collapse. The Druid's story stays separate.

A fresh build matched the three region chunks, all MAS scripts,
all RDFF records and the new GPL routines in the played copy.
GPL 80 and GPLI had the temporary extra travel entry in the test.
The editor reported no findings on all four layouts. No new water
source or waterskin. I did not play every optional class clue or
save inside these test maps.
