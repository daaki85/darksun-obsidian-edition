# 2026-12-21: Grey Isles Act 2, the night raid on the docks

Under test: branch `claude/grey-isles-act-2-raid`. The staged tunnel (22), Merchants' Isle (36) and Tsalaxa
outpost (24) from `grey-isles/areas/sl/` were copied into `areas/sl/` for the play only. DOSBox 0.74 ran the
Loader's patched game from `selling-junk-celgor`. The first run jumped with `kalprobe.py`
(`5e7ffe0024003f00428f00`, above the pier). The replay used `startat.py 0x24 63 66`, then `startat.py 0x18 63 58`
for the hall and `0x18 41 63` for the barracks. Only memory edits and clock changes were made; nothing was saved.

## The raid

- I set the clock to 22:00 (`clockset.py 136800`; the isle's Night word, 161, read 1) and set the outpost's
  `Hired` by hand (`gameflags.py n164=3`). Walking south down the pier's neck, the leader stepped on row 71:
  "Shapes climb out of the silt onto the pier. Ssurrans!" appeared under the stone emblem. Six "Ssurran Raider"
  figures appeared on the lower platform (foepos: five at 13 HP, the frenzied one at 27), and the fight began.
- I fought it as it came (`PT_NO_EDIT=1 fightout.sh`), with the arena party at levels 7 to 10:
  - the first run took 5 rounds: 6 kills, 123 damage dealt and 33 taken, and Cilla was left at 1 of 15 HP;
  - the replay took 4 rounds: 131 damage dealt and 22 taken.
- **First build: the dying raider spoke mid-fight.** His trigger (row 70, if `Raid fought`) fired in round one,
  when a member stepped on row 70 in combat. I moved it to the neck's top (row 68), behind the party, and added
  `dead Raiders`. In the replay the counter (word 167) read 16 after the fight, since it counts hits, as the tunnel's
  did. Walking back north, the leader stopped on row 68: "One raider still breathes. 'Our hatchlings....' it
  hisses. 'The house keeps them under the floor....'" That came after the "Fight over" line.
- Isle word 166 read 3 after both (bits 0 and 1: `Raid fought`, `Heard the raider`).

## The house

- By day (`clockset.py 180000`), the patriarch's opener was "So the raiders are dead. Good! Here is what the house
  promised." The party's money went from 585 to 1,085, and word 164 went from 3 to 7 (`Paid for the raid`, read
  from the isle's `Raid fought` through `shared`). "What did they want here?" got "Plunder, and meat. Ssurrans
  are no better than animals." Talking to him again got "You have your ceramic. The house remembers who served it."
- The captain said: "So you cleared the docks. Not bad, for hirelings."
- Talk menus: number keys pick a line every time. Clicks on the lines missed twice here (see the guide's talk menus).

## Water

No new water on the docks: barrels and crates only, as in part 1's notes.
