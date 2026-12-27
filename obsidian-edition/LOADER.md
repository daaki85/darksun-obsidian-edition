# Obsidian Edition: the Loader

The Loader starts either game and stays open while you play. Check your party on the left. Read rolls and conversations or change settings on the right. See [installation and first launch](README.md) for setup.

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

Check **Start here** before you play. It shows whether the Loader found both games and which program will run them. Click **Play Shattered Lands** or **Play Wake of the Ravager**.

- **Amber** means Recompiled is building the game. The title shows progress and time left. Check the build window if it stops.
- **Green** means the Loader is connected. If the light stays dark while playing, try **Reconnect**.
- Use the top bar to resize the game or text, open this manual with **Help** or make a [freeze report](README.md#crash-freeze-and-item-reports).

Open **Options** with **Alt+O**. Click a heading or focus it and press Space or Enter. ▸ means closed and ▾ means open. The Loader remembers open sections. Scroll with the wheel, scrollbar, arrow keys or Page Up and Page Down. **For developers** reveals two extra tabs, All fields and Memory tools.

### New versions

**Open its page** takes you to the [update](README.md#updating) for your setup. Recompiled includes the mod and may show the notice on its own start screen. Nothing installs automatically. Offline play works without notices.

Click **Stop telling me** to hide notices. Turn them back on under **Options → What runs the game**.

### The Characters tab

Once connected, press **Alt+C**. Each card shows a portrait, condition, hit points (HP), psionic strength points (PSP), armour class (AC), scores, identity, age, classes, movement and armour. Drag the divider for larger portraits.

Click **Show details** to keep a full sheet open as you play. Scroll with the wheel or Tab to the cards and use arrow or Page keys. **Hide details** returns to the summary.

- Check active effects for rounds or charges left. **New** means you haven't played this character yet.
- Before the first fight you see base AC. Afterwards you see the last AC used in combat with the base beside it. In **All fields**, Current AC shows a dash before combat. Check its breakdown for armour, Dexterity and other bonuses.
- `STR 24 (20 without spells)` means a spell raised Strength from 20. Racial changes already count.
- Check [THAC0](PLAYER-GUIDE.md#glossary) and attacks for each ready weapon. `5/2` means five attacks over two rounds. A saving throw shows the lowest successful roll.
- Look for combat movement, [kit](KITS.md), weapon ranks, experience, birthday and next age category. Supplied characters may have special features.
- **Carried** means in the pack. Other entries name the slot, material and bonus.
- `2nd 3/3` means all three second-level [spell slots](MAGIC.md#spell-slots) remain. Thieves see skills here. Rangers see current chances to hide and move silently.

### The Journal tab

Press **Alt+J** for conversations, possible replies, your choice, rewards and messages by day and area. You can also open **Journal** in the game menu. Unnamed areas show a number.

The journal follows each save, even when you launch without a Loader window. Loading an earlier save rolls the story back. Playing on from there keeps the other history for its own saves. New games and saves without a journal start empty.

- **Show** selects everything, talk, rewards, rewards and messages, or **Quests**.
- **Only entries with** filters by text or name. Answers stay with their question. **Find** marks matches in what remains.
- **Save...** exports visible entries as text. **Open the folder** shows `Journal/journal.jsonl`, the history for all your games.
- Leave **Keep a journal** on to record progress. Turning it off preserves old entries but stops writing to the file and saves. You see only this session's conversations.

**Speakers.** A shared face may show a role or two names. Passers-by in Tyr appear as Citizen of Tyr. Faceless text says Narration. Wake books and letters say A written page. Right-click a name to change it or use **Name speaker...** for the latest speaker. Your choice applies throughout the journal and command-line log. Leave it empty to restore the default.

**Quests.** Open quests come first. Search by name, place, words or progress such as `2 of 3`. Undiscovered quests stay hidden. Some appear only when finished. The list covers over 70 deeds in Shattered Lands and [Wake's tracked quests](RAVAGER.md#the-mod-in-the-sequel). Some need a recorded reward message.

With the game closed, check the notice. You may see the last known state or only rewards recorded in the selected journal.

[Journal developer notes](https://github.com/daaki85/darksun-obsidian-edition/blob/obsidian-edition/obsidian-edition/DEVELOPMENT-SCREENS.md#the-journal-tab).

### The dice log

Press **Alt+L** for rolls, results and fight summaries. The Loader remembers **Readable layout**. Use **Show details** for the calculations or **Show unlabelled rolls** for raw numbers. See [how to read each line](DICE-LOG.md).

**Find** works here and in the Journal. Press **Ctrl+F**, type a word and press Enter. Case doesn't matter. Only visible text counts. The counter shows your position. Enter or **Next** moves forward. Shift+Enter or **Previous** goes back. Both wrap around. Escape clears the search.

Scroll up or select a match to pause following new entries. Scroll to the bottom to resume. The dice log keeps the last 3,000 lines. Use **Save...** before **Clear** or you lose them.

### Named saves

The Loader copies each manual save under its page, slot and name, even when playing without the Loader window. Each game has its own folder. QUICK saves and autosaves are excluded.

1. Open **Options → Saves → Open the folder**. Overwriting a slot moves the old copy to **Earlier saves** with a date. Deleting a game save leaves its copy until the slot is reused. Remove unwanted backups yourself.
2. Choose **Put a save in a slot...** and pick any [compatible save](README.md#compatibility-with-older-saves). The Loader identifies the game. Choose the page and slot. Confirm before replacing an occupied slot. The previous save goes to **Earlier saves**.
3. Check the status line or `play.log` for copy errors such as a full drive. See also [Wake saves](RAVAGER.md#saves-in-the-sequel).

## The Options tab at a glance

To turn a feature off, press **Alt+O** in the Loader. Click a heading to open it, then clear the box beside the feature.
For example, open **Saves** and clear **Quick save and quick load**. You can leave **Autosave** on.

Check **Takes effect** below to see when your change will work.
These settings apply when starting through the Loader or its batch files. A slash separates choices. **Restore defaults** asks first and [keeps these settings](#settings-restore-defaults-leaves-alone), including developer options.

- **At once** changes the current game.
- **Next start** requires restarting the game.
- **New characters** leaves existing characters alone.
- **First visit** requires a restart and an area you haven't visited in this save.

[Always-on features](FEATURES.md#always-on) work even if an older settings file disabled them.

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
| Helms give AC 1 (the game's helms give none) | on | at once | [Helms](FEATURES.md#helms-give-ac-1) |
| Kits: three for each class and some for multiclass characters, one a character, each giving something and costing something (chosen on the creation panel's KIT page, or after DUAL by a human with none) | on | new characters, and a human's DUAL | [Kits](FEATURES.md#kits); [every kit](KITS.md) |
| Travel time: the way from one region to another takes hours of the game's day (two to six across the desert, two days with the caravan to the Jann) | on | at once | [Travel time and waiting](FEATURES.md#travel-time-and-waiting) |
| Fuller starting gear: new characters (and the game's own party) also get a weapon they can use, a sling, and leather armour where they may wear it | on | new characters (the game's own party: in a new game) | [Starting gear](FEATURES.md#fuller-starting-gear) |
| Enemies cast their strongest spells, which the game never let them: in Shattered Lands druids cast Flame Strike; in Wake of the Ravager strong wizards cast Chain Lightning, high templars Blade Barrier and Firestorm, and the Lord Warrior spells up to Meteor Swarm | on | at once in Wake of the Ravager, from the next spell a caster picks; in Shattered Lands a caster that has already had a turn changes in its next fight | [Strongest spells](FEATURES.md#the-enemies-strongest-spells) |

**New content** (the tab's note: "People, a quest, an arena bout and items:
from the next start, in places not yet visited. What a saved game already has
(people met, items given) stays in it. The new spells and defilers' scrolls: at
once; in Wake of the Ravager the new spells from its next start.")

*Mild spoilers: these rows name people and events of Shattered Lands.*

| Loader label | Default | Takes effect | More |
|---|---|---|---|
| New spells: six for wizards (Cat's Grace, Erdlu Claw, Fogbolt, Reflected Image, Spook and Friends) and ten 6th-level priest spells (Heal, Harm, Blade Barrier...); in Wake of the Ravager also nine 8th and 9th-level wizard spells | on | at once (Wake of the Ravager: next start) | [Wizard](FEATURES.md#new-wizard-spells), [priest](FEATURES.md#6th-level-priest-spells), [Ravager](FEATURES.md#nine-high-level-wizard-spells-wake-of-the-ravager) spells |
| Celgor, the defiler of the arena's opening show: a fairer match for the rampager, and the slave pens' scroll seller if he wins | on | first visit (the arena's opening show in a new game; the slave pens) | [Celgor](FEATURES.md#celgor) (spoilers) |
| Semyon in the slave pens after he leaves the arena, and breaking out with Scar | on | first visit (the slave pens) | [Semyon](FEATURES.md#semyon) (spoilers) |
| The cooked vulture: Dinos cooks it for the party (XP and a full rest) | on | next start | [Vulture](FEATURES.md#the-cooked-vulture) (spoilers) |
| Defilers' scrolls: a defiler in a fight carries a scroll of a random preserver spell one time in 20, dropped where it dies | on | at once | [Scrolls](FEATURES.md#defilers-scrolls) (spoilers) |
| New items, magical and mundane: weapons, armour and other gear on the game's people, in its shops and chests, and the champions' arena bout after Scar's death | on | first visit (each item's area) | [New items](FEATURES.md#new-items) (spoilers); [player guide](PLAYER-GUIDE.md#new-items) |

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
| Wide view: the map around the game's own view, in a 16:9 window (off: the game's own 4:3 picture throughout) | on (off: Smooth scrolling, the zoom and the map edge greyed out) | next start | [Recompiled](RECOMPILED.md#its-switches-on-the-options-tab) |
| Smooth scrolling: the wide map glides between the game's scroll steps | on | next start | [Recompiled](RECOMPILED.md#its-switches-on-the-options-tab) |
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

- Use **A+** and **A−** or **Ctrl +** and **Ctrl -** to scale text up to 2.5 times. **Ctrl 0** resets it. Read small combat messages in the resizable dice log. Words also show results. Changed values are underlined in the record view.
- **Tab** and **Shift+Tab** move the yellow focus outline. **Ctrl+Tab** changes tabs. Use **Alt+C** for Characters, **Alt+L** for Dice log, **Alt+J** for Journal and **Alt+O** for Options. With developer tabs visible, **Alt+M** opens Memory tools and **Alt+A** opens All fields.
- In combat use **Tab** to choose an enemy and **Enter** to attack.
- Screen readers can struggle with the Loader window. Export either log with **Save...** or run `py -3-64 -m dsloader dicelog` from the Loader folder on Windows to read rolls and dialogue in a terminal.
