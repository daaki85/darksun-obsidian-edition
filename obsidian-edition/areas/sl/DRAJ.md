# The City of Draj for Shattered Lands

A last chapter after the last battle: the sorcerer-king Tectuktitlay is awake in his pyramid, the crops around Draj die in
one night, and people in the city fall asleep and don't wake. Nine layouts make it, four new maps and five of the
game's own with something added. The Loader builds them in Shattered Lands beside [the Grey Isles](README.md), and the
release zip ships the nine JSON files (this page stays out). Players have it from release 3.0.0.

**Shattered Lands is enough.** The pyramid's jaguar and golem are figures of our own (`art/grey-isles/sl/jaguar` and
`obsidian-golem`; until 2026-12-23 they came from Wake of the Ravager's files). The nine layouts name each other
(`requires`): if one can't be built, all nine are left out, and the Loader names them under **Started without**. The villa
needs the Isles' `merchants-isle.json` and `fear-maze.json` too.

The first three new maps were made as 17, 23 and 32 and moved past the game's own numbers on 2026-12-23, so a player's own map on
one of those still loads. Logs from before that day use the old numbers.

| Slot | Layout | Built from | Sky |
| --- | --- | --- | --- |
| 46 | `draj-market.json` | Area 11's houses in the arena's colours, under the arena's own front | Open |
| 47 | `draj-villa.json` | Area 11's houses again, as the house's front court in the market; the pool is area 41's | Indoors |
| 48 | `draj-pyramid.json` | Area 28's walls in the arena's red | Indoors |
| 50 | `draj-hemp.json` | The ground, furrows and ditches of the game's own fields (area 38), with hemp of our own | Open |
| 40 | `draj-sewers.json` | The game's own sewers, with one trigger added | As the game has it |
| 41 | `draj-pens.json` | The game's own slave pens, half empty after the war | As the game has it |
| 42 | `draj-arena.json` | The game's own arena, empty after the war but for a new announcer and what she feeds | As the game has it |
| 38 | `draj-fields.json` | The game's own fields, with the far end of the villa's tunnel, the path to the hemp fields, and the two braxat if they were let go | As the game has it |
| 11 | `draj-teaquetzl.json` | The game's own Teaquetzl, with the serf and those who got out of Draj added | As the game has it |

## The way in

Everything waits for the game's own yes/no number 138, set when the last battle is won (GPL 62, 1685h).

- **The news.** A serf waits in Teaquetzl (57, 86) and speaks to the party when he sees them. He walked from Draj to
  ask for help: whole rows of crops died in one night, and his brother won't wake. Ylakez sent him. He names the drain and
  the green pipe. The party needn't have met him to climb in.
- **In.** The green pool in the sewers (122-125, 36-37) asks, then leads up the pens' old grate into the market (25, 55).
- **Out.** The grate leads back down. The market's north gate leads to the pyramid, the alley on its east side to the
  villa, and each leads back. The Golden Moon Gate only turns the party around.
- **The hemp fields.** In the fields by the wall the path along the northern side ditch runs on east (123-124, 41-42) and asks, then
  leads to the hemp fields (8, 69). Their west edge (0-1, 66-72) leads back to (120, 41).
- **The arena.** GPL 2 no longer starts bouts in the sorcerer-king's honour and GPL 3 lets the party out by the pens' corridor.
  Who is there now: [the arena](#the-arena-and-its-two-braxat).

## The market's people

By day (06:00 to 18:00): the avenue, temple gate and post guards in pairs, the Obsidian Smith, the Fruit Seller, the Cloak
Seller, Izel, the hungry woman, the potter, a slave, and four guards at the pen by the south gate. By night: a watch of two
on the avenue, two at the pen, a deserter, a drinker and Balint's son Cuetzal in the pulque house, and the man who feeds
the jaguars, Xicotencatl, by the temple gate. Ylakez, the weaver, the bartender and the dyer are always there. The temple gate
can be passed only by night, by day in robes, or by day on a psionicist's word.

- **The guards** ask once who the party belongs to. A good lie, 20 ceramic or going away lets them by. "We don't have
  a master." starts a fight. An elf isn't believed and pays more: [race and class](#who-notices-race-and-class).
- **The bartender** has rumours of the rich, the hungry, the pens and the arena, true as the story stands, and is a way into two quests without
  Ylakez: Balint's grain and the pen by the south gate. Cuetzal's name costs a jar (2 ceramic) or a threat. After a threat a jar costs 5,
  till it is paid or the party washes his jars. He doesn't know where Ylakez hides, what the basin does, or of the tally.
- **The alarm.** That answer, or a dead guard, sets it, and every guard then attacks on sight. It dies down once night
  falls or morning comes, seen to on the way up the pipe.
- **Gear and stats.** The guards are 4th-level warriors (Veiled Alliance, PDF page 44) with the abilities of the pens'
  Arena Guards, their armour class from the leather they wear and drop. They carry what the fields' guards do, and some
  have a fruit. Only they and the hired knives can be looted. The townsfolk are 1st level and unarmed.
- **What they carry is what is drawn**, on every map of the chapter, and an armour class comes from what is worn. Somebody with
  empty hands is drawn with empty hands (the prisoners, the dyer): [the figures](../../DEVELOPMENT-CONTENT.md#the-games-peoples-gear). Everybody
  was checked by role, class and wealth on 2026-12-23
  ([the list, with pictures](https://github.com/daaki85/darksun-obsidian-edition/pull/1440)). Friends whom nobody fights carry nothing, even where the
  books give them something: Xicotencatl, Tlotipec, Cocoton and Chimali.
- **A caught thief** hears from everybody in Draj, on all its maps, in words of their own (`caught`). Then they fight as they
  do when struck: guards, patrols and the count's men together, anybody else alone. Those who are only ever met in a fight and
  the jaguars have no such line.
- **The pen** (gate at 90, 84) holds four captives. By day a mul can bluff its guards into leaving. If the bluff
  fails, they fight, as they do with anybody else. By night the two there wait for a priest: whoever says they have come for the
  captives is let in, as Xicotencatl hints. Once a captive has been killed nobody can talk the rest out any more.
- **Hired knives** wait by the villa's alley (108, 61-66) on the first night after Balint has paid the party, and say who
  sent them.
- **Four magic wares** (Daaki's choice, 2026-12-22): the Obsidian Smith sells the Smoking Mirror and the Maca, the Cloak
  Seller the Cloak of Arachnida and the Cloak of Protection +2. [The new things](#the-new-things) has their numbers.
- **The smith's own talk.** He is a merchant with a talk of his own. With the Golem's Heart in somebody's pack he calls out
  to the party and opens the talk, not the shop ("Show me your goods." opens it from there). He makes Stoneheart from the
  heart, for nothing, and the heart is gone from the pack.

Three talks take their lore, and no numbers, from *The City-State of Draj* (athas.org, 2003, a fan book): the gate guards who
won't stand at the gate at night (pp. 18-19 and 57; Xicotencatl), the ball game that settles a quarrel (pp. 13-14; the potter)
and the thorn for a child who lies (p. 12; Cuetzal). The book is set after Tectuktitlay's death, so what it says of the court isn't used.

## The wizard who can't

One of the three side stories of 2026-12-26 (Daaki's answer: she always stays the leader). Everybody in the Veiled Alliance believes that Chimali
could burn an army. She is a 4th level apprentice who bluffs, and only Cocoton knows. She asks the party to the Green Test: a newcomer casts a spell in
the hemp fields at night, and a defiler's magic kills the plants.

- **Where and when.** She asks once the basin has stopped, in the pyramid or, with the bowl carried down to her, in Teaquetzl. The three stand in the hemp fields' west clearing (area 50; 27-44, 50-60) from 18:00 to 6:00. A party that
  is there already when night falls meets them at its next step in the clearing.
- **The test.** Ohtli's spell turns the hemp round him to ash, and the templars are waiting. Chimali calls on them to kneel, no fire comes, and Cocoton
  carries her off. The party fights two Moon Priests and four Jaguar Warriors. Ohtli gives up when he is beaten, and lives.
- **The verdict.** Spared, Ohtli counts the Alliance's food from then on, in the pyramid and in Teaquetzl. By the rule, Cocoton kills him.

| Ending | How | What it brings |
| --- | --- | --- |
| The secret kept | Promise Chimali not to tell | Her Ring of Protection +2 |
| A real spell | A preserver teaches her one, or the party gives her two different scrolls out of Enlarge, Gaze Reflection, Blur and Blink | The ring too, if it wasn't given. She can cast it, and everybody sees |
| The Alliance attacked | In the field or at home | It is gone, and both quests close |

The story gives 5,000 experience points, once.

- **They leave together.** Chimali, Cocoton, Nauhyotl and Ohtli have one fact for their deaths, `Alliance gone`, and every roll that places them tests it.
  Ohtli stands in a group of his own (`Test ohtli`), so he is sent off as soon as one of the others is attacked, or he would speak of a dead Chimali as alive.
- **Chimali calls, and the player opens the talk.** A talk that opens by itself leaves the view where it is, and the box hid the people in the clearing.
- **How hard.** 3 to 4 rounds for a party of levels 8 and 9, which took 11 to 54 damage.
- **From the books:** *Veiled Alliance* pp. 42 (the Green Test) and 43-44 (Chimali, who can't do what her people think, and the old templar with
  his gold for Nauhyotl). Ohtli is ours.
- `tests/test_draj_chimali.py` walks every state of it.

## Stolen silk

One of the three side stories of 2026-12-26 (Daaki's answers: "Either side, or both pay", and House Tsalaxa is never beaten for good). Citlali
of House Voyan sells silk from the featherworker's old house (56-73, 71-84) at 900 ceramic a bolt. House Tsalaxa had her caravan robbed and
sells the same silk for half. She ties a red thread into every hem, and a crate in the villa (82, 60) is full of them. The party can cut one off.

| Ending | How | What it brings |
| --- | --- | --- |
| Proof | The hem to Citlali, who shows it to the whole market. That night seven killers come | Her robe. The bodies go to House Tsalaxa's door in the alley, or not |
| House Tsalaxa | The hem to Ydris for 4,000 ceramic and silence, then the crates at her back door (73, 78-79) moved at night for 4,000 more | His men empty her store, and she is gone |
| Both pay | Ydris's money taken, and Citlali warned | She lives and gives 900 ceramic, her driver's pay, but keeps her robe |
| The templars | The hem to Izel | She takes all the silk of both sides |

Each gives 5,000 experience points, once. Citlali killed ends it without them. The fruit seller, the weaver and the bartender each say what became of the store.

- **The tunnel.** The bodies at his door brick up Ydris's tunnel and close his bargain. News of his brother opens it again. No other ending touches it.
- **The night fight** starts at a step into her store (58-71, 80-83) after dark. Citlali fights too (7th level, 40 hit points, a knife's 1d4) and can
  die there. Against the party: four Hired Knives, two House Giants and a **Hired Defiler** (9th level, 45 hit points; Magic Missile, Mirror Image, Stinking
  Cloud, Lightning Bolt, Ice Storm, Cone of Cold). He waits back in the yard (81, 79): with a foe next to him the game's casters use their dagger, and from
  behind the crates he never cast once.
- **Running away.** The living killers are gone by day (`Killers roll`, an encounter that brings nobody and takes them off) and come back at night
  with their wounds healed. The dead stay dead (`Killer 1 dead` to `Killer 7 dead`).
- **When it is won.** `killed` hears only a blow. A knife that died of acid wasn't counted (played), so the store's trigger and Citlali's greeting also
  ask whether all seven are gone while they are out this visit (`Killers roll` clear).
- **How hard.** Computer Control, weapons alone: four at levels 8 to 10 lost 66 and 154 hit points in two plays, three of them 115, the second party 24.
  Nobody fell. 3 to 5 rounds.
- **From the books:** *Dune Trader* pp. 26-27 (Tsalaxa undercuts rivals and hires defilers) and 40 (houses Terg, Voyan and Shakktur, and assassins whose
  bodies were sent back); the silk wyrm, *Dark Sun Campaign Setting* (1991) p. 95. Citlali and the caravan are ours.
- `tests/test_draj_silk.py` walks every state of it: nobody is paid twice, nobody is stuck, every line can be heard.

## The old slave pens (area 41)

The arena's corridor leads down to them once the war is won. The game's own prisoners and guards are gone (`shifts`) and
GPL 137 no longer sends eighteen guards. Four captives sit chained in one cell, with two Arena Guards (4th level)
outside it and two more by the guard room. The captives leave by the grate. Any of the four can be told where to go: on a full map one of them may find no
room on the first visit.

A thief can try the lock of the one by the wall instead (the game's own open locks roll). Open, all four go as with the key, and
nobody has the key for sale any more (they go by `Old pens freed`; `Pens key` stays unset, since nobody paid for it and Pehtucl has nothing to give back). A slip calls the four guards,
those still standing (from inside a shut cell the fight waits until they can reach the party).

**Pehtucl is always there** (8th level, 40 hit points), whatever the party did to him, and he has the key.

- **From a party that never killed him** he wants 1,000 ceramic for the key.
- **He remembers those who did** (fact 218). Tectuktitlay raised him himself, and he can die when his master is done with him.
  They pay 2,000. If he sent them to the Headless Giant in the first game (fact 551), they can bring it up.
- Either way he takes the money, gives the key and calls the guards at once. The money is in his purse when he dies.
- **"Don't make us kill you again."** (Daaki, 2026-12-23), only at the price of 2,000. One throw of a d20 against the speaker's
  CHA (`{"check": ["CHA", 0, 0]}`). Under it he gives the key for nothing, and the guards let the party by (`Old master
  scared`). Over it he calls them: Tectuktitlay would only raise him again.
- Killed first, he leaves the guards nothing to fight for: they let the party take the four and go home. Struck without a word,
  he and his four guards fight together (`attacked`), as every post in the market, the villa and the pyramid does.

**Kurzak** is there only if the party spared him in the escape. His own map script takes him away as the party first comes
back (GPL 137, 733h), so a hook before it (498h) asks once whether he still stands there (`{"here": 29}`) and keeps the
answer (`Kurzak asked`, `Kurzak spared`). An older save that was already back once has the first bit clear and nobody
mentions him. Spared, he sits in chains in the west cell (44, 45), blamed for the grate, and points to Count Kalkin.
What Izel does with the pens is [below](#count-kalkin-and-his-letter).

### The white jaguar

Ular Lael sleeps in the westernmost cell (35-39) once the war is won. The gate is shut, but not locked. She caught the arena's two braxat, and wants
the white jaguar that was seen in the hemp. Her page is *The Complete Gladiator's Handbook*, p. 27: Fighter 11, 122 hit points,
STR 17, DEX 19, lawful evil. Her CON is 17, a point over the book's, so that eleven levels can hold the hit points. The jaguar, the two hired
men and the hunt are ours, and so is the collar. **Nobody has to die** (Daaki, 2026-12-26): whoever falls gets away.

1. **After dark** she leads the party out to the hemp fields (50). Cipac and Tochtli wait there with the net. She has washed Tochtli in erdlu blood, because he is the bait and doesn't know it. The party can send him home, by her or by himself.
2. **The way to the jaguar:** eight daggorans on the path (50-60, 66-77), then a fork (65-68, 72-76). The tracks to the east show claws
   and end with five more daggorans (70-81, 69-80). The ones to the north don't, and a Ranger says why that matters.
3. **The clearing** (80-95, 35-49) has the choice, and each end pays 5,000 experience points once:

| What the party does | What comes of it |
| --- | --- |
| Lets Tochtli sit down as bait | The jaguar claws his back and is caught: 5,000 ceramic and the collar |
| Takes the net, and pulls (STR check at -4) | Held, the same without the clawing. Torn, the jaguar has to be fought: beaten, it gets away, and nothing is paid |
| Lets go of the net | The jaguar gets away, and nothing is paid |
| Talks her down: a speaker who is a Druid or Ranger, or a CHA check, once | She puts the net down, and gives the collar |
| Fights her | The jaguar goes free. She slips into the hemp, and a spotted cat (11 hit dice, 104 hit points) springs out of it. Beaten again, she offers the collar to be let go |

A party that walks home by the west edge before the clearing can come back another night. A caught jaguar lives in her cell. A party that attacks the
two of them there lets it out, and she is gone for good. With a full pack the collar waits in the pens.

**The game's way with the fallen:** a `killed` that leaves takes the body with it, but the fight ends with the last foe, and whatever was spawned in the same script is
gone too. With `spawn` and `fight` and no leaving, her body lay there while she stood beside it and talked. So the cat springs at the party's next
step, by a trigger, which has a second one south of the clearing's edge, where fights end up.

## The arena and its two braxat

An optional fight, once a game (Daaki, 2026-12-25). The king's victory games were called for when the army came home. It never did, so
the stands stayed empty, and nobody has told the two beasts bought for them. All of it waits for the war to be won (138); before that the arena, its Announcer and its bouts
are the game's own, and only the crowd in the gallery is ours.

- **The old Announcer** is never put back. Killed in the box or at the oasis he is dead, as the game has it (GPL 62). Spared,
  he has run, and a party that let him go can say so (fact 409). A party that did neither only hears that he never came back.
- **Papan** has his box (30, 10): a woman who sold erdlu eggs, and sold her cart to feed the braxat. She talks when the party
  comes up from the pens and whenever it speaks to her, tells what will hurt a braxat, what one spits and what the two carry, and opens
  the gate when the party asks. The market lies right behind the arena's front, and she used to be heard over all of it. She can't be struck (`attacked`: "Your attack is blocked by a magical ward.", the game's own words for the
  king's box).
- **The tip.** Xicotencatl fed the two until the templars stopped paying, and says so at the temple gate or by the cages. The
  bartender knows that something down there still eats. Without either of them Papan tells it all herself.
- **The braxat** come out by the east door once the party walks out onto the sand (12-51, 25-44), and talk first (the book gives
  them a human voice and a high intelligence). They can be let go: Papan opens the west door, and the party pays for it ([walking out](#walking-out-of-the-arena)). Else they fight together. Leave in the middle of it and they are still there, and still angry.
- **Won**, Papan has the crowd shout for the party, and has plans for the roofs on their backs.
- **The money.** The crowd throws coins at the win as it does after a slaves' bout ("The crowd throws money down to you.", the game's own
  words, GPL 2 at 1BCh). There it is one to six handfuls of 5 or 10 ceramic pieces about the party's leader; here ten, of 25 to 100, 500
  in all, once (`Braxat beaten`). They lie on the sand until somebody picks them up. A bargain brings none.
- **The crowd** ("It makes no sense to have an arena fight if there is no crowd", Daaki, 2026-12-25) is in the gallery on both
  sides of the box, two groups, and nowhere else: people in the seats all round didn't look right ("The ones on the either side of the
  announcer are probably the only ones that fit.", Daaki, 2026-12-26). The seats stay as the game has them.
  - *The slaves' bouts.* It is there on every way in while the war isn't won (`show` before GPL 2's own arrival, which runs on as it was).
    The game holds its bouts on each of those visits, also when a party comes back after the escape.
  - *After the war* the gallery is empty until the party agrees to fight and Papan calls Draj in from the market (`Crowd in`). People shout as they
    come, as the braxat come out and at the win (the game's own sounds 36 and 37), and are gone on the first visit after it.
  - A party that agrees and then leaves before the gate finds them gone, the gate's offer open again and Papan cross about it (`Walked off`).
- **Badly hurt** in the arena, a party used to hear the old Announcer jeer or the crowd laugh (GPL 3 at 1098, whoever is struck below half of
  their hit points). After the war there is a shout and Papan calls down once instead: "Are you all right down there?"

**The numbers** start from the *Dark Sun Campaign Setting* (1991), PDF page 188, and are the champions' of its kind: 14 hit dice for the page's
10, and a CON of 22, whose +6 a die makes 147 hit points of the dice's 63 (Daaki's rule, 2026-12-25: more hit points come from hit dice
and CON). The dice bring the rest with them: THAC0 7 for the page's 11, better saves, and 9,000 experience points each for 5,000. From the page itself: AC 0,
a spiked club that does 10 more than its dice (STR 22), and only magic to hurt them: weapons of +1 or better. The page lets any steel cut them too, but in the
game plain steel can be had by the armful. It gives no DEX. They have 16, as the judge's guards do, so the AC is -2, and -5 for the one with the shield. They use the
mind first (80 PSP, a score of 15): Psionic Blast, Psychic Crush and Ego Whip, the last in place of the page's inflict pain and mind thrust,
which the game doesn't have. One turn in four, next to a foe, they breathe acid for 2d10, a save for
half ([how](../../DEVELOPMENT-RULES.md#the-braxats-acid-breath)).

**Two blows a round** for the page's one follow the game's own set piece, the Animated Statue, which has four. With the page's numbers the pair
cost a party of levels 8 to 12 a tenth of its hit points.

**The Braxat Shield** is on one of them, the shell of his brother (the page says that the shells make excellent shields): its AC counts for him
until he is dead, and so does its Protection from Normal Missiles. Each has a Spiked Club, worth next to nothing. The other has two gems.

**In the layout.** They stand beside the leader, north-east of where the trigger fires, because the game keeps the view on the leader
and its reply box over the lower part of the picture: anywhere else they would talk out of sight.

### Walking out of the arena

There is a price for leaving the fight once the crowd is in ("There should be repercussions for walking out of the arena fight.", Daaki,
2026-12-25). `Walked out` (194, bit 13) is set when the party lets the two go or runs in the middle of the fight, and
cleared when both are dead, in the arena or in the fields. The market and the road read it.

- **The braxat let go**: the crowd boos, Papan turns its stones from her box to the party, and the gallery empties. No experience points and no money.
- **The party runs** by the corridor to the pens with a braxat alive, in the middle of the blows too (the game's own exit there works only
  between fights): it is asked first, then the same boos and stones, and the crowd goes home. The two stay behind the gate. On the next way in
  Papan calls the city back, the gallery fills again and the fight goes on at the gate. The quiet question there ("Do you go on?") is the other half of
  the same hook.
- **The stones** take 1 to 3 hit points from each member, and miss whoever has 3 or fewer (`graze`): nobody falls to them.
- **The market** makes fun of the party: the dyer and the potter once each, the fruit seller as it comes by. Each has words for
  a party that ran and others for one that let the two go.
- **A fifth dearer.** The smith, the fruit seller and the cloak seller each say why (the cloak seller says how much), ask a fifth more, and keep the smith's Smoking Mirror and Maca
  and the two magic cloaks back. The same three stand there twice in the layout, once at each price (`Smith, dearer` and so on); an arrival
  brings one or the other. No magic ware is in both packs, so none can be bought twice. The party's CHA still counts. Plain cloaks, belts
  and boots cost 24 in play whatever a layout says (`stealth.reprice`), and 29, a fifth more, is left alone (`stealth.DEARER`).
- **Over**, on the next visit after both are dead, the first of the three the party talks to says so.
- **The caravan** (only if they were let go; a party that ran finds them behind Papan's gate still). The cloak seller lost cloaks with
  it, and the bartender saw the kanks come in alone: they ate the drivers and left the kanks (the *Dark Sun Campaign Setting*, p. 88: they hunt by night,
  like intelligent prey best and won't touch a kank). Both name the place, the stone well in the fields.
- **The well** (the fields, 38; the two at 22-25, 85-87, five squares short of the way from the big drain to the north, so a party can pass them).
  They wait there at any hour until they are dead, and speak to the party when it comes near. It can fight, or leave and come
  back, and the second time there is no more talk. They are the arena's two, with the same numbers, gear and experience. No crowd is there, and nobody throws coins.
  One killed stays dead, so there is one shield, and it is the arena's own (an item's `of`).
- **Nothing of the game's meets them.** Area 38 has no wandering foes (its script never calls 98), and the trigger that sees them dead
  keeps clear of the drains and the edges.

## The villa and Balint's grain

- **Ydris** runs the house (Dune Trader, PDF page 26), by the pool by day and in his study by night: a thief of the 8th level with an
  obsidian dagger, and leather under his robe (AC 6). His house guards wear leather and have bone swords, his half-giants brigandine and two
  obsidian swords. His price for the
  tunnel out of the city is Balint's tally, or the news of his brother, the patriarch of the Isles, for a party that has
  unmasked the shapechanger there. The news can also be sold, for 3,000 ceramic, and the tunnel comes with it. Only a party
  that found the bones in the maze (`True bones`) can say that the brother is dead. With Balint dead the tally is worth
  nothing to anybody else: Ydris still wants it if the party has it, and otherwise his men have burned it and the tunnel
  is free. Once he has refused, only the news of his brother changes his mind.
- **The tally** is in the yellow chest of the overseer's office, and only Cuetzal can say so and look the other way (by
  day, once the party has had a jar with him at night). It goes to one of three people, each once: Ydris (the tunnel),
  Izel at the templars' post (Balint is taken away and she hands out some of the grain) or Balint himself (2,000 ceramic, one
  store open for one day, and the hired knives).
- **The stores** can also be opened by killing Balint (5,000 experience points, as Izel and the back door give; his own bargain gives 3,000), or at night by
  the back door (97-106, 90-91) past two guards, who take 100 ceramic. That turns the house on the party.
- **The counting room's chest** (54, 8) holds the Great Sword +3, trapped. Taking it turns the house on the party too. The
  sword leaves Balkazar's chest when this layout is installed (`areastory.GIFTS`).
- **The hidden school** is lit only by night: Tlotipec teaches the Way to slaves and guards (Will and the Way, PDF pages 13-14), and
  sends the party to the man at the temple gate.
- **The tunnel** goes from the last cell (60-62, 90-91) to a ditch in the fields (83-84, 67-68), and back.

### Count Kalkin and his letter

The man Templar Pehtucl's letters went to (GPL 58; no Dark Sun book has him) is a guest in the east bedroom (116, 17), with two
guards of his own (10th level, 80 hit points, scale, shield and long sword). He came for a victory feast and dares not
leave: Tectuktitlay is looking for somebody to blame. House Tsalaxa stays out of what happens to him.

- **What he knows depends on the messengers.** With letter 1 delivered he knows the party at sight. With letter 3 delivered
  Pehtucl put his men in front, and eleven came back; stopped, nobody met them on the road and Pehtucl calls him a coward.
  The layout asks this with `{"letter": n}` ([the four messengers](../../DEVELOPMENT-CONTENT.md#the-four-messengers)).
- **Helped:** letters 2 and 3 are his own, and clear his name. For either he gives gems, and the bed next door (95-97, 10-12),
  the only place in Draj to sleep the night. Letters 1 and 4 only frighten him. The gems are an
  [`offer`](../../DEVELOPMENT-AREAS.md): with no room for them in the speaker's pack, the party keeps the letter.
- **Squeezed:** 2,000 ceramic, once, not to tell Pehtucl what he writes.
- **Robbed:** he carries the unsent letter (30063) and Kalkin's Necklace, which casts Mind Bar on its wearer (75% magic
  resistance to spells on the mind). A failed pick, a demand for the letter or a blow brings his guards.
- **The letter** says that the slaves who led the villages came out of Pehtucl's pens, and that Pehtucl knew.
  - **Izel** has both men locked up and takes the pens: Pehtucl in the middle cell (50, 45) with Kalkin (52, 46). The key to the captives'
    chains comes with it. A word to her then puts Kurzak back in charge (50, 35). She talks of them as locked up once the party has left the market.
  - **Pehtucl** gives the key for it, or 1,000 ceramic if the party has it already, shouts at Kalkin and takes his ink.
  - Whoever of the two is dead is left out: a cell with one man in it, or with none.
- The six warriors on the stair come to the last battle in every case.

## The pyramid

- **Two jaguars** loose by the cages (114, 63) leave a party with a Ranger or a Druid alone and fight any other: 8th level, 76
  hit points (CON 20), DEX 18, THAC0 13, two claws of 1d3, a bite of 1d8 and two hind claws of 1d4+1, 1,400 XP
  each (Monstrous Manual p. 36: one or two together, a rake of 1d4+1).
- **In** by the gate at night, or with Xicotencatl to the jaguar cages. A trapdoor there (112-115, 54-57) and a shelf in the
  kitchen (39, 85) lead to the Veiled Alliance's rooms. Chimali (Veiled Alliance, PDF pages 40-48) says what is above them.
- **The garden's basin** drinks the life of the city for Tectuktitlay (page 48). It must be dealt with for anybody to wake.
- **Queen Tionaca** (48; Dragon Kings, PDF page 91) waits in a room off the east passage (111, 41) and speaks first. The basin
  makes her husband strong, and she likes him better weak.
  - **Trusted** ("We'll do it. Send the guards away."): she sends the warriors of the stair, the garden's east door and the
    basin to look for thieves in the archive. They are gone once the party walks back into the passage. She says that
    the bowl turns on its foot and drinks from whoever stands under the lip. The two priests washing the captives also
    let them go in her name.
  - **Sold** to the stair guards or to Maxtlixoco himself: she is shamed. The stair guards then let the party up to him, and
    everybody fights beside him.
  - **Neither**: she keeps quiet, and the warriors stay.
  - Chimali knows two people in Raam who say she is their daughter Niobe. She doesn't know that name, and forbids it.
  - She gives nothing but her help. The Journal has no quest of hers: her part is in "The sleepers of Draj".
- **Nauhyotl**, a wizard of the Alliance, hides a templar's gold. Shamed for it, he warns the templars, and two more Jaguar
  Warriors wait at the foot of the stair.
- **Maxtlixoco**, the high templar, can be fought as he is, or drained by the bowl first if the queen was trusted or the party has
  a Psionicist or a Preserver. Turning it costs each member up to 12 hit points, leaves him 24 of his 100, and cracks the
  bowl. If he was fought as he is, the bowl can then be broken (STR) or, once the party has met Chimali, carried down to
  the Alliance (STR, harder). Whoever uses it is tested, so the strongest should.
- **His numbers.** A templar of the 15th level: 100 hit points, THAC0 12, STR 19, DEX 20, CON 18, INT 16, WIS 20, CHA 16. He
  has [spells of his own](../../DEVELOPMENT-AREAS.md#a-creatures-own-spells): Hold Person, Flame Strike, Insect Plague, Cure
  Critical Wounds, Ironskin, Harm and Cause Critical Wounds. He wears and drops Moonlight, the Jaguar Helm, the
  Moonscale chest, arms and legs, and a plain shield.
- **Who stands by him**: one of the game's own Elite Guards (12th level, 90 hit points, AC 2 in scale, with a steel sword as in the
  first game), two Moon Priests (AC 6, brigandine and a lotulis) and seven Jaguar Warriors (7th level, 48 hit points, AC 3 in leather, with
  an obsidian sword), one of them by the basin, four from the stair and two from the garden's east door. Those the party has already
  fought are missing. The queen sends all but the priests away. The priests are 8th level, as the game's own templars are,
  and cast from the game's templar list (spell set 7: Hold Person, Cause Fear, Blindness, Blood Flow).
- **Tectuktitlay** only speaks, and his portrait is a shadow on a curtain (Daaki, 2026-12-23). Once the bowl is done and Maxtlixoco and his priests are gone, the party has 10,000
  experience points and an obsidian golem comes down his stair with two Elite Guards. If the captives are already free the
  party may run instead. The golem has the book's numbers (Terrors of the Desert, Golems, Obsidian: 12 Hit Dice, 96 hit
  points, AC 4, one blow of 4d10) and, by `monster kind` 35, what the books give all golems: only +1 weapons hurt it, and
  neither poison nor a charm or hold does. One turn in four it smashes its fists together (4d8 in a cone, a save halves). It leaves the Golem's Heart, for the smith in the market.
- By day two Moon Priests stand in the hall, by night two Jaguar Warriors. Both let the party by for the word "jaguars".

## The robes and the obelisk

- **Cuetzal lends robes** once the party knows of the sickness. The avenue's guards and the night watch let them by, and
  the temple gate opens by day too. The hall's priests ask who sent them, and nobody who knows the templars is fooled:
  Izel, Pehtucl and the warriors on the stair take no notice of them.
- **The obelisk** by the west wall (11, 83) has lost its gem. The potter says who dug it out. It lies in a chest at the
  templars' post (101, 31), which Izel watches by day. With the gem in, the obelisk hums and Llod's Rod has a seventh stop
  (`"obelisk"`, `areahooks.obelisk`). The gem is an item of this layout's own, so it fits none of the game's six.

## The new things

All but the Great Sword are named items in the layouts (`items`), and cross into Wake of the Ravager with a party that goes on
there ([how](../../DEVELOPMENT-AREAS.md#named-items-and-placement-sheets)).

| Thing | From | What it is |
| --- | --- | --- |
| Moonlight | Maxtlixoco | Obsidian long sword, an item type of its own (`dsloader/moonlight.py`). By day +2 and 1d8 (1d12 against the large). At night, 18:00 to 06:00, +4 and 2d8 (2d12). Whoever wields it has the Eternal Light Coin's light, which also halves a thief's chance to hide at night. Worth 62,400. |
| Moonscale chest, arms, legs | Maxtlixoco | Scale armor +1. Worth 8,000, 4,000 and 4,000. |
| Jaguar Helm | Maxtlixoco | Bone helm +2, with Blur while it is worn. Worth 20,000. |
| Golem's Heart | The golem | Does nothing itself, and no shop takes it. The Obsidian Smith makes Stoneheart from it. |
| Stoneheart | The Obsidian Smith | Obsidian mace +4. Worth 65,000. |
| Smoking Mirror | The Obsidian Smith sells it | Obsidian dagger +3 with Cause Fear on whoever it hits. Worth 63,600. |
| Maca | The Obsidian Smith sells it | Club +2. Worth 41,600. |
| Cloak of Arachnida | The Cloak Seller sells it | Free Action while it is worn, and 4 better on saves against paralysis, poison and death. Worth 25,000. |
| Cloak of Protection +2 | The Cloak Seller sells it | AC and saves 2 better, by the rules for such a cloak. Worth 30,000. |
| Ular's Collar | Ular Lael | A collar that gives DEX +3 while it is worn, as El's Ring does. Worth 15,000. |
| Wyrm Silk Robe | Citlali | A robe +2 of silk: AC 2 better, +1 on every save, Resist Fire while it is worn, and one more change of shape a day for a druid. Worth 25,000. |
| Braxat Shield | One of the arena's two braxat | Bone shield +2: AC 3 better in a hand, and Protection from Normal Missiles while it is worn. Worth 60,000. |
| Great Sword +3 | The villa's counting room | The game's own from Balkazar's chest, moved. |

The shops ask 85% of those prices: 54,060 for the Smoking Mirror, 35,360 for the Maca, 21,250 for the Cloak of Arachnida
and 25,500 for the Cloak of Protection, as played on 2026-12-23.

## How hard it is

Played by three parties with the game's Computer Control and weapons alone, their hit points full before nearly every fight
([the log](../../../playtest/logs/2026-12-23-draj-side-by-side.md)).

**Maxtlixoco has changed since.** In these plays he had 72 hit points, plainer scores, a sword +2, unenchanted scale armour and
the priests' spell list, and two Elite Guards and six Jaguar Warriors stood by him. His rows below are for that fight.

**So have the gear and numbers of the Elite Guards, Jaguar Warriors and Moon Priests.** Played again with them by the second party (levels 8 to
11): Maxtlixoco at full strength 62%, nobody fell; the golem 20%; the last patrol 24%, 30% and 48% in three plays, one member down in two
([the log](../../../playtest/logs/2026-12-23-draj-kalkin.md#everybody-drawn-with-what-they-carry)).

Lost is the damage taken as a share of the party's hit points.

| Fight | Levels 8 to 10, +1 weapons | Levels 8 to 11 | Levels 9 to 12, the best gear |
| --- | --- | --- | --- |
| Maxtlixoco, two Elite Guards, two Moon Priests, six Jaguar Warriors | 53% | 65%, one fell | 50%, one fell |
| Maxtlixoco weakened by the bowl, two Moon Priests (the queen's way) | 0% | 3% | |
| The golem and two Elite Guards | 30% | 28% | 23% |
| The last patrol | 9% | 10% | 14% |
| Ydris's men | 16% | | |
| The two braxat as first built, with 10 hit dice ([the log](../../../playtest/logs/2026-12-25-draj-braxat.md)) | 14% to 26%, twice about 40% | 18% | 7% to 19% |

The braxat are meant for a party of four that has won the war. With the 14 hit dice they have now, seven fights by Computer Control, of 4 to 6
rounds, cost such parties 16% to 45% of their hit points, and one member was at 0 once. As first built, two people of the first party beat
them too, in 10 rounds, with a sixth of their hit points left.

The guards of the city and the villa are 4th to 7th level, as the books have them, and cost such a party next to nothing.
The end is the test: Maxtlixoco, then the golem.

Played again by a party that casts, and by small ones with weapons alone:

| Fight | Levels 8 to 11, casting | Three people | Two people |
| --- | --- | --- | --- |
| Maxtlixoco at full strength | 45% with Stoneskin and Haste, else lost | Lost | Lost |
| Maxtlixoco weakened by the bowl | 15%, turned by the party's own preserver | 0%, by the queen's help | 9 to 11%, by the queen's help |
| The golem and two Elite Guards | 21% | 40% | Lost once, 76% once |
| The last patrol | 34% | 52%, one fell | Lost |
| Ydris's men | 10% | | |

No fight changes with the size of the party. Two people can still see the chapter through without the three hard fights: the
queen's help (or a preserver or psionicist at the bowl), the captives freed before the bowl breaks, so that they may run from the
golem, and Balint's grain opened, so that the market's people stand in the patrol's way.

## The endings

- **The grate** (25, 55) is the way home. Once the basin is dealt with, the first step onto it brings one of three things:
  Ydris's men (the house was robbed or fought, and Ydris lives), the people of the market, who stand in the guards' way
  (Balint's grain was opened), or Tectuktitlay's last patrol (neither): an Elite Guard, four Jaguar Warriors, two archers and
  a Moon Priest. Ydris sends three half-giants and three house guards.
  They all start in the street. Two of the patrol and two of Ydris's stand 6 to 9 squares off, by the well: closer in, the patrol beat three of
  four down (one play), where from there it was nine rounds and one down, as with the two inside the house.
- **The serf in Teaquetzl** hears that everybody woke up and goes home. What became of the city follows, page by page:
  the bowl, the captives, the grain, the count's letter, the house and the queen, each as the party left it. The party has 10,000 experience
  points.
- **Those who got out** live in Teaquetzl from then on (or once the serf is dead): the pen's captives, the old pens', the pyramid's, and Chimali and
  Cocoton if they have the bowl. Behind the pyramid's kitchen the Alliance's rooms are then empty.
- **The Journal** has sixteen quests, under "The city of Draj" (`quests.py`; `tests/test_quests.py` names their bits): Ylakez's
  messenger, The sleepers of Draj, The golem's heart, Home to Teaquetzl, Balint's grain, The pen by the south gate, The
  last four in the pens, The captives in the pyramid, A bargain with House Tsalaxa, The count's letter, The braxat under the arena, The braxat by the well, Stolen silk, The Green Test, Chimali's spell, and The white jaguar.

### Who has been told what

Any talk can be left at any line, and the people of Draj can be met in any order, so a line or a reply that builds on
something asks whether it was said (`tests/test_draj_told.py` plays the talks in every order). The flags of 214 keep it:

- **Father known, Brother known, Spare asked:** what Ylakez has told of Balint and Cuetzal, and that she asked for Balint's life.
- **Price known:** what Ydris wants for the tunnel.
- **Garden known:** Chimali has named the Crystal Garden.
- **Queen's wish, Bowl known:** Tionaca has said what she wants gone, and how the bowl turns.
- **Jaguars heard:** the roar in the hall (79-87, 88), so the party can say it feeds them.
- **Jar bought, Jars threatened:** how the party has treated the bartender.

A first meeting with Ylakez counts whenever it comes, also after the basin has stopped. A new line that takes something for
granted gets its test there.

### When somebody is killed

An `every` encounter puts back whoever is missing, the killed too, so everybody with a name and a part in the story has a
flag that their `killed` sets and their encounter's `unless` reads. Guards, patrols, knives and beasts come back.
`tests/test_quest_deaths.py` kills everybody a quest needs and finds every line that names one of them (a line that stays true
is listed there with the reason), and `tests/test_draj_deaths.py` checks the talks.

| Killed | What changes |
| --- | --- |
| Ylakez | The weaver throws the party out. The serf hears it once ("She's dead.") and says no more of her, and the Journal's quest ends. |
| Cuetzal | Nobody sends the party to him, and the tally's chest is left open by day. |
| Izel | Her guards fight for her, her keys to the pens lie there if she had them, her chest is open, and her name opens no door. |
| Ydris, Tlotipec, Xicotencatl | The others say so, or don't bring them up. With Tlotipec dead his word to Xicotencatl never came, so the pen's captives have to be freed first, or a preserver shows him the Alliance's sign. With Xicotencatl dead Chimali greets the party without his name. |
| Anybody of the Alliance | The others fight. Whoever is left has gone by the next visit, and Xicotencatl won't help again. |
| Tionaca | No help at the bowl, and the guards don't believe that she is plotting. |
| The serf | The freed people still come to Teaquetzl. The Journal's last quest ends. |
| The smith | Nobody can work the golem's heart, and that quest ends. |
| The braxat | Both dead, Papan calls the win and the quest is done. By the well the Journal's own quest of the well is done, and the market's prices go back. |
| Citlali | Stolen silk ends without experience. Killed in the night fight, she leaves her robe in the strongbox (60, 82). Her neighbours speak of it. |
| A captive | The others in the same pen want nothing more from the party, and that quest ends. In the pyramid they still run. |

**The four in the old pens never saw the party's escape.** "They killed everybody except for myself.", says the Trustee on the rack
(GPL 147), so these four were bought later (Daaki, 2026-12-23).

### Who notices race and class

Added 2026-12-26 (Daaki's ask, for 3.0.0). The one who talks counts, not the whole party (`race` and `class` in the area
builder's tests), so somebody else can do the talking. People remark unasked only on what they can see, a race. A class
shows when the player picks its reply. No new saved numbers: the greetings go by the flags of a first meeting.

| Who | What changes in play |
| --- | --- |
| Avenue guard, night watch | An elf's story isn't believed, and the bribe is 50 ceramic, not 20. Leaving still works. A half-giant is taken for a straggler of the half-giant regiment, and a mul by day for the new overseer: both can pass on that. |
| South pen, by day | A mul can claim to be the new overseer. If a d20 comes up at the mul's CHA or less, all four guards go home. If not, they fight. |
| Pyramid gate, by day | A psionicist says that the House of the Mind sent them, and is let in without robes. |
| Xicotencatl at the gate, by night | A preserver shows the Veiled Alliance's sign and is led in, with no pen to empty first. Anybody else asks about his cart. After the basin has stopped he still shows the way to the Alliance, if he hasn't yet. |
| Old pens | A thief can open the captives' lock without the key (above). |

New words only: the bartender (every race but a human), the fruit and cloak sellers, Izel, the villa's door guard, Kurzak
in chains and Papan by race; Ylakez to a cleric or druid, the serf to a druid or preserver, Chimali to a preserver,
Tlotipec to a psionicist, Cocoton to a mul.

From the books (printed pages): Draj's Tectuktitlay has turned against the elves (Dune Trader p. 46) and elves are watched as thieves
wherever they trade; half-giants fill regiments of their own, and muls are bred for the arena and end as overseers and
guards (Wanderer's Journal pp. 19-21, Dune Trader p. 26); thri-kreen are rare and disliked in Draj for eating its livestock,
and never sleep (Thri-Kreen of Athas pp. 70, 20); halflings are rare in cities (Wanderer's Journal p. 21); the
House of the Mind is Tectuktitlay's own school of psionics (The Will and the Way p. 12); a hand over the lower face
asks for the local Alliance (Wanderer's Journal p. 19), whose skull racks in Draj chatter at defiler magic (Veiled Alliance p. 39); a defiler
leaves ash where nothing grows. `tests/test_draj_race_class.py` walks every one of these roads.

## Saved numbers

| Number | File | Bits |
| --- | --- | --- |
| 168 | market | 0 News, 1 In the city, 2 Arena quiet, 3 Alarm, 4 Raised by day, 5 Guard passed, 6 Met Ylakez, 7 Sickness known, 8 Grain asked, 9 Fed the hungry, 10 Weaver told, 11 Pen freed, 12 Met Xicotencatl, 13 Keeper inside, 14 Serf home, 15 Obelisk lit |
| 170 | market | 0 to 5 who is out this visit, 6 Heart forged, 7 Pens key, 8 Old pens freed, 9 Old master dead, 10 Pens passed, 11 the cages' visit, 12 Pens seen, 13 Robes, 14 Grate passed, 15 the hideout's visit |
| 169 | pyramid | 0 the serf's visit, 1 Passage shown, 2 Captives freed, 3 Met Chimali, 4 Raam news, 5 Nauhyotl shamed, 6 Met queen, 7 Queen trusted, 8 Queen betrayed, 9 Tectuktitlay spoke (`King spoke`), 10 Basin done, 11 Basin broken, 12 Basin carried, 13 Golem up, 14 and 15 who is in the hall this visit |
| 195 | villa | 0 Cuetzal told, 1 Tally, 2 Balint gone, 3 Balint paid, 4 Grain opened, 5 Met Ydris, 6 Tunnel, 7 House hostile, 8 Ydris dead, 9 Met Tlotipec, 10 Tlotipec vouches, 11 Brother told, 12 Balint dead, 13 Knives done, 14 Izel has tally, 15 Golem broken |
| 197 | villa | 0 to 6 who is in this visit, 7 Watch paid, 8 Tally found, 9 Sword taken, 10 to 13 the freed people's visits (pen, cell, garden, Alliance), 14 Ydris refused, 15 the old pens' guards' visit |
| 194 | arena | 0 Met Papan, 1 Heard of braxat, 2 Games on, 3 Braxat out, 4 Braxat angry, 5 Braxat gone, 6 Braxat beaten, 7 Winners met, 8 Papan's visit, 9 West door tried, 10 Papan worried, 11 Crowd in, 12 Walked off, 13 Walked out |
| 214 | villa | 0 to 3 who is in the old pens this visit (Kurzak in chains, Kurzak with his keys, Pehtucl's cell, Kalkin's), 4 Father known, 5 Brother known, 6 Spare asked, 7 Price known, 8 Garden known, 9 Queen's wish, 10 Bowl known, 11 Jaguars heard, 12 Jar bought, 13 Jars threatened, 14 Count named (Kurzak has told the party of Kalkin), 15 Count denied (the party told him that it didn't take his letter) |
| 215 | villa | 0 Old master scared, 1 Met Kalkin, 2 Count paid, 3 Count helped, 4 Count dead, 5 Count hostile, 6 the count's visit, 7 Izel has letter, 8 Pehtucl has letter, 9 Kurzak asked, 10 Kurzak spared, 11 Kurzak has keys, 12 Met Kurzak, 13 Necklace missed, 14 Count called brave (letter 3 given back), 15 Izel settled (the party has left the market since she read the letter) |
| 218 | market | Killed: 0 Ylakez, 1 Cuetzal, 2 Izel, 3 Xicotencatl, 4 Tlotipec, 6 the serf, 7 the queen, 8 the smith, 9 the fruit seller, 10 the cloak seller. 5 Alliance gone, 11 Death told (the serf knows about Ylakez), 12 Pen hurt and 14 Cell hurt (one of the captives by the south gate, or in the old pens, killed), 13 Cell seen (the four have met the party), 15 Four got out |
| 219 | market | 0 to 4 who is out this visit (Izel, the smith, the fruit and cloak sellers, Cuetzal), 5 Captives hurt (the pyramid's), 6 to 8 the freed people hurt (pen, cell, garden), 9 Folk come (they are in Teaquetzl from now on), 10 Night rolled (the `dusk` lanes: which half of the day the market was last rolled for), 11 to 13 the Jaguar Warriors have stopped the party (the big stair, its foot, the garden's door: their line comes once), 14 Heard the proclamation (Izel has said that the king never left) |
| 221 | market | 0 to 2 the dearer smith, fruit seller and cloak seller are out this visit, 3 and 4 the dyer and the potter have mocked the party, 5 Dear told (one of the three has said why it is dearer), 6 Caravan told |
| 226 | hemp fields | 0 Test asked, 1 Field burnt, 2 Fight won, 3 Ohtli heard, 4 Ohtli spared, 5 Test over, 6 Secret known, 7 Secret kept, 8 Chimali taught, 9 Ring given, 10 Traitor named, 11 Favor used (Cocoton has healed the party), 12 to 14 who is out this visit (the three in the hemp, Ohtli in the pyramid, Ohtli in Teaquetzl), 15 Wizard here (a Preserver was in the party when she was last asked) |
| 227 | hemp fields | 0 First scroll, 1 Two scrolls, 2 Ohtli beaten, 3 to 6 the scrolls she has (Enlarge, Gaze Reflection, Blur, Blink), 7 Field betrayed (set as the test begins if Nauhyotl was already shamed: he told the templars, else they followed Ohtli) |
| 228 | market | 0 Met Citlali, 1 Knots known, 2 Knots found, 3 Silk shown, 4 Killers come, 5 Silk night won, 6 Robe given, 7 Bodies taken, 8 Bodies left, 9 Silence sold, 10 Back door agreed, 11 Back door opened, 12 Silk warned, 13 Silk seized, 14 Citlali dead, 15 her visit |
| 229 | market | 0 Citlali's night visit, 1 Hem, 2 Silk settled, 3 Bodies refused, 4 Robe offered, 5 Knots seen, 6 Killers roll (set at each arrival, clear once the killers are out), 7 to 13 the seven killers dead, 14 Tunnel paid (Ydris has the tally: the tunnel's experience is given once) |
| 222 | fields | 2 Road met, 3 Road beaten, 4 and 5 the two's visits, 6 Bearer dead, 7 Mate dead |
| 230 | hemp fields | 0 Met Ular, 1 Jaguar told, 2 Hunt agreed, 3 Hunt on, 4 Bait known, 5 Bait out, 6 Trail found, 7 Jaguar seen, 8 Jaguar caged, 9 Jaguar free, 10 Hunt lost, 11 Ular beaten, 12 Ular refused (she fought the party), 13 Collar given, 14 Tochtli clawed, 15 Hunt over |
| 231 | hemp fields | 0, 2, 3, 12 and 13 who is out this visit (Ular, she in the hemp, the caged jaguar, Tochtli, Cipac), 1 Boy told, 4 Tracks split, 5 Kill found, 6 Ular swayed, 7 Cat came (she has slipped into the hemp), 8 Net torn, 9 Ular gone, 10 Cat sprung, 11 Cage empty, 14 Cipac gone, 15 Ular asked |

218 and 219 are one long number (the area's ninth), and 228 and 229 another. Free: 194 bits 14 and 15, 219 bit 15, 221 bits 7 to 15,
222 bits 0, 1 and 8 to 15, 227 bits 8 to 15, and 229 bit 15. The files need each other (`requires`), and the villa the Isles' `merchants-isle.json` and
`fear-maze.json`, so the Loader takes all or none.

## Where things are (columns, rows)

**Market.** The Golden Moon Gate is in the south wall (79-87, 94) and the way to the temple precinct in the north
(82-83, 9-11), with a broad avenue between them and a blue stone seal in its middle (80-86, 49-55), where captives are
shown. West side: the pulque house (8-34, 15-33), the weavers (42-66, 14-30), a potter (7-20, 40-52), the dyers (28-50,
39-54), a big household (6-25, 58-74), the obsidian smith (32-50, 68-84), the
featherworker (56-73, 71-84), now Citlali's silk store. The roofed well is in the yard before the smith's door (30-36, 60-65). Its two stones (31, 65 and 34, 65) and the fountain
in the villa's pool (44, 46) give a drink when they are used (`areaart.at_home`). The bazaar is two rows of stalls face to face (53-72, 37-67). East side: the
templars' post (98-121, 15-34), House Tsalaxa's front court (106-125, 40-58), the slaves' quarters (97-125, 66-87)
with a bone pen before its door. The grate over the sewers (object
1234, the pens' own) is in the alley west of the dyers at 24, 51. The stone piece in the empty south-west corner (11, 83)
is one of Llod's obelisks (object 1343, as in Teaquetzl).

**Villa.** The family's rooms and the court are paved, the servants' side and the stores have a trodden floor. The street passage comes in at the west (0-17, 42-48) to the court and its pool with its fountain (24-57, 30-58). North:
dining hall, counting room, the patriarch's study, two bedrooms on a gallery. South-west: kitchen, servants, guards
and armory. The hidden school of the mind is at 46-61, 65-77 with two cells below. East, the grain stores: two cart
lanes (88-92 and 110-113) with nine bins off them, one broken into (96-106, 47-54), the weighing hall (70-84, 36-49),
seed and oil (72-84, 55-62), the overseer's room (67-84, 68-76) and the largest store (68-84, 82-93).

**Pyramid.** The way in is in the south (79-87, 83-97), off the middle of the hall of serpents (52-106, 70-83). The
stair to the Crystal Garden (38-88, 25-58) is at 62-68, 58-76, and Tectuktitlay's stair goes on from it (62-68, 19-28) to
his high chamber (54-88, 4-20), with a bedchamber to the west and a room over the arena to the east. West: the shrine
of the Two Moons (8-32, 4-30), the regalia, the vestry, three priests' cells, the captives (4-28, 62-80) and the room
where they are made ready. East, off one long passage (90-94, 20-66): the royal guard, the archive and vault, his
workroom, four jaguar cages (97-123, 51-60) with one burst, their keeper, and the bones of the garden's dead. The
Veiled Alliance hides behind the kitchen (20-60, 86-95), by a gap at 38-40, 83-88 behind a shelf.

**Hemp fields.** The path comes in from the west (0-8, 66-72) and runs on between the hemp to the ditch (42-64, 67-74), which is crossed
at 61-64, 73-76. Three clearings are cut into the hemp: one in the west (28-44, 51-60) by a lane from the south (33-36, 60-66), a small one
(72-81, 69-80) entered from the west (68-72, 73-76), and a large one in the north-east (80-95, 35-49) whose only way in is a lane from the
south (86-90, 48-60). A road goes round the outside of it all.

**Resting.** Fire rings (object 1310) are at (117, 73) in the jaguar keeper's room and at (36, 93) with the Veiled Alliance,
both in the pyramid; Count Kalkin's friends have his guest bed in the villa. The market has none. The game's own ring in
the sewers is at (90, 46), north of the Warren Chief, put there once the ratmen's toll is met. After the war a party still
gets to it: with Mikquetzl's temple lost, the way out opens the Skull Temple's gate and the guard room's north gate, and the
wheel by (45, 42) the third; with it saved, the wheel in the guard room opens both its gates, and the guard at the south
one opens it when asked. The old pens' ring goes at the escape (GPL 137).

Tectuktitlay's three rooms past the bars can't be entered, so Check area finds no path to their chests. Every other chest, and
both coffins, in the villa and the pyramid has its own `loot`: a copy left as it is would hold the game's own armour and
arrows again. The two weapon racks keep theirs.

To try them on a save from before the last battle, start the game and set the war as won once the save has loaded:
`playtest/gameflags.py 138=1`. The way in then works, and so does `playtest/startat.py 46` (or 47, 48). Don't save after it.

## Small finds

What the city's furniture and bones hold, beside what the story puts there ([how much](../../DEVELOPMENT-AREAS.md#small-finds)).

| Map | Piece (column, row): what is in it |
| --- | --- |
| Market of Draj | chest (64, 18): cloak, 5 ceramic; chest (112, 19): 25 ceramic; chest (32, 28): belt; chest (119, 44): ring, cloak; chest (18, 50): empty; chest (29, 53): knife, 20 ceramic; chest (23, 73): boots; chest (48, 73): empty; chest (57, 74): grapes, 10 ceramic; chest (77, 87): torch; cabinet (55, 18): 10 ceramic; cabinet (119, 19): gem; cabinet (42, 43): 5 ceramic; cabinet (120, 56): 10 ceramic; cabinet (34, 79): knife; cabinet (40, 79): shovel; cabinet (16, 88): pick; crate (61, 52): 5 ceramic |
| House Tsalaxa | crate (17, 66): 5 ceramic; crate (14, 37): 10 ceramic; wardrobe (121, 6): cloak; wardrobe (30, 7): boots, belt; wardrobe (103, 8): cloak, 10 ceramic; crate (39, 92): arrows; skeleton (104, 53): knife; skeleton (57, 89): 5 ceramic; locker (101, 51): club, 5 ceramic; locker (90, 92): 10 ceramic |
| The Pyramid | crate (37, 79): 5 ceramic; crate (29, 85): torch; wardrobe (26, 31): cloak; wardrobe (13, 31): boots; wardrobe (48, 23): belt, 10 ceramic; skeleton (81, 64): helm, 10 ceramic; skeleton (108, 63): 5 ceramic; skeleton (7, 76): knife; locker (119, 92): club, 10 ceramic; crate (123, 89): arrows |
