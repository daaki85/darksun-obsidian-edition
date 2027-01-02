# Obsidian Edition: Dark Sun Recompiled

Dark Sun Recompiled runs both games in widescreen, without DOSBox. This page tells how to start with it and what
looks different there. To play in DOSBox instead, see [DOSBox-X or GOG's DOSBox](ENGINES.md).

## Contents

- [The program and the mod](#the-program-and-the-mod)
- [The wide view](#the-wide-view)
  - [The map](#the-map-in-the-wide-view)
  - [Zoom](#zoom)
  - [Colours and light](#colours-and-light)
  - [The inventory and shops](#the-inventory-and-shops-in-the-wide-view)
  - [Making characters](#making-characters-in-the-wide-view)
  - [The other screens](#the-other-screens-in-the-wide-view)
- [Figures that move while they stand](#figures-that-move-while-they-stand)
- [Its options](#its-options)

## The program and the mod

![Shattered Lands in the wide view: a fight in the opening arena. The thri-kreen has just killed a slig, and the combat log at the bottom right shows the rolls](docs/recompiled-wide-view.png)

[Dark Sun Recompiled](https://github.com/daaki85/darksun-recompiled) contains no part of the games. The first time,
it turns your copy of a game into a Windows or Linux program, which takes a few minutes. After that the game starts right away and needs no DOSBox.

**It's still an alpha.** Not every part of the games has been tried on it ([how
far](https://github.com/daaki85/darksun-recompiled#status-alpha)), so a game may stop with an error. [Back up your
saves](SAVES.md#back-up-first) first. If it doesn't start, see [Troubleshooting](SAVES.md#troubleshooting).

**To start with it**

1. Download the program and unzip it: [the steps for Windows](https://github.com/daaki85/darksun-obsidian-edition#start-here), or [for
   Linux](https://github.com/daaki85/darksun-recompiled/blob/main/docs/PLAYING.md#installing-on-linux). The mod and everything it needs are in the download.
2. Open `dsun` and click a game marked **OBSIDIAN EDITION**. The mod needs [both games](README.md#requirements). If a button says that
   one isn't found yet, click it. Choose **Pick folder** and show the program the game's folder, or choose **Pick installer** if you have only GOG's
   installer. Then click the game again. The games under **Without the mod** need only themselves.
3. The first time, a window asks whether to build the game. That takes a few minutes, and nothing is downloaded or sent anywhere.
   **Build both** builds the other game too, and then you start either one from the Loader.
4. The game starts. The Loader's window opens beside it, with the dice log and your options.

After some updates it asks to build a game again.

Your options, **Named saves** and **Journal** are in the `obsidian-edition` folder beside the program.

**RecompLauncher**, a launcher for
programs like this one, can install it too. It shows each game twice, with the mod and without.

**If you already play with the mod in DOSBox**, your options, named saves and Journal can stay where they are. Unpack the program's
download into the mod's folder, the one with `Start Obsidian Edition.bat`:

- On Windows it is `darksun-recompiled-windows-x64.zip`, and the program is then `darksun-recompiled\dsun.exe`.
- On Linux it is the `.tar.gz`, and the program is then `darksun-recompiled/dsun`.

From then on **Play** starts Dark Sun Recompiled, until you [choose another engine](ENGINES.md#which-engine-starts). A
`darksun-recompiled...` folder beside the mod's folder works too. If you keep the program anywhere else, [show the Loader where it
is](#if-the-program-is-somewhere-else).

**Updating.** Keep your old folder until you have checked the new one. Copy `dsun.ini`, which holds the program's settings, from the old folder to
the new one before you start it. If the program finds an older copy of the mod, choose **New version**. It first copies your options, named
saves, Journal and the maps you made from there. If it doesn't ask, go through [the steps of Updating](SAVES.md#updating). [Dark Sun Recompiled's
guide](https://github.com/daaki85/darksun-recompiled/blob/HEAD/docs/PLAYING.md#the-obsidian-edition-that-comes-with-it) has every case.

Update the program and the mod together. The mod needs Dark Sun Recompiled 0.3.0 or later. If it warns you that yours is older, choose
**No** in that warning to open the download page.

### If the program is somewhere else

The Loader looks for Dark Sun Recompiled in its folder, beside it, and where it was last time. To show it a copy somewhere else, open a command prompt
in the mod's folder and type the first of these lines once. The second goes back to DOSBox:

```
py -3-64 -m dsloader launch --recompiled "C:\path\to\dsun.exe"
py -3-64 -m dsloader launch --dosbox
```

On Linux, type `python3` in place of `py -3-64`, here and in these pages' other commands.

### Saves, options and controller

**Your saves** are in one of two places ([the whole list](SAVES.md#where-your-saves-are)):

- **You start through RecompLauncher, or with a data folder (`--data`):** in that folder, under `saves/shatteredlands-obsidian` or
  `saves/wakeofravager-obsidian`. When the mod starts, it copies saves there that only the game's folder has.
- **You start any other way:** in the game's folder. DOSBox may keep Shattered Lands' saves in a folder called `cloud_saves`
  instead. Such a save shows here once you [copy it](SAVES.md#where-your-saves-are) to the game's folder.

**Your options** count here too, except the speed, picture and music of DOSBox. In their place Dark Sun Recompiled has [its own
options](#its-options) and widescreen window sizes.

**A game controller** works in both games, with the mod or without: [what each button
does](https://github.com/daaki85/darksun-recompiled/blob/HEAD/docs/PLAYING.md#with-a-controller). While one is connected, the game
menu's **Keys** page [shows the buttons](PLAYING-WITH-THE-MOD.md#the-controllers-buttons) as well.

**Wake of the Ravager** came on a CD. The first start unpacks its files from `game.gog` into a `cd` folder in the sequel's folder, which
takes a few seconds.

## The wide view

Dark Sun Recompiled plays the games in widescreen (16:9), so you see more of the map. This manual calls that picture the wide view.
DOSBox shows the original, squarer picture (4:3). The pictures below put the two side
by side. If you'd rather play in 4:3 here too, turn off **Wide view** on the Options tab.

The game underneath is the same. It still works as if you saw only the smaller original picture, and in a few places you notice that.

### The map in the wide view

![The slave pens in Shattered Lands, in the original 4:3 picture and in the wide view](docs/wide-map-sl.png)

![Tyr in Wake of the Ravager, in the original 4:3 picture and in the wide view](docs/wide-map-ravager.png)

- **The map stays where you put it**, in fights too. Your party can walk off the picture, and foes can act where you don't
  see them. **H** brings the map back to the leader.
- **Click anywhere to walk there.** The party finds its own way, up to 80 squares.
- **Looking and talking** reach 20 squares, but not through walls. The pointer has a red ring over whoever you can't reach.
- **The chance to hit** shows over enemies near the member whose turn it is, as it would in the original picture. To see it for one farther
  out, choose them with [**Tab**](PLAYING-WITH-THE-MOD.md#choosing-an-enemy-tab-and-enter) first.
- **Enemies may step in from the side.** The game brings some of them on where it thinks that you can't see them.
- **To scroll**, put the pointer at the window's edge, or hold the mouse wheel down and drag.

### Zoom

![The mouse wheel zooming the map in the slave pens out from 3x to 2x, then in to 5x and back to 3x](docs/wide-zoom.gif)

**Turn the mouse wheel** forward to come closer and back to see more. There are five steps: 2, 2.5, 3, 4 and 5 times the size of the
original game's dots, on a screen 1080 dots high. You start at 3. At 5 you see little more than in the original.

- Only the map changes. The windows, the pointer and the combat log keep their size.
- Over the combat log the wheel scrolls the log. While a window is open it does nothing.
- The next start remembers your zoom, unless you set **Map zoom at the start** on the Options tab.

### Colours and light

With the mod, the wide view shows both games in far more colours than the 256 they were made with.

![The slave pens in Shattered Lands at midnight: without Full color light each brazier lights a small hard-edged ring, and with it a wide, soft pool of light on the floor and the wall behind it](docs/wide-night-light.png)

- **Night and firelight.** A flame's light fades out softly and tints the ground around it. Lights reach further than in DOSBox, as far as the *Player's
  Handbook* says ([every light](PLAYING-WITH-THE-MOD.md#day-and-night)). At night it is easier to hit whoever stands in that light, friend or foe ([the
  rule](PLAYER-GUIDE.md#hitting)).
- **Shadows** follow the sun and the moons, walls stop the light, and dust is soft. You can half see through a hidden figure.
- **Ground, water and walls** have more shades. Lava and fires glow, and water gets deeper away from its shore.
- **In Wake of the Ravager** the map is lighter, and your party has the same colours as in Shattered Lands.

![Lava in Shattered Lands and a pond in Wake of the Ravager, each without and with Richer map colors: the lava lights the rock beside it, and the pond is a deeper blue in the middle](docs/wide-rich-map.png)

If you like the old look better, you can turn off [these options](#its-options), each by itself.

### The inventory and shops in the wide view

![Gerakis in Shattered Lands, in the original 4:3 picture and in the wide view: above, his inventory; below, his gythka's box](docs/wide-inventory-sl.png)

![Thy'rokh in Wake of the Ravager, in the original 4:3 picture and in the wide view: above, his inventory; below, his gythka's box](docs/wide-inventory-ravager.png)

You click in the same places as in the original, but there is room to say more:

- **The character's page** gives the saving throws by name. A table has each weapon's damage, attacks a round and
  [THAC0](PLAYER-GUIDE.md#glossary).
- **SKILLS** is a column for a thief's skills. Under it stands **READ**, the chance to [read
  languages](PLAYER-GUIDE.md#thieves-skills-and-picking-pockets), which the mod adds.
- **Magic items shine in new ways**, here and on the figures. A glint runs along weapons and armour. In named items
  the colour flickers, ripples, swells or sparks. Rings, gems and potions shine as in DOSBox.
  Twenty items, such as the Belt of Might and El's Drinker, shine in gold, red or silver.
- **Talk faces and inventory paintings have richer colours**, many more than the game's 256. The drawings are the same.

![Cilla in Shattered Lands and Ar'Anda in Wake of the Ravager, in the original 4:3 picture and with the wide view's SKILLS column](docs/wide-inventory-thief.png)

- **The item box** opens on a parchment and names each thing it tells: the value, the hands it takes, the material, the damage and who can
  use it. With the mod it also has the full name, the [trait](PLAYER-GUIDE.md#equipment) and what the item's magic does.

![Six item boxes of the wide view in Shattered Lands, among them the Cahulaks, which cast Cause Light Wounds on a hit, and the Ring of Protection +1](docs/wide-item-box.png)

- **Under the message bar** you see each character's classes in white and their [kits](KITS.md) in gold. A cleric, druid or ranger
  has that class in the colour of their element: air, earth, fire or water.
- **On a shop's shelf** the thing under your pointer shows its name.

### Making characters in the wide view

![Making a Battle Mage in Shattered Lands, on the original screen and on the wide one](docs/wide-creation-sl.png)

![Making a Mind Warrior in Wake of the Ravager, on the original screen and on the wide one](docs/wide-creation-ravager.png)

With the mod there is a parchment on the right:

- **It explains your last pick**: the race, the class, the kit, a priest's sphere or a discipline. For more than one class, it tells what
  they give together.
- **SPELLS, PSIONICS and WEAPONS** below it open the game's windows for these picks before you click **DONE**. You see a button only
  if the character has something to pick there. A second click starts those picks over. If you skip one, **DONE** asks you for it.

![Four of the parchment's pages: the thri-kreen, a mul druid and fighter, the sphere of fire, and Wake of the Ravager's half-giant](docs/wide-creation-panels.png)

Without the mod you see the original screen in the middle of the window.

### The other screens in the wide view

- **Conversations** have wider boxes for the speaker's words and your replies.
- **The pages that the mod adds** are wide too: [the Journal](PLAYING-WITH-THE-MOD.md#the-journal-in-the-game), [the world
  map](PLAYING-WITH-THE-MOD.md#the-world-map), [the calendar](PLAYING-WITH-THE-MOD.md#the-merchants-calendar) and the keys.
- **Looking at a monster in a fight** gives you a wider box. Its hit points, AC, THAC0, magic resistance and alignment stand in one
  column, with [its defences and attacks](PLAYING-WITH-THE-MOD.md#looking-at-a-monster) below.
- **Every other window**, such as the game menu or USE, stands at its usual size over the darkened map.

## Figures that move while they stand

In the original games somebody who isn't walking or fighting is a still picture. With the mod and Dark Sun Recompiled, people and creatures move even
while they stand, in both games:

- **Most people breathe**, your party too. Now and then they look about, bow their heads or shift their weight, but not all at the same moment.
- **Beasts and monsters** move as their kind does. A wyvern beats its wings, a mastyrial works its pincers, a jaguar swings its tail and a
  giant snake flicks its tongue.
- **Skeletons, zombies, golems and earth elementals** don't breathe, so they stand still.
- **A druid changed into a beast** ([Shapeshift](CHARACTERS.md#shapeshift)) moves as the beast does.

**F6** stops these movements and starts them again, in a fight or out of one. People at work, such as a villager kneading bread, don't stop. In DOSBox only the arena's crowd and its Announcer move while they stand.

![A moving picture: a wyvern beats its wings, a mastyrial works its pincers, a jaguar swings its tail and a screamer beetle clicks its jaws, while the party breathes](docs/moving-figures-beasts.gif)

![A moving picture: a floater rises and sinks, a silt spawn's arms writhe, a Sand Howler blinks its eyes, a fire elemental's flames burn and a braxat breathes](docs/moving-figures-monsters.gif)

## Its options

<a id="its-switches-on-the-options-tab"></a>On the Loader's **Options** tab, open the section **Dark Sun Recompiled**. What you change there counts for both games the next time you start
one. DOSBox doesn't use these options. All of them are on at first, except where the list says otherwise.

- **Wide view**: the map fills a 16:9 window. Without it you see the original 4:3 picture, and **Game window** offers its sizes.
- **Smooth scrolling**: the map glides. Without it, it moves in small jumps.
- **Full color light**: night, rooms, torches and lanterns are lit in more than the game's 256 colours. Without it all of this looks as it
  does in DOSBox. Lights then reach only as far as in DOSBox too, which matters [when you attack at night](PLAYER-GUIDE.md#hitting).
- **Lighter map in Wake of the Ravager**: the ground, walls and objects are lighter, closer to Shattered Lands. People and creatures keep
  their colours. It needs **Full color light**.
- **Richer map colors**: lava and fires glow, deep water is darker, cliffs look taller, and sand and stone vary a little in colour. Nothing
  changes its shape or place. It needs **Full color light**.
- **Moving shadows**: outdoors, shadows follow the clock. They are long and point left in the morning, short at noon, and long and to the
  right by evening. One moon casts soft shadows until midnight, and another from 3:00 until dawn. Shadows drawn as part of a picture, such as
  a wagon's, stay as they are. Without it, every shadow stays where the games put it. It needs **Full color light** and
  [**Day and night**](FEATURES.md#day-and-night).
- **Lifelike light**: walls and shut doors stop the light of torches, fires and the lights you carry. People, trees, tents and pillars throw
  soft shadows away from it. Uneven ground catches the light, wet ground glints, and lava glows. At night, whoever stands behind a wall is
  in the dark, which matters [when you attack](PLAYER-GUIDE.md#hitting). Without it, light goes through walls again.
  It needs **Full color light** and **Richer map colors**.
- **HD-2D view** (off), by ElWardoLoco of the [Preserver Engine project](https://github.com/daaki85/darksun-obsidian-edition/blob/obsidian-edition/CREDITS.md): walls, trees and tents stand up in 3D, and you see the map from an angle. **F7** goes from one angle to the
  next, and one of them is the normal view. The game plays the same in all of them. The first start with it takes up to two minutes longer,
  because the program makes the 3D maps from your game files. It needs a graphics card with OpenGL 3.3.
- **Map zoom at the start** (the last one used): 2x, 3x, 4x or 5x. The wheel still zooms while you play.
- **Wake of the Ravager's map edge** (every frame): how often the outer part of the sequel's map is drawn. If the map runs slowly on your
  computer, choose 20 or 15 times a second.
- **Show FPS** (off): two numbers in the upper left corner. **FPS** is how many pictures the window shows a second, up to as many as
  your screen can show. **Game** is how many new ones the game made in that second: up to about 70 while the party walks, and few when little moves.
  **F12** switches them on and off while you play, and so does a controller's left stick pressed with RT held. That lasts until you click
  this option again.
- **Stereo sound**: you hear each attack, scream and spell from the left or the right, where it happens in the picture. Those farther away are
  quieter. Music, talk, doors and menus stay in the middle. Without it, every sound comes from the middle, as loud near as far away.
- **Underground echo**: sounds echo a little in caves, mines, tunnels and sewers. Outdoors and in houses they don't.
- **MT-32 ROMs** (none): the Roland MT-32 was a music device. If you have its ROM files, **Choose a folder...** plays the music as it did.
  **No ROMs** forgets the folder.
- **GUS patches** (none): Shattered Lands also came with music for the Gravis UltraSound card, which needs that card's patch files (`.pat`).
  **Choose a folder...** is for the `ULTRASND\MIDI` folder of the original Gravis software. **Choose a .cfg file...** is for a set made for TiMidity, such as
  freepats or eawpats. **No patches** forgets them.
- **Full log** (off): writes every line to [`dsun.log`](SAVES.md#dsun-log), for a bug report. The file grows large.

You have to bring the ROMs and patches yourself. Shattered Lands plays the MT-32's music if it can, then the UltraSound's, and otherwise
the FM music of old sound cards. Wake of the Ravager's music comes from its CD either way.
