# Wake of the Ravager

Wake of the Ravager (Wake) is the second game, and a harder one from its first fight on. New characters start it at level 7, so finish Shattered Lands first if you can. Play it with [its own four](#the-sequels-own-party), with a party you make, or with [your party from Shattered Lands](#taking-the-party-to-wake-of-the-ravager). [Your first evening](FIRST-EVENING.md#if-you-start-with-wake-of-the-ravager) shows how to win that first fight.

**Back up Wake's folder before the first start.** The mod changes Wake's save files, and after that the game can't read them without the Loader. You can [change them back](#your-sequel-saves-are-converted).

## Starting the sequel

Install [both games](README.md#requirements), then press **Play Wake of the Ravager** in the Loader. If it asks for a game, choose the folder with that game's `DSUN.EXE` in it.

On Windows you can also double-click `Play Wake of the Ravager (no Loader window).bat`. If the game doesn't start that way, the reason is in `play.log`.

### Your sequel saves are converted

A saved character in Wake has no room for the mod's weapon specs. So the Loader makes that room at every start. It changes the list of characters (`CHARSAVE.GFF`), `DARKRUN.GFF`, `DARKSAVE.GFF` and every save, quick saves too. **From then on play Wake only from the Loader.** On its own, the game shows the mod's items as money bags and can stop in the middle of a fight.

The Loader copies each file before it changes it. The copy has `.42H` at the end of its name, and the next one replaces it, so keep a backup of your own too.

**To play Wake without the Loader again**, put your backup back or have the Loader change the files back. Do that before you delete the Loader. When the files change back, your characters lose their weapon specs. Open a command prompt in the Loader's folder and type this, with the path of Wake's folder in place of FOLDER:

- Windows: `py -3-64 -m dsloader.ravager narrow "FOLDER"`
- Linux: `python3 -m dsloader.ravager narrow "FOLDER"`

This copies each file first as well, with `.48H` at the end. The next start from the Loader changes them again.

## Taking the party to Wake of the Ravager

1. In the Loader, open **Options**, then **Wake of the Ravager**, and press **Take the party to Wake of the Ravager...**.
2. Choose the Shattered Lands save with your party in it. You see files here, not the names you gave. The number is the line in the save window: `SAVQ` files are the QUICK page, `SAVE` files are page 1, and `SAVB`, `SAVC` and `SAVD` files are pages 2 to 4. If you aren't sure, take the newest. The save itself isn't changed.
3. The Loader asks before it goes on. If Wake already has characters with the same names, the question lists them: **Yes** replaces them with this party, **No** keeps them and adds the party beside them, and **Cancel** stops.
4. Wait up to half a minute. Then a window lists what came across.
5. Start Wake from the Loader and choose **CREATE CHARACTERS**. Right-click an empty place, choose **ADD**, click a name and press the **ADD** button. Do this for everyone in the party. Then close the window with the arch at its lower right, and press **START GAME**.

**Playing on Dark Sun Recompiled?** Its own menu has the same button: **Obsidian Loader**, under **Transfer a party**. The **SSI transfer** beside it is for a party that never played with the mod. It turns the mod's items into money bags.

Wake's list has room for twelve characters of yours beside its own four. If too few places are free, nothing is changed: delete some characters in Wake, then try again. The Loader also keeps the list as it was, as `CHARSAVE.GFF.BAK`, then `.BAK-2` and so on.

### What comes with you

- **Your characters**, with their spells, powers, [kits](KITS.md#in-wake-of-the-ravager) and [weapon specs](WEAPON-SPECS.md#in-wake-of-the-ravager). Three to twelve months pass between the games, so some of them may be [a year older](CHARACTERS.md#ages). The dead stay dead.
- **Experience**, up to Shattered Lands' limit: 749,999 points for one class, 374,999 in each of two or 249,999 in each of three. A human who changed class brings that limit less what the old class's levels cost. The list at the end tells you what stayed behind.
- **Money.** The party's coins are divided equally among you, and the first of you takes any left over. Add everyone before you press START GAME: whoever joins after the first day brings no money. Your coins replace the 5,000 that a new game starts with.
- **Gear.** Weapons, armour and magic items keep their powers. A scroll becomes Wake's scroll or spellbook of the same spell. Quest items, and scrolls of spells that Wake hasn't got, become keepsakes, which you can only carry and sell. You can still read letters: right-click one and press **USE**. Only weapons made by a spell stay behind. [What becomes of each item](ITEMS-RAVAGER.md#shattered-lands-items-in-the-sequel) (spoilers).
- **Your story.** Wake's own people don't speak of what you did in Shattered Lands. Maps that players make for Wake can.

**Don't delete `RAVITEMS.GFF`.** It holds the items that the Loader made for Wake, and it lies beside Wake's saves. Without it your party would lose them. If it's missing, the Loader names the characters and saves that need it. [Updating from 2.21.7 or older?](README.md#updating) Copy it from the old Loader's `dos` folder.

**Did your party cross before 3.0.0?** Their letters can be read now. For their money, their story and items that a map maker changed, take them across again and start a new game. If a dead member shows as **Animated** there, load the game once. That makes them Dead, and then you can try Raise Dead.

## The sequel's own party

Press **START GAME** with no characters made and you get these four. The mod gives each of them weapon specs and, with **Kits** on, something of a kit.

| Character | Weapon specialization | With kits |
|---|---|---|
| **Gerakis**, half-giant gladiator | the long sword, the gythka and the trikal | **Wild Fighting**, as in Shattered Lands |
| **Thy'rokh**, thri-kreen fighter and fire druid | the gythka, with mastery from the start, because he is a 6th-level fighter | a **Grove Warden's AC**: 1 better for every 3 druid levels |
| **Terrannus**, human earth cleric | the long sword, which he chose for his kit | he is a **Crusader**, with a warrior's THAC0 and extra attacks with the long sword. It costs him what it costs any Crusader: one spell slot fewer at each spell level |
| **Ar'Anda**, elf preserver, psionicist and thief | | she hides like an **Elven Shadow-walker**: daylight never halves her chance. She also **casts in light armour** (leather, or armour of no material), which other preservers with several classes can't do |

The **Effects** screen lists what each of them has. Ar'Anda holds **Shadowseeker**, a short sword +1 that lets her see invisible enemies. With **New items** off she has a long sword +1 instead. Don't put that one down: she can't take it up again.

## Saves in the sequel

Saving and loading work [as in Shattered Lands](PLAYING-WITH-THE-MOD.md#saving-and-loading), quick saves and autosaves too. Two things differ:

- **F5** is the quick save. In the original game it turned the sound effects on and off. That switch is in the game menu now.
- The Loader keeps [copies of your saves under their names](LOADER.md#named-saves) in a folder of Wake's own, **Named saves (Wake of the Ravager)**. If you put one back while Wake is running, start the game again to see it.

![Wake of the Ravager's load window opened with F9 on the QUICK page (its button greyed): two quick saves named by the date and time, Quick - 15 Octavus, 08:04 and 08:06, the newest chosen, and the PAGE 1 to PAGE 4 and QUICK buttons under LOAD and EXIT](docs/ravager-save-pages.png)

## The mod in the sequel

Most of the mod works the same way in both games, [the keys](PLAYER-GUIDE.md#the-games-keys) too. A few things are different in Wake:

- **Notices** such as NO PATH FROM HERE are gone in a blink. To have more time to read them, raise **MESSAGE DELAY** in the game's options. A click or a key closes a notice at once.
- **Taking a move back.** After your last step Wake opens the **END MOVE** box. Press **Escape** to close it, then **F10** to go back to where you started.
- **Quests.** The Journal knows 43 of Wake's deeds. Most of them appear only when you have done them.
- **Names.** Many people in Wake share a face, so the Loader's Journal may show the wrong name. Put it right with **Name speaker...**.
- **Music** comes from the game's CD, so choosing a music device, MT-32 or GUS changes nothing.

[The levels](CHARACTERS.md#in-wake-of-the-ravager) go up to 30, and [the spells](MAGIC.md#wake-of-the-ravager) to the tenth. The Grey Isles, the City of Draj and the mod's other new stories are in Shattered Lands only.

### Every feature in the sequel

Everything in [Features and changes](FEATURES.md) works in both games, unless an entry names only one. In Wake these follow rules of their own:

- **Hiding.** Tyr's streets, the forest, the Jann's desert, the Silt Sea Islands, the Clouds and Limbo count as the open sky. [Ranger Boots](ITEMS-RAVAGER.md#other-worn-items-in-the-sequel) help you to move silently and the [Drakeclaw Glove](ITEMS-RAVAGER.md#shields-and-gloves-in-the-sequel) to climb.
- **Picking pockets.** A cleric who is also a thief can't do it in Wake: the USE screen has room only for Turn Undead.
- **Two books.** Read the Tome of Understanding and the Manual of Quickness in Action **during a fight**, on their reader's turn. Right-click the book in the pack, then click its icon.
- **Spells.** Lower Resistance lasts ten rounds and one more for each level. Heat Exhaustion lasts ten rounds for each level. An item that casts Focus Heat deals 2d6+6 damage.
- **Scrolls that teach** are spellbooks here. [Any defiler can drop one](FEATURES.md#defilers-scrolls).

## Places and deadlines

**Story spoilers.** The rest of this page names people, places and events in Wake.

### Travelling and shopping

- For the forest, take the road to Humbleton, which is two hours from Tyr. For the Jann Oasis, ask the caravan master at Tyr's main gate. The caravan takes ten days, and ten more to come back.
- After dark, feyrs hunt in the streets of Tyr. In Shadow Square elves trade and gamble until morning.
- You can rest at a fire ring, or in a room that you have paid for [at an inn](MAGIC.md#resting).
- Shops take 10% off on festival days. A shopkeeper's own discount, such as Tasarla's for friends of the Veiled Alliance, is added to the one for your leader's Charisma.

### House Gazit

Acar of House Gazit lives in Tyr. Once you have met him, leave the city. When you come back through a gate, Bohumir, one of his house, waits on the road.
He asks you to help against psurlons, who have found a way into the house.

- **Follow Bohumir.** He walks ahead, and comes back if you fall behind. If you say no, you can still say yes to him at the house.
- **The fight.** On Easy you face two psurlons, on Balanced three, on Hard four and on Hideous five. A rested party of level 6 or 7 can win on Balanced or Hard. On Hideous, come back later with more levels.
- **Finish it before you leave Tyr.** If you leave while a psurlon lives, the quest is over. If you have beaten them all, Acar's thanks and his chest wait for you.
- **Stop the rest.** Psurlons can come again until someone shuts their way. Look behind Acar's tapestry, in the room that opens once you have solved its puzzle.
- **The magic tapestry.** It is your only road to Magnolia's kidnappers. Think twice before you give it away.
- **The jann.** Someone you can meet there can take the whole jann camp home, but only once the camp's own troubles are settled. Do all you want to do in the camp first.

### The volcano

**Resting at the temple's fire ring sets off the eruption**, so do your resting before you go there. If you leave by the tapestry during the eruption, you can never come back to the temple. [How to get there](PLAYING-WITH-THE-MOD.md#travel-by-the-world-map).

You have two deadlines, by the game's own clock, and both depend on the [difficulty](PLAYER-GUIDE.md#difficulty).

| | Easy | Balanced | Hard | Hideous |
|---|---|---|---|---|
| In the core | 4 hours | 3 hours | 2½ hours | 2 hours |
| The escape | 90 minutes | 75 minutes | 60 minutes | 45 minutes |

The screen flashes red after each quarter of the time. Every second left at the end earns 4 experience points. On the way back through the temple you have half an hour more.

### Other deadlines and encounters

- Kell needs four hours for the crystal sword, and Elovan four hours for the gloves. Zydeko's scrolls and Xarax's potions take 8 to 36 hours.
- Romila waits for you for 15 minutes once the Lord Warrior's men have fallen.
- The Pay Schedule is in old writing. A thief may be able to read it. Anyone else needs an Intelligence of 17 or more and some luck, but can look again as often as they like. The story doesn't depend on it.
- A thief who reads the old records on Zydeko's scroll shelf earns 500 experience points and a scroll of Stone Skin.
- [The strongest spells](FEATURES.md#the-enemies-strongest-spells) come from wizards of level 14, templars of level 15 and the Lord Warrior.
- The defilers who may drop a spellbook are the Lord Warrior, El, Fermin, the Pyramid's defilers, the yuan-ti, Solurnis and Raenika.

## Shattered Lands' look in the sequel

Wake's people, monsters and furniture are redrawn in the style of Shattered Lands, and your party wears the same [class outfits](OUTFITS.md#in-wake-of-the-ravager). [The list of monsters](CREATURES.md#monsters-in-wake-of-the-ravager) marks the redrawn ones. In DOSBox the colours are still Wake's own, so a picture from Shattered Lands can look a little different. On [Dark Sun Recompiled](RECOMPILED.md#colours-and-light)'s wide screen your party, the windows and the item pictures have the colours of Shattered Lands, and the map is lighter.

The menus and icons are Shattered Lands' too. If you want Wake's menus and icons back, clear **Shattered Lands' screens and icons in Wake of the Ravager** in Options and start the game again.

## The mod's gear in the sequel

[Wake's items](ITEMS-RAVAGER.md#wake-of-the-ravagers-items) lists everything and where it is. The mod adds weapons of kinds that Wake hardly had, and armour, rings and robes. Nineteen of Wake's own items and seven psionic bracelets were in the game's files but nobody had them. Now somebody does.

**Start a new game to find it all.** In an older save the shops get the new stock once, but people and chests keep what they had.

This table has the places of the weapons that the item list groups together:

| Weapon | +1 | +2 | +3 |
|---|---|---|---|
| Short sword | metal: Notaku's stall in Tyr | obsidian: a Draxan in Tyr | metal: a body in the Crypt |
| Pick | metal: the Receptionist in the mines | stone: the crate in the Underdark's kitchen | metal: Keign on the Silt Sea Islands |
| Great axe | metal: a Draxan in Tyr | bone: a Draxan in the Pyramid | obsidian: a Miner |
| Cahulaks | bone: a Draxan who fights with them | obsidian: the Runner in the yuan-ti tunnels | bone: Tantris in El's temple |
| Polearm | metal: a Draxan in Tyr who fights with one | bone: a Draxan on the volcano's third level | bone: the dead team from Urik in the Crypt |

- **Plain weapons.** Tyr's Weaponer sells them all but the picks. The Receptionist and two other stalls have those. The Armorers sell the Bone Helm.
- **[New spells](FEATURES.md#new-wizard-spells).** Notaku in Tyr sells a spellbook for each of the six, on the second and third pages of his list. Cat's Grace costs 6,000 ceramic pieces and the others 3,000 each. Three of Wake's wizards carry one too. In an older save Notaku has room for only four.
- **Bracers of Defense.** An Armorer and a Salesperson in Tyr sell a pair of [AC 8](ITEMS.md#bracers-of-defense) for 6,000.
- **Warden's Plate** is the best metal armour in Wake except Promere's, and it doesn't slow you down as that does. The Templar who breaks the bridge in the volcano's core wears its chest piece, and looks like a Draxan. [The item list](ITEMS-RAVAGER.md#body-armour-in-the-sequel) has the places of the other three.
- **Kalaobuta**, in the templars' meeting room, leaves her things on the floor if you win her over with a charm: a spellbook of Pebble to Boulder, the Toothed Club +2, a Bracelet of Life Drain and her note.
