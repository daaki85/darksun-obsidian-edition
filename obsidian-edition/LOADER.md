# Obsidian Edition: the Loader

The **Dark Sun Obsidian Edition Loader** starts the game and stays open beside it while you play.
[Its window](#the-loaders-window) has four tabs: **Characters** shows your party, **Dice log** every
roll, **Journal** what was said and shown, and **Options** the Loader's settings, with [named
saves](#named-saves) under Options → Saves. [The Options tab at a glance](#the-options-tab-at-a-glance)
gives each switch's default and when a change takes effect; [accessibility](#accessibility) closes the
page. Installing and running the mod, the engines, updating and troubleshooting are in the
[README](README.md).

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

The window has the party on one side and the logs and tools on the other, with
**Play Shattered Lands**, **Play Wake of the Ravager** ([the sequel](README.md#other-ways-to-start)), the game window's size, the text size, **Freeze report**
(see [reports](README.md#crash-freeze-and-item-reports)), **Reconnect** (to find the
game again) and **Help** (this manual, in your browser) along the top. The title strip above them
holds the status line, with a light beside it: green while the Loader is attached to the game, amber
while Dark Sun Recompiled builds it, dark when not attached. The party pane has the
**Characters** tab (Alt+C): a card for each character, laid out like the game's View Character
screen ([The Characters tab](#the-characters-tab)). While Dark Sun Recompiled builds the game at its
[first start](RECOMPILED.md), the Loader's status line says how far the build has got
(its percentage, step, files done and time left), then that the game is starting, or that the build
stopped (its window says why).

The other side has the **Dice log** and **Journal** tabs (below) and **Options** (Alt+O), the
Loader's switches. Options is in sections: click a section's heading, or Tab to it and press Space or
Enter, to open or close it. ▸ marks a closed section and ▾ an open one, and the Loader remembers which
you leave open. When the open sections don't fit the window, scroll with the scrollbar or the mouse
wheel, or, once the tab has the focus, with the arrow keys, Page Up and Page Down. [The Options tab at
a glance](#the-options-tab-at-a-glance), below, lists every switch with its default and when a change
takes effect. **Restore defaults**, at the bottom of the tab, asks first, then sets every switch back
but those under **For developers**.

*Mild spoilers: the picture's **New content** section names people and events of Shattered Lands.*

![The Options tab with every section open: What runs the game (DOSBox-X found and chosen), In fights (the combat log's level, the Look box, names over figures, the red ring, the two chances to hit, the attacks of opportunity before a walk, F10's move back), On the map (day and night, steady pace), Rules and characters (hit dice, half-giants' two-handed weapons, helms, kits, travel time, fuller starting gear, the enemies' strongest spells), New content, DOSBox (the game speed, the picture and the music), Dark Sun Recompiled, Wake of the Ravager, Saves (quick saves and autosaves) and For developers (the memory tabs, hidden)](docs/options.png)

*An example. The paths, the DOSBox-X version and what the tab says it found are those of the PC it
was taken on, and differ on yours. The defaults are in the table below.*

Two more tabs, **All fields** (beside Characters) and **Memory tools** (before Options), are for mapping the
game's memory
([DEVELOPMENT-INTERNALS.md](https://github.com/daaki85/darksun-obsidian-edition/blob/obsidian-edition/obsidian-edition/DEVELOPMENT-INTERNALS.md#mapping-memory)),
and are hidden unless **For developers** on the Options tab shows them.

To see what a spell does, open the game's USE screen (**U**) and right-click the spell. The
[Magic](MAGIC.md#spell-lists) page lists the spells.

### New versions

When a newer version is out, a line under the title says so. **Open its page** opens the download page in your browser.
The Loader downloads and changes nothing itself: [Updating](README.md#updating) has the steps. **Stop telling me** turns
the line off, and **What runs the game** on the Options tab turns it on again.

The line is about the download you need: Dark Sun Recompiled, which has the mod in it, if your games run on it, or else
the mod. Recompiled's start screen shows the same line, and then the Loader doesn't repeat it. With no internet there is
no line, and nothing waits for it.

### The Characters tab

Until a game runs, a **Start here** panel is in its place: which button to press, whether both games are found (the mod
needs both), what runs them, what each tab is for and the keys to know. It goes when the Loader finds the game running.

Widening the Characters pane gives each portrait more room. On a wide screen the portrait doubles in size and the six scores sit alongside it. Drag the divider or use **Text size** to adjust the layout.

Each card starts with a summary showing the portrait, name, HP, PSP (psionic strength points), condition, AC, six ability scores, sex, race, alignment, age, classes, Move and worn armour. Before the first fight it shows base AC. Choose **Show details** for the full sheet or **Hide details** to return to the summary. The sheet stays open as the game updates.

With the details shown, a card holds, from the top (scroll with the mouse wheel, or Tab to the cards
and use the arrow and Page keys):

- their full-length figure as the inventory shows it, in the mod's [class painting](FEATURES.md#what-the-party-wears)
  for their race, sex and classes (in both games; the game's own figure where a build has none), their
  name, and HP and PSP (PSP in blue);
- their condition (New, for a character not yet played, Okay, Stunned, Out
  Cold, Dying, Dead, Animated, Petrified or Gone), then the spells and
  effects on them with the rounds or charges left: `Blur (22 rounds)`,
  `Stoneskin (5 charges)`;
- the character sheet: scores, sex, race and alignment, classes and levels,
  experience, AC (the one the game last used in a fight, with the base AC
  beside it), THAC0 with each weapon ready (`THAC0: 15 with Wooden Club, 14
  with Wooden Bow (base 19)`), the saving throws as the lowest d20 roll that
  succeeds now (see [THAC0, saves and thief skills](FEATURES.md#thac0-saves-and-thief-skills)),
  movement (`Move: 12 (14 in a fight: Stalker)`) and attacks a round, with each
  ready weapon where their rates differ, by specialization or a bow's own rate (`Attacks: 5/2 a round
  with Obsidian Chatkcha`: five attacks every two rounds); the [kits](FEATURES.md#kits), a class's specialities (`Kit: Wild
  Fury`; for the game's own party, the four you play if you make none, its features: `Features: Wild Fighting`), and the weapon specs with
  their rank (`Weapons: long sword (specialized)`); their [age](FEATURES.md#ages-and-magical-aging), its category, the next to come, the birthday and the year
  (`Age: 45, middle-aged; old at 53; born 16 Fortuary, the Year of Desert's Contemplation`);
- what they wear and hold, by the game's own slot names ("Right hand: Bone
  Long Sword"; "Carried" for the backpack), with each item's material and
  plus;
- last, spell slots for spellcasters (see below), thief skills for thieves,
  and for rangers their chances to hide and move silently (`Ranger skills
  now`).

What some of its lines mean:

**Spell slots.** `Priest spells left: 1st 5/5, 2nd 3/3, 3rd 2/2` means five
first-level priest spells can still be cast out of five, and so on. Casting a
spell uses one slot of its level, and resting fills them again. The "most" is
worked out as the game does it when it refills them, with the mod's tables
(AD&D's, a cleric's or druid's WIS bonus, kits, and the Veiled Robe, a magic robe), and only the
spell levels the character's class levels reach are shown: how many each class
has, [spell slots](MAGIC.md#spell-slots).

**AC.** Until a character's first fight, the card shows the base AC (`Base AC: 6`; `AC: 6 (base; no
fight yet)` in the details): the game hasn't worked out that character's AC in a fight yet, so
nothing is wrong. From then on the AC shown is the one the game last used for that character in a
fight, armour, DEX and spells included, with the base in brackets in the details. On All fields, a
developer tab, it is **Current AC** ("-" before the first fight), and the rows under it say what it
was made of: armour and shield (and spells that take their place, such as Spirit Armor and Magical
Vestments), DEX (the game's table: −1 at 15 down to −6 at 24; not counted when attacked from behind),
and spells, rings (the [rings of protection](FEATURES.md#rings-and-cloaks-of-protection)) and anything
else.

**Scores.** Ability scores such as `STR 24 (20 without spells)` show the score
now and, in brackets, the character's own score when a spell (Strength, for
one) has raised it. The character's own score already includes the racial
adjustment: a half-giant's 20 + 4 shows as 24.

### The Journal tab

Everything the game shows in its dialogue window, with the replies offered numbered underneath (and
the list's title, such as "Answer Yes or No", above them) and then the one you picked (`You chose:
No`), every reward ("Cilla receives 200 experience points!") and every other message the game
showed, each under the game's day and the area it happened in. It is written to disk as you play
(the `Journal` folder beside the Loader), so it is there the next time, for every game you play. The quests and
talks of the game you are playing also open in the game itself: **Journal** in the [game
menu](PLAYING-WITH-THE-MOD.md#the-journal-in-the-game).

*Mild spoilers: the picture shows how the arena's opening show can end.*

![The Journal tab after the arena's opening show: a heading with the day and the area, then four entries, each with its speaker's portrait and name. The filter and the search box are above them, and the party's cards are on the left](docs/journal.png)

**Who's speaking.** The game's dialogue window has only a portrait, never a
name. Each talk in the journal shows the speaker's portrait, as the game's own dialogue window
does, and their name. The Loader knows who each portrait is in both games, from a read of every
line the game's scripts show with it: portrait 5 is `Kurzak`, 119 `The
Announcer`. A face the game gives several people is told apart by what is said:
`Alhena` in one village, `Azami` in another. Where the words don't tell, it shows the role or the
people it stands for (`Guard`, `Alhena / Azami`). Tyr's passers-by, who draw a name by chance, are
`Citizen of Tyr`. Talks from older saves are named the same way. You can name any speaker yourself:
right-click the name line, or press **Name speaker...** (it
names the latest speaker). Your name wins and replaces the old one on every
line; leave it empty to go back to the Loader's. Names are
kept in `settings.json`, and the command-line log uses them too. Text shown
without a face (the emblem instead) is `Narration`, and a letter or a book in
Wake of the Ravager is `A written page`.
([How names are learned](https://github.com/daaki85/darksun-obsidian-edition/blob/obsidian-edition/obsidian-edition/DEVELOPMENT-SCREENS.md#dialogue-and-speakers-names).)
Portraits and the title's lettering are read from your installed game at
run time (GPLDATA.GFF and RESOURCE.GFF in the install folder the Loader
remembers); nothing from the game is copied into the Loader. Without the game
installed the window uses its own lettering and no portraits.

**It follows your saves.** Load an older save and the journal shows what had happened up to that
save, no more; play on another way and that game has a journal of its own from there, while the
first is still there for its own saves. A new game begins an empty one. (The journal's place is
kept in the save itself, in two of the game's numbers its scripts don't use. A save made without
the Loader, or before the journal, has none: its journal begins when it is loaded.)

- **Show:** everything, talk only, rewards, rewards and messages, or **Quests** (below).
- **Only entries with:** type a word or a name (any case) and only the entries holding it are
  shown, a talk with its answer; the count beside it says how many. The **Find** box under it marks
  words in what is shown, as on the other tabs.
- **Save...** writes what is shown to a text file. **Open the folder** opens the `Journal` folder,
  where `journal.jsonl` holds every game's entries.
- **Keep a journal** (ticked unless you clear it) switches it off and on. Switched off, nothing is
  written, to the file or to your saves; what the journal holds stays, and the tab shows only what
  was said since the Loader started.

**Quests.** Choose **Quests** in the Show box and the tab lists the quests of the game you are
playing: the **open** ones first, each with its name, where it belongs and what you were told when
it was given, then the **finished** ones with how they ended. The count beside the box says how
many of each ("2 open, 5 finished"). The game itself keeps no such list; the Loader reads it from
the game's own record of the story as you play, so it is right for the save you loaded, and goes
back when you load an older one.

![The Journal tab with Quests chosen, only the entries that hold Grey Isles: two open quests, The road to the Grey Isles and Hadra's brother, each with what the party was told](docs/journal-isles.png)

- **No spoilers.** A quest is listed only once your party has it. An open quest says what you were
  told and nothing of how it ends; a quest you haven't met isn't there at all.
- Many deeds have no one asking for them (a hidden door found, a prisoner given water): those
  appear under Finished once done. A quest with several parts says how far it has come ("Done so
  far: 2 of 3").
- **Only entries with:** narrows the list to the quests whose name, place, words or progress ("2 of
  3") hold what you type.
- The list covers the quests the game rewards with experience and the mod could tell apart for
  certain (more than 70 so far, the mod's own among them; 43 in Wake of the Ravager). It doesn't cover every
  errand in the game. A few leave no mark in the game but their reward's message: those are finished when
  the journal holds that message, so they need the journal kept while you play.
- **Without the game running**, the tab shows the quests as the Loader last read them, and says
  so, if the journal shown is the one it was reading then. Otherwise it can only show the quests
  whose reward the journal itself holds, and says that instead.

An area with no name of its own is shown by its number ("Area 63h"). The game started
without the Loader's window (`Play Shattered Lands (no Loader window).bat`) keeps the journal too.
([How it works](https://github.com/daaki85/darksun-obsidian-edition/blob/obsidian-edition/obsidian-edition/DEVELOPMENT-SCREENS.md#the-journal-tab).)

### The dice log

![The Loader during the arena's opening show, in the readable layout: the Characters tab with the game's own party, each card with its class painting, HP, PSP, base AC and scores, and the dice log's round 7: the initiative (Defiler 28, Rampager 21), the Rampager's magic resistance failing against the Acid Arrow, the Defiler's hit for 10 with the d20 and the AC in columns and the working under it (Erdlu Claw, STR), and the Rampager's miss](docs/dicelog.png)

Every roll the game makes appears here as it happens, with what it needed and where each bonus
came from, and as a fight ends a summary of it. Three boxes above the log: **Readable layout** (on
unless unticked, and remembered) puts what came of each event first, with the HP it left and the
roll in columns at the right and the working dim under it; **Show details**, unticked, hides the
working; **Show unlabelled rolls** adds everything else the game randomises, as raw numbers, for
finding rolls worth labelling.

![Seneca's turn in the readable layout, the working shown (above) and hidden (below): hidden (halved in daylight) and unheard, the Templar chosen with Tab and each weapon's chance, her backstab with the Shadowseeker, the poison saved against, her Hayneedle's hit and the poison saved again, then the Templar's swing back](docs/dicelog-readable.png)

How to read it (the colours, the lines as written, the summary's rules) and every kind of line,
with an example: [The dice log, line by line](DICE-LOG.md).

**Finding something.** Type a word in **Find** above the log (Ctrl+F puts
you there) and press Enter: every match lights up, the log jumps to the first,
and the count beside it says which one of how many you're on. Enter or **Next**
goes on to the next, Shift+Enter or **Previous** back, round the end either
way; Escape clears it. Case doesn't matter, and hidden details aren't searched
(tick **Show details** to include them). While you're looking at a match the
log stays put as new lines come in. The Journal tab has the same box.

The log keeps its newest line in view. Scroll up to read back and it stays
where you are; scroll to the bottom again and it follows the new lines once
more. The Journal tab does the same. The log keeps its last 3,000 lines, and **Save...** writes
those same lines. **Clear** empties the log, for **Save...** too, so save first what you want to keep.

### Named saves

The game's save files have numbers, not names: only its own list says which file is which save. So
while the Loader's window is open, or a game started with no Loader window runs, the Loader keeps **one copy of each manual save slot** (the mod's save window has [four pages of
ten](PLAYING-WITH-THE-MOD.md#saving-and-loading)), under the name you typed for it, in its **Named saves** folder (`Page 2 slot 05 - Before Scar's battle.SAV`).
When you save over a slot, its old copy moves to **Earlier saves** in the same folder, with the date it was saved in its
name (`Page 2 slot 05 - Before Scar's battle - 2026-12-26 21.40.SAV`). The Loader never deletes a save there, so delete
the ones you don't need yourself: each is about a tenth of a megabyte. If you delete a save file, its named copy stays until that slot is saved again. If a save can't be copied, because the drive is full perhaps, the
Loader tells you in its status line, or in `play.log` with no Loader window. The QUICK page's quick saves and autosaves are not
copied ([saving and loading](PLAYING-WITH-THE-MOD.md#saving-and-loading)). Wake of the Ravager's copies go into a
folder of their own ([saves in the sequel](RAVAGER.md#saves-in-the-sequel)).

- **Open the folder**, in the Options tab's **Saves** section, opens the Named saves folder.
- **Put a save in a slot...** puts a save back: a named copy, or any other save of either game. The
  Loader tells which game the save is from, and you give the page and slot in that game's list. If
  that slot already holds a save, the Loader asks before replacing it and keeps the old one in
  **Earlier saves**.

Older saves: [compatibility with older saves](README.md#compatibility-with-older-saves).

## The Options tab at a glance

Every switch on the Loader's **Options** tab, in the tab's order and in the Loader's words, with its
default, when it takes effect and where it is described (most in [Features and rules](FEATURES.md)).
The switches apply to games started from the Loader or its `.bat` files. Where a row lists choices
separated by /, you pick one of them.

**Restore defaults**, at the bottom of the tab, sets every switch back to its default except those
under **For developers**. It keeps the folders, programs and files you chose, and [a few other
settings](#settings-restore-defaults-leaves-alone).

**Takes effect**:

- **at once**: in the game running, as soon as the box is ticked or unticked;
- **next start**: the next time the game is started (the label says "from the next start");
- **new characters**: only characters made from then on; those already made keep what they have;
- **first visit**: from the next start, when the party enters an area it hasn't visited yet. A saved
  game keeps what it already has, people met and items given; a new game has it all.

Most of the mod has no switch and is always on ([always on](FEATURES.md#always-on) lists it). Those
parts are on even when a settings file from an older Loader has their old switch unticked.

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
| New spells: six for wizards (Cat's Grace, Erdlu Claw, Fogbolt, Reflected Image, Spook and Friends) and ten 6th-level priest spells (Heal, Harm, Blade Barrier...); in Wake of the Ravager also nine 8th and 9th-level wizard spells | on | at once (Wake of the Ravager: next start) | [Wizard](FEATURES.md#new-wizard-spells), [priest](FEATURES.md#6th-level-priest-spells), [Ravager](FEATURES.md#nine-high-level-wizard-spells-wake-of-the-ravager) spells |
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

The Loader aims at Ontario's accessibility standard (the AODA's) for software people read, WCAG 2.0
level AA:

- **Contrast:** every colour used for text has at least 4.5:1 contrast with
  its background (the game's lighter stone is kept for bevels, not behind
  text). The combat log in the game draws in the game's own palette: each
  line takes the nearest of its colours that reads at 4.5:1 on the panel (5:1
  in Wake of the Ravager).
- **Colour is never the only signal:** log lines say `HIT`, `miss`, `saves`
  and so on in words, and changed bytes in the record view are underlined as
  well as highlighted.
- **Text size:** **A+** / **A-** at the top, or **Ctrl +**, **Ctrl -** and
  **Ctrl 0** (back to normal), enlarge or shrink all text up to 2.5 times.
  The Options tab's longer lines wrap to the window rather than run out of it.
- **Keyboard:** Tab and Shift+Tab move between controls, and the one with the
  keyboard focus is outlined in yellow. **Ctrl+Tab** switches tabs, as do
  **Alt+L** (Dice log), **Alt+J** (Journal) and **Alt+O** (Options), and on the party side **Alt+C**
  (Characters); with **For developers** on, **Alt+M** (Memory tools) and **Alt+A** (All fields).
- **In the game,** Tab and Enter choose and attack an enemy in a fight with no
  aiming of the mouse (see
  [Choosing an enemy](FEATURES.md#choosing-an-enemy-tab-enter-and-the-rings)).
- **The game's font** is used only for the window's title and, where they fit, the names and short
  readings on the character cards: it's a 9-pixel bitmap font, fine enlarged as a heading but harder
  to read than ordinary text, so everything else is in the system's fonts. The combat log in the
  game uses a small font of the Loader's (8 pixels a line; its header, buttons and filters in the game's); the
  same lines are in the Dice log tab at any text size.
- **Screen readers:** tkinter's windows are not read well by screen readers.
  **Save...** on the Dice log and Journal tabs writes the log to a text file,
  and `py -3-64 -m dsloader dicelog` prints the same log (dialogue included) in
  a command prompt opened in the Loader's folder, which screen readers do read.
