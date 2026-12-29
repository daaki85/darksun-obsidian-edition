# 29 December 2026: the parts of 3.0.4 not played before

Under test: the release branch at `eb914f70f`, on Dark Sun Recompiled built from it for both games. Daaki asked for these plays before the
release. Nothing was saved after a test edit.

| Game | What was done | What came of it |
|---|---|---|
| Shattered Lands | two maps saved by the area editor (97 and 98), three doors each, walked through from area 2 | 2 to 97, 97 to 98 and 97 to 20 all work both ways |
| Wake | two maps saved by the editor (90 and 91), three doors each, from Tyr | 50 to 90, 90 to 91 and 90 to the Mines (56) all work both ways, and the view follows the party in the Mines |
| Wake | House Gazit's quest from its start (`ravager-fayina-key`, levels 6 and 7, Balanced), by the desert road to Tyr | Bohumir calls, answers, comes back when he isn't followed, and walks to Acar's house. Three psurlons beaten in 5 rounds by weapons, 21,000 experience shared. Acar's thanks, his chest of gems and his greeting afterwards are as written |
| Wake | Storm of Vengeance at 1920x1080 by a 30th-level water cleric in the thieves' fight, everyone at 250 hit points or more | acid rain in the first two rounds (1d4+1, friend and foe), then lightning on four foes (8d8, half on a save) |
| Wake | Elemental Swarm, the same way | the Greater Water Elemental comes, fights for the party and draws the thieves' blows, which miss it. It hit a Thief for 26 (6d6) |

One member's hit points were raised in memory during the psurlons' fight (1 to 64). Another fell and got up afterwards.

**Learned**

- `startat.py` within the same area leaves its walk triggers round the leader. A step onto one puts the party back, which looks like a key that
  does nothing: walk round by another column.
- The psurlons are on side 8, and `ravfight.py tabfight` counts side 7 only: it says the fight is over at once.
- `ravroute.py` stops when its click falls on the open combat log. Close the log with `l` first.
- **A storm seems to block sight**: with the caster under it, Elemental Swarm was refused at three spots (NO LINE OF SIGHT), and went through at one of them in
  a fresh fight with no storm. Dust Cloud and Wall of Fog do the same. Cast the second spell first, or load again.
- The wide camera moves between turns. Look at the picture before each aim: a spot on the street can be a roof a round later.
- An editor's map shows the party in the middle only with the Loader running.

Not played: the storm's hail and wind on this build (seen on 28 December), the swarm for the other three elements on this build (the same).

Water: none new.

**The richer maps and the new shines joined** (`efe19ceb0`, Recompiled at 1920x1080): Shattered Lands' pens and volcano (1Bh, 34 28) and Wake's Tyr
opened, walked and showed the inventory right, with the maps' new colors and the magic items' shines on at once.

**The dark violet hood** (`c42cc5b11`, Recompiled `b777fb1` at 1920x1080 and DOSBox): an elf who is a Preserver and a Thief, man and woman.

| Game | Where | Seen |
| --- | --- | --- |
| Shattered Lands | DOSBox: the pens, the inventory, the fountain's fight; Recompiled: the fight, the creation screen | dark violet everywhere |
| Wake | DOSBox: Tyr, the creation screen; Recompiled: the thieves' fight (Ar'Anda hidden and seen), the creation screen | dark violet everywhere |

Not looked at: a fight in Wake and Shattered Lands' creation screen on DOSBox.

- In the first try at Wake's fight the hood was bright pink. The copies in the mod's `dos` folder were older than the Loader's code, and
  `ravload_recomp.sh` kept them, so `OWNCOLOR.DAT` had no dark violet. The Loader itself makes them again when its code
  changes, so players don't meet this. The script now makes them again too (`KEEP_COPIES=1` keeps the old ones).
- Set a member's classes in memory (`sheetbyte.py`) before the fight's first picture: changed later, the figures keep the old outfit for a while.
- In Wake a party in its plain figures means the dice log isn't attached, or `settings.json` has no `game_dir`.

**A played 3.0.3 / 0.3.3 updated to 3.0.4 / 0.3.4** (mod `b7d405563`, Recompiled `636ea6c`, Linux): the released 0.3.3 download unpacked beside
fresh copies of both games, started with its own button, both games built, played and quick-saved in the old version. Then 0.3.4
unpacked beside it (packed here with the release's own script and the 0.3.3 download's build tools), `dsun.ini` copied, **New version** chosen, both games built, and the old quick saves loaded.

- 16 files of the player's came over (options, Journal, named saves). The old version showed the bright purple hood, the new one the dark violet, in both games, with no
  file cleared by hand.
- The new mod unzipped over a copy of the old folder makes its colors anew too (`OWNCOLOR.DAT` and `OWNHOME.DAT` read, not played).
- To play a download as a player does: a `HOME` of its own, a `python3` with tkinter first on `PATH`, and an X display of its own. The Loader finds the
  other game beside the first.
- A script of your own must not be named like a Python module (`nt.py`): Python 3.12 runs it for `pathlib`.
