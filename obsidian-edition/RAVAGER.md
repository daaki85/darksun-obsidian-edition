# Wake of the Ravager

Wake of the Ravager (Wake) is the second game. It is harder from its first fight on, so finish Shattered Lands first if you can. You can play Wake with [your party from Shattered Lands](#taking-the-party-to-wake-of-the-ravager), with [the four ready-made characters](#the-sequels-ready-made-party) or with characters you make. New characters start at level 7, or at level 6 or 7 in each class if they have several. The [quick start guide](FIRST-EVENING.md#if-you-start-with-wake-of-the-ravager) shows how to win that first fight.

**Back up Wake's folder before the first start.** The mod changes Wake's save files, and after that the game can't read them without the Loader. You can [change them back](#your-sequel-saves-are-converted).

## Starting the sequel

Install [both games](README.md#requirements), then press **Play Wake of the Ravager** in the Loader. If it asks for a game, choose the folder with that game's `DSUN.EXE` in it.

On Windows you can also double-click `Play Wake of the Ravager (no Loader window).bat`. If the game doesn't start that way, the reason is in `play.log`.

### Your sequel saves are converted

Wake's files have no place to note a character's [chosen weapons](WEAPON-SPECS.md), so the Loader adds one. It does this at every start, to every save, quick saves too, and to the list of characters (`CHARSAVE.GFF`), `DARKRUN.GFF` and `DARKSAVE.GFF`. **From then on play Wake only from the Loader.** Started any other way, the game shows the mod's items as money bags and can stop in the middle of a fight.

The Loader copies each file before it changes it. The copy has `.42H` at the end of its name, and the next one replaces it, so make a backup yourself too.

**To play Wake without the Loader again**, put your backup back or have the Loader change the files back. Do that before you delete the Loader. When the files change back, your characters lose their weapon specs and weapon expertise.

Close the game and the Loader, and back up [the folder with your Wake saves](SAVES.md#where-your-saves-are). Then open a command prompt in the Loader's folder and type this. In place of FOLDER put the path of the folder that holds the saves, which is usually Wake's game folder:

- Windows: `py -3-64 -m dsloader.ravager narrow "FOLDER"`
- Linux: `python3 -m dsloader.ravager narrow "FOLDER"`

This copies each file first as well, with `.48H` at the end. The next start from the Loader changes them again.

*Do you play through RecompLauncher or with `--data`?* Then the mod keeps your Wake saves in the data folder, in `saves/wakeofravager-obsidian`, and the game without the mod reads `saves/wakeofravager`. Put any files that are already in `saves/wakeofravager` somewhere safe. Then copy the list of characters (`CHARSAVE.GFF`) and the page 1 saves you want (`SAVE01.SAV` to `SAVE10.SAV`) there from the other folder, and use `saves/wakeofravager` as FOLDER.

## Taking the party to Wake of the Ravager

1. In the Loader, open **Options**, then **Wake of the Ravager**, and press **Take the party to Wake of the Ravager...**.
2. Choose the Shattered Lands save with your party in it. The window opens the folder with your newest save. In [**Named saves**](LOADER.md#named-saves), look for the name you gave it. In [the game's saves folder](SAVES.md#where-your-saves-are) you see files instead. The number is the line in the save window: `SAVQ` files are the QUICK page, `SAVE` files are page 1, and `SAVB`, `SAVC` and `SAVD` files are pages 2 to 4. The save itself isn't changed.
3. The Loader asks before it goes on. If Wake already has characters with the same names, the question lists them: **Yes** replaces them with this party, **No** keeps them and adds the party beside them, and **Cancel** stops. Each member of your party replaces only one of them: if Wake has two characters of one name and you bring one, the second stays, but if you bring two, both are replaced.
4. Wait up to half a minute. Then a window lists what came across.
5. Start Wake from the Loader and choose **CREATE CHARACTERS**. Right-click an empty place, choose **ADD**, click a name and press the **ADD** button. Do this for everyone in the party. Then close the window with the arch at its lower right, and press **START GAME**.

**Playing on Dark Sun Recompiled?** Its own menu has the same button: **Obsidian Loader**, under **Transfer a party**. The **SSI transfer** beside it is for a party that never played with the mod. It turns the mod's items into money bags.

The Loader can use 16 places of Wake's list for a transfer, and the four characters who are on Wake's ADD list from the start take four of them. They aren't [the four you play without making a party](#the-sequels-ready-made-party). If too few places are free, nothing is changed: delete some characters in Wake, then try again. The Loader also keeps the list as it was, as `CHARSAVE.GFF.BAK`, then `.BAK-2` and so on.

### What comes with you

- **Your characters**, with their spells, powers, [kits](KITS.md#in-wake-of-the-ravager) and [chosen weapons](WEAPON-SPECS.md#in-wake-of-the-ravager). Four spells stay behind, because Wake hasn't got them: Monster Summoning I, II and III and Black Tentacles. Three to twelve months pass between the games, so some of them may be [a year older](CHARACTERS.md#ages). The dead stay dead.
- **Experience**, up to Shattered Lands' limit: 749,999 points for one class, 374,999 in each of two or 249,999 in each of three. A human who changed class can bring that much in both classes together, so what the old class's levels cost is taken off the limit. The list at the end tells you what stayed behind.
- **Money.** The party's coins are divided equally among you, and the first of you takes any left over. Add everyone before you press START GAME: whoever joins after the first day brings no money. Your coins replace the 5,000 that a new game starts with. If the party has already spent or earned something, they are added to what it has.
- **Gear.** Weapons, armour and magic items keep their powers. A scroll becomes Wake's scroll or spellbook of the same spell. Quest items, and scrolls of spells that Wake hasn't got, become keepsakes, which you can only carry and sell. You can still read letters: right-click one and press **USE**. Only weapons made by a spell stay behind. [What becomes of each item](ITEMS-RAVAGER.md#shattered-lands-items-in-the-sequel) (spoilers).
- **Your story.** The people in Wake don't speak of what you did in Shattered Lands. Maps that players make for Wake can.

**Don't delete `RAVITEMS.GFF`.** It holds the items that the Loader made for Wake, and it lies beside Wake's saves. Without it your party would lose them. If it's missing, the Loader names the characters and saves that need it. [Updating from 2.21.7 or older?](SAVES.md#updating) Copy it from the old Loader's `dos` folder.

**Did your party cross before 3.0.0?** Their letters can be read now. For their money, their story and items that a map maker changed, take them across again and start a new game. If a dead member shows as **Animated** there, load the game once. That makes them Dead, and then you can try Raise Dead.

## The sequel's ready-made party

If you press **START GAME** before you have made any characters, you play these four. The mod gives them weapon specs or weapon expertise. With **Kits** on, each of them also has a kit or part of one.

| Character | Chosen weapons | With kits |
|---|---|---|
| **Gerakis**, half-giant gladiator | He has a weapon spec in the long sword, the double spear and the trikal. | He has **Wild Fighting**, as in Shattered Lands. |
| **Thy'rokh**, thri-kreen fighter and fire druid | He has a weapon spec in the gythka. It is already mastery, because he is a 6th-level fighter. | He has a **Grove Warden's AC**, which is 1 better for every 3 druid levels. |
| **Terrannus**, human earth cleric | He has weapon expertise with the long sword, from his kit. | He is a **Crusader**, so he has a warrior's THAC0 and extra attacks with the long sword. Like any Crusader, he has one spell slot fewer at each spell level. |
| **Ar'Anda**, elf preserver, psionicist and thief | She has none. | She hides like an **Elven Shadow-walker**, so daylight never halves her chance. She can also **cast in light armour** (leather, hide or silk). Other preservers with several classes can't. |

The **Effects** screen lists what each of them has. Ar'Anda holds **Shadowseeker**, a short sword +1 that lets her see invisible enemies. With **New items** off she has a long sword +1 instead. Don't put that one down: she can't take it up again.

## Saves in the sequel

Saving and loading work [as in Shattered Lands](PLAYING-WITH-THE-MOD.md#saving-and-loading), quick saves and autosaves too. Two things differ:

- **F5** is the quick save. In the original game it turned the sound effects on and off. That switch is in the game menu now.
- The Loader keeps [copies of the saves on pages 1 to 4 under their names](LOADER.md#named-saves) in a separate folder for Wake, **Named saves (Wake of the Ravager)**. If you put one back while Wake is running, start the game again to see it.

![Wake of the Ravager's load window opened with F9 on the QUICK page (its button greyed): two quick saves named by the date and time, Quick - 15 Octavus, 08:04 and 08:06, the newest chosen, and the PAGE 1 to PAGE 4 and QUICK buttons under LOAD and EXIT](docs/ravager-save-pages.png)

## The mod in the sequel

Most of the mod works the same way in both games, [the keys](PLAYER-GUIDE.md#the-games-keys) too. A few things are different in Wake:

- **Notices** such as NO PATH FROM HERE are gone in a blink. To have more time to read them, raise **MESSAGE DELAY** in the game's options. A click or a key closes a notice at once.
- **Taking a move back.** After your last step Wake opens the **END MOVE** box. Press **Escape** to close it, then **F10** to go back to where you started.
- **Quests.** Most of Wake's deeds appear in [the Journal](LOADER.md#the-journal-tab) only when you have done them.
- **Names.** Many people in Wake share a face, so the Loader's Journal may show the wrong name. Put it right with **Name speaker...**.
- **Music** comes from the game's CD, so choosing a music device, MT-32 or GUS changes nothing.

[The levels](CHARACTERS.md#in-wake-of-the-ravager) go up to 30, and [the spells](MAGIC.md#wizard-spells-of-level-6) to the tenth. The Grey Isles and the City of Draj are in Shattered Lands only.

### Every feature in the sequel

[Mod features](FEATURES.md) tells for each feature which game has it. Most work in both, but these are different in Wake. **Spoilers:** they name some places and finds.

- **Hiding.** Tyr's streets, the forest, the Jann's desert, the Silt Sea Islands, the Clouds and Limbo count as the open sky. [Ranger Boots](ITEMS-RAVAGER.md#other-worn-items-in-the-sequel) help you to move silently and the [Drakeclaw Glove](ITEMS-RAVAGER.md#shields-and-gloves-in-the-sequel) to climb.
- **Picking pockets.** A cleric who is also a thief can't do it in Wake: the USE screen has room only for Turn Undead.
- **Two books.** Read the Tome of Understanding and the Manual of Quickness in Action **during a fight**, on their reader's turn. Right-click the book in the pack, then click its icon.
- **Spells.** Lower Resistance lasts ten rounds and one more for each level. Heat Exhaustion lasts ten rounds for each level. An item that casts Focus Heat deals 2d6+6 damage, or half with a save.
- **Scrolls that teach** are spellbooks here. [Some defilers](#other-deadlines-and-encounters) may drop one.

## Places and deadlines

**Story spoilers.** The rest of this page names people, places and events in Wake.

### Travelling and shopping

- For the forest, take the road to Humbleton, which is two hours from Tyr. For the Jann Oasis, ask the caravan master at Tyr's main gate. The caravan takes ten days, and ten more to come back.
- You can rest at a fire ring, or in a room that you have paid for [at an inn](MAGIC.md#resting).
- Shops take [up to 10% more off](PLAYING-WITH-THE-MOD.md#shops) on festival days. Some shopkeepers have another reason to lower the price: Tasarla does it for friends of the Veiled Alliance. That comes on top of the discount for your leader's Charisma.

### Tyr at night

This happens only with the option [Day and night](PLAYING-WITH-THE-MOD.md#day-and-night) on, between 18:00 and 06:00.

- **Feyrs.** Once a night one to four feyrs hunt in Tyr, near the Pyramid, in the middle street or on the south road. Each has 18 HP and AC 2, bites for 1d4 and is worth 975 XP. If you fail a save against spells, which has +2 here, you flee from them for 2d6 rounds.
- **The Great Feyr.** Every third night, but never the first time, one Great Feyr comes instead. It has 100 HP, AC −2 and four bites for 2d6, and is worth 13,000 XP.
- At dawn those that are left disappear, and give no XP. Once the Mistress of the Garden is dead, no more come.
- **Shadow Square.** Elves dance there, while the usual shops and quests go on. The Elven Gambler bets you 5, 20 or 50 ceramic pieces on two dice each, and wins a tie. South of the fire, the Night Trader sells [twelve things](ITEMS-RAVAGER.md#scrolls-spellbooks-bracelets-potions-and-fruit-in-the-sequel). What you buy is there again the next evening. If you attack one elf, they all run. They come back at night, once you have been there by day.

### House Gazit

Acar of House Gazit lives in Tyr. Once you have met him, leave the city. When you come back through a gate, Bohumir, one of his house, waits on the road.
He asks you to help against psurlons, who have found a way into the house.

- **Follow Bohumir.** He walks ahead, and comes back if you fall behind. If you say no, you can still say yes to him at the house.
- **The fight.** On Easy you face two psurlons, on Balanced three, on Hard four and on Hideous five. A rested party of level 6 or 7 can win on Balanced or Hard. On Hideous, come back later with more levels.
- **Defeat the first attackers before you leave Tyr.** If you leave while one of them lives, the quest is over. If you have beaten them all, Acar's thanks and his chest wait for you.
- **Stop more psurlons coming through.** Look behind Acar's tapestry, in the room that opens once you have solved its puzzle. Once their way is shut, go back to Acar for your reward.
- **The magic tapestry.** It is your only road to Magnolia's kidnappers. Think twice before you give it away.
- **The jann.** Someone you can meet there can take the whole jann camp home, but only once the camp's own troubles are settled. Do all you want to do in the camp first.

### The volcano

**Resting at the temple's fire ring sets off the eruption**, so do your resting before you go there. If you leave by the tapestry during the eruption, you can never come back to the temple. [How to get there](PLAYING-WITH-THE-MOD.md#travel-by-the-world-map).

You have two deadlines on the game's clock, and both depend on the [difficulty](PLAYER-GUIDE.md#difficulty).

| | Easy | Balanced | Hard | Hideous |
|---|---|---|---|---|
| In the core | 4 hours | 3 hours | 2½ hours | 2 hours |
| The escape | 90 minutes | 75 minutes | 60 minutes | 45 minutes |

The screen flashes red after each quarter of the time. When you come back to the temple, you have half an hour to get out, however much time you had left. Every second that was left in the core, and every second left at the end, earns 4 experience points.

### Other deadlines and encounters

- Kell needs four hours for the crystal sword, and Elovan four hours for the gloves. Zydeko's scrolls and Xarax's potions take 8 to 36 hours.
- Romila waits for you for 15 minutes once the Lord Warrior's men have fallen.
- The Pay Schedule is in old writing. A thief may be able to read it. Anyone who can't, a thief too, needs an Intelligence of 17 or more and some luck. You can look again as often as you like. The story doesn't depend on it.
- The first thief who reads the old records on Zydeko's scroll shelf earns 500 experience points and a scroll of Stone Skin.
- [The strongest spells](FEATURES.md#the-enemies-strongest-spells) come from wizards of level 14, templars of level 15 and the Lord Warrior.
- The defilers who may drop a spellbook are the Lord Warrior, El, Fermin, the Pyramid's defilers, the yuan-ti, Solurnis and Raenika.

## Shattered Lands' look in the sequel

Wake's people, monsters and furniture are redrawn in the style of Shattered Lands, and your party wears the same [class outfits](OUTFITS.md#in-wake-of-the-ravager). [The list of monsters](CREATURES.md#monsters-in-wake-of-the-ravager) marks the redrawn ones. In DOSBox the colours are still Wake's, so a picture from Shattered Lands can look a little different. On [Dark Sun Recompiled](RECOMPILED.md#colours-and-light), your party, the windows and the item pictures have the colours of Shattered Lands, and the map is lighter.

The menus and icons are Shattered Lands' too. If you want Wake's menus and icons back, clear **Shattered Lands' screens and icons in Wake of the Ravager** in Options and start the game again.

## The mod's gear in the sequel

The mod adds weapons, armour, rings and robes to Wake. It also puts in people's hands what lay unused in the game's files. [Wake's items](ITEMS-RAVAGER.md#wake-of-the-ravagers-items) lists everything and where it is.

**Start a new game to find it all.** In an older save the shops get the new stock once, but people and chests keep what they had.
