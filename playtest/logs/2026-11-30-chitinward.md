# Test log: the Chitinward (thri-kreen only armour), 2026-11-30

Under test: branch claude/thri-kreen-armour (uncommitted), DSCLOG.EXE rebuilt with nasm. Save: pens-after-arena.
Plan: put the Chitinward chest, arms, legs in memory into K'ratchek's pack (setitem rec=), put them on through the
inventory, read the AC line; then try a piece on Cermak (human), expect "Cannot use this item".

## Shattered Lands (pens-after-arena; DSCLOG built with nasm, buildcheck OK)
- setitem.py made K'ratchek's chatkcha (item 19) the Chitinward chest and Cermak's quarterstaff and sling (18, 17)
  the arms and legs, in memory.
- Cermak (human preserver/gladiator): the arms on his arm slot, and the legs on his legs: CANNOT USE THIS ITEM each.
- K'ratchek (thri-kreen fighter/druid/psionicist): arms, chest and legs all put on. The game's AC (acs.py and the
  inventory's AC line): 0 with none, -4 with all three (chest 2, arms 1, legs 1).
- K'ratchek given Gerakis's plain Arm Armor (type 7): THRIKREEN CAN'T USE, as before. Put back.

## Wake of the Ravager (ravload.sh ravager-after-ambush; DSCLOG2 built with nasm; the Loader's OBJEX2.GFF of the run
has objects 22740/22742/22744 and Gamemaster Yiss's RDFF 531 with the three +2 pieces after his tri-key piece)
- ravsetitem.py made Thy'rokh's chatkcha (item 10) the greater chest (22740:2, its power 176, Free Action) and
  Ar'Anda's items 1 and 3 the greater arms and legs (22742:2, 22744:2), in memory.
- Ar'Anda: the arms on her arm slot, the legs on her legs: CANNOT USE THIS ITEM each.
- Thy'rokh (thri-kreen): chest, arms and legs all put on; the inventory's AC line 0 with none to -7 with all three
  (chest 3, arms 2, legs 2), -5 with the legs off.
- Thy'rokh given combatant 3's plain leg armour (type 62): THRIKREEN CAN'T USE, as before. Put back.
- Not seen in play: Free Action working from the chest (the same power and item field as the Urik team's Armor +3
  of Free Action), and Yiss dropping the set (his fight is deep in the Underdark; the copy's record checked instead).

Nothing saved; both DOSBoxes stopped by pid.
