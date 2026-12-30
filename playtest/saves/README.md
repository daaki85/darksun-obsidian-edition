# Saved games for tests

Each folder is one save, as the game writes it (`SAVE01.SAV`, the slot; `CHARSAVE.GFF` and
`DARKSAVE.GFF` beside it, the last written at the save and copied over `DARKRUN.GFF` by LOAD),
made with this repository's Loader build of the day. `loadsave.sh NAME` copies one into the game
folder and loads it. Take all three at the moment of the save: a set without `DARKSAVE.GFF`
cannot be loaded in a fresh install (2026-11-01).

## Saves made in a play

- `kraxis-old` (2026-12-18). Shattered Lands. The old Loader has already
  spawned the commander without Dragonsbane in a shortened wave. Flag 272
  is set, 396 clear. [Replay](../logs/2026-12-18-kraxis.md#loading-a-battle-from-the-previous-loader).
- `kraxis` (2026-12-18). Shattered Lands. The ready-made party after a script
  warp from the pens to area 7 at 4,38. Walk west to 1,38 and say Yes for
  Kraxis' wave. The party is low-level. [Test conditions](../logs/2026-12-18-kraxis.md).

- `pens-scar-clone-old` (2026-12-08): a new game with the ready-made party made with 2.21.0's
  worldgear (Scar's third henchman and the trikal gladiator clones, objects 2611 and 2610, in the
  pens' things and creatures), through the arena's waves, Kurzak's Goodbye and `follow.py 29`: the
  party at his stop (1592, 520), the arena count 1. With today's Loader `kincheck.py` shows the
  clones made 229 and 181 (`worldgear.mend_kin`); `setcount.py 4` and a rest make the next trip
  Scar's ([log](../logs/2026-12-08-scar-third-henchman.md)).
- `pens-after-arena` (2026-11-01; its pens' people are made already, with the gear of that day: for a change to
  their gear use `arena-celgor-user`, whose pens are entered fresh): a new game with the ready-made party, through the arena's
  waves and out by the gate; in the slave pens (region 29h), Kurzak just met, party at
  (1672, 344). Cermak is a 2nd-level preserver. Nothing else done in the pens. Its
  `DARKSAVE.GFF` is a stand-in (2026-11-01): the set was taken without one (with a copy of the
  slot as `DARKRUN.GFF` instead), so the file is from another game at the same point, just out of
  the arena; the entities' timers may differ from the saved game's.
- `pens-kurzak-door` (2026-11-01): from `pens-after-arena`, the party followed Kurzak (follow.py 29)
  to (1592, 520), square (99, 32), where he says "All right, go through the door. There's a place
  to rest down the east hall...". The doors bordering the party's area (doors.py) are still
  closed. Its `DARKSAVE.GFF` is the one the save left in the game folder, which the DOSBox game did
  not rewrite at this save (dated 2026-10-28, 991 bytes: the install's own).
- `pens-kurzak-door-recomp` (2026-11-01): `pens-kurzak-door` loaded on Dark Sun Recompiled and
  saved again there at once (slot name RECOMP1), to check a save made by the program loads in
  DOSBox and the other way round. Its `DARKSAVE.GFF` is the one the load put in the folder (the
  program did not rewrite it at the save, as DOSBox doesn't).
- `pens-thornwall-rack` (2026-11-04): a new game with the ready-made party, through the arena's
  waves and out by the gate, Kurzak followed to his stop; flag 756 (Semyon's tip) set in memory,
  the party moved in memory beside the weapon rack and back, so Thornwall is on the rack (flag
  757). Party at (1816, 1384), the east passage by the locked door (113, 90). Semyon is not in
  his pen in it. Its `DARKSAVE.GFF` is the install's own (991 bytes): the game didn't rewrite it.
- `pens-fire-count4` (2026-11-05): from `pens-after-arena`, Kurzak followed to his stop and the
  party in the east hall's fire room (map 1896, 872; its door 115, 53 opened), with the arena
  count (the game's number 12) set to 4 in memory before the save, so the next trip is Scar's.
  Its Scar and henchmen were made on the arena's first visit, before 2026-11-10's gear (Scar's long
  sword, no helm or leggings; henchmen with bone axes and no armour): test their gear in a new game.
  Not rested yet. Its `DARKSAVE.GFF` is the one in the game folder (not rewritten at this save).
- `pens-after-scar` (2026-11-05): from `pens-fire-count4`: rested, called, into the arena, Scar
  killed there by Cilla ("This makes Cilla king of the pens!"), the waves fought and out by the
  gate; in the pens at (1816, 440). The arena count 5, flags 19 and 759 set, 807 clear: the
  champions' bout is due on the next trip.
- `arena-celgor-user` (2026-12-05): Daaki's own autosave on Dark Sun Recompiled (`SAVQ06.SAV`, "Auto - Day 1,
  00:12 - after a fight", saved here as `SAVE01.SAV`) of a new game with a party of his own (Gerakis, K'ratchek, Cermak,
  Cilla), just after the arena's opening show fight (Celgor the defiler and the rampager): the party at the gate
  (488, 168), Celgor's body in the arena with his Bone Dagger. Walking in starts the Announcer and the first bout. Its
  `CHARSAVE.GFF` is the folder's (written earlier than the autosave), `DARKSAVE.GFF` the install's own (991 bytes).
  No memory edit. Made for the crash on opening the inventory after the loot (logs/2026-12-05-lantern-site-clash.md).
- `pens-new-chest` (2026-11-06): a new game with the ready-made party, made with the Loader of that
  day (Pehtucl's Cloak of Protection in the chest beside him, the chest's USE command in the pens'
  master script: pehtuclchest.py; the chest itself made before its shut type: `shut.py` after
  loading), through the arena's waves and out by the gate; in the pens at (1816, 440), Kurzak's
  greeting answered Goodbye. Nothing else done. Its `DARKSAVE.GFF` is the one in the game folder
  (not rewritten at this save).
- `ravager-after-ambush` (2026-11-20): **Wake of the Ravager** (`ravload.sh ravager-after-ambush`), a new game
  with its ready-made party, the opening talk (3, Return x4), the party up the street into the ambush (3
  Draxans and a templar), won by the game's own Computer Control (the inventory screen's small screen icon
  by each character box: on for all four, then off again before the save): "Each party member receives
  10000 experience points!". On the Loader's patched copy with DSCLOG2 (the fixes of the day), no memory
  edit. Thy'rokh leads; Terrannus at 1/64 HP, Gerakis 143/165, Ar'anda 48/48, Thy'rokh 75/75 (she rose a
  level). The street in Tyr outside Uhubito's; the Harbinger's Roost (a room, a rest, 25 cp) to the
  southeast. Its `DARKSAVE.GFF` is the install's own (991 bytes: the save didn't rewrite it).
- `ravager-roost` (2026-11-20): **Wake of the Ravager**, from `ravager-after-ambush`: walked (the arrow keys) east
  along the alley north of the Harbinger's Roost, two thieves fought there (Computer Control; won), into
  the Roost by its north door (the arrow on the doorway's steps, world ~1621, 1330), talked to Reyhan the
  innkeeper (the look pointer on him; a room 25 cp), saved beside him before renting. **Terrannus is dead
  in it** (the thieves' fight; status 7), Ar'anda 1 HP, Gerakis 32, Thy'rokh 59/75 (a 7th-level druid).
  No memory edit. Its `DARKSAVE.GFF` the install's own.
- `ravager-arslan` (2026-11-28): **Wake of the Ravager**, from `ravager-after-ambush`: Uhubito talked to, the
  beggar, then Arslan's errand taken (asked for help from the Veiled Alliance: 1 "I'm Thy'rokh", 3 "She thought I
  was from the VA", 2 "No, but I want to join", y). Quick save (F5), no memory edit. Next on the walkthrough:
  Acar and Boric.
- `ravager-fayina` (2026-11-28): **Wake of the Ravager**, from `ravager-arslan`: Fayina's deal taken (her door: the
  look pointer on the shut door near world 1858, 1460, then walk in; talk 1, 1, 1, 2, 3, then goodbye). Quick save,
  no memory edit.
- `ravager-fayina-key` (2026-11-29, made on Dark Sun Recompiled): **Wake of the Ravager**, from `ravager-fayina`:
  Acar's deal (Boric given his note), Fayina told (the knock, the storeroom key in Thy'rokh's pack), in
  Fayina's room. Quick save, no memory edit; loads in DOSBox. Next on the walkthrough: the Templars' storeroom.
- `ravager-templar-offices` (2026-11-29, made on Dark Sun Recompiled): **Wake of the Ravager**, from
  `ravager-fayina-key`: the thieves' fight won, the party outside the Templars' offices, just south of their
  north-east door (leader at world 1936,196), Fayina's storeroom key in Thy'rokh's pack. No memory edit. That
  door says THE DOOR WON'T OPEN in DOSBox and on the program alike when the key is carried to it: drop the key
  beside the door, a look click on it (it goes on the pointer), then a click on the door.
- `ravager-storeroom-done` (2026-11-29, made on Dark Sun Recompiled): **Wake of the Ravager**, from
  `ravager-templar-offices`: the storeroom opened with Fayina's key and its chest emptied (money 6100), the party
  inside the storeroom. No memory edit; loads in DOSBox. Next on the walkthrough: Sirah by the offices' south door
  (world 1569,387) and the knock.
- `ravager-offices-chest` (2026-11-29, made on Dark Sun Recompiled): **Wake of the Ravager**, from
  `ravager-storeroom-done`: Sirah's orange (third talk), the knock (twice, then once), the overheard talk and the
  grey chest in the offices' southwest room emptied (money 6200). No memory edit. Next: Oberhan in the north-east.
- `ravager-oberhan-done` (2026-11-30): **Wake of the Ravager**, from `ravager-offices-chest`: Oberhan's talk done,
  the party in the Templar building's east wing before the curtained cabinet. No memory edit. Its CHARSAVE's GREQ 1
  is the whole map; copied into another slot (SAVE04, its GREQ the east wing's) it shows the portal's view bug the
  `portal_view` fix mends (logs/2026-11-30-ravager-kalaobuta-reload.md).
- `ravager-aurumvorax` (2026-11-30, made in DOSBox from `ravager-offices-chest`): **Wake of the Ravager**, the
  Templars' offices: Oberhan talked round (5 "The Draxans plan to kill you all!", 2 "the evidence is in that
  room"), his key dropped on the floor by his table; the Aurumvorax (object 521) waits behind the east door. To bring
  it out: the eye (two right-clicks), a look click on the key (game 201,92, camera 1448,0: the key goes on the pointer,
  mode 3), then a click on the door (277,100): the door opens with the Aurumvorax beside it. Ar'Anda and Terrannus
  are at 1 HP. The party is on Computer Control: its fights run themselves, and in the meeting room
  (2026-11-30) a member's Charm Mammal on Kalaobuta ended the fight and took her off the map with her loot; turn it off,
  or reload, for the walkthrough's loot.

## The user's saves

Only the user's `SAVE01.SAV` came with each of these: its `CHARSAVE.GFF` and `DARKSAVE.GFF` are
`pens-after-scar`'s (it loads and plays), except where said.

- `fountain-user`: the user's save "templar fountain" (2026-11-08): the slave pens, Pehtucl leading
  the party to the fountain, the ambush a moment away (its speech comes on loading). The ambush's
  fight: Pehtucl, 4 Arena Guards and a Guard; the script also sends every guard of those kinds in
  the region hunting (GPL 145 at 0xE99). A click on the speech (160,30) puts it away and the fight
  starts; `fightout.sh 120` then finishes it (about 11 passes, 6 kills).
- `trap-user`: the user's save "trap" (2026-11-08): the party (Lex, Jenna, Ester, Seneca) in
  Pehtucl's room, beside his chest (leader 136,1400; the chest about 200,1393 on the map, at screen
  200,95 with the camera 0,1296). A game that came to the pens before 2.14.0: its chest was the
  game's plain one (type 31h), shut by the Loader since.
- `rest-no-call-user`: the user's save "rest no call" (2026-11-11): the party (Cromwell,
  Balthbeorn, Finster, Cenna) by the fire room's ring (leader 1960,840; the ring at screen 205,120
  with the camera 1728,736). Flag 497 set (the Trustee's key used on a door): resting brings no
  call.
- `semyon-rack-user`: the user's second "rest no call" save (2026-11-11): Semyon saved and told of
  the shipment (flag 756), the pens' weapon rack (2599, at 779,550) emptied by the party before it:
  Thornwall had nowhere to go (`rackcheck.py`).
- `grate-user`: the user's save "slave pen grate" (2026-11-11): the party (Cromwell leading) at map
  (56,152) beside the sewer grate; `walkto.py 60 100` brings up its menu (Y, then 1 rip, 2 hack).
  Rip it open until it gives, walk to it again, Y: 8,000 XP and the sewers, the Tari ratmen's toll
  at once. (Dark Sun Recompiled hung on PLEASE WAIT there until recompiled #27, 2026-11-29.)
- `sewers-entry`: grate-user's party just down the grate (2026-11-29), the Tari toll answered: the
  sewers' first rooms, Churrr north.
- `sewers-worshipper`: made on Dark Sun Recompiled (a quick save; it loads in DOSBox the same), the
  party at (632,1304) west of the double gates, just past a talk with a Tectuktitlay worshipper.
- `temple-gate`: the same party at (744,1240) before Mikquetzl's temple gate (closed). The wheel left
  of it (698,1210) opens it: step back first (`route.py 696 1272`, else the leader's figure catches
  the click), then the look pointer on the wheel's rim (screen 116,80 with the camera at 584,1136) and
  Use. The wheel right of it, at 813,1265, opens the door at 856,1368. Mikquetzl stands inside at
  680,1112 (`whereis.py mikq`).
- `temple-open`: made on Dark Sun Recompiled, the gate up, the leader at (696,1272). `route.py 744
  1192` and Mikquetzl talks (1, 1, 1, 1, 1: a fight).
- `mikquetzl-dead`: made in DOSBox from `temple-open`: Mikquetzl and both waves of worshippers
  killed, the party at (712,1128) in the temple; the bone crank is next.
- `daughter-freed`: made in DOSBox from `mikquetzl-dead`: the wheel room opened with the bone crank
  (Cromwell keeps it), its chest emptied, the chief's daughter untied (2,000 XP each), the party at
  (792,840) beside her. `walkto.py 936 984` at the guard's gate brings the Tari guard's talk (Y).
- `skull-temple-attack`: made in DOSBox: the chief asked to save the temple (his talk's 4), the
  party at (1560,1032) in his room. North to (1560,808), then `route.py 1640 712` starts the fight.
- `temple-saved`: made in DOSBox after the fight and the chief's reward (the Helm of Contemplation in
  Cromwell's pack, 5,000 XP each), the party at (1720,872) by the Skull Temple.
- `warren-gate`: made on Dark Sun Recompiled, the party at (936,984) just through the Tari guard's
  gate (1, 1, 1: "Gladiators? That changes things."; Yes, he goes ahead to the chief).
  `route.py 1544 1064` walks on until the Warren Chief stops the party and talks.
- `legcrusher-fountain-user`: the user's save "legcrusher fountain" (2026-11-11): the party at
  square (68,94) before the fountain; Legcrusher's fetching speech comes on loading (with the
  Loader's fountain branch: his lines, then a fight with him alone).
- `selling-junk-user`: the user's save "selling junk" (2026-11-11), for selling the party's mundane
  items in one go. Its number 138 is 0: since 2026-12-20 the Loader takes the pens' defiler off the map at the load.
- `selling-junk-celgor` (2026-12-20): `selling-junk-user` with the game's number 138 at 5 in the save (its SAVE
  chunk 30, the 200 global numbers, word 138), so the pens' defiler is there as Celgor (his pen, 1576,888) for
  `openshop.sh`, `kalprobe.py` and pictures of him ([log](../logs/2026-12-20-kalzith-gone-on-load.md)).
- `doorway-blocked-user`: the user's save "error doorway blocked" (2026-11-11): the party (leader
  1576,600) in the corridor south of Kurzak's entryway; the door's leaves open but square 99,34
  shut on the walk map, Legcrusher at 1704,328 with his fetching order. With the Loader's
  `dsloader/kurzakdoor.py` the square opens within 10 game seconds and Legcrusher comes. Its
  `CHARSAVE.GFF` and `DARKSAVE.GFF` are `selling-junk-user`'s.
- `crash-on-door-user`: the user's save "crash on door" (2026-12-06, the 2.21.0 test build, Dark Sun
  Recompiled; its `DARKSAVE.GFF` the install's own): the slave pens (29h), party at (1400, 1512) in the
  room with the plant and bench. Gerakis's backpack list was left empty, most likely by the S sale (thing 517, first
  item 9999): with a Loader before 2026-12-07, `walkto.py 1112 1512` stops the game for good there
  (`qsave.py state`'s main_ticks still); with the fix the list is given back as it loads and the party
  walks on (logs/2026-12-07-freeze-empty-item-list.md).
- `mirlon-stuck-user`: the user's save "Milron stuck" (2026-12-30, 3.0.4; its `CHARSAVE.GFF` and `DARKSAVE.GFF` are `pens-after-arena`'s): the
  slave pens, party at (632, 856), Mirlon beside them on the way to Pehtucl, who is dead. The gem is given (512), Pehtucl's offer heard (551),
  Semyon back in his pen. Kurzak's call is open (number 136 at 11: most talks only speak of it; set it to 1)
  ([log](../logs/2026-12-30-mirlon-after-pehtucl.md)).
