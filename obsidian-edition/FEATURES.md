# Features and changes

This is the list of what the mod adds or changes. Most entries link to the page that tells more. **Everything on it is in both games,
unless the entry names one.** Many of the changes can be turned off, in [the Loader's options](LOADER.md#the-options-tab-at-a-glance).
[Every feature in the sequel](RAVAGER.md#every-feature-in-the-sequel) tells what works differently in Wake of the Ravager (Wake).

**Story spoilers** start at [New content](#new-content) and go on to the end of the page.

## Contents

- [In the game](#in-the-game)
- [Rule changes](#rule-changes)
- [More character customization](#more-character-customization)
- [New content](#new-content)
- [The engine: GOG's DOSBox or DOSBox-X](#the-engine-gogs-dosbox-or-dosbox-x)
- [Game speed](#game-speed)
- [Day and night](#day-and-night)
- [Travel time and waiting](#travel-time-and-waiting)
- [Travel by the world map](#travel-by-the-world-map)
- [The Merchants' Calendar](#the-merchants-calendar)
- [Picture and music](#picture-and-music)
- [Dark Sun Recompiled](#dark-sun-recompiled)
- [Wake of the Ravager](#wake-of-the-ravager)
- [Saves](#saves)
- [Expanded features](#expanded-features)
- [Graphics](#graphics)
- [Controls](#controls)
- [Always on](#always-on)
- [The Loader](#the-loader)

## In the game

### The combat log in the game

[A panel on the map](PLAYING-WITH-THE-MOD.md#the-combat-log-on-the-map) shows every roll of a fight and what came of it. **L** opens and closes it.

- A click on the date in its top line opens the calendar.

### What hurts a monster (the Look box)

The eye shows [a monster's health and defences](PLAYING-WITH-THE-MOD.md#looking-at-a-monster) in a fight, and which weapons hurt it.

### Names over figures

[The name of a spell](PLAYING-WITH-THE-MOD.md#names-over-figures) appears over whoever casts it. Misses, saving throws, healing, charges and the arrows you have left show there too.

### The chance to hit before the attack

[Your chance to hit](PLAYER-GUIDE.md#the-chance-shown-before-the-attack) floats over the enemy you point at or choose with Tab.

- Before you walk away from an enemy, you see how many free attacks that would cost you.

### Squares in reach

**R** marks [the squares you can walk to](PLAYER-GUIDE.md#moving-in-a-fight). A red cross is one where enemies get a free attack at you.

### F10 takes a whole move back

[**F10** undoes your walk](PLAYER-GUIDE.md#moving-in-a-fight), even after the last step, and you can walk again.

### Showing what can be used: Alt

While you hold **Alt**, [gold rings mark](PLAYING-WITH-THE-MOD.md#showing-what-can-be-used-alt) the doors, people and things that you can use. It works outside a fight.

- With or without Alt, a click anywhere inside such a ring reaches a small thing on the ground.

## Rule changes

### Characters

#### Class restrictions

A character with several classes [keeps to the limits of all of them](CHARACTERS.md#what-each-class-may-use) on armour, shields and weapons.

#### Multiclass hit points

A character with several classes gets [the bonus for CON](CHARACTERS.md#hit-points) on every hit die. The game adds up the dice and the bonuses first, and then divides the total by the number of classes.

#### Hit dice: the better of two

The game rolls [each hit die twice](CHARACTERS.md#hit-points) and keeps the better roll.

#### Scores and hit points as rolled

[You can move points](CHARACTERS.md#ability-scores) from one score to another, but the total stays what you rolled.

#### AD&D's class tables

[Experience, attacks and spell slots](CHARACTERS.md#experience-and-levels) for each level follow the tables of the AD&D rules.

- Spell slots go on growing past level 20. **Wake of the Ravager only.**

#### CON as in AD&D

With a CON of 20 or more, [you heal by yourself](CHARACTERS.md#hit-points) as time goes by.

- For dwarves and halflings, CON also gives a bonus to some saves.

#### Ages and magical aging

[Characters grow older](CHARACTERS.md#ages), and both birthdays and magic that ages them can change their scores.

#### Dual-classing as the manual has it

[A human can change class](CHARACTERS.md#more-than-one-class) from level 3, if the scores are high enough.

#### Level cap by XP

Experience stops at [a limit that your classes share](CHARACTERS.md#experience-and-levels): 749,999 points in Shattered Lands and 5,625,000 in Wake.

- That is enough for level 30 in some classes. **Wake of the Ravager only.**

#### Experience for everyone alive

Every living member [gets a share of the experience](CHARACTERS.md#experience-and-levels) for a kill, even one who is Out Cold, confused or charmed.

### Weapons and armour

#### Two weapons

Fighting with a weapon in each hand [makes both of them less accurate](PLAYER-GUIDE.md#two-weapons), and a high DEX makes up for some of that.

- The main hand strikes first. The other hand has one attack a round.

#### Half-giants' two-handed weapons

[A half-giant can hold a two-handed weapon in one hand](CHARACTERS.md#races), with a shield or a light weapon in the other.

#### Elves' weapons

[Elves have +1 to hit](CHARACTERS.md#races) with bows, long swords and short swords.

#### Weapon traits

##### Cahulaks

[Cahulaks](PLAYER-GUIDE.md#cahulaks) give an extra attack, and a hit can tangle the enemy.

##### Gythka

The first attack with [a gythka](PLAYER-GUIDE.md#gythka) each round can make the enemy's AC worse for the rest of the fight.

##### Lotulis and double spear

If you are specialized in the weapon and attack at least twice in a round, [the last attack](PLAYER-GUIDE.md#lotulis-double-spear-and-trikal) goes to a second enemy next to you.

##### Trikal

If you are specialized in the trikal, you can [trip an enemy](PLAYER-GUIDE.md#lotulis-double-spear-and-trikal), who then loses a turn.

##### Staff sling stinkpots

A staff sling throws [pots of burning sulphur](PLAYER-GUIDE.md#stinkpots). An enemy that fails its save is nauseated, with −2 to hit.

##### Polearm reach

[A polearm reaches two squares](PLAYER-GUIDE.md#polearm-reach) if there is no other weapon in your hands.

##### Missile weapons

- With any missile weapon you shoot or throw at least once a round.
- A thri-kreen throws the chatkcha once more each round.

#### Creature size

Many weapons, picks and axes among them, [do different damage to large creatures](PLAYER-GUIDE.md#size). The item box shows both.

#### Held targets

[Every attack hits](PLAYER-GUIDE.md#hitting) someone paralysed or unconscious, for normal damage.

#### Bleeding and Raise Dead

[A fallen companion bleeds to death](PLAYER-GUIDE.md#falling-dying-and-raising-the-dead) unless somebody helps in time, and Raise Dead can fail.

#### Attacks of opportunity

Anyone who walks out of an enemy's reach gives that enemy [a free attack](PLAYER-GUIDE.md#moving-in-a-fight).

#### Rings and cloaks of protection

[Two rings of protection](PLAYER-GUIDE.md#protection) don't add up. Only the better one counts.

#### Helms give AC 1

[A helm](PLAYER-GUIDE.md#armour) makes your armour class 1 better.

#### Items saving against acid

Acid no longer destroys your gear outright. [Each piece gets a saving throw](PLAYER-GUIDE.md#acid).

#### Wyverns in flight

Wyverns can fly 24 squares in a round. **Shattered Lands only.**

### Magic

#### Rangers' casting level

[Rangers cast their spells](MAGIC.md#how-spells-work) as a priest seven levels lower than they are, up to level 9. Seekers and Justifiers have other limits.

#### Preservers' INT

[A preserver's INT](MAGIC.md#learning-preserver-spells) sets the chance to learn a spell and how many the preserver can know.

#### Spells saved against with the spell save

Most spells now use [the save against spells](PLAYER-GUIDE.md#saving-throws). The original game used one of the other four.

#### Fire, cold and electricity

[A high DEX](PLAYER-GUIDE.md#saving-throws) helps you dodge fire, cold and lightning.

#### Enlarge multiplies the weapon's dice only

[Enlarge](MAGIC.md#choosing-a-spell-in-combat) adds 10% to the weapon's dice for each caster level, but nothing to the bonuses.

#### Spells and psionics as the manual describes them

Many [spells and powers](MAGIC.md#spell-effects) have a new damage, duration or saving throw, so that they do what the games' printed manuals say.

- Turn Undead drives the undead away, or destroys them if the priest is strong enough.
- Monsters without a class save by their hit dice.
- Aid's extra hit points go when the spell ends.
- With Body Weaponry your bare arm cuts like a broadsword, and with Animal Affinity you have claws.
- Nine [psionic powers](PLAYER-GUIDE.md#psionics) follow *The Complete Psionics Handbook*, among them Synaptic Static, Inertial Barrier and Life Draining.
- Flame Blade does more damage to the undead.
- Spiritual Hammer gets better every six caster levels.
- Entangle holds its victims for ten rounds.
- A successful save stops Psychic Crush.
- Magic resistance also stops a spell when the roll equals its number, so 50% stops 50 in 100.
- Insect Plague hurts whoever fails a save, every round. **Wake of the Ravager only.**
- Fireball and the other damage spells hurt the undead, as they do in Shattered Lands. **Wake of the Ravager only.**
- Control Undead, Return to Earth and Restore do what their names promise. **Wake of the Ravager only.**

#### Spells roll to hit

[Spells that work by touch or fly as a missile](MAGIC.md#how-spells-work) can miss.

#### The enemies' strongest spells

Some strong enemies [know spells](MAGIC.md#spell-lists) that the original games never let them cast. Now they cast them.

#### Resting as in AD&D

Before the party sleeps, [the healers use up their cures](MAGIC.md#resting). Sleep itself heals little, so after a hard fight one night may not be enough.

## More character customization

### Weapon specialization

[Every warrior chooses a kind of weapon](WEAPON-SPECS.md). For fighters and gladiators it is a weapon spec: they hit more easily with that weapon, do more damage and often attack more. For rangers it is weapon expertise, which gives only the extra attacks. A few kits of other classes choose a weapon too.

- There are 22 kinds of weapon to choose from.
- With any other weapon, a warrior attacks at the normal rate.
- Fighters and gladiators get [another weapon spec at level 13](WEAPON-SPECS.md#in-wake-of-the-ravager), and gladiators get one more every four levels after that. **Wake of the Ravager only.**

### Kits

[A kit](KITS.md) makes a new character better at one thing. Each one gives something and costs something.

### The people's kits

[Guards, templars, defilers and many others](KITS.md#the-people-you-meet) fight with kits and weapon specs too, by the same rules as you.

### Species enemies

[Each ranger picks one kind of foe](CHARACTERS.md#species-enemies), such as the undead or giants, and has +4 to hit it for life.

### Proficiencies

[Gladiators, rangers, psionicists, thieves and fighters learn new skills](CHARACTERS.md#proficiencies) as they gain levels, and roll for them by themselves.

### STORE and RECALL on the creation screen

[**STORE** keeps a good roll](CHARACTERS.md#on-the-creation-screen) while you try for a better one, and **RECALL** brings it back.

### Fuller starting gear

New characters start with [weapons and armour that suit their class and kit](CHARACTERS.md#the-classes).

### The ready-made party

The four adventurers you get if you don't make a party [have weapon specs and kits too](CHARACTERS.md#the-ready-made-party).

## New content

**Story spoilers from here on.** Beside what is listed below, there are many new conversations, and some visitors come back.

### New wizard spells

There are [six new wizard spells](MAGIC.md#the-mods-new-spells) of levels 1 and 2, Fogbolt and Spook among them.

### Nine high-level wizard spells (Wake of the Ravager)

[Nine more spells](MAGIC.md#new-wizard-spells-in-wake), of levels 8 and 9, wait for wizards who get that far. Mislead, of level 6, is also for thieves of high level. **Wake of the Ravager only.**

### Four great cleric spells (Wake of the Ravager)

[Mountainous Barrier, Shooting Stars and Storm of Vengeance](MAGIC.md#other-high-spells-in-wake) are of level 9 and Elemental Swarm of level 10. **Wake of the Ravager only.**

### 6th-level priest spells

From level 11, clerics and druids can cast [spells of level 6](MAGIC.md#new-priest-spells). Druids and Healers get Heal among them.

### Celgor

[Celgor](PEOPLE.md#celgor), the defiler in the opening show, can win his fight. If he does, he sells scrolls in the slave pens. **Shattered Lands only.**

### Semyon

You can rescue [Semyon](PEOPLE.md#semyon), a prisoner in the arena, and recruit him for the escape with Scar. With **New items** on, ask him about the shipment of weapons. **Shattered Lands only.**

### The cooked vulture

[Dinos shares a meal of vulture](PEOPLE.md#the-cooked-vulture) with you, which gives experience and does as much good as a full rest. **Shattered Lands only.**

### House Gazit's quest

[Bohumir of House Gazit](RAVAGER.md#house-gazit) waits for you in Tyr and asks for help. The original game has this quest in its files but never starts it, and has no way to its second half. **Wake of the Ravager only.**

### Defilers' scrolls

[A defiler may carry a spell scroll](ITEMS.md#the-mods-new-items), or a spellbook in Wake, which you find on the body.

### New items

There are new [magic weapons](ITEMS.md#every-magic-item), armour and lights in shops, in chests and on enemies.

- Torches, lanterns and glowing weapons light your way.
- A thri-kreen can wear one kind of armour, the Chitinward.
- The elven leader has a Gythka +2, and the caravan a pair of Cahulaks +2. **Shattered Lands only.**
- Six kinds of weapon come over from Wake, the two-handed sword among them. **Shattered Lands only.**
- Shops sell plain weapons in more materials. **Shattered Lands only.**
- You can find a leather helm, and bone scale armour for the arms, legs and head. Nobody had these in the original game. **Shattered Lands only.**
- The Tome of Understanding raises Wisdom for good, and the Manual of Quickness in Action raises Dexterity.
- The head templar has a locked chest. Look for a trap before you open it. **Shattered Lands only.**

### The champions' bout

[Seven champions](PEOPLE.md#the-champions-bout) wait for you in the arena once you have killed Scar. **Shattered Lands only.**

### New creatures in the arena

[Silt runners](PEOPLE.md#the-arenas-new-creatures) fight on your second trip to the arena, and stronger creatures come later. **Shattered Lands only.**

- Scar and his men fight with cahulaks and great axes. **Shattered Lands only.**

### Uses for leftover items

[Four keepsakes](PEOPLE.md#uses-for-leftover-items) that had no use, such as Kel's Dreaming Eye, now have one. **Shattered Lands only.**

### Life in the slave pens

- [Kurzak sells you a new weapon](PEOPLE.md#kurzak-sells-weapons) when yours breaks. **Shattered Lands only.**
- [Legcrusher may come for you alone](PEOPLE.md#legcrusher-at-the-fountain), by the fountain. **Shattered Lands only.**

### Festivals

[On a festival day](PLAYING-WITH-THE-MOD.md#festivals) shops take off another 10%, up to 40% in all.

- The arena's crowd throws more coins, and there are prizes to win. **Shattered Lands only.**

### Make your own area

`Area Editor.bat` opens an editor in which you draw a map and connect it to the game.

- A map can have several doors, and a door can lead to another map of yours.

### The Grey Isles

[The Grey Isles](PLAYING-WITH-THE-MOD.md#the-grey-isles) are a new journey in four acts. The road there begins east of the Elven Slavers' camp. **Shattered Lands only.**

### The City of Draj

[The City of Draj](PLAYING-WITH-THE-MOD.md#the-city-of-draj) opens once you have won the final battle. **Shattered Lands only.**

## The engine: GOG's DOSBox or DOSBox-X

You can choose [what runs the game](ENGINES.md): one of two versions of DOSBox, or Dark Sun Recompiled.

## Game speed

There are [three speeds](PLAYING-WITH-THE-MOD.md#game-speed). **Steady pace** keeps the party walking smoothly on a busy map.

## Day and night

[Night falls outdoors](PLAYING-WITH-THE-MOD.md#day-and-night), and in the dark it is harder to hit. A light that you carry shows you your enemies again.

- [Shinobi, Assassins, Shadowblades and Stalkers](PLAYER-GUIDE.md#hitting) see in the dark. Other thieves and rangers have a chance to.
- The undead hit more often at night, and are harder to turn.
- Fire priests cast stronger spells by day, under the open sky.
- The elves trade, gamble and dance after dark.
- More enemies hunt in the wilderness at night. **Shattered Lands only.**
- Feyrs hunt in Tyr at night. **Wake of the Ravager only.**

## Travel time and waiting

[A journey takes hours](PLAYING-WITH-THE-MOD.md#travel-and-waiting) of the game's day. At a fire you can wait for the hour you want.

## Travel by the world map

[The world map](PLAYING-WITH-THE-MOD.md#travel-by-the-world-map) takes you along the roads to places where you have already been. You walk into caves, castles and temples yourself.

## The Merchants' Calendar

[The calendar of Athas](PLAYING-WITH-THE-MOD.md#the-merchants-calendar) shows the date and the festivals.

## Picture and music

You can choose [the window's size and a filter for the picture](ENGINES.md#the-picture).

- You can also choose the device that plays the music. **Shattered Lands only.**

## Dark Sun Recompiled

[Dark Sun Recompiled](RECOMPILED.md) runs both games in widescreen, with smooth scrolling and a zoom.

- People and creatures move while they stand.
- The map stays where you put it. Press **H** to centre it on the leader.
- The screen for making characters has room for your kit, spells and powers, and explains each choice.
- An item's box gives an item's full name and powers.
- You can set the zoom at the start and how the map scrolls.
- [Night, dusk and firelight](RECOMPILED.md#colours-and-light) use far more colours than the games' 256. Shadows and dust are soft.
- [A light reaches as far](PLAYING-WITH-THE-MOD.md#day-and-night) as the *Player's Handbook* says.
- Lava and fires glow, water gets deeper away from its shore, and sand and stone vary in colour.
- Magic weapons and armour gleam, and named items flicker, ripple, swell or spark.
- The map is lighter, and your party looks as it does in Shattered Lands, colours included. **Wake of the Ravager only.**
- If a new save comes out damaged, [you can keep the older one](PLAYING-WITH-THE-MOD.md#saving-and-loading).

## Wake of the Ravager

[Your party can go on into Wake](RAVAGER.md) with its gear and its story. **Everything in this part is in Wake of the Ravager only.**

- Your characters and saves there are converted in place, after a backup. [Make a copy yourself too](RAVAGER.md#your-sequel-saves-are-converted).
- Maps that players make can remember what you did in Shattered Lands.
- Spellbooks teach the six new wizard spells of levels 1 and 2.
- Nineteen of the game's items and seven psionic bracelets were in its files, but nobody had them. [You can find them now](ITEMS-RAVAGER.md#wake-of-the-ravagers-items) on enemies, in shops and on bodies.
- You can also find the four pieces of the Warden's Plate.
- New finds include a Ring of Protection +3, a Cloak of Protection +2, a Robe +3 and several Bracers of Defense.
- Helmine gives you a Net +1 when you rescue her.
- Special items have names, such as Sandstrider and Drakeclaw.
- You can tell the keys apart by their names, such as Mine Key and Crypt Key.
- Weapons weigh what they do in Shattered Lands.
- The story's deadlines count hours on the game's clock.

### Shattered Lands' screens and icons in the sequel

[The menus and icons of Shattered Lands](RAVAGER.md#shattered-lands-look-in-the-sequel) take the place of Wake's. **Wake of the Ravager only.**

- Items that are in both games have the same picture. **Wake of the Ravager only.**

## Saves

### More saves

There is room for [40 saves, on four pages](PLAYING-WITH-THE-MOD.md#saving-and-loading).

### Quick save, quick load and autosave

Outside a fight [**F5** saves at once](PLAYING-WITH-THE-MOD.md#saving-and-loading), and **F9** offers the newest quick save or autosave to load.

- The game also saves by itself.
- If the disk is full, the game says [NO ROOM ON DISK](PLAYING-WITH-THE-MOD.md#saving-and-loading) and your older save stays as it was.

### Saves under their names

The Loader [keeps a copy of every save](LOADER.md#named-saves) on pages 1 to 4, under the name you gave it.

### The ADD list shows the character

The list of characters [shows you each of them](PLAYING-WITH-THE-MOD.md#saving-and-loading) before you add one to the party.

### More characters

The game can keep [29 characters](PLAYING-WITH-THE-MOD.md#saving-and-loading). The original showed only 19. **Shattered Lands only.**

## Expanded features

### The leader's CHA at shops

[Shops ask less](PLAYING-WITH-THE-MOD.md#shops) if your leader has a high Charisma.

- When you sell, you get 60% of an item's price.
- Plain weapons of stone, bone and obsidian are worth more than they were.

### Buying back magical items

A merchant keeps [the magic items you sold](PLAYING-WITH-THE-MOD.md#shops), so you can buy them back.

### Shapeshift

From level 7, [a druid can turn into a beast](PLAYER-GUIDE.md#shapeshift) three times a day. Each change heals some wounds.

- From level 17 the druid can become a fire drake. **Wake of the Ravager only.**

### Improved thieving

#### Thief skills from AD&D's table

[A thief's chances](PLAYER-GUIDE.md#thieves-skills-and-picking-pockets) come from the thief's level, race and scores.

#### Hiding in shadows to backstab

[A thief can hide in a fight](PLAYER-GUIDE.md#hiding-in-shadows) and then strike as if from behind.

- To hide, keep clear of enemies. A large one takes up more than one square, and each of them counts.
- Only your first attack in a round can be a backstab, which multiplies the weapon's dice.
- Later attacks still have +2 to hit if you stand behind the enemy.

#### Picking pockets

The button **Pick Pockets** on the USE screen [lets a thief steal](PLAYER-GUIDE.md#thieves-skills-and-picking-pockets) from somebody in sight. Whoever is caught may have to fight. In Wake, a cleric who is also a thief can't.

- If a thief fails to open a lock, or is caught picking a pocket, that thief must gain a level before trying it again.
- Some cloaks, boots and belts make a thief better.

#### Reading old writing

[Thieves can read old writing](RAVAGER.md#other-deadlines-and-encounters): Dagolar's book in Shattered Lands, and two texts in Wake.

## Graphics

### Elves and half-elves

[Elves have pointed ears](PLAYING-WITH-THE-MOD.md#how-the-party-looks), and half-elves have faces and figures different from humans' and elves'.

### What the party wears

[Clothes, armour and weapons](PLAYING-WITH-THE-MOD.md#how-the-party-looks) show on the map and in the inventory.

### The people's weapons

Many people [carry their weapons and shields](PLAYING-WITH-THE-MOD.md#how-the-party-looks) where you can see them.

- The armour and jewellery they wear protect them from the start of a fight.

### Shadows

[Living creatures cast shadows](PLAYING-WITH-THE-MOD.md#how-the-party-looks).

### Dust

[Steps on sand and dirt](PLAYING-WITH-THE-MOD.md#how-the-party-looks) raise dust.

### See-through figures

A companion who is hidden or invisible [stays on the map as a see-through figure](PLAYING-WITH-THE-MOD.md#how-the-party-looks).

### The sequel redrawn

[Wake's people and monsters are redrawn](RAVAGER.md#shattered-lands-look-in-the-sequel) in the style of Shattered Lands. **Wake of the Ravager only.**

## Controls

### Choosing an enemy: Tab, Enter and the rings

[**Tab** chooses an enemy](PLAYING-WITH-THE-MOD.md#choosing-an-enemy-tab-and-enter) and puts a red ring round it, **Shift+Tab** goes back, and **Enter** attacks.

### Scrolling the map

[Hold the mouse wheel down](PLAYING-WITH-THE-MOD.md#the-map-the-view-and-the-pointer) and drag to move the map.

### The view in fights

In the original view [the map stays where it is](PLAYING-WITH-THE-MOD.md#the-map-the-view-and-the-pointer) in a fight until whoever moves walks off the screen. In Dark Sun Recompiled's [wide view](RECOMPILED.md#the-map-in-the-wide-view) it stays where you put it.

### Looking round in the enemies' turns

[You can scroll the map](PLAYING-WITH-THE-MOD.md#the-map-the-view-and-the-pointer) while the enemies act, and plan your next turn.

### The pointer in scenes, and where it starts

[A click skips a scene](PLAYING-WITH-THE-MOD.md#the-map-the-view-and-the-pointer).

- A click also ends a voice in a spoken scene. **Wake of the Ravager only.**

### The whole party in view

When you start or load a game, [you see the whole party](PLAYING-WITH-THE-MOD.md#the-map-the-view-and-the-pointer), not the leader alone.

### Spells on the Effects screen

[A click on a spell](PLAYING-WITH-THE-MOD.md#what-the-screens-show) no longer ends it. In Wake it still ends Anti-Magic Shell.

## Always on

### THAC0, saves and thief skills

[The inventory shows](PLAYING-WITH-THE-MOD.md#what-the-screens-show) your THAC0, your saving throws and a thief's skills.

### The creation screen

[The creation screen shows](CHARACTERS.md#on-the-creation-screen) how your scores change your aim while you build a character.

- No class or discipline is marked when the screen opens, so you choose both yourself.

### Spell slots on the USE screen

[The USE screen shows](PLAYING-WITH-THE-MOD.md#what-the-screens-show) how many spells of each level you can still cast.

### Charges in item boxes

[An item's box](PLAYING-WITH-THE-MOD.md#what-the-screens-show) tells its charges, its weight and what it adds to a thief's skills.

### The Effects screen

[The Effects screen](PLAYING-WITH-THE-MOD.md#what-the-screens-show) also has your kit, your weapon spec or weapon expertise, and the charges that your spells have left.

### What a scroll says

After you try to learn a spell from a scroll or, in Wake, a spellbook, [the game tells you](PLAYING-WITH-THE-MOD.md#what-the-screens-show) whether you learnt the spell and, if not, why.

### No manual check

[The games no longer ask](PLAYING-WITH-THE-MOD.md#no-manual-check) for a word from the printed manual.

### Preservers' first spells

A preserver's [first spells](CHARACTERS.md#on-the-creation-screen) are yours to pick when you make the character.

### Psionic powers at creation

You also [pick everyone's psionic powers](CHARACTERS.md#on-the-creation-screen) before the game begins.

### Psionic defence modes

Against an attack on the mind, a character [uses the best defence](PLAYER-GUIDE.md#psionics) they have, without being told.

### The game menu

**Esc** opens [a menu](PLAYING-WITH-THE-MOD.md#the-game-menu-esc) with your party, the maps, your saves and the list of keys.

- The Journal in it keeps your conversations and quests.
- In Dark Sun Recompiled the page **Keys** also shows a controller's buttons.
- **Restart** goes back to the title menu, for a new game.

### Looting a body: T and Shift+T

**T** [takes everything](PLAYING-WITH-THE-MOD.md#the-mods-keys) from a body or a chest. **Shift+T** leaves the plain weapons.

### Selling plain gear: S

In a shop, **S** [offers the plain gear](PLAYING-WITH-THE-MOD.md#the-mods-keys) in the open backpack and shows what you would get for it.

### A key opens a screen and closes it again

**M**, **U** and **I** [open the overhead map, USE and the inventory](PLAYING-WITH-THE-MOD.md#the-mods-keys), and **J**, **C**, **O** and **K** the Journal, the calendar, the world map and the Keys page. The same key closes them.

### W, A, S and D walk

**W**, **A**, **S** and **D** [walk](PLAYING-WITH-THE-MOD.md#the-mods-keys) as the arrow keys do. In a fight they keep their old uses.

### Magic items' icons

[Magic items glow](ITEMS.md#icons-and-names) in the same colours in both games.

- Magic scrolls, magic fruits and a few other items shine too. In the original games their icons didn't move.

### Spells on the ground

[Priest spells that last](PLAYING-WITH-THE-MOD.md#how-the-party-looks), such as Blade Barrier, can be seen on the ground.

## The Loader

- [The Loader](LOADER.md#the-loaders-window) starts either game with your options.
- [The dice log](DICE-LOG.md) shows the rolls and what came of them. A few finds stay secret.
- [The Characters tab](LOADER.md#the-characters-tab) has everyone's full sheet.
- [The Journal tab](LOADER.md#the-journal-tab) keeps your conversations, with portraits.
- **Ctrl+F** finds a word in the Journal or the dice log.
- You can turn optional rules and new content on and off.
- [Larger text and the keyboard](LOADER.md#accessibility) make every part of the window easier to use.
- [Reports](README.md#crash-freeze-and-item-reports) of a crash, a freeze or a lost item are written for you.
- [The manual](README.md) opens under **Help**, and needs no internet.
- The Loader tells you when a new version is out.
