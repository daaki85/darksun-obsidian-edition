# 24 December 2026 · Playthrough before 2.22.0: the Grey Isles

**Under test**: `obsidian-edition` at f2316707, then with the playthrough's own fixes (pull request 1536 and the second round). One of five
plays side by side, in three rounds. Times are UTC. Notes as they were written; `/tmp/play` paths and `keep-` pictures were on the machine
and are gone. 

SL, DOSBox, save `temple-saved` (Cromwell, Balthbeorn, Finster, Cenna). Times UTC.
- 07:44 startat 0x0A 85 22, Laussa: "Where is the tunnel to the Grey Isles?" answered. The sage (area 7) too.
- 07:49 startat 20 95 40, walked the ridge cut to 126,38: Far Sands (3,40), night. Stones message at column 13 once.
- (A route.py killed by its timeout in the middle of a view drag left DSCLOG's drag on: the view stuck, teleport's camera undone. A middle press and release mends it.)
- 07:54 Hadra at night, all her answers up to the job ("We don't have time" then "We'll look for him"), n151 52. Garr too.
- 07:57 The camp crate: lantern, key, Windlash in the leader's pack (which it filled: 12). Rest at the fire: 8 hours, day.
- 07:59 Out by 126,56 to the Cliff by day. Toma heard to the end: 1,000 points once; with the leader's pack full "You can't carry any more!", no cord; asked again with another leader: the cord, once (n150 14).
- 08:07 The locker with the key: Arrowbane.
- 08:20 The raid beaten: 8 kills, 35 points each.
- 08:16 Hadra given the cord: left at "Where is he?", back ("You've got Toma's cord!"), "Keep it.": 1,500 points once, cord gone, she left; Garr: "I got my wages, thanks to you." Journal: Hadra's brother finished.
- 08:23 The Cliff: Hadra stands by Toma, "Find a cure", "Ask the lamp keeper in the tunnel."
- 08:27 Through the arch (103,21). Boat message at 25,65, "The stones ahead shift" at 60, the elemental at 63 (weapons +3 and foe 1 HP by memory edit): 2,500 a member.
- 08:31 The Old Watcher: all his answers, 2,000 for the islanders once; warning sign, seal, the fall 3,000 once, the great sword under the rubble; promised to tell his brother.
- 08:34 Lamp 3 first: "The light falters". Then 1 to 5 in order: "All five lamps blaze at once!" (n152 990). Rest at the fire (8 hours), the keeper's box disarmed by Cenna.
- 08:38 Through the crawlway on foot: both lines, area 36.
- 08:39 Merchants' Isle at 19:00: gate barred (words), the gate guard, the dock guard caught out ("You said... you said... Bah! Enough!"), three doppelgangers changed and were killed: 975 each. n178 0, 5, 14.
- 08:42 The Skimmer Pilot by the pier, twenty ceramic, the ride (map 49: deck, sail, sand moving, pilot by the mast), landed at the village (22,58), night.
- 08:43 Village at night: lane watch at 14,57 and the same hunter at the shaman's fire; the shaman, "Your lane guard is sitting by your fire": the hunter changed and died (975). The shaman's story, "We'll get them out", 'salt road'. **No Journal entry for the promise** (isles-pens opens only by the dying raider or the cages seen).
- 08:45 Dirssa: the champion fought and killed, Dirssa hears the party, twice.
- 08:47 Clock +10 (memory), then over the lane at column 38 on foot: lane watch gone, night flag off, five runners at the landing (their 35%).
- 08:49 FAULT (old build): the five runners put out at dawn stand by the party for minutes and never attack (keep-runners-idle-before.png). Cause: areastory.py gave sight orders (1Bh) on arrival only; one given to somebody absent is lost. Mended (7d30c56d).
- 08:51 New build. FAULT: "We'll get them out." to the shaman opened no Journal quest; mended (6f7e518f).
- 08:55 Merchants' Isle by day: relic trader hails (shop), house agent hails, all answers, in by the gate on foot.
- 08:56 The patriarch: bargained 500 to 650, hired; Journal isles-raiders opened. Captain, matriarch (as a stranger), daughter.
- 09:01 Clock to 21 (memory): the raid on the pier at row 74 (foes 1 HP by edit), the dying raider at row 71, isles-raiders done, isles-pens open. Clock to 9: paid 650 once; hatchlings, "We never said anything about a floor."
- 09:04 Pens: 'salt road' alone leaves the door locked; the guard bribed (100), door open. 09:06 the young freed, the house guards' ambush fought, isles-pens done.
- 09:07 The daughter at the landing: the plea; isles-heir opened. Matriarch after it. Old Pilot: isles, cages, black ruins, then "The Druid's isle.": map 49, Druid's isle (61,79). Back by the strip at 61,84: 49, then 36 (69,82).
- (The view jumping to 1720,0 there was the test's own pointer left in the screen's top right corner by a click made while the map loaded.)
- 09:11 Village by day: five runners placed on arrival attacked at once (control). The shaman thanked the party: 1,000 once.
- 09:16 Clock 21 and 9, the lane at column 38 on foot each time: night flag on, off; runners put out at dawn attacked (keep-runners-attack-after.png).
- 09:19 From the save before the village (SAVQ03): the shaman's promise opens isles-pens (n172 bit 9).
- 09:21 Other side from SAVQ05: "We'll keep quiet." (1,000), the matriarch's "Come in, and close the door" talk to the end, isles-heir opened; isles-pens stays open.
- Water: none for drinking marked on these maps by the play; jars at the Cliff hold Lotulis only.

## Round 2 (the merged `obsidian-edition`, branch box-A-2)
- 10:51 The patriarch pays: his line and the narration share a box, then the answers come up with nothing over them (keep-patriarch-pays-before.png). The narration taken out (1cbe5970): his words stay over the answers, "What did they want here?" answered, 650 taken (keep-patriarch-pays.png).
- 10:55 "Keep your thousand.": "Ask me again when your purse is empty."; the matriarch: "The girl who pours my husband's wine heard you refuse..."; "What if we tell your husband?", and the patriarch: "Is he? My wife never mentioned it." once.
- 10:57 The thousand taken after all; "What young?..."; the matriarch "Come in, and close the door".
- 10:58 The young freed all the same, isles-pens finished, the captain's ambush fought (foes 1 HP by edit), "I paid you a thousand to say nothing, and you robbed me all the same!", the matriarch "My husband's guards are looking for you. Get in here, quickly!", the house agent "You robbed the house, and you want work?"
- 11:04 From the kept secret: the ride to the village, five runners at the landing beaten, the shaman's cold line and Dirssa's.
- 11:08 Dusk in the village (clock by memory to 17:59, 18:00 come by itself): over column 38 on foot, the lane watch stands at 14,57.
- 11:12 From before the village (never edited): the Skimmer Pilot HP 25/25, ride 36 to 16. Dawn over the lane: watch and fire hunter gone; dusk again: both stand there, both talk.
- 11:15 "We'll get them out.": n164 bit 3, isles-pens OPEN. "Your lane guard is sitting by your fire.": the hunter changes.
- HP 1/1 in the look box: the test's own `hp.py 1` (fightout.sh) writes 1 HP on everybody on the map, friends too, and a save keeps it. With no edit: Patriarch 15/15, Pilot 25/25, Shaman 30/30, hunters 13/13.
- 11:18 "He looks up -- and runs at her!": he waits while the eye is up; with the walk arrow back he changes and dies.
- 11:24 Giants' isle from box B's "cove" save, map left and entered again: the cove fought (foes 1 HP), n187 before the walk out 131. The chief could not be attacked: ten clicks with the attack pointer from his foot, red sign each time.
- 11:30 From B's "home" save (signet and relic flags by hand, n178=7168): real rides Druid to giants, wind jar at the high stone (n175 bit 12), giants to ruins, the coal (n176 bit 5), the tomb's helm (bit 2), ruins to Druid, "Here's the helm, and all four jars.", "We'll wait.", "There. I should've finished it years ago.": n189 bit 11, isles-helm DONE (keep-helm-enchanted.png); talk again: "Not yet. But the skin on his arm is soft again."
- 11:36 Rides Druid to ruins, ruins to giants, giants to the merchants' dock.
- 11:38 Maze from B's "cells" save: past column 46 on foot the prisoner is gone; the dark hall's five; the crack (123,5) on foot to 119,50; the glass's words; the mirror door by the look box, walked through; over row 67.
- 11:41 The ruler unbound ("We've heard enough."), Computer Control: the party of 5th and 6th levels dead in 5 rounds, 117 dealt, 220 taken, 3 of 7 killed (Ruler AC -8 with cloak, mirror images). Again with healing and foes at 1 HP: the thing on the floor, 15,000, out by row 71 to the ruins.
- 11:47 "home" again: the Druid killed (one round; the game takes 39,542 XP from Gerakis): isles-helm DONE "The helm never got its magic. The Druid died first."; the boy: "All my father ever did was grow thorns, and you killed him!" The Pilot killed: the tiller takes the party to the merchants' dock, and there asks for the Druid's isle, then the giants' isle.
- The log says "Gerakis is now a 6th level Gladiator, max HP 94 -> 120" again after a ride (keep-level-lines-again.txt).

## Round 3 (branch box-A-3)
- 12:20 "39,542 XP" is the log's own: the "home" save loaded over the maze's has a later clock, so the log saw no load (tracker, _party_check: names the same, clock not back) and told the difference of the two saves with the next kill. Druid killed again from "home", the sheets read every 10 ms: every member GAINED (Gerakis 39,878 to 40,378); the log said "XP: Gerakis -19790 ... (for Druid 2000)".
- 12:24 Level lines told again: a real way out, ruins (12) to the ride (49), read every 4 ms: DS:0BC9h is 4 for 6.8 s, and in it the sheets hold an older copy (level 6, 120 HP, 53,863 XP), then the right ones again. The tracker told the rise as new levels.
- 12:33 The old pilot's talk ride to the giants' isle: levels told again. FAULT, seen: the log says for ever, twice a second or so, "Celgor's Quarterstaff is now held... / Cermak's Chest Armor is now counted as worn..." (204 lines and counting while nobody moves): Celgor isn't here, his record (33) is one of the slave pens' left behind.
- 12:33 'cove' save again on the new build: chief at 65,33 on his seat, attack tried.
- 12:40 The chief CAN be attacked: from four squares off every click gives the red sign, from beside him (66,34) the chance shows ("Behind 9+ (60%)") and the blow lands, on his trunk, 25 to 30 pixels above his foot (14 above it: red). Cilla hits him for 8: "I let you sit by my fire! Everybody! Step on them!", n187 131 to 143. The ten clicks of round 2 were all from too far off or too low. (One click hit K'ratchek, who stood before him.)
- 12:49 "cove" again (new build), the chief attacked from 66,34 (first blow lands on K'ratchek once more, the next on the chief) and the whole camp beaten (foes at 1 HP, party healed: memory edits): "The ground shakes as the chief falls. His pouch splits, and 800 ceramic pieces roll out!", nine giants, 1,650 each to Gerakis; n175 19 to 27 (Giants fought). The erdlus and the gardener stay. Journal: isles-cove still OPEN "The chief wants it gone.", isles-flower still "Light the pyre on the shoal, and wait for the giants to call."
- 12:54 The gardener after the chief's death: "Ask the chief who I am. He's known me..." of a dead chief (keep-gardener-chief-dead-before.png). He cuts the flower all the same: 2,000. Journal: isles-flower done; isles-cove mended (new build).
- 12:55 By the pilot's boat to the Druid.
- 12:59 Pilot: 'I sat here through that whole fight...'; talk ride giants to ride to Druid on the new build: no level, HP or PSP line told again.
- 13:03 New build: 'hall-ruler' over the Druid's isle, then row 8 (later clock, 20,318 XP more for Gerakis) over it: not a line in the log, XP on the sheets as saved (no bonus).
- 13:05 Row 8, the old pilot's ride ruins to giants, as at 12:33: record 33 is Celgor's again, not on the map; no line about his gear or Cermak's, no level told again, Cermak's armor in the worn list, staff and sling held.
- Not played: the matriarch after the giants were fought; "Caught out" roads.

## A bed at the shaman's fire (true UTC times)

- 15:29 SAVQ04-village-arrival loaded: village by day, none of the trust flags.
- 15:31 SAVQ03, on foot from the merchants' isle (36, 119,58) over the shallows into the village by night (real exit): fire hunter at 83,48, lane watch. Fire used: 'The hunters keep their eyes on you...', twice; Look says 'Fire equipment' (as every fire).
- 15:36 'Pens freed' by hand (n164 bit 7), the rest real: the shaman's 'Was it you?', 'It was us.', 1,000, 'Then the tribe owes you. Eat with us, and sleep by my fire.' The fire asks; No: clock 299800 as before; Yes: 328600 (8 hours), 'Script: the party rests', +8 to +9 HP each.
- 15:38 A second rest at once: 357400, 11:17 by day, HP full. Colours go to day a tick later; the fire hunter still sits there by day and lane watch 14,57 stands (they go when the party crosses the dusk lanes, row 37 or column 38).
- 15:39 'Fire mask' talked to ('Leave me. I am watching the fire.'), slept beside him 19:17 to 03:17: he stays, and the shaman's 'Your lane guard is sitting by your fire.' is there after the rest; he runs at her, a doppelganger, dead in a round, 100 XP each.
- 15:42 Shaman struck by the party (HP 600 by edit) with trust won: in the fight, on a member's own turn, the fire still asks; Yes: 'NO RESTING DURING COMBAT', clock unchanged. With Computer Control on, the eye opens nothing.
- 15:46 Only 'Relic given' (n178 bit 11, by hand): asks. Only 'Pact' (n189 bit 12, by hand): asks. 'Village roused' with 'Pact': 'You can't rest here, after what you did to the tribe.'
- 15:48 Words: by day nobody but the shaman is at the fire, so 'The hunters make room for you' isn't true; and with the cages opened but the shaman not told, 'The hunters keep their eyes on you' goes against a hunter's 'I know your smell now, and I will not hunt you.' Both rewritten.
- 15:48 New words (82bdcb83), game rebuilt, village save of 15:33 again: refusal, ask, two sleeps to 11:17, HP full, the light day. On foot over column 38: hunter and lane watch gone. Slept 11:18 to 19:18: night, nobody new; over column 38 again: both there.
- 15:56 A villager really struck ('Hunters! The unscaled are killing us!', n172 bit 7), the fight won (foes 1 HP by edit), 'Pact' set by hand: the fire says 'You can't rest here, after what you did to the tribe.'. SAVQ09 is now the village by night (before any flag); round 5's own is in old/r5saves.

## Round 8: the Isles' ambushes, plainly and behind clouds

Two players, side by side. Their first build laid the second triggers over the ambushes' own squares, which kept every ambush from coming; both found it, and
the rest was played on the repaired triggers.

### Without clouds

- 17:19 FAULT, seen: cliff, 22:00, in from 58,50 on foot to 70,50, 71,53, 67,46: no message, no floater, n150 14 (Flock never set). With the new first trigger (63,38,12,26) taken out of the game's list in memory and the same walk again: the message, eight floaters, the fight, n150 15. The big box over the ambush's own swallows it.
- 17:18 Cause: DSUN.EXE 9400h walks the box list and stops at the first box that holds the square (one-square triggers have a list of their own, asked first). The new boxes stood first in "triggers", over every ambush's own. Mended: last in the list; the cliff's two and the maze's two in one box. A test for boxes hidden whole.
- 17:21 New build, cliff 22:00, the same walk: message none (the cliff has none), 8 floaters, fight at once, n150 15; members moved about in the fight, won in 2 rounds.
- 17:25 Second cause, found on the ruins: the game's list has its own order (insert at DSUN.EXE CEC0h: a new box goes in ahead of the first with column and row both the same or higher), so "last in the layout" still put the yards' boxes first. Laid in pieces beside the ambushes' lines; the test sorts as the game does (the same 11 boxes in the same order as memory).
- 17:28 West spawn 12:00 from 50,60 to 42,60: message once, 5 spawn and more, fight at once, over in a round, 6 kills. 17:32 East spawn from 77,60: the same with foes at 40 HP (edit), members stepped over 83: no message again, 2 rounds, 6 kills; walked about after: nothing.
- 17:35 Floaters 22:00 from 64,69 north: message once, 4 floaters, fight at once (foes 40 HP), 3 rounds; walked on over 54-60: nothing.
- 17:39 House guards ('Pens freed' by hand, n164 128): from 96,64 to row 61: Torches line once, captain and 4 guards, fight at once (40 HP by edit), 6 rounds, party walked 88,62 to 90,70 in the fight: no line again; after it nothing (n164 1176). The key line first is the jump's: the lock had not been opened.
- 17:43 Cove 12:00 from 98,40 to column 103: message once, 6 spawn and 2 erdlu-side kills (8), fight at once (30 HP), 2 rounds; west over 102: n187 129 to 193 (Cove cleared); back in: nothing.
- 17:47 Dock raid (Hired by hand, 22:00) from 60,70 south over row 74: message once, six raiders, fight at once, 3 rounds, no message again; row 71 back: 'One raider still breathes...' once, n166 67; row 71 again and 78: nothing.
- 17:39 Maze: Lost once by hand, from 14,22 north: the pilot's line once, one foe (27 HP) killed by the first member before a look; Lost twice by hand, south again: the matriarch's line once, 2 rounds; n177 771.
- 17:41 Ruins by night, Floaters come (60 HP by edit), the party jumped off the map with two of four alive (the log called the fight over), back at 64,69: the two still stand there and fight at the first steps, no line again; killed.
- 17:42 The herder after the cove: "Listen! Nothing's squealing in the cove..." Not played: the camp's four giants (Warned), and any of these with a cloud on the new layouts.

### With Dust Clouds

- 17:12 start (17:12), hard stop 17:47
- 17:18 giants' isle BEFORE (new trigger out; checked in the game's own trigger list): real Dust Cloud (Balthbeorn) rows 60-73, on foot up to row 65: 'The ground shakes...', the four giants stand on row 62, three squares off, fight_on 0 for 8 s.
- 17:24 curse ruins BEFORE, by day (10): one real Dust Cloud in the west gap (cols 36-50): 'The sand in the yard...', six Silt Spawn stand 2-4 squares off, no fight, not on five more steps either (keep-r8-west-spawn-before.png; keep-r8-giants-before.png).
- 17:26 FAULT: giants' isle AFTER: with the new trigger first in the list the ambush NEVER COMES: up the strip twice (with the cloud), rows 66 to 62, no words, no giants, n175 still 4 (Warned).
- 17:27 the same with no cloud at all (fresh arrival): no ambush. The game runs only the first trigger of its list that holds the square, whether or not its 'if' is met. So all ten ambushes of the commit are dead.
- 17:29 repair: the new triggers moved to the end of each list; the cliff's and the maze's joined into one trigger (whens). Loader restarted.
- 17:32 moved to the end: STILL no ambush. The game's own list (read in memory) isn't in the layout's order: the big rect stands before the strip again. So order can't cure it: the new rects must not overlap any other trigger. Cut up so.
- 17:35 rects cut up: the ambush comes again (words, giants on row 62, cloud, no fight yet).
- 17:36 AFTER, giants' isle: the 2nd step on starts the fight, all 4 giants in round 1 (keep-r8-giants-after.png).
- 17:37 giants: all 4 killed under Computer Control in 2 rounds (one 'Round 1' only); 11 steps over the ground and the strip after: no words, no fight. Curse ruins, fresh arrival by day.
- 17:41 AFTER, curse ruins by day, one Dust Cloud: words, six Spawn, the fight on within one step (leader 45 to 43) (keep-r8-west-spawn-after.png). Commit caae634a.
- 17:42 that fight ended with one Spawn left in the cloud; two steps on, the new trigger started a second fight with it (2 rounds, killed); four steps more: nothing.
- 17:43 the cliff by night (its joined trigger), one Dust Cloud: eight Floaters, the fight on within one step of the strip (keep-r8-cliff-after.png).
- 17:45 Stopped. The dock raid, the cove, the maze's faces, the house guards, East spawn and the ruins' floaters not played. No water met.

### The druid's golem behind a cloud (issue #1565)

The test build asked for a gladiator instead of a druid at the hedge, since the save's Balthbeorn is one. Druid's isle by a jump to (74,53), one real Dust Cloud
over (66,50), on foot west along row 53.

- 18:52 Before: "The hedge moves! A golem of thorns tears itself loose and comes at you!" The golem stands at (68,51), two squares off, `fight_on 0`, and five
  steps past it bring no fight.
- 18:57 After: the same walk; the third step on starts round 1 with the golem in it.
- Not played: the collapsed tunnel's living stone (the same repair), and the Druid's talk with the golem alive (a test).
