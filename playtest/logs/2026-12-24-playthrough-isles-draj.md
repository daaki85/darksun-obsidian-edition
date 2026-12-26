# 24 December 2026 · Playthrough before 2.22.0: Isles Acts 3 and 4, then the market and villa of Draj

**Under test**: `obsidian-edition` at f2316707, then with the playthrough's own fixes (pull request 1536 and the second round). One of five
plays side by side, in three rounds. Times are UTC. Notes as they were written; `/tmp/play` paths and `keep-` pictures were on the machine
and are gone. 

Shattered Lands, DOSBox, merged `obsidian-edition` f2316707. Times are UTC.

- 07:43 Loaded the 12-22 save "end of act 2" (SAVQ06): it loads in the village although the map has changed. Its own numbers, not written by hand:
  n150=6 n151=12 n152=1848 n164=7871 n165=64 n166=31 n167=9 n172=7 n178=4096 n184=15; n171, n175-n177, n179, n180, n187, n189 = 0. (Raid fought and paid, young freed
  and home, house fought, plea heard, let in, the Watcher promised.) Party: Gerakis gladiator 4, K'ratchek 3/3/3, Cermak 4/3, Cilla preserver/druid?/thief 3/3/4.
- 07:45 By talk at the merchants' dock (jump there): the pilot's isles, "The Druid's isle." The ride (49), landed at (61,79). Pilot's shore talk: three questions.
- 07:47 Walked from the shore into the heart by its west gap: the golem bowed to Cilla (druid), 3,000 XP (n189=2). Drank at the spring. First body: refused by a full pack ("You can't carry
  any more! You put everything back."), its flag stays clear.
- 07:53 Walked out by the north exit: the grove's strip, 3,000 XP. The Druid's talk: golem, the news, her right, is he yours, very sick, shapechangers, how to spot one, the bite, the cure,
  the flower, will they eat us, what do we get, "Find someone else" and away; back: "I keep thinking about my boy...", then to "We'll wait to be asked.": gate message, n189=15.
- 08:05 The opened path by (88,58) walked down to the shore. Pilot: the baby, "You helped her steal the boy!", then "The baby thief's ready to sail.", the apology (n166 bit 15), and straight to the giants' isle.
- 08:14 Giants' shoal: pyre used, "The pyre catches...", "Guests! Come up...": n175=3. Walked over the causeway (64,67), nobody stops the party.
- 08:18 The chief calls the party over by sight; who are you, the flower, what's wrong, "We'll clear it out." (n175=19).
- 08:21 (jump to 99,38) Cove strip: "The silt boils!"; Computer Control: 3 rounds, 8 kills, 5 damage taken. Walked out and in again four times over column 103: "Cove cleared" (n187 bit 6) never set.
  **Fault 1**: triggers 4 and 5 of giants-isle.json have the same rectangle; the game keeps one record a rectangle (memory: script 780 only, 779 missing, on two arrivals).
- 08:27 Chief: "My cove's quiet!", the pouch (800), the roast, 4,000 XP (n175 bit 5); level windows; "Go on up."
- 08:31 Steps walked, nobody bars them. The gardener: shapechanger?, the lamp, any word; away and back: "Well? You didn't climb all this way..." with **What happened to your bell?** "The house took it. I
  got the healers out, and they got the flower out." (shots/keep-gardener-bell.png), the flower (2,000 XP, bloom in the pack), what stops them, where, what the healer said. n175=1523.
- 08:36 Straight ride giants to Druid. The flower's talk (waited, the cove, brewed before?), "We'll wait.": night's rest, the cure in the pack, n189=31. His questions after it.
- 08:39 Ride home; the house's gate walked at day (Let in). Matriarch: the cure, a year, "He thinks my husband is his father. Now I have to tell him the truth.", "Tell him first": the boy's scene,
  6,000 XP, n189=63; five thousand?, "Free your slaves." with the pens already empty: "There are nine left, in the kitchens and the sheds."
- 08:44 Pilot at the dock: "The boy's asleep under the sail."; ride; "The boy jumped off...". Grove strip: "The boy has run ahead...". Boy: "He's shorter than I thought." Druid: nervous, hello, "He came here to stay.",
  4,000 XP, then the helm, the thief, the four parts, the jars; the armor by "We'll take the armor now." n189=-31105 (heir home, chest given, helm asked).
- 08:49 Earth and water jars filled; the boy misses his sister. Pilot: "How's the boy today?", both answers; ride to the giants.
- 08:53 n178=20485 by hand (Two guards, Kivssan spoke, Saw a false face; the night scenes were not played here). Matriarch: false faces, "Meet me there." In the hall: "Ask him, lady.", her question, he changes: fight.
- 08:57 The hall's fight by Computer Control: 5 rounds, 4 kills, 163 dealt, 54 taken, Cilla left at 1 HP. The ring from the matriarch, 4,000 XP (n178 bit 10).
- 09:02 Village: the bitten hunter given the cure (2,000 XP). "Kivssan says that isn't Dirssa.": the tribe gathers; then a box "[Shaman] " with no words and only Goodbye (**Fault 2**, layout: a node with a message and an answer).
- 09:07 Dirssa: "Songs? What songs?..." fight: 4 rounds, 2 kills, 145 dealt, 48 taken, Cilla at 3 HP.
- 09:09 Ring and relic in the pack. The dock (jump), "The black ruins.": ride, landed at (64,86). Pilot's talk there, five questions. Four silt spawn in the street by day: won.
- 09:15 23:00. The false daughter calls by sight, "Who are your friends?", "You can't be here.", all six change: 4 rounds, 6 kills, 195 dealt, 129 taken, Cermak and Cilla left at 1 HP.
- 09:18 The black door by starlight (01:00): opens, 3,000 XP. **Walked down it: arrival at 21:(118,12)**, room open round the party (keep-black-door-arrival.png). The scratched words; the psionicist feels the eye;
  all four rooms walked by their real exits (west, north, east, north) to the cells (3,84).
- 09:29 Prisoner calls by sight; "How are you still alive?", "Not yet."; the bones' flag (n177 bit 2) set by hand after clicks missed; "Then who's the dead man in your robe?": he laughs and is gone, n177=9228.
- 09:33 The dark hall: five turn, 5 rounds, 103 taken; the trader: three people run for the stair (1,000 XP). (Jump past the crack.) The binder taken from its stand; the glass's words.
- 09:43 The ruler (caught out greeting), what are you, why, "Look at this.": bound (object 5102, AC 2; 0 with his cloak), 11 rounds, 5 kills, 277 taken, only Gerakis on his feet with 6 HP. "The thing on the floor...", 15,000 XP once.
  Walked out by (107,71): the ruins at (64,24).
- 09:46 Pilot at the ruins: "The screaming stopped a while ago...", "It's dead."; ride home. After a jump into the house no shaman stood there (visit bits kept by the jump); out by the gate and in again: she stands by the matriarch.
- 09:50 "Ask her.", "Swear it on your son instead.", the tribe takes it: Pact, 10,000 XP. Shaman in the same room after the pact: "I came to hear what this house offers. Speak to its lady..." (**Fault 3**, stale line).
  Back to the matriarch: "You left too soon...", the iron shield (n189 bit 13).
- 09:54 Toma given the last drink: "it doesn't burn!", 3,000 XP. 09:57 Hadra beside him: "Here, take our father's polearm.", n189 bit 14 set; the pack was not looked at.
- 10:00 Branch box-B: three commits (84555fd7 cove rectangle, bd99efcc the tribe gathers, 88591d89 envoy and pact).
- 10:03 Quick save "cove", rebuilt maps, chief unpaid: up the steps at (49,29): "See the chief first,"; put at (52,33), open ground, walked on (keep-steps-barred-1/2.png).
- 10:05 New arrival: triggers 779 (102,36) and 780 (103,36) both in memory. The cove fought (2 rounds, 8 kills, 6 taken), walked out: n187 131 to 195, "Cove cleared" (keep-cove-cleared.txt).
- 10:07 Village (n178=20485 by hand): "Go to Dirssa. I will bring everyone.", the narration, talk over, no empty box (keep-tribe-gathers-1/2/3.png). Pact set by hand: her "The house pays our hunters..., Sit, friends."
- 10:14 House, envoy rolled in, then Pact set by hand: her new line (keep-envoy-pact-line.png).

## Round 3: Draj's market and villa (box B), build 2ffcb825, C's quick save 08 (tally in hand, Kalkin dead, letter in the pack)
- 12:21 Loaded in the overseer's office by day; Journal: House Tsalaxa open, grain open 1 of 1.
- 12:25 Walked to the stores: Balint called by sight; "Your daughter told us about you.", "We have your tally.", Goodbye (left halfway), again: "2,000 ceramic, and open one store.": 2,972 to 4,972 ceramic, 3,000 XP, the tally gone; grain finished in the Journal. Balint "You have your money.", Cuetzal "shouting all day".
- 12:28 Ydris by the pool: "Balint has his tally back.": refused; House Tsalaxa's bargain finished. Again: "You had your chance." with only Goodbye. Cook.
- 12:30 Walked out of the villa's passage at 21:00 (clock by gameclock): market by night, three Hired Knives in the alley. Hourglass stayed on the arrow till the mouse moved (real exit villa to market, once). "Balint wants his 2,000 ceramic back!": 2 rounds, 3 kills, 129 dealt, 0 taken; Knives done, money left at 4,972.
- 12:32 Night, after the knives: Cuetzal "The tally's gone? Good...", bartender: rumors of the rich (the dead guest), the hungry. Bartender struck: fights alone, killed by one backstab, +36 XP; the drinkers and Cuetzal don't stir.
- 12:36 C's quick save 07 (basin stopped, tally with Izel, grain open): Dyer and Weaver struck by day, each fights alone and dies; Ylakez next door goes on as before (no word of the Weaver).
- 12:40 The grate, first step: the crowd scene. **Fault**: the killed Dyer and Weaver stand in the crowd by name (keep-crowd-dead-dyer-weaver.png/.txt; read by Look: "Dyer: HP 5/5"). "No": they stay. "Yes": down.
- 12:44 Up the green pipe by day: crowd gone, one of each (keep-crowd-gone-day.png). Down and up by night: gone too (keep-crowd-gone-night.png).
- 12:45 By night through the alley to the villa: Ydris in his study, "We gave the tally to Izel.": he refuses and the Journal's bargain is finished (n197 bit 14, set as his line is clicked away). So the later step exists: tell him.
- 12:47 Ydris struck: he and two giants, 3 rounds, 3 kills, 59 taken. Tlotipec doesn't ask about Ydris ("Does Ydris know" gone), Cook "The house was Ydris's.", door guards "They're here!".
- 12:53 Quick save 08 again: Balint called by sight, "Open the stores!", "We'll open the stores ourselves.": 1 round, 3 kills, 8 taken; the keys thrown to the street, grain finished. Cuetzal "My father's dead."; Ydris "...my men can't find it", the tally: 5,000 XP, tunnel, bargain finished.
- 12:58 Out to the market by day. Izel: "Who hands out the grain?" "There isn't any!..."; the letter: 5,000 XP. Struck then: killed in 1 round, "The key to the slaves' chains hangs on Izel's belt.", Alarm set.
- 13:01 C's quick save 01 (nobody met, war won), letter 3 given by giveobj, jump into the villa: Kalkin called by sight; the letter for two gems (letter gone); "The room next door is empty."; the necklace. The bed: "Do you rest until morning?" at 11:00: 8 hours, awake at 19:00 by night. **Fault** (words): it isn't morning.
- 13:07 **Fault**, twice (quick save 09 "helped"): Kalkin killed by the opening arrows: his two guards stand beside the body for good, no fight (keep-count-dead-guards-idle.png, -2.png). `killed` lacks the `fight` the Alliance's people have since 2026-12-23.
- 13:10 Repaired in the layouts: Kalkin, Ydris (both) and Balint (both) rouse their group as they die; the bed asks "Do you lie down?"; the crowd's Dyer and Weaver are Neighbors.
- 13:16 Rebuilt, same save, same arrows: Kalkin falls, both guards fight: 2 rounds, 2 kills, 32 taken (keep-count-dead-guards-fight.png/.txt). The bed: "Do you lie down?" (keep-count-bed-new.png). Quick save 05 (Dyer and Weaver dead): Neighbors in the crowd (keep-crowd-neighbors.png/.txt).
- 13:19 two-A (two people), jump into the market by day: avenue guards by sight, "We don't have a master.": 2 rounds, 2 kills, 0 taken. Izel's first talk (left). 13:23 The pen's four guards (alarm): 5 rounds, 4 kills, 18 taken; pegs, 5,000 XP, pen finished.
- 13:27 three-A: avenue guards 2 rounds, 0 taken. Knives (Balint paid set by hand, night): 2 rounds, 3 kills, 146 dealt, 10 taken.
- 13:28 **Fault** (log words, once): out of the villa by its real exit with Kalkin alive, the dice log says "Mind Bar ends on Drajian Guard": the creature number has a new holder (dicelog.py effect_changes). Not repaired.
- Commits on box-B-3: f9b8ff5a, 6b1adca4, b01a10b8.
