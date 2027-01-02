# Obsidian Edition: playing with the mod

This page explains the menus and screens that the mod adds to **Shattered Lands** and **Wake of the Ravager** (Wake), and how you save, shop and travel.
See also [all the keys](PLAYER-GUIDE.md#the-games-keys), [how to end a turn](PLAYER-GUIDE.md#how-to-end-a-turn)
and [the Loader's options](LOADER.md#the-options-tab-at-a-glance).

## Contents

- [The game menu: Esc](#the-game-menu-esc)
  - [The controller's buttons](#the-controllers-buttons)
  - [The Journal in the game](#the-journal-in-the-game)
- [The combat log on the map](#the-combat-log-on-the-map)
- [The map, the view and the pointer](#the-map-the-view-and-the-pointer)
- [Showing what can be used: Alt](#showing-what-can-be-used-alt)
- [Choosing an enemy: Tab and Enter](#choosing-an-enemy-tab-and-enter)
- [Looking at a monster](#looking-at-a-monster)
- [Names over figures](#names-over-figures)
- [What the screens show](#what-the-screens-show)
- [The mod's keys](#the-mods-keys)
- [Saving and loading](#saving-and-loading)
- [Shops](#shops)
- [The world map](#the-world-map)
  - [Travel by the world map](#travel-by-the-world-map)
- [Travel and waiting](#travel-and-waiting)
- [Day and night](#day-and-night)
- [The Merchants' Calendar](#the-merchants-calendar)
  - [Festivals](#festivals)
- [Game speed](#game-speed)
  - [Steady pace](#steady-pace)
- [How the party looks](#how-the-party-looks)

## The game menu: Esc

**Esc** on the map opens the menu, in combat too. With a window open, Esc closes that window first.
Click a button or its name. **Return** or Esc goes back to the game, and **Exit** quits it.

With the mouse alone, click the arch at the top left of the map.
In the window that opens, click the shield beside the arch at the bottom right.

The mod's buttons are in bold here:

| PARTY | WORLD | GAME |
|---|---|---|
| Character | **Journal** | Saves |
| Inventory | **Calendar** | Options |
| Spells | **Log** | Exit |
| Effects | Area map | Walk |
| Center | **World map** | Look |
| Gather | **Keys** | Attack |

**Center** moves the view to your leader. **Gather** brings the party
together in one figure, as **6** does.

![The game menu, the same in both games: three columns of buttons with their names, PARTY, WORLD and GAME, and Return at the bottom right](docs/game-menu-sl.png)

The game pauses while you read. Close a page with **Done** or Esc.
**Keys** shows the main keys, and [the player's guide](PLAYER-GUIDE.md#the-games-keys) has them all. F5 and F9 aren't there when quick saves are off.

![The Keys page in the wide view: screens and saving on the left, the party and a fight on the right](docs/game-keys.png)

### The controller's buttons

In Dark Sun Recompiled, press **Start** and choose **Keys** to see what each button does.
The first two pages show an Xbox controller's buttons: on the map, in a fight, in a window, and with the right trigger held.
The last page has the keyboard's keys. The D-pad or the right stick turns the pages, and **B** closes them.
In DOSBox you play with the mouse and keyboard.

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
In a fight the line shows the round and who is still to act instead, or your chance to hit once you press **Tab**. Between arena fights it shows the [arena count](PEOPLE.md#arena-trips).
If the panel is folded to one message, click **+** to open it.

| Control | What it does |
|---|---|
| Least | Shows only the result of each attack and spell. |
| Short (default) | Shows each attack, save and skill with its roll and the number it needed. "20 vs 16+" means a roll of 20 where 16 or more would hit. |
| Detail | Shows the lines of the [dice log](DICE-LOG.md), with the bonuses of each attack and the rolls for initiative. Only the Loader's dice log tells which score earned you more XP. |
| − and + | Make the panel 1, 7 or 12 lines high. At 12 lines you can also choose what it shows: everything, your party, damage and deaths, or saves and magic resistance. |
| Scrollbar | Goes back through the last 200 lines. Drag it, or click above or below its handle. On Windows you can turn the mouse wheel too. |
| Latest | Shows how many new lines have come since you scrolled back. Click it to follow the fight again. |

Hits are green, misses grey, damage amber and saves blue. Monsters' names are red.
Skill rolls and new levels appear here too. A click on the panel never moves the party.
The panel goes away while a menu or a conversation is open, and in DOSBox also while the map scrolls at the screen's edge.
If it covers the damage numbers over the figures, make it smaller.
In Dark Sun Recompiled's wide view the panel moves to the bottom left when a figure in the map's corner would be under it.

![The larger combat log in Detail: Gerakis hits a Tohr-kreen for 26, with each bonus to the roll and to the damage named](docs/combat-log-detail.png)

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

## Choosing an enemy: Tab and Enter

On your turn **Tab** chooses the nearest enemy. Press it again for the next one. **Shift+Tab** goes back.
A red ring marks your choice. If the enemy is out of sight, the view moves there. You can turn the ring off in Options.

[Your chance to hit](PLAYER-GUIDE.md#the-chance-shown-before-the-attack) shows too. Press **Enter** to attack, even if another figure stands in front.
With the Attack pointer you shoot, as long as your bow or sling can. Otherwise you walk up to the enemy and strike. With the Look pointer, Enter only looks.

If the way to the enemy is a long detour that you can't finish this turn, the log tells you so and nobody moves.
Press **Enter** again only if you want to set out.

![Selected enemy in a red ring](docs/rings.png)

## Looking at a monster

In combat, right-click until the pointer is the eye, then click the enemy.
A box shows its level, [HP, AC, THAC0 and magic resistance](PLAYER-GUIDE.md#glossary), alignment, main defence and condition.
The AC is the one that counted in the last attack against it. Until somebody attacks it, the box works the AC out from its armour.
The magic resistance is the number most of your spells face, with an Amulet of Magic Resistance and Lower Resistance counted. [Mind Bar](MAGIC.md#psionics) makes it higher against spells on the mind. If it is zero, the box leaves it out.

When you close the box, the rest appears, if there is more to tell: its other [defences](PLAYER-GUIDE.md#monsters), the weapons that can hurt it and its special attacks.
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

## What the screens show

<a id="no-manual-check"></a>**The inventory** shows your numbers as they were when you opened it. The THAC0 at the top is your base number, before any weapon.
T14 beside a weapon means THAC0 14 with that weapon. In Recompiled's wide view it stands in the THAC0 column. This number counts your weapon spec, your equipment and the effects on you.
[What depends on the target](PLAYER-GUIDE.md#hitting), such as an attack from behind, appears only in the dice log.

- [Saves](PLAYER-GUIDE.md#saving-throws) show the roll you need, from 2 to 20. They count your items and active spells.
  PPD (paralysis, poison and death) counts Constitution too. A bonus against one kind of spell isn't included.
- REAC is what Dexterity adds to initiative and to fighting with two weapons. DEF is what it adds to AC, which already counts it.
- [Thief skills](PLAYER-GUIDE.md#thieves-skills-and-picking-pockets) are percentages: PICK (pockets), LOCK, TRAP, SLNT (moving silently), HIDE and CLMB (climbing).
  Your gear is counted in, but not the things that change from case to case, such as a hard lock or bright daylight.
  The dice log shows the chance of each attempt. At 0 a skill works only if something still adds to it, as the night does for picking pockets.
  A ranger has only SLNT and HIDE, unless the ranger is also a thief.
- AGE is your character's [age](CHARACTERS.md#ages).

![Inventory numbers and thief skills](docs/inventory.png)

**View Character** shows your saves under the icons, and MOVE and THAC0 beside your health and mental energy.
With more than one class, the XP line shows which of them gains a level next, by its first letter (Pr for preserver, Ps for psionicist).
If two are due together, it shows both. A class at its highest level is left out.

![Which class gains a level next](docs/xp-next.png)

**USE** shows how many [spells you can still cast](MAGIC.md#spell-slots) from the list and level on show.
PRI 5/5 means that you can still cast all five of your priest spells of that level, counting the extra ones for Wisdom. WIZ is the wizard's list.
If your armour stops you from casting, the wizard's list says NO SPELLS IN ARMOR. Two spells have new icons: a mirrored eye for Gaze Reflection
and, in Wake, a blue shield for Spell Immunity.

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

## The mod's keys

[The player's guide](PLAYER-GUIDE.md#the-games-keys) has every key. These three do more than a word can tell:

| Key | What it does |
|---|---|
| T | Takes everything that fits from an open body or chest. The first member's pack fills up first, then the next one's, but nobody who is dying, dead or gone gets anything. Coins need no room. The dice log tells who took what. |
| Shift+T | Does the same, but leaves weapons that have no plus and no power. Press T if you want those as well. |
| S | In a shop, offers to sell the spare plain gear of the character on show: weapons, armour, shields and clothes. You see what you would get for all of it. TAKE IT sells it, and LEAVE IT keeps it. |

**S** never offers what you wear or hold, metal, magic, named things such as the Chitinward, ammunition, keys, scrolls,
food and drink, gems, quest items or anything the shop won't buy.

Did you play the original games? There O opened the area map, which is on **M** now, and C opened the spells, which are on **U**.

## Saving and loading

**Keep important saves on pages 1–4.** Each page holds ten saves.

1. Outside combat, press **F1**. Choose a numbered page and an empty slot. Give the save a name you'll recognise.
2. To return to it, press **F2**, select the save and click **LOAD**.

Change pages with the page buttons, or with PgUp and PgDn. When you load, these keys skip the empty pages.
**Saves** in the game menu has LOAD too, SAVE when you aren't in a fight, and **RESTART**, which goes back to the title menu for a new game.
The original game shows only page 1. Before you play Wake without the mod, [read about its saves](RAVAGER.md#your-sequel-saves-are-converted).

**In Recompiled** a box opens when a save goes wrong. If the save couldn't be written, make room on the disk and choose **Try again**.
If it came out damaged, choose **Keep older**, so that your earlier save stays, and then save once more.
If that one is damaged too, start the game again and load your last good save.

**Quick saves and autosaves**

- **F5** saves at once. **F9** opens the QUICK page with the newest save selected.
  That can be an autosave, so read its name before you press Enter or LOAD.
  If you have no quick save or autosave yet, nothing opens, and the dice log tells you why. For a numbered save press **F2**.
- The game saves by itself a few seconds after you enter another area. It also saves after a fight, unless the last autosave was
  less than a minute ago.
  If a fight starts as you arrive, the save comes after it. Aboard the skimmer there is no autosave until you land.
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

## Shops

Shops ask less when your leader has a high [Charisma](CHARACTERS.md#ability-scores), so put that character in front. You pay 5% less at CHA 18, and
another 5% less for each point above it. A [festival](#festivals) takes off another 10%. The most that a shop takes off is 40%. In Wake some
shopkeepers also lower the price for people they have a reason to like.

When you sell, you get 60% of an item's price, rounded down, but at least 1 ceramic piece. For a stack you get that for each item in it. A shop keeps the magic items and the Eternal Light Coin that you sell, so
you can buy them back. Anything else you sell is gone.

## The world map

Press **O**, or choose **World map** in the menu. The game pauses while the map shows the places you have been to and the roads you know.
The blue arrow is your party. Dust covers the land you haven't seen, but the great cities have their names from the start.
Shattered Lands has two pages, Draj and the Tablelands, and the buttons or the arrow keys turn them. Wake has only the Tablelands.

**Spoilers:** these two maps show places that you may not have found yet.

![Choosing a destination and travelling](docs/world-map-tour.gif)

![The world map in Wake of the Ravager, with Tyr and the roads from it](docs/world-map-ravager.png)

### Travel by the world map

1. Point at a place you have been to and click it. In Shattered Lands you can choose only places on the Draj page.
   The name turns gold, and the bar below shows the [journey time](#travel-and-waiting) if the option **Travel time** is on.
2. Choose **Travel** to set out along the roads you know. A second click on the place takes the choice back. In the original view you can't turn the page before you do that.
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

<a id="the-grey-isles"></a><a id="the-city-of-draj"></a>The mod adds two places to Shattered Lands. [The Grey Isles and Draj](ISLES-AND-DRAJ.md) tells how to get there.

## Travel and waiting

A journey from one region to the next takes hours of the game's day, and the combat log tells you how many.
**Cure anyone who is [poisoned](PLAYER-GUIDE.md#healing-and-poison) before you set out**, or they die on the way.
Spells can run out in that time, but [PSP](MAGIC.md#psionics) come back, and torches in hand don't burn down.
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

After a rest or a wait, the pointer changes back to Walk, so time goes on.

In Wake you can also pay for a room at an inn. Click the fire in the room with the look pointer, and your rest starts at once.
Read [the volcano warning](RAVAGER.md#the-volcano) before you rest there (story spoilers).

![Rest and wait choices](docs/fire-ring-menu.png)

## Day and night

With **Day and night** on, the light outside follows the clock, warm at dusk and blue at night.
Under a roof it dims at 18:00 and brightens again at 06:00. The place where your leader stands sets the light for the whole view.
With the option off it is always day. If you switch it while you play, the light changes at once,
but the foes of the night and the elves' evenings change only when you start the game again.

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

In both games some foes come only at night, and the elves trade and dance after dark. **Spoilers:** [who comes out at night in Shattered
Lands](PEOPLE.md#who-comes-out-at-night) and [in Wake](RAVAGER.md#tyr-at-night).

## The Merchants' Calendar

Press **C**, or choose **Calendar** in the menu, even in combat. Turn the months with Prev and Next or the left and right arrows.
**Today** or the Home key goes back to today. In DOSBox you may have to click the game's window once when you close the calendar.

Both games begin at 08:00. Shattered Lands starts on 15 Macro in the year of Priest's Defiance.
Wake starts on 15 Octavus of the following year, Wind's Reverence. The combat log and your quick saves show the date,
and the Journal adds the year. Characters grow a year older on their [birthdays](CHARACTERS.md#ages).

A year has 375 days: twelve months of 30 days, and a festival of five days after every fourth month.
A king's age has 77 years.

![The calendar on the first day of Dessalia: the month of Macro with the festival below it, and a list of the year's five festivals](docs/calendar-in-game-sl.png)

### Festivals

Both games have five festivals in a year, and the calendar shows them in gold.
Dessalia, Assalia and Zenalia last five days each. Highest Sun is the first day of the year, and Lowest Sun the middle one.
The first festival comes 16 days after you begin: Dessalia in Shattered Lands, Assalia in Wake.

On a festival day [shops](#shops) take off up to 10% more, the combat log names the festival, and some merchants wish you a happy one. In Shattered Lands the arena
crowd also throws twice as many coins, and there are [prizes to win](PEOPLE.md#festival-prizes) (spoilers).

## Game speed

<a id="speed-presets-by-engine"></a>In DOSBox, choose a speed under **Options → DOSBox**. It takes effect the next time you start the game. Dark Sun Recompiled doesn't use it.
See [system requirements](README.md#suggested-system-requirements).

| Choice | When to use it |
|---|---|
| As the game ships | For the original speed. Walking can be choppy. |
| Faster | For an older computer. You see fewer pictures a second. |
| Fastest (default) | For the whole party at full speed. |

### Steady pace

Leave **Steady pace** on for smooth walking. On a busy map the game then leaves out some pictures instead of slowing down, but never in a fight.
If you change this setting, Recompiled asks to build the game again.

![Same walk at half speed. Steady pace is on at right.](docs/steady-pace.gif)

## How the party looks

Change the race, sex or class on the creation screen to see each [outfit and portrait](OUTFITS.md).
Humans wear the outfit of their active class. Other races have one for each combination of classes, but thri-kreen have a single look.
Elves have pointed ears, and half-elves look different from both humans and elves.

![A human, an elf and a half-elf, man and woman: above as Fighters, below as Preservers](docs/half-elves.png)

What a character wears and holds shows on the figure at once. Thri-kreen show only weapons, shields, torches and lanterns.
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
