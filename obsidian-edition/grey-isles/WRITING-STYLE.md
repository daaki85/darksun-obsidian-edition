# Writing like the games: a style guide for the Grey Isles and all new game text

Every line the Grey Isles add (talk, replies, narration, messages, signs, item text) should read
as if SSI's writers wrote it in 1993. The same goes for every other line the Dark Sun projects
put in either game: the mod's talk, the sage's stories, item notes, festival and shop words, and
anything Dark Sun Recompiled shows in the games' own boxes (the owner's rule, 2026-12-20). This guide
comes from two reads of all the text in both games (2026-12-20 and 2026-12-23): every one of
Shattered Lands' 250 scripts and Wake of the Ravager's 350, decoded with `dsloader/gpl.py` (each
spoken paragraph with the face it is shown under, each narration box, each reply menu), the spell
texts (RESOURCE.GFF's SPIN chunks), the item and object names, the program's own messages and the
words in the opening and ending pictures. That is about 116,000 words of Shattered Lands and
195,000 of Wake of the Ravager. The figures are the second read's: it counted the wordings a line
picks from one by one, where the first had run some of them together.

Quotes are word for word, spelling slips and all, with their script: "SL 141" is Shattered
Lands' GPL 141, "WotR 7" is Wake of the Ravager's GPL 7. A name the game fills in is shown as
`<name>`.

Lore (creatures, places, what a tribe eats) still comes from the Dark Sun books, cited book and
page, as for all new content. This guide is about how the words sound.

## The voice in one paragraph

Plain, quick, pulpy adventure prose. Short sentences, mostly 5 to 12 words. Everyday modern
English, contractions for ordinary people, almost no archaic words. Exclamation marks are common, in
talk and in narration. People say what they want, what they know and what they think of you, in that
order, and they say it straight away. The world is harsh and the people in it are blunt, greedy,
frightened or proud, rarely subtle. The writing is concrete: names, directions, prices in ceramic
pieces, what the thing does. It is never purple, never ironic about itself and never explains the
game.

## Sentences and flow

- **Short.** A spoken sentence averages 8 words (median 7; 9 in 10 are 15 words or fewer). A reply
  averages 5. Narration is the same length as speech.
- **One to three sentences a box.** A third of all spoken paragraphs are a single sentence, more
  than a third are two, and about one in ten has four or more. Half are under 78 characters, three
  quarters under 130 and 9 in 10 under 180, about one full box. Longer speeches come in a few places
  only (a story, a confession, the villain's diary).
- **Lead with the point.** An answer starts with the answer: "They are north, poking out of the
  Silt Sea." (SL 78). "A trading village on an island in the silt sea." (SL 78; a fragment is
  fine as a reply).
- **Then one detail, then attitude.** "Some escapees have found a secret way out. We'll find it and
  plug it up soon enough. The gates seal during any alarm. An army couldn't budge them." (SL 141)
- **Sentence fragments for punch:** "Very cheap! Good offer!" (SL 88), "Draxans.... The
  Sultan...." (WotR 65), "Morale, per se, doesn't matter." (WotR 242).
- **Clauses joined with "and", "but", "so", or a spaced dash**, rarely with a semicolon (under one
  in 3,000 words) and almost never with a colon.
- **Narration is present tense, second person** ("you", the party): "You feel a strange force
  tugging at you -- drawing you towards the mirror." (SL 6). "The panel glows white, and a large
  orecar rumbles out of the tunnel, coming to rest in front of you." (WotR 79). A single member is
  named at the start: "`<name>` searches for awhile, finally discovering a piece of wood suitable
  for use as a club." (SL 8).
- **No filler.** Every sentence carries a fact, an order or the speaker's feeling. Cut lines that
  restate what the game already shows ("It strikes truer than any common dagger" on a +1 dagger),
  stock tails ("Few shields on Athas are its equal", "Do with that what you will", "Who would have
  believed it?") and quips added only to round off a box. End a story on its last fact: "Every
  boss of the Draj low warrens has beaten his way up with it. Churrr was the last."
- **Speakers' gestures are narration boxes of their own**, one short sentence: "Kurzak glances
  quickly at Mirlon." (SL 141). "Disappointment mars her face as she realizes your purse is as
  empty as hers." (SL 33). Someone who can't talk answers the same way: "He opens his mouth and
  points. You see that he has no tongue." (SL 216).

## Words

**Use the world's words, in modern English.** The most common setting words in talk: slave(s)
(280 times in SL), village, templar(s), Draj, desert, sand, water, master, mind, magic, Athas,
tribe, caravan, ceramic, Veiled Alliance, sorcerer-king, silt, wastes. Wake of the Ravager adds
Tyr, Lord Warrior, dragon, yuan-ti, Urik, elemental, mines.

| Say | Not |
| --- | --- |
| ceramic pieces, ceramic ("Twenty ceramic it is!", SL 141; "five ceramics", SL 146), chips (slang: "Fee is 50 chips.", SL 179) | gold, silver, coins (as money) |
| kank, erdlu, inix, mekillot (beasts of burden, insults) | horse, ox, cow (none in either game) |
| templar, sorcerer-king, Veiled Alliance, defiler, preserver | priest-king, wizard-king, mage guild |
| traveller (always two l's) | traveler |
| armor, honor, color, favor, realize, center (American) | armour, honour, colour, realise, centre |
| Grey Isles, Grey Scale (names) and gray (the colour, WotR) | (keep "Grey" for the names) |
| day, years, seasons (WotR's tales: "Forty seasons Shangray searched.", WotR 60) | hours by the clock, miles |
| 5,000 ceramic pieces; two hundred ceramic pieces | 5000 (the game writes both; use the comma) |

**Contractions.** One word in 33 is a contraction in Shattered Lands' talk, one in 27 in Wake of
the Ravager's, one in 21 in replies: "I'm", "you're", "don't", "it's", "I'll", "let's", "'til".
Where one would fit, people use it 6 times in 10 in Shattered Lands and 7 in 10 in the sequel. How
often tells the speakers apart:

| How often | Who |
| --- | --- |
| 8 times in 10 or more | the pens (Kurzak, Merzol, Mirlon, the Trustee, the guards), miners, Old One-Eye |
| 6 or 7 in 10 | most villagers, Drajian soldiers, the Verini, Tyr's merchants |
| about half | Drajian templars, the bandits' Wyvern Master, magera, Teaquetzl's visionary |
| 2 to 4 in 10 | druids, ghosts, the trading ssurrans, the spiders and the Mindhome folk, the storyteller Kel |
| almost never | Laussa (ssurran), the genie and other spirits, the zealot Mikquetzl, the jann Sultan, mind flayers |

Speech without them marks someone formal, alien or grand: Laussa says "I am Laussa, once of the Grey
Isles tribe." (SL 78); the jann Sultaness says "It is a pleasure to make the acquaintance of such
brave souls." (WotR 65).

**Modern colloquial words are allowed, sparingly, for common folk:** okay (50 times in SL),
yeah, hey, "kids", "buddies". Archaic words are not: no thee, thou, ye, nay, verily, mayhap (fewer
than 5 in both games together). "Shall" and "must" are common, "perhaps" more so in the sequel.

**Oaths and insults are Athasian, compounded with hyphens:** kank-breath, son-of-a-kank,
son-of-a-beggar, son-of-a-rampager, slaad-bait, beetle-bait (SL); slig-spawn, kank-spawn,
boot-licker, brain-eater, maggot-face (WotR). Single words: scum (the favourite), fool, slime,
worms, vermin, maggots, cur, plebe, riffraff, "like erdlu". Oaths: "By the lost gods of Athas"
(SL 1). There are no gods on Athas, and people speak of them as gone: "the greatest heroes this
land has seen since the gods left Athas" (SL 36). Never "by the gods" as a believer's prayer, no
heaven or hell, and no real swearing (one "damn" in SL).

**Comparisons and sayings come from the desert, its beasts and the speaker's trade**, one at most in
a speech: "as welcome as rain" (SL 22), "Rumors cling to his name like flies on the dead." (SL 22),
"Sand for brains!" (SL 179), "Keep your mouth shut and your tongue won't parch as fast!" (SL 151),
"about as believable as a flying kank" (WotR 174), a miner's "Fool's gold, you don't get out much, do
you?" (WotR 275).

**Words the games avoid entirely:** game terms in people's mouths (hit points, level, quest log,
party, click, save), modern technology and measures, and real-world places, faiths and peoples.
"Exp" and "experience" appear only in the narrator's award line (below).

## Grammar, punctuation and typing

- **The dash is two hyphens with a space each side:** "It was taken many years ago by one bent on
  my destruction. He could not destroy it, so he hid it -- not in the temple, I fear." (SL 1). About
  900 in Wake of the Ravager, 500 in Shattered Lands. It also cuts a speaker off: "What the -- it's
  an escape!" (SL 141). Only a word cut off in the middle takes it without a space: "How dare you up
  your price! I coul--" (SL 46), "What did you do, read his mi-- Never mind. You probably did." (WotR 76).
- **Ellipses**, in about one line of talk in 20: three dots mid-line for hesitation, four at the end
  of a trailing sentence: "Well... everything's hidden." (SL 1), "Not so fast. How did you get past my
  guards? Hmm...." (SL 91), "My followers were... uh... swayed by the smooth cunning of an evil fellow
  priest." (SL 1). Never in front of a sentence ("Water? ...Thank you."): that written pause comes
  once in the two games together.
- **Exclamations:** 33 a thousand words in Shattered Lands' talk, 23 in the sequel's (most lines
  that end in "!" are threats, alarms or thanks). "?!" for outrage (about 60 in each game): "You
  bring that miserable druid within my sight?! Guards! Kill these fools!" (SL 91). Never "!!".
- **Stammers with a hyphen**, one to a line and only from someone frightened or caught out: "I-I'll
  give you 10,000 ceramic pieces for them!" (SL 46), "H-how can you say that?!" (SL 19).
- **Stress in capitals, one word, seldom:** "This message you carry IS concerning Dagolar's request,
  is it not?" (SL 91), "Why don't you get out of MY way, plebe?!" (WotR 14), "They get in your
  BRAIN." (WotR 308). The game font has no italics. In Shattered Lands it is one line of talk in 175,
  in 20 of its 250 scripts, and 16 of those 20 have a single one. It marks irony or a point pressed
  home, hardly ever shock ([Bad news and surprise](#bad-news-and-surprise)). So: one in a scene at
  most, and most scenes have none. The few with four or more belong to a mad clerk (SL 52), a guard
  played for laughs (SL 95), a man who can't sleep (WotR 307), a pompous templar dropping hints
  (WotR 297) and two terrified ones (WotR 320).
- **Dialect in the spelling is for a few people.** Old One-Eye drops his g's ("You're not thinkin' of
  escape, are you?", SL 93), and so do some miners; five scripts of Shattered Lands' 250 do it at
  all. A dropped g, "'em" and "ya" are enough. Never respell a whole sentence.
- **Single quotes only**, for a term someone sneers at or a quoted word: "his 'experiments' on
  slaves" (SL 91), "make you 'not prey'" (SL 78), "back to the 'pens" (SL 141). Double quotes never
  appear in either game's talk. Told stories quote their characters in single quotes too:
  "'Little master, though I am not the eldest, I have followed in your wagontracks.'" (WotR 60).
- **Screams are long capitals:** "AAAAARRRRRGGGGHHHH". Laughter is "Ha ha ha!" or "Heh heh."
- **Plain ASCII.** No curly quotes, real dashes or accented letters: the font has none, and the
  area editor accepts only printable keyboard characters (`areastory.words`).
- **Do not copy the originals' slips** (tommorrow, recieve, castl, "mis take", "Drissa" beside
  "Dirssa"): the Grey Isles text is spelled right. Laussa's rival is **Dirssa** (three times
  against once).

## The boxes and their limits

Measured in Shattered Lands at 320 x 240:

- **The talk box** sits at the top of the screen beside the portrait: **four lines of about 45
  characters**, so one box holds about **170 characters**. The game wraps the words itself. Keep a
  paragraph to one box when you can (9 in 10 of the stock ones fit). The area editor takes up to
  240 characters a line.
- **The reply menu** is a box at the bottom headed "WHAT DO YOU SAY?". The stock menus show 2 to
  9 replies, usually 3 to 6 (the script can hold up to 24, shown or hidden by tests). Each reply is
  **at most 48 characters** in the stock games, typically 28 to 30, one line each.
- **Replies are indented two spaces; the way out and the player's name are not.** In the stock
  menus nearly every question or statement starts with two spaces, while the lines written flush
  left are mostly the player's `<name>` and the ways out ("Goodbye.", "Never mind.", "I'm leaving.
  Goodbye.", "I'll return later."), so a farewell stands out at the edge, as in the Act 1
  screenshots. The area editor supplies a way out when all answers are conditional.
- **A message box** (narration that waits for a click) holds the same width; keep it to one or two
  sentences, like "The plate sinks to the floor, and the flames vanish!" (SL 47).
- **Spell descriptions** (the Loader's own, `spelltexts.py`): the name in capitals, a colon, two
  spaces, then a terse line, damage as a range ("BURNING HANDS: Inflicts 1 to 3 hit points of fire
  damage plus 2 per level of caster."); 7 lines of 128 pixels, checked by
  `tests/test_spelltexts_fit.py`.
- **Item blurbs** (the wide parchment): under 128 bytes, ASCII, and in lore voice: what the thing
  is on Athas, never who wants it or how a quest uses it (Daaki's rule, 2026-12-19). The games' own
  model is the sage's stories: an owner, a deed and an odd turn. "Dagolar's Dagger! He used it to
  slay the wizard who created it for him." (SL 213).
- **Item names** are one to three words, often the owner's or one strange word: Dagolar's Wand, El's
  Drinker, Storm Ring, Soulcrusher, Swiftbite.
- **The program's messages** are capitals, two to five words, without a full stop: "NO PATH FROM
  HERE", "THE DOOR IS LOCKED", "YOU NEED TO REST", "DROP THIS CHARACTER?".

## Tone by speaker

Contractions are only part of it. What sets the ranks apart is what they talk about:

| Who | Their talk is of | In their words |
| --- | --- | --- |
| guards | orders, the next fight, boredom, water, a bribe | "Water ain't free, you know. Fee is 50 chips. Are you going to pay?" (SL 179) |
| templars | procedure, permission, lost papers, fees; they hint and use mild words for ugly things | "You LOST a message from the city?! You know the price messengers pay for losing a city document! Death!" (SL 91); "A forced arrest? A disappearance? An assassination? What?" (WotR 297) |
| slaves | food, who can be trusted, who is listening | "Leave me. The guards would beat me if they caught me talking to you." (SL 60) |
| merchants | the price of everything, talk included | "I'll give you some advice, and it won't cost you a chip." (WotR 129) |
| rulers | terms, favors, their realm; they give leave to speak and take it away | "You question my word? I am a spider of honor." (SL 203); "If you help me, I will reward you as you deserve." (SL 203) |
| craftsmen, miners | the job in hand and what gets in its way | "I'm making a brace for the wellhead before it breaks and some fool falls in and dirties my water." (SL 189) |
| children | what their parents think, half understood | "My dad says the rebels are a good thing." (WotR 227); "Grownups are ALWAYS serious." (WotR 227) |

**The narrator.** Neutral, brisk, a little dramatic, sometimes wry. Describes what you see and
what happens, then stops. Uses "!" for surprises and dangers. Never addresses the player as a
player.
> "The heat from the flames drives you away from the archway. Apparently, the only way past the
> flames is to try to jump through them." (SL 47)
> "The crowd yawns. A few are still awake to applaud." (SL 2)
> "The entire party collapses into unconsciousness as they are overwhelmed by the gas. Soon,
> unconsciousness gives way to death." (WotR 79)

The narrator also asks the yes-or-no question before a choice, as a short question: "Give him
the money?" (SL 141), and answers your mistakes: "Hey! You don't have that much!" (SL 141).
Finds are told plainly, with one turn of luck: "`<name>` finds a box of worthless trinkets.
However, at the bottom of the box is a gem of some value!" (SL 8). Rewards: "Congratulations! The
party gains 1000 Exp!" (SL 47) or "Each party member receives 250,000 experience points!".

**Guards and slavers.** Barked orders, threats, bribes taken happily. Short, rude, practical.
> "Halt! Identify yourselves!" (SL 22)
> "Then get moving, worms! I've got better things to do than listen to your bantering." (SL 141)
> "I'm not your water boy! However, I could sell you an empty flask if you've got 40 ceramic
> pieces." (SL 141)
> "Twenty ceramic it is! You drive a hard bargain." (SL 141)

Eight people of the slave pens show how far apart one place can be:

| Who | Manner | Line |
| --- | --- | --- |
| Kurzak (SL 141) | jovial, threatening, open to a bribe | "I'm compensated by my love of my work." |
| Legcrusher (SL 136) | a few plain words | "I'm just the monster trainer." |
| Merzol (SL 142) | bluster, with slips | "Me? A son-of-a-beggar? I should have been so lucky!" |
| Mirlon (SL 143) | cringing good manners | "Please forgive my appearance, I've been in here awhile." |
| Scar (SL 144) | cool and short | "Take your time. You've got until one of us dies in the arena." |
| Dinos (SL 139) | mild, a little genteel | "Let's just say you look a little wet behind the ears." |
| The Trustee (SL 146) | rambling, says things twice | "No, no other name." |
| Pehtucl (SL 145) | smooth offers | "I admire your resourcefulness and skill." |

**Templars.** Arrogant, bureaucratic, contemptuous of slaves, quick to call the guards. They talk
about orders, funds, the city and the sorcerer-king. Cowards once beaten.
> "Accursed slaves! Do they not see that their niche in life is set in stone?!" (SL 91)
> "I am doing as ordered. Leave me." (SL 91)
> "The city has too much internal dissent to tolerate any more raids from the outside." (SL 91)
> "Have you come here to die like erdlu, or are you just a fool?" ... "I'll do whatever you say,
> just don't kill me!" (WotR 7)

**Merchants.** Smooth, flattering, self-praising, always naming a price; cheap ones haggle in
fragments. Rivals are sneered at.
> "My prices are fair, `<name>`! If you want to be miserly with your money, you can buy cheap goods
> in Shadow Square which will promptly fall apart as soon as you use them." (WotR 157)
> "One could hardly call them merchants, and certainly they're not worth knowing." (WotR 157)
> "I regret this even as I speak, but I could accept a mere 18,000 ceramic pieces for it. Very
> cheap! Good offer!" (SL 88, a ssurran slave trader)

**Slaves, gladiators and the poor.** Rough, eager, hopeful, quick to joke and to boast; slang
and contractions; plans are simple.
> "I don't know -- we could just kill all the guards and take over! Ha ha!" (SL 142)
> "Mirlon's ambitious, but he's a little fungus. Acts all sweet and friendly 'til he can make some
> money off you. He'd sell his brother for five ceramics." (SL 146)
> "Thank you! I had resigned myself to being a slave forever." (SL 63)

**Villagers and freed folk.** Plain and grateful, tell where they're from and what they saw, admit
what they don't know.
> "To the south, but I don't know how far. I was unconscious for most of the trip here." (SL 63)

**Ssurrans (the Grey Isles' own tribe).** Laussa is the model: no contractions, short declarative
sentences, the vocabulary of the hunt (prey, kill, hunting ground, totem, hatchlings, honor), the
outsiders called "unscaled", contempt for the "grasping ways" of merchants, dreams and totems as
guides. Bartering ssurrans (SL 88) speak broken trader-talk instead.
> "What do you wish of me, unscaled one?" (SL 78)
> "I have seen ssurrans betray their souls. It becomes a minor thing to talk to prey." (SL 78)
> "It stinks of magic. A dream from our totem told me it would aid your quest." (SL 78)
> "May you always find prey." (SL 78)

**Halflings.** Proud of not being like the big folk, sharp-tongued, clannish; they call others
by what they are ("two-legs" in the sequel's tales).
> "We seem to be the only race who does not measure its happiness by the weight of our purses."
> (SL 31)
> "They went underground! What kind of idiot would send his people underground to hide? We're
> halflings -- not Tari!" (WotR 51)
> "You've asked the right halfling. Working at an inn, I hear everything!" (WotR 53)

**Elves.** The games give elves few lines (seven uses of "elf" in each game); in the world they
are traders, raiders and outsiders the cities distrust: "You see a templar arguing with an elf."
(SL 46), "There were many good women in his village: hard workers, who knew better than to trade
with an elf." (WotR 60). Write them quick, proud and sly, as the Dark Sun books do, and cite the book.

**Druids and sages.** Calm, kind, informative, a little formal; they give directions and lore in
full sentences and thank you warmly.
> "You have done well! Destroying Tara is a deed of remarkable achievement. Long has Tara's evil
> defiled this area, and now we are rid of it. My gratitude is boundless!" (SL 12)
> "The Grey Scale was enchanted by the Druid of the Grey Isles. He hoped to give it to his newborn
> son, but the child was stolen away by its mother." (SL 212)

**Nobles, chiefs and the alien.** Formal, uncontracted, warm or grand. No city noble has a long
talk in either game, so the models for one are the spiders' queen, who forgives, orders and
dismisses in one speech ("You are not to speak until spoken to!", "You are dismissed.", SL 203), and
the ghosts of Korbnor's palace (SL 101, 168). Kings and zealots carry a title everywhere
("the Mighty and Omnipotent King Tectuktitlay"), and Kovar never names his dead king twice with the
same praise ("the untarnished King Kalak", "the peerless King Kalak", WotR 12). Thri-kreen and other
odd folk are often gently funny: "I'm sorry. Sometimes I forget how big I am." (SL 202, the
spider prince), "I hope you're not too sinewy. I hate chewy meat." (WotR 122).

**Villains.** Boastful, theatrical, threats with colour, then the lie revealed. The best ones are
polite: "We are a sensitive, artistic people who are going through a particularly bad time right
now." (WotR 248, a yuan-ti who eats villagers), "You may slink away now, properly dismayed."
(WotR 317). The ones who only rant are the games' weakest ("Resistance is futile.", WotR 235).
> "Thank you! Free from this prison at last! Now I will kill you and anyone else in my way!" (SL 1)
> "Let me out of these chains or I'll feed your entrails to the bats!" (SL 1)

**The Announcer and crowds.** Big public speech: "Citizens of Draj!" ... "Behold the gift of your
king Tectuktitlay, vicious defender of Draj -- the gift of battle and death!" (SL 2).

## One person, one voice

- **One thing on their mind.** Nearly every named person has a single preoccupation, and whatever the
  party asks comes back to it. Krikor has charts to draw and no time ("You don't need a guide, you
  need a babysitter!", SL 44). Mehtar expects the worst ("If it hadn't been the bandits, it would have
  been a plague, or fire, or leprosy.", SL 37). Winchester digs ("I dig tunnels. What good does mining
  do you?", WotR 82). Decide that one thing before you write a person's first line.
- **Ask several people the same thing and no two answers match.** Nine mine crews are asked about the
  same rumors. One boasts ("When we see 'em, we step on 'em quick.", WotR 277), one sneers ("I believe
  in them BECAUSE they are figments of my imagination.", WotR 276), one won't stop working ("My
  friends don't talk, they dig.", WotR 267). Villagers disagree too: hope, scorn and fear on the same
  question.
- **A witness tells where they were, what they heard and what they make of it:** "Outside. Quake sure
  stirred up the drakes." (WotR 209), "I was with Kell when we felt the tremor." (WotR 221).
- **Two sides, two vocabularies.** A rebel on the order that runs the temple: "Nortemus, the 'keeper,'
  and Galinix, his lackey." (WotR 192). A believer: "The order is the only thing that keeps this temple
  running. We are all in its debt." (WotR 208).
- **People argue from their own lives:** a fighter on sharing magic with everyone: "It'd be like the
  gladiator taking off his armor and saying, 'Okay, now I'm ready to fight that rampager.'" (WotR 175).
- **The swap test.** Cover the names. If two people of one place could trade lines, rewrite one of
  them. In the Isles and Draj it was the guards who failed this most. Two people never have the same
  line word for word: give each their own, or let one speak.
- **A habit of speech is a pinch of salt.** One pet word or form of address a person, not in every
  line: "friend" and "young one" wear out in the sequel, where a few people end every speech on them.

## Greetings and goodbyes

- **A greeting says how things stand**, and changes when they do:
  - the first time, a name, a trade and an offer: "Welcome! I am Jark, owner of this fine wagon. May
    I interest you in some weapons?" (SL 23);
  - on a return: "You have returned. What may I do for you?" (SL 7), "Oh... it's you again!" (WotR 31);
  - while a task is open: "Have you found my daughter yet?" ... "No, I see from your faces that you
    haven't." (SL 125);
  - by what the party did: Kurzak has "You got here fast! Good to see gladiators so ready to fight!",
    "Good thing you got here. I thought I was going to have to send out Legcrusher." and "I had to
    send Legcrusher after you. It's good that you found me before I found you." (SL 141).
- **A line must be true every time it can be said** (check 18): after the task is done, after the
  person it names is dead, on a second visit, for a party that left the first talk early or came by
  another road. A war, a death or a rescue gives everyone near it a new greeting.
- **A greeting stands alone.** Nothing was said before it, so "he", "she", "it" or "they" has nobody
  to stand for: name the person or thing in the same breath, as in "She is dead! Tara is dead at last!"
  (SL 16).
- **Whoever hands something over names it:** "Here is the wine I promised." (SL 29), "Here is a key to
  the mines, as well as a free canary, useful in detecting deadly gas before it overcomes you!"
  (WotR 144). Not "this is yours".
- **A goodbye carries what the person believes in:** "Go with glory." (a guard, WotR 216), "May you
  walk on shaded paths." (a priest, WotR 212), "May the winds of revolution sweep the world!" (a
  rebel sculptor, WotR 224), "May you always find prey." (Laussa, SL 78).
- **People stop talking for a reason:** "Now, if you'll excuse me, I'm quite busy." (SL 189). Someone
  met on the way is going somewhere: "I am going to get something to eat. The order is not sustained
  on faith alone." (WotR 212).

## Bad news and surprise

About a hundred of the party's replies bring bad news or a threat: someone is dead, a village is
gone. A handful of the answers shout a word in capitals. The others show who the speaker is:

- doubt: "Dead? I can hardly believe it! Dagolar was one of the most powerful mages in the city! How
  did he die?" (SL 91)
- refusal: "No! You must have seen a different group! They can't be dead!" (SL 63)
- blame: "Killed?! How could you? This was my home... my family..." (SL 118)
- their own worry first: "W-what? But if you killed Wyrmias, then what happened to Gedron?" (SL 76)
- relief: "The news is as welcome as rain!" (SL 22)
- the next job: "It was bound to happen sooner or later. I'll have to record his death now." (WotR 76)

**Strong feeling rests on a small, solid thing.** Romila of the Veiled Alliance on the woman whose
pocket she picked: "instead of turning me over to the templars, she fed me and gave me a new pair of
boots." (WotR 180). The same woman on a prisoner she killed: "Seems I was a little careless with
her." (WotR 178).

## Rumors, lies and hints

- **A rumor has a source, a claim and the teller's opinion:** "A trader was in the square the other
  day who said he was out near the Sea of Silt and heard strange, plaintive music coming from the
  clouds. Sounds like a sun-stroke victim to me." (WotR 174). Its openings are "Last I heard", "Word
  is", "By all accounts", "Some say", "They say".
- **A liar never says it.** They explain too much, change the story or have to leave: "Well, the lock
  was not that sturdy anyway.... I must be going now." (WotR 205). Or they slip, and the party can
  catch it: "I'm not interested in personal mementos, golden or otherwise." is answered "I didn't say
  the amulet was made of gold." (WotR 219).
- **A hint is one the player can act on.** After Kurzak's "I'm compensated by my love of my work." a
  reply opens: "Such dedication deserves a reward." (SL 141).

## Talk that sounds like talk

Daaki's rule (2026-12-21): a line must sound like a person saying it out loud, not like tidy prose
on a page. Read every line aloud before it goes in. Signs of written, not spoken, words:

- **The reply that sounds like a riddle or a label.** People say what happened and ask for help:
  not "Is there a cure for a bite that burns?" but "Someone's been bitten. Can you help?"
- **The answer that repeats the question back**, then lectures: not "Hmph. A bite that burns at
  night? My kin's healers knew that one. What they knew went to the isle with them." but "Do I
  look like a healer? My people had healers once. They went over to the isle, long ago."
  One word back is different, and the originals do it about once in 50 answers: for surprise, outrage
  or evasion ("Amulets? Uh, of course I know about them.", SL 1; "Killed?! How could you?", SL 118;
  "Money? Whatever for?", WotR 230). Use it for one of those three, once in a talk.
- **The party's deed thrown back with a rule:** not "You waited! Nobody waits." (Daaki, 2026-12-23) but
  "There you are! Most people just walk in, and we have to throw rocks at them." The short form
  leaves the player asking what they did and why it matters.
- **The line only its writer understands.** The player has read none of the notes and may have skipped
  the last talk. What will they think it means? If the answer needs a note, say the thing itself.
- **Neat, balanced phrasing** ("What they knew went...", "whatever that is" to round off a box).
  Talk is looser: "The traders talk about some magic scale he made. The Grey Scale, they call it."
- **Bookish words in common mouths**: "kin" (say "people", "family"), "keep her back" (say "keep
  her away from me"), "aye" (say "yes" or answer the question: "I did.").
- **What the speaker knows and would tell a stranger** (item 13 below): nobody names what they
  couldn't have seen, passes on words nobody said to them, or states as fact what they only heard.
- **Only what was asked** (item 13 too): not "House Tsalaxa, out on the silt. They buy gladiators
  too, from the ssurrans near Gedron." to "Who buys your salt?", but "House Tsalaxa, out on the
  silt. They pay in good ceramic.", with the reply "What else do they buy?" for the rest.

## How replies are written

- **The player speaks in short, natural lines in the first person**, mostly questions: two in five
  replies end "?", two "." and one in ten "!". They begin "What", "I", "Why", "How", "Where",
  "Who", "Tell me about", "Can", "Do". 
- **One reply, one topic, named in its words:** "Where are the Grey Isles?", "What happened to
  your tribe?", "Can you show me the tunnel?" (SL 78). A reply picks up the word the speaker just
  used: "Grasping ways? I don't understand." (SL 78), "Murdered? What happened?" (SL 78).
- **Offer the range of attitudes**, polite to rude, and let rudeness cost something: "Yeah, I'm
  out of this filthy hole!" / "No, just partners." / "I don't know, can I trust him?" / "Mind your
  own business, kank-breath." (SL 141). Threats are blunt: "Help me escape, or I'll kill you!"
  (SL 141). Bribes are open: "Would a little money patch things up?" (SL 141).
- **The first-meeting reply is often `<name>`**: the player gives their name (about 160 menus).
- **The way out is plain:** "Goodbye.", "I must be going. Goodbye.", "Never mind.", "I'll return
  later.", and in the sequel "Let's change the subject." to go back a menu.
- **The speaker's answer repeats nothing of the question** beyond the one word above, and seldom
  opens with "Well" (one line of talk in 60) or "Oh" and "Ah" (one in 60).
- **An answer fits every reply that leads to it.** About 130 answers in Shattered Lands and 180 in the
  sequel serve two or more replies of one menu, and they work because the speaker answers from their
  own concerns: "Delicious!", "The wine is fair, but no better." and "It tastes like sewer water!" all
  get "Hmmm. Thank you for sampling it." (SL 29). Read the answer after each of its replies in turn.
- **The party says only what it has learned.** A name, a number or a fact in a reply was told to them
  on every road that leads to that menu.
- **A cheeky reply gets its due.** "Hey Ladle, I bet you can really spoon it out!" is answered "Did I
  mention WHY people don't make fun of my name around here?" (WotR 329).
- **A long story is broken by a listener:** "Please continue." (SL 103), or the impatient "What's the
  moral? I'm lost." (SL 161).
- **A ssurran or a noble is answered in kind:** the replies to Laussa are formal ("I accept this
  item with honor.", "Friendship is enough of a return.").

## Narration that gives information

The games are not shy about telling the player what to do, but they do it through a person or
the world, never as a game tip: Laussa says where the tunnel was; the druid says "You must fight
Tara in the east tower where she resides." (SL 12). A sign or a body tells its story in one or
two sentences. Keep it so: a speaker who would know says it, in their own voice.

**What someone wrote has its own voice.** A proclamation is one decree, one threat and one flourish:
"By order of the Mighty and Omnipotent King Tectuktitlay, all slaves fit to carry a sword shall fight
in the arena. Death shall be the gladiators' payment for weakness. Let the games begin!" (Shattered
Lands' opening, under Pehtucl's seal). A diary starts each entry on what hurts or thrills: "Entombed
alive!", "I have learned so much!" (SL 199).

**The narrator's jokes are about what happens**, dry and in passing: "He's anticipating lunch." (of a
vulture, SL 5). Never a wink at the player, as the sequel's "Traps are not your friends." (WotR 325).

**Never write "X says so"**, "as the Announcer says", "the sign says so" or any phrasing like it
(Daaki dislikes it strongly, 2026-12-16). Say the thing itself: not "The way is shut, the
warden says so." but "The warden barred the way at dusk." Never mention acts, chapters, saves or
later releases in the game's text.

## The two games compared

| | Shattered Lands | Wake of the Ravager |
| --- | --- | --- |
| Words in scripts | 116,000 | 195,000 |
| Narration share | small (1 box in 8) | large (more than 1 in 4), with stories, diaries and fables told in the narration box, and much of the mines' and the templar office's talk shown in it too |
| Exclamation marks | 33 a thousand words of talk | 23 |
| Contractions | 1 word in 33 | 1 in 27 |
| Mood | pulp escape story: slaves, arena, templars, villages arming | city mystery and investigation: murders, mines, the Lord Warrior, more humour and asides |
| Typical topics | Draj, slaves, villages, the Alliance | Tyr, the dragon, yuan-ti, the Veiled Alliance, mines |
| Reply menus | 3 to 6 replies | 4 to 8, more investigation questions ("Where were you when Sorval was killed?") |
| Shops and rumours | in the talk | fixed lines "Show me your goods." and "Have you heard any rumors lately?" |
| Tales and parables | rare | common, with single-quoted dialogue and "seasons" |
| Stammers | 22 | 75 |
| A word in capitals | 1 line of talk in 175 | 1 in 245 |

The Grey Isles sit in Shattered Lands' world (Laussa's tribe, the Silt Sea beyond the first game's lands
around Draj), so **write in Shattered Lands' voice**: shorter boxes, more "!",
narration kept brief. Borrow the sequel's tale-telling for one or two set pieces (the island's
legend, the merchant house's founding), told by a character in single quotes. Text for a Wake of
the Ravager version of the same content can stay word for word the same.

**Not everything in the originals is a model.** Leave out the sequel's modern phrases ("bad rep.",
"We hit the jackpot!"), its jokes told again by a second person, speeches where every word
stammers, spelling so thick it has to be sounded out, and rants. The spelling slips stay behind too.

## Sample lines for the Grey Isles

These are examples of the voice, not story decisions: the story itself comes from the Grey
Isles thread and the books (Polyhedron 80 for the Isles and their doppelgangers).

**Narration**

> The silt laps at the foot of the cliff like a slow gray tide. Far to the north, the Grey Isles
> break the surface.

> `<name>` pries open the locker and finds a waterskin, still half full!

> A merchant's tally board hangs on the wall, split down the middle. Every mark on it has been
> scratched out but one: a scaled hand.

> The guard's face slides like wet clay, then sets again. For a moment it was the steward's face.

> Wind howls across the isle, and the silt rises in a choking cloud. You can't see your own feet!

> Give the slave your water?

**A ssurran of the Isles tribe**

> Unscaled ones. You walk on our isle as if it were yours. Speak, or be prey.

> Dirssa is chief now. He grew strong in one night. Kivssan's blood is still on the stones.

> The house gives us water and takes our honor. That is the trade of your kind.

**The merchant house's steward**

> Welcome, welcome! Few travellers cross the silt without a skimmer. The House will want to meet
> such resourceful people.

> Everything on this isle has a price, friend. Even the silt. Especially the silt!

**A house guard**

> Halt! This is House land. State your business, or swim back across the silt!

**A slave of the house**

> You'd give me water? Thank you! They count every drop here, and they count us too.

**The Druid of the Grey Isles**

> The isles were green once. I remember reeds, and the sound of water that was not silt. Now I
> guard what little is left.

**A halfling**

> You big folk walk too loud. The silt hears you. So do the floaters.

**A reply menu (talking to an Isles ssurran)**

```
WHAT DO YOU SAY?
  Who are you?
  What happened to Kivssan?
  Why would the house want ssurran peddlers?
  Laussa sent us. She found a new tribe.
  We'll find out who made Dirssa strong.
Goodbye.
```

## Checklist for every line

1. Does a sentence run past 15 words? Split it.
2. Does the paragraph fit one box (about 170 characters, four lines of 45)? If not, can it be
   cut, or split into two speeches with a reply between?
3. Does the answer come first, before the colour?
4. Would this speaker say it this way (contractions for common folk, none for ssurrans, nobles
   and the alien; slang for slaves and guards; prices for merchants; orders for templars), and is it
   about what this speaker cares for (the tables under [Tone by speaker](#tone-by-speaker))?
5. Are the money, beasts, titles and places Athasian (ceramic, kank, templar, sorcerer-king), and
   is spelling American except for "traveller" and the names Grey Isles and Grey Scale?
6. Dashes as ` -- ` (no space only where a word is cut off), ellipses as `...` (four dots at a
   sentence's end, never in front of a sentence), single quotes only, plain ASCII, no "!!", no
   italics? A word in capitals at most once in a scene, for stress and not for shock?
7. Is every reply one topic, under 48 characters (aim for 30), two spaces in front, the way out
   last and flush left?
8. Does narration speak to "you", in the present tense, and stop after the event?
9. No game terms or tips in anyone's mouth, no acts, chapters or "later", and **no "X says so"**?
10. Is any lore in it (creature, place, custom) backed by a Dark Sun book, cited book and page in
    the area's notes?
11. Spelling checked (the originals' slips are not a model)?
12. Does every sentence earn its place? Cut any that only restates the item's plus, praises the
    thing in general words or adds a quip to fill the box.
13. Does the speaker know this, and would they say it to strangers (Daaki's rule, 2026-12-21)?
    Nobody names what they couldn't have seen or learned (a salt hauler knows no halfling lore, a
    house can't know what happened where none of its people were), passes on words nobody said to
    them, or states as fact what they only heard: hearsay comes as hearsay ("Traders say...").
    Point the party to the person who would know instead.
    The same goes for the party: nobody, and no box or Journal note, takes it that the party has met,
    seen or heard of something it could have missed (Daaki, 2026-12-25, of the gardener's "He's my twin!").
    The party brings it up in a reply, or the line has a condition.
    And would they say it yet, or only once asked (Daaki, 2026-12-22)? A secret, a tip or a second
    topic waits behind a question of the party's. The speaker answers what was asked and stops, and
    the reply menu offers the next question.
14. Read it aloud: does it sound like this person talking, not like writing? No question
    echoed back (one word, for surprise, outrage or evasion, is fine), no "You did X! Nobody does X.",
    no neat balanced phrasing, no bookish words ("kin", "aye") in a common mouth
    (see [Talk that sounds like talk](#talk-that-sounds-like-talk)).
15. Is it a game rule in plain clothes (Daaki, 2026-12-22, of "It was made for a thri-kreen, and
    no one else can wear it.")? Who can or can't use a thing, what it fits, how many pieces there
    are, what it doesn't work on, or a list of its bonuses: cut it, the item screen shows that. Say
    who made it, who had it or what happened, with at most one plain power ("A Belt of Might gives
    its wearer great strength.").
16. Read it beside all the others of its kind. An opening, an ending or a phrase ("its wearer",
    "true iron", "no one can") that more than two of them use gets rewritten. In talk the shape
    repeats as well as the words: "Nobody ever...", "You're the ones who...", "I never saw you", the
    same number in every mouth, a word shouted in capitals. In all the talk of both games "nobody
    ever" or "no one ever" comes four times and "nine" three times. Let a shape come once in a place.
17. Is the last sentence worth saying (Daaki, 2026-12-23, of "The leader wore it.")? A story ends on something odd, a
    cost, a joke or what came of it, never on a plain fact left over once a rule was cut ("The students made these.").
    Then look at the whole: three clipped statements in a row are a list, so join them the way the games do ("He hoped
    to give it to his newborn son, but the child was stolen away by its mother.", SL 212).
18. Is it true every time the game can say it? Go through its conditions: the task done, the person
    dead, a second visit, the first talk cut short, another road in. A greeting works with nothing said
    before it, and no "he", "she", "it" or "they" stands for someone the box hasn't named.
19. Does the answer fit every reply that leads to it, and does each reply say only what the party has
    been told on every road there? Is a thing that changes hands named, and how much of it?
20. What will the player think it means? Answer as someone who has read no notes and may have
    skipped the last talk. A line that needs explaining gets rewritten.
21. Could anyone else in the place say it? Swap it with a neighbour's line: if both still work, give
    one of them their own worry, trade or opinion.
22. Does it use a word the games, their manuals or our manual don't use for that thing (Daaki, 2026-12-30, of
    the gythka's "If it wounds": "you're introducing terminology never shown anywhere else")? This goes for
    messages, item boxes, menus and the manual too. Use the word the player has already seen, the same one
    every time: an attack hits or misses, it does damage, the target saves or loses its next turn, a character
    has a weapon spec. Not "swing", "wound" or "training". Search the games' text for a word you aren't sure of.

## Reviewing a whole scene

A list of loose lines hides the faults of checks 16 and 18 to 21, which were most of what the reviews
of the Isles and Draj found. So:

- Read whole scenes in the order they are played, each line with its conditions and each reply with
  the line it leads to. Walk every branch once: the polite way, the rude way, the early goodbye, the
  second visit.
- Let someone read who didn't write it, who opens this guide themselves and isn't told what an earlier
  review passed. Two or three readers find different things.
- Take each scene through all 21 checks, name the check each finding fails, and say in the pull request
  which checks ran.
- Weigh the findings before changing anything: some are taste. A new wording goes through the same
  checks.
