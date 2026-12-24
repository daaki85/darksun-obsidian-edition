# 2026-12-24: the six new talks together, played a second time

Shattered Lands, DOSBox 0.74 with the Loader's patched game, save `selling-junk-celgor`, branch `claude/six-reshaped-talks` with all six talks in
one build, three games at once (a display and a work folder each). Each talk's own first play has its log: [patriarch](2026-12-24-patriarch-talk.md),
[matriarch](2026-12-24-matriarch-talk.md), [pilot](2026-12-24-pilot-talk.md), [Druid](2026-12-24-druid-talk.md),
[bartender](2026-12-24-bartender-talk.md), [craftsmen](2026-12-24-craftsmen-talk.md). Jumps with `startat.py`, story numbers with `gameflags.py`
(the step names them), items with `giveobj.py`; "by hand" means that the game did it. n162, n165 and n180 carry the visit's rolls as well: "n165=+X" is X on top of
them. Nothing saved. The talk log's lines and replies were compared with the layouts by script, word for word. A few lines were reworded afterwards
([below](#what-was-wrong-and-what-became-of-it)), so the words quoted here are the play's. `buildcheck.py` said NOT THE BUILD (3): `label_put` and the
sizes of the item types' and names' chunks, as in older logs; the cause wasn't looked for.

The pictures named are the play's own and weren't kept in the repository, but for the ones the pull request shows.

## The house: patriarch, matriarch, daughter, son, the gate

### 1. The patriarch

| Step (numbers set) | Seen | Picture |
| --- | --- | --- |
| First meeting (all 0) | "Travellers! No skimmer brought you, so you came up the old stair. House Tsalaxa can use people like you."; four replies | `p01-first` |
| Who are you? Do you have work for us? | "I am the patriarch of this house...."; the raids, six replies, Goodbye under MORE | `p02-who`, `p03-work` |
| How much will you pay? That's not enough. | "Five hundred ceramic pieces, when the raiders are dead."; "No? Give me a good reason to pay more." | `p04-500`, `p05-reason` |
| The arena; Is that a threat? | "So somebody in Draj is missing a few slaves...."; "No, it is a price." | `p06-arena`, `p07-price` |
| A lost skimmer costs you more than that. | "It does, and I have lost two already. Six hundred and fifty, then, and not one piece more." | `p08-650`, `p19-650` |
| Make it eight hundred. | "Then it is five hundred again. Greed is expensive." | `p09-greed` |
| Five hundred will do. / Six hundred and fifty it is. | both: "Then we have a deal. The raiders climb onto my pier after dark. Be there when they do."; Hired set | `p10-deal`, `p20-deal650` |
| Why do they raid you? What kind of honest work? | "Pride!..."; "Peddling our goods across the silt...." | `p11-pride`, `p12-peddling` |
| Coming back after asking too much (n162=256, n164=1 or 33281) | "My docks still need good fighters, and I pay them well. Have you come about the work?"; That's not enough.: "It was six hundred and fifty, until you asked for eight."; then the deal at 500 | `p13-back`, `p14-again`, `p15-500again`, `p16-until-eight`, `p17-deal2`, `p18-met` |
| We've seen your pens. (n164=513) | "So you have been down to the cellar.... Say nothing, and a thousand ceramic is yours."; six replies | `p21-pens`, `p22-thousand` |
| You keep children in cages! They'll die there! Why pay us to say nothing? | "They are ssurrans...."; "Some do. I am paid before the fight."; "Because guards cost more...." | `p23-ssurrans`, `p24-some-do`, `p25-guards-cost` |
| The threat: Free the children, or we will. | "My guards are never far from those cages. I would rather pay you than have the floor washed."; no fight | `p26-threat` |
| Keep your thousand. | "You do not want it today. Ask me again when your purse is empty."; Refused his money set; the work is still on offer | `p27-refused`, `p28-work-after` |
| The next visit; About the young in your cellar.... | "My docks still need..."; "The thousand is still yours, if you say nothing. Have you thought it over?" | `p29-back-refused`, `p30-still-yours`, `p30b-more` |
| We'll keep quiet. | "Here is your thousand ceramic. The house remembers who serves it." and the narration; 85 ceramic to 1,085 | `p31-kept` (see Wrong 2), `p32-after-kept` |
| His wife dead (n165=+2048); What did she ask you? | "My wife is dead. She asked too many questions."; "Why I do not hum anymore...." | `p33-wife-dead`, `p34-hum` |
| His son dead (n165=+4096) | "The boy is dead, and nobody in this house will tell me when supper is. What do you want?" | `p35-son-dead` |
| The young dead, his thousand paid (n164=41729) | "Is this what I get for my thousand? Somebody has ruined the goods in my cellar!"; nothing about the cages in the replies | `p36-young-dead-paid`, `p36b-work` |
| The young dead, the thousand only offered (n164=41473) | "Somebody has ruined my goods, and I know who has been in my cellar. Forget the thousand." | `p37-young-dead-offered` |
| About the young.... with the thousand paid (n164=33537) | "What young? I paid you a thousand to forget them."; Do you have work for us?; once hired: How much will you pay? | `p38-kept-back` to `p41-pay` |
| The dare: What if we tell your husband? said to the matriarch by hand, then to him | "Go and tell him, then...."; his menu has Your son is the Druid's, not yours.: "Is he? My wife never mentioned it. Was there anything else?"; the fact clears | `m06-tell-him`, `p42-dared`, `p43-is-he` |

### 2. The matriarch

| Step (numbers set) | Seen | Picture |
| --- | --- | --- |
| His money taken (n164=33537) | "Come in, and close the door. My husband must not hear this." | `m01-close-door` |
| Her son; who might help; the Druid | "My son is sick. Gray scales grow on his arm...."; "I have paid three...."; "There is a man who might, but I cannot ask him."; "He is the Druid of these isles, and my son's real father."; "No. One night I picked up the baby...."; "He would not take a cup of water from me...." | `m02-sick`, `m07-healer`, `m03-might-help`, `m04-druid`, `m05-walked-out`, `m08-cup-water` |
| Why tell us? | "You know how to keep quiet, and nobody in this house will help me. Find the Druid, and a cure, before I lose my son."; six replies | `m09-why-us`, `m09b-more` |
| Goodbye, and back; You stole a child? Why should we believe you? | "The scales are past my son's elbow...."; "He is my son. I was not going to raise him in a hut...."; "Go and look at his arm...." | `m10-asked-back` to `m12-arm` |
| We can't help you.; the next visit | "Then you never heard this. But think of my son tonight...."; all asked again | `m13-refuse`, `m14-refused-back` |
| What will you pay us? We want more than your word. Then you had this coming. | "Cure my son, and you may name your price...."; "You know something I have never told my own son...."; "Perhaps I did. He did not. Leave me."; the next visit asks again | `m15-price` to `m18-again` |
| We'll find the Druid. | her pilot and the gate; "He could watch a seed for a whole day...."; "Worse. The heat keeps him awake...."; Plea heard and Let in set | `m19-yes`, `m20-seed`, `m21-worse` |
| A false face seen (n178=20480, n164=51969) | Something's been stealing people's faces.: "Then I am not mad. My husband has not been himself for a year."; "I will ask him one thing, in the hall...."; what to do there, and what if she's wrong; Hall called set | `m22-false-face` to `m27-hall-called` |
| The hall, by hand | "My wife has called the whole hall together. What is this?"; her question; "I... It was... Enough of this!"; he and three guards change, round 1 begins | `m28-hall` to `m32-fight` |
| Her pilot dead (n166=16384) | "You killed my old pilot, so steer the skimmer yourselves. It is at the pier, and his chart shows the Druid's isle. Our gate will open to you by day."; the same under Where is the Druid? | `m33-pilot-dead` to `m36-where` |
| The Druid dead (n180=8) | "My son gets worse every night, and still nobody has cured him. What have you come for?"; The Druid is dead. We're sorry.: "And what do I tell my son? He heard you come in." | `m37-druid-dead`, `m38-tell-my-son` |
| The same with the cure in the pack (4602) | The Druid's dead. The cure won't last.: "And without him, the scales come back? I will not put my son through them twice." | `m39-dead-with-cure`, `m40-twice`, `m41-sorry` |
| The cure in the pack (n189=25) | "What have you brought?..."; to "Now I have to tell him the truth.", left there with Not yet. Goodbye. | `m42-cure` to `m49-truth` |
| Her husband unmasked, her son dead (n178=16648, n165=+4096) | "You killed my son in his bed. I can still hear him. There is nothing you can say to me."; the next visit gives the ring and 4,000 XP | `m50-son-dead-unmasked`, `m51-then-ring` |
| Her son and daughter dead, he unmasked (n165=+4352, n178=17672) | that line first, then "You killed both my children. I have no one left for you to kill."; the third visit has replies (see Wrong 4) | `m52-both-dead-1`, `m53-both-dead-2`, `m54-both-dead-3` |
| The same, he not unmasked | "Both my children are dead, and you killed them. Say what you came to say, then go."; "He hid that arm so it would not frighten people...." | `m55-both-dead-masked`, `m56-blades` |
| The pact, her daughter dead, the shield not given (n164=17537, n165=34591, n177=68, n178=5128, n189=4096) | "One thing in this house is still yours. Take it with you when you go."; "Take my husband's iron shield...."; the shield in the pack, Ironbulwark given set | `m57-pact-shield`, `m58-iron-shield`, `m59-after-shield` |
| The pact, her daughter dead, her son sick | "The pens are empty, and they will stay empty. You owe me a daughter. Help me save my son."; We'll find the Druid. if she had asked, How is your son? after yes, What's wrong with him? if she never asked, to "I have run out of people to ask...." | `m60-pact-sick` to `m66-pact-why` |

### 3 and 4. Her daughter and her son

| Step (numbers set) | Seen | Picture |
| --- | --- | --- |
| Daughter, the matriarch dead | "I heard what you did to Mother. Don't you go near my brother!"; seen with the fact set, and again after the matriarch was really killed | `d01-mother-dead`, `k02-daughter-by-deed` |
| The boy home, the matriarch dead (n189=96, n179=1024) | "Stay over there! Just tell me about my brother. Is he eating?" with He misses you. and He's safe.: "He told you to say that. He's a terrible liar. Thank you."; "Good. He's scared of the dark, but he'd never tell you that." | `d02-stay-over-there`, `d03-terrible-liar`, `d05-scared-of-dark` |
| The boy cured, not yet home, the matriarch dead (n189=32) | "My brother's gone, and Mother's dead. Don't you come near me!" | `d06-gone-and-dead` |
| Son, the cure in the pack, she lives | "Mother gives me all my medicine. Take it to her... please." | `h01-cure-she-lives`, `h02-take-it-to-her` |
| Son, she is dead (n165=+2048) | "Mother always brings me my medicine. Where is she?"; She's dead. and She can't come. Drink this. both to "Then who's going to look after me?"; Not yet. Goodbye. leaves everything as it was | `h03-she-is-dead` to `h06-in-bed`, `h07-look-after-me` |
| Your real father. He's a druid., by hand | "He takes one drink of the cure, and makes a face...."; "By evening he can stand...."; "The party gains 6,000 experience points!"; Heir cured and Plea heard set | `h08-drinks`, `h09-by-evening`, `h10-xp` |
| After the click | points really given (Gerakis 7,984 to 14,584 with a 10% class bonus), the level windows, the boy gone from the map; two drinks left, so the cure stays in the pack | `h11-after`, `h12-empty-room` |

### 5. The gate after the cages (Pens freed, House fought; Let in clear)

| Step | Seen | Picture |
| --- | --- | --- |
| The matriarch dead, by day | "The lady's death has the whole house in an uproar. The gate hangs open, and nobody asks who comes in."; a click, Let in set, the party in area 24 at (1016, 984) | `g01-lady-dead-day`, `g02-inside` |
| The boy dead, by day | "'The lady says to let you in,' a guard calls down from the wall. 'I'd sooner let in a belgoi!'"; Let in set, the party inside | `g03-boy-dead-day`, `g04-inside` |
| Either dead, at 22:00 | "The gate is barred for the night."; the party stays outside, Let in stays clear | `g05-boy-dead-night`, `g06-lady-dead-night` |
| Let in already, at night | the same words, still outside | `g07-let-in-night` |

### 6. By hand: the matriarch killed, then her daughter

The matriarch fought back and was killed in round 1 (the game set Matriarch dead; `k01-matriarch-killed`). The daughter then said "I heard what you
did to Mother...." (`k02-daughter-by-deed`), was attacked (`k03-attacked`) and killed (`k04-daughter-killed`): **no "In the next room, the matriarch
screams."**, and Daughter dead set. The patriarch's next greeting is the one about his wife (`k05-patriarch-after`).

## The Old Pilot, his skimmer without him, the tunnel, the cliff and the salt camp

### 1. The pilot's talk

| Step (numbers set) | Seen | Picture |
| --- | --- | --- |
| The dock, a stranger (nothing) | "This is the lady's own skimmer. It isn't for hire. Try the man down the dock."; "She's the mistress of the big house. She doesn't talk to strangers, and she'd rather I didn't either."; "The last thieves took my old one. When the wind drops, you can still see the mast." | p01-stranger, p02-whos-the-lady, p03-took |
| The plea heard (n164=2048) | "The lady told me to take you anywhere you ask. Where to?": the Druid's isle, the isles, Goodbye | p04-plea |
| Tell us about the isles. | Six replies, five and MORE. "The Druid's isle, the giants' isle and the black ruins. I know them from the deck, and that's close enough." | p05-isles |
| Three of its answers and on | "The Druid, if the thorns haven't grown over him. The other pilots say he hasn't come out in years."; "Giants. They've put so many rocks through my sail that it's mostly patches. Give me one good reason to go back."; "This one's the worst. Out there, if they don't like you, they throw a rock. Here they offer you work."; "I've sailed for the lady since she was a girl in Draj. I never worked for her husband."; "She wanted to steer, so I let her. We sat on a sandbank for two days. She told her father I was drunk, and by then I was." | p06-druids-isle, p07-giants-isle, p08-this-isle, p09-house, p10-girl |
| The ring given (n178=1024) | "What happened to her husband, a year ago?" is offered: "The last I saw of him, his sail was going toward the black ruins. A ssurran went that way once, on foot. His tribe would know why.", then "Black walls, under the silt, and they say there's a door in there. Find out how to open it, and I'll take you. I'm in no hurry." | p11-ring, p12-voyage, p13-black-ruins, p14-where-to |
| Called a thief, by hand on the Druid's isle (n189=13, n179=256) | "She never told me. But we left with a baby." -> "You helped her steal the boy!" -> "I steered a skimmer. If you want to shout at somebody, the lady's at home."; n166=4096 | p15-druids-isle, p16-water, p17-lady-here, p18-insult |
| Back at the dock, forgiven by hand | "So you want the baby thief to steer for you again?"; sorry: "You weren't far off. I've been sorry since the day we took that baby away."; insult cleared, "Pilot forgave" set | p19-thief-at-the-dock, p20-sorry |
| The daughter dead before the plea and the ring (n165=256, n164=0) | "I sail for the big house, and I know who you killed. Get away from my skimmer."; a click ends it, no fact set | p21-family-death, p21b-after |
| The boy cured (n189=61) | "The boy's asleep under the sail. He asked me what his father's like. I said there were a lot of thorns." | p22-boy-asleep, p23-boy-where-to |
| Sailed over with him, by hand | "The boy jumped off and ran straight into the thorns! Shouldn't you go after him?" | p25-landed, p26-jumped, p27-water-boy, p28-where-to-from-druid |
| Sailed home without him, by hand (Boy ashore set by the game: n180=512) | "We left the boy on the Druid's isle, and I don't like it. The lady's going to ask me who's looking after him." | p29-home, p30-left-the-boy |
| Back on the Druid's isle | "The boy's still in there somewhere. Shouldn't somebody take him to his father?" | p31-still-in-there |
| The Druid's isle, the flower not wanted yet (n189=5) | "I came here with the lady, years ago. I didn't go ashore then either. Where to now?"; "There's the giants' isle, but you'd have to talk me into it. And the black ruins. I never liked the look of them."; "There's a gap to the north. The lady came out by the east path, and the thorns closed behind her."; "You don't get old in this trade by asking. She held the baby, and I watched the silt." | p32-druids-isle-no-flower, p33-water2, p34-other-isles, p35-way-in, p36-never-asked |
| From the Druid's isle straight to the giants (both keys: n178=3072, n189=13) | three isles offered; the ride and the landing; "This is as close as I go. I've seen what the giants throw. Where to?"; "They can throw a rock from their camp to this shoal. So I've never gone up to say hello."; "Didn't the Druid tell you? Do what he said, and if it goes wrong, duck."; "A man from the house, with silk to sell. They threw the silk back first."; "He came down in soft silt. He works indoors now, and he won't stand near a window." | p37-druid-three-isles, p38-giants-landed, p39-giants-shoal to p44-giants-where-to |
| From the giants straight to the black ruins | the landing; "I've sailed past here for thirty years. Most days you can't see anything but silt."; "I've seen the silt move in there with no wind. After dark the floaters come over the walls, so I never stopped to look."; "I'm a pilot. If I die in there, you'll have to walk home."; "No. But the lady's husband sailed this way a year ago. He came home without his pilot."; "I do now. He steered home by himself, and the man I knew couldn't steer a kank. I never asked him about it." | p45-ruins-landed, p46-ruins-first to p50-kank |
| The ruler dead (n177=64) | "The screaming stopped a while ago. I didn't want to know why. Where to?"; "No.... Is it dead, whatever it was?"; "That's what I said."; "Then that's all I want to know. I can sail past here with my eyes open now."; the next talk: "I used to steer wide of this place. Now it's my shortcut home. Where to?" | p51-screaming to p55-shortcut |
| From the ruins home with him | the ride back to the dock | p56-home-from-ruins |

### 2. The pilot killed

| Step (numbers set) | Seen | Picture |
| --- | --- | --- |
| Struck down at the dock, by hand | one attack (two hits), no fight left over; n166=16384, "Pilot dead" | p57-pilot-struck, p58-pilot-dead |
| Up to his skimmer before the plea and the ring (n164=0, n178=0) | nothing asked, on two squares | p59-board-before-plea |
| The same with the plea heard (n164=2048) | "The old pilot's chart is still nailed up by the tiller. Sail to the Druid's isle?" | p60-chart |
| Yes | "You take the tiller, and follow the old pilot's chart across the silt."; the party lands at (61,79) on the shore; no pilot there | p61-tiller, p62-druids-isle-no-pilot |
| Home from the Druid's isle | stepping on the board: the same line, and the dock; no pilot there | p64-tiller-home, p65-dock-no-pilot |
| Flower wanted and both keys: no, no, no (n189=13, n178=3072) | the chart's question, "Sail to the giants' isle?", "Sail to the black ruins?"; then the party stands where it was | p66-chart2, p67-giants-asked, p68-ruins-asked, p69-left-standing |
| No, then yes to the giants | the landing on the shoal, no pilot; the board brings the party home | p70-giants-yes to p74-home |
| No, no, yes to the ruins | the landing, no pilot; the board brings the party home | p75-ruins-no-pilot to p77-home2 |
| The ring without the plea (n164=0, n178=1024) | the chart's question is asked; after a no nothing more | p78-ring-no-plea |
| Killed on the Druid's isle instead, by hand, the boy ashore (n189=61) | "Pilot dead"; the board takes the party home and sets "Boy ashore" (n180); no pilot at the dock | p110-tiller-with-the-boy-ashore, p111-home-alone |

### 3. The collapsed tunnel, the old Watcher dead before any promise

| Step | Seen | Picture |
| --- | --- | --- |
| The Watcher attacked, by hand (nothing set, n152=0) | a fight; he has AC 0 and 36 hit points. With his hit points lowered to 6 and the party's weapons at +3 (memory only) Gerakis struck him down | p82-watcher-before, p83-watcher-target |
| His death | "The old ghost's lamp goes out. Five others still glow along the tunnel, as if waiting to be touched."; n152=4096, "Watcher dead" | p84-lamp-goes-out, p85-watcher-gone |
| The lamps at (52,16), (57,20), (59,52), (89,68), by hand | "The lamp flares and burns bright!" each time; the count goes 1, 2, 3, 4 | p86-lamp1 to p89-lamp4 |
| The lamp at (95,59) | "All five lamps blaze at once! Beside the fall, fitted stones grind open."; n152=4608 | p90-lamp5 |
| The crawlway | it stands open; "You crawl a long way in the dark. Then you climb a stair cut for small feet!", "There's no keeper at the top, and no bell.", and the party stands at the merchants' isle's stair | p91-crawlway-open to p94-out |
| The tunnel visited again | the Watcher stays gone | p109-tunnel-again |

### 4. Toma, Hadra and Garr

| Step (numbers set) | Seen | Picture |
| --- | --- | --- |
| Hadra at the cliff, the Watcher killed above (n150=14, n151=2108) | "Toma's got a fever, and he won't let me near the bite. Find a cure, traveller, before it kills him!"; "Where would we look?": "If I knew that, I'd have gone myself! Ask on the merchants' isle. Somebody there must know a healer." | p95-hadra-cliff, p96-merchants-isle |
| Hadra killed there, by hand | n151 gains 4096, "Hadra dead"; Toma doesn't join the fight | p97-hadra-target, p98-hadra-dead |
| Toma, not cured | "You killed my sister! She only came here to look after me!" and only Goodbye | p99-toma-uncured |
| The same with the cure in the pack (`giveobj.py 0 4602`) | "Drink this.": "He snatches it and gulps it down. The gray skin on his arm cracks, and there's pink skin under it.", 3,000 points, then "It... it doesn't burn. Why help me, after what you did to her? Get away from me!"; "Toma cured" | p100-toma-cure to p103-get-away |
| Toma, cured | "What good is a healed arm now? You killed Hadra!" | p104-healed-arm |
| Garr, Hadra killed after she had left for the cliff | "Hadra's gone after her brother, and she gave my wages to you. Don't lean on the salt!" (he can't know yet). Hadra stands near him in the picture only because her leaving was set, not played | p105-garr-told |
| Hadra killed in her camp, by hand (n151=52, n150=0, n189=0) | "Hadra dead"; Garr doesn't fight | p106-hadra-camp-dead |
| Garr after it | "Hadra can't pay me now, can she? So the salt's mine. Don't lean on it!"; on the next visit she is still gone | p107-garr-salt, p108-camp-after |

### 5. The dock at night

| Step (numbers set) | Seen | Picture |
| --- | --- | --- |
| 22:00, hired, the young freed (n164=2690) | the party walks onto the pier's row 74 (the raid's strip): no words, no fight, "Raid started" stays clear | p79-dock-night, p80-no-raid |
| The same walk with the young still caged (n164=2562), to see that the strip works | "Shapes climb out of the silt onto the pier. Ssurrans!" and six raiders | p81-raid-control |

## The Druid and his son, the bartender and the craftsmen of Draj

### The Druid (area 25, 912 368)

n179=257 (golem fought) throughout. `n180` keeps its roll bits (259).

| Step (numbers set) | Seen | Picture |
| --- | --- | --- |
| First meeting (n189=0 n180=0) | "Who are you? Speak up! I don't hear many voices out here but my own." | d01, d20-first-again, d30-first |
| The matriarch sent us. | "Her? Then this is about my son. She took him before I had even named him. Is he alive?" Goodbye under MORE | d02-is-he-alive, d30b-is-he-alive |
| He's alive, but he's very sick. | "Alive.... Don't mind me, it's only the smoke. His mother would never need me for a fever. It has to be a shapechanger's bite! Then there's one in that house!" | d03-alive, d31-alive |
| He's dead. Scales grew on his arm. (n165=4096) | "Dead.... That sounds like a shapechanger's bite. I know the cure for that! And I was here all this time, talking to the trees." | d21-is-he-alive-dead, d22-dead, d23-cure |
| Next visit, the boy dead | "My son's bed is still made up. I can't bring myself to clear it away.... What is it you want?" | d24-bed-made-up, d25-grow-dead |
| What's a shapechanger? How do we spot one? What does the bite do? | "They take a man's face...", "They wear the same faces over and over...", "It gets into the blood..." | d04-shapechanger, d05-spot-one, d06-bite, d32-bite, d33-shapechanger |
| Can you cure him? Where does it grow? What do we get for it? | "...it takes a flower, and I haven't got one.", "On the giants' isle now...", "My thanks!..." | d07-cure, d08-grow, d10b-pay |
| Find someone else to do it. | "Who else is there? I can't send a hedge! Go away and think it over." | d09-refused |
| Next visit | "I keep thinking about my boy, in that house with a shapechanger. Sit down and talk to me, or I'll wear a hole in the grass." Everything is offered again | d10-back-after-no |
| Then we'll go to the giants. Can't we just take the flower? What if they don't call us? | the pyre, "They're taller than my trees!", "The chief loves to talk..." | d11-pyre, d12-just-take, d13-dont-call |
| We'll wait to be asked. (n189 became 13) | the brambles' message, "Go that way. My maze has seen enough of your boots." | d14-brambles, d15-go-that-way |
| How do we get to the giants? Why haven't you gone yourself? | "By skimmer, the same way you came. Expect a few holes in your sail. The giants throw rocks at every one they see." | d16-skimmer, d17-why |
| Giants fought, no flower (n189=13 n175=10) | "Was that you, fighting the giants?...", "On their own isle? You were in theirs!", "Don't tell me!..." | d34-fought-no-flower, d35-in-our-way, d37-sorry |
| Will they still give us the flower? | "They will, if only to get you off their isle." | d36-still-give |
| Back with the flower (item 4607, n175=2) | "That's the flower!...", "He never misses." | d40-flower, d41-asked-in |
| The cure brewed (by the talk: the flower gone, 4602 in the pack, n189 became 29) | "I can, but it takes a night...", the pot, "There is enough of the cure here for three..." | d42-brew, d43-once, d44-pot, d45-cure |
| After it | soup, a year, "Tell his mother.... No...", "That I'm not angry anymore. But I am, so don't tell her that." | d46-soup to d49-angry |
| Second drink (cure taken from the pack) | "There's enough left in the pot. Here, and hold on to it this time!" 4602 in the pack again | d50-second-drink, d51-in-the-pot |
| Third drink (cure taken again, Toma cured: n189=157) | the same line, and 4602 again; "Anyone who has been bitten..." | d52-third-drink, d53-third-pot, d54-gray-skin |
| His mother is dead. (n189=29 n165=2048) | "Then I'll never get to shout at her. Now the boy's only got me." Afterwards nothing about bringing him to her | d55-mother-dead, d56-never-shout, d57-soup-mother-dead |
| The boy brought (n189=61) | "He has my nose, poor boy...", "So am I!...", "I had a whole speech ready.", the arm, "he just looks at his feet" | d60-boy-here to d64-feet |
| He came here to stay. | 4,000 XP, the levels' windows, "Then I'd better learn to cook!...", the armor in the pack (4611), "You'll have to polish it..." | d65-xp, d66-learn-to-cook to d68-polish |
| Next visit, the boy home | "My boy's home. I still can't believe it. What can I do for you?"; the erdlu, the nice half | d70-boy-home, d71-erdlu, d72-nice-half |
| The helm already in the pack (4603), not asked for yet | "I made my son a helm, too...", "Then I can stop cursing him...", "I see you've got the helm. Now I need earth, water, wind and fire..." | d73-helm-thief to d77-jars |
| All four jars (4608, 4609, 4610, 4604) | "Here, on the stone. Open all four jars around it, the coal last. The helm has to stay there until morning." | d78-all-parts, d79-on-the-stone |
| We'll wait. | "The stone hums under the helm until the sun comes up.", "There. I should've finished it years ago."; the five parts gone, 4612 in the pack | d80-stone-hums to d83-thorns |
| The helm handed over on a later visit (n189=1661, Helm made kept, helm taken out) | "The boy sleeps through the night now. And your helm's ready.", "It's on the stone, where you left it."; 4612 in the pack | d84-helm-ready, d85-where-you-left |
| Caught picking his pocket (by hand: Cilla, d100 = 91 against 75) | "Thief! You only had to ask! I'd have shared what I've got." Then the fight | d90-caught |

### The boy (area 25, 1184 368)

| Step | Seen | Picture |
| --- | --- | --- |
| By the hut, before he meets his father (n189=61) | "Is that my father? He's shorter than I thought.", "I will. Just give me a moment." | b01-boy-by-hut, b02-moment |
| Home (n189=3709) | "My father puts leaves in the soup...", "I miss my sister. If you see her, tell her I'm all right." | b03-boy-home, b04-miss-sister |
| His sister dead (n165=256) | "I miss my sister. Nobody's said a word about her. I think she's angry with me." | b05-boy-home-2, b06-sister-dead |
| The Druid dead (by hand: killed in the fight after the pick, the game set Druid dead itself) | "All my father ever did was grow thorns, and you killed him!" | b07-father-dead |

### The bartender (area 46, 320 448; fact 138=1 264=0, n168=2, the rest 0)

| Step | Seen | Picture |
| --- | --- | --- |
| First meeting, the rumors list | "Welcome to the Headless Giant! There's pulque for two ceramic, and there's more pulque for two ceramic.", "I've got more rumors than customers!..." | t01-first, t02-rumors |
| The hungry, the bargain | "...They're fatter than I am!", "Did I say that?... Buy a jar, and I'll tell you who." | t03-hungry, t04-bargain |
| Here's 2 ceramic. Who is it? | "Here's your jar, and it's Cuetzal!...", "Ask him, and you'll be here till morning!..." (n214 became 4096) | t24-the-name, t25-sacks |
| We'll give you 1 ceramic. | "For one, I'll let you smell a jar. It's two to drink it!" | t05-one |
| Talk, or we'll break your jars! | "Not the jars! All right, it's Cuetzal!... Now get out!" The talk ends (n214 became 8192) | t06-threat |
| Next visit, and 5 ceramic | "You again! Keep away from my jars!...", "Here's your jar. For five ceramic, I don't even remember what you did!" (n214 became 4096) | t07-cold-return, t08-forgiven |
| Is anyone here sick? | "My doorman is! He's been asleep for days. I go and shake him every morning, and he just lies there!", "I wish he was!..." | t09-doorman, t10-only-one |
| We'll put a stop to the sickness. | "Would you? My doorman's cheaper asleep, but I miss the shouting." | t11-stop-it |
| A customer's next visit | "You're back! I've had worse customers, and they all sang! What'll it be?" | t12-good-customer |
| The rich, the pens, We could get them out. | the stranger at the villa, the new pen, "...There are four guards by day, but only two after dark. I count the jars they send for!" | t13-rich, t14-pens, t15-four-guards |
| The old pens; with fact 218=1, He was dead. We killed him! | "Pehtucl still runs them..."; "...The guards swear he was dead...", "Don't tell me that! I've never kept a secret in my life." | t16-old-pens, t18-was-dead, t19-secret |
| Pehtucl dead (n170=527), That was us. | "Somebody killed Pehtucl!...", "And you didn't bring me his purse?" | t21-killed-pehtucl, t22-purse |
| Cuetzal killed at his table by night (by hand; the game set n218=2 and n195=1) | "Cuetzal's dead, and he never missed a night here! Do you know how many jars that is, at two ceramic each?", "Four a night, and he didn't ask what was in them!" Nobody is sent to Cuetzal any more | t26-cuetzal-dead, t27-four-a-night, t28-hungry-after |

The party paid 7 ceramic in all, as it should.

### The craftsmen (area 46)

| Step | Seen | Picture |
| --- | --- | --- |
| Weaver, first meeting (n168=2) | "We have nothing to sell. There's no thread!"; fleas, "Of course I am! Do you know what fleas do to a weaver's good name?", "So can I!..." | w01-first to w05-thread |
| With the serf's news (n168=3) | "Never heard of her! Who's asking?", "Not so loud! She asks me about that man every day. Go on, she's in the back, past the tables." (n168 became 1027) | w06-news, w07-never-heard, w08-not-so-loud |
| Why do you hide her? The next visit | the bread under her cloak; "My guest is still in the back..." | w09-bread, w10-robes, w11-back-told |
| After the sickness, the guest known (n169=1024) | "The street's awake, and there's a face at every window! Go on through to my guest, and no names." | w12-awake-told |
| After the sickness, the guest not known (n168=2) | "My neighbors slept in their clothes for days! Now they all need new ones, and I haven't got any thread." | w13-awake |
| Ylakez met first (n168=66 n169=0) | "Don't go telling the whole street! She trusts everybody, so I have to be the careful one." | w14-met, w15-careful-one |
| Dyer, first meeting | "Mind the vats!..." | y01-first |
| Do you work here alone? | "I do now. My sister lives up by the temple wall. She lay down to sleep, and I can't wake her.", and the talk to her | y02-alone, y03-looks-after, y04-hope, y05-stinks |
| Dyer after the sickness (n169=1024) | "My sister's awake, and talking! I ran all the way back and stepped right in the yellow vat.", 'You've got green on your face.', "That's my foot!..." | y06-awake, y07-green-face, y08-my-foot, y09-sewers |
| Potter, first meeting | "Pots! Good pots! No? Nobody wants pots.", the brother's, the hundred pots | p01-first, p02-city, p03-hundred |
| The stone, no gem | "It used to hum, and I'd hum along at my wheel...", "To their post, up by the temple..." | p04-stone, p05-post |
| We've got that gem. (item 4629) | "Then put it back! I'm tired of humming alone." | p07-stone-gem, p08-put-it-back |
| The gem put back (by hand: the eye on the obelisk, Use) | "The gem clicks into the hole. The obelisk begins to hum!", the gem shines in it, n168's bit 15 set | p09-obelisk, p10-gem-back, p11-obelisk-lit |
| That stone by the west wall is humming. | "You hear it, too? I've been humming along all day! If the templars ask me about it, I'm deaf." | p12-stone-hums, p13-humming |
| Potter after the sickness | "The man next door and his wife woke up! Now he wants his pot back, and I've already sold it.", the three he offered | p14-awake, p15-sold, p16-three |

## What was wrong, and what became of it

| Seen | Now |
| --- | --- |
| The daughter called for her mother, after "I heard what you did to Mother." | With her mother dead she cries "Help! They killed Mother, and now they're killing me!", and a caught thief hears "Help! They're robbing me!" |
| The patriarch handed over his thousand under the narrator's emblem: a message in a line takes the speaker's face away | The narration is gone, and he pays with his own face (seen in the game) |
| With both her children dead and the ring given, the matriarch named only one | "Do not speak to me of my children." |
| (Two readers after the play) The matriarch heard twice that the Druid is dead; the pilot told a party that had killed the lady "Get away from my skimmer." and later steered for no reason; the bartender's and the Druid's words on a death didn't fit every way it can happen; the Watcher's five lamps "waiting to be touched" after some were lit | She remembers it (number 162, bit 12), and the lines are reworded. Seen in the game: [the last look](#the-last-look) |
| The questions at the dead pilot's tiller came again on every square of a strip two deep | The strip is one square deep and lies right before his deck, so a walk asks once. Seen in the game: three noes and the party stands where it was; back on the strip it asks again; a yes sails to the Druid's isle |
| The boy's bed goes when he does: bed and boy are one picture | Left as it is |
| The helm's night and the cure's are always eight hours, so the sun can come up at midnight | Left as it is (older than these talks) |

## The last look

After two more readers, one game more (build `0c29fca6`), for the lines reworded since. All came word for word as in the layouts.

| Step (numbers set) | Seen |
| --- | --- |
| The pilot, the ring given (n178=1024): what happened to her husband, and the black ruins | "The last I saw of him, his sail was going toward the black ruins."; "Black walls, under the silt, and a locked door, they say. I won't sail there just so you can knock. A ssurran went there once. Ask his tribe what happened to him." |
| The lady killed before she asked for anything (n165=2048) | "I sail for the big house, and I've heard who you killed. Get away from my skimmer." |
| The same, her husband's ring found (n178=1024) | "The lady's dead, and they say it was you. I've got nobody else to sail for, so I'll steer. But I don't have to like it." |
| The Druid: his son is very sick; his son is dead (n165=4096) | "Alive.... Don't mind me, it's only the smoke. His mother can pay a healer for a fever. She'd only need me for a shapechanger's bite! Then there's one in that house!"; "Dead.... It must have been a shapechanger's bite. No healer in that house would know the cure, but I do! And I was here all this time, talking to the trees." |
| The matriarch hears that the Druid is dead (n164=2048, n180=8) | "And what do I tell my son? He heard you come in."; n162 became 4096; the next visit: "I have not told my son that there will be no cure. He thinks that you came to sell me silk." |
| The bartender, Cuetzal dead (n218=2, n195=1) | "My best customer's dead! Cuetzal never missed a night here! Do you know how many jars that is, at two ceramic each?" |

Not seen in the game: the matriarch's "Do not speak to me of my children." and "of my son."; "The Druid's dead, so the cure won't last."; the Watcher's shorter box when he dies after the promise.

## Learned

- **A talk picture without the pointer on the words**: `click.py 10 104 none` before `shot.sh`. A pointer resting in the reply box colours a row red.
- With six replies or more, one MORE click goes to the last five.
- **The boy in his bed**: `talk.sh` misses him (he lies lower than a standing figure, and the party stands in the way). Jump, put the leader at (1664, 752)
  with the camera at (1528, 656), look at screen (106, 64); the lips are at (143, 92).
- **The daughter**: jump to square (96, 51) in the passage, walk to (1504, 784) and (1496, 760), look at map (1530, 724). From the passage it is NO LINE OF SIGHT.
- After several teleports in one spot the party can't walk ("NO PATH FROM HERE" everywhere): load the save again.
- **The gate**: the last step with the Up key. A click that takes the leader onto the trigger can also close its message unseen, and the party is inside
  before a picture. The script sets Let in only after the click on the message: change no number until the party is inside.
- With the log panel up a member under it can't be clicked to end a turn: L first.
- A `startat.py` jump away from a map leaves that map's visit rolls set (`n162` = 255 on the merchants' isle), so the pilot, killed on the Druid's isle,
  still stood at the dock and talked. With `n162=0` before the way home he was gone. It is the guide's known trap of the jump, not a fault: a real way out clears the number.
- Setting the camera (`camera.py X Y`) shows only after the pointer has moved a few times: a click worked out from the new camera at once misses.
  `click.py 60 150 none` two or three times with a short wait, then read the camera again.
- `walkto.py` won't click below y 115 right of x 130, where the log panel is, hidden or not. With the target there it clicks the leader's own square and says
  NO PATH FROM HERE. Set the camera so that the target is in the upper half, or click it with `click.py`.
- The lamps: look pointer, a click on the lamp itself (the three added ones only answer on their stem, about 5 above their `at`), the look box's third button. The box opens
  left or right of the lamp, so take its place from a picture.
- Toma lies down: click about 7 below his `at`, not above it. Never jump onto him: a member stands in front and the USE screen opens.
- `killfoes.py` in the dock's fight also "killed" the house agent, the pilots and creatures of other maps: restart after it.
- `fightout.sh` clicks a death's narration away. Tab and Return a turn at a time, with a look in the dice log between, keeps it for the picture.
- `talkpick.py` works a talk by the words of its replies, and reads the page after MORE from the game (the first row shown, DS:1F0Bh): made from this play's scripts, and tried on the
  Old Pilot's six questions.
- A jump while a talk is still open does nothing but close it, and the teleport after it then drops the party somewhere on the old map. End the talk first.
- One pick of a pocket is allowed for each person. The loader keys it to the first member's name, so `foeset.py 0 name=X` gives another try (put the name back). A caught pick starts the fight: `fightout.sh` with `PT_NO_EDIT` unset ends it in a round.
- For Cuetzal: `gameclock.py 20`, a jump to the pens (41 99 57), `n170=0 n219=0`, then 46 16 30. He is at (208, 106) on the screen for the attack pointer.
- The obelisk: from 46 14 86, the eye on (120, 40), then the third button of its box (203, 69).

## Not played

- The hall fight to its end (left in round 1, the game loaded again); the ring's scene after it was reached with the facts set.
- The cure given by the matriarch to its end (played in the first play); this time it was left at "Now I have to tell him the truth.".
- The raid; the gate with nobody dead ("No thieves in this house!"); the dare said after the cages were opened.
- The killing of the boy, the Druid, the pilot and the young: facts set.
- A lamp touched out of turn with the Watcher dead (the count back to 0), and the wall-walkers of the tunnel.
- The pilot killed on the giants' isle or at the ruins (their `killed` is the same as on the two played).
- The death greeting for the lady or the boy killed before the plea: the daughter's was played, and the line is the same.
- Hadra's own walk from the camp to the cliff, the raid's fight to its end, and what the matriarch says of a dead pilot.
- "Giants? Won't they eat us?" ("They eat erdlus..."), "What if the giants don't call us?" after the promise, and the other lines outside the list: the maze, the golem, the news's price, "Your son is dead." after the word was out, the flower after a fight.
- "Thief! Haven't you taken enough from me?" (the pick with the boy dead).
- The helm on a later visit happens in the story only if the pack had no room for it; the state was set by hand.
- Washing the jars; "Pehtucl sent us."; the pen freed, the stores opened and the sleepers awake at the bartender's.
- The basin stopped, the giants fought and the deaths of Pehtucl, the matriarch, her daughter and the boy (in his sickbed) were set by number.
