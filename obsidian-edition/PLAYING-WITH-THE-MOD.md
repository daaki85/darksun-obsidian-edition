# Obsidian Edition: playing with the mod

This page explains the menus, keys and screens that the mod adds to **Shattered Lands** and **Wake of the Ravager** (Wake).
See also [all the keys](PLAYER-GUIDE.md#the-games-keys), [how to end a turn](PLAYER-GUIDE.md#how-to-end-a-turn)
and [the Loader's options](LOADER.md#the-options-tab-at-a-glance).

## Contents

- [The game menu: Esc](#the-game-menu-esc), [the combat log on the map](#the-combat-log-on-the-map), [looking at a
  monster](#looking-at-a-monster), [names over figures](#names-over-figures)
- [Choosing an enemy: Tab and Enter](#choosing-an-enemy-tab-and-enter), [Alt](#showing-what-can-be-used-alt),
  [the map, the view and the pointer](#the-map-the-view-and-the-pointer), [the mod's
  keys](#the-mods-keys), [shops](#shops)
- [What the screens show](#what-the-screens-show), [saving and loading](#saving-and-loading)
- [The Merchants' Calendar](#the-merchants-calendar), [the world map](#the-world-map), [day and night](#day-and-night), [travel and waiting](#travel-and-waiting), [game speed](#game-speed), [how the party looks](#how-the-party-looks),
  [the Grey Isles](#the-grey-isles), [the City of Draj](#the-city-of-draj), [no manual check](#no-manual-check)

## The game menu: Esc

**Esc** on the map opens the menu, in combat too. With a window open, Esc closes that window first.
Click a button or its name. **Return** or Esc goes back to the game, and **Exit** quits it.

With the mouse alone, click the arch at the top left of the map.
In the window that opens, click the shield beside the arch at the bottom right.

| PARTY | WORLD | GAME |
|---|---|---|
| Character | **Journal** | Saves |
| Inventory | **Calendar** | Options |
| Spells | **Log** | Exit |
| Effects | Area map | Walk |
| Center | **World map** | Look |
| Gather | **Keys** | Attack |

![The game menu, the same in both games: three columns of buttons with their names, PARTY, WORLD and GAME, and Return at the bottom right](docs/game-menu-sl.png)

The game pauses while you read. Close a page with **Done** or Esc.
**J** opens the Journal without the menu, **C** the calendar, **O** the world map and **K** the keys. The same key closes the page again.
**Keys** shows the main keys, and [the player guide](PLAYER-GUIDE.md#the-games-keys) has them all. F5 and F9 aren't there when quick saves are off.

### The controller's buttons

In Dark Sun Recompiled, press **Start** and choose **Keys** to see what each button does.
The first two pages show an Xbox controller's buttons: on the map, in a fight, in a window, and with the right trigger held.
The last page has the keyboard's keys. The D-pad or the right stick turns the pages, and **B** closes them.
This works from the mod's 3.0.1 and Recompiled's 0.3.1 on. In DOSBox you play with the mouse and keyboard.

![Controller buttons](docs/game-keys-controller.png)

### The Journal in the game

Press **J**, or choose **Journal** in the menu. **Quests** lists your unfinished tasks first.
**Talks** lists your conversations by day and place, and opens at the latest one. Your answers are in green.

- Click a name to read it. The wheel or the up and down arrows move through the list.
  A red line such as **(5 more)** jumps to the rest.
- **Prev** and **Next**, or the left and right arrows, turn the pages and go on to the next entry.
- Talks are recorded only while **Keep a journal** is on. The [Loader's Journal tab](LOADER.md#the-journal-tab)
  also has a search, your rewards and messages, and the journals of your other games.

**Story spoilers:** these two pictures show pages of the Journal.

![Browsing quests and conversations](docs/journal-tour.gif)

![Reading a conversation in Wake](docs/game-journal-talks.png)

## The combat log on the map

The panel at the bottom right tells what happens as you play. **L**, or **Log** in the menu, hides it and brings it back.
Its top line shows the date and time, and a click there opens the [calendar](#the-merchants-calendar).
In a fight the line shows the round and who is still to act instead, and between arena fights the [arena count](PEOPLE.md#arena-trips).
If the panel is folded to one message, click **+** to open it.

| Control | What it does |
|---|---|
| Least | Shows only the result of each attack and spell. |
| Short (default) | Shows each roll and the number it needed. "20 vs 16+" means a roll of 20 where 16 or more would hit. |
| Detail | Shows the lines of the [dice log](DICE-LOG.md), with the bonuses of each attack. Only the Loader's dice log tells which score earned you more XP. |
| − and + | Make the panel 1, 7 or 12 lines high. At 12 lines you can also choose what it shows: everything, your party, damage and deaths, or saves and magic resistance. |
| Scrollbar | Goes back through the last 200 lines. Drag it, or click above or below its handle. The wheel works here too on Windows. |
| Latest | Shows how many new lines have come since you scrolled back. Click it to follow the fight again. |

Hits are green, misses grey, damage amber and saves blue. Monsters' names are red.
Skill rolls and new levels appear here too. A click on the panel never moves the party.
The panel goes away while a menu or a conversation is open, and in DOSBox also while the map scrolls at the screen's edge.
If it covers the damage numbers over the figures, make it smaller.

![Expanded combat log in Detail mode](docs/combat-log-detail.png)

## Looking at a monster

In combat, right-click until the pointer is the eye, then click the enemy.
A box shows its level, [HP, AC, THAC0 and magic resistance](PLAYER-GUIDE.md#glossary), alignment, main defence and condition.
The AC is the one that counted in the last attack against it. Until somebody attacks it, the box works the AC out from its armour.
The magic resistance is the number your spells face, with an Amulet of Magic Resistance and Lower Resistance counted.

When you close the box, the rest appears: its other [defences](PLAYER-GUIDE.md#monsters), the weapons that can hurt it and its special attacks.
You can read all this again in the dice log. In Dark Sun Recompiled's [wide view](RECOMPILED.md#the-other-screens-in-the-wide-view) more of them fit in the box.

![Inspecting a zombie](docs/look-box.png)

## Names over figures

A spell's name appears over its caster, or over the owner of a weapon that casts it. **Miss** appears over the target.
Light blue text tells how many charges a protection has left, or that it is over.

Over a spell's target you see what came of it: **Slow: saved**, **Slow: resisted** (by magic resistance) or **Slow: unaffected**.
An effect such as **Paralyzed** shows as it starts, and healing as a green number.

On Dark Sun Recompiled every miss and every hit shows. The text rises and fades, and the damage stays in sight after the game's red burst.
In the Loader's Options you choose how much shows: none, in short or all.

After a shot, the arrows or sling stones left appear above the archer.
When a character under computer control has none left, they walk up to an enemy and fight, or end the turn if they can't reach one.

![Remaining Armor charges](docs/floating-charges.png)

## Choosing an enemy: Tab and Enter

On your turn **Tab** chooses the nearest enemy. Press it again for the next one. **Shift+Tab** goes back.
A red ring marks your choice. If the enemy is out of sight, the view moves there. You can turn the ring off in Options.

[Your chance to hit](PLAYER-GUIDE.md#the-chance-shown-before-the-attack) shows too. Press **Enter** to attack, even if another figure stands in front.
With the Attack pointer you shoot, as long as your bow or sling can. Otherwise you walk up to the enemy and strike.

![Selected enemy in a red ring](docs/rings.png)

## Showing what can be used: Alt

Outside combat, hold **Alt**. Gold rings mark everything you can use: doors, containers, bodies, loose items, people,
and things such as levers and fountains. Secret doors stay hidden.

The four things nearest the pointer also show their names, so move the pointer to see others. Some things have a ring but no name.
A name in pale gold is someone you can talk to, and one in red someone you can only fight.

**Click a name** with the Look pointer to use what it names, even when a figure stands in front of it.
The Attack pointer works on names too. As always, you must be near enough, with no wall in the way, and you can't take what belongs to others.

You don't need Alt to use a small thing on the floor, such as a bag or some bones. With the Walk or Look pointer,
click its picture or anywhere inside the place where its ring would be.

You can walk while you hold Alt, but a little more slowly.
The marks go away after 30 seconds, or when a fight begins. To see them again, let go of the key and press it once more.
In Dark Sun Recompiled they cover everything you see on the map.

![Hold Alt to find things to use](docs/show-usable.png)

## The map, the view and the pointer

- To scroll the map, hold the wheel down and drag, or touch the edge of the screen.
  Turning the wheel [zooms in Recompiled's wide view](RECOMPILED.md#zoom). DOSBox can't zoom.
- **In Dark Sun Recompiled's wide view** [the map stays where you put it](RECOMPILED.md#the-map-in-the-wide-view). Press **H** to centre it on the leader.
- **In the original view** the map moves in a fight only when a figure walks off the screen. If you scroll during an enemy's turn, it stays there,
  and leaves only for a moment to show each attack and spell. On your next turn, or when you press **Space**, it follows the figures again.
  After the fight it returns to the leader if the party is off the screen.
- You see the whole party on the map. If you'd rather see the leader alone, press **6**. **5** brings the others back, and so does a fight or a load.
- When the computer plays a turn, the pointer changes to Walk by itself, unless it holds an item.
- A click skips a scene, the logos at the start too. It also ends a voice in Wake's spoken scenes and brings up the text.

## The mod's keys

| Key | What it does |
|---|---|
| W, A, S, D | Walk up, left, down and right, like the arrow keys. Hold a key to keep walking. In a fight only the arrow keys move you, and W is Wait. |
| J | Opens and closes the Journal. |
| C | Opens and closes the calendar. |
| O | Opens and closes the world map. |
| K | Opens and closes the Keys page. |
| T | Takes everything that fits from an open body or chest. The first member's pack fills up first, then the next one's, and coins need no room. The dice log tells who took what. |
| Shift+T | Does the same, but leaves weapons that have no plus and no power. Press T if you want those as well. |
| S | In a shop, offers to sell the spare plain gear of the character on show: weapons, armour, shields and clothes. You see what you would get for all of it. TAKE IT sells it, and LEAVE IT keeps it. |
| M | Opens and closes the area map. In the original games O did this. |
| U, I | Open the spells and psionic powers (USE) and the inventory. Press the same key again to close, or the other key to switch. In the original games C opened the spells too. |

**S** never offers what you wear or hold, metal, magic, named things such as the Chitinward, ammunition, keys, scrolls,
food and drink, gems, quest items or anything the shop won't buy.

## Shops

Shops ask less when your leader has a high [Charisma](CHARACTERS.md#ability-scores), so put that character in front.
A [festival](#festivals) takes off another 10%, up to 40% in all.
When you sell, you get 60% of an item's price, whether you sell one or many. A shop keeps the magic items and the Eternal Light Coin that you sell, so you can buy them back.

## What the screens show

**The inventory** shows your numbers as they were when you opened it. The THAC0 at the top is your base number, before any weapon.
T14 beside a weapon means THAC0 14 with that weapon. This number counts your weapon spec, your equipment and the effects on you.
[What depends on the target](PLAYER-GUIDE.md#hitting), such as an attack from behind, appears only in the dice log.

- [Saves](PLAYER-GUIDE.md#saving-throws) show the roll you need, from 2 to 20. They count your items and active spells.
  PPD (paralysis, poison and death) counts Constitution too. A bonus against one kind of spell isn't included.
- REAC is what Dexterity adds to initiative and to fighting with two weapons. DEF is what it adds to AC, which already counts it.
- [Thief skills](PLAYER-GUIDE.md#thieves-skills-and-picking-pockets) are percentages: PICK (pockets), LOCK, TRAP, SLNT (moving silently), HIDE and CLMB (climbing).
  Your gear is counted in, but not the things that change from case to case, such as a hard lock or bright daylight.
  The dice log shows the chance of each attempt. At 0 you can't use the skill now. Rangers have only SLNT and HIDE.
- AGE is your character's [age](CHARACTERS.md#ages).

![Inventory numbers and thief skills](docs/inventory.png)

**View Character** shows your saves under the icons, and MOVE and THAC0 beside your health and mental energy.
With more than one class, the XP line shows which of them gains a level next, by its first letter (Pr for preserver, Ps for psionicist).
If two are due together, it shows both. A class at its highest level is left out.

![Which class gains a level next](docs/xp-next.png)

**USE** shows how many [spells you can still cast](MAGIC.md#spell-slots) from the list and level on show.
PRI 5/5 means that you can still cast all five of your priest spells of that level, counting the extra ones for Wisdom. WIZ is the wizard's list.
If your armour stops you from casting, the wizard's list says NO SPELLS IN ARMOUR. Two spells have new icons: a mirrored eye for Gaze Reflection
and, in Wake, a blue shield for Serten's Spell Immunity.

![Spells left at this level](docs/use-slots.png)

**Right-click an item** in the inventory to see its charges, what it adds to thief skills, its [material's penalty](CHARACTERS.md#what-each-class-may-use)
and its [dice](PLAYER-GUIDE.md#size) against large targets.
To eat a fruit or use a scroll, click the spell icon at the top right of the item's page.
After you try to learn a spell from [a scroll or, in Wake, a spellbook](MAGIC.md#learning-preserver-spells), the line under the figure tells you if you learned the spell.
In Wake the message flashes over the inventory. Raise MESSAGE DELAY in the game's options to keep it up longer.

![Checking wand charges](docs/wand-charges.png)

**Effects** lists your kits, your weapon specs or weapon expertise, and the spells and powers that are active.
Point at a spell to see more: its charges, the AC it gives, or how much Enlarge adds to your damage dice. In Wake the charges are part of the name.
The AC from a spell counts only if your armour isn't better already. A second Enlarge adds nothing.
The damage in the inventory doesn't have Enlarge in it, but the dice log's does.

**Click a power to stop it.** Spells go on when you click them. Only Wake's Anti-Magic Shell ends, because you can't cast while you are inside it.

![Active effects and remaining charges](docs/effects-charges.png)

## Saving and loading

**Keep important saves on pages 1–4.** Each page holds ten saves.

1. Outside combat, press **F1**. Choose a numbered page and an empty slot. Give the save a name you'll recognise.
2. To return to it, press **F2**, select the save and click **LOAD**.

Change pages with the page buttons, or with PgUp and PgDn.
**Saves** in the game menu has LOAD and SAVE too, and **RESTART**, which goes back to the title menu for a new game.
The original game shows only page 1. Before you play Wake without the mod, [read about its saves](RAVAGER.md#your-sequel-saves-are-converted).

**In Recompiled** a box opens when a save goes wrong. If the save couldn't be written, make room on the disk and choose **Try again**.
If it came out damaged, choose **Keep older**, so that your earlier save stays, and then save once more.
If that one is damaged too, start the game again and load your last good save.

**Quick saves and autosaves**

- **F5** saves at once. **F9** opens the QUICK page with the newest save selected.
  That can be an autosave, so read its name before you press Enter or LOAD.
- The game saves by itself a few seconds after you enter another area. It also saves after a fight, unless the last autosave was
  less than a minute ago.
  If a fight starts as you arrive, the save comes after it.
- QUICK holds your last five quick saves and your last five autosaves. A new one replaces the oldest of its kind.
  To keep one, load it, press **F1** and save it on a numbered page.
  The Loader also keeps a [copy under the name you give it](LOADER.md#named-saves).
- Both keys work only on the map, with no menu, window or conversation open. In a fight you can load with F9, but you can't save with F5.
- **NO ROOM ON DISK** means that nothing was saved, and that your older save is as it was. Make room and save again.
- If a quick save or an autosave couldn't be made, the dice log tells you. The disk needs at least 4 MB free.
  If the log says that the Loader doesn't know the save folder, use F1 and F2 for now, and next time start the game with a Play button.
- You can turn quick saves and autosaves off separately under **Options → Saves**.
  With quick saves off or the Loader closed, the games' own F5 and F9 come back. F5 redraws the view in Shattered Lands
  and turns the sound effects on or off in Wake. F9 breaks camp.

![Numbered saves and QUICK](docs/save-pages.png)

**Adding characters**

Right-click an empty place on View Character and choose ADD.
Click a name to see that character's portrait, race, sex, levels and scores. The list goes on when you scroll.
It holds the characters that you made or dropped from the party: up to 29 in Shattered Lands (19 without the Loader) and 39 in Wake.

![Preview before adding a character](docs/add-list.png)

## The Merchants' Calendar

Press **C**, or choose **Calendar** in the menu, even in combat. Turn the months with Prev and Next or the left and right arrows.
**Today** or the Home key goes back to today. In DOSBox you may have to click the game's window once when you close the calendar.

Both games begin at 08:00. Shattered Lands starts on 15 Macro in the year of Priest's Defiance.
Wake starts on 15 Octavus of the following year, Wind's Reverence. The combat log and your quick saves show the date,
and the Journal adds the year. Characters grow a year older on their [birthdays](CHARACTERS.md#ages).

A year has 375 days: twelve months of 30 days, and a festival of five days after every fourth month.
A king's age has 77 years.

![Months and festivals in order](docs/merchants-calendar.png)

![Dessalia on the calendar](docs/calendar-in-game-sl.png)

### Festivals

**This part gives away the prizes in Shattered Lands.** Both games have five festivals in a year, and the calendar shows them in gold.
Dessalia, Assalia and Zenalia last five days each. Highest Sun is the first day of the year, and Lowest Sun the middle one.
The first festival comes 16 days after you begin: Dessalia in Shattered Lands, Assalia in Wake.
On a festival day [shops](#shops) are cheaper, the combat log names the festival, and some merchants wish you a happy one.

In Shattered Lands the arena crowd also throws twice as many coins on a festival day.
Each festival in the first year that you play, and the Highest Sun that follows it, also brings a pair of prizes.
On your first visit to the arena during the festival, they lie at your leader's feet.
Once you have a hut in Teaquetzl, the prizes that you didn't win in the arena wait there, by the big chests.
Chahl tells you which festival it is.

| Festival | Prizes |
|---|---|
| Dessalia | Dunesong (a bow +1), Leather Helm +1 |
| Lowest Sun | Double Spear +1, Cloak of Protection +1 |
| Assalia | Cloak of Elvenkind, Boots of Elvenkind |
| Zenalia | Mace +2, El's Shield |
| Highest Sun | Great Sword +2, Bracers of Defense AC 5 |

From your 1,000th arena visit on, the first visit on a festival day brings the king's gifts: El's Drinker +2 and the Bone Gythka +3.

## The world map

Press **O**, or choose **World map** in the menu. The game pauses while the map shows the places you have been to and the roads you know.
The blue arrow is your party. Dust covers the land you haven't seen, but the great cities have their names from the start.
Shattered Lands has two pages, Draj and the Tablelands, and the buttons or the arrow keys turn them. Wake has only the Tablelands.

**Spoilers:** these two maps show places that you may not have found yet.

![Choosing a destination and travelling](docs/world-map-tour.gif)

![The Tablelands in Wake](docs/world-map-ravager.png)

### Travel by the world map

1. Point at a place you have been to and click it. Its name turns gold, and the bar below shows the [journey time](#travel-and-waiting).
2. Choose **Travel** to set out along the roads you know. A second click on the place takes the choice back.
3. Each area on the way takes its usual time and can bring enemies. YOU HAVE BEEN WAYLAID! means they stopped you.
   Conversations and scenes stop the journey too. Open the map again to go on.

If you can't travel, the bar at the bottom tells you why. You must be on open ground and not in a fight.
Some parts of the story also have to be finished first, for example when you are leading somebody out.

**Location and story spoilers for both games follow.**

- **Shattered Lands**: You can't travel from the slave pens or the arena, or during the last war.
  Walk into Draj, caves, castles and temples from the land beside them. Cross the silt to the Grey Isles on foot or by skimmer.
- **Wake**: You can set out from the streets of Tyr, but not from Humbleton's tree houses and tunnels or the tents of the Jann.
  The Veiled Alliance's tapestries take you to the volcano and the giants' isles.
  The caravan master at Tyr's main gate takes you to the Jann's oasis, and the same caravan brings you back.

## Day and night

With **Day and night** on, the light outside follows the clock, warm at dusk and blue at night.
Under a roof it dims at 18:00 and brightens again at 06:00. The place where your leader stands sets the light for the whole view.
With the option off it is always day. A change works at once.

Your party's lights show the ground around them. If you carry more than one, only the [strongest light](ITEMS.md#carried-lights) counts.

In Dark Sun Recompiled's wide view, with **Full color light** on, lights reach as far as the *Player's Handbook* says.

| Light | Squares in DOSBox | Squares in Dark Sun Recompiled |
|---|---|---|
| Candle | 1 | 1 |
| Glowing coals | 1½ | 1½ |
| Torch, wall torch, brazier | 2 | 3 |
| Hooded lantern, fire elemental | almost 3 | 6 |
| Campfire | almost 3 | 7 |
| Bonfire | almost 3 | 10 |
| Eternal Light Coin, Lantern of Continual Light | almost 4 | 12 |

Some enemies carry a torch or a lantern, and you can take it from their bodies.
The hour also changes [attacks](PLAYER-GUIDE.md#hitting), [a fire priest's spells](MAGIC.md#how-spells-work) and [hiding](PLAYER-GUIDE.md#hiding-in-shadows).

**Night encounter spoilers**

- **Shattered Lands**: Between 18:00 and 06:00 you are twice as likely to meet wandering foes in the wilderness,
  and only then does the wild rampager hunt. Fights in the arena and the story stay as they are.
  If you switch Day and night on or off, this changes the next time you start the game.
  In Arant's camp ten of the twelve guards sleep at night, so a raid is easier, but you get no XP for the sleepers.
  Once you have attacked the camp, the hour no longer matters there.
- **Wake**: Once a night one to four feyrs hunt in Tyr, near the Pyramid, in the middle street or on the south road.
  Each has 18 HP and AC 2, bites for 1d4 and is worth 975 XP. If you fail a save against spells, you flee from them for 2d6 rounds.
  Every third night one Great Feyr comes instead (100 HP, AC -2, four bites for 2d6, 13,000 XP), but never the first time.
  At dawn those that are left disappear, and give no XP. Once the Mistress of the Garden is dead, no more come.
- **Both games**: After dark elves dance, at the Elven Caravan in Shattered Lands and in Shadow Square in Tyr,
  while the usual shops and quests go on. The Elven Gambler bets you 5, 20 or 50 ceramic pieces on two dice each, and wins a tie.
  If you attack one elf, they all run. They come back at night, once you have been there by day.
  In a save made there with an older version of the mod, leave the area and come back to find them.
- **More at night**: At the caravan, Madame Larissa sells you a clue for 50 ceramic pieces. If she has none left, you pay nothing.
  South of the fire in Shadow Square, the Night Trader sells [twelve things](ITEMS-RAVAGER.md#scrolls-spellbooks-bracelets-potions-and-fruit-in-the-sequel), new ones each evening.

## Travel and waiting

A journey from one region to the next takes hours of the game's day, and the combat log tells you how many.
**Cure anyone who is [poisoned](PLAYER-GUIDE.md#healing-and-poison) before you set out**, or they die on the way.
Spells can run out in that time, but [PSP](PLAYER-GUIDE.md#psionics) come back, and torches in hand don't burn down.
Doors, stairs, caves, city streets and magical shortcuts take no time. With **Travel time** off in Options, no journey does.

| Way | Hours |
| --- | --- |
| Shattered Lands: between neighbours near Draj | 2 |
| across the open desert, one map to the next | 4 |
| over the plateau and through the badlands | 6 |
| the Grey Isles on foot | 2 or 4 |
| the merchants' isle and the ssurrans', on foot or by skimmer | 2 |
| the skimmer, from one of the other isles to another | 4 |
| the skimmer to the ruins | 6 |
| Wake of the Ravager: Tyr and Humbleton forest | 2 |
| the caravan between Tyr and the Jann Oasis | 10 days |

Outside combat, click a fire ring with the Look pointer (the eye) and choose:

- **Rest for eight hours**: a full [rest](MAGIC.md#resting).
- **Wait until dusk** (18:00) or **until dawn** (06:00). A wait of eight hours or more counts as one rest.
- **Wait a few hours**: one, two or four. This brings back PSP but no spells, and no health unless Constitution is 20 or higher.

In Wake you can also pay for a room at an inn. Click the fire in the room with the look pointer, and your rest starts at once.
Read [the volcano warning](RAVAGER.md#the-volcano) before you rest there (story spoilers).

![Rest and wait choices](docs/fire-ring-menu.png)

## Game speed

Choose a speed under **Options → DOSBox**. It takes effect the next time you start the game.
See [system requirements](README.md#suggested-system-requirements).

### Speed presets by engine

Both DOSBox versions offer the same choices. Recompiled ignores this setting.

| Choice | When to use it | GOG DOSBox cycles | DOSBox-X cycles |
|---|---|---|---|
| As the game ships | Original speed. Walking can be choppy. | 7,000 | 8,000 |
| Faster | Older computers. Expect fewer frames. | 20,000 | 22,000 |
| Fastest (default) | Full party at full speed. | 35,000 | 42,000 |

### Steady pace

Leave **Steady pace** on for smooth walking. On a busy map the game then leaves out some pictures instead of slowing down, but never in a fight.
If you change this setting, Recompiled asks to build the game again.

![Same walk at half speed. Steady pace is on at right.](docs/steady-pace.gif)

## How the party looks

Change the race, sex or class on the creation screen to see each [outfit and portrait](OUTFITS.md).
Humans wear the outfit of their active class. Other races have one for each combination of classes, but thri-kreen have a single look.
Elves have pointed ears, and half-elves look different from both humans and elves.

![Humans, elves and half-elves](docs/half-elves.png)

What a character wears and holds shows on the figure at once. Thri-kreen show only weapons and shields.
A druid's cape can hide armour and belts, and a figure with few clothes shows little of its armour.

| What you see | What it means |
|---|---|
| Weapons | The shape tells the kind of weapon, and the colour its material. A bow hangs on the back, a sling or a chatkcha at the hip. |
| A circlet | The character wears a helm. A leather one has a feather, an iron one a dark stone and a bone one spikes. |
| New colours | The character has put on armour, a cloak, boots or a belt. Hair turns grey with age. |
| Glints or sparks | The equipment is [magic](ITEMS.md#icons-and-names). A weapon that a spell made glows. |
| Shadows and dust | Living figures cast shadows, and steps on sand or dirt raise dust. |
| A see-through figure | Someone hidden or invisible. With Detect Invisibility, or Shadowseeker in hand, you see invisible foes as usual. |

![Party with magic weapons](docs/magic-glint.gif)

![A hidden thief becomes visible on attacking](docs/backstab-see-through.gif)

People you meet show the weapons they carry, even when two of them share a face.
Some spells show on the ground: Blade Barrier as a ring of blades, Wall of Thorns as thorns, Fire Seeds as bursts of fire
and Whirlwind as a funnel of dust.

![Whirlwind in the arena](docs/whirlwind.gif)

## The Grey Isles

**Shattered Lands only. Mild spoilers.** The Isles are open in every game with the mod. They suit levels 7–10.
Bring a weapon of +2 or better, because a lesser one can't hurt the guardian of the tunnel.

- **The way there**: Laussa and the sage can tell you about the tunnel. Go through the opening in the ridge on the east side of the
  Elven Slavers' area. Cross the Far Sands, past the salt traders, and follow the tunnel's lamps to the merchants' isle.
  A skimmer sails between the isles.
- **Resting**: There is no bed on the merchants' isle or in the outpost, so rest before you cross. You can do that at the traders' camp
  or by the fire of the tunnel's lamp keeper, which has water nearby. Later you can also rest in the Druid's grove,
  and at the shaman's fire once the tribe trusts you.
- **By day** the outpost's gate is open, and so is the only shop, the relic trader's in the market. At night other people and foes come out.
- **Searching**: Look into containers, heaps of junk and skeletons, where you can find a whole set of armour piece by piece.
  Helping people earns XP. Some enemies come back. With new items off, you find plain gear in place of the magic.
- **One fight to leave alone**: Take the [warning on the tomb](PEOPLE.md#the-judge-in-the-tomb) seriously. No quest needs that fight.
- **Stuck?** Look in the Journal under The Grey Isles road and The Grey Isles, or [read the walkthrough](PEOPLE.md#the-way-through-the-isles).

![Crossing the silt by skimmer](docs/skimmer-ride.gif)

## The City of Draj

**Shattered Lands only. Mild spoilers.** The city opens once you have won the final battle, even in an older save.
It suits levels 8–12. Bring spells, and weapons of +1 or better. A small party can't fight everyone and may have to talk its way through.

- **The way in**: A serf in Teaquetzl tells you how, or you can go straight to the drain in the fields.
  In the sewers, climb the broken pipe that leaks green dye. You come out in the market.
- **Guards**: You can talk to them, pay them or step back. Some replies are only for one race or class, so try another leader,
  and the people you help open doors for you. If you kill or insult a guard, all of them attack.
  Then leave by the sewers and come back after the next dusk or dawn.
- **Shops**: The Obsidian Smith, the Fruit Seller and the Cloak Seller trade by day. The smith and the Cloak Seller have two magic items each.
  Search the jars and chests as well.
- **Other places**: An alley on the market's east side leads to House Tsalaxa's villa, and the pyramid stands to the north.
  At night there are fewer guards, and you can walk through the temple's gate.
  The obelisk by the west wall has lost its gem. Once you put it back, Llod's Rod can bring you there.
- **Resting**: In the sewers there is a place north of the Warren Chief, behind a gate that a wheel or the Tari guard opens.
  In the pyramid you can rest with the jaguar keeper or behind the kitchen.
  The market and the villa have no fire, but a friend in the villa can offer you a bed.
- **The old pens and the arena**: A corridor joins them. The fight in the arena is hard, and you don't have to take it.
- **Side stories**: One starts with a seller in the market, one in the old pens and one at the end of the chapter. Your choices change how they end.
- **Stuck?** Look in the Journal under The city of Draj, or [read the walkthrough](PEOPLE.md#the-way-through-draj).

With new items off, one treasure in the villa becomes Arrows +2.

![Draj market by day](docs/draj-market.png)

You can [save as usual](#saving-and-loading) in Draj and on the Isles. [Older saves](README.md#compatibility-with-older-saves) work there too.

## No manual check

Both games once asked for a word from their printed manual. Start them through the Loader and they don't ask.
