# Wake of the Ravager

Wake of the Ravager is the second game. Start fresh with [its party](#the-sequels-own-party), make your own or [bring your party from Shattered Lands](#taking-the-party-to-wake-of-the-ravager).

**Back up your saves before you start.** The Loader converts them. Always use it to play afterwards. The game alone can show items as money bags or stop during a fight.

## Starting the sequel

[Install both games](README.md#requirements). Click **Play Wake of the Ravager**. If asked, choose each game's folder. On Windows you can also use `Play Wake of the Ravager (no Loader window).bat`. Check `play.log` if it fails.

### Your sequel saves are converted

At each launch the Loader checks the [sequel's save folder](README.md#where-your-saves-are). It converts the roster (`CHARSAVE.GFF`), `DARKRUN.GFF`, `DARKSAVE.GFF` and saves 01–10 with prefixes SAVE, SAVB, SAVC, SAVD or SAVQ. It skips converted files and copies with other names.

Each conversion backs up the file first, for example as `CHARSAVE.GFF.42H`. A later conversion **replaces that backup**. Keep separate copies.

**Before removing the Loader or playing without it**, restore your original files or convert back. Converting back drops weapon specializations and backs up each file as `NAME.48H`. In the Loader folder run the command for your system. Replace FOLDER with the sequel's game folder.

- Windows `py -3-64 -m dsloader.ravager narrow "FOLDER"`
- Linux `python3 -m dsloader.ravager narrow "FOLDER"`

Starting through the Loader again converts them again.

## Taking the party to Wake of the Ravager

In the Loader, open **Options → Wake of the Ravager**. Click **Take the party to Wake of the Ravager...**. In Dark Sun Recompiled use **Transfer a party → Obsidian Loader**. SSI transfer can turn mod items into money bags.

1. Choose the Shattered Lands save that holds your party. The Loader copies them to Wake's list of available characters (the roster).
   Your original save stays as it was.
2. The Loader asks whether to go on. If the roster already has characters of the same names, it lists
   them: **Yes** replaces them with this party, **No** keeps them and puts the party in free places,
   and **Cancel** stops.
3. A window lists what came across.
4. Start Wake of the Ravager from the Loader and **ADD** the party on its CREATE CHARACTERS screen.

The Loader reserves four places for the supplied characters and can import up to twelve others. If there isn't room, remove unwanted characters in the sequel and try again. A failed transfer leaves the roster alone. Each transfer saves the previous roster as `CHARSAVE.GFF.BAK`, then `.BAK-2` and so on.

### What comes with you

- **Experience.** Each member can bring 749,999 XP in one class, 374,999 each in two or 249,999 each in three. For humans who changed class, subtract the XP needed for the old levels from the cap. The transfer report shows any excess.
- **Characters.** You keep spells, [kits](KITS.md#in-wake-of-the-ravager) and [weapon choices](WEAPON-SPECS.md#in-wake-of-the-ravager). Dead members stay dead. The game rolls 3 to 12 months once for everyone. Each member has that many chances in twelve to [age a year](FEATURES.md#ages-and-magical-aging).
- **Money.** Imported members split your coins equally. The first gets the remainder. Add them on day one to collect their shares in place of the starting 5,000. Late arrivals bring nothing. Renaming a member preserves the share. Each pays once per new game, even if you reload or remove and add them again.
- **Story.** Custom maps can use past decisions. The first member with a history supplies it. The sequel's own dialogue stays the same. Check the dice log for the story and money on day one.
- **Gear.** Bring everything except weapons made by spells. Weapons keep their kind and material. Map makers' changes carry over. Some names shorten to about 18 letters. Use **USE** to read letters. Scrolls for missing spells and old quest objects become keepsakes. See [imported items](ITEMS-RAVAGER.md#shattered-lands-items-in-the-sequel).

**Location spoilers for Shattered Lands.** Grey's Scale chest and helm become metal pieces of equal protection. The silt runners' weapons become a javelin and a bone short sword. Last Word stays cursed. The Judge's Collar becomes a necklace. Draj gear keeps its powers, including Moonlight's night bonus. The Golem's Heart is a keepsake.

Keep `RAVITEMS.GFF` with the saves. When [updating](README.md#updating) from 2.21.7 or earlier, copy it from the old Loader's `dos` folder too. If it's missing, check the launch warning for affected saves and members before transferring again. For transfers before 3.0.0, letters work on load. Transfer again and start fresh for changed items, money and history.

## The sequel's own party

Start a new game for full spell slots. Loading keeps the slots left. Check **Effects** for each member's bonuses.

| Character | Weapon specialization | With kits |
|---|---|---|
| **Gerakis**, half-giant gladiator | the long sword, the gythka and the trikal | **Wild Fighting**, as in Shattered Lands |
| **Thy'rokh**, thri-kreen fighter and fire druid | the gythka (mastery at once: he is a 6th-level fighter) | a **Grove Warden's AC**: 1 better for every 3 druid levels |
| **Terrannus**, human earth cleric | the long sword, his kit's chosen weapon spec | a **Crusader** (a warrior's THAC0, expertise with the long sword, a warrior's extra attacks), at the kit's full cost: one fewer spell slot at each spell level |
| **Ar'Anda**, elf preserver, psionicist and thief | | the **Elven Shadow-walker's** hiding (never halved in daylight), and she **casts in light armour** (leather, or of no material), though a multiclass preserver |

On start or load Terrannus holds his sword on the right and shield on the left. With **New items**, Ar'Anda gets Shadowseeker, a short sword +1 that reveals invisible creatures. If there's no room for another effect, try loading later. Until then, or with the option off, she keeps her long sword +1. She can't equip it again once she puts it down.

## Saves in the sequel

Use **RESTART** to return to the title even in combat.

- When you [load a game](PLAYING-WITH-THE-MOD.md#saving-and-loading), PgUp and PgDn skip empty pages.
  Close QUICK to return to your last regular page. Long area names can take the place of the time on autosaves.
- Restore [named saves](LOADER.md#named-saves) from **Named saves (Wake of the Ravager)**.
  The Loader converts them as needed. Restart to see them.
- With quick saves on, F5 saves your game. Use the game menu to change sound effects.

![Wake of the Ravager's load window opened with F9 on the QUICK page (its button greyed): two quick saves named by the date and time, Quick - 15 Octavus, 08:04 and 08:06, the newest chosen, and the PAGE 1 to PAGE 4 and QUICK buttons under LOAD and EXIT](docs/ravager-save-pages.png)

## The mod in the sequel

- Click to skip a film or the narrated opening. Raise **MESSAGE DELAY** for up to eight extra seconds to read notices. Click or press a key to dismiss one.
- See [the map controls](PLAYER-GUIDE.md#the-games-keys) and [how to open a body](PLAYER-GUIDE.md#playing).
- To undo a move after your last step, close **END MOVE** with **Escape**, then press **F10**.
- **Journal → Quests** tracks 43 deeds. Six can appear before you finish them.
- If people share a portrait, use **Name speaker...** to label it. Each game keeps its own names.
- At creation, **DONE** offers spells, then powers, then weapons. **EXIT** lets the game finish. **EDIT** keeps powers if classes and disciplines stay the same.
- A new warrior gets a +1 weapon of the first kind chosen. Twohand Sword and Crystal Sword share a choice. Bloodletter counts as a long sword.

See [starting levels and advancement](CHARACTERS.md#in-wake-of-the-ravager), [magic](MAGIC.md) and [the dice log](DICE-LOG.md#in-wake-of-the-ravager).

### Every feature in the sequel

Use [Features and changes](FEATURES.md) for the full list. These details matter in Wake.

- For hiding, Tyr's streets, the forest, the Jann's desert, the Silt Sea Islands, the Clouds and Limbo count as outdoors. See [Ranger Boots](ITEMS-RAVAGER.md#other-worn-items-in-the-sequel) and [Drakeclaw Glove](ITEMS-RAVAGER.md#shields-and-gloves-in-the-sequel) for skill bonuses.
- A cleric/thief sees Turn Undead instead of the purse on USE. Right-clicking the purse gives no description. No weapon here earns experience points (XP) for theft.
- Lower Resistance lasts 10 rounds plus one per level. Heat Exhaustion gives −2 to hit and to saves for ten rounds per level with no save. Focus Heat from an item deals 2d6+6 damage.
- Read the Tome of Understanding or Manual of Quickness in Action **in combat**, on the reader's turn. Right-click it in the pack and click its icon. See [when and how to learn from spellbooks](MAGIC.md#learning-preserver-spells).
- The sequel uses CD music. MT-32 and GUS settings have no effect.
- When changing class to preserver, choose four starting spells, or five as a Scholar.
- **New spells** takes effect next launch. With [Defilers' scrolls](FEATURES.md#defilers-scrolls), enemies can drop teaching spellbooks worth 3,000 per spell level.

**Story spoilers ahead.** The rest of this page names people, places and timed events.

#### Travelling and shopping

- The caravan from Tyr goes to the Jann Oasis. For the forest, take the road to Humbleton.
  Check [travel times](PLAYING-WITH-THE-MOD.md#travel-and-waiting) before setting out.
- At night watch for feyrs in Tyr. Visit Shadow Square to trade or gamble, or [rest at an inn](MAGIC.md#resting).
- The year is Wind's Reverence. Shops give 10% off on festivals. Personal discounts such as Tasarla's for the Veiled Alliance add to the leader's Charisma discount. There are no arena prizes.

#### The volcano

**Resting at the fire ring triggers the eruption.** If you leave by tapestry during the eruption, you lose the temple for good.
See [how to get there](PLAYING-WITH-THE-MOD.md#travel-by-the-world-map).

There are two countdowns on the game clock. Read the times from easiest to hardest difficulty.

1. In the core you have **4, 3, 2½ or 2 hours**. A red flash marks each quarter of the countdown.
2. To escape you have **90, 75, 60 or 45 minutes**.

Each second left on the two countdowns earns 4 XP. On the way back through the temple you have half an hour.

#### Other deadlines and encounters

- Allow four hours for Kell's sword or Elovan's gloves and 8–36 hours for Zydeko's scrolls or Xarax's potions.
- Romila waits 15 minutes after the Lord Warrior's men fall.
- A thief tries Read Languages on the Pay Schedule first. Otherwise, or on failure, roll a twenty-sided die at or below Intelligence minus 16. Look again to retry. Reading it changes no quest. A thief who reads Zydeko's shelf records earns 500 XP and a Stone Skin scroll once per game.
- With [strongest spells](FEATURES.md#the-enemies-strongest-spells), watch for six spells from level 14 wizards, level 15 templars and the Lord Warrior. Defilers include the Lord Warrior, El, Fermin, the Pyramid's defilers, the Yuan-ti, Solurnis and Raenika.

## Shattered Lands' look in the sequel

For the sequel's menus and icons, clear **Shattered Lands' screens and icons in Wake of the Ravager** in Options and restart. See [class outfits](OUTFITS.md#in-wake-of-the-ravager).

## The sequel's figures redrawn

The [monster list](CREATURES.md#monsters-in-wake-of-the-ravager) marks the redrawn creatures.

## The mod's gear in the sequel

Look up [gear, effects and locations](ITEMS-RAVAGER.md#wake-of-the-ravagers-items).

For the weapons grouped together in the item list, use this table. Read across for the bonus you want.

| Weapon | +1 | +2 | +3 |
|---|---|---|---|
| Short Sword | Metal, Notaku in Tyr | Obsidian, a Draxan in Tyr | Metal, a body from Urik in the Crypt |
| Pick | Metal, the mines' Receptionist | Stone, the kitchen crate in the Underdark on the third mine level, with Warden's Arms | Metal, Keign on the Silt Sea Islands |
| Great Axe | Metal, a Draxan in Tyr | Bone, a Draxan in the Pyramid | [Miner](ITEMS-RAVAGER.md#magic-weapons-in-the-sequel) |
| Cahulaks | Bone, a Draxan who uses them | Obsidian, the Runner in the yuan-ti tunnels | [Tantris](ITEMS-RAVAGER.md#magic-weapons-in-the-sequel) |
| Polearm | Metal, a Draxan with a polearm in Tyr | Bone, a Draxan on the volcano's third level | [Urik team](ITEMS-RAVAGER.md#magic-weapons-in-the-sequel) |

The weaponer sells the plain weapons except picks. Try the receptionist or two other stalls for those. Armourers sell the Bone Helm.

Start a new game for all the loot, including Warden's Plate and Chitinward +1. The bridge guard carrying the chest piece appears as a Draxan. Warden's Plate doesn't slow you down. Older saves keep existing names, bracers, chest contents and people's gear. Shops get new stock once. Bought items stay sold.

- With **New spells**, look after the Short Sword +1 on pages two and three at Notaku's. Cat's Grace costs 6,000. Erdlu Claw, Fogbolt, Reflected Image, Spook and Friends cost 3,000 each. Only four fit in an older game. Three wizards also carry Fogbolt, Spook or Reflected Image. Learn [high-level spells](FEATURES.md#nine-high-level-wizard-spells-wake-of-the-ravager) when you gain a level.
- With **New items**, the Armorer and a Salesperson sell AC 8 [bracers](ITEMS.md#bracers-of-defense) for 6,000 instead of AC 9. Older saves offer both.
- If you charm Kalaobuta in the templars' meeting room, look where she stood for Pebble to Boulder, Toothed Club +2, Bracelet of Life Drain and her note.

## The sequel's colours

Wake keeps its own colours, even on pictures from Shattered Lands.

## Not in the sequel yet

Shattered Lands quests stay in that game. You can still bring their rewards across.
