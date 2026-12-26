# 24 December 2026 · What the transfer to Wake loses, and a trial of carrying it

**Under test**: `ravtransfer.py` as in 2.22.0's drafts (512f1275), then a scratch copy with a trial patch (not in the
repository). DOSBox 0.74 only, Recompiled not tried. The plan went to Daaki; nothing in the mod has changed.

**The save**: `trap-user`'s SAVE01.SAV changed in a copy: Lex's items 293, 2, 8, 21 and 243 made the Unsent
Letter (30063), the Messenger's Scroll (30058), the Golem's Heart (4627), the Moonscale Chest (4631) and a stock Long
Sword (1013) with another name (Bloodwrath), +2 and a spell on a hit; flag 138 (the last battle won) set in SAVE 29.

## As it is

The party in Wake's CREATE CHARACTERS, Lex's inventory, the dice log attached:

- Unsent Letter: its name, no USE icon (object 14063; Wake shows USE for a paper only from 30000 to 30999: compares at
  file 996ABh, 99760h, 998B3h, 9A819h).
- "Messenger's Scr": cut at 15 letters (`ravager.NAME_KEPT`).
- The changed Long Sword: "Obsidian +2 Longsword", no spell (`ravtransfer.item` goes by the object's number alone).
- Flags and numbers (SAVE 29, 30 and 31: 101, 400 and 80 bytes) are not read by the transfer.

## The trial, in a new game

- The three chunks written beside CERA in the roster; `_ceramics_pass` wrote the chosen facts in number 195: the log said
  so at START GAME, and a talk in a test map (area 53) tested bit 0.
- The letters numbered from 30100, a script with the words registered (6Dh) in every area's master: USE icon, and the
  Unsent Letter read in Tyr.
- A `has` test on `ravitems.own_object(30063)`: true with the letter carried. Only the layouts' language lacks a way to say it.
- The sword given a number of its own (9900 on, as `own_picks` does for the stone pick): "+2 Bloodwrath", its spell's icon.
  Whether the spell goes off on a hit wasn't tried.
- A long name on two rows of ITEM_NAMES: "Messenger's Scroll" whole, with no helper change. It just fits the box.
- **A slip of the trial**: 30100 is also a figure's picture (BMP) in Wake's RESOURCE.GFF, so the scroll showed a
  person. Check a new number against RESOURCE.GFF's BMP as well as OBJEX.GFF.

Not tried: saving and loading afterwards, taking the letter in a talk, Recompiled.

## For the next play

- A level 3 party dies in Tyr's ambush. For a test, member HP held at 150 and the Draxans' at 1 in memory
  (creatures at DS:19C9h, 31h bytes, HP +0, side +15h 7), then `ravfight.py tabfight 90`. Never save after.
- The fight's level-ups open spell picks: EXIT (205,147), then EXIT in the box (130,92).
- After `startat.py --rav` the dragon picture waits for a click (`ravclick.py 160 100`), and the tool says that the leader
  "did not step" though the jump was made.
- The lips in Wake's Look box start the talk: at (222,102) with the man at (190,73).
- Water: no new area.
