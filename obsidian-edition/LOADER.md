# Obsidian Edition: the Loader

The Loader is the mod's window. It starts either game and stays open while you play. Your party is on the left. On the right are the dice log, the journal and the options. To set it up, see [the start page](README.md).

## Contents

- [The Loader's window](#the-loaders-window)
  - [The Characters tab](#the-characters-tab)
  - [The Journal tab](#the-journal-tab)
  - [The dice log](#the-dice-log)
  - [Named saves](#named-saves)
  - [New versions](#new-versions)
- [The Options tab at a glance](#the-options-tab-at-a-glance)
  - [Which options to try first](#which-options-to-try-first)
  - [Settings Restore defaults leaves alone](#settings-restore-defaults-leaves-alone)
- [Accessibility](#accessibility)

## The Loader's window

![The Loader before a game starts: two Play buttons at the top left, the page Start here with both games found below them, and the Dice log, Journal and Options tabs on the right](docs/loader-start.png)

**Start here** shows whether the Loader found both games, and which program will run them. Then click **Play Shattered Lands** or **Play Wake of the Ravager**.

The light at the top tells you how things stand:

- **Amber**: Dark Sun Recompiled is building the game. The line beside the light shows how far it is and the time left. If the build stops, the window of Dark Sun Recompiled says why.
- **Green**: the Loader is connected to the game. If the light stays dark while you play, click **Reconnect**.

The top bar also sets the size of the game window and of the text. **Help** opens this manual. In the Journal, in the dice log while you play, or in a section of Options, it opens at the part about it. **Freeze report** makes a [report](SAVES.md#crash-freeze-and-item-reports) of a game that hangs.

### The Characters tab

**Alt+C** opens this tab. Once a game runs, it has a card for each character: portrait, condition, hit points (HP), psionic strength points (PSP), armour class (AC), ability scores, race, age, classes, movement and armour. Drag the divider to make the portraits larger.

**Show details** opens the full sheet, which stays up to date as you play. Scroll it with the wheel. **Hide details** goes back to the summary. Some of its lines need a word of explanation:

- **Condition**: **New** is a character you haven't played yet. Spells and effects show the rounds or charges they have left.
- **AC**: before the first fight you see the base AC. After it you see the AC the game used last in a fight, with the base beside it.
- **Scores**: `STR 24 (20 without spells)` means a spell has raised Strength from 20 to 24. Changes for race are already in both numbers.
- **THAC0 and attacks**: there is one [THAC0](PLAYER-GUIDE.md#glossary) for each weapon in hand. `5/2` means five attacks in two rounds.
- **Saving throws**: each number is the lowest roll that succeeds.
- **Equipment**: **Carried** means in the pack. Everything else is worn or held.
- **Spells left**: `2nd 3/3` means you can still cast all three of your second-level [spells](MAGIC.md#spell-slots).

The sheet also shows your [kit](KITS.md), [chosen weapons](WEAPON-SPECS.md), experience and birthday. For a thief it shows the thieves' skills, and for a ranger the chances to hide and move silently.

### The Journal tab

**Alt+J** opens the journal. It keeps every conversation with your answers, every reward and every message, by day and area. In the game itself, **Journal** in the [game menu](PLAYING-WITH-THE-MOD.md#the-journal-in-the-game) shows your quests and conversations too.

The journal follows your saves. Load an earlier save and it goes back to that point of the story. If you play on from there, the later save still keeps the journal it had. A new game starts with an empty journal, and so does an older save that has none.

- With **Show** you choose what to see: everything, talk, rewards, rewards and messages, or **Quests**.
- Type a word or a name in **Only entries with** to hide the entries that don't have it. Use **Find** to mark a word in the entries you still see.
- **Save...** writes what you see to a text file. **Open the folder** shows the file that holds the journals of all your games.
- **Keep a journal** turns recording on and off. While it is off, the old entries stay, and you see only this session's conversations.

**Quests.** The unfinished ones come first. A quest shows only once your party has it, so the list gives nothing away. Good deeds that nobody asked for appear when they are done. The list has more than 70 quests and deeds in Shattered Lands and 46 in Wake, but not every small errand. With no game running, you see the quests as the Loader last read them.

**Speakers.** The games show a face but no name. The Loader adds the name where it can tell. Two people who share a face may show as both names, or as a role such as Guard. Text without a face is Narration. To name a speaker yourself, right-click the name, or click **Name speaker...** for the last one who spoke. Leave the name empty to undo it.

### The dice log

**Alt+L** opens the dice log. It shows the game's rolls with what came of each, and a summary after each fight. [The dice log, line by line](DICE-LOG.md) explains how to read it. Three boxes change what you see:

- **Readable layout** puts the result first and the working below it.
- **Show details** adds the sums behind each roll.
- **Show unlabeled rolls** adds the raw numbers of everything else the game rolls.

To find a word here or in the Journal, press **Ctrl+F**, type it and press Enter. Enter or **Next** goes to the next match, Shift+Enter or **Previous** to the one before. Escape clears the search.

The log follows the newest line. Scroll up and it stays where you are. Scroll to the bottom and it follows again. It keeps the last 3,000 lines. **Clear** empties it, so click **Save...** first if you want to keep them.

### Named saves

The games number their save files, so you can't tell them apart in the folder. The Loader keeps a copy of each save you make on pages 1 to 4, under the name you gave it. Quick saves and autosaves aren't copied.

- **To see the copies**, open **Options → Saves** and click **Open Shattered Lands' saves** or **Open Wake of the Ravager's saves**.
- **When you save over a slot**, its old copy moves to **Earlier saves**, with the date in its name. The Loader never deletes a copy, so remove the ones you don't need yourself.
- **To put a save back**, click **Put a save in a slot...** and pick a copy or any other [save of either game](SAVES.md#compatibility-with-older-saves). Then choose the page and slot. If the slot is taken, the Loader asks first and moves its save to **Earlier saves**. It refuses a save that is cut short, and the slot stays as it was.

If a copy fails, because the drive is full for example, the line at the top of the Loader tells you. Without the Loader window, look in `play.log`. See also [saves in Wake](RAVAGER.md#saves-in-the-sequel).

### New versions

A line under the title tells you when a newer version is out. Click **Open its page** to go to the download page. [Updating](SAVES.md#updating) has the steps. The Loader never installs anything by itself. If you use Dark Sun Recompiled, the mod comes with it, and its start screen may show the line instead.

**Stop telling me** hides the line. Turn it back on under **Options → What runs the game**.

## The Options tab at a glance

**Alt+O** opens the **Options** tab. Click a heading to open or close its section: ▸ is closed and ▾ is open. To turn a feature off, clear the box beside
it. For example, open **Saves** and clear **Quick save and quick load**. You can leave **Autosave** on.

![The Options tab with the section Saves open. The box of Quick save and quick load is clear. Autosave is still on](docs/loader-options.png)

- **[Now]** before an option means that it changes the game you are playing.
- **[Next start]** means that you have to start the game again first.

Some options need more than that, and the tables below tell you which. **New characters** counts only for characters you make from then on. **First
visit** counts only in areas where this save hasn't been yet.

The options count in games you start from the Loader or with one of its batch files. In the tables a slash stands between the choices.
**Restore defaults** asks first. Then it sets everything back except [these settings](#settings-restore-defaults-leaves-alone).

### Which options to try first

- **The fights are too hard.** Turn off **Enemies cast their strongest spells**, and **Falling, dying and Raise Dead by the book**.
- **You want the rules of 1993.** Look through **Rules and characters**. [Mod features](FEATURES.md) tells for each change what the game did in 1993 and
  whether you can turn it off.
- **There is too much text over the figures.** Set **Names and numbers over figures** to **in short** or **none**.
- **The game is slow in DOSBox.** Choose **Faster** under **DOSBox: speed, picture and music**.

#### What runs the game

You can choose one of three programs. If you choose none, the Loader takes the first of them that it finds, in this order. If you opened the Loader
from Dark Sun Recompiled, this section is greyed out, because that program runs the games you start there.

| Loader label | Default | Takes effect | More |
|---|---|---|---|
| Dark Sun Recompiled (the default when it is found) | the Loader's first choice. It is in the list only when it is found | next start | [Dark Sun Recompiled](RECOMPILED.md) |
| DOSBox-X (the default when Dark Sun Recompiled isn't found). It comes with the mod on Windows. On Linux and macOS, install it and choose its program below. | the second | next start | [Why DOSBox-X](ENGINES.md#why-dosbox-x) |
| DOSBox 0.74, which comes with the game | the third | next start | [Which engine starts](ENGINES.md#which-engine-starts) |
| Choose the DOSBox-X program... | (a button) |  | the DOSBox-X you installed (2025.01.01 or later): [the two DOSBoxes](ENGINES.md#the-two-dosboxes) |
| Tell me when a new version is out. The Loader asks GitHub for the newest version number each time this window opens, unless Dark Sun Recompiled or its launcher has already told you. It sends nothing about you or your games. | on | at once | [New versions](#new-versions) |

#### In fights

| Loader label | Default | Takes effect | More |
|---|---|---|---|
| The combat log in the game (L on the map shows and hides it): ... results only: what came of each attack and spell / ... in short: each roll, what it needed and the damage / ... in detail, as in the dice log | in short | at once | [Combat log](PLAYING-WITH-THE-MOD.md#the-combat-log-on-the-map) |
| What hurts a monster (the Look box): in a fight, Look at a monster to see its hit points, AC, THAC0 and defenses. Close the box, and a window shows the rest. | on | at once | [Look box](PLAYING-WITH-THE-MOD.md#looking-at-a-monster) |
| Names and numbers over figures: ... none / ... in short: a spell's name, "Miss", and the charges and arrows left. On Dark Sun Recompiled, damage too / ... all: also saving throws ("Slow: saved"), magic resistance, healing, and effects such as "Paralyzed" | all | at once | [Names](PLAYING-WITH-THE-MOD.md#names-over-figures) |
| A red ring on the ground under the enemy chosen with Tab | on | at once | [Choosing an enemy](PLAYING-WITH-THE-MOD.md#choosing-an-enemy-tab-and-enter) |
| The chance to hit: choose an enemy with Tab, and you see what the d20 must show to hit it and your chance. It is in the dice log and at the top of the combat log. | on | at once | [Chance to hit](PLAYER-GUIDE.md#the-chance-shown-before-the-attack) |
| The chance to hit under the pointer: in a fight, point at an enemy, and what the d20 must show and your chance to hit float over it. | on | at once | [Chance to hit](PLAYER-GUIDE.md#the-chance-shown-before-the-attack) |
| Attacks of opportunity before a walk: in a fight, point the walk arrow at a square to see how many attacks of opportunity you would face if you walked there. The number floats over the party member whose turn it is. | on | at once | [Moving in a fight](PLAYER-GUIDE.md#moving-in-a-fight) |
| F10 takes a whole move back: the party member can walk again, even after the last step. In the original game, F10 then puts them back but they can't walk any more. | on | at once | [Moving in a fight](PLAYER-GUIDE.md#moving-in-a-fight) |

Two things have a key and no box: **R** shows or hides [the squares you can reach](PLAYER-GUIDE.md#moving-in-a-fight) in a fight, and **Alt** shows [what
can be used](PLAYING-WITH-THE-MOD.md#showing-what-can-be-used-alt) while you hold it.

#### On the map

| Loader label | Default | Takes effect | More |
|---|---|---|---|
| Day and night: outdoor colors follow the clock, rooms dim at night, and carried lights and fires light the map | on | at once (which wandering foes come at which hour: next start) | [Day and night](PLAYING-WITH-THE-MOD.md#day-and-night) |
| Steady pace: the party walks at full speed on a busy map, because the game leaves out some pictures instead of slowing down | on | next start | [Steady pace](PLAYING-WITH-THE-MOD.md#steady-pace) |

#### Rules and characters

*Spoilers: from here on, the names of some options give away people, places and events in both games.*

| Loader label | Default | Takes effect | More |
|---|---|---|---|
| Hit dice: the better of two. Every character rolls each hit die twice and keeps the better one, at creation and at every level that brings one. | on | at once | [Hit points](CHARACTERS.md#hit-points) |
| Half-giants' two-handed weapons: a half-giant can hold one in one hand, and a shield or a light weapon in the other. Cahulaks still take both hands. | on | at once | [Races](CHARACTERS.md#races) |
| Helms make AC 1 better (in the original game they do nothing) | on | at once | [Armour](PLAYER-GUIDE.md#armour) |
| Kits: each class has three, and some multiclass characters have kits too. A character can have one. Each kit gives something and costs something. Choose it on the KIT page when you create a character. A human without a kit can choose one after DUAL. | on | at once for the kits in play. You choose one for a new character, or after a human's DUAL | [Kits](KITS.md) |
| Travel time: going from one region to another takes hours of the game's day. It is two to six hours across the desert, and ten days with the caravan to the Jann. | on | at once | [Travel and waiting](PLAYING-WITH-THE-MOD.md#travel-and-waiting) |
| Fuller starting gear: new characters, and the ready-made party, also get the melee weapon, missile weapon and leather armor that they lack, if their class may use them. Thri-kreen get nothing more. | on | new characters (the ready-made party: in a new game) | [Starting gear](CHARACTERS.md#starting-gear) |
| Enemies cast their strongest spells. The original games never let them. In Shattered Lands, druids cast Flame Strike. In Wake of the Ravager, strong wizards cast Chain Lightning, high templars cast Blade Barrier and Firestorm, and the Lord Warrior casts spells up to Meteor Swarm. | on | at once. In Wake of the Ravager, it starts with the next spell an enemy picks. In Shattered Lands, an enemy that has already had a turn changes in its next fight | [Strongest spells](FEATURES.md#the-enemies-strongest-spells) |
| Falling, dying and Raise Dead by the book: a party member at 0 hit points or below bleeds, and loses one more each round. At -10 they die, unless they are healed or a companion tends them first. Raise Dead can fail, and the chance depends on CON. | on | at once | [Falling and dying](PLAYER-GUIDE.md#falling-dying-and-raising-the-dead) |
| Species enemies: each ranger picks one kind of foe for life and has +4 to hit it. If the choice opens after you load a game, click EXIT twice to put it off until the next load. | on | at once | [Species enemies](CHARACTERS.md#species-enemies) |
| Proficiencies: gladiators, rangers, psionicists, thieves and fighters gain them as they level up. The dice for them are rolled in fights and after a rest. | on | at once | [Proficiencies](CHARACTERS.md#proficiencies) |

#### New content

| Loader label | Default | Takes effect | More |
|---|---|---|---|
| New spells: six for wizards (Cat's Grace, Erdlu Claw, Fogbolt, Reflected Image, Spook and Friends) and ten 6th-level priest spells (Heal, Harm, Blade Barrier...). Wake of the Ravager also gets Mislead (6th level), nine wizard spells of 8th and 9th level, and four cleric spells of 9th and 10th level. | on | at once. If Wake of the Ravager was started with them off, they come with its next start | [The mod's new spells](MAGIC.md#the-mods-new-spells) |
| Celgor, the defiler of the arena's opening show, is a fairer match for the rampager. If he wins, he sells scrolls in the slave pens. | on | first visit (the arena's opening show in a new game; the slave pens) | [Celgor](PEOPLE.md#celgor) (spoilers) |
| Semyon moves to the slave pens after he leaves the arena, and he can join you when you break out with Scar | on | first visit (the slave pens) | [Semyon](PEOPLE.md#semyon) (spoilers) |
| The cooked vulture: Dinos cooks it for the party, which gives XP and a full rest | on | next start | [The cooked vulture](PEOPLE.md#the-cooked-vulture) (spoilers) |
| Defilers' scrolls: each defiler in a fight has a 1 in 20 chance to carry a random preserver spell. In Shattered Lands it is on a scroll, and in Wake in a spellbook. It drops where the defiler dies. | on | at once | [The mod's new items](ITEMS.md#defilers-scrolls) (spoilers) |
| New items, magical and mundane: the game's people, shops and chests have new weapons, armor and other gear. The champions' arena bout after Scar's death comes with them. | on | first visit (each item's area). Wake's shops also get theirs in an older save | [The mod's new items](ITEMS.md#the-mods-new-items) (spoilers) and [the mod's gear in the sequel](RAVAGER.md#the-mods-gear-in-the-sequel) |

#### DOSBox: speed, picture and music

Dark Sun Recompiled uses none of these. They are greyed out if you opened the Loader from it.

| Loader label | Default | Takes effect | More |
|---|---|---|---|
| As the game ships (walking can be choppy with shadows and dust) / Faster: for an older PC (fewer pictures a second with the whole party in view) / Fastest: the whole party walks at full speed, nearly every picture shown (the default) | Fastest | next start | [Game speed](PLAYING-WITH-THE-MOD.md#game-speed) |
| Plain: every pixel of the game as a block (the default) / Scanlines: a black line under each row of the picture, as on an old monitor / TV: a dimmed line under each row of the picture, softer than scanlines / Sharp: the pixels keep hard edges at any size (this uses DOSBox's OpenGL) | Plain | next start | [Picture](ENGINES.md#the-picture) |
| Music device | Windows' default | next start | [Music](ENGINES.md#the-music-device) |
| Choose a soundfont file... | (a button) |  | DOSBox-X only; **No soundfont** forgets it: [Why DOSBox-X](ENGINES.md#why-dosbox-x) |

#### Dark Sun Recompiled: wide view and music

| Loader label | Default | Takes effect | More |
|---|---|---|---|
| Wide view: shows more of the map, in a 16:9 window. When it is off, you see only the original 4:3 picture. | on. When it is off, the next nine settings are greyed out | next start | [Recompiled](RECOMPILED.md#its-options) |
| Smooth scrolling: the wide map glides between the game's scroll steps | on | next start | [Recompiled](RECOMPILED.md#its-options) |
| Full color light: night, rooms, torches and lanterns in more than the game's 256 colors. At night lights also reach farther than in DOSBox, and whoever stands in one is easier to hit, friend or foe. | on. When it is off, the next four settings are greyed out | next start | [Recompiled](RECOMPILED.md#its-options) |
| Lighter map in Wake of the Ravager: ground, walls and objects closer to Shattered Lands (needs Full color light) | on | next start (of the sequel) | [Recompiled](RECOMPILED.md#its-options) |
| Richer map colors: glowing lava and fires, deeper water, taller cliffs, varied sand and stone (needs Full color light) | on | next start | [Recompiled](RECOMPILED.md#its-options) |
| Moving shadows: outdoors, they follow the sun by day and a moon by night (needs Full color light, and Day and night) | on | next start | [Recompiled](RECOMPILED.md#its-options) |
| Lifelike light: walls, people and objects stop it, uneven ground catches it, and lava glows. At night, a wall keeps whoever stands behind it in the dark (needs Full color light, and Richer map colors) | on | next start | [Recompiled](RECOMPILED.md#its-options) |
| HD-2D view, by ElWardoLoco: walls and trees stand up in 3D, and you see the map from an angle. F7 changes the angle. The first start with it takes up to two minutes longer. | off | next start | [Recompiled](RECOMPILED.md#its-options) |
| Map zoom at the start | the last one used | next start | 2x, 3x, 4x or 5x: [Recompiled](RECOMPILED.md#its-options) |
| Wake of the Ravager's map edge | every frame | next start (of the sequel) | [Recompiled](RECOMPILED.md#its-options) |
| Show FPS: shows the frames per second in the corner of the picture. F12 turns it on or off while you play. | off | next start | [Recompiled](RECOMPILED.md#its-options) |
| Stereo sound: you hear attacks and spells from their side of the picture. Those farther away are quieter. | on | next start | [Recompiled](RECOMPILED.md#its-options) |
| Underground echo: sounds echo a little in caves, tunnels and sewers | on | next start | [Recompiled](RECOMPILED.md#its-options) |
| MT-32 ROMs | none (then the `mt32roms=` line of the program's `dsun.ini` decides) | next start | **Choose a folder...**, **No ROMs**: [Recompiled](RECOMPILED.md#its-options) |
| GUS patches | none (then the `guspatches=` line of the program's `dsun.ini` decides). This is for Shattered Lands only, because Wake of the Ravager's music is on its CD | next start | **Choose a folder...**, **Choose a .cfg file...**, **No patches**: [Recompiled](RECOMPILED.md#its-options) |
| Full log: writes every line to dsun.log, for a bug report. The file grows large. | off | next start | [Recompiled](RECOMPILED.md#its-options) |

[The Recompiled page](RECOMPILED.md#its-options) tells what each option does and which music plays. The troubleshooting page tells [where `dsun.log`
is](SAVES.md#dsun-log).

#### Wake of the Ravager

| Loader label | Default | Takes effect | More |
|---|---|---|---|
| Choose its folder... | the Loader looks for it by itself | next start | The Loader refuses a folder without Wake of the Ravager's RESOURCE.GFF. A line above the button says whether Wake can start from there, or only its pictures can be used. If the folder isn't found, the Loader asks for it when you start either game: [Requirements](README.md#requirements) |
| Shattered Lands' screens and icons in Wake of the Ravager: the USE screen, the inventory, the menus, and the spell and psionic icons | on | next start (of the sequel) | [Shattered Lands' look](RAVAGER.md#shattered-lands-look-in-the-sequel) |
| Take the party to Wake of the Ravager... | (a button) |  | [Taking the party](RAVAGER.md#taking-the-party-to-wake-of-the-ravager) |

#### Saves

| Loader label | Default | Takes effect | More |
|---|---|---|---|
| Quick save and quick load: on the map, F5 saves at once and F9 opens the load window. Both use the QUICK page. They work in Wake of the Ravager too, where F5 is otherwise the key for sound effects. | on | at once | [Saving and loading](PLAYING-WITH-THE-MOD.md#saving-and-loading) |
| Autosave: the game saves by itself on the QUICK page when you enter another area and after a fight. A fight that ends within a minute of the last autosave isn't saved. | on | at once | [Saving and loading](PLAYING-WITH-THE-MOD.md#saving-and-loading) |
| Open Shattered Lands' saves | (a button) |  | the Named saves folder: [Named saves](#named-saves) |
| Open Wake of the Ravager's saves | (a button) |  | the Named saves (Wake of the Ravager) folder: [Saves in the sequel](RAVAGER.md#saves-in-the-sequel) |
| Put a save in a slot... | (a button) |  | [Named saves](#named-saves) |

#### For developers

| Loader label | Default | Takes effect | More |
|---|---|---|---|
| Show the tabs for mapping the game's memory (All fields and Memory tools) | off | at once | You don't need them to play |

### Settings Restore defaults leaves alone

**Restore defaults** puts the options back. It leaves these alone, and the Loader remembers them:

- **The size of the game window**, at the top of the window. It is Triple (960x720) at first, or Wide (1280x720) with Dark Sun Recompiled. A new size
  counts from the next start.
- **The folders and programs you have shown it**: the two games, Dark Sun Recompiled, DOSBox-X, the soundfont, the MT-32 ROMs and the GUS patches.
- **On the game's map**: whether the combat log (**L**) and the squares in reach (**R**) show, and the log's size (**-** and **+**).
- **In the Journal**: the names you gave to speakers, and **Keep a journal**.
- **In the Loader**: **Readable layout**, which sections of Options are open, and the tabs for developers.

**Restore defaults** does forget which engine you chose. The next start then takes [the first that it finds](ENGINES.md#which-engine-starts).

The Loader doesn't remember the text size and the two boxes **Show details** and **Show unlabeled rolls**. They start as they were at first each time
you open it.

## Accessibility

- **Larger text**: **A+** and **A−**, or **Ctrl +** and **Ctrl -**, change the Loader's text, up to 2.5 times. **Ctrl 0** resets it. If a log has too little room left, its search box and filters fold away under one button. Click it to see them. If the messages in the game are too small, read them in the dice log. Results are always in words too, not only in colour.
- **Keys instead of the mouse**: **Tab** and **Shift+Tab** move the yellow outline from one control to the next, and Options scrolls to it. Arrow keys and Page Up and Page Down scroll. **Space** or **Enter** opens a section of Options.
- **Tabs**: **Ctrl+Tab** changes tabs. **Alt+C** opens Characters, **Alt+L** the Dice log, **Alt+J** the Journal and **Alt+O** Options. If the developer tabs show, **Alt+M** opens Memory tools and **Alt+A** All fields.
- **In combat**, [**Tab** chooses an enemy and **Enter** attacks](PLAYING-WITH-THE-MOD.md#choosing-an-enemy-tab-and-enter).
- **Screen readers** can have trouble with the Loader's window. **Save...** writes either log to a text file. On Windows you can also run `py -3-64 -m dsloader dicelog` in the Loader's folder to read the rolls and conversations in a terminal.
