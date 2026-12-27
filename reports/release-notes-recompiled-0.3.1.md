Dark Sun Recompiled runs *Dark Sun: Shattered Lands* and *Wake of the Ravager* on Windows and Linux without DOSBox. From 0.3.1 alpha, both games warn you if they find damage in a new save before it takes the older one's place.

**This is an alpha.** Keep your DOSBox install and back up your saves.

## Your saved games and your things

- **Both games, with or without the mod.** After a save failed, the next one could look good and never load. The program now checks that it can read the list of what's in the save. If it can't, choose **Keep older** and save once more. If it happens again, restart the game and load your last good save. **Save anyway** replaces the older save with the damaged one.
- **Both games on Linux.** If two slots were linked to the same save, writing to one could cost you the other. They now get separate copies. A link to a drive that's off no longer keeps you from using the other slots.
- **Both games with the mod.** This download includes Obsidian Edition 3.0.1. Chests and bags left on the ground keep what you put in them when the area fills up. Swap something for an item on the ground and yours lands where that one lay. If a gift won't fit in your pack, another party member takes it. If nobody has room, the game tells you it fell.

## Where you couldn't go on

- **Both games, in the wide view.** A few ways out lay just beyond the first row or column you could see. Click the last visible squares to go through. The menu button also moves aside for doorways, as in the Upper Mines in Wake of the Ravager.
- **Shattered Lands, with the mod.** Saying No to planting the seed at the Sand Oasis no longer stops the game. Starting with a smaller party after RESTART no longer freezes the game.
- **Wake of the Ravager, with the mod.** The mine car ride to the Hourglass no longer leaves the game stuck. Opening SAVE or LOAD after adding somebody from farther down the ADD list could also stop the game. That's fixed too.

<!-- Pending. Add a line here if the Wake of the Ravager fight turn that stops taking orders is fixed. -->

## What's new in both games

- **From this version on, the start screen tells you when a newer release is out.** A button takes you to its page. The program asks GitHub for the version number. It doesn't download the update. **Stop telling me** turns the notice off.
- **F12** shows the frames a second in the corner. The first number counts the pictures the window draws. The second counts new pictures from the game. Press F12 again to hide them. On a controller, hold RT and press the left stick.
- **On a ROG Ally**, a tip tells you when to switch the controls from Desktop to Gamepad.

<!-- Pending. Add a line here if the view changes to move only for what you can't see. -->

**With Obsidian Edition, in both games**

- **Hold Alt outside a fight and click a name** to reach something behind a person. The names and gold rings now reach across the wide view. On a controller, hold LT and press A. The Keys page lists the buttons while the controller is connected.
- **In a fight**, the chance to hit, spell names and “Miss” stay with the figures as the map moves. They make room for one another and the combat log.

A thief who is already hidden stays hidden when they wait in a fight. There's one try to hide each round.

The rest of the mod's changes are in [Obsidian Edition 3.0.1's notes](https://github.com/daaki85/darksun-obsidian-edition/releases/tag/v3.0.1).

## Main fixes

**In the wide view, both games**

- Click a distant spot on clear ground and the party heads for it. A wall at the edge of the original picture could make the game say there was no path.
- Scrolling stops at the map's edge. After you click a way out, the pointer at the edge no longer scrolls the party out of sight in the next area.
- The mouse pointer is back when you level up. The windows for spells, powers and changing class no longer fill the screen.
- A blow's red burst stays bright. Arrows passing over a figure at rest stay sharp.

**With the mod, both games**

- The party walks at its old pace again. A first step or a blow could take up to a second to begin.
- In a fight, **R** once again marks the squares you can reach. You can point at and attack a foe behind the open combat log.
- On the wide creation screen, the spells and powers you picked carry over to the new character. Choices you gave up with EXIT stay cancelled.

**Shattered Lands**

- With the mod, the music plays on under the Journal, calendar, Keys page and world map.

**Wake of the Ravager**

- The ending film could play with a black picture. You can see it again.
- The whole wide picture fades as you rest. With the mod, shadows no longer turn green as you enter an area.

## Getting started

1. Install your GOG copies. You need both games for Obsidian Edition. Without the mod, the game you want to play is enough.
2. Download 0.3.1 alpha for Windows or Linux below. Unzip it into a new, empty folder beside the old one.
3. Start Dark Sun Recompiled. **Updating the mod?** On the first start, press an **OBSIDIAN EDITION** button and choose **New version**. This copies your old settings, named saves, Journal and own maps. If it doesn't ask, follow the [upgrade checklist](https://github.com/daaki85/darksun-obsidian-edition/blob/v3.0.1/obsidian-edition/README.md#updating) before you play. Your game saves stay where they are.
4. To play without the mod, pick the plain game instead. If the program can't find a game, click its button and show it the game's folder.
5. The first time you start each game, click **Build it**. Your computer builds the game from your own copy.

<!-- Pending. Add a line to the first start instructions if the faster build is confirmed for release. -->

[The guide to playing](https://github.com/daaki85/darksun-recompiled/blob/v0.3.1-alpha/docs/PLAYING.md) covers the wide view, controllers, music and switching between Recompiled and DOSBox. The [changelog](https://github.com/daaki85/darksun-recompiled/blob/v0.3.1-alpha/CHANGELOG.md) has the full list of changes.

## Known issues

- **Both games.** If the game stops because the first build left something out, the next start offers to build it again.
- **Wake of the Ravager.** At the two widest zoom steps, figures at rest near the edge of the picture can move a little late.

## Reporting a problem

[Open an issue](https://github.com/daaki85/darksun-recompiled/issues) with the game, what you were doing and the log. If the build failed, include the build log too. With the mod, the Loader's freeze report helps most.
