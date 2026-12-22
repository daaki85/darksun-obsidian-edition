# Test log: Ar'Anda's Shadowseeker in Wake of the Ravager (2026-12-04)

Under test: branch claude/ravager-aranda-short-sword. On load, the Loader's dice log should make the
Longsword +1 in Ar'Anda's hand (object 633, which her psionicist class can't use) Shadowseeker.
Save: ravager-after-ambush. Build: the Loader's copies made by ravload.sh (RAV_LOADER=1), with SL's pictures.

## Run 1 (ravager-after-ambush, loaded with the Loader's copies and the dice log)
- Before the dice log attached: Ar'Anda's item 2 type 97 (metal long sword), right hand, +1, name 26 ("Longsword").
- Dice log: "Ar'Anda has Shadowseeker in place of the Longsword +1: a psionicist may not use a long sword".
- After: item 2 type 102, right hand, +1, name 261, power 14. Inventory: "+1 Shadowseeker 1D6+5 T14"; item box
  "Metal +1 Shadowseeker", 22000, the spell's icon, 1D6+1/1D8+1, the night-steel picture; INFO: USEABLE BY Ar'Anda,
  Terrannus, Thy'rokh, Gerakis.
- Her effects after the swap: none. Taken up and put back in the right hand: effect 25 (Detect Invisible) on her.

## Run 2: does a load put the power on?
- Reloaded ravager-after-ambush, the swap again, then the game's own SAVE (Tab, the disk, SAVE, slot 1 in the test
  copy) and LOAD of it: her effects still none. So the game puts a readied item's power on only as it is readied.
- The record the game writes when she readies it: 000000000d0019000f00 (owner 0, caster 0, spell 13, effect 25,
  handle 0, 15). The Loader now writes the same record with the swap (defaultparty.rav_blade_power).
- (F5 in the sequel is SOUND EFFECTS ON/OFF, not a quick save; pressed again to put it back.)

## Run 3: the swap with the power (the fix)
- Fresh load of ravager-after-ambush, the dice log attached: the swap's line, item 2 type 102 in the right hand,
  and the effect record 000000000d0019000f00 on her (count 1).
- Taken up on the inventory screen: the game took the record off (count 0). Put back: one record again (count 1),
  as the game's own readying makes it. Nothing doubled.

## Result
Ar'Anda starts with Shadowseeker in the right hand, readied with its Detect Invisible, and may use it; the item box
reads "Metal +1 Shadowseeker", 22000, 1D6+1/1D8+1, the night-steel picture. No memory edit was made for a test;
the test saves were in the work folder's copy only.

Pictures: [the item box](files/2026-12-04-aranda-shadowseeker-box.png), [INFO's "Useable by"](files/2026-12-04-aranda-shadowseeker-info.png).
