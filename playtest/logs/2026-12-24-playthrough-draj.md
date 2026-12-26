# 24 December 2026 · Playthrough before 2.22.0: the City of Draj

**Under test**: `obsidian-edition` at f2316707, then with the playthrough's own fixes (pull request 1536 and the second round). One of five
plays side by side, in three rounds. Times are UTC. Notes as they were written; `/tmp/play` paths and `keep-` pictures were on the machine
and are gone. 

Build f2316707, SL DOSBox, SAVQ01 (war-won A, raised party of four).
- 07:41 News from the serf, real talk, every answer; n168=1. (Save's own leftover second serf 20336 taken off by script; "BAD GPL EXIT" from it, known.)
- 07:46 Fields: jump to (33,88), walked to big drain; messenger 4 met there with 2 slaads, letter 4; fight 4 rounds, 6 kills, took 96.
- 07:59 Sewers: guards (stock) 12 killed; ring at (90,46) rested for real, healed; then jump to (121,41)
- 08:05 (test artefact: jump.sh doesn't clear n219 bits 0-4: Cuetzal by day, no Izel. Own copy fixed.)
- 07:55-08:12 Market by day (11:00): Dyer, Potter, Weaver (n168 1027), Ylakez (1475, n214 112), Izel, Hungry Woman (10 ceramic), Slave, Bartender (jar 2, Pehtucl's jars, sleepers) by real talk. All lines in order, right faces.
- 08:15 FAULT 1 (seen twice): night falls with the party in the market, the lane at (40,57) brings the night's people, but the night watch lets the party walk right up (no "Get home"/"Stop!"). A real arrival by night speaks. Cause: areastory.dusk places people but their sight orders (1Bh) were given by the map's script on arrival, while they were away.
- 08:19 Fixed (areastory.py, orders given again after 25h). Same steps on the rebuilt game: the watch spoke at (78,60).
- 08:27 Pen by the south gate freed at night by 'We've come for the captives', pegs (USE by look), 5,000 XP. Xicotencatl by night: jaguars, pen (n168 8163)
- 08:32 Dawn: gameclock +7 to day, lane (40,87): day people back; the smith called out at (40,70) on foot (his sight order given again: fix works both ways).
- 08:40 Villa by day: door guard, Ydris (all but the deal), Kalkin by real talk (knew the party, letter 4 given, 2,000 squeezed), robbed: 3 rounds 193/48; letter and necklace looted
- 08:47 Cuetzal in the office lets the party take the tally (n195=35)
- 09:00 Izel: tally (5,000), letter (5,000), pens' key; old pens: guard's new line, Pehtucl in his cell, Kurzak in chains, four captives freed (5,000)
- 09:15 Night: Xicotencatl leads in; cages, trapdoor, Chimali all by real talk; Niobe told
- 09:22 Alliance's ring rested (by its lower stones; Cocoton stands beside it)
- 09:30 Queen's bargain by real talk; warriors of stair, garden, basin left once back in the passage; wash priests sent away in her name; captives behind the kitchen (5,000)
- 09:40 Bowl turned on Maxtlixoco (Known from the queen): 24 HP, fight 3 rounds, 192/102; Moonlight, helm, moonscale looted; golem + 2 Elite Guards at once: 3 rounds 308/101
- 09:52 Smith: full pack: 'You can't carry any more!', heart kept
- 10:05 Stoneheart forged (Heart forged set). Grate: the crowd scene, then down. Sewers: way out, first Yes left for the fields. Teaquetzl: serf, 7 pages, 10,000 XP; pen, cell and garden folk there on the next visit. Journal: 8 of 10 finished; golem's heart shown open only because jump.sh cleared n170 bit 6 (test artefact); House Tsalaxa's bargain stays open (never told Ydris).
- 09:21 Other choice, from quick save 08 by jump into the villa: Balint's tally given to Ydris by real talk: 5,000 XP, tunnel promised, House Tsalaxa's quest finished in the Journal. Tunnel not walked.
NOTE on times: labels after 08:20 were guessed and run ahead of the clock. True: pen 08:20, Izel 08:37, pyramid 08:42, golem 08:57, grate 09:09, home 09:11. "8 of 10 finished" above should read 9 of 10.

## Round 2 (true UTC times)
- 10:55 Quick save 10: Moonlight and Moonscale chest on Cromwell, Stoneheart on Balthbeorn, Jaguar Helm on Finster by real clicks; Moonlight reads THAC0 11 by day, Stoneheart 1.5x1d6+13, THAC0 6; the helm gives Blur (Effects page). Cromwell (Fighter/Preserver) and Balthbeorn (Fighter/Druid) get CANNOT USE THIS ITEM for the helm.
- 11:05 Market by day, after the crowd scene: a second Potter, Dyer, Weaver, Hungry Woman and a Neighbor stand by the grate for good and join the party's fights. Two guards struck: Moonlight d20 19, 1d8+2, hit for 5 = 2+2+1; Stoneheart 4+5+3+8 = 20.
- 11:17 Crowd leaves as the party climbs down; proven from quick save 7 (scene, down, up again: one of each). Commit a4d54a7e
- 11:27 Tally to Ydris by real talk, 5,000 XP; tunnel walked: straw (60,90) -> fields (87,67) and back in by (84,68)
- 11:38 Old pens: Pehtucl who was killed before: scared (CHA d20 14 under 20): key free, guards still; paid 2,000 (3,986 -> 1,986), key given, he and four guards fight. Without the money no pay row. (My teleport put the party in the wall: fight not finished.)
- 11:19 After the basin stops (quick save 7): Bartender, Weaver, Dyer, Potter first lines; the Dyer's sister and the Potter's pot asked further. Bartender's and Weaver's later answers not opened.
- 11:44 Pyramid, quick save 9 (queen trusted): Maxtlixoco fought as he is by Computer Control, healed first by the save: 4 rounds, 3 kills, 175 dealt, 122 taken. Insect Plague lies on the garden after the fight and still hurts and frightens whoever stands in it (the spell's own time).
- 11:49 Bowl carried (No to breaking, Yes to Chimali; STR made at once): flag Basin carried, mul's line, Tectuktitlay's line; bowl gone from its foot.
- 11:51 Golem and two Elite Guards straight after, no healing: 3 rounds, 297 dealt, 67 taken, nobody died (Cromwell at 1 HP). The golem leaves the flesh body again.

## Round 3 (true UTC times), branch box-C-3
- 12:20 start
- 12:22 Hidden school (save 08's party, 20:00 by gameclock, jump to (53,77), walked up): Tlotipec speaks first, every question, Goodbye; with 'never met Xicotencatl' set by flag: "We'll stop it.", 2,000 XP told and given once.
- 12:23 test_draj_way_in.py: 10 passed in 72 s.
- 12:24 Tlotipec killed by a blow (1 round, Psychic Crush tried): n218 bit 4; his three pupils stand where they were; the villa's Slave: 'He used to come after dark ... I'm still waiting for him.'
- 12:27 Pyramid by night in robes from the gate on foot: roar, hall watch, garden guards, Tionaca speaks first; every question; trusted, then (flag put back) refused: "The warriors on the stair will not trust you, either." Quick save 5 = queen's wish known, neither trusted nor sold.
- 12:34 Queen sold to the stair guards: n169 bit 8, they let the party up; Tectuktitlay; Maxtlixoco 'So the queen's been plotting?' and all fight. Quick save 6 = just before him.
- 12:38 That fight at full HP by Computer Control, no spells prepared by hand: LOST in round 7 (7 of 11 killed, 365 dealt, 401 taken), the title screen came.
- 12:47 From quick save 6 again with fightout.sh (memory edits): won. Bowl: used from (68,48) (from (65,51) NO LINE OF SIGHT), first try "It needs stronger arms!", second breaks it; n169 bits 10, 11.
- 12:52 10,000 XP told and given, golem and two Elite Guards (fightout.sh). Quick save 4 = after it, queen sold, bowl broken, captives still in their cells.
- 12:56 Queen sold, basin broken: 'You sold me to Maxtlixoco, and then you stopped his basin? I do not understand you. Go!'; killed by a blow, n218 bit 7.
- 12:58 Ending 1 (bowl broken, queen sold and dead) from Teaquetzl's serf (jump): pages in order, 10,000 XP once; Journal agrees.
- 13:01 Ending 2 (bowl broken, queen sold, alive): 'Queen Tionaca hasn't forgotten who sold her. She has plenty of time.' Serf walked up to; the double opening of his talk in ending 1 was my say.sh over his own greeting.
- 13:03 Gem's chest by night (Izel away), leader's pack full: 'You can't carry any more! You put everything back.', chest still there.
- 13:10 One cell freed (dropcell.py): gem taken, clicked into the obelisk (11,83), picture lit, hums on a second use; n168 bit 15.
- 13:17 Llod's Rod (put in the pack by script) used in the hideout: I wish for travel, Market of Draj.
- 13:14 Set down beside the lit obelisk in the market.
- 13:20 Chimali struck: he, Cocoton and Nauhyotl fight together, all three killed (fightout.sh), n218 bit 5 (Alliance gone).
- 13:22 Casting party B: a talk left with 'We're leaving' halfway up the stair, a step on: the Jaguar Warriors attack (4). castfight.py with plans/max.txt, nobody protected.
- 13:27 Won in 4 rounds, 4 kills, 244 dealt, 29 taken, nobody down: one Fireball (4 hit, own party clear), Hold Person twice, Hold Monster twice; Cilla once crossed out by a hit. The stair's Jaguar Warriors stand 2x4 in the passage, so nearly only Gerakis strikes.
- 13:28 Not reached: Maxtlixoco with the casting party, Maxtlixoco before Chimali's part, Xicotencatl after Chimali's death, the grate's last patrol, the ending with the queen neither trusted nor sold.
Quick saves kept as /tmp/play/C/r3-*.SAV: obelisk lit (3), bowl broken and queen sold (4), queen's wish known (5), queen sold before Maxtlixoco (6). Rows 2 to 6 have their old saves again.

## Round 5: the queen neither trusted nor sold (true UTC times)

- 14:43 Quick save 5 (r3-queen-wish), healed by healparty.py. Tionaca by real talk: 'You again...', why, 'We don't trust you.' -> 'The warriors on the stair will not trust you, either.' Neither trusted nor sold.
- 14:44 Garden's east door on foot: the two Jaguar Warriors (Computer Control, 2 rounds, won). SMALL FAULT: 'The Jaguar Warriors step in front of you' comes again in mid-fight when a member's path crosses the trigger's squares (Finster, one warrior still up).
- 14:47 Maxtlixoco spoke at (71,50) on foot; 'What does that basin do?', then 'Get away from that thing!': fought as he is with the queen untrusted: he, 1 Elite Guard, 2 Moon Priests, basin's and stair's 5 Jaguar Warriors. Computer Control, full HP, no preparation: WON, 6+1 rounds, 9 kills, 567 dealt, 172 taken (of 368, 47%), nobody down.
- 14:48 The bowl can't be used while the high templar's Insect Plague and the party's own Blade Barrier lie on it: 'NO LINE OF SIGHT' (a cloud blocks sight, known); an hour or two later (gameclock) it can.
- 14:54 Bowl used from (68,48), two failed tries ('It needs stronger arms!'), third breaks it; Tectuktitlay's line.
- 14:56 A step on: 10,000 XP told and given (each member 10,000, halved over two classes), the stair shakes, golem and two Elite Guards: Computer Control, healed first: 3 rounds, 3 kills, 351 dealt, 110 taken.
- 14:58 Tionaca met again on foot, neither trusted nor sold: 'You broke his golem, too? I begin to like you. Go, before he finds another one.'
- 15:02 Out by the stair and the pyramid's gate on foot, 23:00, into the market.
- 15:04 Grate: a step on it at (24,51): Jaguar Warrior 'There they are! Tectuktitlay wants their hearts!'; Elite Guard, 4 Jaguar Warriors, 2 Drajian Guards, Moon Priest: 4 rounds, 8 kills, 417 dealt, 69 taken.
- 15:10 Down the grate (Yes) to the sewers, on foot west to the wrong end (28,93), slimes and a slaad on the way (2 fights). The way out is (120, 91-93).
- 15:12 (120,92) 'Do you want to leave the sewers?' Yes leads up to the old pens (4,9), 'The pens are quiet...'. The fields are the north pipes (67/86/96,1). Back to quick save 6.
- 15:15 Quick save 6 (drain), east again over the crossing (116,22) on foot, 3 more small fights; stopped at (103,25), short of the north pipe (87,1). Time nearly up: jump to Teaquetzl (11).
- 15:17 Serf (jump, say.sh): 'It's true...' -> 'My brother!...', six pages: bowl, pen, Balint's grain, 'Queen Tionaca says nothing to anybody. She smiles when Tectuktitlay isn't looking.', villages, 'he has seen your faces'; 10,000 XP once. Journal: sleepers and Home finished; heart, grain, Tsalaxa open (rightly), old pens and pyramid captives never opened.

## The golem's black rubble (true UTC times)

- 15:33 r5-maxt: with the Insect Plague and Blade Barrier lying on it the bowl can't be used at all from any side tried (NO LINE OF SIGHT, 8 tries); clock put 3 h on: broken at the first try from (68,48).
- 15:34 A step on: 10,000 XP, the message, golem and two Elite Guards, the fight starts at once; Computer Control 3 rounds, 3 kills, 308 dealt, 150 taken. 'The golem breaks apart...' shown when it falls; but the heart lies in object 1101, the RED BODY as before (picture).
- 15:38 FAULT: golem left the red body (1101): body_of_far read the monster kind from the sheet's +16h; it is the creature record's +16h (in memory: record 17h=23, sheet 0). Repaired in dsclog.asm, built.
- 15:53 After the repair (three fights): black heap (4231) where the golem fell; the eye opens it, the heart taken with Shift+T ('Cromwell takes Golem's Heart'), guards' bodies as before; name was 'Dead Body', now Rock (to be seen in play).
- 15:56 Quick save and load with the heap: still there. Out by the pyramid's gate on foot (Yes), into the market, back in by the gate: the heap and all bodies gone.
- 16:02 r5-maxt with flags Basin done/broken set by hand and the plague lying there: the step brings the golem and two Elite Guards and the fight STARTS (the first state read said fight_on 0, a few seconds later 1). Healed by healparty.py, Computer Control: won, golem dead, heap named 'Rock' (usable.py), heart in it.
- Unit-tested, not played: the Jaguar Warriors' line said once (flags 219 bits 11 to 13).
- 16:10 The golem without a fight, on the older save (bowl whole, basin flags set by hand, the Insect Plague between the stair and the
  party): golem and two guards stand there, `fight_on 0` after two more steps. Cause, read in DSUN.EXE: command 35h (5DF:152Bh) starts a fight only
  if somebody of the party's side has a foe within 24 squares **in sight** (the overlay's 281Fh, the sight test 20:0A4h), and a cloud blocks sight.
- 16:16 Repaired in the map (each step in the garden calls the fight again while the golem stands there): the same save and steps, and the
  fight is on at the next step, the golem struck in the plague.

## Round 7: people killed out of order (true UTC times)

- 16:22 up with quick save 1 (war won, party A)
- 16:29 Tlotipec asked on a first visit (22:00): vouches, 2,000 XP; Xicotencatl at the temple gate: 'Tlotipec told me about you.', in to the cages. The pen never heard of.
- 16:31 Trapdoor walked, Chimali greets by sight, struck by arrows, dies; Cocoton and Nauhyotl fight: 2 rounds, 83 dealt, 14 taken, n218 bit 5.
- 16:33 Xicotencatl after it: 'I sent you to Chimali, and now there's blood on her floor!'. Captives (teleported there): call by sight.
- 16:38 Priests washing them fought (1 round), 'Which way?' offers only the hall (no hideout). 'That hall's never empty...', hall watch fought (1 round), then 'Run!': 5,000 XP once, Journal finished.
- 16:39 Market and back (jumps): Xicotencatl not at the gate, by his cages; the hideout empty, sick wizards too. Part 1 done.
- 16:40 Ydris never met, struck in his study by night: 3 rounds, 3 kills, 15 taken; Tsalaxa finished in the Journal (never opened before).
- 16:44 Balint by night asked to open; Cuetzal's jar, 'How much', 'Where': told; by day in the office the tally (Ydris dead, no word of him anywhere).
- 16:46 Balint by day, called by sight: 'We have your tally.', 2,000 + one store: 984 to 2,984 ceramic, 3,000 XP, grain finished, tally gone.
- 16:51 Hungry Woman next: 'They shut the window right in front of me!' (one store open that day). 22:00, Balint in his office is silent by sight, 'You have your money. Get out...'; struck: 2 rounds, 2 kills, 0 taken, keys thrown to the street, +625 XP, no second story reward.
- 16:53 From before the kill: Cuetzal then 'You killed him!...', no knives. Again from quick save: after the bargain the back door by night (100 ceramic, Yes): 5,000 XP more, Balint gone.
- 16:55 Night market after the back door: three Hired Knives stand in the alley; Cuetzal: 'My father ran! In his nightshirt!...'
- 16:58 Izel by day, never met (Ydris dead, Balint run off, no letter, no tally): struck, dead in round 1, n218 bit 2. No quest of hers opened or changed. The load of quick save 7 before it did nothing (Cuetzal's talk was open), so 'Izel dead with the tally in hand' was not played.
- 16:58 Stop. Quick saves of the round kept in keep/r7; the old rows are back.

## Round 7: the Jaguar Warriors' line, a casting party (true UTC times)

- 16:20 start
- 16:23 Quick save r3-queen-wish: garden east door: line once, the fight starts on the click, warriors killed in 2 rounds; Finster, Balthbeorn, Cenna crossed the squares in mid-fight, no second line. n219 bit 13.
- 16:27 Same with a Dust Cloud laid on the door and warriors first (out of a fight, from (93,44)): line once, fight starts on the click all the same (they stand beside the party).
- 16:29 Stair (63,61), teleported to (65,58), Dust Cloud on the stair: line once (n219 bit 11), the fight starts on the click (the first warriors stand two squares off: seen through the cloud), leader crossed row 61 again in the fight, no second line; 2 rounds, 4 kills.
- 16:32 Lower stair (63,69): Nauhyotl shamed by real talk places the two warriors; the stair guard halts the party, Goodbye, a step on: line once (n219 bit 12), fight, 2 kills in 1 round.
- 16:35 'Line said but no fight' set by flag (n219 bit 13; a cloud can't bring it about here, the warriors stand beside the squares), out by the gate and back in on foot, quick save and load: at the garden door the guard halts the party again, Goodbye, over the squares: the fight starts at once, no line. A real refusal of the fight not brought about.
- 16:39 Casters-B (jump into the garden at (78,50), walked to (71,50), 'Get away from that thing!'), castfight.py with plan p7: his Blade Barrier opens on the party: no line of sight out of it, so nobody can cast; stopped there.
- 16:43 Again from the quick save, casters stepping out first (tools/cf2.py): by round 4 one Moon Priest killed; one Flame Strike (11), one Fireball (43), Hold Person saved or refused; six turns 'crossed out' (hit before the turn); Gerakis 12/148, others 36-80. Being lost: stopped, the rest by fightout.sh (memory edits).
- 16:50 Maxtlixoco won by fightout.sh, his Blade Barrier still lying. Bowl's flags set by hand (n169=-13312).
- 16:51 One step: 10,000 XP told and given once, the message, golem and two Elite Guards; the fight starts at once with the Blade Barrier lying there.
- 16:55 Golem: Gerakis' axe 77 of 96, then Cermak's Fireball kills it (it rolls its save as anybody): 'The golem breaks apart...', XP once. It also caught Cilla (0 HP) and K'ratchek: my plan's 'strong' rule doesn't spare the party. The last Elite Guards by fightout.sh.
- 16:57 Black heap 'Rock' where it fell, 'Gerakis takes Golem's Heart' (Shift+T). With the party standing on the heap the eye doesn't open it: walk off first.
- 16:58 Stop. Rows 5 and 6 have their old saves again. Kept: r7-casters-maxt-dead.SAV.

## Round 7: the walk home, the patrol behind clouds (true UTC times)

- 16:20 start, hard stop 17:00
- 16:26 r5-grate: a step on the grate (24,51): the Jaguar Warrior's line, the patrol comes, fight
- 16:36 Sewers: the crossing of stones (101-105, 24-28) reads blocked most of the time in memory: the game shuts and opens these squares itself several times a second (NPC paths), so a walk tool that reads once finds no way (round 5's stop at (103,25)).
- 16:38 North pipe (87,1) by foot from the grate's arrival (121,41), nobody met: 'Do you want to leave the sewers?' Yes: the fields (33,93). An hourglass pointer picture stays at the click's place till the mouse moves.
- 16:40 Fields on foot to the north gate: the game's own six guards ('Escaping gladiators! Stop them!'), 6 killed with fightout.sh; the gate opened by USE (one click), (66,1) 'Do you wish to leave this area?'
- 16:44 The field's north gate leads to the desert (map 10, (34,94)); two pairs of Bulettes on the way (fightout.sh), its north edge (40,1) 'Do you wish to leave this area?'
- 16:45 Teaquetzl (53,96) by the desert's north edge, by night to 10 o'clock; the serf calls at (53,89): six pages (bowl, one cell, Balint, queen, villages, faces), 10,000 XP once, he goes; a step on nothing again. Journal: Home, basin, Ylakez, pen, count finished; heart, grain, Tsalaxa open.
- 16:50 Last patrol with one Dust Cloud over the alley (Balthbeorn, 4th level, a real cast): the line, 8 foes come among the cloud's gaps, the fight STARTS (some foe seen).
- 16:52 FAULT: row 8 again, the party put north of the grate (24,48), three Dust Clouds (Balthbeorn, real casts) over the alley down to row 58, on foot onto the grate: the eight of the Last patrol stand at rows 56 to 61, fight_on 0, and the next step asks "Do you climb down?".
- 16:54 The same wait went on: "No" to the grate, and seconds later the fight was on by itself (the warriors had walked up to the party through the cloud). "Yes" would have left them behind.
- 16:56 Tried repair (a trigger over the alley, (22,40) 5 by 20, that calls `fight` for both bands once "Grate passed" is set): from the quick save made in the cloud (r7-clouds.SAV) still no fight and the grate's question, the eight beside the party. Either the save keeps the market's old triggers or the repair doesn't work: not settled. A fresh arrival to test it was not finished (clouds not cast). Not used.
- 17:00 Stopped. Ydris's men and the Isles' ambushes not played. No water met.
- 17:05 Repaired inside the grate's own trigger: the save in the clouds again, the eight come and stand there (`fight_on 0`), and the next step on the grate starts the fight.

## Round 9: Maxtlixoco beaten by a casting party (true UTC times)

- 21:51 casters-B (Gerakis, K'ratchek, Cermak, Cilla) in the garden with Stoneskin, Haste, Mirror Image, Blur, Protection from Evil and Free Action up; no memory edit in the fight. Helpers d1ce379f.
- 21:52 First try, Hold spells first: Maxtlixoco and the Elite Guard save, one guard and one warrior held. The priests' Insect Plague then hurts every caster before each turn, so every icon is crossed out. Given up in round 3.
- 22:02 Second try, damage at the priests first: Flame Strike and Cone of Cold in round 1, Fireball and Lightning Bolt in round 2. The Elite Guard, all the warriors and both priests dead by round 3.
- 22:07 Maxtlixoco alone against the party: his Blade Barrier, Flame Strike and Lightning Bolt take down Gerakis, K'ratchek and Cermak. He stands in his own barrier, out of every spell's sight, and it hurts him too (36, then 32).
- 22:13 Cilla walks off, calls an Earth Elemental, heals herself 20, calls a lesser one six squares from him. He comes out to strike it, and her Magic Missile (18) kills him at 16. Cilla has 36 of 60 left. She gets her own quarter of the 9,000 XP, 825 in each of her three classes with the ability bonus; the three who are down get none.
- Hard, and fair: every one of his spells can be answered. The fight ended and began again at round 1 twice while clouds hid the sides from each other; no foe was healed and nobody was lost by it.
