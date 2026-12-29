# Obsidian Edition: the Loader

The Loader is the mod's own window. It starts either game and stays open while you play. Your party is on the left. The rolls, the conversations and the settings are on the right. To set it up, see [the start page](README.md).

## Contents

- [The Loader's window](#the-loaders-window)
  - [New versions](#new-versions)
  - [The Characters tab](#the-characters-tab)
  - [The Journal tab](#the-journal-tab)
  - [The dice log](#the-dice-log)
  - [Named saves](#named-saves)
- [The Options tab at a glance](#the-options-tab-at-a-glance)
  - [Settings Restore defaults leaves alone](#settings-restore-defaults-leaves-alone)
- [Accessibility](#accessibility)

## The Loader's window

**Start here** shows whether the Loader found both games, and which program will run them. Then click **Play Shattered Lands** or **Play Wake of the Ravager**.

The light at the top tells you how things stand:

- **Amber**: Dark Sun Recompiled is building the game. The line beside the light shows how far it is and the time left. If the build stops, its own window says why.
- **Green**: the Loader is connected to the game. If the light stays dark while you play, click **Reconnect**.

The top bar also sets the size of the game window and of the text. **Help** opens this manual, and **Freeze report** makes a [report](README.md#crash-freeze-and-item-reports) of a game that hangs.

**Alt+O** opens the **Options** tab. Click a heading to open or close its section: ▸ is closed and ▾ is open. The Loader remembers which ones you left open. The section **For developers** can show two more tabs, All fields and Memory tools. You don't need them to play.

### New versions

A line under the title tells you when a newer version is out. **Open its page** opens the download page, and [updating](README.md#updating) has the steps. The Loader never installs anything by itself. If you use Dark Sun Recompiled, the mod comes with it, and its own start screen may show the line instead.

**Stop telling me** hides the line. Turn it back on under **Options → What runs the game**.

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

The sheet also has your [kit](KITS.md), weapon ranks, experience and birthday, a thief's skills, and a ranger's chances to hide and move silently.

### The Journal tab

**Alt+J** opens the journal. It keeps every conversation with your answers, every reward and every message, by day and area. In the game itself, **Journal** in the [game menu](PLAYING-WITH-THE-MOD.md#the-journal-in-the-game) shows your quests and conversations too.

The journal follows your saves. Load an earlier save and it goes back to that point of the story. If you play on from there, the later save still keeps its own journal. A new game starts an empty one, and so does an older save that has none.

- **Show** chooses what you see: everything, talk, rewards, rewards and messages, or **Quests**.
- **Only entries with** shows only the entries that have your word or name in them. **Find** marks a word in what is left.
- **Save...** writes what you see to a text file. **Open the folder** shows the file that holds the journals of all your games.
- **Keep a journal** turns recording on and off. While it is off, the old entries stay, and you see only this session's conversations.

**Quests.** The unfinished ones come first. A quest shows only once your party has it, so the list gives nothing away. Good deeds that nobody asked for appear when they are done. The list has more than 70 quests and deeds in Shattered Lands and [43 in Wake](RAVAGER.md#the-mod-in-the-sequel), but not every small errand. With no game running, you see the quests as the Loader last read them.

**Speakers.** The games show a face but no name. The Loader adds the name where it can tell. Two people who share a face may show as both names, or as a role such as Guard. Text without a face is Narration. To name a speaker yourself, right-click the name, or click **Name speaker...** for the last one who spoke. Leave the name empty to undo it.

[Journal developer notes](https://github.com/daaki85/darksun-obsidian-edition/blob/obsidian-edition/obsidian-edition/DEVELOPMENT-SCREENS.md#the-journal-tab).

### The dice log

**Alt+L** opens the dice log. It shows every roll of the game with what came of it, and a summary after each fight. [The dice log, line by line](DICE-LOG.md) explains how to read it. Three boxes change what you see:

- **Readable layout** puts the result first and the working below it.
- **Show details** adds the sums behind each roll.
- **Show unlabelled rolls** adds the raw numbers of everything else the game rolls.

To find a word here or in the Journal, press **Ctrl+F**, type it and press Enter. Enter or **Next** goes to the next match, Shift+Enter or **Previous** to the one before. Escape clears the search.

The log follows the newest line. Scroll up and it stays where you are. Scroll to the bottom and it follows again. It keeps the last 3,000 lines. **Clear** empties it, so click **Save...** first if you want to keep them.

### Named saves

The games number their save files, so you can't tell them apart in the folder. The Loader keeps a copy of each save you make on pages 1 to 4, under the name you gave it. Quick saves and autosaves aren't copied.

- **To see the copies**, open **Options → Saves** and click **Open the folder**. Each game has a folder of its own.
- **When you save over a slot**, its old copy moves to **Earlier saves**, with the date in its name. The Loader never deletes a copy, so remove the ones you don't need yourself.
- **To put a save back**, click **Put a save in a slot...** and pick a copy or any other [save of either game](README.md#compatibility-with-older-saves). Then choose the page and slot. If the slot is taken, the Loader asks first and moves its save to **Earlier saves**. It refuses a save that is cut short, and the slot stays as it was.

If a copy fails, because the drive is full for example, the line at the top of the Loader tells you. Without the Loader window, look in `play.log`. See also [saves in Wake](RAVAGER.md#saves-in-the-sequel).

## The Options tab at a glance

To turn a feature off, press **Alt+O** in the Loader. Click a heading to open it, then clear the box beside the feature.
For example, open **Saves** and clear **Quick save and quick load**. You can leave **Autosave** on.

The options count when you start a game from the Loader or with one of its batch files. In the tables below, a slash stands between the choices.
**Restore defaults** asks first, and then sets everything back but [these settings](#settings-restore-defaults-leaves-alone).

**Takes effect** tells when a change shows:

- **At once**: in the game you are playing.
- **Next start**: when you start the game again.
- **New characters**: only in characters that you make from then on.
- **First visit**: after the next start, in areas that this save hasn't been to yet.

Some features are [always on](FEATURES.md#always-on), even if you had switched them off in an older version.

**What runs the game (from the next start)**. In a Loader window opened from Dark Sun Recompiled it is greyed out: that
program runs the games started there.

| Loader label | Default | Takes effect | More |
|---|---|---|---|
| Dark Sun Recompiled (the default when it is found) / DOSBox-X (the default when there is no Recompiled: it comes with the mod on Windows; elsewhere choose your own below) / DOSBox 0.74, which comes with the game | none chosen: Dark Sun Recompiled when it is found (only then is it in the list), else DOSBox-X when there is one, else GOG's DOSBox | next start | [Engine](ENGINES.md); [which engine starts](ENGINES.md#which-engine-starts) |
| Choose the DOSBox-X program... | (a button) |  | your own DOSBox-X (2025.01.01 or later): [Engine](ENGINES.md) |
| Tell me when a new version is out: the Loader asks GitHub for its number each time this window opens, and sends nothing about you | on | at once | [New versions](#new-versions) |

**In fights**

| Loader label | Default | Takes effect | More |
|---|---|---|---|
| The combat log in the game (L on the map shows and hides it): ... at the least: what came of each attack and spell / ... in short: each roll, what it needed and the damage / ... in detail, as in the log | in short | at once | [Combat log](FEATURES.md#the-combat-log-in-the-game) |
| What hurts a monster (the Look box): Look at one in a fight for its hit points, AC, THAC0 and defences; closing the box shows the rest in a window | on | at once | [Look box](FEATURES.md#what-hurts-a-monster-the-look-box) |
| Names over figures: a spell's name over its caster, "Miss" over whoever an attack missed, a used charge ("Armor: 7 left") over its owner, and the arrows left over a party archer after each shot | on | at once | [Names](FEATURES.md#names-over-figures) |
| A red ring on the ground under the enemy chosen with Tab | on | at once | [Rings](FEATURES.md#choosing-an-enemy-tab-enter-and-the-rings) |
| The chance to hit: with an enemy chosen with Tab, what the d20 must show to hit it and the chance, in the dice log and the combat log's header | on | at once | [Chance to hit](FEATURES.md#the-chance-to-hit-before-the-swing) |
| The chance to hit under the pointer: in a fight, with the pointer over an enemy, what the d20 must show and the chance float over it | on | at once | [Chance to hit](FEATURES.md#the-chance-to-hit-before-the-swing) |
| Attacks of opportunity before a walk: in a fight, with the walk arrow on a square, how many attacks of opportunity the walk there draws floats over the party member whose turn it is | on | at once | [Attacks of opportunity](FEATURES.md#attacks-of-opportunity) |
| F10 takes a whole move back: after the last step too, the party member can walk again (the game's F10 puts it back but lets it walk no more) | on | at once | [F10](FEATURES.md#f10-takes-a-whole-move-back) |

The [squares in reach](FEATURES.md#squares-in-reach) (**R** in a fight) and [showing what can be used](FEATURES.md#showing-what-can-be-used-alt)
(**Alt** on the map) have no box: each shows only while its key asks for it.

**On the map**

| Loader label | Default | Takes effect | More |
|---|---|---|---|
| Day and night: outdoor colours follow the clock, rooms dim at night, and carried lights and fires light the map | on | at once (the wandering foes by the hour: next start) | [Day and night](FEATURES.md#day-and-night) |
| Steady pace: walking at full speed on the map whatever is drawn (a picture skipped rather than the party slowed), from the next start | on | next start | [Game speed](FEATURES.md#game-speed) |

**Rules and characters**

| Loader label | Default | Takes effect | More |
|---|---|---|---|
| Hit dice: the better of two, each die rolled twice at creation and at every level (every character) | on | at once | [Hit dice](FEATURES.md#hit-dice-the-better-of-two) |
| Half-giants' two-handed weapons: a half-giant wields one in one hand, a shield or a light weapon in the other | on | at once | [Half-giants](FEATURES.md#half-giants-two-handed-weapons) |
| Falling, dying and Raise Dead by the book: a member at 0 hit points or below bleeds, losing one more each round, and dies at -10 unless healed or tended by a companion; Raise Dead can fail, by CON | on | at once | [Bleeding and Raise Dead](FEATURES.md#bleeding-and-raise-dead) |
| Species enemies: each ranger picks one kind of foe for life and has +4 to hit it | on | at once | [Species enemies](CHARACTERS.md#species-enemies) |
| Helms give AC 1 (the game's helms give none) | on | at once | [Helms](FEATURES.md#helms-give-ac-1) |
| Kits: three for each class and some for multiclass characters, one a character, each giving something and costing something (chosen on the creation panel's KIT page, or after DUAL by a human with none) | on | new characters, and a human's DUAL | [Kits](FEATURES.md#kits); [every kit](KITS.md) |
| Travel time: the way from one region to another takes hours of the game's day (two to six across the desert, ten days with the caravan to the Jann) | on | at once | [Travel time and waiting](FEATURES.md#travel-time-and-waiting) |
| Fuller starting gear: new characters (and the game's own party) also get a weapon they can use, a sling, and leather armour where they may wear it | on | new characters (the game's own party: in a new game) | [Starting gear](FEATURES.md#fuller-starting-gear) |
| Enemies cast their strongest spells, which the game never let them: in Shattered Lands druids cast Flame Strike; in Wake of the Ravager strong wizards cast Chain Lightning, high templars Blade Barrier and Firestorm, and the Lord Warrior spells up to Meteor Swarm | on | at once in Wake of the Ravager, from the next spell a caster picks; in Shattered Lands a caster that has already had a turn changes in its next fight | [Strongest spells](FEATURES.md#the-enemies-strongest-spells) |

**New content** (the tab's note: "People, a quest, an arena bout and items:
from the next start, in places not yet visited. What a saved game already has
(people met, items given) stays in it. The new spells and defilers' scrolls: at
once; in Wake of the Ravager the new spells from its next start.")

*Mild spoilers: these rows name people and events of Shattered Lands.*

| Loader label | Default | Takes effect | More |
|---|---|---|---|
| New spells: six for wizards (Cat's Grace, Erdlu Claw, Fogbolt, Reflected Image, Spook and Friends) and ten 6th-level priest spells (Heal, Harm, Blade Barrier...); in Wake of the Ravager also nine 8th and 9th-level wizard spells and four 9th and 10th-level cleric spells | on | at once (Wake of the Ravager: next start) | [Wizard](FEATURES.md#new-wizard-spells), [priest](FEATURES.md#6th-level-priest-spells), [Ravager](FEATURES.md#nine-high-level-wizard-spells-wake-of-the-ravager) and [cleric](MAGIC.md#other-high-spells-in-wake) spells |
| Celgor, the defiler of the arena's opening show: a fairer match for the rampager, and the slave pens' scroll seller if he wins | on | first visit (the arena's opening show in a new game; the slave pens) | [Celgor](FEATURES.md#celgor) (spoilers) |
| Semyon in the slave pens after he leaves the arena, and breaking out with Scar | on | first visit (the slave pens) | [Semyon](FEATURES.md#semyon) (spoilers) |
| The cooked vulture: Dinos cooks it for the party (XP and a full rest) | on | next start | [Vulture](FEATURES.md#the-cooked-vulture) (spoilers) |
| Defilers' scrolls: a defiler in a fight carries a scroll of a random preserver spell one time in 20, dropped where it dies | on | at once | [Scrolls](FEATURES.md#defilers-scrolls) (spoilers) |
| New items, magical and mundane: weapons, armour and other gear on the game's people, in its shops and chests, and the champions' arena bout after Scar's death | on | first visit (each item's area) | [New items](FEATURES.md#new-items) (spoilers), [player guide](PLAYER-GUIDE.md#new-items) and [Wake's starting weapons](WEAPON-SPECS.md#in-wake-of-the-ravager) |

**DOSBox: speed, picture and music (from the next start)**. Dark Sun Recompiled uses none of these, so in a
Loader window opened from it they are greyed out.

| Loader label | Default | Takes effect | More |
|---|---|---|---|
| As the game ships (walking can be choppy with shadows and dust) / Faster: for an older PC (fewer pictures a second with the whole party in view) / Fastest: the whole party walks at full speed, nearly every picture shown (the default) | Fastest | next start | [Game speed](FEATURES.md#game-speed) |
| Plain: every pixel of the game as a block (the default) / Scanlines: a black line under each row of the picture, as on an old monitor / TV: a dimmed line under each row of the picture, softer than scanlines / Sharp: hard-edged pixels at any size, the stretching left unsmoothed (DOSBox's OpenGL) | Plain | next start | [Picture](ENGINES.md#the-picture) |
| Music device | Windows' default | next start | [Music](ENGINES.md#the-music-device) |
| Choose a soundfont file... | (a button) |  | DOSBox-X only; **No soundfont** forgets it: [Why DOSBox-X](ENGINES.md#why-dosbox-x) |

**Dark Sun Recompiled: wide view and music (from the next start)**

| Loader label | Default | Takes effect | More |
|---|---|---|---|
| Wide view: the map around the game's own view, in a 16:9 window (off: the game's own 4:3 picture throughout) | on (off: Smooth scrolling, Full color light, the lighter map, the richer colors, the zoom and the map edge greyed out) | next start | [Recompiled](RECOMPILED.md#its-switches-on-the-options-tab) |
| Smooth scrolling: the wide map glides between the game's scroll steps | on | next start | [Recompiled](RECOMPILED.md#its-switches-on-the-options-tab) |
| Full color light: night, rooms, torches and lanterns in more than the game's 256 colors | on | next start | [Recompiled](RECOMPILED.md#its-switches-on-the-options-tab) |
| Lighter map in Wake of the Ravager: ground, walls and objects closer to Shattered Lands | on | next start (of the sequel) | [Recompiled](RECOMPILED.md#its-switches-on-the-options-tab) |
| Richer map colors: glowing lava and fires, deeper water, taller cliffs, varied sand and stone (with full color light) | on | next start | [Recompiled](RECOMPILED.md#its-switches-on-the-options-tab) |
| Map zoom at the start | the last one used | next start | 2x, 3x, 4x or 5x: [Recompiled](RECOMPILED.md#its-switches-on-the-options-tab) |
| Wake of the Ravager's map edge | every frame | next start (of the sequel) | [Recompiled](RECOMPILED.md#its-switches-on-the-options-tab) |
| Show FPS: the frames a second in the picture's corner (F12 while playing) | off | next start | [Recompiled](RECOMPILED.md#its-switches-on-the-options-tab) |
| MT-32 ROMs | none (the program's own `dsun.ini`, `mt32roms=`, decides) | next start | **Choose a folder...**, **No ROMs**: [Recompiled](RECOMPILED.md#its-switches-on-the-options-tab) |
| GUS patches | none (the program's own `dsun.ini`, `guspatches=`, decides), for Shattered Lands only: Wake of the Ravager's music is CD audio | next start | **Choose a folder...**, **Choose a .cfg file...**, **No patches**: [Recompiled](RECOMPILED.md#its-switches-on-the-options-tab) |
| Full log: every line in dsun.log, none left out, for a bug report (the log grows large) | off | next start | [Recompiled](RECOMPILED.md#its-switches-on-the-options-tab) |

What each does, what a switch left at its default means and which music plays: [its
switches](RECOMPILED.md#its-switches-on-the-options-tab). On Windows `dsun.log` is beside `dsun.exe`
(in the `TEMP` folder if that folder can't be written), and the run before is kept as
`dsun-previous.log`. On Linux the program writes those lines to its standard error: the terminal the
Loader was started from.

**Wake of the Ravager** and **Saves**

| Loader label | Default | Takes effect | More |
|---|---|---|---|
| Choose its folder... | found by itself where it can be | next start | a folder with no Wake of the Ravager RESOURCE.GFF in it is refused; the line under the button says whether the sequel can be started from there or only its pictures used. Not found, a start of either game asks for it: [Requirements](README.md#requirements) |
| Shattered Lands' screens and icons in Wake of the Ravager (the USE screen, the inventory, the menus and the spell and psionic icons, from its next start) | on | next start (of the sequel) | [Shattered Lands' look](RAVAGER.md#shattered-lands-look-in-the-sequel) |
| Take the party to Wake of the Ravager... | (a button) |  | [Taking the party](RAVAGER.md#taking-the-party-to-wake-of-the-ravager) |
| Quick save and quick load: on the map, F5 saves at once on the QUICK page of the save window, and F9 opens the load window there (in Wake of the Ravager too, where F5 is otherwise the sound effects' key) | on | at once | [Quick save](FEATURES.md#quick-save-quick-load-and-autosave) |
| Autosave: on coming into another area and after a fight, on the QUICK page of the save window | on | at once | [Autosave](FEATURES.md#quick-save-quick-load-and-autosave) |
| Open the folder | (a button) |  | the Named saves folder: [Named saves](#named-saves) |
| Wake of the Ravager's | (a button) |  | the sequel's: [Saves in the sequel](RAVAGER.md#saves-in-the-sequel) |
| Put a save in a slot... | (a button) |  | [Named saves](#named-saves) |

**For developers**

| Loader label | Default | Takes effect | More |
|---|---|---|---|
| Show the tabs for mapping the game's memory (All fields and Memory tools) | off | at once | remembered on its own: **Restore defaults** leaves it ([the window](#the-loaders-window)) |

### Settings Restore defaults leaves alone

**Restore defaults** leaves these as they are: the Loader's settings outside the Options tab, and those
on it listed here.

| Setting | Where | Default | Kept |
|---|---|---|---|
| **Game window**: Single (320x240), Double (640x480), Triple (960x720), Quadruple (1280x960) or Full screen; with Dark Sun Recompiled as the engine, Wide (960x540, 1280x720, 1600x900, 1920x1080, 2560x1440: those that fit the screen) or Full screen | the top of the window | Triple (960x720); Wide (1280x720) | remembered (`settings.json`); counts from the next start |
| **Text size**: **A+** and **A-** (or Ctrl +, Ctrl - and Ctrl 0), up to 2.5 times | the top of the window | normal | for this session: the Loader opens at the normal size |
| **Readable layout** | above the dice log | on | remembered (`settings.json`) |
| **Show details (the sums behind each roll)** | above the dice log | on | for this session |
| **Show unlabelled rolls** | above the dice log | off | for this session |
| **The game folder** | asked for at the first **Play Shattered Lands** when it isn't in GOG's usual folders, or `--game-dir` ([troubleshooting](README.md#troubleshooting)) | found in GOG's usual folders | remembered (`settings.json`) |
| **Dark Sun Recompiled or DOSBox** | found in or beside this folder, or `--recompiled` and `--dosbox` ([Dark Sun Recompiled](RECOMPILED.md)) | Recompiled when it is found and no engine is chosen on the Options tab; else the Options tab's engine | looked for at each start; a choice made with `--recompiled` or `--dosbox` remembered (`settings.json`) |
| **The DOSBox-X program** and **the soundfont file** | the Options tab (**Choose the DOSBox-X program...**, **Choose a soundfont file...**: [the engine](ENGINES.md)) | none | remembered (`settings.json`); **Restore defaults** takes the engine chosen away (then Dark Sun Recompiled when it is found and `--dosbox` hasn't set it aside, else DOSBox-X when there is one, else GOG's DOSBox) and leaves these two |
| **The combat log's panel**: shown or hidden (**L**), and its size (**-** and **+**) | on the game's map ([the combat log](FEATURES.md#the-combat-log-in-the-game)) | shown, seven lines | remembered (`settings.json`) |
| **The squares in reach**: shown or hidden (**R**) | on the game's map, in a fight ([squares in reach](FEATURES.md#squares-in-reach)) | hidden | remembered (`settings.json`) |
| **Wake of the Ravager's folder** | the Options tab (**Choose its folder...**) | found by itself where it can be | remembered (`settings.json`) |
| **MT-32 ROMs** and **GUS patches** | the Options tab's **Dark Sun Recompiled** section (**No ROMs** and **No patches** take them away) | none | remembered (`settings.json`) |
| **Speakers' names** | the Journal tab (**Name speaker...**, or a right-click on a name) | learned from the talk | remembered (`settings.json`) |
| **Which Options sections are open** | the Options tab (a section's header) | all closed | remembered (`settings.json`) |
| **For developers**: the All fields and Memory tools tabs shown | the Options tab, its last section | off (hidden) | remembered (`settings.json`) |
| **Keep a journal** | the Journal tab | on | remembered (`settings.json`) |

What each does: [the Loader's window](#the-loaders-window) and [the dice
log](#the-dice-log).

## Accessibility

- **Larger text**: **A+** and **A−**, or **Ctrl +** and **Ctrl -**, change the Loader's text, up to 2.5 times. **Ctrl 0** resets it. If the game's own messages are too small, read them in the dice log. Results are always in words too, not only in colour.
- **Keys instead of the mouse**: **Tab** and **Shift+Tab** move the yellow outline from one control to the next. Arrow keys and Page Up and Page Down scroll. **Space** or **Enter** opens a section of Options.
- **Tabs**: **Ctrl+Tab** changes tabs. **Alt+C** opens Characters, **Alt+L** the Dice log, **Alt+J** the Journal and **Alt+O** Options. If the developer tabs show, **Alt+M** opens Memory tools and **Alt+A** All fields.
- **In combat**, [**Tab** chooses an enemy and **Enter** attacks](PLAYING-WITH-THE-MOD.md#choosing-an-enemy-tab-and-enter).
- **Screen readers** can have trouble with the Loader's window. **Save...** writes either log to a text file. On Windows you can also run `py -3-64 -m dsloader dicelog` in the Loader's folder to read the rolls and conversations in a terminal.
