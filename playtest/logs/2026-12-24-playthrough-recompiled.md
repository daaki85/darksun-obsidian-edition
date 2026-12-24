# 24 December 2026 · Playthrough before 2.22.0: Dark Sun Recompiled

**Under test**: `obsidian-edition` at f2316707, then with the playthrough's own fixes (pull request 1536 and the second round). One of five
plays side by side, in three rounds. Times are UTC. Notes as they were written; `/tmp/play` paths and `keep-` pictures were on the machine
and are gone. 

- 07:44 build still compiling (load 12); DOSBox side first
- 08:16 program built. SL fountain-user, DS_WIDE=0
- 08:46 spells round 1 on Recompiled (fountain-user, memory edits): Fireball, Stinking Cloud, Web, Grease, Dust Cloud, Fog Cloud, Produce Fire, Flame Strike, Ice Storm, Insect Plague; weapons, backstab hide: no missing function. DS_LOG=full made 7 GB in 30 min: off
- 09:06 spells round 2: Entangle, Quicksand, Lightning Bolt, Cone of Cold, elementals, Wall of Fire, Rainbow Pattern, Dust Devil, Flame Blade, Shillelagh, Spiritual Hammer, Monster Summoning, Ironskin, Barkskin, Bless, Dispel Magic, Fear: no missing function
- 09:08 program ended with code 0: my own Escape opened EXIT and a click took it (not a fault). Lists: two 'inside' notes not in inside.txt: BDDEC (probe_scroll after its near call), CA1B5 (F015:18E5): both carried on rightly
- 09:24 rest-no-call-user on Recompiled: rest at the ring, night, inventory/use/view/effects/map/save/load windows, F5, F9, DOSBox save loaded: no missing function
FAULT 1 (mod, both engines): giants' isle, a save made by the chief's hut, loaded: the hut stands 256 pixels too far south. Its anchor is 178 rows up; the game keeps it in a byte and reads it signed at a load (+5 = 476+78 = 554, was 298)
- 09:28 wide view, giants' isle: whole at 3x; at 2.5x (startat 37 52 23) the chief's hut loses its left 18 pixels (FAULT 2: a picture reaching 98 from its anchor)
- 09:35 FAULTS 1+2 repaired (box-E), seen again: whole at 2.5x, in place after save and load
- 09:39 FAULT 3 far sands (19): the skull's right half laid on its left (1408,1088); fixed. Wide tour of 36 19 1 22 24 16 25 12: whole pictures, no missing function
- 09:45 Wake ravager-after-ambush: USE, inventory, effects, view, map; thieves by real talk, fight under Computer Control: no missing function
- 09:49 Wake: thieves' fight won (Magic Missile, disciplines, charm, wild fighting), XP, autosave: no missing function
- 09:53 Wake: Roost, room rented by real talk, walked, rest at the ring: healed; no missing function
- 10:05 Wake Aurumvorax save: key and door in 320 and wide view good; the beast stayed in its room, not fought
- 10:05 Wake wide view: Tyr, museum 3C, garden 34, Volcano Core 3F: whole, no missing function
- 10:15 FAULT 3 seen repaired (keep-skull-after)
- 10:20 Draj 38 40 41 46 47 48 wide view by jumps: whole, no missing function
- 10:25 market 46: night people out at 21:00, day people in at noon over the lane: good
- 10:27 village 16 nightfall over the lane: good; ride from 36 by the Old Pilot
- 10:28 skimmer ride 36 -> 49 -> 25 by the Old Pilot's talk (flag set in memory): good
- 10:30 Recompiled's quick save loaded in DOSBox: good
- 10:39 end: tests isles_staging, areanumbers, area_build pass but 2 needing tkinter

## Round 2 (box-E-2)
- 10:49 start: shop first
- 10:56 shop at Celgor's (selling-junk-celgor, Recompiled, 320): S offers 95, TAKE IT, 9 things sold, S again NOTHING TO SELL; staff bought, cahulaks sold 6960 by hand, an item priced 60000 sold for 36000, a stack listed 216000, a scroll bought, given to Cermak: no missing function
- 11:08 level pick mid-fight (fountain, XP edit): Lex picks a 2nd-level spell (Detect Invisibility) by the mouse: good. Fight by hand (Tab, Return)
- 11:15 Wake Aurumvorax (320): key, door, beast came, sword click started the fight; Ar'Anda's turn (Computer Control on in the save) stood still 3 min: Tab+Return, Q, E did nothing until Space (Computer Control off), then END TURN worked. Old pointer pictures left on the map in the eye/sword mode in the 4:3 view
- 11:15 SL fountain fight won by hand, 6 rounds, backstab landed, 6 levels, spell picks; after the fight the view stood 1,200 pixels north of the party (seen once)
- 11:21 SL creation whole (preserver, no kit, P-Kinesis): 5+2 spell picks, psionic pick, DONE, on the roster: good
- 11:39 village 16: night then day over the lane: night watch in, five Silt Runners in by day, they attack as the party comes near
- 11:46 giants' isle save by the chief's hut made and loaded in 4:3: whole; walking round the east side at square ~73,24 the game's own Ghost talk ('locked in my own dungeon') opened: whose trigger?
- 11:49 the Ghost's talk: startat.py's leftover box triggers (script 1) in the test save, not the game's: test artefact
- 11:59 save by the giants' chief's hut (37) and the warehouse (36): loaded in 4:3 (hut) and wide (both): whole; party behind, in front, both sides: right order
- 12:04 Wake wide 1920x1080: map, inventory, VIEW, USE, area map: good (ravager-after-ambush)
- 11:50 Wake, new game, Draxans' street fight on Recompiled (320), Ar'Anda taught all (edit): Prismatic Spray, Wall, Sphere, Laeral's Blade, Sunburst, Tempest, Volcanic Circle, Immunity to Undeath take hold; Lightning Storm, Sunstrike, Mystic Shield, Iron Body chosen but no line seen: not proven. No missing function
- 12:00 DOSBox: the hut's save and the warehouse's load whole
- 12:03 Wake 1920x1080: inventory, VIEW, USE, map, Notaku's Look box, talk and shop, SAVE by name (EXIT's SAVE saves and quits): good
- 12:05 Draj, Maxtlixoco's fight on Recompiled (casters-ready, jump to 48): his talk, guards and Moon Priests; Computer Control 160 s, not finished; no missing function
- 12:12 FAULT Wake: old pointers stay on the map with the combat log up, Recompiled 4:3 and DOSBox the same (keep-ghost-pointer.png, keep-ghost-pointer-dosbox.png); none without the Loader's log attached
- 12:15 end

## Round 3 (box-E-3)
- 12:18 start
- 12:27 Wake Aurumvorax, five fresh loads with the walk arrow (key on the door, 6, walk to it): no stop, fights of 1-2 rounds end by themselves
- 12:48 the same with the sword left on the pointer as the fight starts: STOPS at the first Computer Control turn (Gerakis), 3 min, no log line; Tab picks a foe, Return nothing, E opens EFFECTS; the walk arrow back: he strikes within seconds. Cause: Computer Control waits while the pointer is not the walk arrow (known for SL in DOSBox: PLAYTESTING-SPELLS.md)
- 12:35 SL: Cloudkill, Feeblemind, Chaos, Hold Monster (fountain-user, memory edits): good. 12:37 program ended by my own Escape (EXIT box)
- 12:56 SL fountain fight (casters taught all, foes 25 HP): Wall of Force, Domination, Summon Shadow, Monster Summoning III good
- 12:57 FREEZE, real: Ester's turn under Computer Control, right after she killed an Arena Guard; pointer, keys, all dead, picture still; game thread spins in ds1o_fn_08C69 <- 09215 <- 1C4CD <- CAF29 <- E8262 <- CA3B1 <- C9C29 <- C947D <- C8D77 (work/bt1.txt)
- 13:04 the freeze's cause so far: item lists. A creature record 33 named Kalzith (900 HP by my own hp.py) shares lists 462/477 with Arena Guards 17-19: the Loader's pickpocket.mend_npc_lists had moved "Kalzith's" things as the guards came. The dead guard's loot loop (CAF29) never empties his list
- 13:07 cause proven on a fresh load with no edits: Kalzith is off the map (his record 33 still named, 16 HP), his lists' numbers 462/516/477 are given to the new Arena Guards; mend_npc_lists still takes them for his
- 13:10 repaired: mend_npc_lists only for people on the map (e047de27), test seen failing without it. The old code run on the live fight moved the guards' armour exactly as before the freeze; the new does nothing. That fight then ended without a freeze (6 kills): the stop needs the dead guard's freed list number to be handed out again
- 13:12 loot after the fight: box opened on the remains, coins and a bow taken: good. 13:20 game menu entries inventory, USE, EFFECTS, EXIT box: good. 13:23 the program ended with code 0 on my click on QUIT
- 13:28 wide 1920x1080: SL fight (Erdlu Claw, Flesh Armor: power check, PSP spent), won, view on the party; Wake fight in the offices, 9 Draxans/soldiers (HP edits), won, Ar'Anda's 6th preserver level, Minute Meteors learned: good
- 13:37 game menu, all entries (wide): inventory, USE, EFFECTS, EXIT, load/save, preferences, map, box, party on one, arrow, eye, sword, return: good. No missing function in any run
not played: Chatkcha fire kill, caught pickpocket, Draj golem, Isles casters, wide creation, Wake rest and creation. End 13:38

## Round 4 (box-E-4)
- 13:47 start: build with ccc7c46
- 13:59 built with ccc7c46 and the round's helpers (8b128806, e4a2c004). r4/cross.SAV: war-won-C (last battle really won) edited in the file: the cahulaks in Cenna's hand made a Long Sword renamed Bloodwrath +2 with Shocking Grasp, Finster two letters (30063, 30058); transferred
- 14:01 Wake: the four added (Cenna 9/11 fighter/thief, Finster, Balthbeorn, Cromwell), START GAME; SL fountain run 1 on
- 14:03 Wake ambush: Cenna's Obsidian Bloodwrath +2 (1d8+2) hits a Draxan for 11 (+2 weapon) and Shocking Grasp 8; HP 140 -> 129 -> 121 -> 104
- 14:10 SL fountain: run 1 party beaten (5 rounds, title menu), run 2 won 6 kills view on the party, run 3 won 6 kills: view 952 while the party stands at 888 (off to the left); no freeze, 0 worn lines, no missing function
- 14:13 Wake ambush won (foes put to 1 HP after the sword's hits); Cromwell 11th preserver by real XP, spell picked; max HP 92 to 94 at the level and back to 92 as the spell was picked (seen once)
- 14:16 my click hit QUIT instead of SAVE: a new game again
- 14:18 SL fountain run 4: won, 8 rounds 6 kills, view on the party, 0 worn lines; run 5 with Lex at 1 HP to repeat run 3's view
- 14:22 Wake: second new game, ambush won again (foes 1 HP by hand); Unsent Letter (in the bag) opened by its USE icon: its words
- 14:31 Wake test map (area 71): the man knows the letter and the battle after a save, quit and load; letter taken out of the bag, then 'I have no letter'
- 14:33 after a save, quit and load: letter gone, battle known, Bloodwrath +2 in the hand, the Messenger's Scroll opens
- 14:26 run 6 (Lex at 1 HP, others 150, by hand): view at 952 with the party at 888 again, stays 64 pixels off as they walk (920 / 984); run 7 the same edits, the leader ended in view: good. 0 "counted as worn" lines and no missing function in all seven
- 14:06 dice log fault: Shocking Grasp's 8 read as "8 of the 17 rolled" of the other hand's hit, whose 17 then read "from Poison" (twice); repaired, 188dadcc, by a test; not seen again in play
an empty file named 83h 'X' 14h appears in the game folder 2 s after each startat --rav jump on Recompiled (14:13, 14:22, 14:27); none in the DOSBox players' folders
startat --rav: the dragon picture stays; Escape, then CANCEL, shows the map
- 14:35 end; no pickpocket, Chatkcha, Wake creation or rest, wide creation

## Round 5 (box-E-5)

- 14:44 Shapechangers' ruler (A's save before the ruler, Recompiled 4:3): his talk, 'We've heard enough.', ruler and five doppelgangers; party at 250 HP by edit, Computer Control: beaten in 10 rounds, title menu; no missing function
- 15:00 15:01 same fight, party's casters: Hold Person refused on a Doppelganger ('a creature, not a person'), Entangle by K'ratchek over the hall, Ruler and three Doppelgangers stuck, saves told: good
- 15:04 15:05 Ruler killed (foes 1 HP by edit), 8 rounds 6 kills; no missing function
- 15:07 15:08 golem (C's bowl-ready save, Basin done by flag): 10,000 XP, the stair message, golem and two guards walk up and stand 3 squares off, no fight begins (fight_on 0)
- 15:12 15:12 the same steps on DOSBox: no fight either
- 15:14 golem third load: the sword on the golem gives the red sign, no fight can be started by hand; under the pointer his whole figure goes flat black (seen once). Heart not reached
- Wake (14:42 to 15:11, dsun wide 1290x753): half-elf Fighter/Preserver Kornec (9 spells, P-Kinesis power, pick) and human Gladiator Hamonde (4 powers, pick / long sword / axe) made; both in the roster after a defeat and after the program was started again, added, START GAME
- Wake: maximum PSP rises in play: Kornec 0 to 24, Hamonde 24 to 52, Borzak 30 to 58, in the second fight, again after a restart; not again in a third jump. 'Ring Armor is left behind' told three times at DONE
- Wake: party beaten once in the street fight (defeat window, title menu); my click hit QUIT once; rest not reached (Reyhan not in his room after the Draxans' fight there)

## The new character's pick windows and the keyboard (evening)

- Recompiled, wide creation board, a Preserver's PSIONICS: Escape goes back to VIEW CHARACTER without the character in both games;
  in Shattered Lands, after three powers picked, E turns the window into the EFFECTS page, which doesn't close. Fixed in Recompiled
  (its pull request #363): no key press reaches the game while a pick button's window is up. A, E, Escape and Return do nothing, and
  the picks go on to the last.
- After DONE, the spells window. Shattered Lands in DOSBox and on Recompiled: Escape loses the character (INACTIVE CHARACTER).
  Wake on Recompiled: E puts hit points and PSP in the empty window, and Escape goes to the main menu. The unmodded Shattered Lands opens no window at DONE.
- On Recompiled the game went on inside the helper's call after that Escape (its count of guest interrupts stayed at 2), so the
  wide board's pick buttons lit up and opened nothing until the program was started again.
- Fixed in both helpers. DOSBox, both games: A, E and Escape do nothing in the spells window. Wake's psionics window after it holds too, then
  the character is on VIEW CHARACTER, where E opens EFFECTS as always.
- Shattered Lands in DOSBox: DONE clicked again beside the open spells window begins the picks a second time (extra spells), and the
  screen's EXIT leaves without the character. A quick double click on DONE does it in both games: its second press comes before the window is up
  and waits in the game's queue. The second click's release alone, over DONE, is enough, so the helpers drop a press with its release.
- Escape at the powers window's question left that window in the game's list, and it then took every click in its place on the next board.
- Fixed in both helpers and played in DOSBox, a preserver made after a quick double click on DONE: clicks on EXIT, DONE, STORE, the lists and
  the parchment, a right click, and A, E, Escape and Return do nothing in the spells window, the powers window and its question. The picks come once.
- The weapons window and its question, a gladiator in both games: the same. Up to four characters made one after another, each with its picks once.

## Round 9: the Chatkcha +1's fire on the final lists (Recompiled d282dcf, DSCLOG d1ce379f)

- Shattered Lands, `pens-after-arena`, `DS_WIDE=0`, the Cliff. Toma at 1 hit point and an Obsidian Chatkcha +1 for each member, both memory edits. Gerakis throws it: hit for 6, Toma is killed, Produce Fire burns where he lay,
  his death counts (n150 = 16) and the XP comes once. No "no function" line, and nothing new in `misses.txt` or `inside.txt`. Wake's throw wasn't played again on these lists.
- In the wide view `click.py` stops short of its point and the view scrolls: set `DS_WIDE=0` before `start_recomp.sh` for any play that clicks on the map.
- A click that leaves the pointer at (160, 3) on the title menu: click once inside the picture, (165, 150) on the screen, and it follows again.
