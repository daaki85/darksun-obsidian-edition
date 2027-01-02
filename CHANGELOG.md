# Changelog

What changed in Obsidian Edition (called Templar's Ledger up to 1.2.0), pull
request by pull request, newest first: the record for developers and testers.
For what a release brings, read its notes, in [`release-notes`](release-notes);
for every change from the original game in one page, [the patch
notes](PATCH-NOTES.md). Pull request #487 (2.20.0) and older are in [the
archive](CHANGELOG-archive.md).

**Entries are kept short from now on:** what changed and why, in a few lines a
pull request. The detail (addresses, byte counts, test names) is in the commits
and the DEVELOPMENT pages, and research in `reports/`. The longer entries below
were written before this rule and are kept as they are.

**Headings.** Work on the branch `obsidian-edition` not yet merged to `main` is
under "## Unreleased (branch `obsidian-edition`)"; when its pull request is
merged, that heading becomes "## Pull request #N (merged DATE)", with "merged
DATE" a link to the pull request. A release's entry starts with the line
"Obsidian Edition X", its release notes linked after it in brackets.

**Sections**, each a bold line: **New**, **Changed**, **Fixed**, **Docs** (the
documentation) and **Dev** (tests, tools, the playtest kit, the build). A label
may name the part it is about (**Fixed: the game**, **Fixed: DSCLOG**) or say
where the changes came from, in brackets.

Releases, newest first (2.20.0 and older in the archive):
[3.0.9](#pull-request-2124-merged-2027-01-02) (#2124), [3.0.8](#pull-request-2067-merged-2027-01-01) (#2067), [3.0.7](#pull-request-2026-merged-2026-12-31) (#2026), [3.0.6](#pull-request-2016-merged-2026-12-30) (#2016), [3.0.5](#pull-request-2005-merged-2026-12-30) (#2005), [3.0.4](#pull-request-1907-merged-2026-12-29) (#1907), [3.0.3](#pull-request-1884-merged-2026-12-29) (#1884), [3.0.2](#pull-request-1880-merged-2026-12-28) (#1880), [3.0.1](#pull-request-1855-merged-2026-12-27) (#1855), [3.0.0](#pull-request-1206-merged-2026-12-26) (#1206), [2.21.7](#pull-request-1155-merged-2026-12-19) (#1155), [2.21.6](#pull-request-919-merged-2026-12-18) (#919), [2.21.5](#pull-request-813-merged-2026-12-15) (#813), [2.21.4](#pull-request-764-merged-2026-12-13) (#764), [2.21.3](#pull-request-694-merged-2026-12-10) (#694), [2.21.2](#pull-request-681-merged-2026-12-08) (#681), [2.21.1](#pull-request-658-merged-2026-12-08) (#658), [2.21.0](#pull-request-654-merged-2026-12-07) (#654), [2.20.4](#pull-request-560-merged-2026-12-02) (#560), [2.20.3](#pull-request-554-merged-2026-12-02) (#554), [2.20.2](#pull-request-543-merged-2026-12-02) (#543), [2.20.1](#pull-request-515-merged-2026-12-01) (#515), [2.20.0](CHANGELOG-archive.md#pull-request-487-merged-2026-11-30) (#487), [2.19.2](CHANGELOG-archive.md#pull-request-127-merged-2026-11-20) (#127), [2.19.1](CHANGELOG-archive.md#pull-request-124-merged-2026-11-20) (#124), [2.19.0](CHANGELOG-archive.md#pull-request-119-merged-2026-11-19) (#119), [2.18.0](CHANGELOG-archive.md#pull-request-95-merged-2026-11-16) (#95), [2.17.1](CHANGELOG-archive.md#pull-request-94-merged-2026-11-11)
(#94), [2.17.0](CHANGELOG-archive.md#pull-request-93-merged-2026-11-11) (#93),
[2.16.1](CHANGELOG-archive.md#pull-request-91-merged-2026-11-11) (#91), [2.16.0](CHANGELOG-archive.md#pull-request-90-merged-2026-11-11)
(#90), [2.15.0](CHANGELOG-archive.md#pull-request-89-merged-2026-11-10) (#89),
[2.14.1](CHANGELOG-archive.md#pull-request-88-merged-2026-11-08) (#88), [2.14.0](CHANGELOG-archive.md#pull-request-87-merged-2026-11-07)
(#86 and #87), [2.13.4](CHANGELOG-archive.md#pull-request-85-merged-2026-11-02) (#85),
[2.13.3](CHANGELOG-archive.md#pull-request-84-merged-2026-10-31) (#84), [2.13.2](CHANGELOG-archive.md#pull-request-83-merged-2026-10-30)
(#83), [2.13.1](CHANGELOG-archive.md#pull-request-82-merged-2026-10-30) (#82),
[2.13.0](CHANGELOG-archive.md#pull-request-81-merged-2026-10-30) (#81), [2.12.5](CHANGELOG-archive.md#pull-request-80-merged-2026-10-30)
(#80), [2.12.4](CHANGELOG-archive.md#pull-request-79-merged-2026-10-29) (#79),
[2.12.3](CHANGELOG-archive.md#pull-request-76-merged-2026-10-29) (#76), [2.12.2](CHANGELOG-archive.md#pull-request-75-merged-2026-10-29)
(#75), [2.12.1](CHANGELOG-archive.md#pull-request-74-merged-2026-10-27) (#74),
[2.12.0](CHANGELOG-archive.md#pull-request-73-merged-2026-10-27) (#73),
[2.11.0](CHANGELOG-archive.md#pull-request-69-merged-2026-10-26) (#69),
[2.10.0](CHANGELOG-archive.md#pull-request-67-merged-2026-10-26) (#67),
[2.9.0](CHANGELOG-archive.md#pull-request-63-merged-2026-10-26) (#63),
[2.8.0](CHANGELOG-archive.md#pull-request-61-merged-2026-10-25) (#61),
[2.7.2](CHANGELOG-archive.md#pull-request-59-merged-2026-10-24) (#59),
[2.7.1](CHANGELOG-archive.md#pull-request-58-merged-2026-10-23) (#58),
[2.7.0](CHANGELOG-archive.md#pull-request-56-merged-2026-10-23) (#56),
[2.6.0](CHANGELOG-archive.md#pull-request-54-merged-2026-10-21) (#54),
[2.5.0](CHANGELOG-archive.md#pull-request-51-merged-2026-10-19) (#51),
[2.4.0](CHANGELOG-archive.md#pull-request-50-merged-2026-10-16) (#50),
[2.3.0](CHANGELOG-archive.md#pull-request-47-merged-2026-10-15) (#47),
[2.2.1](CHANGELOG-archive.md#pull-request-43-merged-2026-10-14) (#43),
[2.2.0](CHANGELOG-archive.md#pull-request-42-merged-2026-10-14) (#42),
[2.1.1](CHANGELOG-archive.md#pull-request-37-merged-2026-10-10) (#37),
[2.1.0](CHANGELOG-archive.md#pull-request-36-merged-2026-10-09) (#36),
[2.0.0](CHANGELOG-archive.md#pull-request-33-merged-2026-10-09) (#33),
[1.2.0](CHANGELOG-archive.md#pull-request-30-merged-2026-10-08) (#30),
[1.1.0](CHANGELOG-archive.md#pull-request-18-merged-2026-10-06) (#18),
[1.0.0](CHANGELOG-archive.md#pull-request-12-merged-2026-10-02) (#12).

## Unreleased (branch `obsidian-edition`)

**XP after switching saves, the rest of it** (both games, branch `claude/missed-save-loads`; issue #2122, Codex's review of #2110)

- **Fixed**: a later save of the same party still paid a bonus on its XP when the Loader missed the load and the save's clock was on the hour or whole hours ahead,
  which looks like a wait or a road. The Loader now looks at the saves for it: one older than its last look, with the party's XP and the clock of now, was loaded.
- **Dev**: `loadedsave.py`, `_save_loaded` in `dicelog.py`. The clock in a save is SAVE chunk 39 (Shattered Lands) or 40 (the sequel).

## Pull request #2124 ([merged 2027-01-02](https://github.com/daaki85/darksun-obsidian-edition/pull/2124))

Obsidian Edition 3.0.9 ([release notes](release-notes/v3.0.9.md)). With Dark Sun Recompiled 0.3.9 alpha.

**The walk arrow comes back after a rest** (both games, branch `claude/walk-after-rest`; Daaki's ask, 2027-01-01)

- **Changed**: after a rest or a wait at a fire ring the pointer goes from the eye back to the walk arrow. The games stop the clock while the eye is up, so
  a party that had rested stood in a paused game until the player right-clicked. `REST_DUE` in both helpers.

**The HD-2D view, an option** (both games on Dark Sun Recompiled, branch `claude/hd2d-view`; Daaki's choice, 2027-01-01)

- **New**: **HD-2D view** on the Options tab, off at first: walls, trees and tents stand up in 3D, and **F7** changes the angle. By ElWardoLoco, Preserver Engine
  project (MIT licence). It needs the Dark Sun Recompiled release that has the view (its branch `claude/hd2d-view`).
- **Dev**: the setting `recompiled_hd2d`, passed on as `DS_HD2D=2`.

**Three faults from Codex's fourth playtest** (both games, branch `claude/round-four-faults`; issues #2097, #2100 and #2101)

- **Fixed: the fight recap gave a kill to the wrong member.** When a creature's resistance took all of one member's blow and the next member killed it soon after, the recap and the combat log
  gave the damage and the kill to the first. A blow that left the creature's hit points alone for the rest of its turn now counts as no damage, and the log says so.
- **Fixed: the Characters page of a second Loader** (Wake of the Ravager): with another Loader following the game, it showed "Armour: None" on a character in armor, wrong materials, and
  thief skills without the armor's penalty. It reads the sequel's items as the first Loader does.
- **Fixed: the bow from the Rainbow spell** says it takes two hands in its box (Wake of the Ravager on Dark Sun Recompiled; its title and text are Recompiled's fix, its issue 563).
- **Fixed: the message about a wrong folder** asked only for DSUN.EXE with GOG's DOSBox chosen, if Dark Sun Recompiled was installed too. It asks for what the chosen engine needs.

**The manual after Codex's rule-by-rule review** (both games, branch `claude/manual-rule-findings`; issue #2099, its first 86 findings)

- **Docs**: about eighty rules on the pages for kits, classes, weapon specs and magic and in the player's guide are complete or clearer now: who else a rule covers, where it stops, and what differs
  between the games. Among them: a gladiator can't become a grand master, a Battle Mage with a second class casts in no armour, a Wilderness Avenger gives up Cure Light Wounds,
  Mind Bar stops only spells and the two Dominations, and an enemy can save against Sanctuary.
- **Docs: left as it was** until it is seen in play: whether Wake's Cloudkill and Blade Barrier heed a save.

**Codex's fifth playtest** (both games, branch `claude/round-five-faults`; issues #2120, #2121, #2122 and Recompiled's #579)
- **Fixed: XP after switching saves**: when the Loader was held up while a later save of the same party loaded, the log took the save's XP for a gain and paid
  the prime requisites' bonus on it. It tells a load by the clock too now. A save can still be missed when its clock is less than
  about 90 game seconds ahead, or as close to the hour or to a whole number of hours ahead (#2122 stays open for it).
- **Fixed: the Elder Brain's tank** (Wake of the Ravager): the log called it "?" and the attack that breaks it a miss.
- **Fixed: a spell scroll's words** (Shattered Lands, Recompiled): its item box had those of a letter or a map.
- **Not now**, before a game's first build, is no longer reported as a crash (the mend is in Recompiled).

**The manual after Codex's rule-by-rule review, second part** (both games, branch `claude/manual-rules-two`; issue #2099, findings 87 to 172)

- **Docs**: about seventy more rules are complete or clearer, on the pages for the features, the mod's keys and windows, the sequel and the dice log and in the player's guide. Among them: a body keeps what is in
  it once you put something in, a backstab must be the first attack of the round, fog and flames don't help you leave a fight, a festival takes off up to 10% more, four spells stay behind in
  a transfer to the sequel, and the cooked vulture gives back hit points, PSP and spells but cures no disease.
  The patch notes, How the game works, the game's bugs and the area editor's page say the same as those pages again.
- **Docs: left as it was**: the descriptions of the Loader's options, which repeat the program's words.

**Five faults from Codex's review of the manual** (both games, branch `claude/review-game-faults`; issue #2099)

- **Fixed: Turn Undead's description** (Wake of the Ravager): a right click on its icon in USE showed Sunstrike's, a fire spell. It describes Turn Undead now, as Shattered Lands does.
- **Fixed: a Scholar's Acid Arrow** is 1 worse to hit in Wake of the Ravager too, as the kit has it and as in Shattered Lands.
- **Fixed: a thief with a second class** gets the bonus for CON on the tenth hit die (both games). The thief rolls ten dice, but the bonus stopped at nine. Hit points a character has already stay.
- **Fixed: NO KIT on the creation screen** no longer keeps the kits out of use (both games): one click takes a kit in its place.
- **Changed: a new thri-kreen's first weapon** (Shattered Lands; Daaki's card, 2027-01-02): the weapon chosen after DONE comes beside the chatkcha, as in Wake of the Ravager. Before, the
  choice gave the weapon spec and no weapon.
- **Dev**: new DSCLOG and DSCLOG2. Three patches of Wake's program, `turn_info_*`, bring the button's right click to the game's SPIN 1000, which its compare with an item's powers had kept it from.

**Thornwall is called Spellthorn** (both games, branch `claude/spellthorn-rename`; Daaki's name and story, 2027-01-01)

- **Changed**: the wooden double spear +1 from the slave pens' weapon rack has a new name and a new story, which Alagorn tells in Daaki's words. Its item box in Dark Sun Recompiled
  has a line of it: the double spear's rule leaves no room for more, and the old line never showed.
- **Changed: older saves**: items keep a name's number, so the one a saved game holds is renamed too. A bone polearm +1 stays a polearm. There is no second one, and Semyon's reward works as before.

**Stereo sound and an underground echo** (both games, on Dark Sun Recompiled, branch `claude/stereo-and-echo`; Daaki's card, 2027-01-02)

- **New**: attacks, screams and spells are heard from their side of the picture, and those farther away are quieter. Sounds echo a little in caves, mines,
  tunnels and sewers. Options has a switch for each, **Stereo sound** and **Underground echo**, both on. Dark Sun Recompiled does the work
  (`runtime/sound_place.c` there). ElWardoLoco's decompile gave the list of the games' places that play a sound.

**"Pehtucl is dead." has to be worked out** (Shattered Lands, branch `claude/mirlon-directions-check`; Daaki's idea and card, 2027-01-01)

- **Changed**: Mirlon can be told of Pehtucl's death only once the party has heard his directions and seen that they lead to Pehtucl's room. Whoever is talking makes one Intelligence
  check for it, kept in the save, and the dice log shows it. A party that Kurzak has let in on Mirlon's word needs none. After a failed check Mirlon can still lead them there.
- **New**: the Journal has a quest for it, Mirlon's escape.

**Three faults from Codex's playtest of 3.0.8** (both games, branch `claude/codex-round-three-faults`; issues #2077, #2078 and Dark Sun Recompiled's #549)

- **Fixed: the combat log vanished in a fight** (Wake of the Ravager on Dark Sun Recompiled): Tab stopped and the Loader lost the game once a script put a
  creature into a running fight, as the Crypt does with its elementals. The mod's patch `target_sides` left its caller by taking the return address
  off the stack, which a program in C can't follow. It answers in the carry flag now.
- **Fixed: replies with no words**: two of Kovar's (Wake) and two of Lukyan's (Shattered Lands). Their scripts offered them before putting the words in.
- **Changed: F6 switches the animations in Shattered Lands**, as the manual has it and as it does in Wake. It only drew the view again. **A** no more
  switches them in a fight, in either game (Daaki's choice, 2027-01-01).
- **Docs**: the villagers at work in Teaquetzl never stop, in the unchanged game too.

**Psionic picks skipped at a level up come back** (both games, branch `claude/skipped-psionic-picks`; Daaki's card, 2027-01-01)

- **Changed**: EXIT on PICK A PSIONIC POWER with picks left lost them for good, as in the unchanged games. Now the window opens again with them each time the game is loaded, until they are used.
- **Dev**: the count is in bits 16-21 of the sheet's +4, beside the species enemy. The level up's pop-up is the helpers' call now (`PSI_LEVEL`).

**The Mind Warrior picks one power a level and has full PSP** (both games, branch `claude/mind-warrior-one-pick`; Daaki's card, 2027-01-01)

- **Changed**: a Mind Warrior picks 1 power at every new level, where other psionicists pick 2 at 4th level and at each odd level. A new one picks 9 in Shattered Lands, not 10, and 13 in Wake
  of the Ravager, not 17. It no longer has a fifth fewer PSP. It still never learns Power Manipulation.
- **Changed: older saves**: a Mind Warrior keeps the powers it knows, and gets the lost PSP back at the party's next XP.
- **Dev**: `PROBE_CR_PSP` and the sequel's `CR_PSP` are gone with their patches. Recompiled's wide board counts the picks itself (its pull request goes with this one).

**The Tarrasque's death scene can be seen** (Wake of the Ravager, branch `claude/tarrasque-death-scene`; Daaki, 2027-01-01)

- **Fixed**: the scene has 33 pictures, and most of them went by unseen, in the unchanged game too: the game's pause takes the timer for a slower one, and
  0.4 s was over in about 15 ms. Each picture stays for about a quarter of a second now. Every other pause in the game is as it was.
- **Dev**: `dos/rav_scene_wait.asm` gives the game's delay a second way to wait, in ticks of the BIOS clock, which the scene's three waits ask for; `tests/test_ravscenewait.py`.

**The Elder Brain's tank breaks at a pace that can be seen** (Wake of the Ravager, branch `claude/elderbrain-tank-scene`; Daaki, 2027-01-02)

- **Fixed**: its 29 pictures went by in under half a second, in the unchanged game too, for the same reason as the Tarrasque's. Each stays for about a quarter of a second now.
- **Dev**: the patch `tank_pictures`; `tests/test_ravscenewait.py` covers its wait.

**Thieves learn Juggling and Close-quarter Fighting** (both games, branch `claude/thief-juggling-close-quarter`; Daaki, 2027-01-01)

- **New**: Juggling from thief level 3: once a round, a dart, chatkcha, sling stone or thrown dagger that would hit the thief is caught on a DEX -2 check (Player's Handbook p. 82, Skills & Powers p. 145).
- **New**: Close-quarter Fighting from thief level 6: a DEX check as a fight starts indoors or underground, +2 to hit for the fight with fists and piercing or bludgeoning melee weapons (The Complete
  Book of Humanoids p. 93).
- **Changed: kits** (Daaki's cards): an Assassin never learns Juggling. A Shinobi's check for it is 2 easier and the one for Close-quarter Fighting 2 harder. A Ghetto Fighter's check for
  Close-quarter Fighting is 2 easier, and it works only with daggers. A Military Scout backstabs under the open sky, and never learns Close-quarter Fighting.
  A Swashbuckler whose weapon of choice is the dagger parries with it: AC 1 better against melee attacks while holding one.
- **Dev**: DSCLOG's text swap keeps only the room its one message needs, and the held target's code stands in the header's room.

**Flesh Armor by the book's roll for psionicists too** (both games, branch `claude/flesh-armor-psionicists`; Daaki's card, 2027-01-01)

- **Changed**: a psionicist's Flesh Armor gives AC 9 to AC 2 by the roll of the power check, as everyone else's does (The Complete Psionics Handbook p. 60). It was AC 10 minus the
  psionicist level. The better armor still counts (The Will and the Way p. 46).
- **Dev**: the helpers' `FLESH_LEVEL` reads the level only where the effect's record holds no roll.

**Gerakis's double spear, and Thornwall with it** (both games, branch `claude/gerakis-double-spear`; Daaki's ask, 2027-01-01)

- **Changed**: in a new game the ready-made Gerakis has a double spear in his right hand and its weapon spec, in place of the bone gythka and the gythka's. The long sword stays in his left. Games
  already begun keep what they have.
- **Changed**: Wake of the Ravager's ready-made Gerakis has the double spear's weapon spec in place of the gythka's in a new game. He carried no gythka there.
- **Changed**: Thornwall, on the slave pens' weapon rack once Semyon has told of the shipment, is a double spear +1 with an icon of its own. It was a bone polearm +1: a saved game that has the
  polearm keeps it, gets no second Thornwall, and Semyon and Alagorn know either. Alagorn's story and the item's text fit both.

**The lotulis and the double spear are two different weapons** (both games, branch `claude/lotulis-double-spear`; Daaki's cards, 2027-01-01)

- **Changed**: a double spear specialist keeps every attack and has one more on a second enemy beside them, for 1 less damage. Before, the round's last attack went there.
- **New**: an intelligent creature attacked with a double spear has -1 to hit and damage that round and the next, once a fight.
- **New**: a lotulis specialist's AC is 1 better against melee attacks. Foes have all three traits too.
- **Changed: Wake of the Ravager**: the lotulis does 1d10 (1d12 to a large target) and the double spear 1d8, as in *The Complete Gladiator's Handbook* and in Shattered Lands. They did 2d4 and 1d6.
- **Dev**: the code is shared by both helpers, with two tables the Loader keeps (`twoheads.py`). Room for it in Shattered Lands' helper: 30 places of the roster's cards instead of 40, 8 of
  the frozen turns, and less for the species enemies' words.

**Bloodletter, Promere's Hammer and Jasmine show in the hand** (Wake of the Ravager, branch `claude/wake-weapons-in-hand`; Daaki's card, 2027-01-01)

- **Fixed**: whoever held one looked empty-handed on the map and in fights. Bloodletter is drawn as a metal long sword, the other two as metal maces.
- **Dev**: each has an item type of its own, which `ravdress.GEAR_FIXES` lacked.

**Twenty magic items shine in gold, red or silver** (both games, branch `claude/gold-red-silver-items`; Daaki's card, 2027-01-01)

- **Gold**: Sunking Crown, Golden Girdle of Urnst, Belt of Might, Balk's Staff, Lyre of the Winds, Scarab of Protection.
- **Red**: Bloodwrath, Bloodletter, El's Drinker, Headsman, Heartseeker.
- **Silver**: Moonlight, the Moonscale armor, Silver Necklace, Kalkin's Necklace, Quicksilver Glove, Ironbulwark, Ironwhirl, Arrowbane, the Warden's Plate.
- **On Dark Sun Recompiled only**, in the inventory, in hand and worn. An item in both games has one color in both. DOSBox shows them as before. A map's maker who
  chose a color for an item keeps it.
- **Dev**: `shines.COLORED`, `SEQUEL_COLORED` and `color_of`; `spritegear.shine_of` numbers the figures' shines, each new color over the games' own numbers.

**A magic item's shine is chosen in the map editor** (both games, branch `claude/editor-item-shine-choice`; Daaki's ask, 2027-01-01)
- **Boxes**: **shine** and **shine moves** on the Items page. The color is fire, green, violet, blue, gold, red or silver, or no shine. It
  moves as a running glint or as its color does. Left alone, an item shines as before.
- **Gold, red and silver** are Dark Sun Recompiled's (`shines.MORE`, in the last runs of its file). The games cycle four colors, so DOSBox
  shows gold and red as fire, and silver as blue.
- **Mixed shines**: two items with the same picture and a different choice blended on Recompiled, which knows a picture by its
  numbers. Each choice's picture now differs by a dot or two of the shimmer (`shines.apart`).
- **Layouts**: `shine` and `moves` in an item, which only a magic one may have.

**Every item made magic in the map editor shines** (Shattered Lands, branch `claude/editor-items-shine`; Daaki's question, 2027-01-01)

- **Fixed**: copies of the Living Cloak, El's Drinker, a wand, a necklace and a few more lay still when given a bonus or a power, since the ground's ripple colours in their
  pictures counted as a shine (`stillshine.still`).
- **Docs**: the map editor's guide tells which items shine.

**A Rescuer learns Tend Wounds** (both games, branch `claude/rescuer-tend-wounds`; Daaki, 2027-01-01)

- **Changed**: a Rescuer knows Tend Wounds from ranger level 6, by the Seeker's rule: a check against WIS -2 after a fight, then 1d3 hit points for every three ranger levels to each wounded
  member. Its cleric levels and its cures' 1 more a die don't count for it. In a party with a Seeker too, each makes a check, and the second heals what is left.

**Movement by the books** (both games, branch `claude/book-movement-rates`; Daaki's card, 2027-01-01)

- **Changed**: creatures and people move as far in a round as the 2e books say. Shattered Lands: dark spiders and their kin 15, Tari 9, Sligs 12, the Black Mastyrial 12, the
  halfling Renegades and Visionary 6, Wild Muls 12, the pens' half-giant Guards 15, the Shadow Prince 18, four of the arena's champions, the House Giants 15, erdlus 12. Wake of the
  Ravager: earth and water elementals 6, fire ones 12, yellow musk zombies 6, all Air Drakes 30, and the humans who had 15 have 12.
- **Changed: the party**, in old saves too: dwarves and halflings 6, half-giants 15, thri-kreen 18. The notes on the creation screen give it.
- **Fixed: the game** (Wake): nineteen creatures had two numbers, so an effect's end changed their speed in the middle of a fight. All of Promere's Armor
  leaves a dwarf or halfling a movement of 1, not 255.
- **Dev**: `bookmoves.py`, `test_bookmoves.py`; `item_moves` ([how it works](obsidian-edition/DEVELOPMENT-RULES.md#movement-by-the-books)).

**The Seeker's bow is a cost in the manual** (branch `claude/seeker-bow-manual`; Daaki, 2027-01-01)

- **Docs**: the ranger kits' table listed "any bow from 9th level" among what a Seeker gains. Other rangers can always use one, so it now stands under Costs: the sphere limits
  a Seeker's bows too before 9th level. The creation screen's panel reads the same table. The game is unchanged.
- **Docs**: Tend Wounds' examples go on past level 9, since its healing keeps growing with the ranger's level.

**Thieves learn from spellbooks in Wake** (Wake of the Ravager, branch `claude/thief-spellbooks`; Daaki's question, 2027-01-01)

- **Fixed**: a thief from level 21 and a Shinobi can learn from a spellbook. A click on its spell's icon did nothing for them.
- **Fixed**: a thief without the kit is no longer told that a spell isn't a Shinobi's, on screen or in the dice log. A failed reading speaks of the book, not a scroll.
- **Changed**: a spellbook's description in the wide view names thieves as well as wizards.
- **Docs**: the manual names both kinds of thief, and tells where your chance to read stands in 4:3 and in the wide view.
- **Dev**: `BOOK_USE` (site 48 at 75BE6h), `LEARN_NO_ROGUE`.

**The writing of both games after Codex's review** (both games, branch `claude/codex-writing-review`; issues #2069 to #2075, Daaki's card, 2027-01-01)

- **Changed**: 96 lines: talk and the Journal on the Isles and in Draj, item stories and effects, spell texts, the dice log's words and the Loader's messages.
- **Fixed: the Journal**: no pay is promised for the crates in Draj once House Tsalaxa is an enemy or Ydris is dead, and the blocked tunnel isn't the next step for a party that has crossed.
- **Fixed: talk**: only a party that the matriarch sent tells the Druid so; the dyer and the potter give their news before anybody asks about it; Hadra isn't
  asked where to look for a cure the party carries; Tionaca speaks of a broken golem only when it is broken. The ssurrans say how to reach their young.
- **Fixed: the Loader**: the Start here panel leaves out F5 and F9 when quick saves are off, and the autosave's option tells of the minute after another autosave. American spelling in its labels.
- **Dev**: a search's `shut`, another line in place of the closed one while its condition holds ([the area format](obsidian-edition/DEVELOPMENT-AREAS.md)).

**Dev: a note for every feature** (branch `claude/developer-feature-notes`, left over from the review of the manual for 3.0.8)

- "Feature notes" in DEVELOPMENT.md is in the order of the players' list again, in the same eight groups. Twenty features had no link in it and
  have one now. `test_doclinks` fails when a feature on the list has none.
- DEVELOPMENT-MODULES.md sends `ravgear`, `ravui`, `ravfigures` and `ravportraits` to DEVELOPMENT-WAKE.md, which says what the code does where it read
  like orders.
- The playtest guide links the review of the idle figures, and its water list has two more vessels to try.

## Pull request #2067 ([merged 2027-01-01](https://github.com/daaki85/darksun-obsidian-edition/pull/2067))

Obsidian Edition 3.0.8 ([release notes](release-notes/v3.0.8.md)).

**The manual after Codex's review: facts and a new player's stumbles** (both games, branch `claude/manual-review-facts`; Codex's issue #2058, 2027-01-01)

- **Docs**: the backup steps name the data folder of RecompLauncher and `--data`. RECOMPILED's update points to the steps for copying by hand, which name the maps you made too, and 3.0.8's notes link to the
  checklist's new page. SAVES tells once where `dsun.log` is, and names Wake's `wotr-area-numbers.json`. FEATURES: Kits off takes the kits from the people you meet and from the
  ready-made party, F9 opens the quick saves, and Recompiled brings the mod, not the other way round. LOADER: the Kits switch works at once. WEAPON-SPECS: a Seeker has no
  expertise with the bow. The quick start guide tells how to bind wounds and how the pointer changes, and the warning about Wake's saves comes before the button.
- **Docs, the second part**: every update's directions tell you to copy Recompiled's `dsun.ini` too, which **New version** doesn't copy. FEATURES tells how to hide the combat log, that only the shadows' movement can be turned off, that Scar must die in the arena for the champions to come, and
- **Docs, the third part**: RAVAGER tells which folder to convert back when you play with a data folder, and that the transfer's window can open **Named saves**. FEATURES has Wake's eight spells of level 6 in its column of the original games. The map editor's first map says which save to use and how to open the editor on Linux, with a marked picture. SAVES says that Wake's shops get their new goods in an older save too, and what to check before you go back to the original Shattered Lands. The quick start guide presses **H** at the gate already. New pictures: the Options tab with **Saves** open, and numbers on the healing screen. The item tables name the kind of weapon where the name doesn't. In the browser a click on a picture opens it in full, and the start page has one list of contents. **Dev**: `manual.inline` (`.enlarge`), `test_manual_wide_tables` in Node alone, `test_doclinks` (the developer index carries the links to the Loader's sections).
  that one of the four keepsakes needs **New items**. Clearer: the sleeping kit, the Journal tab, the keys to two tables, four lines of the dice log and the figures that move.
- **Changed: the Loader**: its page Start here says that F9 lets you choose a save, and that the Keys page shows the main keys (`startpanel.KEYS`; both pictures of the Loader retaken).
- **Docs: the manual on a phone**: a line over a wide table tells that more columns are to the right (`manualsearch.js`, `test_manual_wide_tables.py`).

**Names in place of numbers in the area editor** (both games, pull request #2050, in 3.0.8; Daaki's ask, 2027-01-01)

- **Changed**: the character sheet picks race, sex, class, kit, alignment and side by name, and class flags by ticks. The flags follow the classes until other ones are ticked.
- **New**: each slot on the sheet's Gear tab has **Find**, which lists what goes in that slot, and shows its item by name.
- **Changed**: on **Items**, material, slot, power and the classes that can use an item go by name, with what the base item has. On **Hours**, people and maps do.
- **New**: over a script, the names of the numbers in the line the cursor is on, and a **Maps** button for `move`.
- **Dev**: `areanames.py` (what each number means), `areaeditnames.py` (the lists). Layout files are as they were, and a number without a name is shown and kept.

**Six things made simpler in the area editor** (both games, pull request #2050, in 3.0.8; Daaki's card, 2027-01-01)

- **New**: **On the map** beside each box for a square, a patch or a lane: click or drag it on the map in place of typing numbers.
- **Changed**: the sheet has five tabs in plain words (Character, Fighting, Magic, Gear, More). A button fills in THAC0 and the saves, and AC and the rest follow.
- **New**: **Add** over a script lists every step by what it does, with boxes to fill in. It takes the place of the item, sound and map buttons.
- **New**: **Ready-made** on Placement sets up a person who wants an item brought back or a group beaten, an ambush, a shopkeeper, two questions or a locked chest.
- **Changed**: a script or a quest may name a flag that doesn't exist yet, and the editor offers to make it. Visits, Hours and Nightfall make their flags by themselves.
- **Changed**: seven pages in front (Placement, Triggers, Items, Quest flags, Quests, This map, More). The rest are under **More**.
- **Fixed**: Hours could pick a flag that a visit used, and a visit one that Hours used.
- **Fixed**: a locked chest put its items in the pack without saying what they were. It names them now.
- **Dev**: `areaeditsquares.py`, `areaeditsheet.py`, `areaeditadd.py`, `areaeditready.py`, `areaeditflags.py`.

**A blank map to start from** (both games, pull request #2050, in 3.0.8; Daaki, 2027-01-01)

- **New**: **Start blank** in the area editor's **New map** keeps a game map's colors and plain ground, open from edge to edge, with nothing on it.
- **Dev**: `areablank.py`. `fill` in a layout can be rows of tiles to repeat, and `open` makes the filled ground walkable.

**Docs: twenty lost items, not nineteen** (Wake of the Ravager, branch `claude/twenty-lost-items`, in 3.0.8; found by Codex in #2057)

- The features page and the patch notes say twenty. The Ioun Stone of WIS +1 came after the first count. `test_manual` now checks the words
  against `ravgear.OWN`.
- Seven points mended in the developers' notes: House Gazit's detours, a missile's least rate and the sequel's Darts, the double spear's range
  there, Shooting Stars, Mountainous Barrier and Elemental Swarm, Kurzak's alarm and his lost haggle, Show FPS, and the held walk key.

**No flash of daylight at night** (both games, branch `claude/release-3-0-8`; Codex's playtest)

- **Fixed**: the Loader turned the night's colors off for an instant to put in new ones, as at the start of a fight, and whatever the game drew
  just then showed in daylight for a moment. The same for a lamp's or fire's light as those round it changed.
- **Dev**: `nighttint.update` writes tables and profiles with `NIGHT_ON` and `WORLD_ON` left on; off only when the light goes. No helper changes.

**Raise Dead is rolled once, and a fight without the Loader doesn't freeze** (branch `claude/release-3-0-8`; issues #2053 to #2056, Codex's playtest, and
#2050's)

- **Fixed: the mod** (Shattered Lands, since 3.0.2; #2053): while the game reads a map, the party's records hold the party as it came into the area. A companion raised
  there read Dead, then raised, so the Loader rolled again on the way out: less at full health, the four limits back, or gone for good. `deathrules.py` looks
  away while a map is read, and a raising in Shattered Lands needs its cast. The hit points come back with the next level.
- **Fixed: the mod** (both games, since 3.0.5): with the Loader closed or late, the first member striking a foe further off froze the game: `FOE_WAYS` was still zeros,
  and `SHARED_foe_ways` looked for its end for good. It stops at a zero too. New helpers of the same size.
- **Fixed: the game** (Shattered Lands; #2054): a cure on a dead companion gave them hit points and left them Dead. The healing routine gives the dead nothing (`heal_dead`),
  and the log says that the spell didn't affect them. Wake of the Ravager has that test.
- **Fixed: the combat log** (Shattered Lands; #2055): Heal told of dice that it doesn't use. It says "Heal: all hit points restored".
- **Fixed: the game** (Shattered Lands; #2056): Egrus warned of Draj's army after the party had beaten it. He has one new line then.
- **Fixed: the combat log** (#2063, #2064, #2065, Codex's second round): Cure Light Wounds on a dead companion told of its die alone, and the sequel's Heal said that it had
  healed them. Both say "is dead -> unaffected" now (any cure is known by its number, not by its bonus). One paralysis in the sequel got two durations: a monster's
  power says how long it lasts only for dice that are its record's.
- **Fixed: the mod** (`deathrules.Raising`, read by Codex, never seen in play): a raising whose cast or d100 is seen just before a map is read is kept till the raised one
  is seen, and who has paid for a raising in the sequel doesn't pay again, however long the old records last.
- **Fixed: the mod** (Shattered Lands; #2066, never released): Celgor, an Arcanist, had a Ravager's +1 to hit and damage in the opening show. `celgor.stronger_sheet` puts
  a fighter's class behind his defiler's, and his kit's bits stayed in the fighter's place. They move with the class now.

**Dead companions gain no hit points** (both games, branch `claude/release-3-0-8`; issue #2049, Codex's playtest)

- **Fixed: the game**: CON 20's regeneration looked at CON alone, so a rest gave a dead companion 8 HP and left them Dead, in the original games too. `regen_dead`
  (228CAh, the sequel's 265A4h) passes the dead by, and puts what one has from an older save back to 0. No helper changes.
- **Fixed: the game** (Wake of the Ravager): the same code compared HP with the most without the sign, so a dying member's -3 would have become full HP (`regen_signed`).

**Four items are one of a kind again, and two saved numbers are kept** (branch `claude/release-3-0-8`; found by the docs review. Neither fault was in a release)

- **Fixed** (Shattered Lands): since #2043 Arant, the Troop Leader, Dagger and Pehtucl kept Greenbright, Linebreaker, the Boots of Speed and a Ring of
  Protection +1, which the Grey Isles and Draj give elsewhere, so each existed twice. `npckits.again` puts their classes and specs back on the record the maps
  left, not on the one from before.
- **Fixed** (Wake of the Ravager): the area editor offered a map maker the saved numbers 166 and 167, which keep Asquir's and the temple's story.
- **Dev**: `test_start_files.py` looks at both in the finished copies: who carries a moved item, and every number the scripts use.

**The combat log names the right attacker** (both games, branch `claude/release-3-0-8`; found playing the joined build, 2026-12-31)

- **Fixed: the combat log**: "Merzol's last attack with the double spear goes to Cilla" told of a Gladiator's. The game numbers people anew as they move, and the log
  looked the number up a moment later. It now names whoever struck just before, in the same attack.
- **Fixed: the combat log** (Wake of the Ravager): a dead Clk'whrr stood in a round's order in place of Meggyn (Codex's playtest). The sequel's helper gives the
  roll without the name, and the log took whoever had the same tie-break number first, a dead member's old one too. The living come first now.

**Creature sizes checked against the 2nd edition books** (both games, #2042; Daaki's cards, 2026-12-31)

- **Changed**: thri-kreen are large in both games, the party's too. No longer large: the five spiders, the Daggoran, the Fire Eel and the Screamer Beetle in Shattered Lands, and
  the Great Feyr and the Giant Snake in Wake. Large or huge now in Wake: the kartang, Traxiss, Ptar and his friend, the silt giants, the Snappersaw and Garzak.
- **Fixed: docs**: the sizes shown for half-giants, the Wyvern, the Tari and the Outcast. No fight changes by it.

**Proficiencies** (both games, #2035 and #2037; Daaki's plan and cards, 2026-12-31)

- **New**: gladiators, rangers, psionicists, thieves and fighters gain proficiencies as they level up
  ([the lists](obsidian-edition/CHARACTERS.md#proficiencies)). Some kits change them. **Proficiencies** on the Options tab switches them off.
- **Changed**: a psionicist's PSP above the most, from Harness Subconscious, stay until they are spent. The games cut them back each hour.
- **Dev**: `proficiencies.py`, `mindskills.py`; `profset.py`, `profcheck.py`, `proffight.sh` and `ravproffight.sh` in the playtest kit. Dark Sun Recompiled needs its lists
  made again. Played: [the classes](playtest/logs/2026-12-31-class-proficiencies.md), [the psionicist](playtest/logs/2026-12-31-psionicist-proficiencies.md).

**Strong Draw for every arrow** (both games; Daaki's word and card, 2027-01-01)

- **Changed**: Strong Draw is a STR −8 check for every arrow, where it was DEX −1 once a fight. The combat log shows it on the shot's line. A Justifier no longer has
  it 2 harder, and doesn't learn Camouflage.
- **Dev**: the helpers changed, so Dark Sun Recompiled needs its lists made again. `ravfight.py shoot`. [Played](playtest/logs/2027-01-01-strong-draw-every-arrow.md).

**The area editor's item pictures and sheet tabs** (both games, branch `claude/map-editor-tutorial`; found while filming the tutorial, 2027-01-01)

- **Fixed**: **Find picture** offered pictures too big for an item slot, such as Wake's Chains, which showed garbled in the game. It leaves out any over 24 pixels wide or tall.
- **Fixed**: the tabs of the character sheet were white on pale gray. They are in the editor's colors now.

**A count for each pile you search** (Shattered Lands, branch `claude/shared-pile-searches`; Daaki's report and cards, 2027-01-01)

- **Changed**: each junk pile and haystack has six finds, each wardrobe six searches, and each hole and grate of the sewer temple one find. The original
  game counts them by kind, so a haystack searched out left every other haystack with nothing ([searching](obsidian-edition/HOW-THE-GAME-WORKS.md#searching-junk-hay-and-wardrobes)).
- **Changed: the dice log**: a search's line gives the finds in this pile. Merzol's haystack is as it was.
- **Dev**: `pilesearches.py`, `test_pilesearches.py`. [How it works](obsidian-edition/DEVELOPMENT-INTERNALS.md#searching-junk-hay-and-wardrobes).

**Classes, weapon specs and kits for the people you meet** (both games, branch `claude/npc-kits`; Daaki's cards, 2026-12-31)

- **New**: guards, soldiers, raiders, thieves, templars and defilers have the kits that fit them, and gladiators and stand-out fighters weapon specs, by the party's rules
  ([the people you meet](obsidian-edition/KITS.md#the-people-you-meet)). Boss fighters have mastery. Assassin, Arcanist and the sequel's Poisoner work for anybody.
- **Changed**: in Shattered Lands, leaders, soldiers and guards have higher STR, DEX and CON, and more hit points. Legcrusher holds a shield beside the polearm.
- **Changed after Codex's review**: the Dagolar Guards no longer share the Dag Prisoners' sheet, nor Scar's henchmen half of the Gladiators'; the Veiled Alliance's
  guards wear the shield (they had none); Elite Guards attack 2 times a round, as level 12 has it; an Arcanist foe has the kit's d3 hit points; no score falls.
- **Fixed**: people with the wrong class, saves or THAC0 on their sheets, such as Kurzak, Legcrusher, Scar and the Rogue Shaman.
- **Dev**: `npckits.py`, `test_npckits.py`; `npcnow.py` in the playtest kit. [How it works](obsidian-edition/DEVELOPMENT-KITS.md#the-peoples-kits).

**The Trustee's rounds as the game has them** (Shattered Lands, branch `claude/trustee-rounds-as-the-game`, 2026-12-31)

- **Fixed: the mod**: since 2.5.0 the Loader changed two corners of the Trustee's rounds, on a wrong reading of his script. He left a corner
  out, wandered between the others, and opened Dinos's door with the party still at the far end of the pens. The rounds are the game's again:
  he waits by the door until the party comes. Arkana (Shattered Lands Enhanced) found the mistake.
- **Docs**: the Trustee's row in [the game's bugs](obsidian-edition/GAME-BUGS.md) gave that wrong cause. What leaves him standing is a lost way,
  which the Loader already mends; what loses it isn't known.

**The other texts read against the same corrections** (both games, branch `claude/plainer-text`; Daaki's ask, 2026-12-31)

- **Docs**: the manual's other pages, 23 in all, had the faults that Daaki pointed out before. "Own" as a shorthand is gone ("the game's own party" is **the ready-made
  party**, and its sections are named so), and clipped phrases are whole sentences: a spell's target "is blinded unless it saves", a mastyrial's sting "does 30 damage more,
  unless the target saves against poison". A Kineticist's limits stand in the kit's entry, and the three psionic disciplines are described in sentences, on the creation screen too.
- **Changed: the USE and spell boxes, the item boxes, the Effects and Options tabs**: the same for the texts that the mod wrote, such as Flesh Armor, the spell arrows, Body Weaponry,
  Hold Person, the cahulaks and Inertial Barrier. No rule changed.
- **Fixed**: the report after a party is taken to Wake said "weapon specialization" for every class. It says weapon specs and weapon expertise.
- **Dev**: `test_manual.py`, `test_itempowers.py` and `itemsweep.py` read the new words.

**The right word for the weapon you chose, in the Loader too** (both games, branch `claude/weapon-terms`; Daaki's card, 2026-12-31)

- **Fixed: the Characters tab**: a Swashbuckler's weapon read "not yet", as if it didn't count. It now reads "weapon of choice".
- **Fixed: the dice log**: the starting weapon's line said "weapon specialization" for every class. It now says weapon spec, weapon expertise or weapon of choice, by the
  class and kit. In Wake, Terrannus has weapon expertise with the long sword, where the log said he specializes in it.
- **Dev**: `specialize.term` and `weaponchoice.chosen_as` give the word. No rule changed.
- **Dev**: `run_tests.py` gives each test file that is running an Xvfb screen for itself. On the shared one, `test_viewer_settings.py`'s windows sometimes took the
  keyboard from `test_viewer_large_text.py`'s, and the check failed.

**A new pass over the manual's wording** (both games, branch `claude/clearer-manual`; Daaki's ask, 2026-12-31)

- **Docs**: each class and kit now has the right word for the weapon it chooses, checked in the code: a weapon spec (fighters, gladiators, the Justifier), weapon
  expertise (other rangers, Battle Mage, Crusader, Mind Warrior) or a weapon of choice (Swashbuckler). WEAPON-SPECS.md opens with the three.
- **Docs**: clipped phrases became whole sentences, with examples, on the pages about kits, classes, races, fighting, spells, status effects and weapon specs. The creation
  screen shows the same words for races, classes and kits, and they still fit there.
- **Fixed: docs**: a thri-kreen Mind Warrior who chose the chatkcha throws it 3 times a round at every level. The attacks table gave 3, 4 and 5, for a case that can't happen. Color Spray, Confusion
  and Chaos now say what they do.
- **Dev**: `test_specialize.py` and `test_class_levels.py` read the tables' new wording.

**Regeneration after a Lifebinder's cure** (both games, branch `claude/lifebinder-cure-regeneration`; Codex's issue #2025, 2026-12-31)

- **Fixed: the dice log**: the last point that a high CON regenerated soon after a Lifebinder's cure read as the spell's again. The log had counted the
  kit's extra die as 1, so it never matched the hit points gained with the cure (`_finish_cure`).

**Keys for the pages, and W, A, S and D to walk** (both games, branch `claude/journal-and-wasd-keys`; Daaki's idea and card, 2026-12-31)

- **New**: on the map **J** opens the Journal, **C** the calendar, **O** the world map and **K** the Keys page, and the same key closes it. **W**, **A**, **S** and
  **D** walk as the arrow keys do, but not in a fight, where W is Wait. The Keys page lists them.
- **Changed**: **U** alone opens the spells and psionic powers. C did too. **F6** turns the animations on and off outside a fight, where A now walks.
- In DOSBox a second tap soon after the page opened, or a key on another keyboard layout such as Dvorak, closes it too (`OwnKey`, `key_state`; Codex's review of #2030).
- **Dev**: `MAP_KEYS` in both helpers, `gamepatch.spell_key`, `pagescreen.OwnKey`; `tests/test_map_keys.py`. The helpers' test for a fight is one routine now
  (`PP_FIGHTING`), so DSCLOG grew by 16 bytes. Dark Sun Recompiled needs its lists made again. [Played](playtest/logs/2026-12-31-page-keys-and-wasd.md).

**More faults of the games that ElWardoLoco found** (both games, branch `claude/wards-number-mixups`, 2026-12-31)

- **Changed** (Wake): Spike Growth does 2d4 damage, and slows whoever fails the save by a third, as in the Player's Handbook (Daaki's cards). It did no damage, and the Lowered Movement it gave slowed nobody. The dice log says that a save leaves the damage whole.
- **Fixed: the game** (Wake): seven places asked about the wrong creature: whom a foe strikes (Sanctuary, entranced), whose turn is lost as a hold ends, whose
  Strength breaks free, who strikes from inside an Anti-Magic Shell, a bolt with no caster, and the way the dying Tarr turns.
- **Fixed: the game** (Shattered Lands): the outline as a turn begins asked another creature whether to flash.
- **Fixed: the game** (both): a save file numbered 11 to 99, put in by hand, was read over other data as the load window opened: Shattered Lands froze, and the sequel quit.
- **Dev**: Loader patches alone, no helper change; the pieces are in `dos/rav_number_mixups.asm`, checked in `tests/test_ravwardfaults.py`. Both programs change, so Dark Sun Recompiled needs a new lift.

**Half-giant Brutes can hold two great axes or great swords** (both games, branch `claude/brute-two-greatweapons`; Daaki's idea and cards, 2026-12-30)

- **New**: one in each hand, the left one bone or obsidian. The kit's +2 to hit and damage is off meanwhile, and both hands have −3 to hit past the
  usual −2 and −4. View Character, the chance to hit and the dice log count it.
- **Changed** (Wake): its first great axe and two-handed swords weigh so little that any half-giant could hold two. Only a Brute can now, as in Shattered Lands.
- **Dev**: `heavy_other` in both programs (DEVELOPMENT-KITS.md). DSCLOG gained shared lookups in place of repeated code, so it is 16 bytes smaller; Dark Sun Recompiled needs its lists made again.

**The shadows of the arena's bone fence** (branch `claude/bone-wall-shadows`; Daaki's find, 2026-12-31)

- **Fixed: moving shadows on Dark Sun Recompiled** (Shattered Lands): the arena's bone fence and rocks threw the shadow of a solid wall, and the shade drawn into
  their pictures stayed beside it, as did some at the foot of the gallery. Light now falls between the bones, and the old shade is gone, there and on the other maps outdoors with bone fences, rocks,
  crystals and cacti. Wake of the Ravager's pictures have no such shade.
- **Dev**: `sunshade.py`: `THINGS_SHUT` (shut squares with a thing on them, no wall), `SHADES` (the shade in pictures, at the end of `SUNSHADE.DAT`) and
  `PALES`, `MOVED`, `WALL_ALSO`, `THINGS_ALSO`; `tests/test_sunshade.py`. No helper changes.

**A missed magic arrow, and part of a pile** (branch `claude/wake-leads-from-ward`; found by ElWardoLoco, Preserver Engine)

- **Fixed** (Wake of the Ravager): a magic arrow or bolt that missed left its power ready, and the next thrown weapon or sling stone that hit cast it
  (in the original game any blow did). `ammo_power`, 30 bytes in place. Shattered Lands keeps no such power.
- **Fixed** (both games): part of a pile laid down in a talk set the wrong counts (`pile_laid`, `pile_left`). In Wake one of three gems turned down left three and
  lost the rest of that pack from the list. In Shattered Lands Pehtucl's guavas that the talker had no room for were lost: the others take them now, or they lie
  on the ground, with a line (`scriptfixes._guavas_left`).
- **Fixed** (Wake of the Ravager): the mines' sea-blue gem, turned down, fell as a red one. [Played](playtest/logs/2026-12-31-ward-wake-leads.md).

**Celgor's scrolls shine** (branch `claude/all-scrolls-shine`; Daaki's film, 2026-12-31)

- **Fixed** (Shattered Lands): the six scrolls Celgor sells in the slave pens (Shield, Burning Hands, Blur, Cat's Grace, Lightning Bolt and Haste) lay still beside
  the game's scrolls, bought or not. They shine blue now as the rest do, in older saves too. They are the mod's, with no record in the objects file, so
  `stillshine.magic_objects` had passed them over; it names them now (`CELGORS`). Wake of the Ravager has none like them.

**I during a load, and a cure of one point** (branch `claude/finds-after-3-0-6`; issues 2010 and 2015, from Codex's playtest of 3.0.5)

- **Fixed: DSCLOG, DSCLOG2** (both games, #2010): I or U pressed while a map loads opens its screen once the map is there, but the same key didn't close it. The
  helper went by the key it had seen on the map. It now also looks at the window in front, so I closes the inventory and U closes Use however they
  were opened, by a click too (`MAP_KEY`). A shop is as it was.
- **Fixed: the combat log** (both games, #2015): a cure that gave exactly 1 HP to someone with a Constitution of 20 or more read "Gerakis regenerates 1 HP (CON 22)".
  The log now looks for what the cure's dice gave, once a cure (`DiceLog._cured`).

**Harder creatures on the Isles, by the 2nd edition books** (both games; branch `claude/creatures-by-the-book`; Daaki's plan of 2026-12-31)
- **New**: a white silt horror in the giants' cove, a red one in the Curse Ruins, packs of black ones, razorwings with the
  Cliff's floaters, a mastyrial on the Far Sands and, in Tyr every third night, a Great Feyr.
- **Changed**: floaters, wall-walkers and the horrors' bites paralyse, giants throw rocks, the wood golem casts and only magic
  weapons hurt it, obsidian golems smash their fists, Ssurran leaders and the shaman cast. Silt runners come twelve strong.
- **Changed**: the three silt horrors, the silt spawn, the razorwing, the wall-walker and the wood and obsidian golems are drawn new after the books'
  pictures, with 23 to 73 colors each (11 to 29 before) and six pictures to a blow. On Dark Sun Recompiled they go on moving while they stand.
- **Changed**: the red horror casts no shadow (`shadows.SUNK`): it lies half under the silt, and its shadow fell clear of it.

**At night the street stays dark round a lit house** (branch `claude/street-dark-from-indoors`)

- **Fixed** (both games on Dark Sun Recompiled): from inside a house the street was as bright at night as the room, and from the street the rooms were as dark as the
  night. Each now keeps its light, wherever the party stands.
- **Dev**: `nighttint._other_light` and `other_record` (`LIT2`, 12 bytes at FFF10h, written only where the program asks); `tests/test_nighttint.py`.

**Semyon's hints after their quests** (Shattered Lands, branch `claude/semyon-shipment-talk`; Daaki's report)

- **Fixed**: "Seen anything useful?" stayed in Semyon's talk in the slave pens after the quest, and he told of the weapon shipment again. The question
  goes once a party member has carried Thornwall, in a saved game too.
- **Fixed**: "Where was that gem again?" stayed too. It goes once the gem has come out of its grain pot (Daaki's choice). [Played](playtest/logs/2026-12-31-semyon-shipment-talk.md).

**The manual's pictures, compared with 3.0.6** (branch `claude/retake-pictures-3-0-6`; Daaki's ask, 2026-12-31)

- **Docs:** every picture and film was opened, and 32 of them taken again: the new light and shadows, the stone pointer on the Journal and the
  world map, words and Options rows that had changed, and four item icons. Ten that were 4:3 are now Dark Sun Recompiled's wide view.
- **Dev:** `playtest/logs/2026-12-31-pictures-for-3-0-6.md` has the list.

## Pull request #2026 ([merged 2026-12-31](https://github.com/daaki85/darksun-obsidian-edition/pull/2026))

Obsidian Edition 3.0.7 ([release notes](release-notes/v3.0.7.md)).

- **Fixed: Dark Sun Recompiled** (Recompiled #528, a player's report, 2026-12-30): Shattered Lands' build stopped at "unresolved reference to 'cpu_lar'" when 3.0.5 or
  3.0.6 was put over the folder of 3.0.1 to 3.0.4. 3.0.7 is 3.0.6 with Recompiled 0.3.7 alpha, and changes nothing in the mod.

## Pull request #2016 ([merged 2026-12-30](https://github.com/daaki85/darksun-obsidian-edition/pull/2016))

Obsidian Edition 3.0.6 ([release notes](release-notes/v3.0.6.md)).

**The manual's pictures of the weapon window** (branch `claude/weapon-window-pictures`; Daaki's question, 2026-12-30)

- **Docs:** `weapon-of-choice.png`, `weapon-picker-options.png` and `creation-weapons.png` taken again. The old ones, of 2026-12-27, had the words
  three rows lower, close to the buttons, as the window was before 3.0.4. No change to the games.

**Questions asked twice, and two log faults** (branch `claude/last-3-0-5-finds`; issues 2004 and 2007, from Codex's playtest of 3.0.5)

- **Fixed: Draj and the Isles** (Shattered Lands, #2007): the market's grate asked "Do you climb down?" again after No, at the party's next step on it. The game runs
  a place's script at each step inside it. A question now comes once, and again when the party has left the place and come back. 14 more
  questions had the fault: Draj's fields, hemp fields, market, pyramid, sewers and villa, and the pilot's chart on the Merchants' Isle.
- **Fixed: the area editor's maps** (both games): the same for a question ("ask" with no "else") on a map a player makes. A map already in a save needs nothing.
- **Fixed: the combat log** (Wake of the Ravager, #2004): protections that a creature starts a fight with read "Zontorra gives Blinking to Matthias", and Zontorra had cast
  nothing. A script's effect has a number where a spell has its caster. The line is "Blinking on Matthias" now. Shattered Lands has no such script.
- **Fixed: the combat log** (both games): after a rest or a journey, a member with CON 20 or more read "+8" with no reason. It is now "Ulf regenerates 8 HP (CON 20)".
- **Dev**: `areastory.asks_again` and `Story.round`; `dicelog._regained`. No helper changes.
  [Played](playtest/logs/2026-12-30-questions-once.md).

**Seven more talks** (Shattered Lands, the Grey Isles and Draj; Daaki's pick, 2026-12-30; from two athas.org fan books)

- **New**: the shaman of the tribe tells where the first ssurrans came from. A party that heard it can ask Dirssa the same question in front of the
  tribe, a second way to show him up beside the hunting songs.
- **New**: the ssurran hatchling on its father, Hadra on House Tsalaxa and the silt runners, the old pilot on what lies past the isles, and in Draj
  Xicotencatl on the gate guards, the potter on the ball game and Cuetzal on lying.

**The Loader: when an option counts, and Help for where you are** (branch `claude/loader-marks-and-help`; Codex's #1974, Daaki's card, 2026-12-30)

- **New**: each option starts with **[Now]** or **[Next start]** (`viewer._mark_options`), and LOADER.md explains the two. A test compares them
  with the page's Takes effect column.
- **Changed**: **Help** opens the manual at the part you are in: the Journal, the dice log, or the section of Options that is open and in view.
- **Dev**: `manual.HELP` and thirteen small pages, `manual/help-*.html`, made by `python -m dsloader.manual`; each leads to its part of the manual.

**Every picture can have more colors** (branch `claude/open-extra-colors`; for the release after 3.0.5)

- **New, nothing to see yet** (both games on Dark Sun Recompiled): figures, monsters, things, spells, icons, windows, faces, the pointer, the story scenes and
  Wake's films can be painted in more colors than the games' 256. No picture is painted yet, so the games look as they did. DOSBox keeps their 256.
- **Dev**: `colors.py` writes `COLORS.DAT` (Wake: `COLORS2.DAT`) at each start; `python -m dsloader.colors` with `export` or `import` gives any picture as PNGs and
  takes it back painted; `playtest/colortest.py` paints everything in test colors; `tests/test_colors.py`.

**Moving shadows** (branch `claude/moving-shadows`; for the release after 3.0.5)

- **New: outdoor shadows follow the clock on Dark Sun Recompiled** (both games): the sun's by day, one moon's in the evening and one's before dawn.
  An Options switch, **Moving shadows**, turns them off. DOSBox keeps the shadows it had.
- **Dev**: `sunshade.py` writes `SUNSHADE.DAT` (Wake: `SUNSHAD2.DAT`) at each start and tells the hour at FFFE8h; `tests/test_sunshade.py`.

**Lifelike light** (branch `claude/ground-catches-light`; for the release after 3.0.5)

- **New: walls and shut doors stop the light of torches, fires and carried lights on Dark Sun Recompiled** (both games). At night, whoever stands
  behind a wall counts as standing in the dark, friend or foe. People, trees, tents and pillars throw soft shadows, uneven ground catches the light,
  wet ground glints and lava glows. An Options switch, **Lifelike light**, turns it off. DOSBox keeps the light it had.
- **Dev**: `lit_things(walls=)` asks for a clear line while the program writes `WALL` at FFFD4h (`nighttint.WALLS_AT`); `DS_WIDE_RELIEF=0`.

**Standing figures look to the side with the whole head** (both games on Dark Sun Recompiled, branch `claude/idle-head-turns`; Daaki's cards, 2026-12-30; for the release after 3.0.5)

- **Changed**: now and then a standing figure turns its head, hair, hood or helmet with it, about halfway to one side and back, with a smaller step between; the eyes, the chin and the beard go with it. Before, only the face slid a dot aside. 265 pictures in 35 head shapes have it (`dsloader/facing.py`, `facing.json`); heads that fit none, such as the lizard people's, move as before.
- **Changed**: nobody begins a head turn in a fight, and a walk ends one at once. The programs' stepper now reads the fight's state, so DSUN.EXE changes in both games and Dark Sun Recompiled needs its lists made again. No helper changes.

**Floating text: what came of a spell, and every blow** (both games, branch `claude/floating-text-results`; Daaki's choice; with Recompiled's
`claude/floating-text-motion`)

- **New**: "Slow: saved", "Slow: resisted" and "Slow: unaffected" float over a spell's target, effects such as "Paralyzed" as they start, and a
  spell's healing as a green number.
- **New**: on Dark Sun Recompiled every miss and every hit shows, in letters larger when zoomed out, rising and fading; a last blow shows all its damage.
  No helper change: a mark in the label's slot (DEVELOPMENT-SCREENS.md, "Names over figures").
- **Fixed**: a text could be over before it was seen, when the Loader's pass was long (the first spell after a start).
- **Fixed**: the texts have the same colors in both games on Dark Sun Recompiled. The sequel's palette has no bright green, so healing's number was
  grey there; in DOSBox it now takes the palette's nearest green.
- **Changed**: the combat log, and the names and chances to hit that stand over things, are in full color on Dark Sun Recompiled, the same in both
  games. In the sequel the log's stone was purple in some areas. The log's numbers there are `LOGCOLOR.DAT`'s (`combatlog.write_colors`).
- **Changed**: the Loader's box "Names over figures" is a choice of three: none, in short, all. An unticked box reads as none.

**Small log faults, and the map check's blank panel** (both games, branch `claude/small-log-finds`; from Codex's playtest of 3.0.5)

- **Fixed: the combat log**: a cone cast on empty ground (Color Spray, Burning Hands) had no line when the fight ended at the cast. It says
  "Color Spray affects nobody" then too (`unreached.py`).
- **Fixed: the combat log**: a spell cast under a Prayer did 1 more damage than its line said. The line now has "+1 Prayer", or -1 for the other side's.
- **Fixed: the combat log**: a dead member read as failing a saving throw for full damage. The games roll for the dead too, and nothing comes of it, so the
  line says "is already dead -> unaffected", and only in Detail.
- **Fixed: the combat log**: on a very slow computer a hit "takes none of the 13 damage", then lost the 13 hit points. With nothing known that stops the
  weapon, the log waits up to 60 seconds of the same turn, not 15 (`HIT_WAIT_UNKNOWN`).
- **Fixed: the combat log**: "-1 Prayer, the other side's +2 DEX 16 dodging" is now "-1 Prayer +2 DEX 16 dodging". Spook and Protected vs Evil have
  what explains them in brackets, for the same reason.
- **Fixed: the area editor**: Check all maps left a blank rectangle over the map until the last map was checked.
- [Played in both games](playtest/logs/2026-12-30-small-log-finds.md).

**The combat log tells what you buy** (both games, branch `claude/log-purchases`; Daaki's card, 2026-12-30; for the release after 3.0.5)

- **New**: a line for each purchase beside the one for a sale: "Gerakis buys Leather Cloak for 24 ceramic pieces". The price is what was paid. Prices, goods and money
  don't change.
- **Dev**: `purchases.py`, `tests/test_purchases.py`; no helper changes. [Played in both games](playtest/logs/2026-12-30-log-purchases.md).

**Abelard's orange leaves the pack** (both games, branch `claude/gifts-leave-pack`; issue 1998, from Codex)

- **Fixed: the game** (Wake of the Ravager, #1998): a fruit given to Abelard stayed with the party, showing another spell's icon. A script that takes 1 of a
  magic item counts it off the word that holds the item's spell, as off a pile. He takes the whole fruit now, from his menu or used on him (`abelard_fruit`).
  A fruit in a saved game that shows another spell than its own is put right (`ravgear.fruit_spell`).
- **Fixed**: Helmine (Wake) kept both her Nets +1 after giving one. With every pack full, Mehtar and the Warren Chief (Shattered Lands) laid their gift down and kept a copy.
- **Checked**: every other script that takes a thing from the party or gives one, in both games. [Played](playtest/logs/2026-12-30-gifts-leave-the-pack.md).

**Talks that locked the game** (both games, branch `claude/stuck-talks-repair`; Daaki's choice, after Shattered Lands Enhanced's list of kept bugs)

- **Fixed**: attacking **Asim Drac** in Wake of the Ravager, talking to him in the fight and choosing "I've got some questions." left WHAT DO YOU
  SAY? with nothing under it, and the game had to be closed. His questions come up now.
- **Fixed**: **Kalinin** in Shattered Lands did the same once the party had struck both groups of his travellers and everyone was dead. The two
  replies written for it come up now.
- **Fixed**: any other talk with no reply left closes, in both games, after a click on the last words (`menu_command`, which takes in
  `menu_places`). [Played](playtest/logs/2026-12-30-stuck-talks.md).

## Pull request #2005 ([merged 2026-12-30](https://github.com/daaki85/darksun-obsidian-edition/pull/2005))

Obsidian Edition 3.0.5 ([release notes](release-notes/v3.0.5.md)).

**"Your first evening" is now the "Quick start guide"** (the manual; Daaki's card, 2026-12-30)

- **Docs**: the page has a name that says what it is for. Its web address, `first-evening.html`, stays, so links to it still work.
- **Docs**: the player pages say "widescreen" or name Dark Sun Recompiled where they said "wide" alone, and its page says what the wide view is.

**The log tells the fall before the death** (both games, branch `claude/playtest-log-and-grates`; from Codex's playtest of 3.0.5)

- **Fixed: the combat log**: a member whom the poison of the same blow killed "has died" first and "falls Out Cold, bleeding at -4 HP" after it, and no
  line told what killed. Now the fall comes first, then "takes 30 more damage, now at -34 HP", then the death (`_fell_first` in `dicelog.py`,
  `Bleeding.tick` in `deathrules.py`). The death was right: only the lines were wrong. [Played in both games](playtest/logs/2026-12-30-log-order-and-look.md).
- **Checked, nothing changed**: Look on the grates and the cabinet of Wake's Garden shows an empty picture in the original game too. Both games leave out
  the picture of a thing with buttons that is wider than 85 or taller than 43 dots.

**A click in a shop buys what it shows** (both games, branch `claude/shop-shelf-order`; found in play, no issue)

- **Fixed: the game's shops**: a click could pay for the thing shown and hand over another: 24 for a scroll worth 3,000, or 1,512 for a staff sling worth 2. An open
  shop knows its goods by their place in the trader's list, and the mod moved them. A magical item sold went to the front of the list (`buyback.py`; the sequel's
  `SELL_KEEP` in DSCLOG2). It goes to the end now. In Shattered Lands the mend for gear people wear (`pickpocket.mend_npc_lists`) also took the shop's
  numbers for places on the body. It waits until the shop is closed. The original games don't have the fault. 3.0.4 does.
- **Dev**: DSCLOG2 changes, so Recompiled needs its entry list. `tests/test_ravsellkeep.py`. [Played in both games](playtest/logs/2026-12-30-shop-shelf-order.md).

**Experience the party could walk past** (Shattered Lands, branch `claude/tunnel-fall-xp`; from Codex's 3.0.5 playtest, no issue)

- **Fixed**: the 3,000 experience for reaching the fall in the Collapsed Tunnel was paid on column 112 alone, and the way out opens at 108,24. It is paid now
  where the road comes to the fall, whichever way the party goes on. The crawlway pays a party that hasn't had it, because a save made in the tunnel
  keeps the map's old triggers. One saved past the tunnel gets it on the way back. Nobody gets it twice.
- **Checked**: the other experience paid on a square in the Isles and Draj can't be walked past. [Played](playtest/logs/2026-12-30-tunnel-fall-xp.md).

**The party stays put after a load, and surprise in the log** (branch `claude/stand-still-after-load`; issues 1992 and 1993, from Codex)

- **Fixed: the game** (both games, #1993): after a load the party's members walked to other squares by themselves, in Wake of the Ravager's pyramid through a wall of fire. A save
  doesn't keep the way the leader last walked, which their places follow. The Loader works it out from where they stand (`formation.py`). The original games do it too.
- **Fixed: the combat log** (Wake of the Ravager, #1992): enemies who surprise the party were missing from the first round's order. They roll nothing: 30 + DEX, and they win ties (`GameData.surprisers`).
- **Checked**: [both played](playtest/logs/2026-12-30-still-after-a-load.md), the original Wake too.

**An empty page, a plus written twice and a name in one word** (branch `claude/use-window-keys`; issues 1985, 1986, 1987 and 1989, from Codex)

- **Fixed: the game** (both games, #1986): a right-click on an item's open page showed an empty page called UNKNOWN when the item's magic has no text: the
  Manual of Quickness in Action, the Tome of Understanding, the Storm Ring, El's Drinker, the Belt of Might. It closes the page (`script_item_page`, which did so
  for things used by a script). Items with a written spell still turn to it.
- **Fixed: the combat log** (Shattered Lands, #1987): an attack with a weapon whose name has its plus in it wrote it twice, "Bone Gythka +3 +3". No name in Wake of the Ravager has one.
- **Fixed: a name of the original game** (Wake of the Ravager, #1989): "SkeletonWarrior" is "Skel. Warrior" in the turn box, the Look box and the log. A name has room
  for 15 letters, so the whole one doesn't fit (`skeleton_warrior`). Those already on the map in a save keep the old name.
- **Checked** (#1985): U closes the Use window after Tab too since the mend for I (#1975). A test has Tab now.
  [All four played](playtest/logs/2026-12-30-unknown-page-and-names.md).

**A standing figure's face moves in one piece, and calmer standing figures** (both games on Dark Sun Recompiled, branch `claude/idle-heads-whole`; Ward's report, Codex's review #1982, Daaki's card)

- **Fixed**: as somebody looked aside while standing, the forehead and eyes went a dot to the side and the mouth stayed, worst on half-giants.
  The breath also pressed some faces together, dwarves' most of all. The head now moves whole, the party's too.
- **Changed**: people stand still between their movements, never take two deep breaths in a row, and lean to either side, where it was
  always the right.
- **Changed**: a mastyrial's tail also moves by itself, and Wake's giant snakes flick the tongue once or twice, with pauses of different lengths and a lighter tip.
- [Played](playtest/logs/2026-12-30-idle-heads-whole.md). No helper change.

**The old class rests, and Computer Control stays on** (both games, branch `claude/computer-control-stays`; Daaki's cards, 2026-12-30)

- **Fixed: a fault of the original games**: a human's old class went on working after a change of class: thief skills, psionic strength, a druid's
  bonus against fire and lightning, healing at a rest. The games' "level in a class" routine now leaves it out until the new class's level is higher (`oldclass.py`).
- **Fixed: a fault of the original games**: Computer Control went off when fear, charm, confusion or berserk ended, and in Wake when any effect did.
  It stays as the player set it (`computercontrol.py`). [Both played in both games](playtest/logs/2026-12-30-old-class-and-computer-control.md). No helper change.
- Found by reading the findings of [dark-sun-wake-redux](https://github.com/kibertoad/dark-sun-wake-redux), a rebuild of Wake of the Ravager.

**One "Intruders!" at El's temple** (Wake of the Ravager, branch `claude/one-alarm-at-els-temple`; issue 1978, from Codex)

- **Fixed: a fault of the original game**: on the temple's steps the yuan-ti guards shouted "Intruders!" one after another, and every shout
  stopped the fight. Now no guard shouts it once a fight is on. The same guards still join, so the fight is as hard as it was
  (`one_alarm`, script 245). [Played](playtest/logs/2026-12-30-one-alarm-at-els-temple.md), the original game too. Shattered Lands has no such repeat.

**Five Loader faults** (both games, branch `claude/loader-tab-text-faults`; issues 1969, 1971, 1972, 1973 and the first point of 1974, from Codex)

- **Fixed: the area editor**: **Test from here** said that saves made in a test aren't kept. They are, and it now says where: `area-test-saves/made-in-test`.
- **Fixed: Options**: **Tab** and **Shift+Tab** scroll to the control they reach, and Page Up and Page Down work from it. The same on the Characters tab. A click doesn't scroll.
- **Fixed: large text**: rows of buttons and options go on in another line where they were cut off, on every tab. "Put a save in a slot..." was cut at the normal size too, in the smallest window. In a low window a log's search box and filters fold under one button, and the characters' cards stand one under another in a narrow pane.
- **Fixed: Options**: **Lighter map in Wake of the Ravager** and **Richer map colors** are greyed out while **Full color light** is off. Recompiled uses neither without it.
- **Fixed: Options, Docs**: when **New spells** counts in Wake. Off counts at once; on waits for the next start only if the game was started without them.
- **Dev**: `theme.Flow` (a row that goes on in another line), `theme.LogHead` (the rows that fold), `ScrollArea.see`; `tests/test_viewer_large_text.py` measures every control at three window and text sizes.

**Ended games in the Loader** (Linux and macOS, branch `claude/ended-games-linux`; from Codex's playtest)

- **Fixed: a game that had ended counted as running** until the program that started it collected it (`<defunct>` in `ps`), so the Loader could take it for the game to connect to. `process.list_processes` leaves such processes out.

**Clearer texts in the Loader** (both games, branch `claude/loader-clearer-texts`; issue 1974, from Codex)

- **Options**: **Full color light** says that lights reach farther at night, and that whoever stands in one is easier to hit. **Species enemies** says how to put off the choice.
- **Restore defaults** says that it also clears your choice under **What runs the game**, and what the next start uses then.
- **Fixed: wording** in three lines of talk in Draj, and in two rows of the manual.

**Look's magic resistance** (branch `claude/look-magic-resistance`; issue 1961)

- **Fixed: Look showed a creature's magic resistance without what it wears** (both games): the tunnel's Earth Elemental in Shattered Lands said 25%,
  but spells met 40%, since it wears an Amulet of Magic Resistance. Look now counts the amulet, and Lower Resistance too. The dice log and
  Look take the number from the same place (`resistance.py`).

**Project Force's damage and its log line** (branch `claude/project-force-log`; #1976)

- **Fixed: the dice log** (both games): the line for the save left out the target's AC. A roll of 4 against AC 10 read "full damage, 4", but 14 HP
  were lost. Now it reads "full damage, 14 (4 rolled, AC 10)", or "half damage, 7 of 14" with a save. The HP lost were right.
- **Changed: the game** (both games): the AC in Project Force's damage counts the target's DEX and shield, as in *The Complete Psionics Handbook*
  (p. 41; Daaki's choice). The games counted it as from behind, without them (`project_force_front`).
- [Played](playtest/logs/2026-12-30-project-force.md).

**A strike from a foe's corner, and Tyr's streets by night** (branch `claude/small-finds-3-0-5`; left from the playtests)

- **Fixed: the game** (Wake of the Ravager): told to strike a foe further off, a party member stood still when the four squares straight beside
  it were taken or barred, though a corner was free and a blow lands from there. The game tries the corners too now, as Shattered Lands does
  (`foe_corners`, 25F53h). It does so for the party alone; a foe's walk is as it was. [Played](playtest/logs/2026-12-30-small-finds.md).
- **Fixed: the night** (Wake of the Ravager): by night the whole street in Tyr turned to a room's amber light as the party walked behind a house.
  The two rows of squares behind each house are street, and were counted as indoors (`ravlog.TYR_BUILDINGS`).

**After Raise Dead, the arena's opening, and the I key** (branch `claude/raise-dead-limits`; issues 1965, 1966, 1970 and 1975)

- **Fixed: Raise Dead's limits ended with a fight** (both games; 1965): whoever was raised can't attack, cast or move in a fight until a rest, Heal
  or Free Action. But the games' code at a fight's end takes effects off everybody: all four limits in Wake (85DE0h), Stuck in Shattered Lands
  (789D4h). The Loader now remembers them in a fight and puts them back after it (`deathrules.Weakness`). With the switch "Falling, dying and
  Raise Dead by the book" off, Wake's end with the fight as in the original.
- **Fixed: the combat log's advice** (both games; 1966): a character with No Attacks was told to right-click for the attack pointer, or that a foe
  was out of reach. The line is now "Zontorra can't attack until a rest, Heal or Free Action", and Tab no longer shows such a character a chance
  to hit or offers Enter.
- **Fixed: XP for a fight the party only watches** (Shattered Lands; 1970): since 3.0.4 a kill pays every living member, and Celgor's kills in the
  arena's opening paid too, 2,750 each for the rampager. The original game pays nothing there, because the arena's script puts the party on no
  side for the show. The patch `kill_living` now asks for a side. Wake has no fight like it.
  [Played](playtest/logs/2026-12-30-raise-dead-limits.md).
- **Fixed: DSCLOG, DSCLOG2** (both games; 1975): I didn't close the inventory once another key had been pressed there, such as Escape on an item's
  box or 2 for the second member. The helper then forgot which key had opened the screen (`MAP_KEY`). Now only a letter makes it forget, because V,
  E, C and U lead to other screens.

**Magic resistance by the book** (branch `claude/magic-resistance-by-the-book`)

- **Fixed: the game** (both games): a d100 equal to a creature's magic resistance stops the spell, as in the Player's Handbook. It used to take a
  roll under the number, so 75% stopped 74 in 100 and 100% missed one (`resist_equal`). Mind Bar against Domination goes by the same rule.
- **Fixed: the dice log**: its line for the roll follows.

**The summary of a lost fight, and fallen allies** (branch `claude/fight-summary-defeats`; two faults from Codex's 3.0.4 playtest, with no issue)

- **Fixed: no summary after a defeat, or one that said "Fight over"** (both games): the Loader looked whether the whole party was down. But the
  game stands everybody who is Out Cold up with 1 HP just before the defeat window, so a party that ended so looked as if it stood. The Loader
  now reads the game's own flag for a lost fight (`GameData.party_lost`: DS:116Ah, the sequel's byte 13FBh). The summary comes a second after
  the last fall, or at once when the window is closed sooner.
- **Fixed: fallen allies counted as kills** (both games): a summoned elemental, or a helper such as House Gazit's Butler, was a kill in the
  summary and a name in the XP line. Only a creature that has stood on the foes' side counts now, also when it was charmed later
  (`PartyTracker.foes`).
- **Fixed: the Loader's readable log** gives the summary of a lost fight the same look as any other.

**A click ends a voice in DOSBox too** (Wake of the Ravager, branch `claude/voice-click-dosbox`)

- **New**: in DOSBox and DOSBox-X a click now ends the voice of a spoken scene and brings up the text, as on Dark Sun Recompiled since 3.0.1.
  The longest voice, at the Verini Temple's meeting, is 2 minutes 25 seconds. The patch (`voice_wait`) was left out there because a second
  arrow showed beside the game's. DSCLOG2 now draws none in that wait (`VOICE_IP`). Shattered Lands has no such voices.
  [Played](playtest/logs/2026-12-30-voice-click-dosbox.md).

**Prayer's damage in the combat log and the fight's tally** (branch `claude/prayer-damage-tally`; issues 1955 and 1956)

- **Fixed: the logs** (both games): a hit's line now names Prayer's 1 damage, "+1 Prayer" or "-1 Prayer". Both games add it as the blow lands
  (79C8Ah, the sequel's 83492h), so 18 HP went at a hit "for 17". The line for the spell itself says "to hit, damage and saves".
- **Fixed: the fight's tally** (both games): a loss a point above the hit's roll was taken as the start of the next hit, and that hit's damage was
  then nobody's: 33 dealt where the foe lost 40 (`fighttally._hits_land`).
- **Fixed: "takes none of the damage"** (both games; 1956): two hits rolled 15 and 16 took 16 and 15 HP under Prayer. The first loss was read as the
  second hit's, so the log said that the first was resisted. The rolls now have Prayer's 1 in them, and each loss finds its hit.
- **Docs**: the magic page says that Prayer changes damage too.

**Enter on a foe chosen with Tab** (branch `claude/enter-attacks-target`; issues 1946 and 1954)

- **Fixed: DSCLOG** (Shattered Lands): with the computer busy for a moment, Enter on a foe chosen with Tab went to the game, which does nothing
  with it, and the fighter stood idle. The helper took Tab and Enter only when the map had been drawn within the last tenth of a second. It now
  asks the game whether a window is up (`SHARED_map_open`). L, M, O, U and I are read the same way now, in both games.
- **Fixed: the game** (both games): told to strike a foe further off, the game walks to the free square beside it that is nearest in a straight
  line, and wrote NO PATH FROM HERE if nobody could get to that one. It now takes the nearest square there is a way to (`foeways.py`,
  `SHARED_foe_ways`).
- **Fixed: the combat log** (both games): the line that tells why Enter did nothing was sometimes missing after NO PATH FROM HERE, and on a
  busy computer it could come before a blow that then landed (1954). It now waits until the map's loop has run a few times too (`targeting.PASSES`).
- **Fixed: both helpers**: M, U and I always close the screen they opened. The map's loop can run once more before that screen comes up, and the
  helper had then forgotten which key it was (`overhead_next`).

**Algernon, a mastyrial's healing and Hadra's quest** (branch `claude/sage-mastyrial-hadra`; issues 1947 to 1950, from Codex's playtest)

- **Fixed** (Shattered Lands, 1947): Algernon's goodbye offered his only wand and the obelisk gem at every visit after he had given them. It was so in the
  original game. The first offer is unchanged (`scriptfixes`, GPL 211 at 5F6h).
- **Fixed** (Shattered Lands, 1948): his list of things to ask about has the items' names: Swiftbite (it said Swift Bite), Dark Flame, Terror Blade, Blackmace, Drake
  Armor, Shimmer Armor and Grey's Scale (`alagorn.REPLIES`).
- **Fixed: the logs** (1949): the 3 HP that a mastyrial heals twice a round read "from Poison (30 damage)", or from whatever spell had just been cast. The line now says
  "Mastyrial regenerates 3 HP". In both games, no healing is put down to a monster's poison.
- **Docs** (1950): the people page says that **Hadra's brother** ends at Hadra's camp in the Far Sands, as the Journal has it.
- **Docs**: the manual calls the sage of the Red Sands Plateau Algernon, as he calls himself in the game. It said Alagorn (the code's modules keep that name).

**A press on the combat log, and Prismatic Sphere's name** (branch `claude/log-press-and-sphere`; Recompiled's issue 497, issues 1939 and 1943)

- **Fixed: DSCLOG2** (Wake of the Ravager): on a slow computer a press on the combat log could walk the party there, or spend movement in a fight. The
  helper kept the press from the game only when the map had been drawn within the last tenth of a second. It now asks the game whether a window
  is up (`SHARED_map_open`, as F5 since 1915). A press while a saved game loads still changes nothing (908). In Shattered Lands the log
  kept every press before too.
- **Fixed: the combat log** (Wake of the Ravager): the magic resistance roll against Prismatic Sphere said Prismatic Wall, whose spell the sphere casts.
- **Fixed** (Wake of the Ravager, issue 1943): the party's Prayer hindered a creature the party had summoned, on attacks, damage and saves, since the game counts summoned creatures as a separate side. It now helps them, and an enemy's Prayer hinders them. The combat log says the same.

**Kurzak's time after Legcrusher** (Shattered Lands, branch `claude/kurzak-fountain-alarm`; Daaki's find and choice)

- **Changed**: Kurzak sounds the alarm 120 game seconds after Legcrusher's speech, not 60. A round of a fight takes 60, so a party that killed
  him at the fountain came back to the alarm at Dinos's doorway. [Played](playtest/logs/2026-12-30-kurzak-alarm-after-legcrusher.md).
- **Fixed**: Legcrusher struck before he spoke never started that time (the original's fault). `kurzak.with_patience`, `with_blow`; scripts
  only, no helper or program change.
- **Docs**: the manual said there was no alarm after his attack at the fountain.

**A reward for telling Semyon about Thornwall** (Shattered Lands, branch `claude/semyon-thornwall-reward`; Daaki's ask)

- **New**: once a party member carries Thornwall, telling Semyon in the slave pens pays each member 250 experience points, with the sound of a
  finished quest. It pays once, also in a save where he was told before, and the reply is gone after.
- **Changed**: the Journal's quest "The guards' crate" stays open until Semyon has been told.
- **Fixed**: the words of a reward in the middle of a talk stood under the speaker's portrait. They have the game's stone sun, as its own quests'
  do: Dinos's vulture and the Tari Guardian's skull as well (`pensasks.reward`).

**S keeps the Chitinward** (both games, branch `claude/s-keeps-named-gear`; Daaki's report, "S at a vendor sells the chitenward")

- **Fixed**: the Chitinward has had no plus since 3.0.0, so S in a shop took it for plain gear and offered it. S now keeps everything with a name of
  its own: also Koeatl's Cloak, the Serpent Ring, Seeker, Dapartea's Helm, the Fine Bow, the Eternal Light Coin and the two Lanterns of Continual
  Light and Darkness. You can still sell them by hand.
- Every item of both games was put through S's rule: nothing of metal is offered.

**The manual, shorter** (both games, branch `claude/manual-review-rest`; Daaki's card, "Shorten it for 3.0.5", on Codex's two reviews in #1933)

- **Docs**: repeated rules, old item places, the history of charges and lists that stood on two pages are cut. No number used in a fight went. Wake's
  gear is told on its items page alone, **Choosing a kit** stands before the kits, and the slot tables end at the highest level of each class.
- **Docs**: a fighter's second weapon spec (5/2 attacks at 13th level, 7/2 at 21st), who gives Wake's deck, powerstone and Chatchka +1, where the other
  four bracelet powers are, and how a fighter can have grand mastery with a double spear.
- **Docs**: the README's wide picture shows the opening arena, no longer a late temple. Five creation pictures have the current words.
- **Dev**: tests hold the second weapon's attacks and the levels at which the slot columns end. The Loader page no longer quotes the New content note, so its test is gone.

**The manual review for 3.0.5** (both games, branch `claude/manual-review-3-0-5`; Codex's review, #1933, each finding checked against the code first)

- **Docs**: facts put right: when the game saves by itself, resting at Wake's inn, 39 places on Wake's ADD list, 45 quests and deeds in Wake's Journal,
  what a defiler's scroll sells for, Kurzak's prices (now a rule in place of an old table), which Cahulaks and Chatchka carry a spell, backstabs, the
  95% limit on thief skills, the Elvenkind gear by night, rangers' weapon specs and the dice log's examples. The whole Raise Dead table is there.
- **Docs**: the uninstall steps name the files that hold custom items. Spoiler warnings stand before the pictures and lists they are about. The table of
  where the mod's weapons are in Wake is on the items page, and DOSBox-X's link goes to its downloads.

**The druid's and the ranger's panels on the creation screen** (both games, wide view, branch `claude/manual-review-3-0-5`)

- **Fix**: the rewritten texts were too tall for their panels, which would have dropped their last sentence, on weapons. The races they need are now
  written shorter ("not dwarf or mul"), and `test_creation_panel_fit` measures the classes too.

**Nine psionic powers by the book** (both games, branch `claude/psionic-powers-by-the-book`; Daaki's choice, from a study of every power against
*The Complete Psionics Handbook*)

- **Fixed**: Synaptic Static stopped 95 powers in 100 at any distance, because the game dropped the user's score. Now both sides roll their scores,
  and it reaches 90 yards. It gets weaker past 20 yards and again past 50.
- **Fixed**: Energy Containment never ended. It lasts ten rounds. A save against fire, cold or electricity rolls a doubled d20: no damage if it's
  made, half if it fails.
- **Fixed**: Mind Bar stops Domination and Mass Domination three times in four, as it does other spells on the mind.
- **Changed**: Life Draining heals your wounds first. What is left over is extra health for an hour, up to 10 above full.
- **Changed**: Inertial Barrier takes a roll of the attacker's own dice off missiles, fire, acid, gas and some breath weapons, for everyone within
  3 yards. It stopped every missile before, for its user alone.
- **Changed**: Control Body's victim fights at -6 to hit, Graft Weapon gives +1 damage too, a save against breath halves Project Force, and Ballistic
  Attack must roll to hit.
- **Changed**: the powers' descriptions, the Effects screen and the dice log say all this.
- **Docs**: Superior Invisibility lasts through 15 blows, not one.
- **Dev**: `psionicbook.py`, `dos/psionic_*.asm`, `dos/rav_psionic_*.asm`, `tests/test_psionic_book.py`.

**Area editor: a test's save lets the party walk, and buttons stay in sight** (both games, branches `claude/test-from-here-reload` and `claude/area-editor-plain-words`; #1937 and #1938)

- **Fixed**: a save made on the map during **Test from here** sent the party back to the start square at nearly every step once it was loaded again.
  Now the party stays where you saved, and walks on. [Played](playtest/logs/2026-12-30-test-from-here-reload.md).
- **Fixed**: on a low screen (1280x720) **Check area** hid Close and **Check all maps**, **Keys** hid Close and Wake's **Walls** hid Draw. The page scrolls and
  the buttons stay. **Check all maps** names a file it can't read and checks the others. Wake's map name box says 1 to 15 characters.
- **Changed**: **Check area** says what each limit is in plain words. Point at a line to see what it counts and its name in the game's files. A map with no
  way in is told how to draw a doorway. Wake's **Rename** button is called **Map name**, as in the menu.
- **Fixed**: on Linux the names in **Save as** and the editor's other file windows were nearly white on white with Python's newest Tk (9.0), and so was the
  button under the pointer with every Tk (branch `claude/save-as-file-names`; #1967).
- **Docs**: the guide opens with the person you'll make. Its first map has a place for Wake's person, says when Pillow is installed and how to get the eye.
- **Dev**: `editormenu.Page`, the scrolling page that Area scripts had, is shared by the four windows.

**Each class's levels in the manual** (both games, branch `claude/class-level-tables`; Daaki's ask, "it should show the classes leveling progression")

- **Docs**: every class on the characters page has a table of its levels: XP, THAC0, attacks, better saves, weapon specs, spell levels and what else is
  new, up to the highest level in each game, with links to the rest. The two big XP and THAC0 tables are gone, because the class tables hold them.
  The page also says how PSP grow. Magic page: a fire cleric's immunity to fire is in Shattered Lands only.
- **Dev**: `test_class_levels` holds the tables against `tables.py`, `specialize.py` and the two caps.

**The text review for 3.0.5** (both games, branch `claude/text-review-1929`; Codex's review, #1929, of the text a first-time player reads)

- **Fixed**: lines that told the wrong thing. An Elementalist gets new spell levels on time, and has fewer slots. Leaving an enemy's reach gives that enemy the free attack. F9 works in a fight.
  Heal in Wake leaves 1 to 4 hit points missing. An item report that couldn't be saved no longer says that it was.
- **Changed**: the logs say what their numbers are (`fails to save vs Fireball (rolled 11, needed 16+)`), and why a helpless target is hit whatever
  the roll (`-> HIT (Paralyzed)`). A fallen member's line says at how many hit points they die. No rule or number of the games changed.
- **Docs**: about 200 passages of the manual, the Loader and the creation screen's boxes in clearer words.

**Five faults from the playtest of 3.0.4** (both games, branch `claude/three-playtest-faults`; issues 1915, 1916, 1925, 1930, 1931)

- **Fixed: DSCLOG and DSCLOG2**: on a slow computer F5 could switch the sound effects ("SOUND EFFECTS ON") and make no quick save. The helper took
  F5 and F9 only when the map had been drawn within the last tenth of a second, and otherwise left them to the game. It now asks the game whether
  a window is up (`LOOP_ON`, `SHARED_map_open`), so on the map they are always the Loader's, and in a window or a talk always the game's.
- **Fixed: the combat log**: a sale told nothing when the item was held, or the merchant's question left open, for more than about 3 seconds. The
  Loader now keeps the item in mind while the shop is open. The panel in the game shows sales too, and one piece is a `ceramic piece`.
  In Wake of the Ravager a sale to a merchant who pays less than others (Tyr's pay 90%) was never told. S paid the full price there; now it pays what SELL does.
- **Fixed: the combat log**: damage rolled against a thing whose script turns the attack away (the arena's Announcer, Dagolar's mirror, Wake's iron
  gate and Elder Brain) stood without a word. Now: `Announcer takes none of the 6 damage: a magical ward blocked the attack`.
- **Fixed: the combat log**: a second Aid that rolled lower read as damage ("takes 3 from Aid"). Now: `The new Aid gives Finster 5 extra HP in place of
  8, now 42/37 HP`.
- 1925, a Look window with 21/10 HP, was Dark Sun Recompiled's and is fixed there.
- **Dev**: `wards.py`, `itemwatch.PutDown.in_shop`, `sell.shop_open`. [Played](playtest/logs/2026-12-30-five-playtest-faults.md).

**Mirlon after Semyon's rescue and Pehtucl's death** (branch `claude/mirlon-after-pehtucl`; Daaki's report)

- **Fixed** (Shattered Lands): with Pehtucl dead, Mirlon led the party to the empty room and wandered off. He now finds him gone there, with the
  scene the game has for it, and stays; or the party tells him first ("Pehtucl is dead."). A party that gave him the gem can then have it back.
  Asked whose the gem was, he says that Semyon is back in the pens or dead, as Dinos does, or that he last saw him chained in the arena.
- **Fixed** (both games): a person whose walk the party has blocked goes on after 4 game seconds, not 30.
- **Fixed** (Shattered Lands): the gem given to Mirlon in his talk went into Merzol's pack.
- **Fixed** (Shattered Lands): asked for the gem back by somebody with a full pack, he lost it (#1951). It goes to the next member with room, or
  stays with him until the party asks again.
- **Dev**: `mirlon.py`, `stuckwalk.WAY_SHUT`. [Played](playtest/logs/2026-12-30-mirlon-after-pehtucl.md).

**A trader speaks after the shop closes** (both games, branch `claude/empty-talk-after-shop`; Daaki's report)

- **Fixed**: Celgor's shop in the slave pens left the talk's box empty unless a scroll was sold (since 3.0.1). Three of the games' own talks did the same:
  Kel's in the Elven Caravan once he has sold out, and in Wake of the Ravager the road traders' and the jann leader's when given nothing. Each has a line now.
- **Dev**: `kalzith.shop`, a repair of GPL 25 (`scriptfixes`), detours in the sequel's GPL 43 and 54 (`ravscripts`). [Played](playtest/logs/2026-12-30-words-after-a-shop.md).

**The sound of a quest's experience, whenever a quest pays** (both games, branch `claude/quest-reward-sound`; Daaki's find)

- **Fixed**: water for Semyon paid 750 experience without the reward's sound. The game skips a sound while one of a higher priority plays, and
  the arena crowd's noise outranked it. The reward's sound now ranks with the highest (`quest_sound`, one byte of DSUN.EXE). Wake of the
  Ravager's sounds all rank the same, so nothing changes there. [Played](playtest/logs/2026-12-30-quest-reward-sound.md).
- **Fixed**: awards that never asked for the sound play it now, thirteen in Shattered Lands (Draj's army beaten, the oasis cleared, Karas's men
  freed) and twenty-one in Wake of the Ravager (the air drakes' nest, the Jann saved, El destroyed), and the two the mod had added itself
  (Gedron's alliance, the Lava Rift hermit). Small ones to one person for a skill stay silent.

**Flesh Armor for characters without psionicist levels** (both games, branch `claude/flesh-armor-roll`; Daaki's choice, "Roll the armor by the book")

- **Fixed**: Flesh Armor makes AC 10 minus the psionicist level, so anyone without that class paid 8 PSP for AC 10. Now their power check picks the armor
  by the book's table (The Complete Psionics Handbook, p. 60): a 1 gives AC 9, 11 or more AC 3, and the power score itself is 1 better. It stays the
  same while the power is kept up, and in a saved game. Psionicists keep the old rule.
- **Changed**: the power's description gives both rules. The Effects screen and the dice log give the AC that was rolled.
- **Docs**: only Flesh Armor grows with the psionicist level; HOW-THE-GAME-WORKS.md said other characters use every power at level 1.
- **Dev**: `SHARED_flesh_armor` in both helpers, `tests/test_flesh_armor.py`. [Played](playtest/logs/2026-12-30-flesh-armor.md).

**The arena's Announcer moves in his box** (Shattered Lands, branch `claude/announcer-moves`; Daaki's film, "the announcer doesn't animate, but the others do")

- **Fixed**: the game painted him into the stone box as one still picture without a script, so he stood like a statue between the two
  groups of the crowd. He breathes now, turns his face to both sides of the gallery and lifts a hand to it (`arenabox.py`, frames made
  from the player's own picture). Papan, who has the box after the war, breathes and turns her face to both sides too.
- They move in DOSBox as well, as the crowd does. A game saved before this has them at rest for good, so the Loader begins their round (`idle.Waker`).

**House Gazit's second half** (Wake of the Ravager, branch `claude/house-gazit-second-half`; Daaki's three choices of 2026-12-29)

- **New**: the quest goes on after the fight in Acar's house, to an ending. SSI wrote its people and drew its place, and left no way to them. Garzak
  waits behind Acar's tapestry and asks for a magic tapestry. The one in the north wall there leads to his people's place among the stars, where Oredon
  sits caged. Given the tapestry, Garzak betrays the party. Oredon can shut the psurlons' way for good, and Acar pays for it once. The Journal follows
  the quest.
- **New**: Oredon takes the jann home (200,000 experience points, as SSI had it) once the torn tapestry hangs again and the Sultan's business is
  settled. Their camp vanishes as the party comes back to it.
- **Fixed**: an artist's note ("Mosaic pbpsur") lay on the ground in the psurlons' place; two slips in Acar's and Oredon's words.
- **Dev**: `housegazit.py`, `tests/test_housegazit.py`. [Played](playtest/logs/2026-12-30-house-gazit-second-half.md).

**XP gains easier to read** (both games, branch `claude/clearer-xp-lines`; Daaki's ask, "Can XP gains be shown a bit clearer")

- **Changed**: an XP gain was one long line with every member, bonus and kill in it. Now the first line names the kill and what it is worth (`XP for Arena
  Guard (worth 120):`), and each member has a line below it (`Zulak +16 (+1 bonus)`). Two kills of one name are `x2`. A quest's is `XP gained:`.
  The Loader's dice log says after the bonus which class and scores earned it; the combat log in the game leaves that out. The XP is the same.
- **New**: where only one of a multiclass character's classes earned the bonus, the line names it: `Mirch +105 (+5 bonus, Fighter)` (at Detail).

**A guava that didn't look like poison** (Shattered Lands, branch `claude/guava-poison-icon`; Daaki's report)

- **Fixed: the game**: Pehtucl's deal took 4 off the number of the spell that the first guava in his pack shows, so its box had Dust Cloud's
  icon, or Chill Touch's when the pack of the one talking was full. Eaten, it was poison all along. His four guavas are new ones now.
- **Fixed**: a fruit or scroll in a saved game whose box shows another spell than its own is put right as the game is played.
  [Played](playtest/logs/2026-12-30-guava-icon.md).

**Every talk face and inventory painting in richer colors, on Dark Sun Recompiled** (both games, branch `claude/richer-paintings-all`; Daaki's
choice, "and paint more")

- **New**: after the nine pictures below, the other 177 talk faces of Shattered Lands, the 178 of Wake of the Ravager and the other 300 inventory
  paintings are painted in Recompiled's wide view in many more colors than the game's 256, in the same style. The drawings are the same dot for
  dot, and DOSBox looks as before.
- **Dev**: `paints.zip` has a file for each of three groups (`faces`, `wake-faces`, `figures`); `python -m dsloader.paints` has `export` and
  `import`. A dot whose number shimmers or changes from area to area stays the game's. [Played](playtest/logs/2026-12-30-all-paintings.md).

**Plain words everywhere** (both games, branches `claude/plain-kit-text` and `claude/plain-words`; Daaki's ask, "Nothing should be written in the way this was")

- **Changed**: the text of the kits, classes and races on the creation screen, the item box, the messages, the logs, the mod's own talk, the Loader and the
  manual now use short, plain sentences: about 1,200 passages. No rule changed. The original games' lines are as they were.
- **Docs**: a journey with Tyr's caravan takes 10 days; two pages said 2.

**Nine pictures in richer colors, on Dark Sun Recompiled** (both games, branch `claude/richer-paintings`; Daaki's choice, "those nine first")

- **New**: in Recompiled's wide view four of Shattered Lands' talk faces (the old man in a turban, the red-haired woman, the green reptile, the skull) and
  the inventory paintings of the human Cleric, Druid, Fighter and Preserver and of the thri-kreen have 390 to 2,260 colors each. The drawing is the
  same dot for dot, and DOSBox looks as before.
- **Dev**: `paints.py` lays the color changes in `paints.zip` on the player's own pictures and writes `PAINTS.DAT` or `PAINTS2.DAT`. A picture
  that isn't the one painted keeps its colors. `tests/test_paints.py`. [Played](playtest/logs/2026-12-30-richer-paintings.md).

**The map stays where you put it, on Dark Sun Recompiled** (both games, branch `claude/map-never-moves`; Daaki's choice, "Never move by itself")

- **Docs**: Recompiled's wide view no longer moves to the party or to whoever acts out of sight ([Recompiled's
  #486](https://github.com/daaki85/darksun-recompiled/pull/486)). The manual says so, and that **H** brings the map back.

## Pull request #1907 ([merged 2026-12-29](https://github.com/daaki85/darksun-obsidian-edition/pull/1907))

Obsidian Edition 3.0.4 ([release notes](release-notes/v3.0.4.md)).

**Three inventory paintings in their class outfits** (both games, branch `claude/lost-class-paintings`; Codex's paintings, `lost-class-outfits/codex/` on `pr-assets`)

- **Fixed**: the elf woman Fighter/Thief and the halfling man and woman Fighter/Psionicist were painted in the game's default clothes. Now they
  wear brown leather with bone shoulder guards, the elf with a gray hood and the halflings with a blue sash (`5/body3-8`, `10/body3-6`, `11/body3-6`).
  Seen in both games' creation screens.
- **Docs**: the elves' and halflings' pictures in OUTFITS.md drawn anew.

**A dark violet hood for a preserver who is a thief** (both games, branch `claude/dark-violet-hoods`; Daaki's choice, seen on Ar'Anda)

- **Changed**: the hood of an elf or half-elf who is both preserver and thief is dark violet on the map and in the small figures *(it was the preserver's
  bright purple, nearly black in Wake's 256 colors)*. Dark Sun Recompiled shows its folds in five violets the games never had, DOSBox in the nearest two of the
  game's colors. The cloth below it stays purple, and so do a Cleric's cloak and Cilla's (`classoutfits._dark_hood`).
- **Dev**: a figure can have colors neither game has (`owncolors.OURS`); Shattered Lands gets a file for them, `OWNHOME.DAT`.

**Folds in the elves' sash** (both games, branch `claude/elf-sash-folds`; Daaki's ask)

- **Changed**: the teal sash of an elf who is preserver, psionicist and thief, such as Ar'Anda, has folds in five shades on the map and in the small
  figures, like the half-elves' *(it was one light line on one dark one)*. So has the sash of an elf psionicist who is cleric, preserver, cleric and
  preserver, cleric and ranger, cleric and thief, or preserver and ranger (`classoutfits._folded_sash`).

**Wider light on Dark Sun Recompiled** (both games, branch `claude/book-light-reach`; Daaki's choice, "the look and the rules")

- **Changed**: in Recompiled's wide view lights reach as far as the *Player's Handbook* says (p. 118): a torch 3 squares, a lantern 6, a campfire 7,
  a bonfire 10 and continual light 12. At night a target standing in that light is hit without the penalty, whoever attacks. DOSBox stays as it was.
- **Dev**: the Loader's part only (`worldlights.BOOK`, `nighttint.BOOK_AT`); no helper changes. [Played](playtest/logs/2026-12-29-book-light-reach.md).

**Species enemies for rangers** (both games, branch `claude/ranger-species-enemy`; Daaki's rule, from the *Player's Handbook* and *The Complete Ranger's Handbook*)

- **New**: a ranger picks one of nine kinds of foe on a window like the weapon specs', at creation, at ranger level 2 after a change of class, or on
  the map with an older save, and has +4 to hit it. A Seeker picks from four evil kinds. The choice is kept in the character's sheet, so it goes
  along to Wake of the Ravager ([how](obsidian-edition/DEVELOPMENT-CHARACTERS.md#species-enemies)). Its switch is on the Options tab.
- **Dev**: both helpers change, so Recompiled needs new entry lists.

**Four high spells for Wake's clerics** (Wake of the Ravager, branch `claude/high-priest-spells`; Daaki's picks, from the *Tome of Magic* and *Dragon Kings*)

- **New**: the earth, fire and water clerics had no 9th-level spell, and none but the air's had a 10th. Mountainous Barrier (earth 9th), Shooting Stars
  (fire 9th), Storm of Vengeance (water 9th) and Elemental Swarm (every element, 10th) fill them (`ravpriest.py`, [MAGIC](obsidian-edition/MAGIC.md#levels-8-to-10-in-wake)).
- **New**: Codex's drawings for their icons, the rain of stars, the storm's four stages and the rising rock (`priestart.py`).
- **Fixed: the game**: Volcanic Circle's fire crowded toward the middle of its area; it is spread evenly now. The difference is small, and what it burns is the same.
- **Dev**: DSCLOG and DSCLOG2 change, so Recompiled needs new entry lists.

**House Gazit's quest in Tyr** (Wake of the Ravager, branch `claude/house-gazit-psurlons`; Daaki's choice: its first half)

- **New**: SSI wrote the quest and switched it off. Once Acar knows the party, Bohumir waits on the road when it comes back to Tyr and asks for help against
  the psurlons in his house. [How it works](obsidian-edition/GAME-BUGS.md), [played](playtest/logs/2026-12-29-house-gazit.md).

**New shines for magic items, on Dark Sun Recompiled** (both games, branch `claude/magic-item-shines`)

- **New**: in Recompiled's wide view a glint runs along magic weapons, armor, shields, staves and wands, in the inventory and on the figures. In
  items with a name of their own the color moves in its own way: fire flickers, blue ripples, violet swells and fades, green wakes in sparks.
  Rings, amulets, gems and potions shine as before, every item keeps its color, and DOSBox looks as before.
- **Dev**: `shines.py` sorts the items (`STORY`, `SEQUEL_STORY`, `NAMED`, `SMALL`) and writes `SHINES.DAT` or `SHINES2.DAT` beside the copies; the
  figures' marked dots go through the encoders as `owncolors.Own` does. No helper changes. `tests/test_shines.py`.

**A shine for the magic items that had none** (both games, DOSBox too, branch `claude/shine-for-still-items`)

- **New**: magic scrolls, magic fruits, psionic rings, a potion, the Helm +1 and six of the areas' own items shine too. Plain letters stay still.
- **Dev**: `stillshine.py`, run at the end of each game's icon step and by `areaitems.shining`. `tests/test_stillshine.py`.

**Night light in full color on Dark Sun Recompiled** (both games, branch `claude/exact-night-light`)

- **New**: Recompiled's wide map works out night, dusk, indoor, torch and lantern light in full color, no longer in the nearest of the game's 256
  colors, and a flame's light fades out softly. **Full color light** on the Options tab switches it off. DOSBox looks as before.
- **Dev**: the Loader tells the program the hour's light (`nighttint.exact_record`, 12 bytes at FFFD8h, written only where the program's `LIT1`
  stands). No helper changes. `tests/test_nighttint.py`.

**Far fires on the wide map** (both games, Dark Sun Recompiled, branch `claude/far-fires-lit`)

- **Fixed**: a brazier or torch near the edge of the wide map burned at night without lighting anything, until the party had once been near it. The
  Loader left out a light whose picture the game had not loaded yet (`nighttint.py`, `worldlights.py`).

**Soft shadows, dust and hidden figures, on Dark Sun Recompiled** (branch `claude/soft-shade-and-dust`)

- **New** (both games; the drawing is in Recompiled, nothing of the mod's code changed): a shadow is a darker shade of the ground it falls on, with a soft edge, a puff of
  dust is a cloud, and a hidden figure is half seen in all its colors. Walls in Wake of the Ravager now shade the dirt as they do the stone. It goes
  with **Full color light**.

**Shattered Lands' colors for the party in Wake of the Ravager, on Dark Sun Recompiled** (branch `claude/own-map-colors`)

- **New**: the party's figures, their gear and the druid's wyvern, mastyrial and jaguar have the colors they were drawn in for Shattered Lands, no
  longer the nearest of the sequel's 256, on Recompiled's wide map. DOSBox looks as before, and Shattered Lands always had them.
- **Dev**: `owncolors.py` writes them to `OWNCOLOR.DAT` beside `OBJEX2.GFF`, and adds to it as the party's gear changes. No helper changes.
  `tests/test_owncolors.py`.

**Shattered Lands' colors for Wake of the Ravager's windows, on Dark Sun Recompiled** (branch `claude/own-window-colors`)

- **New**: the inventory, talk, shop and character creation screens, the game menu, portraits, buttons and item pictures have the colors they were
  drawn in for Shattered Lands, no longer the nearest of the sequel's 256, in Recompiled's wide view. DOSBox looks as before.
- **Dev**: `owncolors.SCREENS`: `OWNSCRN.DAT`, written with `RESOURC2.GFF`. `ravui._drawn_again` pairs the sequel's own stone and parchment with
  Shattered Lands'. No helper changes. `tests/test_owncolors.py`, `tests/test_ravui.py`.

**Richer map colors, on Dark Sun Recompiled** (both games, branch `claude/richer-map-colors`)

- **New**: every map of both games has more shades of color on Recompiled's wide view, dot for dot as it was drawn. Lava glows and is hottest in
  the middle, water gets deeper away from its shore, fires light what is round them, cliffs are lit at the rim and darker at the foot, sand and dirt
  shift slowly in color, and each brick and paving stone differs a little. **Richer map colors** on the Options tab switches it off. DOSBox looks as before.
- **Dev**: `launch.RICH_SETTING`, passed as `DS_WIDE_RICH=0`. No helper changes, and the games' files stay as they are.

**A lighter map in Wake of the Ravager, on Dark Sun Recompiled** (branch `claude/wake-lighter-look`)

- **New**: the sequel's ground, walls and objects are lighter and a little warmer on Recompiled's wide map, closer to Shattered Lands. People and
  creatures keep their colors. **Lighter map in Wake of the Ravager** on the Options tab switches it off. DOSBox looks as before.
- **Dev**: `launch.LIFT_SETTING`, passed as `DS_WIDE_LIFT=0`. No helper changes.

**The area editor: more doors, names, true warnings** (both games, branch `claude/editor-doors-names`)

- **New**: a map can have several drawn doors, and a door can lead to an added map (the player's own, the Isles, Draj), whose map then counts as
  required. **Doorway** lists them. `door` in a layout is one door or a list; each past the first has an `id`, by which saves find its row.
- **New**: **Edit → Map name** in both games. The Journal and the quests called an unnamed Shattered Lands map "Area 62h" and "New map".
- **Fixed**: **Check all maps** no longer says a flag is never set or tested when another map does it (29 such lines of 98 on the maps that
  ship), and **Check area** asks the other maps too. A map that only another's door leads to counts as having a way in.
- **Fixed**: a door that brought the party onto another map's door, which sent it straight on, was built without a word. The editor refuses it now
  (`areas.apart`), and a start leaves out the map built later (Codex's review of #1900).
- **Fixed**: a door or a trigger from an added map into one of Wake of the Ravager's maps of rooms (the Mines) left the view on the map's first
  room, the party out of sight. The view now goes to the party (`ravview.py`, as after a load).
- **Docs**: the editor's guide: doors, names, 55 figures, and Wake of the Ravager's 31 free numbers (496 flags or 30 counters).
- **Dev**: `tests/test_areadoors.py`; the pictures' script is in `playtest/logs/files/`. [Played in both games](playtest/logs/2026-12-29-editor-doors.md).

**More upper memory for Wake's helper** (Wake of the Ravager, branch `claude/wake-upper-memory`)

- **New**: the log says when upper memory had no room for the see-through figures, as Shattered Lands' does.
- **Dev**: what DSCLOG2 keeps is counted against the room with UMBPLUS.COM (9,718 paragraphs, not 8,182), as DSCLOG's. As it loads it still has
  to fit the smaller. `DSCLOG2.EXE` is the same, byte for byte.

**The features joined with the fixes** (both games)

- **Fixed**: a member who falls charmed to the foes' side pays nothing. The species enemy's patch and the shared experience changed the same bytes, so
  `KILL_SHARE` does it now.
- **Fixed**: `CAST_FIRST` asks a conjured weapon's hands and starts the four cleric spells; Shooting Stars would have been refused.
- **Dev**: `WP_HARVEST`, `PSP_SCORES` and `MULTI_FIND` moved from DSCLOG's segment to its tail, 336 bytes, to make room for the species enemy.

**The evening playtest's small finds, made by Codex** (branches `codex/...`)

- **Fixed** (both games): quick saves and autosaves keep the difficulty, volumes and menu switches on load.
- **Fixed** (Wake of the Ravager): the victory in El’s temple can no longer pay twice.
- **Fixed** (both games): the shop’s S key leaves quest items such as the Stone Pick in the pack.
- **Docs**: explain bleeding in the first fight and how to eat fruit from the item page.
- **Fixed**: corrected quest dialogue, combat messages, loot and the indoor checks in Tyr.
- **Fixed**: Enter now gives the shooting hint when a held archer can reach the target.
- **Fixed**: Wake’s Alt key now marks Reyhan and other people drawn as scenery who have something to say.
- **Fixed**: the obelisk in the Fields of Draj shows its gem only after the party puts it in.
- **Fixed**: Wake’s log identifies three keys and the lemon, and says who uses Devouring Brain on whom.

**The manual for 3.0.4** (both games)

- **Docs**: the list of changes has 3.0.4's features. Recompiled's page has a section on colours and light, and Wake's page one on House Gazit. Three new
  pictures and five retaken in the wide view.

**Aid's end and the experience for a kill, as the book has them** (branch `claude/aid-and-kill-shares`)

- **Fixed** (both games): when Aid ends, the hit points it left above the usual most go. They stayed until a rest. The log says so.
- **Fixed** (both games): every living member gets a part of a kill's experience, also when Out Cold, confused or charmed, and a
  dead member's part goes to the others. Those parts were lost. What a scene of the story pays is shared as before.
- **Dev**: `tests/test_aid_and_kills.py` runs both in the games' own code.

**The small faults left over from the evening playtest** (branch `claude/small-leftovers`)

- **Fixed** (Wake of the Ravager): each key has its own name in the pack and the log (Mine Key, Crypt Key, Chef's Key
  and the rest). They were all "Key". The names take the place of fourteen the game's own list never uses. A key
  picked up in an older game keeps "Key" in the pack, but not in the log. The log also names each fruit.
- **Fixed** (Wake of the Ravager): the story's words at the dark hole under Tyr, and as Arslan reads the note, no longer
  stand under the last speaker's face. In the overheard scene the bald man is a Draxan templar, not Kalaobuta.
- **Fixed** (Shattered Lands): the haunted cell's door says that it is open when it is, and Old One-Eye asks the party to
  keep in sight once, not at every turn.
- **Fixed** (both games): the log tells of a thing sold with SELL, a fight that was lost, and a chest's spell as a
  trap's. It calls Prismatic Sphere by its name, and gives no "?" for a script's effect. "The monster dissipates."
  has its capital and full stop.
- **Fixed** (both games): a member's first page of psionic powers after a start shows the powers of their own
  discipline. It showed the leader's, with a wrong picture among them.
- **Fixed** (both games): a creature's long description no longer stands over the talk, or after a thing used, when the
  Look box is closed by its own TALK or USE.
- **Fixed** (both games): the end of a weapon's long name no longer stands at the inventory's left edge ("er", of
  "Promere hammer").
- **Fixed** (both games): Enter on a foe that can be reached only the long way round, and not this turn, asks once before
  the member sets out. A held member with the attack pointer is told when a shot isn't clear. Both hints come with the chance to hit
  switched off too. The log says when Color Spray, Fear and the like
  reach nobody.
- **Fixed** (Wake of the Ravager): in the Veiled Alliance a click on the steps of the stairs asks about climbing them. Only the floor at
  their foot did. After a No the party steps back from them. In a game that has been in the Alliance already, the steps stay as they were.
- **Fixed** (Wake of the Ravager): Gargal, the guard at the Sorrows' gate, answers a look and a word from every side. The rubble round him
  hid him from all but the east. In a game that has been there already, it still does.
- **Fixed** (Wake of the Ravager): on the creation screen the new THAC0 no longer stands on the old one after a click on
  STR or DEX.

**Effect names** (Shattered Lands)

- **Fixed**: Friends and the other new effects use the same capitals as Mirror Images. Spell names on USE stay in capitals.

**Lasting areas** (both games)

- **Fixed**: A cloud or wall that brings a foe down lets the quest hear of it before the body leaves the map.

**Clicks on small things** (both games)

- **Fixed**: with Walk or Look, a click anywhere inside the ring or the picture of a body, some bones, a bag or an item on the floor is a click on
  it, not only one on its drawn dots. The games' own search still comes first, and clicks outside the ring do what they did. The
  original's fault. (`dsloader/clicknear.py`; `HIT_NEAR` in both helpers: Shattered Lands' segment 16 bytes, Wake of the Ravager's upper memory 192.)

**Saving on a full disk** (both games)

- **Fixed**: with no room on the disk the game shows NO ROOM ON DISK and saves nothing. It cut its working file short before, and the next save
  ended the game (`save_needs_room`; both DSUN.EXE change, so Recompiled needs a new lift).
- **Dev**: `playtest/ravdice.py` says its own saves' folder again.

**A cut-off save put in a slot** (issue 1903)

- **Fixed** (the Loader, Wake of the Ravager): **Put a save in a slot** took a save whose party was cut short, said it had worked, and put it in
  place of the slot's own. It checks the party whole now, as it did for Shattered Lands (`namedsaves._wotr_save`, `savefile.party_chunks`).

**The games' own faults that ElWardoLoco found** (branch `claude/wards-newer-wake-faults`)

- **Fixed** (both games): a purchase the shop has to refuse, because the game can hold no more things, no longer takes the money.
- **Fixed** (Wake of the Ravager): the six great mounds in the Clouds are drawn, and burst open when a giant comes out. Their picture was larger
  than the game can draw (`ravobjects.cloud_mounds`: 12 of its 21 frames, as long as before).
- **Fixed** (Wake): Prayer counts for or against you by the side of whoever cast it; Strength of One looks at every member of the party; the end
  of Rybochka's hold takes nobody else's spell away; a script's saving throw with a large penalty no longer always succeeds; whether a
  fight goes on asks each member's own record. Program changes in both DSUN.EXE, no helper: Recompiled needs a new lift.
- **Dev**: `tests/test_ravwardfaults.py` runs the games' own code, mended and not.

**Two powers that harmed whoever made the save** (Wake of the Ravager, branch `claude/sunray-by-the-book`, ElWardoLoco's questions)

- **Changed**: Sunray no longer blinds a living creature that makes its save. It was blind for half the time (`sunray_saved`; Player's
  Handbook p. 235).
- **Changed**: the Magma Golem's fire burns on for its 3d6 more on those who fail the save, not on those who make it (`magma_golem_fire`;
  Terrors Beyond Tyr). Both are in Wake's DSUN.EXE, no helper: Recompiled needs a new lift.

**Legcrusher in the arena's gate** (Shattered Lands, branch `claude/legcrusher-in-gate`)

- **Fixed**: Legcrusher walks home once Kurzak has met the party himself. He stood where he was, and in the gate he shut the party in until
  the alarm (the original's fault). `kurzak.with_way_home`; scripts only, no helper or program change.

**A thing used on what somebody stands in front of** (branch `claude/covered-bowl`)

- **Fixed** (both games): with a thing in hand, a click on a small item it works on goes to the item, not to the member in front of it.
  Balkazar's mixing bowl gave the terror blossom extract to a tall leader every time.
- **Dev**: `covered.py`, an empty label over the item (`NAME_HIT`). No helper changes. `tests/test_covered.py`.

**A key used on a door the party stands at** (both games, branch `claude/oberhans-key`)

- **Fixed**: with a key in hand, a click on a door goes to the door where you see it, not to a member whose picture's empty corner lies over it.
  Oberhan's key opened his east door from one small spot only. The same for anything large the held thing is used on. The original's fault.
  (`clicknear.py`; `HIT_HELD` in both helpers' `HIT_PLAIN`: 48 bytes each, sources only until they are assembled together.)

**Shattered Lands' talk and scripts** (branches `claude/noted-creatures`, `claude/talk-typos`, `claude/magera-thanks`, `claude/full-pack-puts-back`,
`claude/disguises-struck`, the playtest of 28 December)

- **Fixed**: Goburnix walks into Dagolar's wall of flames from anywhere in the room. From more than 7 squares off he stood still for good; a save
  where he already waits is mended too.
- **Fixed**: three more scripts (GPL 9, 49, 90) take the creature they mean off the map, before its puff, and not whoever was noted last. The Blind
  One's speech to the slaves is always told.
- **Fixed**: with Balkazar dead, a goodbye to the thankful magera leaders no longer sets the whole warren on the party (the original's fault too).
- **Fixed**: a fruit or bundle that a full pack refused is put back whole. The Fear Maze's bones gave their second fruit again and again.
- **Fixed**: the Fear Maze's ruler, the false patriarch and the false Dirssa show their true forms and fight when they are struck before the talk. They died
  as their disguises, and the prisoner in his cell now slips away.
- **Fixed**: 68 more slips of wording in the talk.

**Conjured weapons** (both games, branch `claude/curse-and-conjured-weapons`)

- **Fixed** (the games' own bug): Shillelagh, Flame Blade, Spiritual Hammer (Shattered Lands), Bramblestaff and Magma Blade (Wake of the Ravager) with no
  hand free say "Failed, weapon in hand" before the slot is spent, and the combat log no longer says how long the weapon lasts (both helpers).

**The Grey Isles' small finds** (branches `claude/isles-small-texts`, `claude/isles-last-finds`)

- **Fixed**: the house agent no longer offers work that is done, and the matriarch, the tribe and the heir say what is so. The tribe speaks of its killed shaman.
- **Fixed**: the patriarch's signet ring lies in the hall only once he is dead; the message of a full pack names its owner; a reply that leaves the
  map isn't offered in a fight; the ember vent is a Burning Crack; the robe's text fits the bones drawn.

**Wake of the Ravager's story** (branches `claude/beyond-tyr-mends`, `claude/elder-brain-pays`, `claude/wake-starts-balanced`)

- **Fixed: two great awards**: the Elder Brain's 100,000 experience took 42,144 from every member, and the giants' village paid 3,392 of its 200,000. An
  award is a signed word, so both are now paid in parts.
- **Fixed**: a new game stays at Balanced after its first load. GOG's roster holds Easy, and every load takes the difficulty from there.
- **Fixed**: a rest at the Verini temple's fire ring moves the clock its crafts go by. Xarax takes an order after one the party couldn't pay, Dmitri's
  questions about the jungle have their replies, and a cured Cleave stands by the bed.
- **Fixed**: Utella takes her pay, where she gave it, and the tapestry can't be had twice. Melody calls out in Luckout after the Underdark.
- **Fixed**: Suffocating ends with the fight. Promere's leggings have their own name, and about thirty slips of wording are right.
- **Dev**: `suffocating_ends` changes the sequel's DSUN.EXE, so Recompiled needs a new lift.

**The evening's playtest of Draj** (Shattered Lands, branch `claude/draj-evening-mends`)

- **Fixed**: nobody of the last patrol, or of Ydris's men, starts inside the house south of the grate. The two who did now come from the well.
- **Fixed**: a guard, priest or jaguar warrior of Draj who catches a thief's hand says so under a face, not under the blank stone. (Those with
  no talk of their own had none.)

- **Fixed**: Ular Lael says "Your pack is full", since only the speaker's pack is looked at.
- **Fixed: the talk log** names the Moon Priest who shouts at the Green Test and the Hired Knife in Citlali's store ("Portrait 223" and "The visionary").
- **Fixed**: once one of the Veiled Alliance is dead, the sick wizards know it: one says so when spoken to, and the other no longer
  calls Cocoton, who may be the dead one, when a thief is caught ("Help! They're robbing the sick!").
- **Fixed**: the old pens' guard notices when the cell is empty, instead of "Still here? The templar's in the guard room."

**The dead companion** (both games, branch `claude/dead-companion-clicks`)

- **Fixed**: a click meant for somebody behind a dead companion, whom the game doesn't draw, reaches them (the originals' fault too).
- **Fixed**: a dead companion no longer stands upright where the party comes into the next area (the originals' fault too).
- **Dev**: `fallen_no_click` changes both games' DSUN.EXE, so Recompiled needs a new lift. The rest is the Loader's (`deathrules.Unseen`). No helper changes.

**Arslan's walk to the Veiled Alliance** (Wake of the Ravager, branch `claude/arslan-waits`)

- **Fixed**: Arslan ran to the bath house and home again without telling the party of the hidden stairs, so the main story stood still. The
  start of his five-minute wait shares a number with other scripts' clocks, and an old one was over at his first look; and more than 15 squares
  behind him, the party lost him at once. Now each part of the walk starts the wait anew, and he waits its five minutes wherever the party is.
- **Dev**: `ravscripts`' `arslan_waits_*` (GPL 131, 132, 147). No helper changes and no change to DSUN.EXE. `tests/test_ravager.py`.

**Spells of the evening's playtest** (branch `claude/wake-spell-faults`)

- **Fixed: Wake of the Ravager**: Sunburst and Volcanic Circle struck one creature; both reach everyone within two squares of the spot, as Fireball.
  One Tempest was four, each aimed and 20d10 (made from Meteor Swarm's four meteors); it is one storm, as its text says.
  Sand Spray could not be cast, OUT OF RANGE at every spot (the game's own bug); it is a cone from the caster, as Burning Hands.
  Improved Slow spent its slot and slowed nobody (the game's own bug); it slows all creatures in its area, your own too, as its text says.
  Psionic Dampener did nothing (the game's own bug); it lasts one round a caster level.
- **Fixed: the combat log**: Minor Malison's effect has a name, Tenser's Transformation is told by its own rules, Dispel Magic no longer "gives
  Can't Cast", a damage line holds its own dice alone, and the party's summoned creatures aren't coloured as foes.
- **Fixed: Wake of the Ravager's spells, once more** (the game's own bugs). Crumble did nothing: 1d6 to an undead for every 3 caster levels (3d6 at most), no save
  (*Earth, Air, Fire, and Water* p. 88). Channel Stench could be cast only at the caster's own feet: at the foes too, as far as Sand Spray. Symbol of
  Pain and Symbol of Persuasion the same: a step away, as Symbol of Hopelessness. Two names: Mind Blank ("MIND BLANK WIZARD") and Protection from
  Evil, 10 feet ("PROTECTION FROM EVIL 10").
- **Fixed: Wake's spells for friends or foes** (the game's own bug): Curse, Slow and Minor Malison took the party's own summoned creature with the foes
  beside it, and Haste, Bless and Aid passed it by. It counts as one of the party now (a program patch).
- **Fixed: Wake's Channel Stench** (the game's own bug): its cloud caught the priest who breathed it, who then could cast nothing. It leaves the
  priest out now; friends who stand in it are still caught, as in the book (*Earth, Air, Fire, and Water* p. 78; a program patch).
- **Fixed: Wake's combat log**: a creature sent away by Abjure or Dismissal took its damage "from spell -980", and the d20 had no line.
- **Fixed: texts**: Meteor Swarm (four meteors, each aimed), Power Word, Blind (one creature), Sand Spray ("or be are blinded"), and the guide's
  line on the Dome of Invulnerability (its caster alone).
- **Dev**: `save_penalty_name` changes the sequel's DSUN.EXE data, so its name shows once Recompiled is built anew; the rest shows at once.

**A new gladiator's second weapon** (Wake of the Ravager, branch `claude/gladiator-second-sword`)

- **Fixed**: a new gladiator started with a long sword +1 in each hand. Once one was taken off, the game refused it: "CANNOT USE TWO HEAVY
  WEAPON:". The second weapon is now a metal short sword +1 (a dagger +1 with the mod's new items off), which can go back.
- **Dev**: `ravfirstweapon.lighter_second`, run after the kit's and classes' gear, for any new character with two weapons over 30 in weight.
  No helper changes. `tests/test_ravfirstweapon.py`.

**Lasting spells by the books** (branch `claude/spell-lengths`)

- **Fixed: Wake of the Ravager**: Reverse Winds stays 10 turns (100 rounds) a caster level (*Dragon Kings* p. 128). It was 36 turns at any level, and
  its description said a round a level.
- **Fixed: Shattered Lands**: Blade Barrier stays 3 rounds a caster level and Wall of Thorns a turn a level (*Player's Handbook* pp. 288, 291), as
  Wake's do. Both had a round a level.
- **Dev**: a lasting area's time is in its row of the areas' table, not in the spell's record. DSCLOG and DSCLOG2 change, so Recompiled needs new entry lists.

## Pull request #1884 ([merged 2026-12-29](https://github.com/daaki85/darksun-obsidian-edition/pull/1884))

Obsidian Edition 3.0.3 ([release notes](release-notes/v3.0.3.md)).

**Balkazar's vrocks** (Shattered Lands, branch `claude/vrock-dismissal`)

- **Fixed**: joined by the party, Balkazar sends his four vrocks away in the temple, and a member who stepped aside just then was taken off the map
  for good, with their gear. The script kept the vrock's number while a puff of smoke played, and a step on a trigger square wrote the walker's over
  it. The original does it too, and 3.0.2 opened the way there by mending the stop just before it.
- **Dev**: `scriptfixes.REPAIRS`, GPL 162 at 62h: the vrock goes as it is found. No program or helper changes. `tests/test_scriptfixes.py`.

## Pull request #1880 ([merged 2026-12-28](https://github.com/daaki85/darksun-obsidian-edition/pull/1880))

Obsidian Edition 3.0.2 ([release notes](release-notes/v3.0.2.md)).

**Weapons whose bonus was cast as a spell** (Wake of the Ravager, branch `claude/weapon-area-deaths`)

- **Fixed**: Sandstrider (movement +1) set off a Whirlwind on every hit, and the Agafari Sage (INT +3) a Fogbolt. The game reads a weapon's bonus
  as the number of a spell when it hits, and the mod's own spells have those numbers.
- **Fixed**: Runner could fall to the Whirlwind of the dagger in the same hand, and nobody in the snake tunnels noticed. Halla and Leaftop now see
  that Runner is dead, in a save that is stuck already too, and the halflings go free.
- **Dev**: `weapon_bonus_cast` (5D24Eh) and `ravscripts._runner_is_dead`. The sequel's DSUN.EXE changes, so Recompiled needs a new lift; no
  helper changes. `tests/test_weapon_bonus_cast.py`, `test_ravager.py`.

**The playtest of 28 December** (both games; the logs in `playtest/logs`)

- **Fixed: Wake of the Ravager**: two portraits side by side no longer run their status together; "Cannot Move" is "Stuck", Shattered Lands' word.
  Raise Dead's failure spells "permanently" right (`cannot_move_name`, `raise_fails_spelling`). USE shows the spells left of a plain thief past 20th level.
- **Fixed: the Loader** (both games): a member brought back from 0 hit points, or cured of 1 by a rest, is no longer logged as regenerating for a high CON,
  and a rest's Heal keeps its name in Wake. A saving throw of one the same blow has just killed names them, not "?".
- **Fixed: Mislead**: its double takes no effect (a mind flayer's Control Body turned it), and the spell cast again leaves it in place (`berserk_add`'s site at the
  check's start, `mislead_again`).
- **Fixed: a stopped game** (both games, since figures move while they stand): a party that joined Balkazar in the Wyrm School and went to the temple
  with him stood there for good, and only closing the game helped. A figure a script has just put on the map has no animation in memory for a
  moment, and the step routine went round on what lay at address 0 (`stepper.asm`, `follow`: a jump is followed once).
- **Fixed: Wake of the Ravager's words**: the last rune in the King's House portal names its element ("the final element of  to the portal's",
  `portal_rune`: the experience script ran first and cleared the word), five awards say "50000 experience points!" where they said "50000!",
  and fourteen slips are right, among them five lines that ran into the leader's name ("Asharamarvels at the work", `TEXT_FIXES`).
  In Shattered Lands the spider queen's "all that I asked!Come" has its space.
- **Dev**: DSCLOG2 and both games' DSUN.EXE change, so Recompiled needs a new lift and DSCLOG2's entry lists.

**T on a pot whose things follow it** (Shattered Lands, branch `claude/pot-contents`, the playtest of 2026-12-28)

- **Fixed**: T in the window of the Black Maze's ceramic pot (Dagolar's castle) took nothing and said nothing. The pot has no list of
  contents: the Serpent Boots follow it in its own list, which `loot.py` didn't look at. The pot stays as it was.
- **Dev**: no helper changed. `tests/test_loot.py`.

**Gifts that fell unsaid** (Shattered Lands, branch `claude/gift-full-pack-words`, the playtest of 2026-12-28)

- **Fixed: the game**: with every pack full, four gifts still fell to the ground without a word: the Outcast's silk armor in the Undermountain
  (GPL 201) and those of GPL 62, 66 and 107. Their scripts only wait for a click or clear the box before the item falls, and `gifts.py` took
  that for the giver's own words. The usual line comes now ("Your packs are full, so it stays on the ground.").
- **Fixed: the game**: the Undermountain's fungus grove. The first blow at a spider there hung the fungus's next ambush on whoever struck it, a
  member of the party (GPL 200, 4D2h). After a save and a new start it ran without end, "BAD GPL EXIT" at every step, until
  another script ran. It's the fungus's now, and strikes once as the party comes near. A save made before keeps its trigger until another script runs.
- **Fixed: the game**: the council's "you must chose a new leader" at Teaquetzl says "choose" (GPL 188).
- **Dev**: no helper changed. `tests/test_gifts.py`, `tests/test_scriptfixes.py`.

**Room in both helpers** (both games, branch `claude/helper-room-3-0-2`, the memory pass of 2026-12-28)

- **Dev**: DSCLOG's segment gets 640 bytes back and DSCLOG2's 624, with nothing changed in play. `SEG_MOVE` and the formation's marks
  (DSCLOG), `DUST_BUILD`, `DUST_UNION` and `PAGE_SETUP` (DSCLOG2) run from the tails, where the other helper has most of them already.
  Each was run old against new on random game memory. DSCLOG2's upper memory is now its nearest limit. Recompiled needs new entry lists.

**The code audit of 28 December** (branch `claude/audit-mends-3-0-2`; [the audit](reports/audit-2026-12-28.md), [the memory pass](reports/memory-pass-2026-12-28.md))

- **Dev**: no fault that shows in play. Imports never used are out of 17 modules, and `restrict.py`'s notes give the armour rule as it is.

**Night Vision for thieves and rangers** (both games, branch `claude/night-vision`; Daaki's rule, from *The Complete Ninja's Handbook*)

- **New**: a Shinobi, an Assassin, a Shadowblade or a Stalker has no penalty for fighting at night, and shoots at unlit targets by starlight. Every other thief or ranger without infravision rolls d20 against Wisdom less 2 when a fight starts in the dark; made, the same goes until it ends (`nightvision.py`).
- **Dev**: both helpers change (`SEES_BY_NIGHT`: 16 bytes of each segment), so Recompiled needs new entry lists.

**Priest spells in armour** (both games, branch `claude/priest-spells-in-armour`, Daaki's find)

- **Fixed: class restrictions**: armour keeps a character who is a preserver and something else from preserver spells alone. It stopped a cleric's and
  a ranger's priest spells too, where the Player's Handbook (revised, p. 62) limits only the wizard's.
- **Fixed: class restrictions**: a human who changed class to or from preserver casts no preserver spells in armour, whatever the other class.
  Only one with a warrior class was stopped, so a preserver turned cleric cast them in armour. The same page: such a character keeps to the
  rules of the class whose abilities are used. `CLASS_AND_WARRIOR` and `PRESERVER_WARRIOR` are gone from the helpers.
- **Dev**: `PROBE_NO_CAST` and `CAST_ARMOUR` answer which spells armour stops, and the places that ask weigh it with the spell's list
  (`gamepatch.ARMOUR_CASTS`, `ravager.ARMOUR_CASTS`): both games' DSUN.EXE and both helpers change. `tests/test_armour_casts.py`.

**SPELLS LEFT never a cast behind** (both games, branch `claude/spells-left-count`)

- **Fixed: DSCLOG and DSCLOG2**: the USE screen's SPELLS LEFT line takes the casts left from the game's own count as it draws. The screen
  paints the line once, 10 ms after a cast, and the Loader's number could still come too late. The Loader's watch for a spent slot is gone.

**Things drawn wrong, round six** (branch `claude/drawing-leftovers`, from the playtests of 3.0.1; for the release after it)

- **Fixed: the game** (both games): two of the party no longer share a square, one hiding the other, when a fight starts while somebody walks, nor does one of them
  share a follower's square (`fight_apart`,
  `party_apart`, `member_apart`; source and check in `playtest/spread/`).
- **Fixed: the game** (both games): the menu button's flames go out after a click on it (`map_button_out`); PICK A PSIONIC POWER is written in light words
  (`power_words_*`); a long DAM line stays inside View Character's frame (`view_dam_place`).
- **Fixed: Wake of the Ravager**: lava glows at night, with no dark patches; no thin line of dots on the ground beside some pictures; Kalak's statue and two stairs in
  Tyr are whole.
- **Fixed: the Loader** (both games): Alt's rings lie round a drain, a wheel or a pick, not beside it. The helpers' half came with
  `claude/keys-windows-words`, which this branch holds.
- **Dev**: both games' DSUN.EXE change, so Recompiled needs a new lift; no helper change of its own. `storefill.py --table N`. Log: 2026-12-27-drawing-leftovers.md.

**Keys, windows, the log and words** (both games, branch `claude/keys-windows-words`; what the playtests of 2026-12-27 found)

- **New: Improved Haste for the Shinobi** (Wake of the Ravager): a 6th level spell, from thief level 23 (Daaki's ask). The dice log
  names its +40 initiative, and Hesitating's -4 and Time Stopped's +50.
- **New: Mislead** (Wake of the Ravager), a 6th level illusion for preservers (from 12th level), Shinobi (from thief level 23) and thieves (from 27th): Improved
  Invisibility, and a double beside the caster that nothing hurts and that strikes no one. The log calls it "NAME's double".
- **Fixed: CHOOSE A SPELL's empty pages** (both games, `claude/no-blank-spell-pages`; Daaki's ask): it opens on the highest level with a
  spell left, and LEVEL skips levels with none. A preserver of 11th level or more in Shattered Lands who knows every spell no longer
  gets an empty window. Both helpers and Shattered Lands' DSUN.EXE change. Log: 2026-12-28-no-blank-spell-pages.md.
- **Fixed**: the party's own summons beside a thief no longer stops them hiding in a fight.
- **Changed**: a body the party has put something in stays where it is, with its things, when the party comes back (Daaki's choice).
  Every other body goes as before.
- **New: keys**: Escape, Space and Enter close a talk with one reply left, the Look box and the defeat window; Escape leaves a name
  being typed; 6 to 9 choose the replies under MORE; LOAD at the title opens on the newest save's page.
- **Fixed: the game**: CHOOSE A SPELL keeps its words after LEVEL and CANCEL; END MOVE opens at the screen's edge when its member is far
  off the view (it opened nowhere, and the game waited for it); Aid's hit points last as long as the spell, not 10 rounds.
- **Fixed: people who forgot**: Ptar, Masina, Kimindi and the Pickmen's man in Wake, A'Poss in Shattered Lands. Wake's tent guards
  have faces of their own, and about 60 slips of the pen are mended.
- **Fixed: Gedron's well** (Shattered Lands): a look at it works from every side; from its north-east rim nothing happened, without a word.
- **Fixed: the Journal**: it names whoever the talk's window shows, and lists Wake's main task and the torn tapestry.
- **Fixed: the dice log**: it says why Enter or an attack click did nothing, and when Aid, Bless or a cone of fire reached nobody. Wake's
  creation screen no longer gives a party member's level and CON.
- **Fixed: the Loader**: `play --ravager WAKE --game-dir SL` remembers Shattered Lands' folder. Alt's rings go round a thing lying down.
- **Dev**: room made in both helpers; `playtest/logs/2026-12-27-keys-windows-words.md`.

**The caravan to the Jann takes ten days** (Wake of the Ravager, branch `claude/jann-caravan-ten-days`, Daaki's choice)

- **Changed: travel time**: ten days between Tyr and the Jann's oasis, not two: the oasis is 260 to 320 miles off by road and desert, and a
  big caravan makes 30 miles a day at best (The Wanderer's Journal, p. 48). A birthday on the way still counts, and no other
  jump of more than 49 hours does (`_steady_clock`). DSCLOG2's `roads` holds the same hours.

**New: bleeding, and Raise Dead by the book** (both games; Daaki, from the *Dungeon Master's Guide*'s pages on death)

- A party member brought to 0 hit points loses one each round and dies at -10, unless cured, or helped by a companion who spends a turn
  beside them. Raise Dead needs a roll by CON in both games and a failure is final; the raised one's most hit points fall with
  the lost CON, and in Shattered Lands too they can't act until a rest. One switch in the Options tab, on by default.
- **Fixed: Wake of the Ravager**: a Raise Dead roll equal to the chance failed.
  ([play log](playtest/logs/2026-12-27-death-rules.md))

**Wake of the Ravager's leftover finds** (branch `claude/wake-leftover-finds`, from the playtests of 3.0.1, for the release after it)

- **Fixed: the game**: the four murderers of the lower mines attack at Black Furrow when the party comes near. They stood there until struck.
- **Fixed: the game**: Acar's note, the Cup of Life and the mushroom of Rattlenook go into a pack, not on the floor. Ptar no longer gives
  Magnolia's key when she is free. A thief's silent steps in Ptar's cave are told once, then seldom. Velden calls his armor done only if it was ordered. Silvain speaks
  of Matthias as dead.
- **Fixed**: the stone medallion of Kalak's statue is called Medallion, the game's own unused word, where it was "Key", and has a note of its own.
- **Fixed: Journal**: words printed before a new speaker's face go to the right speaker (both games).
- **Fixed: the game**: Produce Fire burns one round, as in Shattered Lands and the book; it burned one a level and one more.
- **Dev**: `tests/test_wake_leftovers.py`.

**Shattered Lands' leftover finds** (both games where not said otherwise, branch `claude/sl-leftover-finds`, from the playtests of 3.0.1)

- **Changed: the game.** The Blue Slaad has its disease and the Babau its corroding touch again. The deadly poison the
  mod gave them from the game's manual killed on one failed save (Shattered Lands).
- **Changed: the game.** Strength breaks through a Web: 3 rounds for STR 18 and more, 5 for 13 to 17 (`web_time`).
- **Changed: the game.** A party with only a charmed member still standing has lost (`charmed_defeat`).
- **Fixed: the game.** A foe's psionic power that isn't an attack (a psurlon's Superior Invisibility, Inertial Barrier, Enhanced
  Strength, the defences) goes to the foe itself, not to a member of the party (`power_on_self`).
- **Fixed: the game.** The arena's gate says why it stays shut while a foe is alive out of sight (Shattered Lands).
- **Fixed: the game.** Webs, grease, vines and solid fog hold nobody once a fight is over (`area_holds_*`).

## Pull request #1855 ([merged 2026-12-27](https://github.com/daaki85/darksun-obsidian-edition/pull/1855))

Obsidian Edition 3.0.1 ([release notes](release-notes/v3.0.1.md)).

**The combat log stays through the foes' turns** (both games on Dark Sun Recompiled, found in the last play of 3.0.1)

- **Fixed: the Loader**: a window of the game's in a fight, even the moment's "GUARDS" as a turn ends, could take the combat log away for
  all of the foes' turns after it. The program hides the log under a window by itself, so the Loader leaves it on there
  (`_window_hides_panel`). In DOSBox it can still go away so: the next helper round's.

**The elven slavers' guard waits longer** (Shattered Lands, branch `claude/slavers-guard-lead`; Daaki's choice)

- **Changed: the game.** The guard leading the captured party to the pen calls an escape at 25 squares, not 10, and at 18, not 8, on the
  way to their leader. He walks at the computer's speed, and a party that stood still for under 4 seconds was attacked (`SLAVERS_LEAD`).

**Four of the playtests' small finds** (Wake of the Ravager, branch `claude/wake-quick-finds`)

- **Fixed: Loader**: a save copied under another number, or played with another roster file, shows the party again. The game keeps the part
  of the map the view may show by the save's slot, so the map stood on another place in the wrong colors. **Dev**: `ravview.py`.
- **Changed** (Daaki): the miner of the Order of the Earthbound Mother asks anew at each talk until somebody joins.
- **Fixed: the game**: thugs paid off on the forest's road leave the party alone.
- **Changed** (Daaki): Alhena's own guards only watch her duel. They killed her for the party.

**Things given with a full pack** (Shattered Lands, branch `claude/full-pack-gifts`, from the playtests)

- **Fixed: the game.** A bought statue piece, the promised wine and the trial sword go to any member with room, not to the
  ground (`gifts.MADE`).

**A click ends a voice** (Wake of the Ravager on Dark Sun Recompiled, branch `claude/click-ends-a-voice`)

- **New**: in the spoken scenes a click ends the voice that plays, and the text box it kept back comes at once. The original keeps
  it back until the voice is over, up to 2 minutes 25 seconds at the Verini Temple's meeting, and nothing could end it
  (`voice_wait`, the opening's `SPEECH_WAIT` at 22414h; no helper change, Dark Sun Recompiled needs a new lift). DOSBox and DOSBox-X
  play the voices as before: a second arrow showed there. So does a start they take over from a Dark Sun Recompiled without Wake of the
  Ravager, whose files also had the figures that move while they stand (`launch.DOSBOX_INSTEAD`). Log:
  2026-12-27-click-ends-a-voice.md.

**The manual is less than half as long, and begins with your first evening** (both games; Daaki, from a new player's review of it)

- **New page: Your first evening.** From the title menu to the first fight, the first rest and the first save, click by click. It has a party of
  four to make yourself, and how to win the first fight of *Wake of the Ravager*.
- **Every page is shorter and in plain words**: about 88,000 words in place of 196,000. Features and changes share one list, the player's guide has the keys,
  and the area editor, the games' rules and the games' bugs have moved out of the manual to guides of their own.
- **New on the pages**: making a party, casting, learning a spell and resting step by step; what each cleric spell and psionic power does; which save
  file is which when you take a party into *Wake of the Ravager*; what a crossed-out spell means; what to choose when Dark Sun Recompiled
  tells you that a save came out damaged.
- **Every main step was played** in both games on Dark Sun Recompiled, and the pages mended where the games did something else
  ([play log](playtest/logs/2026-12-27-first-evening.md)).
- **Scrolls above the caster's level**: the manual now says that a preserver can learn a spell of any level, and that it waits until that level is
  reached ([play log](playtest/logs/2026-12-27-creation-leftovers.md)).
- **The pictures**: all 903 looked at, and all but 16 compared with the games as they are now. Twelve are new, in widescreen where they can be:
  the inventories, the wide creation screen, the weapon windows, the experience line, the names under Alt, the Journal's talks and Celgor's shop.
  The films of the Journal and the world map still show the old white pointer ([log](playtest/logs/2026-12-27-manual-pictures.md)).
- **Dev**: `tools/manual_length.py` lists the sections over their word guideline (`tools/manual_guidelines.txt`) and the long sentences. It only reports.

**Fixed** F1 in the area editor opens a local guide even when offline.

**Celgor is himself again** (Shattered Lands, branch `claude/celgor-figure-recompiled`, found while the manual's pictures were checked)

- **Fixed: the Loader**: on Dark Sun Recompiled Celgor was drawn as a stock old man with a white beard since 3.0.0: in the arena's opening show, on
  his walk to the party and in the slave pens. He has his own figure again, and moves while he stands. DOSBox was right.
- **Fixed: the Loader**: the dice log read the whole 14 MB file of the figures again on every pass while it looked for his. It reads it once a game.
- **Dev**: `idle.grown_from` (a picture with a moving figure's frames after its own is still that picture), used by `celgor.figure_in`. No helper or
  program change, so no new lift. Log: `playtest/logs/2026-12-27-celgor-figure-recompiled.md`.

**Ptar's rock contest and Firegazer's box** (Wake of the Ravager, branch `claude/ptar-rock-contest`, from the playtests of 3.0.1)

- **Fixed: the game** (Wake of the Ravager): after Ptar pushes his rock the party can walk to its own. It was held for good, and only a load got
  out (`ptar_waits`). A save made while it was held is free again. The unmodded game does the same.
- **Fixed: the game** (Wake of the Ravager): with Firegazer's box of berries in a pack, the party can walk and put it down near the hole. The game
  took nearly every click and key (`box_far_waits`).

**Followers let the party pass** (both games, branch `claude/followers-step-aside`, the playtests' finds)

- **Fixed: the game**: whoever follows the party and stands is no wall any more outside a fight. Scar's men in a doorway and Churrr's
  thugs behind the leader shut the party in for good ("NO PATH FROM HERE"); now the party, and the followers themselves, walk past.
  A follower doesn't stop on a square somebody stands on.
- **Fixed: the game**: gathering the party (6, a talk, a fight's end) while a member walks no longer leaves the square they were
  stepping to shut, which could close a doorway until the area was loaded again.
- **Fixed: the game**: the leader's square stays taken when somebody walks over it.
- **Dev**: the patches `follower_squares`, `follower_free`, `follower_lift`, `follower_test`, `follower_mark` (and its three others),
  `gather_marks`, and `follower_pace` written anew (`follower_far` is in it now), in `gamepatch.py` and `ravager.py`. Their source is
  `playtest/followers/` (`build.py`, `build.py check`). No helper changes; Dark Sun Recompiled needs a new lift of both games.
  Log: 2026-12-27-followers-let-pass.md.

**Spells that did nothing, or not what their text says** (branch `claude/wake-playtest-faults`, from the playtests; Daaki's choices)

- **Fixed: Wake of the Ravager**: Fireball, Lightning Bolt and every other damage spell hurt the undead, as in Shattered Lands. They did
  nothing. `undead_hurt`.
- **Fixed: Wake of the Ravager**: Control Undead turns up to three undead for 3d4 rounds + 1 a level (they were immune to it), and Return to
  the Earth turns one within 60 feet to dust after 3 rounds (it was out of range everywhere). Both leave the living alone. `undead_only`,
  `dust_case`, `dust_ends` (where `extra_hp_ends` was).
- **Fixed: Wake of the Ravager**: Restore takes off Life Drained, not poison. Delayed Blast Fireball is one blast, with no fire left burning.
  Death Fog does 1d8 a round, not up to 24.
- **Changed, both games**: Hold Undead takes up to three undead, as its description says, not two. `hold_undead_three`.
- **Changed**: the descriptions of Control Undead, Delayed Blast Fireball and Return to the Earth say what they do.
- **Dev**: both games' DSUN.EXE change, so Recompiled needs a new lift; no helper changed. `test_return_to_earth.py`. What each did and does:
  `playtest/logs/2026-12-27-wake-spells-against-the-book.md`.

**Slips in the games' scripts, and Alt** (both games, branch `claude/sheet-fight-numbers`, from the playtests of 3.0.1)

- **Fixed: the game** (Wake): Alhena's test at the snakes' nest no longer hangs in "Get over here!". Agree to it from far off, and the box came
  back each time it was closed, for ever; she calls once in 20 seconds now (`alhena_waits_*`).
- **Fixed: the game** (Shattered Lands): the Wand of Metal Detection points to metal on the ground. It never named a direction: it measured from
  itself, in a pack, which has no place on the map, and had south and north the wrong way round (GPL 85's repairs).
- **Fixed: the game** (Wake): a thief who picks the pocket of the miner in The Gaunt gets back the ceramic paid for the talk. It gave 0
  (`gaunt_pay`, `gaunt_pocket`).
- **Fixed: the Loader**: Alt rings and names the people the games keep as items: Kimindi, Slobogan and the miners like them, the Trustee on the
  rack, the chief's daughter and more, 25 in all (`usable.TALKERS`).
- **Dev**: `tests/test_left_to_right.py` (the scripts reckon left to right, with no order of operators); the play log
  `playtest/logs/2026-12-27-sheet-fight-numbers.md`, fifth round.

**Fallen members, Stuck members and Grease** (both games, branch `claude/sl-playtest-faults`, from the playtests of 3.0.1)

- **Fixed: the game**: a fight no longer goes on for party members who are down (`fight_over_charmed`), and the END MOVE window no longer
  covers the turn of somebody Stuck who can strike the enemy beside them (`end_move_waits`).
- **Fixed: the game**: Grease holds whoever slips for the round, as its description says. It held them for no time at all (`grease_time`,
  `grease_rounds`).
- **Fixed: the game** (Shattered Lands): a charmed or dominated guard of the fountain's ambush is an enemy again when the spell ends
  (`charm_end_foe`). They stood by for the rest of the fight.
- **Fixed: the game**: a right-click with the page of the Staff of Parting, the Elder's Bowl or another thing that works by a script open
  opened an empty page, UNKNOWN. It closes the page (`script_item_page`).
- **Fixed: the game** (the mod's own `held_pointer`): a walk that is refused (NO PATH FROM HERE) no longer brings a held thing back on the
  pointer of somebody who had chosen the walk arrow; the next quick click laid it on the ground. A window now gives the thing's pointer
  only to a thing taken while it was open (`held_notes`).
- **Fixed: the game** (Shattered Lands): "You have escaped from the slavepens" waits to be read; the experience box covered it at once. The lines
  of the pens' two secret buttons come in the narrator's box, not under the face of whoever was last talked to.
- **Fixed: the combat log**: "Enter attacks it" stands for a Stuck member too when the chosen enemy is next to them.
- **Dev**: `tests/test_end_move_waits.py`; the play log `playtest/logs/2026-12-27-sl-faults-third.md`.

**Things drawn wrong, round five** (both games, branch `claude/window-pictures`, from the playtests of 3.0.1)

- **Fixed: the game** (Shattered Lands): in a long fight with many spells every figure left the map and only the shadows stayed. The room the
  game keeps its pictures in was full; it has 1 MB more. (Wake of the Ravager clears its own and goes on.)
- **Fixed: Tab** goes only to the foes in the fight. It went on to guards at the other end of the pens and showed the zombie behind the
  locked door.
- **Fixed: the night's colors**: orange ground and bright green leaves turn with the night like all round them (Shattered Lands' tribe's village
  and Druid's Isle, Wake of the Ravager's forest, and yellow-green grass and crops turn dark blue-green like the trees, in both games).
- **Fixed: Wake of the Ravager's mine cars**: a ride no longer ends in a second of flat orange before the new cave shows.
- **Fixed: Wake of the Ravager's area maps**: in the Ringing Mountains M shows the mountains, not the temple, and back in the temple it shows
  the temple, not an empty slab. These maps and the volcano temple's lost their bright magenta dots.
- **Dev**: `playtest/storefill.py`. Play log: `playtest/logs/2026-12-27-drawing-finds.md`.

**A turn that took no orders, and the Animated dead** (branch `claude/sheet-fight-numbers`, from the playtests of 3.0.1)

- **Fixed: a turn that took no orders** (both games). A right-click that changed the pointer while a member walked in a fight stopped them in
  the middle of a step, and nothing counted until the walk arrow was back. The walk now goes on whatever the pointer shows (`walk_goes_on`).
- **Fixed: dead members who crossed into *Wake of the Ravager* as Animated.** Such a member had no turn, stayed behind and couldn't be raised.
  Loading the game makes them Dead (`ravtransfer.dead_again`), and Raise Dead works.
- **The manual on scrolls above the caster's level.** MAGIC.md said a preserver learns from scrolls "of a level it can cast". The game
  lets it learn any, and the 2nd edition rules do too: the spell waits until its level is reached. The creation playtest's last finds, played again:
  [play log](playtest/logs/2026-12-27-creation-leftovers.md).

**Six small finds in Draj and the Grey Isles** (Shattered Lands, branch `codex/draj-isles-small-finds`, the playtests' finds)

- **Fixed**: the look box calls Draj's three silk crates "Crate", not "Chest", and the drinking jars by the Watcher's fire "Water Jars", not "Well".
  The jars stand two squares nearer the hall, where no rock hides them.
- **Fixed**: the captive ssurran young have 2 hit dice and 9 hit points. They were stronger than the tribe's grown warriors.
- **Fixed**: the sinkhole in the silt by the tribe's village is hidden until somebody finds it, and then it shows on the map for good. It was drawn
  as a black pit from the start (`blackwash`, set down by `show`).
- **Changed**: the Druid no longer says that the brew takes a night, since it is an eight-hour rest at any time of day.
- **Fixed**: the warning cut into the Collapsed Tunnel's rock comes up once, not each time the party walks past.
- In a save made in 3.0.0, places already visited keep their old jars, crate names and young. Log: 2026-12-27-draj-isles-small-finds.md.
- **Fixed** wording and spacing in both games' talks and the names of Old One-Eye and the Great Feyr.
- **Fixed** (#1861, #1863). Switching off new version notices hides late answers too. The Loader ignores release numbers with extra leading zeroes.
- **Fixed** (#1865, #1866). In Wake of the Ravager an earth Seeker gets obsidian when the chosen weapon comes in it.
  The log no longer calls another material unusable just because the Loader picked a different one.
  In both games it distinguishes an off-hand limit from a ban on the weapon.
- **Docs** (#1862). The manual explains which starting weapons in Wake need **New items** and what happens with it off.

**Fixed** (both games, #1868). A fight that starts as a saved game loads gets its autosave even when the
first round comes before the Loader sees the load or the fight ends before the map runs again.

**Fixed** (both games, #1867). The fight summary gives the killing blow to the member who struck it
even after earlier blows did half damage or were stopped by Stoneskin or a dodge.

**Saved games** (both games)

- **Fixed** an unwanted autosave after defeat when a banner was still up at the title screen and the party reloaded.
- **Fixed** a retry that could overwrite a player save if the quick save or autosave file had been linked to it
  since the last attempt.
- **Fixed** an extra autosave when a loaded map resumed in a different area after the load signal ended.
  Autosave names now leave out any word that won't fit, even the first word of a place name.
- **Docs** explain which work the GPL covers and why players need their own copies of the games.

- **Fixed: spell descriptions** in both games for Ego Whip, Mirror Image, Invisibility, Invisibility to Undead, Intellect Fortress and Magic Missile. The spells and powers work as before.

**The freed workers, the Warren Chief and the Sultan** (both games, branch `codex/quest-repairs`)

- **Fixed in Shattered Lands**. With the alliance task, the party can send the Hot Springs workers to Teaquetzl
  after the fight or the wand bargain. Each member receives 500 XP once. The Warren Chief waits for an answer
  even after the last question about Mikquetzl. He offers the rescue again in older saves that missed the choice.
- **Fixed in Wake of the Ravager**. The Sultan waits for proof against Asim Drac before offering the whole treasury.
  The earlier choice of treasure and the 75,000 XP for showing the note are unchanged.
- **Notaku** pays for the drake hides he takes. Sold hides leave the menu, and declining keeps the offer open.
- **Gem Fields** in Shattered Lands. Each false dome gives the disarmer 500 XP once. A sprung or disarmed dome
  behaves like an ordinary dome, and the other trap remains independent.
- **A sprung dome** (branch `claude/sprung-domes`): the line above now holds in play. The ambush used to give the dome its trap
  back, in the original game too. Whoever touched it during the fight or afterwards could still disarm it for 500 XP, or
  bring on a second ambush.
- **Asquir** in Wake of the Ravager pays 250 XP once for each of his fifteen questions (branch
  `claude/runner-eggs-and-asquir`). Several paid at every talk. A failed check leaves the question's reward available,
  and he is still rolled for and still answers.
- **The red egg** in Traxiss's pit (Wake of the Ravager) can be taken, and becomes one of the eggs Notaku buys, as its
  script meant. It was always "too far away": the hand had lifted it before the script measured how far off it lay.
- **Notaku's later hides** (Wake of the Ravager, branch `claude/wake-quest-repeats`). Once he had paid for an air drake's
  hide, every later Yes or No made him repeat his first deal, with its psionic gem and 30,000 XP. The talk also comes back
  to his replies after an offer, which the hide repair above had stopped. **Dev**: the game's scripts run an ELSE when the
  low byte of the test is 0, and 512 has a low byte of 0. No other script of either game is affected.
- **Generoe's treasure** (Wake of the Ravager). The patch of ground pays its 5,000 XP once. It paid at every dig. A later
  dig finds nothing, in Shattered Lands' own words. The line about the find no longer says "the Generoe's".
- The Hot Springs workers' talk ends once they are told where to go. With the repair above, the question
  came back with no replies and the game stopped: Shattered Lands clears a talk's local flags after an award.

**When the last foe falls outside a fight** (Wake of the Ravager)

- **Fixed: the game**: four scenes waited for a fight to end. If a shot from outside a fight killed the last foe, there was no fight, and the story
  stood still for good. They go on now:
  - the Draxans' assault on the Alliance's headquarters. A save that is stuck goes on at the stairs.
  - the attack on the Verini temple's guards, after which Rhone comes to open the temple. A save that is stuck goes on where the Verini first
    came out of the rocks.
  - what follows the deaths of the Lord Warrior and the Tarrasque in the Cosmos.
  - clearing the crypts of the Lord Warrior's keep, with its 100,000 experience.
- **Dev**: `assault_last_draxan`, `assault_left_open`, `verini_last_draxan`, `verini_left_open`, `cosmos_last_shot` and `keep_last_shot` in
  `ravscripts.py`. Scripts only, no helper change and no new lift.

**S in a shop** (both games)

- **Fixed**: S pressed while a merchant was still talking could leave the keyboard dead or stop the game, because the sale began before the shop was
  open. S now works only with the shop in front. If the shop is closed or covered first, the offer is dropped and doesn't turn up in the next shop.
- **Fixed** (Shattered Lands): F5 and F9 check that the map is still on the screen when they are pressed.

**Free score points, and a flat figure** (both games)

- **Fixed**: clicking a class on and off on the creation screen gave free score points. The points that the class had added to reach its least
  scores now go away with it.
- **Fixed**: somebody blinking under the pointer turned into one flat color when a message window opened. They keep their own colors now.

**What the combat log tells of a fight** (both games, branch `claude/combat-log-faults`, from the playtests of 3.0.1)

- The combat log shows what a Lifebinder rolled on the extra die for Cure Wounds and Blood Flow.
- The combat log names both classes when a character changes class, who receives an item in a talk or search,
  and who tries to force a safe and how it goes. Gedron's safe shows the roll.
- That receipt line also comes when a like item lies where the party dropped it (#1871), and for several items at
  once to a member who had none (#1870).
- A character who changes class no longer has a line for the XP "lost" (the new class starts from none).
- What the party drops and picks up again, and what a companion who joins brings along, is not told as received.
- *Wake of the Ravager*: the most spells a level a wizard's INT allows counts the mod's own spells when a scroll is read, as it does at a level up.
- **Fixed: the fight's summary** counts the hit points that really went. It counted the dice, so blows that did nothing and the part of a blow past
  a foe's last hit point were damage dealt too. A fight the game starts again at round 1 (no foe in sight for a moment) keeps its earlier rounds
  and kills. A fight left by loading a game has no summary, and no autosave named after it.
- **Fixed: names**. A feyr's fear is "Fear attack" where the log had "special attack 294"; *Wake of the Ravager*'s other paralyzing, disease, entangling
  and poison attacks have their names too, and its acid and corroding touches. A blow that meets a fence or a door strikes "something in the way",
  not "?". A weapon that breaks is told by its own name, not as "Broken Weapon".
- **Fixed: lines that were wrong**. "Enter attacks it" stands only where Enter does (not with the eye or a spell on the pointer, nor for a Stuck
  member); the panel's heading shows no weapon's chance while a spell is aimed. A lost fight no longer heals everybody "from Psychic Crush". Nobody's
  turn is told before round 1. A ranger in the slave pens hides "halved away from the wilds", beside a thief "halved in daylight". A duration
  counted in turns says so ("times 10 rounds"), and a monster's own power has no caster level. The Look box never shows more hit points than the most.
- **Fixed: loading another save of the same party**. The hit points that differ between the two are no longer told as wounds and healing, no item is
  told as "gone", and the panel is cleared of the last game's lines. The Loader knows the load by the clock and the area too, also by F9.
- **Changed**: an old dwarf's or halfling's saving throws, worked out again at a load, come with the reason they rise: the bonus now counts at the roll.
- **Changed**: "Script: ..." lines come only with "Show unlabelled rolls". Celgor's scrolls for sale are no longer "counted as worn", and nobody is
  told to "walk on".
- **Dev**: `fighttally.py`; no helper and no game file changed.

**The Journal's names as it fills** (both games, branch `claude/journal-heading-refresh`, a find of Codex's on #1849)

- **Fixed: the Journal**: with Everything shown, a line under a shared face kept both names above it after the next line had told who speaks.
  It takes the one name at once now, and a reader scrolled up stays where they were.

**The gas in the mines, and gifts with every pack full** (both games, branch `claude/wake-playtest-faults`, from the playtests, #1859, #1860)

- **Fixed: the game**: harm a script does to the whole party takes the same from everybody. Once a member died of it, those after them lost
  another number: the gas of Wake of the Ravager's Upper Mines took 223 points for its 50 and killed the party (`script_harm_kept`).
- **Fixed: the game**: with every pack full, a gift that was lost for good lies on the ground, and the narrator says so: Shattered Lands'
  genie's bottle and Wake's tapestry and egg among them. Zydeko's gift fell as another item (#1859), and the ichor's jar fell though a
  member had room (#1860).
- **Dev**: `tests/test_script_harm.py`, `tests/test_gifts.py`.

**Ore for Melody, and questions a passer-by set off** (both games, branch `claude/wake-playtest-faults`, from the playtests)

- **Fixed: the game** (Wake of the Ravager): Melody weighs the party's ore. She ran to her scale too fast to follow and gave up (`melody_scale`).
- **Fixed: the game**: "Do you wish to enter the tunnel?" in the Upper Mines, a jump across in the sequel, the arena's "Enter the arena?" and two more ways out in
  Shattered Lands ask at the leader's step alone, not a companion's or a wandering miner's.

**The Loader says when a newer version is out** (branch `claude/new-release-notice`, Daaki)

- **New**: a line over the window with a button to the download page: Dark Sun Recompiled's when the games run on it, else the mod's. The
  Loader asks GitHub for the number alone, on a thread nothing waits for, and downloads nothing. **Stop telling me**, or the Options tab
  under **What runs the game**, turns it off. Recompiled's picker has the same line, and then the Loader shows none.
- **Dev**: `newrelease.py`, and `releasecheck.py`, the same file as Recompiled's `tools/release_check.py`; `tests/test_new_release.py`.

**Draj and the Grey Isles** (branch `claude/draj-isles-faults`, from the playtests of 3.0.1)

- **Fixed: the game** (Shattered Lands): somebody a map of ours puts down hurt is hurt: turning the bowl on Draj's high templar leaves him 24
  hit points of 100 (he had them all), and the sick wizards, Ular Lael and the market's hungry women have fewer too. His fight no longer
  breaks off while he stands (the cure for a fight in a cloud: Insect Plague lay between him and the party).
- **Fixed: the game** (Shattered Lands): the standing stones of the Far Sands and the cliff did nothing for anybody but a ranger or a druid;
  they answer everyone. INFO names every member for the Tome of Understanding and the Manual of Quickness, which anyone may read. The
  Manual's note is its own, not a scroll's (both games).
- **Fixed** (both games): a torch's box shows its value. The game leaves the line out of anything worth 1.
- **Fixed: the dice log**: when no foe is in sight, the game ends a fight and may start it again from round 1 at once. The log now sums up the two as one fight.
- **Dev**: layout sheets with `hp` under `max hp`. `tests/test_wounded_people.py`, `test_item_box_lines.py`.
**The mine car's ride to the Hourglass** (Wake of the Ravager, a playtest's find)

- **Fixed: the game**: it stood still as the party landed in the Lower Mines' Hourglass. A thing there has an animation (3626) with no step
  in the game's own file, and the game played the memory behind it. It has one step now (`still_script` in `dsloader/ravobjects.py`;
  [the play](playtest/logs/2026-12-27-hourglass-stands-still.md)).

**The Journal, the calendar, the world map and the Keys page open at once** (both games, branch `claude/own-pointer`)

- **Fixed**: the first opening of each took up to two seconds, more on a slow computer. The Loader now draws their stone, parchment and maps
  ahead, in the background, once a game is loaded (`pagescreen.warm`). A page that can't be made tells Recompiled so, and it stops waiting.
  With the Recompiled of the same release the menu stays until the page is there, and the pages show the game's own pointer.

**The windows of character creation in mid-game** (from the playtests). Each small portrait in Shattered Lands' inventory is its own member's after ADD and
after leaving NEW; they turned bare, or into another member's. EXIT is whole on the weapon window after the first of two picks, both games. In
Wake of the Ravager the weapon window's crossed swords no longer lie on the temple's floor in the Cosmos: the two pictures had one number.
Play log: `playtest/logs/2026-12-27-window-pictures.md`.

**Item prices** (both games, branch `claude/item-prices`)

- **Changed: the game**: prices that stood out from the rulebooks, or from the same item elsewhere, are set right. Up: plain bone cahulaks
  (1 to 12), the stone, bone and obsidian daggers, short swords, axes, maces, picks, polearms and great weapons that were too cheap,
  the metal Great Sword (500 to 1,650), Shattered Lands' scroll of Stoneskin (400 to 12,000), and Wake of the Ravager's Metal Dagger +2
  (8,000 to 45,000) and Chatkcha +1 (250 to 1,800). Down: the wooden shield (100 to 10) and the mod's darts (20 to 1) in Shattered Lands;
  the obsidian two-handed sword (1,500 to 250), great axe (500 to 50), scale armour (498 a suit to 120) and arrows (20 to 1) in Wake.
  Items in a save follow. Kurzak asks twice an item's price, so some of his weapons cost more.
- **Fixed** (Shattered Lands): Koeatl's Cloak keeps the game's price of 100. The mod took it for a plain cloak and made it 24.
- **Fixed** (Wake of the Ravager): two mends of the same object no longer undo each other as the game's copy is made. The later one worked
  on the original record, so object 516 would have lost the name of its coins.
- **Dev**: `itemprices.py` holds every price before and now; no helper changed. `tests/test_itemprices.py`.

**Alt over the whole wide picture** (both games, branch `claude/far-names`; needs the Recompiled of the same release)

- **Fixed**: with Alt held in Recompiled's wide view, the gold rings and the names reached only the middle of the picture, the game's own small
  screen. Now all that can be used in the picture has its ring, and the names are those nearest the hand, wherever it is. A click on a far name
  goes to its thing.
- **Dev**: `usable.seen_view` and `usable.hand` read what Recompiled says of its picture (0040:00F4h, 0040:00FCh); nothing changes in DOSBox.

**The build question first** (both games, branch `claude/build-question-first`; needs Dark Sun Recompiled 0.3.1)
- **Changed**: a first start, or the first after an update, asks to build at once (2 seconds after the launch in place of 18 for Shattered
  Lands on one machine, 5 in place of 13 for Wake), and builds while the Loader makes the rest of the game's files. The game starts when both are done.
- **Fixed: Not now** leaves your saves and roster as they were. The Loader changed them for the mod before you had answered (Wake of the
  Ravager's sheets made the mod's size, with copies kept; volumes; saves brought to their own folder).
- **Dev**: `earlystart.py`, `test_early_start.py`; [how](obsidian-edition/DEVELOPMENT-INTERNALS.md#dark-sun-recompileds-settings).

**A quicker first start** (both games, branch `claude/quicker-first-start`)

- **Changed**: a first start makes the game's files in about half the time for Shattered Lands (36 seconds to 18 on one machine) and three
  quarters of it for Wake of the Ravager (16 to 12). Every file comes out the same. `loader.log` says when the window was up and when the files were ready.
- **Dev**: `test_quick_start.py` holds the quicker parts to plain readings of their rules.

**Quick saves after the clock was put back** (both games, branch `claude/quick-saves-in-order`, #1858)

- **Fixed: quick saves and autosaves**: a save made in DOSBox after the computer's clock was put back counts as newer than the ones that
  RecompLauncher had copied before it. F9 offered an older save, and F5 went over the newest. The same happened, with the clock right too, to
  the first save made in DOSBox after saves of a Loader older than 3.0.0 had been copied.

**The frames a second on a controller** (both games, Dark Sun Recompiled 0.3.1, branch `claude/controller-fps-button`)

- **Changed**: the Keys page's controller pages name RT and the left stick pressed, which shows the frames a second or hides them as F12
  does.
**Enter on an enemy behind the combat log** (Wake of the Ravager, branch `claude/enter-under-the-log`, from a play for the
manual's new page)

- **Fixed: the game**: **Enter** attacks the enemy chosen with Tab also where the open combat log lies over their part of the map. The helper's click
  went through its own mouse handler, which keeps a click on the log from the game, so the turn stood still though the log said "Enter attacks it".
  Shattered Lands' Enter calls the game's handler itself and never had this.

**A made character's numbers** (both games, branch `claude/sheet-fight-numbers`, from the playtests of 3.0.1)

- **Fixed: the game**: a new character starts with the XP of the level it starts at (Shattered Lands' gladiators had 500 too few, a multiclass
  ranger 50); after **DUAL** the old class's saves sleep with its THAC0, and a character fresh from the creation screen keeps the right AC when its
  gear is changed; Domination and Mass Domination show the least they cost (3 PSP) on the USE screen, where it was 0.
- **Fixed**: an Elementalist's least slot and WIS's bonus both count (a 1st-level one with WIS 19 had 3, not 4); the inventory's and View Character's
  damage lines count an Arena Champion's, a Battle Dancer's, a Wilderness Avenger's and Wild Fighting's damage and extra attack; Cell Adjustment at a
  rest costs what the psionicist's kit makes it cost; a Twin-blade and a Battle Dancer start the sequel in leather, since ring armour took away their
  way with two weapons; a new ranger's or psionicist's bow in the sequel is listed as the bow, not as its arrows
  (a bow in a save too, and one whose arrows are readied after it); a rest takes away hit points above the most (Aid's, Vampiric Touch's stayed for
  good); the log's rows don't go wrong for one picture as the view moves (Wake of the Ravager).
- **Fixed: a save that ended the game** (Wake of the Ravager; a bug of the game's own): after somebody was added to the party from further down the ADD
  window's list, opening SAVE or LOAD stopped the game or ended it with "Stack overflow!". The three windows share the number of the first line shown;
  the ADD window now clears it as it closes (`roster_scroll`).
- **Fixed: starting weapons**: a Crusader and a Mind Warrior start with a plain weapon of the kind picked on the weapon window (Shattered Lands gave
  them their class's club, so the kit's THAC0 and attacks did nothing); a Seeker's long sword is of a material its sphere allows, obsidian for fire
  (both games) and earth, also when the long sword is its weapon spec. In Wake of the Ravager, with **New items** on, every kind the weapon window offers now
  brings a weapon its chooser can use: a Mind Warrior with the short sword, a water Crusader with the axe and others kept their club.
- **Fixed: a weapon in the chest's place**: a new character's dagger or bow that lay over the armor after DROP and ADD, and struck from there, goes to the
  backpack (both games, one in a save too). A new thief's spare dagger in Wake of the Ravager no longer strikes from the backpack every turn.
- **Fixed: DUAL to preserver in Wake of the Ravager**: the first four spells are picked on CHOOSE A SPELL (a Scholar one more), as Shattered Lands' first
  two are. The game handed out Grease, Magic Missile, Shield and Wall of Fog.
- **Fixed: the game**: View Character writes a damage penalty as "1D8-1", not "1D8+-1".
- **Fixed: the party's way into Wake of the Ravager**: a member given a new name there keeps the share of the party's money and the story; the dead come
  across dead, not Animated, and the report says so; there is room for three parties beside the sequel's own four characters, which are no longer offered
  for replacing; members of two parties have no number twice (EDIT NAME could write one over the other); scale legs are called Scale Armor, not Ring
  Armor; a window says that the Loader is working, and the save is asked for where the newest one is.
- **Fixed: the expanded combat log**: the foes under it can be pointed at and attacked (Recompiled), and the chance to hit is never another foe's.
- **Fixed: the dice log**: Project Force's line gives the whole of its damage roll's target, and a spell with a fixed duration (Bless) says so once; after
  DUAL the log names the new class ("Terrannus is now a 1st level Preserver"), where it named the old one.
- **Docs**: what a DUAL puts to sleep (not the hit points), a thief's alignments, a 2nd-level psionicist's six powers, a pick that raises a known
  power, which THAC0 is where. **Dev**: both helpers change; `tests/test_line_kits.py`.

**Gifts go into a pack** (both games, branch `claude/sl-playtest-faults`, from the playtests of 3.0.1)

- **Fixed: the game**: a gift fell to the ground when the member talking had a full pack, mostly without a word. It goes to another
  member with room now; with every pack full it falls, and the game says so.
- **Fixed: the game** (Shattered Lands): the Red Sands Sage's wand and gem always fell, because the scripts gave them from things the Sage
  doesn't have. The slave pens' zombie's scroll never came for the same reason. Father Garyn's extract, the forge's rod and the shield of
  script 187 were only laid at the party's feet. All of them go into a pack.
- **Dev**: `gifts.py`, over each script as the Loader's copy has it; no helper changed. `tests/test_gifts.py`.

**Smaller faults from the playtests** (branch `claude/sl-playtest-faults`)

- **Fixed** (both games): after a load from the title menu, as after a lost fight, the dice log took the change of game for play. It told the
  difference in experience as XP lost and wrote a new autosave over an older one. A load from there is a load now. Autosave names keep their
  hour and end after a whole word.
- **Fixed** (both games): a member at 0 HP or below, and one that dies, has a line in the log. The log no longer says that somebody "walks on"
  after a rest, or tells of objects the scripts place. The archery target has a name in place of "?".
- **Fixed** (Shattered Lands): a helm, the heaps of coins and a green gem that had no name in their boxes have one.
- **Changed** (Shattered Lands): Llod's Rod, Swiftbite, Hornblade, Draketooth, El's Drinker and Dark Flame have notes of their own, where the
  plain rod's and the plain sword's stood. Father Garyn's words fit their box.
- **Fixed** (Shattered Lands): Laussa and the Red Sands Sage could be asked about the tunnel to the Grey Isles before anybody had named it. Both
  answer once Laussa has told of it (the flag is the tunnel map's, `collapsed-tunnel.json`: `far-sands.json` has none left).
- **New** (both games): more fires shine at night: burning hearths and fire rings, wall flames, ovens and braziers that threw no light, among them
  the party's house in Teaquetzl. **Dev**: `worldlights.py`.
- **Fixed** (both games): Aid's and Vampiric Touch's hit points ran out and took other spells on the party with them, Blur, Bless or a worn
  item's power, then began again. In Shattered Lands an earlier repair of the mod's had caused it. `extra_hp_ends`.
- **Fixed** (both games): G and WAIT do nothing while a spell or power is aimed. The game said "GUARDS" at each press and the turn went on.
  `guard_not_aiming`, `wait_not_aiming`, in both games' DSUN.EXE: needs a new Recompiled lift.
- **Fixed** (both games): the number key of a dead member no longer gives them the lead, which left the party standing with a sliding view.
  `dead_lead`, in both games' DSUN.EXE: needs a new Recompiled lift.
- **Fixed** (Shattered Lands): Toonuu of the Salt Oasis takes the price agreed on for his salt. He gave it away. `scriptfixes.py`.
- **Fixed** (Shattered Lands): with Computer Control on, a turn could go on for ever for somebody whose weapon specialization is darts, a
  javelin or a sling and whose class or kit forbids the long sword the game gives. Their first weapon looked ready but still counted as
  in the backpack, so it couldn't be thrown either. A character made before is mended as the save loads. `finish_new`, `weapons_out_of_the_pack`.
- **Fixed** (both games): somebody killed by a weapon that casts a spell ran the script of their death twice, so Wyrmias could turn into the
  statue and let the village fall at once. `weapon_cast_mark`, `weapon_cast_script`.
- **Fixed** (both games): when somebody promised a gift that they no longer had, such as the bone crank, the game blamed your full packs.
- **Fixed** (Shattered Lands): a click with a spell on somebody it can't reach used up the turn. The spell stays in hand.
- **Dev**: `swap_place` in both games' DSUN.EXE needs a new Recompiled lift; no helper changed.

**The creation screen, from the playtests of 3.0.1** (both games, branch `claude/playtest-finds`)

- **Fixed**: a preserver made after another was not offered the mod's new spells that one had learned (Friends, Fogbolt and the others).
- **Fixed**: once a preserver had been made with NEW in the middle of a game, clicks on the ground no longer walked the party until the game was
  started again: the creation screen stayed open, unseen, and took them.
- **Fixed**: a preserver made in a dead member's place is asked for its spells.
- **Fixed**: an Elementalist's first sphere could be lost and the second one count twice, if the page was turned after the second was marked.
- **Fixed**: in *Wake of the Ravager* Detonate was given unasked. A character with P-KINESIS picks four powers now, one with P-METAB has Mind
  Blank as everyone does, and a psionicist picks 17, Detonate among those on offer.
- **Fixed**: DONE isn't lit for a ranger who has no sphere yet, and the number of powers left to pick, beside EXIT, can be read.
- **Dev**: `cr_done_board`, `cr_blank_new_spells`, `cr_new_alive`, `cr_marked_first`, `cr_marked_second`, `psi_table`, `cr_done_ranger`,
  `pk_left_seen`; no helper changes, a new lift; `tests/test_creation_done.py`.
- **Fixed**: a click as the last spell's window closed ("... IS LEARNED!") went to the creation screen under it. On the die it rolled the finished
  character again: the new hit points were added to the old (81 of 37) and the kit was lost. The screen takes no click and no key now from DONE until
  it closes. **Dev**: `cr_done_begun`, `cr_done_clicks`, `cr_done_over`; no helper changes, but Recompiled needs a new lift; `tests/test_creation_done.py`.

**Wake's faults from the playtests** (branch `claude/wake-playtest-faults`, from the playtests of 3.0.1)

- **Fixed, both games**: T and Shift+T put coins in the purse, not in a backpack, and say over the leader what found no room or how
  much money it was. F5 in a fight says "No saving in a fight" there too. A right-click on a spell's page shuts it (it opened one called
  UNKNOWN), and LEVEL and EXIT keep their colour under it. A thing carried out of the inventory is on the pointer at once, not after a
  first click. A window opened with a thing held no longer leaves the left button dead till a right-click. A fight no longer ends while the last foe near stands
  in flames, fog or another cloud. The elves' evening words come once. The dice log names a trap's spell so ("Fireball from a trap", not "from ?").
- **Fixed: Wake of the Ravager**: Kalaobuta killed left her club and book twice, one set spoiled: what she leaves when charmed came as
  well. Tyr's bath house and the south half of the templars' hall have their warm light at night. The area maps too large for their
  frame show. The heap of coins called Fountain is Coins. The Alliance's healer Silvain waits at her font until the party
  comes, and heals it; she left after a second. Notaku's Metal Dagger +1, and Magnolia's +2, cost
  and pay their price: they were free, and sold for nothing. The small
  ore car in the Upper Mines no longer takes the right half of the big one away with it (a change of ours in 3.0.0).
- **Docs**: only Shattered Lands' cleric/thief has both buttons, Turn Undead and picking pockets.
- **Dev**: `ravmaps.py`; `spell_page_again`, `spell_page_colours`, `held_pointer`, `pointer_kept` and `fight_in_cloud_*` in both programs, so Recompiled needs a new lift; no helper changes.

**The END MOVE window whole at the screen's left edge** (both games, branch `claude/final-play-faults`)

- **Fixed: the game**: the window could open past the left edge, its first letters cut off, beside a wide figure a little left of the
  middle. **Dev**: `menu_left` in `gamepatch.py`; no helper changes, but Recompiled needs a new lift; `tests/test_menu_place.py`.

**The creation screen after RESTART** (both games)

- **Fixed**: after RESTART the creation screen opened with psionic disciplines marked that the last party had. It opens with none now, as
  after a fresh start.

**The Journal's answers, letters and errands** (both games, branch `claude/journal-playtest-faults`, from the playtests of 3.0.1)
- **Fix**: the Journal now and then left out the answer the player chose. The Loader saw one only while the game flashed
  it, about 7 ms on Dark Sun Recompiled. The game now adds each answer's number up in an unused byte (patch
  `reply_kept`, both programs), so none is lost.
- **Fix** (Wake of the Ravager): a letter or a book stood in the Journal as "Narration", with the game's own mark `BOOK`
  before its words and its lines run together. It is `A written page` now, line by line, in old Journals too. The mark
  `MAP` and a number, for a drawn map, is left out.
- **Changed**: the quest page for Arslan's errand says what he wants, and Notaku's second and third name the thing he
  needs once he has told the party.
- **Fix**: the dice log wrote "a 8th level", "a 11th level" and "a 18th level".

**The Journal names the right person** (both games, branch `claude/journal-speaker-names`)
- **Fix**: the arena's dying prisoner, with the ring sewn in his loincloth, was `Semyon` in the Journal. Semyon is the
  other bound prisoner; the game gives both one portrait. The words of a line now tell who says it, for 47 portraits
  that several people share (Alhena and Azami, Kel and Notaku, Hototo and Dagger; Rhone, Talo and Silvan in the
  sequel). Journals of older saves are named right too.
- **Fix**: a name learned from a talk went to everyone with that portrait, in old talks as well. It no longer does.
- **Fix**: narration from another place in the game ("knocks its feathers off!", the arena's vulture) stood at the end of
  the last talk in the game's Journal. It stands by itself, as does "hears a secret door shut and lock." when Kurzak
  speaks next.
- **Fix**: narration that the game shows under the last speaker's face is no longer that person's words in the Journal and the log.
- **Fix**: the pages on Semyon and the ring took the two prisoners for one.

**The secret door of the slave pens' zombie** (Shattered Lands, reported by Daaki)
- **Fixed: the game**: once the button had opened it, coming back into the pens shut it again for good ("hears a secret
  door shut and lock."). It was still drawn open, and the button did nothing. It stays open now, and opens again in a save where
  it had shut. The button says that nothing happens when the door is open already.
- **Dev**: three repairs of script 137 (`scriptfixes._zombie_door`); no helper changed.

**Things behind people** (both games)

- **New**: while Alt is held, a click on a name acts on that name's thing, whoever stands in front of it. Hayneedle fell behind a gladiator
  in Merzol's pen and couldn't be picked up. On a controller: LT held, then A on the name.
- **Changed**: no two of the names lie over each other, and a name stays put as the pointer goes to it. The sack of money in Merzol's hay,
  nameless in the game, is named "Ceramic pieces".
- **Dev**: `NAME_HIT` in both helpers, asked by `PROBE_HIT`; `LBL_CLICK` after the label slots; `labels.place`, `usable.spread`. New helpers
  (DSCLOG 0c161e3c, DSCLOG2 f45a1c08), so Recompiled needs its lists for them.

**The kits count for claws, bites and fists** (both games, branch `claude/kits-natural-attacks`)

- **Fixed**: an attack with no weapon went past the kits' to hit and damage too. Wild Fighting's -3 to hit and, when its check passes,
  +3 damage, a Ravager's +1 to both, a Sentinel's and an Arena Champion's -1 without a shield, a Battle Dancer's dance, a Wilderness
  Avenger's +1 to both and a Ghetto Fighter's -1 now count for claws, a bite and bare fists. The chance over the foe shows them all,
  and the dice log names them. A druid's beast had its own already. Wild Fighting's extra attack still needs a weapon in hand.
- **Fixed**: the dice log showed a weapon spec's damage on a bite that followed that weapon's blows.
- **Dev**: `KITS_NATURAL` in DSCLOG, a part of `NIGHT_NATURAL` in DSCLOG2; Dark Sun Recompiled needs new entry lists for both.

**The night counts for claws, bites and fists** (both games, branch `claude/night-natural-attacks`, reported by Daaki)

- **Fixed**: an attack with no weapon went past the night's rules. A thri-kreen's claws and bite had no moonlight (-1) or starlight (-3)
  penalty, though the chance over the foe counted it; undead that fight with their own claws had no +1 at night; and magical darkness
  changed nothing for either. They follow the rules every other attack does now.
- **Dev**: `NIGHT_NATURAL` in both helpers, DSCLOG +16 bytes; Dark Sun Recompiled needs new entry lists for both.

**The review's smaller faults** (both games, branch `claude/review-small-faults`, found by the review of 3.0.1)

- **Fixed: the game**: a follower standing beside the leader moves at its own pace again. Since the followers' walk was mended it ran
  through its standing movement many times a second in *Wake of the Ravager*, and stood frozen in *Shattered Lands*.
- **Fixed: the game** (*Shattered Lands*): RESTART and then START GAME no longer leaves the arena's figures, walls and ground undrawn.
  The last game's pictures kept their places; they are let go as the map opens from the title. The original game does it too.
- **Fixed**: F9's window shut at once no longer leaves the labels and rings off the map.
- **Fixed**: a slot saved again in DOSBox is the newest quick save, so F9 offers it and F5 doesn't write over it.
- **Fixed** (*Wake of the Ravager*): a map of your own that has used saved number 186 or 187 since 3.0.0 is kept. On Linux, a second
  party transfer's items are no longer money bags when its file's name is in small letters.
- **Fixed** (Dark Sun Recompiled): F12's choice of the frame rate is kept with Show FPS on. The combat log has no line at each press.
- **Dev**: `follower_pace`, `pic_restart`, `pic_restart_skip` and `pic_restart_flush` in `gamepatch.py`; no helper changes, but
  Recompiled needs a new lift of both games; `tests/test_restart_pictures.py`.

**Weapon specs follow the kit on the wide creation screen** (both games on Dark Sun Recompiled, branch
`claude/spellarcher-weapon-choices`, reported by Daaki)
- **Fixed**: the creation screen's WEAPONS button looked at a character that had no kit yet. A Spellarcher could pick any
  weapon, not the bow alone; a Crusader could pick none; a Seeker was offered weapons outside its sphere; a gladiator was not
  offered the double spear or the trikal. Each gets its own list now, the one DONE uses.
- **Fixed** (*Wake of the Ravager*): EDIT with another race, class or kit kept the old weapon specs. It asks for them again,
  as *Shattered Lands* does.
- **New**: a Spellarcher in the party with a weapon spec other than the bow gets the bow alone when the game is loaded. Its
  gear is left as it is.
- **Dev**: DSCLOG +240 bytes, DSCLOG2 +352, nearly all in the tails; `tests/test_boardweapons.py`. Recompiled needs new
  entry lists for both.

**The music**

- **Fixed** (Shattered Lands): it stopped while the Journal, the calendar, the Keys page or the world map was open. It plays on under them now, in
  Dark Sun Recompiled (its own change) and in DOSBox, where Wake of the Ravager's CD stopped too. The game and its clock stand still, as before. A page opened
  while the game doesn't come round to its main loop within 0.6 seconds (a creature's turn) still pauses all of DOSBox, music too.
- **Fixed** (Shattered Lands, a bug of the original): after RESTART, or the party's death, the area's song went on through the main menu and character
  creation. The menu's own song plays.
- **Dev**: `SAVE_REQ` 8001h (`stand_still`) in both helpers, `quicksave.hold`, `pagescreen.held`; the patch `music_playing`. Dark Sun Recompiled needs new entry
  lists for both helpers. `pagedice.py` opens the Journal and the Keys page too.

**The arena's crowd** (Shattered Lands; `claude/arena-crowd-coins`)

- **Fixed**: after a win over one wave the game said "The crowd throws money down to you." and no money fell. Only a win over a second wave
  paid. The festivals' words, since 2.21.6, wiped the count of purses before they were thrown; they are counted after the words now.
- **Fixed**: on a festival day the crowd throws twice the purses, as the manual says. Only the die was doubled, not the purses each win adds.
- **Dev**: script 2 only; no helper changed, so Dark Sun Recompiled needs no new entry list.

**Still objects on your own maps** (Shattered Lands, in Dark Sun Recompiled)

- **Fixed**: an object made to stand still, drawn with a person's picture, breathed and struck as that person does (#1822).
- **Dev**: `idle.alike` compares the slots and all that a changed step keeps, not only that it is a jump.

**Shapeshift** (both games)

- **Fixed**: a druid turned back from a mastyrial as the fight ended could get the beast's 3 hit points of the round itself, if the end fell in the
  Loader's short wait for the game (#1824). The Loader looks again after the wait, and a blow that lands in it now counts too.

**The save window** (both games)

- **Fixed**: F9 within two seconds of F5 opened the LOAD window with a piece of the map over it, or the whole map. "Quick save" over the leader
  is now taken off first, and nothing on the map is drawn while that window is up.
- **Fixed**: F9 while the party walked could open the LOAD window with floor, strange tiles or shadows drawn over it: nearly every time in Wake of
  the Ravager, now and then in Shattered Lands, and in Wake sometimes with the party standing too. The map's drawing stops where the window opens now.
- **Dev**: DSCLOG and DSCLOG2's `PROBE_SCROLL` (48 and 16 bytes). Dark Sun Recompiled needs new entry lists for both.
- **Fixed**: an autosave's name could run over the edge of its row. It is shorter now: "Auto 15 Macro, 08:06 fight", "Auto 15 Macro, 16:31 Arena".
- **Docs**: the README's updating steps say that a save made beside a door to a map of your own needs one change of area too.

**The opening's narration** (Wake of the Ravager)

- **Fixed**: after a new game, every save loaded in the same sitting, by F9 or by the menu, played the opening's 48 seconds of narration again
  behind the loading picture. It is played once now, and such a load takes about 6 seconds. The fault is the original game's.
- **Dev**: Dark Sun Recompiled needs its Wake of the Ravager program made again for these four patches; no new entry list.

**A save made after one that failed** (both games, branch `claude/save-after-failed`, ElWardoLoco's find and patch, Preserver Engine)

**Fixed: the game.** When a save failed (no memory for it, or a full disk), the game left its working file open. The next save could then say that it
worked, take the older one's place and be impossible to load. The file is now closed whatever happened. Saves made that way before can't be mended.
After a disk that was really full, load your last save before you save again: the working file was cut short, and the next save would end the game (the older save stays good).
**Dev**: `save_always_closed` in both patch lists (Shattered Lands 0x691BD, Wake 0x70C8D); no helper change, so Recompiled needs no new entry lists.
Its own check of each save is on its branch `claude/save-reads-back`.

**ElWardoLoco's findings in Wake of the Ravager** (Preserver Engine; the hit point bar and the saves in both games)

- **Fixed**: Protection from Evil 10' Radius reaches the companions near by, Power Word, Stun lasts as many rounds as the dice say, and
  Anti-Magic Shell stands for its time (a click on its icon ends it). Breaking free of a strand, an engulfing creature or smothering is the
  Player's Handbook's bend bars roll. The gravest condition is the one named, and the hit point bar of someone below 0 is empty.
- **Fixed**: the disc's quiet tunes play once an area's own is over, a badly hurt party's fight has its own music, and two CD drives no longer
  mean none. A lost fight's last picture is kept in a save, and the options' last switch sleeps under the help page.
- **Fixed** (both games): a save made while someone stood in a web or a cloud forgot that they did: once it had ended, its effect stayed on them for good.
  Loading a save that can't be opened no longer empties the game's working file.
- **Dev**: patches in `ravager.py`, and `bar_below_nothing`, `area_pairs` and `copy_*` in `gamepatch.py`. No helper change; Dark Sun Recompiled needs both programs made again.

**The combat log panel** (Wake of the Ravager)

- **Fixed**: at the start of a turn a second panel could be seen for a moment above or beside the real one, as the view moved to whoever acts.
  The place it is copied to is drawn again at once now, before the rest of the map.
- **Dev**: DSCLOG2's `VIEW_MOVED`, as DSCLOG does it (48 bytes). Dark Sun Recompiled needs a new entry list for this DSCLOG2.EXE.

**The party walks at its old pace again** (both games, on Dark Sun Recompiled). Since 3.0.0's movements at rest, each square of a walk stood still for an eighth of
a second, and a first step or a blow could wait up to a second. **Fixed**: a figure that rests starts at once. **New**: *Show FPS* on the
Options tab, for Dark Sun Recompiled (F12 while playing). **Dev**: `playtest/idle/start.asm`.

**Saves and own maps** (both games, the last reviews' faults that didn't hold 3.0.0)

- **Fixed**: when a synced folder was offline and four of the five quick saves were only in the cloud, each F5 replaced the one that was there,
  which was the newest. Now it makes no save and says why. If two are there, the older one is replaced.
- **Fixed**: with RecompLauncher and DOSBox used in turns, F9 could offer Monday's quick save though Tuesday's was in the list, and F5 could go
  over the copy of the newest.
- **Fixed**: a quick save that failed but can be read was the newest for a Loader started later. F9 offers it last now.
- **Fixed**: a friend's map under the old name of a map of yours that you renamed, or one from 2.21.7 for the same area, could take the items that
  your saves have from yours, where both maps name an item alike.
- **Fixed**: after you gave an item on your map another name, a second map that was once on the same area, with an item of the old name, took the
  item's place in your saves (#1829). The Loader notes the whole of each item as it builds it now. **Dev**: "made" in `dos/sl-area-items.json`.
- **Fixed**: one half-written map file in *My own areas* could keep all your other maps out of the game. It is left out by itself now, and the
  Loader names it.
- **Fixed**: on Linux, a save that a sync brings back as `save01.sav`, or in a `Cloud_Saves`, is known for the one that was copied, so the newer one
  is copied again too (#1818).
- **Fixed**: with the saves' folder gone, F5 blamed `quick-saves.json` and said to delete it, and F9 said that there was no quick save yet. Both
  name the missing folder.
- **Fixed**: a quick save asked for as the Loader was stopped was made later, of the next game loaded. F5 and F9 work again in a game started a
  second time in one DOSBox window.
- **Fixed**: Wake of the Ravager didn't start, and took no party, where its `RAVITEMS.GFF` had a name in small letters (Linux). With *New items* off
  it warned of missing items at every start.
- **Fixed**: after a change of the sound effects' volume an older roster could be copied to RecompLauncher's folder in place of the newer.
- **Fixed**: with RecompLauncher and DOSBox used in turns, each start told of `DARKRUN.GFF`, the running game's file, as of an older save.
- **Fixed**: the `dicelog` command ended with a bare error where the running game's folder couldn't be read for a moment.

**3.0.0's release notes**

- **Docs**: the known chest problem is in both games, not in Shattered Lands alone. Two links to the notes' own headings are plain words now:
  GitHub's release page has no anchors to jump to, and `test_version` keeps such links out of the next release's notes.

**Chests left on the ground** (both games, branch `claude/chests-keep-contents`)

- **Fixed: the game**: the known problem in 3.0.0's notes. When an area ran out of room for its things (272), it dropped the ones
  out of sight, and a chest came back with what it first held: anything the player had put in it was lost. A container that holds
  something is kept now.

**The difficulty of a party brought over** (Wake of the Ravager, branch `claude/import-keeps-difficulty`)

- **Fixed: the game**: a character the player had made in Shattered Lands turned GAME DIFFICULTY to Hideous without a word when
  added to the party (58F16h). It stays as the player set it. A save made before keeps its setting.

**Healing past the maximum** (both games, branch `claude/healing-stops-at-maximum`)

- **Fixed: the game** (Wake of the Ravager): a cure on someone already above their maximum added its whole amount, every time. It adds
  nothing now.
- **Fixed: the game** (both): Lend Health, Altruism and Water of Life on such a one cost the giver all but 5 hit points in Wake and
  gave the giver some in Shattered Lands. Now they do nothing.

**Matthias's tome fills again in a week** (Wake of the Ravager, branch `claude/tome-keeps-count`)

- **Fixed: the game**: the tome's pages go blank after seven reads, as it says, and are full again seven days of game time after the
  last. Its count was shared with other areas' scripts, so leaving and coming back filled it at once, without end.

**Quelles keeps her word** (Wake of the Ravager, branch `claude/quelles-keeps-her-word`)

- **Fixed: the game**: the weapon Quelles promises for making peace (a Stone Lotulis +2) is handed over; it never came.
- **Fixed: the game**: asking her too often no longer makes the peace, and its 75,000 experience, impossible.
  A save in which she had already forgotten what she was told stays so.

**The bracelet of Mind Bar** (Wake of the Ravager, branch `claude/psionic-bracelets`)

- **Fixed: the game**: the bracelet in the crypt's niche teaches Mind Bar, as the clue book has it. It held Mental Barrier, a
  defence every psionicist has.
- **Added**: the seven psionic bracelets that were in the game's data but nowhere to be found, one each: Life Drain with
  Kalaobuta, Animal Affinity with Ptar, Flesh Armor with Senturnis, Energy Containment on a body in the crypt, and Intellect
  Fortress, Psionic Blast and Synaptic Static with three mind flayers of the Underdark.

**Allies keep up with the party** (both games, branch `claude/followers-keep-up`)

- **Fixed: the game**: those who follow the party walk without the wait the game put between their steps.
- **Fixed: the game**: a creature that can't reach the party no longer searches the whole map for a way at every turn, which
  slowed everyone else.
- **Fixed: the game**: a freed dark spider left more than 30 squares behind waits. It was taken off the map for good.

**The volcano's tapestries warn** (Wake of the Ravager, branch `claude/volcano-tapestry-warning`)

- **Fixed**: leaving the erupting temple by its tapestry lost the volcano for good, and going back through Tyr's archives killed the
  party on a slab in the lava, with no warning of either. Each tapestry asks first now (GPL 218, GPL 163; scripts only, no helper change).

**Quests of your own maps** (both games)

- **Fixed**: a quest that uses another map's flag kept that flag's old place after it was moved in the other map. The Journal then listed the
  quest wrongly until the Loader was started again (#1816).
- **Dev**: `areaquests.maps` looks at the files of the maps whose flags are shared, too. Tests in `test_gamelock.py` let the lock go that they take (#1820).

**Somebody sent off the edge of the map** (both games, a playtest's find)

- **Fixed: the game**: when a script sent somebody to the column left of the map and no way led there, the game looked for a way for ever
  and stood still (a miner in Wake of the Ravager's Upper Mines). They give up now, as with any place out of reach
  (`no_way_ends`; [the play](playtest/logs/2026-12-27-no-way-ends.md)).

**"Do you plant the seed?"** (Shattered Lands, a playtest's find)

- **Fixed: the game**: No to this question in the Sand Oasis stopped the game: the question stayed and nothing answered it. No keeps the
  seed now and closes the talk (GPL 109 at 801h; [the play](playtest/logs/2026-12-27-seed-question.md)). Every other yes or no question of both
  games was read for the same fault, and none has it (`QuestionsClosedTests`).

**An item swapped for one on the ground** (both games, a playtest's find)
- **Fixed: the game**: an item held on the pointer went far off, often where nobody can go, when another was picked up from the
  ground. It is put down where that one lay (`swap_place`: its feet, not the top of its picture; [the play](playtest/logs/2026-12-27-swapped-item.md)).

**A new party with the first place empty** (both games). Characters made only in the second to fourth places: START GAME showed the arena's
  corner with nobody in it. Whoever isn't the leader is set down off the map as they are made, and the empty first place counted as the
  leader. Now the first member made or added leads (`lone_leader` in `dsloader/gamepatch.py`). The original game's own fault, found in review.

**A smaller party after RESTART** (both games, branch `claude/restart-leader-freeze`)
- **Fixed: the game**: Shattered Lands could stand still as a new game began after RESTART. The game kept the number of the last
  party's leader; with nobody in that place of the new party, it moved the missing member and wrote over its own memory.
  Wake of the Ravager began with the new character missing from the map. The first member leads after RESTART
  (a leader you choose for the new party stays; `title_leader`; [how it was found](playtest/logs/2026-12-27-restart-leader.md)).

**Asking about a Celgor who died in the opening show** (Shattered Lands, branch `claude/ask-about-lost-celgor`, the user's report)
- **Fixed**: Dinos and the Trustee can be asked about Celgor when he lost to the rampager, with an answer of their own each; until
  now only when he had won and stood in the pens. A saved game in which he died has the questions at once ([what they
  say](obsidian-edition/PEOPLE.md#what-dinos-and-the-trustee-say-about-them)).
- **Dev**: the Trustee's answers go in the dead bytes of the menu his script no longer runs (`pensasks._in_old_menu`): 139 bytes left
  of the 11,376, from 21. [Played](playtest/logs/2026-12-27-ask-about-lost-celgor.md).

**A thief who fails a pick can slip away again** (both games, branch `claude/slip-away-unnoticed`, the user's ask)
- **Changed**: a failed pick rolls move silently first, as until 2.21.7. Made, nobody notices, there is no fight and the thief may
  try the same person again at once; missed, the thief is caught and talks fast or is attacked, as in 3.0.0. The chance is a fight's
  (boots, kits), +10 at night. The Trustee's own pocket too, in his talk ([picking
  pockets](obsidian-edition/PLAYER-GUIDE.md#thieves-skills-and-picking-pockets)).
- **Dev**: the Loader alone (`pickpocket.slips_away`; `TrusteeTalk` throws both dice ahead for his full script): DSCLOG and DSCLOG2 are
  unchanged. `pickdice.py` takes the move silently roll too. [Played](playtest/logs/2026-12-27-slip-away.md).

**The controller's buttons on the Keys page** (both games, on Dark Sun Recompiled)

- **New**: with a game controller connected, the game menu's **Keys** page shows what its buttons do, on two pages before the
  keyboard's: on the map, in a fight, in a window and with RT held. The D-pad or the right stick turns them. Without a
  controller, and in DOSBox, the page is as it was. It needs a Dark Sun Recompiled after 0.3.0.
- **Dev**: `keysscreen.CONTROLLER`, `pagescreen.controller` (the third letter of the mailbox's word). Recompiled's
  `tests/unit/test_pad_words.py` fails when this list, its manual and what its buttons send differ. No helper change.

**A hidden thief stays hidden while they wait** (both games, branch `claude/hidden-thief-waits`, Daaki's report)
- **Fixed**: WAIT in a fight ended a thief's or ranger's hiding, though it only moves the turn later in the round. They stay
  hidden until it comes round again, and the attack from behind with it, unless a foe attacks them or they are hurt meanwhile.
- **Changed**: one try to hide a round. Waiting gave a new roll to one who had been seen, or had attacked.

**Celgor's strength is his own** (Shattered Lands, branch `claude/celgor-own-sheet`)
- **Fix**: once Celgor had won the opening show, the Trustee, Gilal, Mirlon, Dinos and Scar's three henchmen in the slave pens
  were as strong as he was (10th level, 3/2 attacks, 2,000 XP each), and in any game with a defiler in the pens they were
  5th-level defilers. They are the game's 3rd-level gladiators again, in saved games too. The game gives all creatures
  whose records have one word one character sheet, and the pens' defiler had Dinos's; he has a word of his own now. In a save with no sheet free, nobody is changed until one is (#1857).
- **Fix**: the Low Warrens' thugs had the Tari's numbers from the Monstrous Manual (HD 3, AC 6) by the same fault.
- **Dev**: `ownsheet.py`, held by `test_ownsheet.py`. [Played](playtest/logs/2026-12-27-celgor-own-sheet.md).

**The long kit boxes are shorter** (both games, branch `claude/shapeshifter-info-box`, Daaki's ask)

- **Changed**: the wide creation screen's text for the Shapeshifter, Battle Mage, Shinobi, Scholar, Assassin, Healer, Poisoner,
  Myrmidon and Lifebinder, from KITS.md's rows and CHARACTERS.md's paragraphs: what stood there twice is told once, and the
  finer points (the harming spells by name, the armour limit after a change of class) are in each kit's section on the Kits page.

**No strip of old map beside the name box** (*Shattered Lands*, branch `claude/scroll-strip`)
- **Fixed: DSCLOG**: in a fight, with the combat log on screen, a strip of the map as it was a moment before stayed beside the
  name box at the top after the view moved. It came with the figures that move while they stand (3.0.0): something is then
  drawn in every step of the scroll, round the log in parts, and each part put back the ground kept under the box a step
  before. That ground is now kept again before each part (`RP_SCROLL`, `RP_CALL`). *Wake of the Ravager* never had it.

**One way of following the game** (both games, branch `claude/one-game-session`)
- **New**: a game started with no Loader window (`Play Shattered Lands (no Loader window).bat` and the sequel's) has its
  saves copied to **Named saves** too, a save made just before the game closed included, and a save that can't be
  copied written in `play.log`. Only the Loader's window did.
- **Fix**: `dicelog` begun before the game's helper had loaded waited for good when the game was Wake of the Ravager.
- **Dev**: the window, the start with no window and `dicelog` each had the steps of following a game written out: the dice
  log made, attached and let go, the saves copied, how the game ended. They are `following.py` now, held by
  `test_following.py`.

**launch.py's reports in a file of their own** (branch `claude/split-launch-reports`)
- **Dev**: how a started game ended and what is told and kept of it (the log's lines, a first-start build's progress, the
  crash report) is `gamereports.py` now, 300 lines out of `launch.py`'s 2,100. Moved, not changed.

**Psionic disciplines on the creation screen** (both games)

- **Fixed**: a psionicist clicked on and off again left all three disciplines greyed out with none marked, so none could be picked and DONE
  stayed out of use until the race or class was changed. They are free to pick again. The mod's own fault, since the screen starts with nothing chosen.
- **Fixed**: a cleric or druid who gave up the psionicist class kept all three disciplines. One is picked now. The fault is the original game's.
- **Dev**: `cr_blank_psi_disc` replaces the game's code there; no helper change, no new entry lists.

**The manual, proofread** (branch `claude/manual-proofreading`, issues #1837 to #1847)

- **Docs**: *One-time setup* has the backup before the first double-click, and *Updating* what to do about maps of your own before the new
  version starts. *Where your saves are* says which rows hold with a data folder. RECOMPILED names the program on Linux too, and the area
  editor's first map asks for a save of the game it is for. RAVAGER tells the party transfer in the order it happens, with the choice when the
  roster has characters of the same names. F9 chooses the newest save, a quick save or an autosave. Shapeshift's rules open with whom they
  are for. Spoiler lines stand before the Loader's pictures and the arena's table.
- **Docs**: the Loader's page still said that a game started with no Loader window has no named saves. Its table had *Travel time* in the
  wrong section, and its picture of the Options tab had no *Show FPS* (`docs/options.png` retaken).

**The weekly docs review** (branch `claude/docs-review-2026-12-27`, [report](reports/docs-review-2026-12-27.md))

- **Docs**: the patch notes have the main bugs of the games that 3.0.1 mends. The Trustee's and the arena's script sizes are measured again, and
  `idlewhole.py` has its row in the module map. `docs/wide-creation-sl.png` is on the list of pictures to retake.
- **Dev**: `test_doclinks` fails when a module has no row in the map.

**Wrong lines in the manual** (branch `claude/manual-wrong-lines`, found by reading the manual as a new player)

- **Docs**: fifteen lines were wrong or broken, and each was checked against the code before it was changed. The player's guide let a party
  shoot at a foe in the dark from midnight to 03:00, didn't say where the difficulty setting is, and promised no places or people past the
  arena while it names a few. The examples of the dice log are lines that it writes. A thief alone reaches 28th level in Wake, not 30th. The
  Loader's page sent readers to Magic for what each spell does, which isn't there: a right-click in the USE screen tells it. The area editor's
  first map is one list of six steps again, and Pehtucl's ring has one place, since the Isles have no switch.
- **Docs**: Characters names two rules where a party is made: only a druid or a Healer cures poison or casts Raise Dead, and the spell never
  works on an elf (Shattered Lands 0x7AEDC, Wake 0x66F26). They stood only in the player's guide.

**More slips, and four wrong words on screen and in the log** (branch `claude/playtest-words-two`, the playtests' finds)

- **Fixed: the dice log's healing at rest** (both games): with several cures cast before a rest, everybody's healing carried
  the name of the last one. Now each member's line names the spells cast on them ("from Cure Serious Wounds and Cure Light Wounds").
- **Fixed: "JohnBoy gives Feebleminded to Morg"** (both games' log) as Morg read Matthias's tome: an effect a script puts on
  somebody is no longer put down to the first member. The line is "Feebleminded on Morg".
- **Fixed: the Veiled Alliance's healing font** told a living drinker "Cannot raise" as it healed them: its script cast Raise
  Dead on everybody. Now only on the dead (Wake of the Ravager's alone).
- **Fixed: two members feebleminded side by side** (both games): the words under their portraits ran together. They read "Feeble"
  there now; the Effects screen's own line has the whole word.
- **Fixed: the game's text** (Wake of the Ravager): 18 slips more in the talk ("You're armor's done", "Its a pleasure", "any of my
  desert"), and two item names: Helmine's "StalkerCloak" is the Stalker Cloak, "Garvinalia" is Gavinalia as in the talk.
- **Dev**: `dicelog._no_giver`, `_rest_cures`; the patches `status_feeble` (71DBBh; 7A457h and 7A422h in the sequel), so Dark Sun
  Recompiled must be built again; DSCLOG and DSCLOG2 are as they were. `ravscripts`' `font_raise`; `ravager.ITEM_NAME_SLIPS`.
  Log: 2026-12-27-more-slips-and-wrong-words.md.

**Names, slips and the log's words** (branch `claude/playtest-names-and-words`, the playtests' finds, both games)

- **Fixed**: Wake's Journal gave some people two names or another's: Sirah was "Sirah / miner", Gripnens and Kalaobuta were someone else.
  Each is named now, and Tyr's passers-by are `Citizen of Tyr`. All shared portraits of both games were gone through.
- **Fixed: the game's text**: 101 slips more, 87 in Wake and 14 in Shattered Lands: misspellings, names spelled two ways, small letters after
  a full stop, doubled words, and sentences printed with no space between them. Dialects and the psurlons' hiss stay.
- **Changed**: the dice log says "already at full health" for a rest that heals nothing and "was 8/26" when the most hit points change,
  and a name the game made with a space at its end is written without it.
- **Dev**: `text_repairs` takes two fixes in one command. The names' test fails when a face of two names speaks and no one is given.

## Pull request #1206 ([merged 2026-12-26](https://github.com/daaki85/darksun-obsidian-edition/pull/1206))

Obsidian Edition 3.0.0 ([release notes](release-notes/v3.0.0.md)). It was to be 2.22.0 until 26 December 2026: branches, issues, logs
and reports from before then call it so. The new number is for the new places to play, and because both games are now needed.

**The Loader's title** (both games, issue #1799)

- **Fixed**: the window said Shattered Lands while Wake of the Ravager was built and started. Its title now names the game being
  started or followed, and none before one is started or after it has closed.

**The Journal's names** (Shattered Lands)

- **Fixed**: Papan was "Someone" in the Journal, and an area without a name of its own was a number: White Sands was "Area 0Ah".
  It has the world map's name of the place now.

**The wide item box lists what an item does** (both games on Dark Sun Recompiled 0.3.0, branch `claude/item-powers-listed`, Daaki's ask)

- **New**: under the value, the damage and the rest, the box says what the item adds to saving throws ("+1, or +4 against fire") and ability
  scores, the AC of a ring or cloak of protection, the spell it casts on a hit, when used or while worn and what that does, a robe's extra
  Shapeshift or wizard spells, movement and light. **Dev**: `itempowers.py`, sent after the item rows (`PWR1`); an older program
  leaves it out. `tests/test_itempowers.py`; `tests/test_item_sweep.py` goes through every item of both games, and those a party brings over,
  and fails on one with a power, saving throw, ability score or class extra that its box leaves out.
  Compared row by row with an independent list (#1804). A *Shattered Lands* spell scroll's text no longer says that reading it casts the spell: it teaches it.
- **Fixed**: an area's item called "Chill Arrows" or "Grappling hook" gets its own powers in the box, whatever its name (#1810); two rings of
  protection say that only the better one counts (#1812); the Veiled Robe and the Dusk Robe, that the extra spell comes only at levels the
  wearer can cast (#1811); *Wake of the Ravager*'s Fine Bow has its +1 to hit (#1809), and invisibility its +4 on saving throws (#1813).

**Draj's side stories, after a play-through** (Shattered Lands, branch `claude/draj-play-notes`)

- **Changed**: Citlali can be asked about her silk's price again after House Voyan, and about House Tsalaxa's stores in the same words each time.
  Ular Lael isn't asked twice why the boy smells of blood.

**The checks share the tests out** (both games, branch `claude/faster-checks`)

- **Dev**: a pull request's tests ran one after another, 34 minutes with both games' files. Three machines now share the test
  files, each a file a core (`.github/scripts/run_tests.py`), and `game-files` adds them up: it fails when a file ran in none of
  them, or when more than two tests were skipped. The Windows tests run a file a core too.

**F9, then F1** (both games, branch `claude/quick-load-row`)

- **Fixed**: F1 pressed right after F9 could open the SAVE window still on the QUICK page, or on the quick save's row of the player's
  own page: a name and Return then wrote over a save the player hadn't picked. The window now always opens on the page and the row it
  was left on. The helpers keep both themselves (`PAGE_KEEP`, in their tails) where the Loader did it a moment later from outside.

**Draj notices race and class** (Shattered Lands, branch `claude/draj-race-class-talks`). **New: City of Draj**: people react to the
race of the one who talks to them, and to a class the player brings up. An elf pays the street guards 50 ceramic, a half-giant is waved on, a mul can
bluff the pen's guards, a psionicist can talk the party into the pyramid by day, a preserver is led in by night, and a thief can open the
chained slaves' lock. Twelve more have new words. Who and why: [DRAJ.md](obsidian-edition/areas/sl/DRAJ.md#who-notices-race-and-class).
**Dev**: `test_draj_race_class.py` walks every road of them.
**Fixed** (Codex's review of it, issues #1769 to #1775): Pehtucl gives no money back for a lock a thief opened; the serf and Ylakez can still
be asked about the crops and the sick man on a second visit; everybody can ask Xicotencatl what his cart is for, and he shows the way to the
Alliance after the basin has stopped, too; with a captive killed nobody offers to fetch the others, at the south gate or from Izel and Pehtucl.
Six lines say it more plainly.

**The House Guard holds his spear** (both games, Daaki's ask)

- **Fixed**: the shaft ran behind an open hand. From the front and the side it lies in front of his arm now, in the same place, and his fingers
  close over it, standing, walking, striking and when a doppelganger drops his shape. Only colours changed (`art/grey-isles/README.md`).
- **Fixed**: he jumped aside in a blow, up to 7 dots, as the spear made his picture wider on one side. He stands where the game's own body does
  (`isles.BEARERS`, the flag 40h).
- **Fixed**: the foot of a slanted spear stayed behind as its bearer shifted their weight, standing (`idlepeople.shafts`).
- **Dev**: `playtest/walkfilm.py` films every walk and blow of a fight's foes side by side with another build's.

**Six more hold their weapons** (both games, Daaki's ask): Cipac, the Silt Runner with a spear, the Runner Leader, the Shaman, the Druid and the
Tsalaxa Captain.

- **Fixed**: in the frames where the spear, staff, sword or axe ran behind the arm or beside the hand, it lies in front of the arm, in the same
  place, and goes through the fist. Only colours changed. Where a closed fist lay on it already, the older frame stays; the two plain shafts got grain.
- **Fixed**: their bodies jumped aside in a blow, by up to 8 dots, as the guard's did (`isles.BEARERS`).

**The Wyrm Silk Robe is a robe, and Ular's Collar no longer rolls** (branch `claude/silk-robe-chest`). **New: City of Draj**: the robe is worn on
the chest, by preservers, psionicists and druids, as the other two robes: AC 2 better, +1 on every save, Resist Fire, and one more change of shape a
day for a druid. It was a cloak with Resist Fire alone. The collar gives DEX +3 while worn. It put Cat's Grace on its wearer, which rolled anew each
time it was put on. In *Wake of the Ravager* a collar taken off and put on again gave DEX 25 to anybody: the game takes
neck items for a stack, and wrote the number of the item's power over its charges, here the 3. They no longer stack (`ravager.single`). A necklace already worn there in a saved game gets back the charges it had when new (`ravgear.lost_charges`, #1802): how many were left isn't known. **Dev**: a layout's item can have the type `robe` (`areaitems.LOADER_TYPES`), and the powers 250 to 255 add to an ability score. Both helpers
give no wizard slot for a robe +2 with a power of its own (DSCLOG's `PROBE_SLOTS`, DSCLOG2's `VEILED_SLOT`); `robes.changes` adds the change of
shape. The dice log names the robe a save's +1 comes from by the item's own name.

**Stolen silk** (Shattered Lands, branch `claude/draj-story-silk`). **New: City of Draj**: Citlali sells silk in the market, and House Tsalaxa
sells hers for half. Prove it and fight beside her at night, sell your silence to Ydris, take money from both, or tell the templars. 5,000 XP and,
from her, the Wyrm Silk Robe (what it does now is above). The market's stalls are called "Stand" in the Look box, not "Lever". [DRAJ.md](obsidian-edition/areas/sl/DRAJ.md#stolen-silk).
**Dev**: `test_draj_silk.py` walks every state of the story.

**The wizard who can't** (Shattered Lands, branch `claude/draj-story-chimali`). **New: City of Draj**: once the sickness has stopped, Chimali wants guards
for a night in the hemp fields, a new map (50) outside the wall. The party judges the man she tests there, and can keep the secret it finds out or
help her with it. 5,000 XP and, from her, a Ring of Protection +2. [DRAJ.md](obsidian-edition/areas/sl/DRAJ.md#the-wizard-who-cant).
**Dev**: `test_draj_chimali.py` walks every state of the story.

**The white jaguar** (Shattered Lands, branch `claude/draj-story-jaguar`). **New: City of Draj**: Ular Lael sleeps in an open cell of the old slave
pens, and hunts a white jaguar in the hemp fields after dark. Help her catch it, with her bait or without, talk her out of it, or stand in her way.
Nobody has to die. 5,000 XP and Ular's Collar (what it does now is above). [DRAJ.md](obsidian-edition/areas/sl/DRAJ.md#the-white-jaguar).
**Dev**: `test_draj_jaguar.py` walks every state of the story.

**Draj's three side stories, mended before the release** (Shattered Lands, branch `claude/alagorn-draj-items`, issues #1779 to #1792)

- **New**: Alagorn knows the stories' three items. The Wyrm Silk Robe and Ular's Collar each have a story of their own, and Chimali's ring is a
  Ring of Protection like any other.
- **Fixed**: Citlali gives 900 ceramic when she is warned after House Tsalaxa paid for the hem. The tunnel brings 5,000 experience once, also
  when Ydris bricks it up over the bodies and opens it again for the news of his brother.
- **Fixed**: the Journal says how far Stolen silk and The Green Test have come (`Quest.stages`), and closes Stolen silk only when the bodies lie at
  House Tsalaxa's door or the party has said no to that. A test cut short by the end of the Veiled Alliance is told as the party saw it.
- **Fixed**: Ular can be asked for the collar she promised, and about the next hunt, after the party let the jaguar out of its cage. Chimali can
  be told about the traitor whatever became of her secret, and who told the templars is settled when the test begins. Cocoton has more to say
  than goodbye once he has healed the party.
- Two of the issues can't happen in play and stay as they are (#1789, #1790). What was seen: [the log](playtest/logs/2026-12-26-draj-stories-mended.md).

**Beasts and people move while they stand** (both games on Dark Sun Recompiled, branch `claude/idle-animations`, Daaki's ask)

- **New**: on Dark Sun Recompiled a wyvern keeps its wings going where it stands, a mastyrial works its pincers, a jaguar swings its tail,
  and most people breathe, the party with them, whatever they wear and hold. Skeletons, golems and the like stand still.
  **A** stops and starts it with the rest of the game's animations. DOSBox and DOSBox-X show the figures as they were, and a game saved
  on one program can be played on in the other.
- **Smoother** (Daaki's ask): in Dark Sun Recompiled's wide view each drawing of a standing figure slides into the next, a person's breath takes
  about two seconds, the wyvern beats its wings in 12 drawings instead of 4 (9 or 10 in Wake) and the jaguar's tail swings in a wave.
- **Fixed** (every program): a game could stop for good when the Loader dressed a member of the party just as the game loaded that picture,
  most likely as a save loaded: the picture came without its end. The new picture now goes beside the old one in the copy, and the file's index
  names it only while the game isn't loading it, as the game looks there twice for one picture (`gff.CopyIndex`, `loadgate.py`; #1710).
- **Fixed: Wake of the Ravager** (every program): the Beasthead Giants and Ptar's Friend who share picture 1412 were not there to see: Wake
  draws no picture over 37,600 bytes, and theirs, redrawn, had 42,154. The frames nobody ever sees are left out of such a picture now
  (`picturelimit.py`), and nothing the Loader writes is over either game's limit (Shattered Lands': 60,000).
- **Mended before the release**, from Codex's two reviews: the wyvern hovers level from the side too; the jaguar's tail comes up bit by bit;
  eyes, teeth, belts, feelers, and what the party holds stay whole as they breathe; who is on the map's edge moves, on the wide view too; nobody
  begins a walk on the wrong foot or stands still after a fight (#1709 to #1722, #1739 to #1741, #1743).
- **Mended before the release**, from Codex's look at the finished build: a tohr-kreen's feelers no longer come loose from the head as it looks
  about. Every standing figure of both games was looked through for more of it, and 46 pictures had some: Kalkin's plume, elves' ears, the
  mace that hangs from a gladiator's hand, and in the party's hands the head of a cahulaks (`idlewhole.py`; #1739).
- **Dev**: `idle.py` (the scripts and the new frames), `idlebreath.py` (a person's breath), the step routine written anew in its own place (`playtest/idle`), the party's
  frames in `sprites.py`, and the druid's beasts in the scripts the copy gives them (`beastforms.shown`)
  ([how it works](obsidian-edition/DEVELOPMENT-GRAPHICS.md#figures-that-move-while-they-stand)).

**SPELLS LEFT goes down with the cast** (both games on Dark Sun Recompiled, branch `claude/spells-left-at-once`)

- After a spell cast in the USE window, its number stayed at the old count until the page was changed. The window paints the line once, about 10
  ms after the cast; the Loader wrote it at its next quarter second. The Loader's fast thread now writes the new number within a ms or two.

**People and crowds that don't move as one** (both games on Dark Sun Recompiled, branch `claude/more-idle-movements`)

- **New**: besides breathing, a person who stands looks about, bows the head and shifts their weight, what they hold with them, and what
  comes next is left to chance: guards who all have one picture no longer breathe in step. Townspeople, traders and captives rest longer
  between two breaths, and giants breathe slower. The silt spawn's arms writhe, the soldier kank's feelers and jaws work, the giant spider's
  palps and hind part move, the Sand Howler's eyes blink by turns, the verini's tail sways and the mind flayer's tentacles stir.
- **Mended before the release**: two of the party who stand on one spot no longer change who is in front as they breathe (Daaki). Whoever
  moves where they stand keeps their place among the figures drawn.
- **Mended before the release**: a staff or a spear stays whole down to its foot as its bearer shifts their weight. The Silt Runner's and the
  House Guard's had dots left behind or doubled under the hand. The shift is drawn anew in 94 pictures of both games, by a dot or two in most.
  The tips of the Shaman's feathers and of the Jaguar Warrior's ear no longer stay up as they nod.
- **Fixed**: a figure whose script grew past 256 steps stood still without a word; it gets fewer movements now, and a test finds one left out.
- **Room**: the movements are fewer where the picture would be too large for the sequel to draw: some of the Beasthead
  Giants, Melantha and the party's half-giants breathe and look one way.
- **Dev**: `idlepeople.py`, `idlerounds.py`, `idlecrowds.py` ([how it works](obsidian-edition/DEVELOPMENT-GRAPHICS.md#what-comes-next-is-left-to-chance));
  the step routine takes a jump whose goal is left to chance.

**Leaving an area with somebody in mid-stride** (Shattered Lands, every program, branch `claude/council-hall-freeze`)

- **Fixed: the game**: it could stand still for good at PLEASE WAIT as the party left an area while a follower or anyone else was in mid-stride. The
  game's own routine loses its place there, and the numbers of our scripts for figures that move while they stand made it matter
  (seen on Dark Sun Recompiled, before any release had them). The save files are not touched by it. The sequel has a test of its own
  (`leave_in_stride`, [how](obsidian-edition/DEVELOPMENT-GRAPHICS.md#figures-that-move-while-they-stand), [played](playtest/logs/2026-12-26-leave-in-stride.md)).

**Creatures that move in a way of their own** (both games on Dark Sun Recompiled, branch `claude/creature-idle-movements`)

- **New**: where a person's breath doesn't suit the body, a creature has a movement of its own while it stands: the screamer beetle's jaws
  click, the wall-walker's sting curls, the floater hovers, the erdlu turns and pecks, the braxat's chest lifts its shell whole, the giant snake sways
  and tastes the air, Rybochka pulses, foam runs along the greater water elemental's lip, and the fire elementals burn. The yuan-ti's
  lower coils lie still as it breathes.
- **Dev**: `idlebeasts.py` ([how it works](obsidian-edition/DEVELOPMENT-GRAPHICS.md#creatures-with-a-movement-of-their-own)).

**An archer under Computer Control no longer stops the fight** (both games, branch `claude/archer-keeps-turn`)

- **Fixed: DSCLOG**: with fewer arrows left than shots due, some of them made already, a party member under Computer Control kept its
  turn for ever: it took the bow again and again and never shot. Its turn now ends there, as the game has it. Only the empty quiver
  was mended before (2026-12-23). A member you play yourself still keeps the turn, to ready more arrows, walk or end it.
- **Fixed: DSCLOG** (#1686, from Codex's review): an archer whose first target fell shoots at the next with every arrow and shot left. The
  game's own cut counted the shots already made against the arrows left, so with two shots, two arrows and two foes the second was never shot.
- **Fixed: the Loader** (both games): a round whose initiative rolls come slowly, as in a crowded fight on a busy computer, has one heading in the
  combat log and its whole order. Each foe's roll had a "ROUND 6" of its own (seen in Shapeshift's film, on Recompiled).
- **Fixed: the Loader**: the dice log tells a mastyrial's 3 HP a round apart from a hit in the same moment: an arrow for 3 was "none of the 3 damage".

**The druid's Shapeshift** (both games, branch `claude/druid-shapeshift`, Daaki's ask)

- **New: Shapeshift**, a green button on a druid's USE screen in a fight: a wyvern from 7th level, a mastyrial from 12th, in Wake of the
  Ravager a fire drake from 17th. Three changes a day, each taking the turn and healing 10 to 60% of the druid's wounds, and
  again on changing back ([the rules](obsidian-edition/CHARACTERS.md#shapeshift)). Icons drawn by Codex (#1658).
- **New: the change is seen** (branch `claude/shapeshift-change-seen`): the druid crouches, dust coils up and the beast grows out of it, and
  the same backwards on changing back. Every druid's figure has its own frames for each beast (`shapeanim.py`).
- **Fixed: the Loader** (both games, found on the way): a save made without the mod's figures, loaded with them, had the party stand
  up to 25 pixels too low for a quarter of a second as the map came up. Their places are now put right behind the loading picture.
- **Dev**: `shapeshift.py`, `beastforms.py`, `druidicons.py` and the helpers' `SHAPESHIFT` section ([how it
  works](obsidian-edition/DEVELOPMENT-KITS.md#how-a-druid-becomes-a-beast)). Codex's findings #1661 to #1670, #1672 to #1674 and #1677 fixed on the way.
  A changed druid under Computer Control cast its own spells, found in play: it casts none now (`CT_NEAR_NONE`).
  In Wake a crushing weapon of +3 hurt a mastyrial (#1693): none does now, whatever its magic (`resist_class_magic`).

**The druid kits for Shapeshift, and the Shapeshifter in the Wanderer's place** (both games, branch `claude/druid-kits`)

- **New: the Shapeshifter** (druid), from *The Complete Druid's Handbook*: a jaguar from 2nd level, six changes of shape a day, each free once a
  round, and from the 4th a save against spells or stuck until the fight ends. It takes the Wanderer's place and number, so a Wanderer in an older
  save is a Shapeshifter: no resistance to fire and cold any more, and no worse AC.
- **Changed: the other five druid kits** each gain and lose something as a beast ([the Kits page](obsidian-edition/KITS.md#druid-kits)).
- **Dev**: `shapekits.py`, what Shapeshift's rules make of each druid kit. The Wanderer's rules out of both helpers: 80 bytes of DSCLOG's segment and 64
  of DSCLOG2's back, and a site free in each (`FREE_SITE`; 102).

**Room in both helpers for the druid's Shapeshift** (both games, branch `claude/shapeshift-helper-room`)

- **Dev**: `KIT_FORBIDS_ONE` (both), `NS_SETUP` (DSCLOG) and `SCROLL_LEARN` (DSCLOG2) run from the tails, unchanged in what
  they do. DSCLOG's segment has 1,040 bytes past its margin (0 before), DSCLOG2's 912 (112 before), for 2 and 4 paragraphs of
  upper memory. DSCLOG's tail code calls a routine of the segment through the new macro `SEG_NEAR`. No hook number taken.

**The Loader tells a new player what to do** (both games, branch `claude/loader-start-here`, Daaki's choice)

- **New**: until a game runs, a **Start here** panel takes the place of the four empty character cards: which button to press,
  whether both games are found, what runs them, what each tab is for and the keys to know.
- **Changed**: the Options tab opens with **What runs the game** (Dark Sun Recompiled, DOSBox-X or DOSBox 0.74), which was inside
  the DOSBox section; that section keeps the speed, the picture and the music. The sections' text sits on one even background.
- **Fixed**: on Windows the Loader's window isn't titled "Not Responding", or left half drawn, while it makes the game's files;
  and while Dark Sun Recompiled asks whether to build the game, the status line says to press Build it (it read "Could not find
  DOSBox guest RAM").
- **Fixed**: a closed game could leave neither its line in the dice log nor, after an error, a crash report; and for a minute
  after its first build on Dark Sun Recompiled the Loader still said that the closed game was starting; and a game's lettering
  that couldn't be read made the Loader say that the running game wasn't started (#1699).
- **Fixed**: the Loader's window closed while it gets a start ready, or **Build both**'s second build, no longer lets the
  program come up without it, whatever runs the game and up to its last step (#1737, #1738), and
  one closed under a message of its start no longer leaves an error in `loader.log`.
- **Dev**: `startpanel.py`; `docs/options.png` retaken.

**The Loader's window comes up before the game is made ready** (both games, branch `claude/loader-review`, a review of the Loader for 3.0.0)

- **Fixed**: a start from Dark Sun Recompiled's start screen showed nothing at all until the game's files were ready (18 seconds on a
  first start, with the new maps), and never said why a start had failed. The Loader's window now opens first, says it is getting
  the files ready, and shows what went wrong.
- **Fixed**: a Play button's wait no longer reads "Not connected"; a game closed reads "the game has closed", not a memory address;
  a fault the Loader didn't foresee is told in a box; maps left out because a game file is damaged fill one line, not nineteen.
- **Fixed**: on a small screen (a 7-inch handheld's 1280x720 or 1280x800) the window fits, where its edges were off the screen; the
  dice log's "Readable layout" isn't cut off any more; Recompiled's line on the Options tab follows the engine chosen.
- **Dev**: `viewer.run` starts the game itself (`_start_first`); `tests/test_start_window.py`.

**Both games are needed** (both games, branch `claude/require-both-games`, Daaki's ask; with Recompiled's half, same branch name)

- **Changed**: the mod starts only with Shattered Lands and Wake of the Ravager both on the computer, whichever one is played, as it
  takes pictures from the files of both. The Loader looks beside the game and in GOG's and Steam's usual folders; a game it can't
  find is asked for before the start, and its folder remembered. GOG's, Steam's and the original disc's copies all count. With none
  chosen nothing is started or changed, saves included.
- **New**: Steam's folders are found without asking.
- **Fixed**: Wake of the Ravager takes Shattered Lands' pictures from a copy that has no `DOSBOX` folder too.
- **Dev**: `bothgames.py`, `askwindow.py` ([INTERNALS](obsidian-edition/DEVELOPMENT-INTERNALS.md#both-games-needed)).

**Saves guarded where the outside review of 2026-12-26 found gaps** (both games, branch `claude/loader-save-guards`)

- **Fixed**: two Loader folders, an old version's and a new one's, could run one game at the same time and write over each
  other's saves. A lock beside the saves now stops the second (`folderlock.py`). Loaders before 3.0.0 don't know it.
- **Fixed**: after an area test cut short, the Loader wrote to any path its list named. It writes save files alone now, in the
  games' own folders, and finds a game moved since the test. A bad date no longer stops it half way.
- **Fixed**: that recovery never writes to another copy of the game that shares a save with the tested one (#1696), or to
  one another Loader is playing, wherever the saves go now (#1694). A test in RecompLauncher's folder leaves the game folder's saves alone.
  Another copy at the tested game's old place is left alone too (#1703): the message says where your saves are.
- **Fixed**: the lock counts when its file alone is read-only (#1695). One that can't be read at all stops the start and
  names the file to delete if no other Loader is open (#1704).
- **Fixed**: a save's permissions are kept when the Loader writes it, a slot that is a link stays one, and the folder is
  flushed to the disk too (`gff.write_atomic`, `write_save`).
- **Fixed**: a save is copied to Named saves only once the game has finished it, and one with a very long name is no longer left out.
- **Fixed**: a folder's name with a quote mark or a line break is refused rather than written into DOSBox's settings, and a
  damaged picture can't ask for gigabytes of memory.
- **Fixed**: on Windows, Wake of the Ravager in a folder that can't be written left the Loader hanging without a word. It says
  what is wrong now (`files.temporary_beside`, for settings.json and the memory search too).
- **Fixed**: an area test's ordinary end puts the saves back as carefully as a later start does: only in the folders it
  marked as the test began, `cloud_saves` by its own mark (#1724, #1725). What the test saved moves to `made-in-test`.
- **Fixed**: a slot that is a link is written only where it led before the test, with that folder locked too (#1726).
- **Fixed**: an area test starts only once the saves are copied to the disk. With no room for them it played on without.
- **Fixed**: saves an area test kept before the folders had marks (in no release) are laid out by name for the player instead
  of being put back: nothing tells whose the folder's saves are now (#1727).
- **Fixed**: a game whose saves can be changed is not started where no lock can be made. The message says what to do (#1728).
- **Changed**: no named copy is written over or deleted any more. When a slot is saved over, its old copy moves to
  `Earlier saves` in the Named saves folder, with its date in its name, and what **Put a save in a slot** replaces goes
  there too. The Loader used to replace the slot's copy, and lost a save where it was wrong about whose or how old one was:
  a backup unpacked with today's date (#1749), another copy of the game (#1746, #1747), another mod folder's area
  test (#1748), a second window (#1757), a save stopped half way (#1750).
- **Fixed**: a save made in the moment the Loader waits to try a refused replacement again is no longer written over (#1745).
- **Fixed**: a save that isn't whole yet is not copied to the saves' own folder (#1750), nor one beside a newer
  one spelt in small letters (#1759). The party transfer's question copies nothing (#1753), and the transfer stops if the roster changed since.
- **Fixed**: an area test whose list of saves is held open by another program ends all the same (#1754). A list with one figure
  wrong is not used (#1755), and a disk that says it couldn't write a folder stops the test (#1761).
- **Fixed**: the sequel's roster is kept before every party transfer that goes through, each time under a new name
  (`CHARSAVE.GFF.BAK`, `.BAK-2` and on). It was kept once, even by a transfer that was then refused for want of places.
- **Fixed**: a disk or a shared drive that fails for a moment is never taken for "no save there": the start, the copy, the
  quick save or the area test waits or stops instead. Saves on a drive whose clock is wrong are copied only once finished.
- **Fixed**: an area test reads its copies back before it starts. It doesn't start on a slot that is one file with another
  save, or that leads to a drive that is away. Nor does it start on saves another copy of the mod's test left there: each
  start says where the player's own are.
- **Fixed**: a quick save that failed, or was cut off, is no longer opened by F9, nor does the next F5 write over a good one
  for it. The player is told where the game doesn't finish one. In the sequel its map limits are looked at too.
- **Fixed**: one damaged copy among those an area test kept no longer hides the others: they are laid out by name.
- **Added**: the Loader's status line says when a save couldn't be copied to Named saves, and why.
- **Fixed**: a save deleted in Dark Sun Recompiled 0.3.0 stays deleted when the game's folder was copied or moved (its note
  has the save's checksum now), and a note that can't be read brings the save back rather than losing it.
- **Fixed**: a save put in a slot the game is writing at that moment waits for it, and the numbers of the player's own maps
  are never given anew when their file can't be read: the start says so.
- **Fixed**: quick saves dated wrong (made while the clock was wrong, on another system or computer) no longer make F5 go over the newest
  or F9 open an old one: the order they were made in is kept beside them, in `quick-saves.json`.
- **Fixed**: one quick save slot that can't be written no longer stops F5: it takes the next one. The log says what to check.
- **Fixed**: "Quick save" is said only of a save that is there. F5 as YOU HAVE BEEN WAYLAID! came up was told as saved, and nothing was.
- **Fixed**: F5 and then F2 at once could save the game loaded there under the old one's name, and F9 and then F1 could open the LOAD window
  over the SAVE window. A window that opens first takes the request back now.
- **Fixed**: on a slow drive some saves were not copied to the saves' own folder, nor given back after an area test. Each has its own wait now, and the
  start names any it couldn't copy because another program was changing it.
- **Fixed**: a linked slot's save was copied to Named saves during another game's area test, and an area test stopped as it began could leave a mark
  that kept saves from being copied. A test's end no longer goes by a second look at the folder, and what a linked slot led to gets its save back too.
- **Fixed**: an area test and a party transfer wait for a save the game is just writing. A save isn't put in a slot that leads to a drive that is off.
- **Changed**: F5, F9 and the autosaves are off, and the log says so, in a game whose saves folder the Loader can't tell: one started by an
  older Loader or by hand. The Loader went by the folder on the Options tab, and with two copies of a game, or an old and a new mod folder, F5
  could write over all five quick saves. F1 and F2 work as always.
- **Fixed**: one failed look at a quick save, or at the note of their order, no longer makes an old one count as the newest. The order goes along
  when the saves get a folder of their own (RecompLauncher's), and when the Loader makes the sequel's saves wider.
- **Fixed**: a damaged note of the quick saves' order no longer lets F5 write over the save just made (#1808). The Loader goes on with the
  order it knows. If it knows none, F5 fills free slots only and says what to do.
- **Fixed**: Put a save in a slot waits until the file you pick is finished, or says that it is still being written (#1807). One in a synced
  folder could go in as part of one save and part of another.
- **Fixed**: a save copied to RecompLauncher's folder, or from GOG's `cloud_saves`, while a sync had stopped in the middle of writing it stayed
  half old and half new for good (#1814). The next start that finds the file changed copies it again and keeps the first copy beside it as
  `NAME.BAK`. A copy you have saved over stays, and the Loader names the other once.
- **Fixed**: putting a save in a slot that is a link to a file in Earlier saves keeps a copy of what was there first (#1805).
- **Fixed**: F5 or F9 pressed while the game was writing a save, or in the first three seconds after a load, did nothing and said nothing. In
  Wake of the Ravager such an F5 switched the sound effects off. Both keys wait now and are done after it. With the Loader closed while you
  play on, they are the game's own again in Shattered Lands too.
- **Fixed**: a quick save whose file is away for a moment, as a synced folder writes it anew, no longer counts as the newest one.
- **Fixed**: one quick save that fails after another no longer takes a good one each time, nor do saves that the game writes to another folder.
- **Fixed**: an autosave that a window came before is made once the map is back. One due as you loaded a game is no longer made of that game.
- **Fixed**: saves made in an area test, also one of another copy of the mod, are no longer copied to RecompLauncher's saves folder as
  yours. The Loader says which it left out. An area test stopped just as it began is known to other copies of the mod too.
- **Fixed**: if your saves from before an area test can't be put back, the game doesn't start until they are, and the Loader says how to
  go on without them. Putting a save in a slot, or taking a party across, is refused while an area test has those saves.
- **Fixed**: a save you put in `from-before` yourself stays there, and one that was cut off is named, with what to do.
- **Fixed**: the numbers your saves know your own maps by, and the items of a party taken to the sequel, come along when the saves get a folder of
  their own.
- **Fixed**: with two folders of the mod on one Wake of the Ravager, a party taken across in one had money bags for its items in the other. Each
  now has the items of both. If a character or save has items whose file is missing, the Loader names it as the game starts.
- **Fixed**: with RecompLauncher, taking a party across put a file in the sequel's own folder, and failed if that folder is read-only.
- **Fixed**: RecompLauncher's first start of GOG's Shattered Lands copied an old save from the game folder and left out the newer one in
  `cloud_saves`. It copies the newer now, and names the other.
- **Fixed**: a save copied to RecompLauncher's folder could have another person in the place of one on your own maps, if another folder of
  the mod had numbered them in another way. The Loader names such saves.
- **Fixed**: putting a save in a slot in RecompLauncher's folder no longer keeps another copy's area test save as yours.
- **Fixed**: the items a party transfer made are kept beside the sequel's saves too, so a new version of the Loader has
  them. A start that can't read them stops; it used to leave them out, that time and every later one. Where they are
  gone, the next transfer says whose they were and asks first.
- **Fixed**: an area test's saves don't replace the player's named copies. Putting a save in a slot, or a party in the
  roster, waits for the lock too.
- **Fixed**: the lock holds whatever fails: a game that can't be written down in it keeps other starts out all the same (#1751),
  a folder that can't be listed or a save that can only be written is no longer taken for one nobody can change (#1752), a
  save under the lock file's name is never written over (#1756), and a Loader that closes leaves another's lock alone
  (#1758). The lock file now stays beside the saves, empty ([what a lock promises](obsidian-edition/DEVELOPMENT-INTERNALS.md#what-a-lock-promises)).
- **Fixed**: a lock file that can't be read for a moment is no longer taken for one with no game (#1764); a save that is one
  file with another game's or a kept copy (a hard link) gets a file of its own before the game runs (#1765); the lock is
  taken anew where the mod's folder was replaced (#1766); a file of the player's under the lock's name is never emptied
  (#1767).
- **Fixed**: which folders need a lock is asked again just before the game runs; a game started through a script, such as
  Flatpak's DOSBox-X, counts as running after its Loader closed; one failed lock is no longer taken for a drive without locks;
  a lock file deleted while the game runs is made anew, and tried again where that fails; a slot led into another folder
  while the game runs gets that one's lock; two Loaders at once on a drive without locks no longer both start; a stopped
  start, or a game folder copied with hard links, no longer locks the player out.
- **Fixed**: the start without the Loader's window (`play`) looks after its locks at all times, and tells the player in a box
  where one is lost. A Loader opened again looks after the folders of the game it follows. On a drive without locks, a
  refused Loader leaves the other's words in the lock file. A refusal says which file to move where nobody can tell
  whether the other Loader still runs. A Loader opened again knows its game also where a script starts the emulator, and
  `dicelog` left open doesn't follow a second game that another Loader has. A game folder whose name isn't UTF-8 no longer
  ends `play` as the game starts.
- **Fixed**: a Loader that joins a running game guards the folder that game was started from, not the one on the Options tab,
  also where the lock file there was deleted meanwhile, and says so where it can't tell the folder. It looks for the saves
  where that game has them, also one started from RecompLauncher, or in a DOSBox-X that a script or a link starts: before, a
  quick save could take the newest slot. `dicelog` left open after its game has ended keeps no other Loader out, nor its own
  folder's. A lock
  file that can't be emptied as a Loader closes no longer keeps the others out. The box about a lost lock comes without tkinter too, and the
  second build of Build both is guarded as the first.
- **Fixed**: F5 no longer writes over the newest quick save when a syncing program brings the game's `cloud_saves` folder back
  during play: the Loader looks for the saves where the running game was started to have them, not where they would be now. Where that
  folder has gone since, F5 saves nothing and says so.
- **Fixed**: a save another Loader's game is just writing is no longer copied in part to the saves' own folder for good.
- **Docs**: [whose a save is, and who may change it](obsidian-edition/DEVELOPMENT-INTERNALS.md#whose-a-save-is-and-who-may-change-it).
- **Docs**: Updating says to keep `area-test-saves` and not to run an old Loader beside the new one.

**With two copies of a game, the one being played is used** (both games, #1659, branch `claude/running-game-folder`)

- **Fixed**: with two copies of Wake of the Ravager on a computer and the one not named on the Options tab started, quick saves
  and autosaves picked their slot by the other copy's saves (two quick saves in a row, the second over the first), F9 chose no
  row or the wrong one, and the world map showed the other copy's visited places. The Loader now keeps the folder the game was
  started from (`launch.running_dir`). In Shattered Lands the start itself sets the Options tab's folder, so the
  same could happen only to a Loader opened again, another folder chosen since, with the game still running.

**The Journal names Bakula in the opening talk** (Wake of the Ravager, #1659, branch `claude/running-game-folder`)

- **Fixed**: the Journal names the woman of the opening talk Bakula, as the game does later. It said
  "Kael / Acar's servant" or "Draxan"; talks already written down are put right as well.
- **Dev**: a Wake of the Ravager whose Shattered Lands files can't be read keeps its combat log's letters, the pictures of the
  weapons it gives and its shops' stock for later (`ravgear.HANDED`, `tests/test_wake_alone.py`).

**A fight is over when the only foe left is your own charmed companion** (both games, #1685, branch `claude/charm-ends-with-fight`)

- **Fixed**: with every real foe dead, the fight went on against a party member one of them had charmed, until the charm ran out or the
  party, under Computer Control, had killed its own companion. It ends there now, and the end takes the charm off
  ([how](obsidian-edition/DEVELOPMENT-CONTENT.md#a-fight-against-a-charmed-companion-alone)).

**Stronger jaguars and soldier kanks** (Shattered Lands, #1651, Daaki's ask)

- **Changed**: the parties that reach them had little to fear, so both have about twice the book's hit dice, with the CON, DEX, THAC0,
  saves and experience that go with them. Under Draj's pyramid there are two jaguars, not one: 8th level, 76 hit points (CON 20), DEX 18,
  THAC0 13, 1,400 XP each. The Far Sands' five soldier kanks: 6th level, 51 hit points (CON 18), DEX 16, THAC0 15, 650 XP each. The
  arena's Soldier Kank is as it was.
- **New**: the kanks' bite can paralyse, with a saving throw (the thri-kreen's bite, which both games give that race from 5th level;
  for the soldier kank's poison, Terrors of the Desert p. 56). A jaguar rakes with its hind claws, two blows of 1d4+1.
- **Dev**: a profile in `islesrules` may have three sets of attacks ([played](playtest/logs/2026-12-25-stronger-animals.md)).

**Two names in the Journal** (Shattered Lands, branch `claude/release-2-21-8`, found in the rehearsal)

- **Fixed**: Papan, the arena's new announcer, showed as "Someone" in the Journal and as "Portrait 242" in the dice log; the arena's layout
  names her face now (`"speakers"`). A place heading the Loader had no name for, such as White Sands, said "Area 0Ah"; it takes the world
  map's name of the place now (`journal.region_name`), and so do Shattered Lands' autosaves. The temple beneath Teaquetzl is "The buried temple", as its quests call it.

**The docs read once more before 3.0.0** (branch `claude/docs-review-2026-12-25`). **Docs**: the front page, the patch notes, the features
page and the guide no longer tell how the Isles' and Draj's stories go; travel by the world map, the two braxat's armour class, the room left for
flags in the area editor, updating Dark Sun Recompiled and other facts put right; travel added to the sequel's features, three of its fixes to the
patch notes; five old pictures taken again and two of Shapeshift added ([the report](reports/docs-review-2026-12-25.md)). The front page begins with
[Start here](README.md#start-here): the one download a new player needs, five steps with Windows' warning in its place, the backup, and what to mind
when changing between DOSBox and Dark Sun Recompiled or updating. From issue #1800: updating with an older mod beside the new one,
the engine to choose for DOSBox, both games needed on every page that says what you need, the area editor's first lesson in Wake of the
Ravager and how many counters each game has, the druid's changes a day with each kit, and the Start here panel and the moving figures in
the release notes. **Dev**: the saved numbers the mod's own maps use are no
longer called free, the scripts' sizes are today's, and the second helper's room is told in a table.

**Wyverns move 24** (Shattered Lands, #1675, branch `claude/wyvern-speed`, Daaki's ask)

- **Changed**: every wyvern moves 24, its speed in the air (Monstrous Manual, PDF p. 369), up from 6: Cedrilte's, the Lower
  Castle's and the Curse Ruins'. In a game already begun too. Nothing else about them changed. Wake of the Ravager has none.
- **Dev**: `monsters.MANUAL_MONSTERS` may have an entry that holds whatever the switch says (`always`; [played](playtest/logs/2026-12-26-wyverns-at-24.md)).

**Four small Loader fixes** (both games, #1648, branch `claude/bracket-folders-freeze-report`, issues #1646, #1647 and #1649)

- **Fixed**: Dark Sun Recompiled is found beside the mod in a folder with brackets in its name, such as `Dark Sun [GOG]`.
- **Fixed**: a freeze report names the helper's second block of code as `DSCLOG's tail` (`DSCLOG2's tail` in Wake), not as the game's.
- **Fixed**: a thief's fast talk is coloured in the dice log as other rolls are, good or bad.
- **Fixed**: the area editor, saving the other game's folder, can no longer put back an older setting over one the Loader has just saved.

**A banner when foes cut a trip short** (both games, branch `claude/waylaid-banner`, ElWardoLoco's idea)

- **New**: when foes stop travel by the world map, the game's own banner, as SAVING GAME, says YOU HAVE BEEN WAYLAID! for two
  seconds, just before the fight.
- **Fixed**: a trip now ends when foes near the way in are close enough to see the party. Before, only a fight or a talk ended it.
- **Dev**: `WAY_ROUND` in both helpers shows the Loader's words in that banner before a fight's first round in the area they are for
  (`QuickSave.banner`); `SAVE_REQ` 8000h shows them at once (`QuickSave.notice`).

**No travel over the wall of El's Temple** (Wake of the Ravager, #1650, branch `claude/temple-grounds-travel`, from issue #1631)

- **Fixed**: from inside the temple's walled grounds, travel by the world map took the party straight to Humbleton, past the
  tunnel and the paths through the jungle. It asks for open ground first now, as in Humbleton's tree houses.

**LOAD works for a save in any slot** (both games, branch `claude/load-lit-on-row`)

- **Fixed**: with the first slot empty, the load window opened with LOAD greyed and kept it so when the player chose another slot with
  a save, by a click or the arrow keys. Enter, or a page button and back, was the only way to load it. LOAD now follows the chosen slot
  (DSCLOG's and DSCLOG2's LOAD_PICK). It came in with the pages of saves (Shattered
  Lands since 2.19.2 at least, Wake of the Ravager since 2.20.0).
- **Fixed**: the Down key past the last save stops on a save. With the first slot empty the games' own code stopped there, no slot
  shown as chosen, and LOAD began a broken game (`load_down`).

**No item or talk written over without a word in the area editor, and a kill by its own name** (both games, branch
`claude/editor-and-kill-names`, #1689 to #1692)

- **Fixed**: on Items, Keep item refuses a script key that another item has. It took that item's place before (#1691).
- **Fixed**: Healer asks before it replaces a talk also when another choice, such as Peaceful, came between (#1692).
- **Fixed**: a creature that takes over another's record in the same place is said by its own name when killed (#1690), and one healed
  before its kill was said is no longer logged as killed (#1689).

**The dice log says both kills when one creature takes another's place** (both games, #1688, branch `claude/second-kill-in-one-slot`, issue #1676)

- **Fixed**: a creature killed in the place of one whose own kill still waited for its hit point line got no line of its own, and the
  XP line didn't name it. The party's XP was right.

**The area editor keeps what is half written** (both games, #1660, branch `claude/area-editor-lost-drafts`, issues #1652 to #1657)

- **Fixed**: Hours > New works on a map whose people leave for good, such as Draj's slave pens (#1652).
- **Fixed**: a quest refused for a mistake stays as it was, and a flag put back as the page showed it is saved as such (#1653).
- **Fixed**: a click on Peaceful, Restore stock or another choice no longer drops a talk with an open `when`; it says what is missing (#1654).
- **Fixed**: on Items, a click on another item no longer drops what is in the boxes; it asks for Keep item or New first (#1655).
- **Fixed**: `when` with no test, `spawn` with half a square, `send` without all three numbers and an empty `if` are refused while they
  can still be corrected. Before, their page could not be opened again (#1656, #1657). So is a test in a `when ask` block, whose test
  was lost without a word.

**The area editor asks before it drops what you typed** (both games, branch `claude/editor-drafts-guarded`)

- **Fixed**: New on the Items page cleared an item that wasn't kept yet, without a question (#1698).
- **Fixed**: Apply closed the window over a talk written for a person who had since been made Peaceful, or given another choice, and the talk
  was gone (#1700). It asks now, unless the map has that talk already.
- **Fixed**: Remove, on every page of the Scripts window, and the choices on the Placement page took what was typed since the page opened out of
  Undo's reach. Undo brings it back now as it was typed, and words that can't be read yet are asked about first.
- **Fixed**: Escape and the title bar's X dropped changes in Character sheet, Spells of its own, Creature stats and Two-way doorway without a
  question.

**The area editor's pages stay until every box is used** (both games, branch `claude/editor-names-kept`)

- **Fixed**: a name typed on Quest flags and not added yet went without a word at the next tab (#1705). The page stays now and says which
  button to press. So do Rest (a group with no chance), Visits (a flag for once in the game on people who come every visit),
  Nightfall (a flag or an hour with no lane), First sight (a distance with nothing to do) and This map (another map's flag picked and not used).

**One guard for every page of the area editor's scripts** (both games, branch `claude/editor-one-guard`)

- **Fixed**: words typed in a box that another box had switched off, or picked before a button cleared the page, still went without a word: a
  chance typed while resting is off (#1731), another map's flag picked before Remove or before a change of map (#1732, #1733) and a new hour
  for the night with the last lane taken out (#1734). Every page is now read back through one check, which asks of each box
  whether it makes any difference to the map. The page stays and says which words aren't used.
- **Fixed**: closing asked to discard changes when something was changed and changed back (#1735), or when the map's file names a map that isn't
  there and nothing was typed (#1736). Such a page no longer holds the player on it either.
- **Dev**: `tests/test_areaeditwalk.py` types in every box of every page, alone and in pairs, and leaves by the tabs and by each button.

**Your maps, settings and Journal while a disk or another program gets in the way** (both games, branch `claude/maps-records-kept`)

- **Fixed**: the area editor's copy of an unsaved map was not tried again after a failed write, was put off for as long as you kept painting, and
  could be passed over at the next start when its editor's process number was in use again. It is written at least every ten seconds now, a failure
  is told and tried again, and a lock file beside it says whether its editor still runs.
- **Fixed**: a map saved by another editor while this one asked or saved could be written over unasked. A linked map stays a link, and a
  read-only one is left alone.
- **Fixed**: one failed look at `settings.json` could put new settings in its place, and a damaged one could be put over an earlier
  `settings.json.bad`.
- **Fixed**: with the Journal's file away for a while, or replaced by another computer's, new entries got numbers it had already, and an old
  save then showed another game's lines. They get free numbers now, and the last lines are tried again as the Loader closes.
- **Fixed**: with the Journal's file changed for another while you play (a synced folder, a second Loader), or deleted, the evening's lines ended
  at the first number both had, or showed another game's. A Journal that can't be written, on a full disk say, is told in the log now.
- **Fixed**: with one failed lock a second area editor offered to delete the first one's unsaved copy, and with one failed look a copy wasn't
  offered at all. A map name of 243 letters or more can be saved.
- **Fixed**: one failed listing of the maps' folder left your own maps out of the game without a word, at later starts too.
- **Fixed**: a save or map that another program wrote in the last instant before the Loader put its own there was replaced. The two files change
  places in one step now, and one that came in between goes back or stays beside it under a name the message gives.
- **Fixed**: a file of the new maps' numbers that couldn't be read for a moment was taken for an empty one, and the maps' people and items got
  new numbers that no saved game knew. The start says so instead.
- **Fixed**: talk from one save could show, and be kept, in the Journal of an earlier one, and a new Loader folder could show Wake of the
  Ravager's lines in a Shattered Lands save. Each Loader numbers its entries from a place of its own now, so no two ever share a number.
- **Fixed**: a Journal deleted or replaced after its last entry was not written again. The Loader looks every few seconds, and as it closes.
- **Fixed**: with two Loaders open on a slow drive, or on one without file locks, a change to the settings could be lost. The pockets tried
  in two games at once are both remembered.
- **Fixed**: when one of the game's files couldn't be read as the game started (an antivirus had it, say), the outfits, inventory pictures or
  arrow buttons made from it were left out without a word, at later starts too. The Loader tries again for a moment, says what is missing,
  and makes it at the next start.
- **Fixed**: an unsaved map that can't be drawn no longer hides older ones from the area editor's offer to bring them back.
- **Fixed**: what was said within three seconds of loading a save, or as a new game began, was missing from that game's Journal for good
  (2.21.7 has this too). And a talk that you undid by loading at once, or while the Journal couldn't be written, could stay in it.
- **Fixed**: a save made within seconds of loading, of a new game or of someone joining lacked the last lines in its Journal, and with two saves
  loaded one after the other, the lines of the first could show in the second.
- **Fixed**: Wake of the Ravager never said that the Journal can't be written. Both games say it now, and say when it is written again:
  save your game then, as an earlier save may lack what was new.
- **Fixed**: with a friend's map put beside your own of the same number, giving yours a free number turned its items in your saves into
  others. The numbers go with your map's file now, and of two maps with one number yours is the one that stays in the game.
- **Fixed**: a friend's map that once had the same number as yours could take over the items of your map in your saves.
- **Fixed**: a new map made after the update from 2.21.7, before the first start of the game, could take over the items of your older maps
  in your saves.
- **Fixed**: maps from 2.21.7 with a long talk each held two of the story's numbers, so that after five such maps there was no room for new flags.
  They share one pair now.
- **Fixed**: the area editor stopped at "Invalid quest number" for some maps from 2.21.7. It offers them free numbers now.
- **Fixed**: going back to 2.21.7 and here again could give two items one number, and the map was left out from then on.
- **Fixed**: a map whose area number was taken while you made it couldn't be saved. The area editor offers a free one, and saves a copy in a
  folder of your own whatever its number.
- **Fixed**: one of the mod's own pictures that couldn't be read for a moment, or one failed look at a game folder, left pictures out at later
  starts too.
- **Changed**: the items on the new maps have other numbers, so that items on your own maps from 2.21.7 stay what they were,
  also on a map that has to take another area number. People and things on your own maps have a range of numbers of their own, so that
  neither yours nor the new maps' change with a later release.
- **Changed**: the new maps' quest flags take 47 of a save's numbers in place of 60, and none of the first 17, which 2.21.7 gave to maps of
  your own. Those keep their flags in your saves, and new ones have room. A save made on the Grey Isles or in Draj with a test
  version from before 26 December 2026 has other quest flags set there now.
- **Changed**: the hour a map asks for (**Set at night**, **Set on moonless nights**) has one number for all maps, yours too.
- **Dev**: `python -m dsloader.areanumbers` records new parts of the shipped maps again.
- **Dev**: a file of the game's is read with `files.opened`; `files.unread` hears what couldn't be, and `prepcache.built` records no copy made
  without it. `launch.change_settings` is how a setting is changed.
- **Dev**: tests use a stand-in for the real game folders (`tests/gamefolder.py`) where the code under test writes in them.
- **Dev**: `ownfiles.py` reads, lists and deletes these files (`look.py`'s looks, tried again for a moment); `tests/test_ownfiles.py` and `tests/test_swap.py`.

**A look taken again once the game holds still** (both games, branch `claude/effects-looked-at-again`, #1776)

- **Fixed:** before the Loader changes the game's lists it waits for the game to hold still, and the game goes on meanwhile. What
  was looked at before that wait was not always looked at again after it. A spell landing in the wait could leave two of the same
  effect on somebody (Blur twice), and the second had no end. A fight ending just as a druid's change did could turn the druid back
  twice, with a wrong STR and DEX, and a scroll be rolled for on a defiler who had one by then. In Shattered Lands a champion or
  one of the area's people could be dressed from an old look at the pack, Pehtucl's chest locked again just after its lock gave,
  and the arena's ring given a second time.
- **Dev:** `tests/test_held_again.py` lets the game do each of these in the wait. The other callers of `itemgate.hold` were read:
  they hold first or look again already.

**Travel by the world map** (both games, #1642, branch `claude/world-map-travel`, Daaki's ask; with Recompiled's half, same branch name)

- **New**: click a place the party has been to on the world map, then Travel, and the party goes there by the roads it knows. The
  hours of every stretch pass, each area's random foes may come and stop the trip when they are close enough to see the party, and one line in
  the combat log gives the whole time. The bar says why when a place can't be reached (`travel.py`; Codex's own list of the story's
  holds, #1631, added five).
- **Fixed** (Shattered Lands): the walk from the Messenger Route to the ssurran camp no longer marks Hototo's band as met, so Dagger still
  comes for the drugged slave.
- **Dev**: `SAVE_REQ` in both helpers also runs a script of the Loader's by its number (6 and up; DSCLOG.EXE, DSCLOG2.EXE).

**A caught thief can talk the way out** (both games, #1644, branch `claude/thief-fast-talk`)

- **New**: a thief caught picking a pocket comes up with an excuse and rolls *The Complete Thief's Handbook*'s fast-talking (p. 17): a d20
  at or under CHA, harder with a clever or wise listener. Believed, there is no fight, and the person keeps a hand on the purse as before.
  The Trustee can be talked round too, in his own talk ([fast-talking](obsidian-edition/PLAYER-GUIDE.md#fast-talking), `fasttalk.py`).
- **New**: Swashbucklers and Shadowblades are better at it. Ghetto Fighters are worse with those who keep the law, Wayfinders with
  other dwarves, Poisoners with all but halflings.

**The Journal keeps a speaker's name with the words** (both games, #1645, branch `claude/journal-speaker-names`, issue #1641)

- **Fixed**: in a talk of several people, a name could stand at the foot of a page and its words at the top of the next, under the first
  speaker's name. A name now goes over with its words, and stands again over words that go on from the page before.

**Buttons that light up on the mod's own pages** (#1639, branch `claude/page-button-looks`, Daaki's ask; with Recompiled's half, same branch name)

- **Changed** (both games): in the Journal, the world map, the Keys page and the calendar a button lights up under the pointer, as the games' own
  do, and sinks while the mouse is held on it; so do the Journal's lines. A button acts when the mouse is let go on it, so a press can be taken back.
- **Docs**: the Journal's film in the manual made again on the wide screen, with the buttons lighting up.
- **Dev**: `buttonlook.py`; each button's two looks go to Recompiled after the pages (`pagescreen.packet`), and `Pages.ask` may answer None, which closes the pages.

**Three bugs of Wake of the Ravager's own** (Wake of the Ravager, #1630, branch `claude/wake-shots-and-slips`, ElWardoLoco's finds)

- **Fixed: the game**: an arrow or bolt in flight lies along its path. The routine that picks its picture divided the wrong way round, so a
  shot nearly straight up the screen showed the arrow lying left to right (`shot_facing`).
- **Fixed: the game**: a new half-elf druid and preserver starts at 7/6, not as a 6th-level druid with a 7th's experience and a 1st level
  in no class (`two_class_level_bit`, `two_class_level_shift`).
- **Fixed: the game**: SPLIT with a full backpack is refused; it drew a cell from outside its table (`split_no_room`). Loader patches only:
  the helpers and Recompiled's entry lists are unchanged. **Dev**: `test_ravgamebugs.py`.

**Seven area editor fixes, and the skimmer's hours after a load** (#1632, branch `claude/editor-clicks-and-ride`, found by Codex)

- **Fixed: the area editor** (both games): Escape while a doorway's box is dragged drops the box, and letting go of the button no longer sets the
  arrival (#1612). Check area no longer warns of lost questions that a reply on the way back opens again (#1614). **Add before this
  step** works on a line that another repeats but for spaces, and on one that is only a number (#1615, #1616). **Read it** shows the script the
  field names now (#1617). In **Try the talk** a number counts as it is typed, and a click on a reply no longer loses it (#1623).
  What is changed there while a yes or no waits stays after the answer (#1634), and
  an answer counts only for its own question when another greeting comes up (#1635, #1637).
- **Fixed: the skimmer's hours** (Shattered Lands): if the Loader's first look at the helper was cut short, it never looked again, and a
  ride loaded during another could cost no time. It looks again now, and follows the ride meanwhile (`camp.Ride`, #1619).
- **Fixed: Papan's talk** (Shattered Lands): once she had opened the arena's gate, asking what hurts a braxat left no way back to who she is and where
  the old Announcer went. Her line on the clubs offers "Who are you?" then. Check area found it with #1614's change.

**Lines where the speaker knew too much** (#1643, branch `claude/gardener-opening`)

- **Changed: the Isles' and Draj's talk** (Shattered Lands): the old gardener no longer opens with his twin, as if he knew that the party had met
  the Watcher. The party brings the ghost up, he takes in that his brother is dead, and he tells of himself. Every talk, message box and Journal note
  of ours was read for the same fault: ten more places in the tunnel, the Far Sands, the ruins, Draj and the Journal no longer count on something
  the party may not have met, heard or done. The writing guide's check 13 asks for it.

**The next page opens after a quick Escape in the Journal** (both games on Dark Sun Recompiled, #1633, branch
`claude/journal-escape-race`, issue #1621). **Fixed**: a Journal answer still being drawn as Escape closed the pages could
take the place of the page opened next, which then didn't open (`pagescreen._answer`).

**Films of the Journal and the world map in the manual** (#1628, branch `claude/journal-film-manual`). **Docs**: `docs/journal-tour.gif`
and `docs/world-map-tour.gif` in PLAYING-WITH-THE-MOD, each with its steps in words; how they were filmed is in
`playtest/RESEARCH-PICTURES.md`.

**Esc opens the game menu, and its pages' stone is one surface** (both games, #1627, branch `claude/journal-page-tour`)

- **Changed**: with nothing open Esc opens the game menu, in a fight too, where it used to ask EXIT: SAVE GAME?. It still closes
  what is open first. Tab no longer opens the menu; in a fight it chooses an enemy as before. The menu's Exit, F3, Alt+X and
  Ctrl+C ask the question (`gamepatch.menu_key`; no helper change, no new entry lists).
- **New**: the mouse wheel moves through the Journal's list (`pagescreen.interact`; Dark Sun Recompiled 0.3.0 in its own window).
- **Fixed**: the stone behind the Journal, the Keys page and the calendar was cut in strips that showed as lines and hard
  edges, and the menu's and the wide world map's were stretched. Pieces of the games' own stone are now joined where they match best
  (`seamless.py`), and the parchment has a burnt edge all round.

**No special effect in the dice log for creatures without one** (Shattered Lands, #1622, branch `claude/dice-log-special-effect`)

- **Fixed: the dice log**: the game rolls a d10 for a disease at the hits of creatures of every kind, and only after a 1 does it look whether
  the creature brings one. The log told each roll, so an undead's 1 read "it works" though nothing happened. The line now comes only
  for the kinds with the disease (`DiceLog._brings_disease`). Wake of the Ravager's program has no such roll.

**Stronger guards for the judge in the tomb** (Shattered Lands, #1620 and #1624, branches `claude/stronger-court-guards` and `claude/court-guard-numbers`)

- **Changed**: the eight Court Guards are level 7 with 37 hit points, THAC0 13, STR 19 and DEX 16, for 550 XP each. They were level 5 with 28,
  THAC0 15, STR 18 and DEX 12, for 420. The judge has DEX 18 (AC -4). What is the book's and what is ours: `reports/grey-isles-stats`.
- **Changed**: each guard fights with an old obsidian long sword (8 to 14 a blow; it was fists, 5 to 10) and a wooden shield (AC 3 with it; it was
  6). He drops both, and is drawn with both on him.

**The judge and the court's guards drawn again** (Shattered Lands, #1618, branch `claude/judge-art-second-pass`)

- **Changed**: the judge walks and strikes as the game's own robed man does, and his staff swings with him, in front of his hand with the
  fingers closed around it. From behind he holds it in the same hand as from the front. The guards have grey arms, dark breeches and boots
  that stand out from their bronze, and a skull's face. The eyes of all nine glow green, and being hit and falling dead are drawn new.
  The judge's portrait and Last Word's picture are new too (`art/grey-isles/README.md`).

**F9's LOAD window is no longer under the combat log** (Shattered Lands, #1613, branch `claude/load-window-over-log`)

- **Fixed**: with the combat log shown, the window F9 opens had the log over PAGE 3, PAGE 4 and QUICK. The log now goes before the
  window opens and is back once it is shut (`QuickSave.load_up`). Wake of the Ravager was right already, and F5 opens no window.

**Two braxat in Draj's arena** (Shattered Lands, #1611 and #1640, branches `claude/draj-braxat` and `claude/arena-crowd`)

- **New**: once the last battle is won, a new announcer, Papan, has the arena's box and two braxat under the stands: an optional
  fight, once a game, with a talk first and a way to let them go. Xicotencatl and the bartender tell of it, and the Journal has it
  (`areas/sl/draj-arena.json`, the game's own arena edited in place; before the war only the crowd is new there).
- **New**: a crowd in the arena's gallery, on both sides of the announcer: two groups of seven townsfolk in new colours (a layout's `show` and `hide`: `areastory.py`). They watch the slaves'
  bouts from the first visit on, a save made before this update from its next way in. After the war the gallery is empty until Papan calls the fight.
- **New**: the crowd throws money down after the braxat are killed, as it does at the slaves' bouts: 500 ceramic pieces in ten handfuls (`scatter`).
- **New**: letting the braxat go or running from them brings boos and stones, 1 to 3 hit points from each of the party but never the last ones
  (`graze`), and no experience points. After running, Papan calls the crowd in again for the next try.
- **Fixed: the game** (both games, #1626): asked to draw a piece of the view with nothing left in it, the game wrote a wide picture over its own code and
  stopped ("Null pointer assignment"; scenery of ours a hundred pixels wide is enough). `pic_window`, a patch of the game's code; the helpers are unchanged.
- **New**: the braxat's acid breath, the first of its kind in the game (`acidbreath.py`: a free monster kind and a free power of the
  game's own tables; the helpers are unchanged, so no new entry lists).
- **New**: walking out of that fight has a price (`areas/sl/draj-market.json`, `draj-fields.json`). The market mocks the party, and its three
  merchants ask a fifth more and keep their magic wares back until both braxat are dead. Let go, the two eat the drivers of a
  caravan and wait by the stone well in the fields: the same fight, experience and shield, with a quest of its own in the Journal.
- **New**: a layout's item can be another map's (`"of": 42`: `areaitems.py`), one object whichever map gives it.
- **New**: the Braxat Shield, +2 with Protection from Normal Missiles. Our own figures and faces for the braxat and Papan,
  drawn a second time: one shell from every side, more shades in skin, shell and club, and a new Papan in her box and in her talk.
- **New**: a dead braxat leaves a braxat's body, not the game's human one (object 5796, `champions.BRAXAT_BODY`, our own fallen figure over its
  blood: `bodyart.py`). DSCLOG names it and it goes with the other bodies as the party leaves (`bodies_cleared`). DSCLOG.EXE is new, 89,360 bytes
  (16 more), so Dark Sun Recompiled needs its entry list; DSCLOG2 is unchanged.
- **Balance**: 14 hit dice, CON 22 and DEX 16: 147 hit points, AC -2 and 9,000 experience points each. Two blows a round for the book's one,
  as the game's Animated Statue strikes more than once.

**An optional fight in the cursed ruins' tomb** (Shattered Lands, #1608, branch `claude/ruins-meorty`)

- **New**: the tomb that holds the helm for the Druid's quest can be searched again. There is a warning on the lid, a question before anything is
  touched and a talk before the fight, and there is a way out without one. No quest needs it. The foes are from
  *Terrors Beyond Tyr*, with figures of their own ([the judge in the tomb](obsidian-edition/PEOPLE.md#the-judge-in-the-tomb), spoilers).
- **New**: a magic staff, **Last Word**, a gold collar worth a fortune, and a Journal quest that starts there.
- **Dev**: for layouts, a `use` takes `again`, what every later search does once its find is made, and `talk Group` opens the talk of
  somebody a search has just brought in.
- **Fixed**: Tab finds the foes while the party's first member is under Domination and stands on their side (Shattered Lands).

**Seven of the Isles' people answer more questions, too** (Shattered Lands, #1609, branch `claude/isles-side-talks`, issue #1580). **Changed: Grey Isles**: the guard the
matriarch sends after her daughter's death, the relic trader, the daughter, two of the ssurrans, the Druid's son and the old gardener keep their questions
on the list, and have more to say. The gardener's flower can be taken with a thank you and no more questions. **Dev**: every new line of these and
of Draj's was played ([the log](playtest/logs/2026-12-25-side-talks.md)).

**Told when Dark Sun Recompiled is too old for the mod** (Loader, both games, #1606, branch `claude/old-recompiled-warning`)

- **New**: before a start on a Dark Sun Recompiled older than 0.3.0 the Loader says that this version needs a newer one, and
  asks whether to start anyway; No opens the download page (`oldrecompiled.py`). With 0.2.7, Shattered Lands ended with
  "Stack overflow!" after a load and Wake of the Ravager's build never ended, and nothing said why. DOSBox players never see it.

**A bigger game menu, with a name beside every button** (both games, #1604, branch `claude/big-game-menu`)

- **New**: Tab's menu has three columns, PARTY, WORLD and GAME, and the names can be clicked too. New buttons: Journal,
  Calendar (in a fight as well), Log, World map and Keys, a page of the keys (`menuwindow.py`, `keysscreen.py`,
  `gamepatch.big_menu`).
- **New**: the Journal opens in the game, its quests and talks as a list beside a page (`journalscreen.py`).
- **Dev**: the click search keeps the compiler's shape, which released versions of Dark Sun Recompiled read; the helpers are
  unchanged, so no new entry lists.
- **Docs**: Q opens the END MOVE menu in both games and the arrow keys walk the leader; the page of the game's keys had
  the turn ended and the view moved.

**A world map** (both games, #1602, branch `claude/world-map`; opened from the new game menu)

- **New**: the land seen from above, with every place the party has been to, its name, the roads and a blue arrow for the
  party. Land it hasn't seen lies under dark burgundy dust. Shattered Lands has two pages, Draj and the Tablelands; Wake of the Ravager
  has the second. Older saves show the places they have been to, since the games keep that themselves (`worldmap.py`,
  `worldmapart.py`, `worldmapscreen.py`, `art/world-map/`). The idea of one map of the land is ElWardoLoco's; the title
  and place bars, the marker and the bolder roads come from Codex's drawings (#1600).
- **Dev**: `pagescreen.py`, taken out of the calendar, opens any page of ours over the paused game, in DOSBox and in Dark
  Sun Recompiled (its new `PAG1` packet; an older one still gets the calendar).

**The ADD list shows who you are adding** (both games, #1601, branch `claude/add-list-card`)

- **New**: VIEW CHARACTER's ADD listed names alone, so two characters of one name looked the same. A card beside the
  list now shows the chosen one: painting, sex, race, classes and levels, scores, HP and PSI (`addlist.py`, LIST_CARD).
- **Changed**: the list's buttons are in a row under it, and a name too long for its row is cut.
- **Changed**: the painting stands on the inventory's parchment, not on bare stone (#1625, branch `claude/add-list-paper`). Most of Wake
  of the Ravager's own paintings have a box of it painted in, cut out now so the torn edges show, in the inventory too.

**Check area finds the sixth question in any order** (area editor, both games, #1598, branch `claude/talk-check-order`, issue #1596)

- With two answers that never show together, one a way out and one a question, the warning about more than five replies
  could be missed when the way out was written first. The order no longer matters.

**Try a talk in the editor, and boxes for what had to be written by hand** (area editor, both games, #1595, branch `claude/editor-try-a-talk`)

- **New**: **Try the talk** clicks through a conversation without starting the game, with its flags, counters and items to
  change (`areatry.py`, `areaedittry.py`).
- **New**: **Talk before the shop** and a **Face** for merchants, **mod's kind** for an item (Shattered Lands), and a
  **Nightfall** page for people who come or go while the party is on the map (`dusk`). The lanes show on the map.
- **New**: Check area warns when a merchant's talk never opens the shop, and when a night lane is in sight of the people
  it moves or lies over a trigger.

**A changed item keeps its spell into Wake after a hundred others** (Wake of the Ravager, #1594, branch `claude/full-item-book`, issue #1591)

- An item that another mod renamed or gave another spell has a number of its own in Wake. There were 100 for all of a
  player's transfers, and the next one crossed as the plain item without a word. There are now 400, and past that the
  transfer's report says which item crossed as the plain one.

**Dune reapers, sand howlers and wyverns among the Grey Isles' random foes** (Shattered Lands, #1599, branch `claude/isles-encounters`)

- **New**: on the Far Sands two or three dune reapers can hunt by day in place of the silt runners, and eight sand
  howlers by night. In the Curse Ruins one or two wyverns can come at dusk and dawn. They are the game's own creatures.
- **Fixed**: the Cliff's columns show again: those at the tunnel's door and the broken ones on the open ground. They had
  the numbers of the map's wall pictures, so bits of cliff stood in their place, or nothing.
- **Changed**: wandering foes on the Isles appear as the original's do. Each pack stands close together at one of six to
  eight places, picked anew on every visit, sees the party from 18 squares away and runs at it. Before, they stood spread
  out on the same squares every time and waited. This covers the Far Sands' reapers, howlers and silt runners, the Curse Ruins'
  wyverns, silt spawn and floaters, the tribe's silt runners, and the floaters of the druids' and merchants' isles.
- **Dev**: `"pack"` and `"more"` on an encounter that comes on every visit, and **A pack: its places** on the editor's
  Visits page. Check area warns of a place without room for the pack.
- **Dev**: a wall `[n, 0, 0]` leaves a number empty, and Check area counts pictures that share a number with a wall.
- **Dev**: a map with a doorway can keep an encounter's visit in one bit of a saved word, as the other maps do
  (`areastory.flag_write`).

**Quest items dropped in Draj's market look right** (Shattered Lands, #1603, branch `claude/draj-dropped-items`)

- **Fixed**: ten of the Grey Isles' quest items, such as the Halfling Cure, looked like bits of wall when dropped in Draj's
  market. Their pictures had the numbers of the market's walls. They now have numbers no map's walls reach, in old saves too.

**A save window left without saving no longer ends a later game** (both games, #1592, branch `claude/exit-save-mark`, found on the playthrough)

- **Fixed: the game.** SAVE in EXIT: SAVE GAME? marks "quit after the save". Leaving the save window by EXIT or Escape kept
  the mark, and the next save or load, however much later, ended the program. Leaving it clears the mark now (`save_exit_mark`).
  SAVE there followed by a real save still quits.

**Wake's maps take the cliff kit's end crowns** (own maps, Wake of the Ravager, #1592, branch `claude/wake-cliff-crowns`, issue #1587)

- A layout with picture 101 or 102 in its `rims` stopped the build with a KeyError. They are our own pictures, and only
  Shattered Lands' own were looked up. A picture that doesn't exist is now refused by name.

**Check area looks at how a talk runs** (area editor, both games, #1594, branch `claude/editor-talk-tools`)

- **New**: it warns when more than five replies can show at once, when a line has a single reply, and when one question
  closes two or more others. Each is told once for a talk (`areatalk.py`). Rest the pointer on a long finding to read
  all of it.
- **Docs**: the area editor's page opens with **Your first map in ten minutes**.

**Breach and Doorway reach the foot of a wall** (area editor, both games, #1584, branch `claude/breach-wall-foot`, issue #1582)

- A box over the two solid rows at the foot of a wall down the map said "No brick wall there". At the foot of a house
  corner or on a wall across, it opened one wall and left the other in the way. Now a breach opens every square it covers.
- **Doorway** missed the foot and the sides of a house wall down the map in the same way.

**Eleven more talks in the shape of the games' own** (Shattered Lands, #1590, branch `claude/eleven-talks`, issue #1580). **Changed**: Toma, the Old Watcher, the
shaman, Kivssan's spirit, Dirssa, the merchant's daughter at the pier, the captain of the barracks and the Giant Chief in the Isles, and Izel, Count Kalkin and
Kurzak in chains in Draj, are lists of questions now: ask one, hear the answer, and the rest are still there. The party can doubt or refuse them and
come back. Story, quests and rewards are as they were. Hadra's, the patriarch's, the matriarch's, the Druid's and the bartender's menus never show more
than six replies. **Dev**: the long talks of every map share one pair of saved numbers (`areanumbers.py`; a pair for each map had used them up);
`test_talk_lists.py` walks every road of the eleven.

**Another choice puts the tool down** (area editor, both games, #1581, branch `claude/editor-tool-in-hand`, issue #1578)

- With a copied piece in hand, a click with **What's here** on set the piece down on the map. **Cliffs**, **Walls**,
  **Scatter**, a trigger being drawn and **Test from here** kept the clicks the same way, also after a choice of another
  tab or tile. Now the last choice has the clicks.

**More of Draj's people answer more questions** (Shattered Lands, #1607, branch `claude/weaker-talks`, issue #1580). **Changed: City of Draj**: the market's
sellers, guards and poor, the gardens' priests, prisoners and singer, Kalkin's household and the slave pens' old gladiator can be asked about their work,
their neighbours and the city, and the questions stay on the list until the party leaves. Some answer according to what the party has done or carries.
**Dev**: `test_talk_side_people.py` walks every road of them.

**The new character's pick windows keep to themselves** (both games, #1579). **Fixed**: a new preserver was lost if Escape was pressed in the spells window that opens after DONE, and in Wake of
the Ravager E spoilt that window. Keys do nothing there now; its EXIT button closes it, as before. The original games have
no such window. A click beside a window where spells, psionic powers or weapons are picked does nothing either: DONE clicked again (a
double click was enough) began the picks a second time and gave extra spells, and the screen's EXIT left without the character. **Dev**:
`PICK_MOUSE` and `PICK_KEY` find the pick windows in the game's own list of open windows, and `PICK_PURGE` takes a click or key that
is still waiting in the game's queue when the picks begin (`shared_routines.inc`, both helpers, in their tails).

**Magic gear that gives light** (both games, #1579, branch `claude/fire-weapon-lights`; Daaki's picks, 2026-12-24). **New**: Dark Flame, the Searing
Blade, the Chatkcha +1 and the blades of Flame Blade and the sequel's Magma Blade give a torch's light while readied; the sequel's Fire Ruby a
lantern's; the Light of Dawn a lantern's reach and the sequel's Crystal Sword a torch's, both in the coin's blue-white. Packed they are dark, and a
lit one halves its bearer's hiding, as any light. **Dev**: `gearlight.py`; two light kinds, 7 and 8, blue-white at a torch's and a lantern's size
(the mark `COOL` in `light_sizes.inc`). Both helpers changed, so Dark Sun Recompiled needs new entry lists.

**Codex's second writing review** (both games, #1590, branch `claude/codex-writing-lines`; issues #1585, #1586 and #1589). **Changed**: 50 lines of talk
on the Isles, in Draj and in Alagorn's stories, and four item notes, now say what they mean to a player who has only heard what came before.
Ylakez's replies about the jaguar keeper know when he is dead. **Fixed: the combat log**: a miss that the Cloak of Displacement
caused says so (it read "misses (20 vs 2+)"), and Prismatic Spray no longer says it blinds a creature that blindness has no hold on (a skeleton).

**A renamed item does what it did in Wake too** (#1579, branch `claude/edited-items-in-wake`; Codex's #1574 and #1575). **Fixed: the Loader**: some of the
game's items work by their number, and one that an own map had changed with **Edit stock** crossed into Wake under another: a renamed fruit was no longer
eaten at once (a Lemon gave no PSP back), the Light of Dawn gave no light and the Messenger's Scroll couldn't be read. Each has a second number that
Wake or the mod knows it by (`ravitems.KNOWN`). A renamed stack of arrows crossed with its count lost; it keeps it. No helper change.

**The Drake Shield as good in Wake** (#1579, branch `claude/drake-shield-in-wake`). **Fixed: the Loader**: the shield (AC 2, +1) crossed on the
sequel's leather shield, of AC 1, so its wearer lost a point of AC. It has an item type of its own there now (`ravager.DRAKE_SHIELD_OWN`, the
last row of the Loader's table), and a party taken across again has its shield made anew. Every worn item now keeps its AC. Seen in both games. No
helper change.

**Check area knows every changed item** (area editor, #1579, branch `claude/edited-item-conditions`, issue #1576)

- A Wake map that asks for a Shattered Lands item by its number is warned when a map of yours changed that item. The
  warning never came for items with high numbers, such as the Light of Dawn.

**A map left out keeps no shared item** (your own maps, both games, #1568, branch `claude/rejected-map-item-slot`, issue #1572)

- A map that couldn't be built kept the number of each quest item it shares with other maps. With all 300 given out,
  the next map that could be built was left out too.

**Two small area editor faults Codex found** (both games, #1568, branch `claude/area-editor-reports`). **Fixed**: **Check all maps** stopped with an error,
its findings lost, when a map moved the party to an area number past the games' own, or had flags or counters that aren't a table; both are now
told among the findings (#1558). In **Copy a piece**, the count of what was marked stayed when another map was chosen (#1554).

**The rock's colours in Draw Cliffs** (area editor, #1568, branch `claude/area-editor-reports`, issues #1569 and #1570)

- On a map made from Shattered Lands' area 5, where the cliffs come from, the window offered colours that changed
  nothing. It now says that new cliffs match the map's own.
- In Wake of the Ravager, maps made from areas 61, 62, 63, 67 and 69 offered the last of the moving water colours for
  rock, which would have shimmered.

**Travel time and waiting in the rest of the docs** (#1559, branch `claude/docs-travel-time`). **Docs**: PSP comes back in a wait and on a trip, held
torches don't burn down, poison kills on a long way, and what a fire ring on a map of your own does; the Options tab's picture retaken, one of
the fire ring's menu new.

**Travel time and waiting** (both games, #1559, branch `claude/travel-time-and-waiting`; Daaki's picks, 2026-12-24). **New**: a way between two regions
takes hours of the game's clock (2 to 6; 2 days with Tyr's caravan), with a line in the combat log; the switch **Travel time**, on by default. A fire
ring opens a menu: rest for eight hours, wait until dusk or dawn, or wait one, two or four hours. A wait of eight hours or more counts as a rest, once; a shorter one heals nobody. A line after every rest and wait says
how long it was. **Changed**: the log no longer says "Script: the party rests". **Dev**: `camp.py` (the menu, the lines), `SHARED_time_passes` in the
helpers (TRIPS AND WAITS), `tests/test_travel_time.py`; a patch may now put another of the program's own selectors in a word the overlay manager fixes
up. Both helpers changed, so Dark Sun Recompiled needs new entry lists.

**Birthdays and saved games on the way** (#1568, branch `claude/travel-time-faults`; Codex's #1561, #1562, #1566). **Fixed**: a birthday during the two days
with Tyr's caravan could be missed for good (Wake of the Ravager), and in both games one on any trip was told in the log, then the new age was lost
as the map was read in; a game saved on the skimmer and loaded during another crossing could land with no time passed (Shattered Lands). **Docs**:
between the merchants' isle and the ssurrans' it is 2 hours by skimmer too, not 4. **Dev**: `camp.Ride` clears the helper's note of where the
skimmer was boarded; no helper changed.

**No age rolls for the game's own party in the combat log** (both games, #1579, branch `claude/hide-starting-ages`; Daaki's pick, 2026-12-24). **Changed**: a new
game's log no longer opens with the starting age rolled for each ready-made character (nor does an older save's): the inventory and the Characters tab
show it. The age is rolled as before, and the log still tells the age of a character you make, birthdays, magical aging and the changes of old age.

**A skimmer save with nearly the same clock** (Shattered Lands, #1579, branch `claude/skimmer-load-departure`; the rest of #1562). **Fixed**: a game saved
on the skimmer and loaded during another crossing still landed with no time passed when its clock was less than a minute ahead. **Dev**: `camp.Ride`
tells a load by the ride's map read in again; no helper changed.

**No item becomes another in Wake** (#1568, branch `claude/items-changed-in-wake`). **Fixed** (Daaki's: "Why would it become a rod?"): SSI's
item pairs (ITEMS.BIN) turned about 40 of Shattered Lands' items into something else, and the Loader's transfer kept the pairs
whose object in Wake was magic too. The Light of Dawn, a ring, was a wizard's Rod; Dagolar's Wand a thrown Chatchka; the Cahulaks +1,
the Lime, the Banana and one bunch of Grapes had another spell and the Chatkcha +1 of Produce Fire none; the hearts and Nagi's Talisman
were worn nowhere; named items lost their names. They cross as the Loader's own objects now (`ravtransfer.PAIR_DROPS`), the fruit under
numbers Wake eats at once (`ravitems.FRUIT`). An item with no name no longer moves the later items' names on by one. A test goes through
every pair. Played in both games. No helper change.

**Kalkin's third gem, and any part left out of a control run** (#1560, branch `claude/creatures-gem-count`). **Docs**: the creatures' page
counts what one person gives for two different things together: Count Kalkin hands over three gems for his two letters, not two. **Dev**:
`playtest/ravstart.sh`'s `RAV_SKIP` takes every part the Loader can leave out of Wake of the Ravager's files; it stopped at many names.

**Songs that suit the new maps** (Shattered Lands, #1568, branch `claude/isles-draj-songs`). **Changed**: thirteen maps of the Grey Isles and
Draj play the song of a like place in the game: the ssurrans' in the Tribe's Village, the caravan's on the Merchants' Isle, Korbnor's
in the Curse Ruins ([all of them](obsidian-edition/DEVELOPMENT-AREAS.md#the-maps-music)). **Fixed: Grey Isles**: on seven of the maps the
music stayed calm in a fight, as the map asked for a part its song hasn't got. **Fixed: the game**: the fight's music went on after a
fight that no script had given its music; now it calms down when the fight ends (`fight_music_ends`). Not needed in Wake of the Ravager:
its music is the CD's.

**The view after a fight, and a new level's hit points** (both games but where one is named, #1553, branch `claude/after-fight-view`). **Fixed: DSCLOG,
DSCLOG2**: after a fight the view could stay where the last one had acted, or where it had been dragged, with the party off the screen, and it kept
that distance as they walked: once the party has spread out again, the view goes to the leader if they can't be seen (Shattered Lands; Wake of the
Ravager mostly does so by itself). In Wake of the Ravager the most hit points stood too high by a level's share (82 for 80) while a new level's
spells and weapons were picked. With Computer Control on, a computer's turn that finds the eye or the sword on the pointer puts the walk arrow
back; it did nothing until the player did so. An item held on the pointer stays, and the turn waits for it (Daaki's pick). **Fixed: own areas**: a
walk trigger whose fight comes once waits for the end of a fight also when a line beside it sets the flag (no map of ours had one). **Dev**: both
helpers changed, so Dark Sun Recompiled needs new entry lists.

**A short inside wall across another stays** (area editor, #1553, branch `claude/inside-wall-crossing`). **Fixed**: an **Inside wall** of seven squares
or fewer drawn across another wall vanished: both its ends were cut back to the wall between them (#1547).

**Two faults Codex found in a review** (both games, #1557, branch `claude/defiler-loot-and-shared-spells`). **Fixed: defilers' scrolls**: the
record a defiler leaves behind in an earlier area could be rolled for in a fight, its scroll put in the pack of somebody on this map; now only
those on the map are rolled for (#1550). In play both games blank such a record's object number, so it wasn't taken for a defiler: a guard, not a
fault anybody met ([log](playtest/logs/2026-12-24-left-defilers.md)). **Fixed: your own maps**: with creatures that shared a list of spells, taking the spells of one away or changing them
could leave the others without theirs in a save made before; each now keeps its number, whatever is done to the others (#1552).

**Letters, changed items and the story cross into Wake** (Wake of the Ravager, #1543, branch `claude/carry-into-wake`). **New**: a party taken across
brings its story: a new game keeps 47 of its deeds, and a map made for Wake can ask for one (`past`) or for an item by what it
was in Shattered Lands (`brought`). **Fixed**: the messengers' letters couldn't be read there (an older crossing's can too, once loaded), an item a
map maker had changed became the plain one, and names over 15 letters were cut. The transfer's items keep up to about 18, what
the item box holds ([how](obsidian-edition/DEVELOPMENT-CONTENT.md#what-a-party-brings-into-the-sequel)).

**Three faults of the crossing** (Wake of the Ravager, #1563, branch `claude/crossing-faults`, found by Codex). **Fixed**: a map made for Wake can
ask for one of the game's own items that a Shattered Lands map changed, by the map and its name (`brought 60/blade`, #1548). A game begun with an
older transfer doesn't get the story of a later one that replaced the character in the roster (#1549). With many transfers of items with
long names, a new name takes a long one's second row instead of being lost. Past 85 names an item has the plain name of its type, and
the report tells it (#1551).

**Three faults Codex found** (both games but where one is named, #1541, branch `claude/github-issues-1533-1538`). **Fixed: your own maps**: a talk
that asks for, takes or gives Shadowseeker in a Wake of the Ravager map had one of the game's own items in its place, even with **New items**
on (#1533). Creatures that share a list of spells keep its number when their order in the map changes, so a save made before still finds the
list (#1535). **Fixed: the Loader** (Shattered Lands): a villagers' script of somebody else's that ends right after the warning about the
well is left alone; it stopped the script patches with an error (#1538).

**The last patrol fights from behind a cloud** (Shattered Lands, #1556, branch `claude/draj-grate-patrol`). **Fixed: City of Draj**: with several Dust Clouds
between the party and the grate's last patrol (or Ydris's men), the game started no fight, and the grate offered the way down past them. The next step on
the grate now starts it. **Dev**: a seventh round of play, Draj's people killed out of order, and its lessons in the guide.

**The Isles' ambushes fight from behind a cloud** (Shattered Lands, #1568, branch `claude/isles-ambushes-clouds`). **Fixed: Grey Isles**: the same for the ten
ambushes of the Isles (the cliff's floaters, the ruins' silt spawn and floaters, the maze's two faces, the giants and their cove, the dock raid, the
house's guards): foes that came behind a spell cloud stood there without a fight. The collapsed tunnel's living stone and the druid's golem get the
same, and the druid no longer speaks of a golem that still stands as lost (issues #1564 and #1565). **Dev**: `test_ambushes.py` holds every map to it, and to no walk trigger
hiding another; an eighth round of play and its lessons in the guide.

**A bed at the shaman's fire, and a golem that breaks into stone** (Shattered Lands, #1553, branch `claude/golem-rubble-shaman-fire`, the user's picks).

**New: Grey Isles**: once the ssurran tribe trusts the party (its young brought home, its relic taken or the pact made), it can sleep eight hours at
the shaman's fire. **Changed: City of Draj**: the obsidian golem falls to a heap of black stone that holds its heart, and no longer leaves the
game's red body (object 4231, `champions.RUBBLE`; DSCLOG names it, and it goes with the bodies as the party leaves). **Fixed: City of Draj**: the
Jaguar Warriors who step in front of the party say so once, not again in the middle of the fight, and the golem fights even if a spell's
cloud hid it from the party as it came. **Fixed: the Loader**: the item watch no
longer reports an item gone while the game frees the area just left.

**Both games played through before 3.0.0** (both games but where one is named, branches `claude/playthrough-fixes` and
`claude/playthrough-round-two`; #1536 and #1544). **Fixed: the Loader**: a person gone from the map kept a record whose
item lists the game had given to somebody else, and the Loader moved that gear as theirs: an Arena Guard's loot could then go round without end,
which froze a fight, and Cermak's armour left his body again and again. **Fixed: the dice log**: the party's levels were told again after a way
out; a weapon's own spell (Shocking Grasp) was taken for the other hand's hit; a later save's experience was told as a gain (with a bonus written on the sheet) or a loss; a hit said to do nothing and then took its hit
points; a new roster character's age came at each opening of the ADD list; effects ended on people of the last map.

**Fixed: Grey Isles** (Shattered Lands): the patriarch's words over his payment, the gardener on a chief the party killed, the Journal's cove
once the giants are fought. **Fixed: City of Draj**: the crowd at the grate goes home and has no dead craftsmen in it, the guards of Kalkin,
Ydris and Balint fight when the first blow kills their master, the count's bed no longer promises morning. **Fixed: area editor**: a hut or
warehouse laid mirrored keeps its parts in order. **Dev**: five play logs, and their lessons in the guide.

**The docs read in full before 3.0.0** (#1534, branch `claude/docs-review-2026-12-24`). **Docs**: every page read and every picture opened:
a preserver's first spells, what Draj's people carry, the way through the Isles and Draj after the reshaped talks, and other facts put right; twelve changes
added to the patch notes; about 50 pictures retaken and five new ([the report](reports/docs-review-2026-12-24.md)). **Dev**: the recipes for our own maps
have a heading of their own in the playtest guide.
After the last fixes: the crossing into Wake, scenery laid in parts and a quest of one step described, and six pictures of the Isles
and Draj retaken on the new ground.

**No straight-cut rock or sand on the new maps** (Shattered Lands, #1537, branch `claude/isles-ground-edges`, the user's ask). **Fixed: the game**:
on seven Grey Isles maps and in Draj's market, rock and ground ended in straight lines where the game's own maps end them ragged. The Cliff's coast
and its islets are laid again as the game lays its own crags, five plateaus on the Far Sands have whole rims, and a cliff that ends in open ground has a
crown of loose rock on the Merchants', Giants', Druids' and Tribe's isles and in the Curse Ruins, where a rock in the silt is now a whole crag. Sand, silt,
grass and paving meet in uneven borders, and dust trails no longer run in straight lines. Draj's market has its sand laid the way the game's own area 11 has it, and
no plant on the Tribe's isle is cut by a rim. The Cliff's new shore shuts 552 squares and opens 86; the other maps change by a few squares or none. **Dev**: the crown is wall pictures 101 and 102 of the kit `cliffs`, our own drawing
([DEVELOPMENT-AREAS.md](obsidian-edition/DEVELOPMENT-AREAS.md#what-the-layout-records)).

**Faults from the docs pass's pictures** (both games but where one is named, #1539, branch `claude/docs-pass-faults`). **Fixed: the
game**: an hourglass or pointer stayed on the ground after a door by a map's right edge, until the view scrolled: a rectangle of the view reaching the
screen's right edge was one column too wide, so it was never shown and the pointer never taken off it (the game's own; `page_edge`, `page_free`).

**Fixed: DSCLOG, DSCLOG2**: in creation's weapon window a weapon's name stayed under the next one's (faint in Wake of the Ravager). In
Wake, choosing the Battle Mage, Mind Warrior or Arcanist kit wiped the THAC0 and the age off the sheet until something else was clicked.

**Fixed: the Loader**: the Journal's quest count was cut off in a narrow window, and a quest of one step no longer says "Done so far: 0 of 1". A
magic bone sword glints blue in the hand, not in fire's colours. **Dev**: both helpers changed, so Dark Sun Recompiled needs new entry lists.

**The new people and creatures on the creatures' page** (Shattered Lands, #1507, branch `claude/creatures-isles-draj`). **Docs**:
the [creatures' page](obsidian-edition/CREATURES.md) has tables for [the Grey Isles](obsidian-edition/CREATURES.md#the-grey-isles)
and [the City of Draj](obsidian-edition/CREATURES.md#the-city-of-draj): each one's figure, size and what they carry at any point
of the story, and what they give the party. **Dev**: they are made from the layouts, and `tests/test_doccarried.py` compares them.

**A long talk menu** (both games, #1529, branch `claude/long-talk-menus`, found by ElWardoLoco of the Preserver Engine). **Fixed: the
game**: a talk menu that showed 14 lines or more wrote over the place a running script goes back to; Alagorn, with 21 magic weapons in the
packs to tell of, stopped with BAD GPL EXIT over and over. A place past the 12th is no longer written (`menu_places`); the window shows ten
lines at most and answers only those. **Dev**: `test_menu_paging.py` runs both games' bytes for every line count from 1 to 25.

**The night's people come with the party on the map** (Shattered Lands, #1520 and #1522, branches `claude/isles-codex-four` and
`claude/night-folk-arrive`, Codex's issues #1512-#1515). **Fixed**: waiting in the tribe's village until night brought nobody, and Draj's
market kept its day people all night: the game places people only as the party walks onto a map. Now the party's next step over a lane after
the half of the day changes brings the night's people and sends the day's away, and back again, never in a fight. The Old Watcher no longer
asks after a bite once Toma is cured, the lamp replies go once the crawlway is open, and the dock raid crossed in a fight waits till it ends.

**New: the layouts**: a `dusk` key (`flag`, `night`, `lanes`; [DEVELOPMENT-AREAS.md](obsidian-edition/DEVELOPMENT-AREAS.md)), and a walk
trigger that starts a fight once waits for a fight to end. **Dev**: `test_dusk.py`.

**Eight faults Codex proved** (both games but where one is named, #1524, branch `claude/codex-leads-fixes`). **Fixed: the
game**: the Cloak of Displacement made two attacks miss when a blow opened the fight, the opening one and the first of round 1; now only the
opening one (#1510). Shattered Lands' shop list took a price over 32,767 for one the party can afford; nothing on the screen or in what is charged
was wrong (#1511).

**Fixed: the Loader**: a Wake of the Ravager save copied from GOG's `cloud_saves` and then deleted came back at the next start. Now it
comes back only if GOG's game saves in that slot again; `cloud_saves` itself is never touched (#1516).

**Fixed: your own maps**: the numbers saves know their people, triggers and things by are kept beside the saves too, so a new version in a new
folder can't mix them up (#1517). A damaged `sl-area-items.json` is put aside as `.bad` and made again, where it stopped every map (#1518). An area test
that was cut short and whose list names a save that isn't there now says so (#1519). **Check area** names every object that can set a
trigger's answer, not the first alone (#1506), and no longer calls a gate shut that some script the party can reach opens (#1521).

**Scatter keeps on the map** (area editor, #1531, branch `claude/scatter-south-edge`). **Fixed**: along the map's edge, **Scatter** could set down a piece whose
own point lay past the edge though its picture didn't (Wake of the Ravager's object 3550 on the last row), and the map couldn't be built (#1530).

**What each creature carries** (both games, #1505, branch `claude/creatures-carried-items`, the user's ask). **Docs**: the
[creatures' page](obsidian-edition/CREATURES.md) has a **Carries** column: what each person and creature has in a new game with the mod, or a
merchant sells. **Dev**: `doccarried.py` reads it from the copies a start makes, and `test_doccarried.py` fails when somebody's pack changes and
the page isn't made again.

**Fixed: the game** (Shattered Lands; in #1347, its line left out then, #1508): a human changing class to preserver ran two stray
instructions after choosing the new spells. The patch overwrote two words the game's overlay manager fills in; it now jumps past them, and
a patch of either game that changes such a word is refused. ElWardoLoco found it too, from the bytes of 2.21.7.

**Faults of the full playthrough before 3.0.0** (#1536; Shattered Lands' new maps; the way they are built is shared). **Fixed: the maps**:
- people who come at nightfall or daybreak while the party stands on the map notice it again: the village's silt runners stood by
  without attacking, and Draj's night watch let everybody pass;
- the giants' chief's hut and two more, and the merchants' warehouse, are laid in parts: after a load the hut stood 256 pixels too
  far south, and Dark Sun Recompiled's wide view cut a strip off it;
- the Far Sands' great skull is whole; crossing the giants' cove after its fight counts as clearing it;
- the promise to the tribe's shaman opens the quest for the caged young; she says no empty line as the tribe gathers, and at the
  house she knows of the pact once it is made.

**A necklace moved to Wake of the Ravager is one necklace** (Wake of the Ravager, #1536). **Fixed: the transfer**: a necklace with
a spell of its own (Kalkin's Necklace, the Silver Necklace) arrived as a stack of hundreds, priced as many times over:
the sequel counts necklaces where Shattered Lands keeps the spell.

**A Grey Isles item keeps its picture in Wake of the Ravager** (Wake of the Ravager, #1536). **Fixed: the transfer**: one such as
the Black Earth had the number of one of the inventory's own figures, so its place in the pack looked empty and its box
drew a man. A party already moved has its pictures back at the next start.

**Six Grey Isles faults from the bug hunt** (Shattered Lands, #1502, branch `claude/isles-bug-hunt-fixes`). **Fixed**: an opened door
(the curse ruins' black door, the Druid's brambles, the fear maze's glyph door, the black glass) was drawn shut again on every second
visit, though still walkable. The Druid's golem can no longer be walked round. The ssurran raiders stop coming to the merchants' docks
once their young are free, and the quest ends in the Journal. The shaman's thanks for the young come after the pact. "Your lane guard
is sitting by your fire" needs him to be there. A lit pyre used again says that it is still burning.

**A stone pick is no broken weapon** (both games, #1503, branch `claude/kurzak-broken-weapon`). **Fixed**: the plain stone pick the Loader
gives had the object of the game's Broken Weapon, so Kurzak left the broken weapon with a party that also had a pick, the pick was
drawn broken in two, and carried together into Wake of the Ravager the two became two picks or two broken weapons. It has an object
of its own now, drawn as the Hot Springs' picks; picks in saved games change as the game runs or the party crosses.
Wake of the Ravager's own Pick was drawn from the same broken picture; it is whole there too.

**The first "Yes" leaves the sewers** (both games, #1509, branch `claude/sewers-drain-first-yes`). **Fixed: the game**: at the way out of
Draj's sewers the first "Yes" did nothing, and the party had to walk out twice. The mod takes the manual's question out there,
and what it put in ended the way out as well (`manualcheck.py`: 19h, a return from another script, for 31h). Wake of the Ravager's
had the wrong return too (15h), at a question no party has been seen to reach.
**Docs**: where to rest in Draj; the manual said the pyramid has no fire, and it has two.

**A bug hunt before 3.0.0** (both games but where one is named, #1499, branch `claude/bug-hunt-2-22-0`, the user's ask; eleven helpers, one part
of the new code each). **Fixed: the Loader**: every start of Shattered Lands built all the new maps again, half a minute with nothing changed; a
second start takes a moment again. The chance to hit shown left out the night's dark (5% too high by moonlight, 15% by starlight) and a
Spiritual Hammer's bonus from 7th and 13th level, which the THAC0 on the inventory and in the combat log name now, too; no chance is shown for a shot
that starlight forbids. House Tsalaxa's half-giants in Draj count as large. Dark Sun Recompiled started with a data folder, as RecompLauncher does,
shows its first build in the Loader, and a crash report has its log.

**Fixed: the party's transfer to Wake of the Ravager**: a Shield stays a Shield, and brigandine leg armour, Tanelyv's armour, Koeatl's Cloak and the
Silk Armor stay what they were (SSI's own pairs). A member dropped from the party no longer comes along with somebody else's gear and a share of the
ceramic; **Show Save** leaves them out as well.

**Fixed: the area editor**: a door to a player's map from a map whose arrival can end early (Wake's Under Tyr, the mines, the volcano; Shattered
Lands' Upper castle, Elven Caravan and Teaquetzl) did nothing, nor did people and scenes added there. A map made with 2.21.7 whose numbers the Isles or Draj
have since taken is offered free ones as it is opened. A guard no longer named in a fight can be saved. **Sheet** leaves empty hands empty.

**Compare** waits for your own map. More than 28 tests inside one another, which stop the game, and a hook between a test and the step that turns it
around are refused. The "Goodbye." a line gets by itself is one of its eight answers (#1496). **Check area** warns of a reply the games cut, and knows the
flags an encounter sets. **What's here** puts a sum inside a sum in brackets.

**Eight more people to question** (Shattered Lands, #1523, branch `claude/six-reshaped-talks`, Daaki's ask, after Hadra's). **Changed**: the Patriarch
and the Matriarch of House Tsalaxa, the Old Pilot, the Druid of the isles, and Draj's bartender, Weaver, Dyer and Potter answer questions in any
order, and a no leaves the job open. **New**: the Patriarch can be bargained up to 650 ceramic, refused or threatened; the Matriarch doubted, or
asked what she'll pay; the Pilot asked about every isle; the Druid told that his son lives or is dead; the bartender sells a name, so Balint's grain
and the pen can be found without Ylakez. **Fixed**: a death no longer ends the Isles' story: the party can sail by the dead pilot's chart, light the lamps
without the Old Watcher, come back into the house after the Matriarch's or her son's death and cure the boy at his bed. No ssurran raid comes once
their young are free. Hadra, Garr and Toma know who was killed. A party that came to
the Druid for the ring alone is sent back to ask how his son is, where it used to describe an illness nobody had told it of (#1525). He is told
that the boy's mother is dead when he sends the party to her for its pay (#1526), the Patriarch leaves a dead Druid out of it (#1527), and the
quest list keeps the boy's cure open after his mother's death (#1528). The Druid's "I can't brew another pot" is Codex's wording (Daaki's pick).

**A fire weapon's last kill counts** (both games, #1504, branch `claude/fire-weapon-deaths`, found in Draj). **Fixed: DSCLOG, DSCLOG2**: when a weapon
that casts a spell on a hit (the Obsidian Chatkcha +1, the Searing Blade) killed the last foe, its spell cleared the dead away before the creature's own
script ran, so the death counted for no quest; and the fire on the body gave the kill's experience again. The dead now wait for the
attack's end (`DEAD_HELD`), and no one dies twice. **Dev**: several of DSCLOG's sites share `FRAME_DOWN` and `FRAME_UP`, which pays for most of it (the segment
is 48 bytes longer).

**What's here lists every use** (the area editor, both games, #1494, branch `claude/whats-here-ingredients`, issue #1482). **Fixed**: when
several things used on an object run the same part of a script, all are listed: six of the seven ingredients were missing at Wake of
the Ravager's Pot and Scale (area 60), and one door of a crowbar's. Their names stand together over the steps they share. Found beside it: things of one name are told apart by number
("Door (object 2193)"), an event that several scripts set up names them all, and one that arriving sets up only at times also names
the scripts that can do it later.

**Nine finds of Codex's in the 3.0.0 release** (both games, #1481, branch `claude/release-review-fixes`, issues #1469 to #1477).

**Fixed: the Loader**: a **Test from here** cut short (the Loader stopped, a power cut) lost the player's own saves; they are on the
disk meanwhile and the next start puts them back (#1469), and after any test they keep their dates, so F9 still loads the newest (#1471).
The party's transfer to Wake of the Ravager makes the new items it needs when Shattered Lands was never started from this Loader, no
money bags for them (#1470), and Minor Malison and Lower Resistance come along, Monster Summoning I and III no longer in their place
(#1472). The Wildwynd Wand keeps the wizard's Confusion there, not the priest's. Wake of the Ravager's folder is no longer taken for Shattered Lands' (#1474). A `play.log` that can't be
written stops nothing (#1475). A saves folder that can't be listed is left alone, not written over with older saves (#1476). A
player's changed map goes when its file does, with the Loader's list of them lost or cut short, too (#1477). **Fixed: DSCLOG2**: Spiritual
Hammer's bonus goes by a dual-classed human's present class in Wake of the Ravager, as in Shattered Lands (#1473).

**Uses for four leftover items** (Shattered Lands, #1462, branch `claude/leftover-items`). **New**: items the game sells or leaves lying
about with no use have one each (Daaki's, 2026-12-23). In Kel's Dreaming Eye the Old Watcher sees the last sledge and tells the
order of the five lamps; once the crawlway is open, he sees his brother instead (1,500 XP). Elliam, the smith in Korbnor's palace, works the
Sword Blank into Shadowseeker, +2 from then on, and so in Wake of the Ravager. The Guardian of the Tari's Skull Temple takes a
skull (500 XP). Degula's Tear cleans the well in Cedrilte (1,000 XP), and the villagers stop warning about the water (`leftovers.py`).

**Two finds of Codex's in the area editor** (both games, #1463, branch `claude/paste-shadow-kept`, issues #1448 and #1461). **Fixed**: setting
down a piece over two decorations at one pixel took away the shadow of the one that stays, too (`areapiece.cleared`). A shadow goes
with its own decoration now. **Docs**: the guide said that a rim shows only over the low ground. The **Rim**, the **Crag** and the

**Rock face** work on high ground as well, and a rim closes the row of squares just south of the line.

**Quest checks on several bits read right** (both games, branch `claude/quest-bits-and-deleted-saves`). **Fixed**: the area
editor's What's here gave a script's test for every one of several bits the same words as its test for any one of them (#1468). It now
says "every bit of 3 in saved number 56 is set", or "any bit of 3". **Dev**: `ownsaves.bring` reads
Dark Sun Recompiled's note of a deleted save (its issue #343) and doesn't bring that save back; no button in either game deletes one.

**The walls' shade redrawn** (Wake of the Ravager, #1444, branch `claude/ravager-wall-shade`, the user's ask). **Changed: DSCLOG2**: the shade our
helper lays beside walls came from the walk map's squares: too short for these walls, stepped at its ends, over the bushes, and
on top of the shade most of the sequel's areas have painted in. It is now drawn only in the three areas that need it (Tyr, the
forest ruins, the ruined keep), as Shattered Lands' artists drew theirs: from the ground a wall stands on, as long as the wall
is tall, with slanted ends and a shade chosen for each colour of the ground. Where the floor has a thin line of shade painted
along a wall, ours goes on from it in the same tones. The other sixteen areas look as the game was sold.
A map whose walls you change in the area editor gets its shade from the new walls.
The table is `dos/wall_shade.inc`, made by `playtest/wallshade.py`, and the area editor shows the same picture
([played](playtest/logs/2026-12-23-ravager-wall-shade.md)). **Dev**: `viewmatch.py` lays a picture of the game over the editor's.

**The Loader starts without Pillow again** (both games, #1449, branch `claude/tiles-without-pillow`). **Fixed**: since #1430 the
Loader needed Pillow, the area editor's picture library, to build the Grey Isles' and Draj's maps (`areatiles.py` imported it
at the top), so on a Python without it the game didn't start. Dark Sun Recompiled's Windows check found it. Without Pillow the
same sums are made in plain Python (`_plain_differences`), and every map folds its pictures exactly as with Pillow. **Dev**:
`WithoutPillow` in `test_areatiles.py`.

**Grey Isles people lose their borrowed bodies' classes** (Shattered Lands, #1445, branch `claude/isles-people-check`).

**Fixed**: Hadra, the maze's salt trader, Toma, the heir (sick and well) and the salt hauler kept the class and spell list
of the game's body they are drawn on (a preserver's, the hauler a halfling cleric's), so attacked they could cast; the
skimmer pilots and Garr were elves. All are now fighters, human, and the pilots and Garr the mul their figure shows;
their levels, hit points and XP are as before.

**Changed**: the merchants' isle's young skimmer pilot was drawn as a house guard; he is drawn as the pilot he is now,
like the four old pilots. The house guard locked in a cell of the fear maze held a polearm; his figure has empty hands
now (`cell-guard`).

**Both arms on, with a two-handed weapon** (both games, #1438, branch `claude/two-handed-arms`, the user's find). **Fixed**: with a staff, great
axe, polearm, gythka, trikal, lotulis or great sword, the arm that held it looked cut off from the shoulder: the shaft was drawn over
the elbow or the wrist, and on the people met one arm had been taken away to make a grip of two hands. The weapon is now held as the
games' own staff carriers hold theirs: upright in one closed hand, behind the whole arm. The party, 31 people of Shattered Lands, 29 of Wake
of the Ravager and the Isles' captain ([played](playtest/logs/2026-12-23-two-handed-arms.md)). **Dev**: the "arms" section of
`party-weapons.txt`; `test_the_arm_on_a_shaft_is_whole`, `test_two_handed_weapons_leave_the_arms`.

**Fixed**, from a look at every frame: walking toward the viewer or away, a long weapon hopped and changed its length from step to step, and
a sword, axe or other one-handed weapon was whole in one step and a dot or gone in the next (as the games' own swordsman has it);
both now stay as they are in every step. In one step of the side walk the half-giants' weapons hung loose at the hip, and the dwarf woman's
changed hands as she raised it. The 129 people with a one-handed weapon or a shield are drawn anew with the party's weapons, without the
dots their own old weapons left. Their round shields show the rim and the boss from the front, the boards and the hand on the grip from behind
(the face showed there too), and stand out before the chest from the side, as Wake's skeleton warriors hold theirs. **Dev**: "slide" and "small" in
`party-weapons.txt`; `test_a_long_weapon_keeps_its_height`, `test_a_weapon_shows_in_every_step`, `test_shields_have_a_face_and_an_inside`.

**Two faults in the area editor** (both games, branch `claude/quest-flags-empty-dismissal`, issues #1436 and #1439). **Fixed**: with a
flag called `Hides 3` and a counter `Hides`, a visit to **Story → Quests** turned the flag into the counter at 3. The words mean the
flag now, `Hides >= 3` the counter, and a line left alone keeps what it held. A `shifts` entry with no people in its list says
what is missing instead of "list index out of range".

**Small finds in the new areas** (Shattered Lands, #1460, branch `claude/new-area-finds`, the user's ask). **New**: 97 chests, crates,
cupboards, jars, bags, heaps of junk and skeletons on the Grey Isles' ten maps and Draj's three can be searched, for a few ceramic pieces,
plain gear or now and then a gem or a ring; some are empty, as the game's own are. **New, area editor** (both games): **Choose loot**
works on crates, jars, cupboards, shelves, junk and bones too, not only on the games' chests. **Dev**: `islesart.holds` lists them;
[how much to put where](obsidian-edition/DEVELOPMENT-AREAS.md#small-finds), counted on the games' own maps.

**Flesh to Stone turns to stone** (Wake of the Ravager, #1433, branch `claude/flesh-to-stone`). **Fixed: the game**: the 6th-level wizard
spell gave Petrified for no time at all, so a failed save did nothing, and the last layer of Prismatic Wall and Prismatic
Sphere the same. It lasts until cured or the fight's end now (`flesh_to_stone_lasts`), and Stone to Flesh frees a member of stone.
Only that layer turns to stone: since Petrified holds, the others had as well (`prismatic_wall_layers`, `prismatic_sphere_layers`).
Their poison layer slew a creature that saved as well as one that didn't; a save leaves it alive now (`prismatic_wall_poison`,
`prismatic_wall_saved`). Prismatic Sphere's 10d8 a round gave the same stone to
anyone in it, the caster too: damage alone now. Its description and MAGIC.md say how both strike
([played](playtest/logs/2026-12-23-flesh-to-stone.md)). Bytes of the game's records and program only: DSCLOG2 is unchanged.

**The silt skimmer sails** (Shattered Lands, #1480, branch `claude/skimmer-trips`, the user's ask). **New**: every skimmer's trip between the
Grey Isles is seen: the party stands on deck for about nine seconds while the silt runs past, the wheels turn, the sail fills
and the pilot walks to the bow and back (`skimmer-crossing.json`, area 49). **Changed**: the craft is drawn anew from the
books, with solid wheels sunk to the hub, a closed cabin and one tall sail, and the same craft waits at the four shores with its sail
rolled up. The autosave waits for the far shore ([played](playtest/logs/2026-12-23-skimmer-trips.md)). **Dev**: `islesart.SILT`,
`SkimmerRide` and `SkimmerTrip` in `test_isles_staging.py`.

**Ground that stands still** (Shattered Lands; #1447, branch `claude/still-ground`). The game moves colours 224 to 239 by itself for the
ripple in grass and silt, so still ground given one of them brightens and dims all at once. **Fixed: the mod's own**: the light of the
hour did that to the game's own sandy maps, to a third of the ground around 8 in the morning and a tenth of it around noon, and had the
real ripples flicker (`nighttint.night_table`). **Fixed: the Grey Isles**: the silt round the tribe's village, the trodden ground at
Merchants' Isle's market and dark ground on the Far Sands had those colours at any hour (`areaart.colours`;
[played](playtest/logs/2026-12-23-still-ground.md)). The sequel has no such
colours.

**Portraits of their own for the people of Draj, the first five** (#1443, branch `claude/draj-portraits-wired`). **New**: Chimali, Tionaca,
Maxtlixoco and Tectuktitlay speak under Codex's portraits (#1435) and no longer borrow the game's. Tectuktitlay's is a shadow behind a curtain.
Kalkin's is ready for his arrival. **Changed**: a face of ours has the same number on every map (`isles.face_number`), so the talk log and
the Journal name whoever speaks under one. **Fixed**: the Journal had no picture for a face of ours. The area editor's `voice` takes one by name.

**Portraits of their own for everyone else in Draj and the Isles** (#1450, branch `claude/draj-isles-portraits`). **New**: 39 more portraits by Codex
(#1442). In Draj 28 people and kinds of people no longer borrow the game's faces, and neither does Count Kalkin. On the Isles, the guards, the Salt Hauler, the
giants and the ssurrans talked under the plain stone emblem, and the talk log called them "[Narration]": each has a face and a name now. The pilots, the Old
Gardener and the maze's Salt Trader no longer borrow one. A test keeps anyone on our maps from talking under the emblem again.

**A caught thief gets an answer of their own** (both games, #1428, branch `claude/thief-caught-reactions`, the user's ask). **New**: an area layout's
`caught` (**Catching a thief** in the area editor) runs in place of `attacked` when a pick fails. The Loader marks the catch in the
game's saved number 196, so DSCLOG and DSCLOG2 are unchanged. Everyone who talks on the Grey Isles has words for a thief, and the
ssurran village and the giants' camp still come to help. A second read (#1437, branch `claude/caught-lines-second-read`) gave each their own
line, by the writing guide's checks 18 to 21. **Fixed**: in Shattered Lands someone robbed with no friends near and no
`attacked` of their own spoke, then stood by: `CAUGHT_FAR` changed the side at a wrong address ([played](playtest/logs/2026-12-23-caught-thief.md)).

**Prismatic Spray with its seven rays** (Wake of the Ravager, #1426, branch `claude/prismatic-spray`). **Fixed: the game**: the 7th-level
wizard spell did 1d4 damage and no more. Each creature in the cone is now struck by one of the Player's Handbook's seven rays,
1d8 (an 8: two), and one under 8 Hit Dice is blinded as well (`prismatic.py`, DSCLOG2's PRISMATIC SPRAY). The dice log names each
ray. The Lord Warrior casts it too ([played](playtest/logs/2026-12-23-prismatic-spray.md)). **Petrified** holds a creature as
Paralyzed does (`petrified_acts`, `petrified_turn`, `petrified_speed`), and it strikes no one who walks past (`AOO_BARRED`): the
game gave the effect and nothing asked for it.

**Three faults in the games' own code** (both games, #1419, branch `claude/use-button-and-queues`; found by ElWardoLoco's Preserver Decomp).

**Fixed: the game**: with 100 timed effects running, a new spell's effect never ended (`timed_events_full`: the one with the least time left
now ends early to make room). Seven answering spells at once, as from a Fireball on seven wearers of Cloak of Fear, froze the fight
(`spell_queue_full`). The spell sign on an item's box went by another item's plus (`use_sign_own_plus`; no item of the games' own shows it).
**Dev**: `test_original_faults.py`, `playtest/fillevents.py`, `ravkeys.py effect` takes a spell and charges. Byte patches only: DSCLOG and DSCLOG2 are unchanged.

**A caught thief is attacked, and at night hides first** (both games, #1424, branch `claude/caught-thief-fights`, the user's
rules). **Changed: DSCLOG, DSCLOG2, the Loader**: every failed pick starts a fight, as a hostile spell outside a fight does, so
friends, flags and an area layout's `attacked` actions follow; the move silently roll to slip away is gone. At night a
thief no light falls on rolls hide in shadows first: hidden, +20 to the pick. The Trustee's own pick (`pensasks.pick_caught`)
ends in a fight too. `USE_TAKEN`'s dead vulture code went ([played](playtest/logs/2026-12-23-caught-thief.md)).

**The enemies cast their strongest spells** (both games, #1415, branch `claude/enemy-strong-spells`). **Fixed: the game**
(`enemyspells.py`): its own enemies carry spells that they never cast:
Flame Strike in Shattered Lands, looked up by a signed byte, and Chain Lightning, Prismatic Spray, Incendiary Cloud, Meteor
Swarm, Blade Barrier and Firestorm in Wake, which gives them no weight. Now they do, and those fights are
somewhat harder ([played](playtest/logs/2026-12-23-enemy-strong-spells.md)). **Dev**: `ravstage.py`, `ravplay.py`, `RAV_FIRST` and `RAV_STRONG` of `ravdice.py`.
A box on the Options tab puts the old way back at once, in Dark Sun Recompiled too.

**A figure of his own for Count Kalkin** (both games, branch `claude/count-kalkin-figure`). **New**: the count who is to be a guest
in Draj's villa has 26 poses on the game's man in a cape, and the area editor has him for any map of either game. **Dev**:
`art/grey-isles/sl/kalkin`.

**Figures of their own for Draj's people** (both games, branch `claude/count-kalkin-figure`). **New**: Maxtlixoco, the Jaguar
Warriors, Tionaca, Tlotipec, Cocoton and Chimali each have 26 poses of their own, and the area editor has them for any map of either
game. **Dev**: `art/grey-isles/sl/`, `isles.MORE_FIGURES`; how the game draws a face and how a belt or a hem
moves with the body, in the art's README.

**A jaguar of its own for Draj** (both games, #1427, branch `claude/draj-jaguar`). **New**: the jaguar loose under the great pyramid was
Wake's small brown Aurumvorax. Now it is a spotted cat, drawn from nothing in 26 poses, with the Monstrous Manual's scores,
and the area editor has it for any map of either game. **Dev**: `art/grey-isles/sl/jaguar`, `islesrules.JAGUAR`; `figfilm.py` checks
Shattered Lands' figures in Wake ([played](playtest/logs/2026-12-23-draj-jaguar.md)).

**No pink flash on arriving in Draj** (both games, branch `claude/draj-pink-flash`). **Fixed**: each new map came up for half a
second or more in the last map's light. In Draj the market's sand was bright pink, by night other maps came up pale or
off colour, and the combat log's frame had pink specks. In Wake of the Ravager the mosaic museum had pink at night. The
Loader now reads a map's own palette from its file while the map loads (`areapalette.py`), so its light is ready before it is
drawn. DSCLOG and DSCLOG2 are unchanged. **Dev**: `playtest/arrivalfilm.py` films an arrival
([played](playtest/logs/2026-12-23-draj-pink-flash.md)).

**No yellow paint from bone, ring and studded armour** (both games, #1417, branch `claude/armor-yellow-flecks`). **Fixed**: the armour's
shades were ordered by brightness alone, with the game's golds among them, so a light fold of a Cleric's robe or an elf woman's bare shin
turned yellow, bright yellow in Wake of the Ravager. Bone and grey of the same brightness stand there now, and a brown for the one
gold in leather. **Dev**: `BONE_SHADES`, `LEATHER_SHADES` (`spritegear.py`), `test_no_gold_in_bone_or_leather`.

**Four messengers, four letters** (Shattered Lands, #1423, branch `claude/messenger-letter`). **Fixed: the game**: the messenger's scroll
changed its words with the war, even in the pack, and could be read only on the Messenger Route. Each of the four letters now has
its own messenger, met in his own time (Messenger Route twice, White Sands, the Fields of Draj), keeps its words, and is read
with Use on any map. The fourth can't be missed, and the save keeps which letters the party stopped (`messengers.py`).
**Dev**: long number 19 is the Loader's: 1,136 free flags in Shattered Lands. MAS 99 runs only at a new game's start.

**Lamps shine at night again in Shattered Lands** (#1422, branch `claude/night-lights-mark`). **Fixed: DSCLOG**: the table of creatures' own
spells (#1409) had been put between the two marks the Loader looks for, so no torch, lantern or Eternal Light Coin lit the
night, on the maps or in the party's hands. Never released. **Dev**: `test_the_marks_where_the_loader_looks` reads the marks in both helpers.

**Spells of its own for a creature of the area editor's** (both games, #1409, branch `claude/creature-spells`). **New**: **Sheet →
Magic → Spells of its own** picks a creature's spells one by one, the mod's among them (`areacasts.py`, `areaeditspells.py`):
up to 7 in Shattered Lands and 15 in Wake. DSCLOG and DSCLOG2 keep a table of them and the computer weighs, aims and casts
them as the game's: touch spells at a foe beside it, healing on itself at half its hit points. **Fixed: the game**: Harm in
Shattered Lands left its target 1d4 hit points only in the box's words. It did 3d8+3, the party's too. **Fixed**: an autosave on an
added map in Wake carries the map's own name, not "Area 47h". **Dark Sun Recompiled needs its lists for both helpers.**

**Lights and music for the area editor, and the rest of Wake's story tools** (#1401, branch `claude/map-lights-music-sky`). **New**, both
games: **Placement** gives a person a torch or a lantern (`arealights.py`), and **This map** picks the map's music (`areamusic.py`),
in Wake one track for the map and one for its fights. Wake's added maps get what Shattered Lands' had: an open or roofed sky, the
two flags that follow the night, and new questions in the game's own talks. DSCLOG2 reads a copy of `DJ.DAT` when a map has music of
its own, so **Dark Sun Recompiled needs its lists for this DSCLOG2**.

**More story memory for added maps** (both games, #1412, branch `claude/more-story-facts`). **New**: an added map's flags and counters can
use the free long numbers of the games' scripts too: 416 more yes/no facts in Shattered Lands (752 to 1,168) and 64 more in Wake of
the Ravager (640 to 704). The editor fills them first, so the single numbers stay for counters, and it now counts the numbers the
mod's own maps took for themselves. Layouts and saves made before need no change. **Dev**: `areastory.places`, `wholes` and `place`;
numbers from 200 up in a layout; `gameflags.py n214`. No helper file changes.

**No floating swords** (both games, #1411, branch `claude/weapons-in-the-fist`). **Fixed**: a thin grey hilt showed between the hand and the
blade of most races, whose hands are smaller than the one the swords were drawn for, and was lost against the ground, so the sword
seemed to float beside its owner. Each weapon now sits in the fist of every race, in every pose. A bone blade is one pale line
where it broke into dots, and a dagger seen from the side is a blade, not a hook. **Dev**: `test_no_weapon_floats`.

**Two snags in the area editor** (both games, #1402, branch `claude/editor-trigger-and-test`). **Fixed**: Cancel on a new trigger's page
leaves no trigger on the map. **Test from here** starts on the party's first step whichever member leads it.

**The party's weapons in the hand** (both games, #1406, branch `claude/party-weapon-art`). **Changed**: what the party holds is
drawn from the games' own armed people, who share its poses: 17 kinds of weapon on every race, held while walking too
(one-handed weapons hung at the belt before), a second weapon, the shield or a torch on the other arm. A magic weapon keeps its
shape and shimmers on its blade or head. **Fixed**: weapons in the wrong fist in two swings; a hole at the waist of whoever
throws; the javelin in the hand not drawn; the thri-kreen throwing from its bow and carrying one across its jaws; in Wake of the
Ravager the party stood about ten pixels right of its squares and nine below. **Dev**: `partyweapons.py` and its drawings,
`party-weapons.txt`, replace `spritemelee.py`; each picture frame has its own fixed room; `tests/test_partyweapons.py`.

**The Isles' lines read against the whole writing guide** (Shattered Lands, #1421, branch `claude/draj-isles-writing-review`). **Changed**:
23 lines of talk and narration, six item texts and Alagorn's story of the Grey Scale chest: "it", "he" and "they" with nobody
named, phrases that came up in line after line (a dead man "still holding" something), flat endings. The halflings' cure no longer
claims to be one dose when the Druid's pot holds three. The Old Watcher tells of the broken sledge only when asked about the ruts.

**A second, independent read of the Isles' lines** (Shattered Lands, #1425, branch `claude/isles-second-read`). **Fixed**: people who spoke as if
nothing had happened: the matriarch asked for the cure after her son had drunk it, her daughter treated the party she had begged for
help as strangers, Kivssan's spirit still asked for Dirssa to be unmasked, the guard over the empty cages attacked friends of the
house, and the giants' chief welcomed a party that had just killed his people. The party no longer names a year nobody told it of, and the
giants' chief says how much he pays. **Changed**: about 35 more lines, replies and Journal texts, for answers that didn't answer and two people with one line.

**Three ways a fight could stop** (both games, #1408, branch `claude/fight-freeze`). **Fixed**: an archer under Computer Control with no
arrow left and nobody in reach ends its turn: since the turn is kept for a dry quiver (2026-11-14) it shot an empty bow for ever. Scrolling the view in a
foe's turn could stop Shattered Lands for good (`FREE_LOOK` and an attack of opportunity left a number in BP, where the game's overlay
manager looks for its way back; the sequel's attack of opportunity too). On an added map, a walk trigger that asks a question or rests
now waits until the fight is over.

**Shadows as the game draws them** (Shattered Lands' new maps, the Isles' and Draj's, and the area editor; #1430, branch `claude/map-shadow-fixes`; the user's ask of a shadow
study drawn from scratch). **Fixed: the Grey Isles**: loose five-finger shadows with no cactus and cacti with none (Merchants' Isle, the
tribe's village), pale and coloured patches under rocks and huts (the Druid's isle, the cliff, the Far Sands), near-black shade under the
stones, pillars and fallen columns of the Curse Ruins, the Giants' Isle and the Fear Maze, standing pillars without the foot of their
shadow, over 200 mirrored cacti and rocks whose shadows fell the wrong way, and wall shade that was a square too short in the Fear Maze
and too long in the tunnel. **Fixed: Draj**: wall shade that ended in steps or stopped short in the market, House Tsalaxa and the pyramid, and
the pyramid's cut-off pillars and half-shadowed crystals made whole. **New: the area editor**: **Check area** names a shadow without its thing, a thing without its shadow and a
piece the game never mirrors, all three learned from the game's own maps; **Scatter** sets a cactus down with its shadow. **Changed**:

**Auto walls** follows the wall's height and where its picture ends: 72 to 95% of the shade painted on ten of the game's own maps, up
from 41 to 93% (`areashadows.py`). A layout can say what the shade drawn into a piece becomes (`"drawn shade"`).

**Fixed: grey-blue bars on the ground** of the tribe's village, Merchants' Isle, the Giants' Isle and the Collapsed Tunnel, seen
late in a visit: the game has room for 240 ground pictures and these maps showed up to 255. The Loader now puts the likest
pictures of any such map together (`areatiles.py`).

**Houses and streets in the area editor** (both games, #1399, branch `claude/map-town-houses`). **New**: **Draw → Walls** has a town: houses
with their floors, inside walls, doorways, paved courts and streets of trodden earth, built as area 11's are, on any map's own ground
and in its colours (`areahouses.py`).

**Room for more maps** (both games, #1407, branch `claude/map-numbers-to-98`). **New**: the Loader builds maps on numbers past the games' own, 46
to 98 in Shattered Lands (53 more) and 70 to 73 and 75 to 91 in Wake of the Ravager (21 more). The area editor lists a run of free
numbers on one line and proposes the highest. A map on a new number gets its source map's music and colour cycles. Both helpers'
lists of region files are longer, so **Dark Sun Recompiled needs its lists for this DSCLOG and DSCLOG2**.

**Two faults Codex's reviews of #1395 and #1399 found** (both games, #1405, branch `claude/bundle-review-fixes`). **Fixed**: a face that is
no number in one layout's `speakers` stopped the name of everyone who talks, on every map; now it is left out alone. In the area
editor, an inside wall drawn too near another could be moved off the map or on to that wall and be lost; now it moves clear, or the
editor says it is too close.

**Journal quests for the area editor's maps** (both games, #1392, branch `claude/map-journal-quests`). **New**: **Story → Quests**
gives a map its own quests on the Loader's Journal tab, opened, counted and finished by the map's flags (`areaquests.py`).
The Journal heads what was said on an added map with the map's name, not "Area 11h".

**Menus, maps by name, and doors drawn on the map** (area editor, both games, #1383 and #1384). **New**: menus and seven buttons in
place of the row of eighteen, tips and keys for the common commands, and maps picked by name and picture. A doorway or a trigger is a
box dragged on the map, and a doorway asks for its arrival squares on both maps. What to do next stands in yellow above the map.

**Stories and box texts for the named items** (#1377). **New**: Alagorn tells 28 more stories, so he knows every magic item of the
mod's (Shattered Lands), and 65 named items have a text of their own in the wide item box (both games). **Fixed**: after one story his
weapons menu lost the party's other weapons, as the game clears a script's locals when another script returns.

**Faces, sounds, festivals and the thief's XP in the area editor** (both games, #1389, branch `claude/editor-small-gaps`). **New**:

**Faces** shows every talk face with who has it; **Sounds** lists every sound with where the game plays it, and plays it;
a search has boxes for its trap, its XP and what it says while locked or empty; `if festival Dessalia` tests the day.

**Fixed** in Wake of the Ravager: a message on a new map no longer shows the last speaker's face.

**The mod's items and people in the area editor** (both games, #1385, branch `claude/editor-mod-items`). **New**: the item lists show
every item with its picture: the games' own, all the mod makes (Headsman, the bracers, the Hooded Lantern; read from the
finished objects file, so later ones come by themselves) and those the other maps define. A map can give, take, ask for, sell
and hold them (`areamade.py`, `areaeditpicker.py`). Alhena, the arena's champions, Danya and El's spirit can be placed.

**Undo and Redo in the area editor** (both games, #1376). **New**: Ctrl+Z and Ctrl+Y for the map, the Scripts window and its
boxes, and a copy of unsaved work, offered at the next start if the editor was cut off.

**The Grey Isles, area editor and pictures checked** (#1388, branch `claude/docs-isles-and-editor`). **Docs**: the last part of the
documentation review: the Isles' and the area editor's pages checked against the layouts, the code and the editor itself, about 35
wrong statements put right; new are a way through the Isles (PEOPLE.md, spoilers), every script instruction (AREA-EDITOR.md)
and every JSON key (DEVELOPMENT-AREAS.md). All 143 pictures opened, 31 retaken, two new. A save made on the Isles' maps carries on
after an update (#1351), so the warning against it is gone.

**The new spells' effects keep their names** (Wake of the Ravager, #1393, branch `claude/effect-names-room`, seen in play). **Fixed: the
game**: after some minutes of play Cat's Grace lost its icon on the EFFECTS screen and read "C" under the portrait, and Erdlu Claw
lost its name; Fogbolt, Friends, Iron Body, Undead Ward and In Pain would have followed. Their records were right after the game's own
table of effects, where the game counts the monsters' special powers left to use. DSCLOG2 now has the whole table in memory of its own
(`FX_SETUP`, 3,808 bytes of its tail), and the game its bytes back. The monsters' powers and the saves were never touched.

**Reverse Winds and the shot that starts a fight** (Wake of the Ravager, #1381, branch `claude/winds-opening-shot`, seen in play).

**Fixed: DSCLOG2**: the shot that opens a fight comes before its first round, so it still had the last fight's -5 (#1370
ended it at the first round). STINK_SWING and the combat log now count the winds only in a fight. **Fixed: the combat log**
(both games): Dispel Magic's line gives the chance the game itself worked out. It worked out one of its own, which left out the
level behind Turn Undead's fear and behind effects already gone, and so could say "dispelled" of a fear that stayed. A log joined to a
Wake of the Ravager game already running calls its effects by their own names ("Poisoned" was said for Afraid).

**The Grey Isles' rewards no longer wipe what was said** (Shattered Lands, #1378, branch `claude/isles-xp-lines`). **Fixed**: four talk
lines that give experience (the Old Watcher's bell, Kivssan's word, the relic and the signet) had "Goodbye." as their only
answer, so a level-up's windows covered the line and left only "Goodbye.". The lone answer is gone: the line now waits for a
click before its award.

**Replies on the new maps stand where the game's do** (#1391, branch `claude/reply-indent`). **Fixed**: a layout's replies are
written with their two spaces, and the menu put in two more, so every question on the new maps stood four spaces in,
the way out two. The menu now takes them as written (`kalzith.indented`).

**Even staffs, and gear for the Isles' house agent** (both games, #1387, branch `claude/even-staffs`). **Fixed**: staffs that looked like clubs. The Druid
of the Steaming Waters, Balkazar's image and Maris hold a staff of one width in every pose (`sl-1448-quarterstaff`, `sl-724-quarterstaff`,
`sl-559-quarterstaff`), and the raised staff of Mikquetzl, Wyrmias, Notaku and eight people in Wake of the Ravager is even too. **New**: House
Tsalaxa's agent in the Merchants' Isle's market has an obsidian short sword, a bow with 24 arrows and leather, and is drawn with the sword at his side and
the bow when he shoots. He can be attacked, and drops what he has.

**Lanterns of Continual Light and Continual Darkness** (both games, #1374, branch `claude/continual-lanterns`). **New**: two lanterns
for the lantern square. One shines like the Eternal Light Coin; it is in the lamp keeper's box in the Grey Isles' Collapsed
Tunnel and on Urik's dead in Wake of the Ravager's Crypt. The other spreads magical darkness as far, day and night: everyone in
it is 4 worse to hit and 4 easier to hit, nobody shoots in or out and nobody backstabs (*Combat & Tactics*' total darkness). It
starts when the false patriarch of House Tsalaxa takes his true form, and Solurnis wears it in El's temple. Where light and dark
meet both go out. Both have icons, notes in the wide item box and stories from Alagorn. **Fixed**: the map could flash a frame
of stripes in DOSBox when a night's lights took long to draw (the VGA's 256-colour bit was off meanwhile). **Dev**: an
area's `gift` knows both lanterns; `playtest/giveobj.py` gives loose items such as the lights.

**Magic for the vendors of the Grey Isles and Draj** (both games, #1372, branch `claude/vendor-magic`). **New**: the relic trader of the
merchants' isle sells a Ring of Fire Resistance (Resist Fire while worn, 15,000) and a Manual of Quickness in Action (+1 DEX
for good, 50,000). Four more are made and wait for Draj's market, which isn't in players' games yet: the Smoking Mirror (an obsidian
dagger +3 whose hit can frighten), a maca (a club +2), a Cloak of Arachnida (Free Action, and 4 better on saves against
paralysis, poison and death magic) and a Cloak of Protection +2. All keep their powers in Wake of the Ravager.

**Fixed** (Shattered Lands): anyone can read the Tome of Understanding, not only a wizard; its message fits its line.

**Icons**: the new cloaks, the ring, the manual, the Smoking Mirror and the two continual lanterns have Codex's drawings.
A party brought to Wake of the Ravager gets our icons as drawn for that game, not recoloured ones.
**Dev**: a layout's item may be a `cloak of protection` by `type`; a layout's shop may sell the mod's tome or manual, with new
items off too.

**Gear for people who had none** (both games, #1363, branch `claude/bare-npc-gear`). **New** in Shattered Lands: the high
warren's three gate guards carry a bone axe, a club and leather, Zeefram the metal polearm one Castle Guard never used, Mirlon and
Demothi a bone short sword and leather, the Trustee a club, Dinos a bone dagger; Seref, the Rogue Shaman and Merzol's three gladiators wear leather. In
Wake of the Ravager the Pyramid garden's defilers have bone daggers and the laboratory's thief guard a bone short sword.
People drawn with a weapon they never had now carry it: Karas and the nine captive gladiators a bone axe, the warren chief's daughter and Mow a
club, the Druid of the Steaming Waters and Balkazar's image a quarterstaff, Jasmine, the Sage, the arena's Announcer (his Headsman is in the Isles now) and, in Wake of the Ravager, Nnamdi a bone dagger. Arant, his
Cahulaks +1 in both hands, has no shield. The Isles' house captain is drawn with Headsman, not a spear.
New figures show the axe and club, the polearms, the short swords, the club, the bone daggers and the bone cahulaks in hand
(`npcgear.zip`), the axe, club and polearms taken from the game's own axe, club and staff. **Fixed**: three figures that did not show what their people
fight with once a gift of theirs is in the Grey Isles, or at all: the Troop Leader his quarterstaff (it drew a sword), Balkazar's Guardian his gythka,
and in Wake of the Ravager Sureshot his long sword; the final battle's Psionicist holds his dagger by the hilt in every pose, and Seref stands with his polearm upright. **Changed**: the wild muls
fight with bone cahulaks, not two clubs; Legcrusher, the monster trainer, has a plain bone polearm, and the Cahulaks +1 he carried
are Arant's; the wild muls, Hototo, Dagger, Draxans, a Templar and a Gladiator no longer carry spare weapons they never
used. People already met in a saved game keep what they had.

**The Cloak of Displacement, and the giants' chief** (both games, #1369, branch `claude/cloak-of-displacement`). **New**: the ruler of
the Grey Isles' fear maze wears a Cloak of Displacement: the first attack on its wearer in a fight misses, whatever its roll,
then AC 2 better and +2 on saves, as the *Dungeon Master's Guide* has it. It keeps its powers in Wake of the Ravager.
Its icon is a cream cloak with blue glints, the wide item box names it whole with a note of its own, and
Alagorn tells its story.

**Changed**: strike the giants' chief and all seven other giants join him; killed, he
drops the 800 ceramic pieces he pays for the silt spawn, if he hasn't paid them yet; three of the others carry a fruit. **Dev**: an area script's `fight` may name several groups at once (a
second `fight` in one script brings nobody).

**The chance to hit from a stack of no arrows** (Shattered Lands, #1368, branch `claude/empty-quiver-preview`). **Fixed**:
with the attack pointer over a distant enemy, a bow whose arrow stack holds none no longer shows the bow's chance, as the game
says "Out of ammo"; it shows the melee weapon's (`quiver.loaded`). The games take an emptied stack away, so only an edited or
damaged save has one. Wake of the Ravager still shoots from such a stack, so its label keeps the bow's chance. **Docs**
(#1371): CHOOSE A SPELL offers at most 17 first-level wizard spells, not 18; the grid has room for 18.

**The writing review of Draj and the Isles** (Shattered Lands, #1478, branch `claude/draj-isles-lines`, issues #1464 and #1465, Daaki's yes
of 2026-12-23). **Changed**: 124 lines of talk, replies, narration and item notes, after a second review against the style guide's 21
checks. Six are said only while they fit now (a captive doesn't name a dead slave master, the queen isn't asked about a basin
whose priest is dead, the house gate is barred at night to friends too). **New**: Hadra says what a skimmer is, and the Skimmer
Pilot how one crosses the silt. **Fixed**: only one captive in Draj's old pens answered questions, and on a full map he wasn't
there; all four do. With new items off, nine lines no longer name an item that isn't given. **New: the layouts**: `without gifts`,
the words for a gift that is off ([DEVELOPMENT-AREAS.md](obsidian-edition/DEVELOPMENT-AREAS.md)). **Dev**: `test_lines_fit.py`.

**Hadra's talk in the shape of the games' own** (Shattered Lands, #1495, branch `claude/hadra-talk-shape`, issues #1488 and #1491), a
trial for the other talks. **Changed**: Hadra's questions stay open, as at the games' own quest givers. The party can ask
what the job pays, refuse politely or rudely and come back to it, tell her about Toma without proof, and take her last 300 ceramic
or leave it with her; Garr remembers which. **Fixed**: with Toma killed (#1488) she still paid for a brother alive, and stood
by an empty bed; now she hears that he is dead, or won't believe it without his cord. With the cord dropped on the ground (#1491)
Toma and the Cliff took it for delivered; they go by what Hadra was told now. Toma, once
he has said his name, isn't asked for it again. **Dev**: a line of a talk can hold 20
answers, eight showing at once (`areastory.most_shown`); a quest's `turns` says how else it ended (`quests.py`).

**The dead of Draj stay dead** (Shattered Lands, #1497, branch `claude/draj-deaths`, issues #1489 and #1490). **Fixed**: whoever the party
killed in Draj was back on the next visit, and others spoke of them as alive: Ylakez's messenger asked after her and the party could
say that she was fine, and Tlotipec wondered whether a slain Ydris knew where he was. Fifteen people and three pens of captives are
remembered now, with lines for it (Daaki's yes), and a quest that hung on one of them closes in the Journal with a word on why. The
Alliance's wizards fight back when one of them falls at the first blow. The four captives in the old pens no longer remember the
party's escape: the Trustee says that everybody else there was killed. **New: the layouts**: `fight` in `killed` calls only those still
here ([DEVELOPMENT-AREAS.md](obsidian-edition/DEVELOPMENT-AREAS.md#creatures-that-see-are-attacked-catch-a-thief-or-are-killed)).
**Dev**: `test_draj_deaths.py`.

**Two more who spoke of Draj's dead** (Shattered Lands, #1500, branch `claude/draj-names-the-dead`). **Fixed**: with Tlotipec killed,
Xicotencatl still said "Tlotipec told me about you."; he wants proof from the party then, as from anybody else. With Xicotencatl
killed, Chimali still said that he trusts the party; she has another greeting for it. **Dev**: `test_quest_deaths.py` reads every line of
Draj that names somebody the party can kill, by name or as "your father" and the like, and lists the ones that stay true with the reason.

**Three small faults in Draj** (Shattered Lands, #1500, branch `claude/draj-names-the-dead`, from the bug hunt before 3.0.0). **Fixed**:
Pehtucl, killed after he gave the key for Count Kalkin's letter, had "Your 1,000 ceramic" in his purse, though the party never paid
him. The villa's back door asked twice whether to let the people in, when its watch had been paid and then killed. House Tsalaxa's
half-giants had a monster's race on their sheets, and so counted as man-sized: weapons rolled their small dice against them, and
cahulaks could tangle them.
**Dev**: `SmallThings` in `test_draj_deaths.py`.

**The Isles' quests close in any order** (Shattered Lands, branch `claude/isles-quest-order`, issues #1453, #1454, #1456, #1458 and
#1459). **Fixed**: the matriarch's daughter, killed at the outpost, came back as the messenger; a house guard brings the plea then.
The sister heard her brother's message from a party that had never spoken to him. With the bloom taken first, the Old Gardener could
not be given the Watcher's message. The raid on the docks counted as won when it began. Toma, cured before the party could carry
his tally cord, never gave it, and Hadra's quest stayed open. **Dev**: `test_isles_quest_order.py`, a test for each.

**Draj holds in whatever order it is played** (Shattered Lands, branch `claude/draj-story-order`, issues #1451, #1452, #1455 and #1457).

**Fixed**: Count Kalkin took a letter though the speaker's pack had no room for his gems; now nothing changes hands until they fit. Ylakez
met for the first time after the basin had stopped was never counted as met, and her messenger's quest stayed open. She remembered
asking for her father's life though the party had left before she did, and Cuetzal's replies knew of a family and of grain nobody had
spoken of. About twenty more places took for granted what the party may never have heard or done: the serf in Teaquetzl, Balint,
Ydris, Tlotipec, Xicotencatl, Chimali, the queen, her warriors, the high templar and the hall's priests. Ydris has an answer once Balint
is dead, and his quest ends when he turns the party away. **New: the layouts**: `offer`, a talk's trade that gives everything or
nothing ([DEVELOPMENT-AREAS.md](obsidian-edition/DEVELOPMENT-AREAS.md)), in the editor too. **Dev**: `test_draj_told.py` plays the
talks in every order.

**Count Kalkin, Kurzak and an unsent letter in Draj** (Shattered Lands, branch `claude/draj-kalkin`). **New**: Kalkin, who wrote to
Pehtucl in the messengers' scrolls, is a guest in House Tsalaxa's villa with two guards of his own. What he says goes by which of
the four letters the party stopped. His letter to Tectuktitlay (`messengers.UNSENT`, object 30063, read with **Use** from the pack)
can be stolen, fought for or left alone, and given to Izel or to Pehtucl. Izel then has the slave pens, and Pehtucl and Kalkin share
a cell. Kurzak, if the party spared him in the escape, sits in chains there and can have his keys back. His own scrolls buy the
party a bed next door. Kalkin's Necklace has Mind Bar while worn, in Wake of the Ravager too. A tenth Journal quest. **New: the
layouts**: `{"here": 29}` (a stock person still on the map) and `{"letter": 1}` (a messenger's letter stopped). **Changed**: 37 of
Draj's lines after a second reading, and "The grain", the captives and the cells know the letter's outcome. Everybody in Draj answers a caught
thief in words of their own (`caught`). **Fixed**: people on a
borrowed body kept its own weapons and armour beside those given to them (`test_nobody_wears_two_of_a_piece`); an item made of a stock
power came to Wake without it for Mind Bar, Cell Adjustment and Energy Containment, whose names differ there (`SPELL_ALIASES`).
**Dev**: `test_draj_kalkin.py`; a number given to two maps in `areas/*-numbers.json` fails a test (`test_no_number_is_given_twice`).
[Played](playtest/logs/2026-12-23-draj-kalkin.md).

**The City of Draj opens to players** (Shattered Lands, #1429, branch `claude/draj-opens`). **New**: the seven layouts move from
`draj/areas/sl/` into `areas/sl/`, so every Shattered Lands game has the chapter once its last battle is won: the market (46),
House Tsalaxa's villa (47) and the great pyramid (48), and additions to the slave pens, sewers, fields and Teaquetzl. **New items**:
Maxtlixoco, the high templar, drops Moonlight, the Jaguar Helm (+2, Blur) and Moonscale (three pieces, +1), and his golem's heart
becomes Stoneheart, a mace +4, at the Obsidian Smith's. Moonlight is an obsidian long sword +2 by day, +4 with a second damage die
at night, and in its owner's hand it shines as the Eternal Light Coin does (`moonlight.py`). All cross to Wake of the Ravager, and
Codex drew the icons. **Changed**: Pehtucl is alive in Draj whatever the party did, and remembers it (Tectuktitlay raised him), so a
party that killed him can threaten to do it again (a d20 against the speaker's CHA);
Maxtlixoco has a 15th-level templar's scores, seven spells and one Elite Guard fewer at his side; twenty lines after the writing
review; the people say "sorcerer-king" or "Tectuktitlay", never "king". Whoever is struck, or catches a hand in his pocket, fights
with his whole post. The golem is a figure of ours in black glass, so Draj needs no file of Wake's. **New: the layouts**: a merchant
may talk first and open the shop from an answer (`shop`), and items may be a `bone helm` or `moonlight` by `type`, which the
editor's **Keep item** keeps. **Fixed**: a scene in place of a stock one shows its narration under the emblem, not under the last
speaker's face; a worn item's spell stays with the one of the game's people who wears it (the Jaguar Helm's Blur went to a Jaguar
Warrior, and on a second visit to nobody). **Docs**: the features, playing, people, items,
patch notes and manual pages cover the chapter.

**Draj's market has its people** (City of Draj, part 2, #1356, branch `claude/draj-market`; kept out of players' games). **New**: by
day and by night the market has its own crowd, with guards who ask questions and an alarm that dies down.

**Fixed: new areas** (both games): the last thing someone says before attacking now waits for a click (it was wiped as the
fight began, on two of the Grey Isles too), a shop shows its own seller's face, and a crowded map no longer leaves someone
out. **New: the area editor**: someone who talks first and fights later can carry loot.

**Last words wait for a click** (new areas, both games, #1380, branch `claude/last-words-wait`). **Fixed**: when someone's last
line gives experience, starts narration or sends them away, a level-up or the next box wiped what they said before it
could be read. Every line without answers now waits for a click first, as those before a fight already did.

**Kurzak's door repair checks each leaf** (Shattered Lands, #1365, branch `claude/kurzak-door-leaves`). **Fixed**: the
repair of the pens' barred doorway (`kurzakdoor.py`) counted the door's leaves together, so two open records of one leaf
passed for both. Each leaf must now be there exactly once. No save is known to have hit it.

**Draj's old slave pens, House Tsalaxa's villa and the king's pyramid have their people** (City of Draj, parts 3 to 5,
#1386, branch `claude/draj-villa`; kept out of players' games). **New**: Balint's hidden grain and three buyers for his tally, a
tunnel out of the city, a hidden school, the pens' last captives, the Veiled Alliance under the pyramid, the queen's
bargain and the basin that feeds the king. The Great Sword +3 moves from Balkazar's chest to the villa once the chapter
opens. **Fixed: new areas** (both games): a scene that stands in for one of the game's ends as it did and gets a script of
its own where there is no room, new people come to the game's own maps on every arrival, and a pen's gate is called one.

**New: the area editor**: an encounter of several groups, a fight that calls other groups, `voice`, `hurt`, `remove`, an
`empty` line for a searched chest, and people taken off a map for good once a test holds.

**The City of Draj's endings** (part 6, #1395, branch `claude/draj-endings`; kept out of players' games). **New**: the way home
by the grate goes one of three ways, Teaquetzl hears what became of the city and takes in those who got out, a templar's
robes open doors, the market's obelisk gets its gem back and gives Llod's Rod a seventh stop, and the Journal has eight
quests. **Fixed: new areas** (both games): the talk log and the Journal name the people of a new map, not whoever has
their face in the game's own places (Draj's Chimali was "Old One-Eye"), and the Journal names the map. **New: the
layouts**: `"like"` in a sheet lets people of different figures share one of the game's 12 free character sheets
(Draj's market needed 13, and the last ones never came), `obelisk`, and `speakers`.

**The City of Draj played from end to end by three parties** (#1410, branch `claude/draj-fights`; kept out of players' games).

**Changed**: the end is a real fight. Maxtlixoco has two Elite Guards, two Moon Priests who cast and whoever stands near, his
golem brings two Elite Guards and can't be poisoned or held, and more of the king's and Ydris's men wait at the grate.

**New**: the Obsidian Smith sells the Smoking Mirror and the Maca, the Cloak Seller two magic cloaks. **Fixed**: a dozen lines and
awards out of order, and guards who stood idle after an alarm.

**Draj's three maps are 46, 47 and 48** (#1414, branch `claude/draj-map-numbers`; kept out of players' games). **Changed**: they were
17, 23 and 32, and a player's own map on one of those would have been left out once Draj opens.

**A member dropped from the party no longer takes the others' weapons along** (#1418, branch `claude/draj-casting-plays`). **Fixed** (both
games): the game leaves a dropped member's record in its slot, and after an area change its item lists point at other people's
items. The Loader mended those lists as if the member were there: a party member's weapons could go for good (since 2.21.6), and
"take all" could hand loot to nobody. Such a slot counts as empty now (`GameData.in_party`), so its dances, fights and lost items
are out of the dice log too. **Dev**: `playtest/castfight.py` plays a fight with spells by a plan file. The end of Draj played by a
party that casts and by parties of three and two.

**Kurzak sells weapons** (Shattered Lands, #1362, branch `claude/kurzak-broken-weapons`). **New**: once bribed, Kurzak sells a
party with a Broken Weapon another plain one of any kind that can break, at twice a merchant's price and never under the 40
ceramic pieces of his flask, half on a won haggle; he takes the broken one (`kurzakweapons.py`). **Fixed**: a broken
weapon handed over no longer writes an item report (`itemwatch.py`). **Dev**: `playtest/breakitem.py` breaks an item.

**Three bugs the docs review found** (#1364, branch `claude/loot-celgor-area-order`). **Fixed**: Celgor wears his own grey
mantle in the arena's opening show again (Shattered Lands; his dagger had given him the stock Defiler's figure,
`celgor.py`). In the area editor, "Choose loot" works on a chest that has none yet (`areaeditstory.py`). A map of a
player's own that uses the number of one of the mod's maps is the one left out, with a line saying why; before, it
could push out the mod's maps (`areas.py`; `areas/sl-numbers.json` names each shipped map's file). Both games.

**Four magic items move to the Grey Isles** (Shattered Lands, #1361, branch `claude/isles-item-moves`). **Changed**: Greenbright
goes from Arant to an old grave in the burial court of the ruins of the curse, the Boots of Speed from Dagger to the
trapped chest in the fear maze, Headsman from the arena Announcer to the captain of House Tsalaxa's guards, who had no
weapon, and Pehtucl's Ring of Protection +1 to Dirssa, the tribe's false chief, who wears it in his true shape. Without the Isles they stay with their old owners. The wizards' Bracers of Defense change: Dagolar's AC 2 pair is now AC 5, and Wyrmias's AC 5
pair AC 4, the same as Balkazar's, as Dagolar is met much earlier. **New**: a second Eternal Light Coin, on a skeleton in the
giants' cove. **Fixed**: a find in the new maps said "You can't carry any
more!" when the party already had the same item, and could be taken again and again; the area builder's `quantity` condition
counted no higher than one for the same reason. The game's plain scenery can be searched (the eye never found it).
**Dev**: a trapped find with `skill_xp` may hold items; an actor with `unmasked` gives its `loot` to the true form; someone who loses a moved item is drawn with the weapons they have left.

**The Grey Isles' items cross to Wake of the Ravager** (Wake of the Ravager, #1366, branch `claude/isles-items-to-wake`).

**Fixed**: the party transfer didn't know the item types and names that the Isles layouts make, so Grey's Scale's chest
and helm and the silt runners' Javelin and Short Sword came across as nameless keepsakes that couldn't be worn or
wielded, and the Isles' quest items (the Skimmer Key, the Halfling Cure and the rest) lost their names. Now each item
keeps its name, and a changed type takes a sequel type that fits it (material, slot, damage, AC; a weapon of the kind
its name says): Grey's Scale's chest becomes the metal chest armour of AC 3 (plate's) and its helm the sequel's metal
helm, both still +2. The Javelin and the Short Sword are the mod's own obsidian javelin and bone short sword (below), so they cross as those.
Items from an earlier transfer are made again. **Dev**: `areaitems.sl_made` reads them back from the layouts, the
slots the Loader keeps and its copy of `GPLDATA.GFF`; `tests/test_ravitems_isles.py`.

**The Grey Isles' foes carry their gear** (Shattered Lands, #1359, branch `claude/isles-people-gear`). **Changed**: nobody new in
the Isles carried anything. Now the silt runners fight as *Terrors of the Desert*'s (claws 1d3, 1d3, bite 1d6, move 48). Their
spearmen carry a bone polearm and an obsidian javelin (a new item and picture), their leaders a bone short sword and a
wooden shield (AC 5 with it); both strike once with the weapon and then bite. The pens' guard and the house guards carry the bone polearm they are drawn with
and take their AC from the leather they wear (chest, arms, legs: AC 7). The house's captain wears a second Inixhide with
leather arms and legs. The house's soldiers (the guards, the captain, the gate watch, the agent) have the arena guard's
abilities (STR 17, DEX 18, CON 18), so the armoured guards fight at AC 3 and the captain at AC 2; the giants' chief keeps
the book's 2d8+8 with no giant STR on top. Some runners, guards and raiders carry a guava or grapes, as the slave pens'
templar does. **Docs**: trying an example layout moves all eleven Isles layouts out together. **Dev**: a layout's creature
`stats` may set `abilities` (six, 3 to 25), and a profile marked `armed` strikes once by weapon. A peaceful or talking
creature can carry loot once a fight or an ambush names its group or its own talk turns on the party
(`areastory.fought`); the editor shows its loot list then. The Isles' item pictures gain `javelin`. A layout item may
take one of the Loader's own weapon types (`"type": "javelin"`, `"bone short sword"`): the javelin and short sword are
those, so weapon specialization counts them and they hit as the mod's (1d6). **Fixed** (the docs review): the matriarch
takes the cure before her pact and ruler greetings (the cure was lost if the ruler died first); killing the pens' guard
gives the key even after the shaman told the word; the soldier kanks, giants' herder and chief, wood golem and runner
leaders take their right sizes; the wood golem, the giants' chief and the captain have profiles (fighters' saves, no
donor resistance).

**Our creatures in the arena** (Shattered Lands, #1349, branch `claude/arena-new-creatures`). **New**: a pair of silt runners, one
bare-handed (claw, claw, bite) and one with a bone polearm and an obsidian javelin, joins the two muls and two halflings of the arena's second
trip. The random fights draw on the Isles' beasts too: one pick in five from the sixth trip on, one kind a fight, the
number of foes as before (`arenafoes.py`). **Fixed**: a change to the Isles' pictures alone now makes the objects' copy again.

**The Chitinward's plus lowered** (both games, #1360, #1370, branch `claude/chitinward-lower-plus`, Daaki's ask). **Changed**: the
thri-kreen's own armour has no plus in Shattered Lands (it was +1) and is +1 in Wake of the Ravager (it was +2, its
chest still of Free Action). Every piece's own AC is 1 now, as leather's (the arms and legs had none, so without a plus
they would have done nothing): the full set takes a thri-kreen from AC 5 to 2 in Shattered Lands (was 1) and to −1 in the
sequel (was −2). A saved game's pieces change as it plays (`worldgear.mend_items`, `ravgear.mended_shell`), an older
save's on its way to the sequel too. The champions' Tohr-kreen, who wears the chest, is AC −2 (was −3). The prices are
plain metal armour's in Shattered Lands (chest 1,500, arms and legs 3,000 each; were 10,000 and 6,000), and 8,000 and
6,000 in the sequel (were 30,000 and 20,000).

**The Grey Isles, Acts 2 to 4, ship** (Shattered Lands, #1353, branch `claude/grey-isles-ship-acts-2-4`). **New**: the
seven later maps (merchants' isle 36, Tsalaxa outpost 24, the tribe's village 16, the Druid's isle 25, the giants'
isle 37, the ruins of the curse 12, the fear maze 21) move from `grey-isles/areas/sl/` into `areas/sl/` with the
staged tunnel and Cliff, so every Shattered Lands game builds all four acts and the zip ships them. The Druid's
Grey's Scale chest (scale +2, AC 5 better, Resist Fire while worn) and helm (+2, AC 3 better) are real armour, not
stand-ins; the editor's items gain **material** and **power** (a worn item's spell). The war band at the last battle
has the game's Village Hero's strength (level 9, 46 HP, THAC0 12, three attacks in two rounds). **Changed**: three
talk lines shortened to fit their boxes; the matriarch's plain "It's dead." no longer shows beside the longer one.
**Docs**: the manual's Grey Isles, features, people, items, area editor, route notes and patch notes cover all four
acts; the staging page and its handoff tables moved into `areas/sl/README.md`. **Dev**: the Act 1-only tests and
`trial.py` cover all ten areas.

**Two fixes from Codex's review** (both games, #1355, branch `claude/pointer-and-walk-timer`). **Fixed**: with a damaged game file,
the pointer in the scenes could vanish or show a wrong colour; the mod's plain arrow is drawn instead (`scenepointer.py`,
#1346). Someone new, or someone given a new script, who starts to walk where a person had stood still is no longer stopped
at once: the half minute before a stuck walk is taken back starts again for them (`stuckwalk.py`, #1341).

**Gaps and stray pixels in the class outfits** (both games, #1322, branch `claude/outfit-pixel-fixes`). **Changed**: every human,
half-elf, halfling and Mul Druid, alone or in a mix of classes, wears one long green cape in every picture. From the
front it wraps both arms down to the wrist and shows its black lining. Each keeps the tunic it had, the human man his
leafy collar over the cape and the Mul one bare shoulder. In Wake of the Ravager green cloth shows four shades, not
three (`ravdress.py`). **Fixed**: the Mul's tunic keeps its top in two
swings, halfling Psionicists keep their trousers seen from behind, the half-giants' tunic no longer all but goes in the
low swing, and the elf, half-elf and half-giant Fighters' white shoulder guard no longer comes and goes. The human woman
Thief's hair stays inside her hood. White dots and grey beads on the halflings, bracer metal on the half-giants' bare
wrists, small holes, loose scraps of cloak and sleeve, the piece of hood before the Mul Thief's face, and the half-elf
woman's dark ear tips (since #1226) are gone (`outfitrepairs.py`).
**Dev**: `playtest/outfitpose.py` holds party members in one picture of an outfit in either running game. The pages on
outfits tell of the cape, and what it hides from behind. The manual's search index has a line for each section, so two
branches that change different pages no longer conflict in it (branch `claude/druid-cape-docs`).

**A detailed code audit** (both games, #1347, branch `claude/deep-code-audit`; [the report](reports/audit-2026-12-22.md)).

**Fixed: starting the games**: Wake of the Ravager starts again when Play is pressed a second time in the same Loader window.
The Options tab shows the engine the next start uses (DOSBox-X looked chosen while Dark Sun Recompiled started), a click on it
is saved, and Dark Sun Recompiled can be chosen there. Wake's saves made from GOG's own shortcut are copied into empty slots
(`ownsaves.bring_cloud`). On Linux and macOS, GOG's DOSBox that can't run there says so in plain words. A start short of disk
room leaves no area naming people the game can't find. **Fixed: both games**: NPCs' weapons and shields keep their colours in
every area; Arant's guards, the elven evenings and Madame Larissa's menu behave by night. **Fixed** (Shattered Lands): an earth
cleric wields the Great Axe +3. **Fixed** (Wake of the Ravager): the dice log calls Turn Undead and Conjure Fire Elemental by
their own names, names the higher priest spells' and psionic powers' rolls, counts Blur, Impeded, Heat Exhaustion, Berserk,
Life Drained, Soothe, Fogbolt and Nauseated in the chance to hit, and says an Enlarged target is too big for Hold Person; the
three bags show shut and open; the Greater Earth Elemental's moss and Magnolia's trousers stay green.

**Fixed: new maps**: a group's deaths are counted when someone falls, not at every swing; no empty box between two messages;
people and triggers on maps the Loader adds scripts to are built; whoever gives up a weapon to a new map isn't drawn with it.

**Fixed: the area editor**: moving something below a drawn cliff (Wake) changes nothing else; the map waits while a dialog is
open; Scripts and Save ask before they drop or write over work; Scatter's pieces block the way and keep clear of people and
narrow ways; Cliffs takes steep sides and the map's edge, leaves no loose chips or unseen blocked squares, and leaves the plain
round an enlarged plateau open; painting another area's wall leaves the walls already there alone; a test of how many the party
has survives the text page; a world gift can be given on a map without new art. **Changed**: starting with new maps takes about
half the time; Check area says when a map has no way in, lists scenes behind a visit or a question as ones to miss, and Check all maps
names any map that can't be built; actions after a talk, which never ran, are refused.

**Saves made on the new maps stay right** (both games, #1351, branch `claude/steady-map-numbers`, from
[the audit](reports/audit-2026-12-22.md)). **Fixed**: a save names each talk, way out, person, door, search and item of a new map by a
number, and the Loader gave those out in order at every start. One more map, trigger or Loader script moved the rest, so a save
made on the Cliff could find both ways out dead. Each part now keeps its number (`areanumbers.py`, `areas/sl-numbers.json`).
**Dev**: after a change to a shipped map, run `python -m dsloader.areanumbers GAMEFOLDER --other OTHERFOLDER`.

**All 35 Grey Isles figures redrawn** (#1286, Shattered Lands and Wake of the Ravager's sheets). **Changed**: every
Isles figure is drawn again in the game's own style, with new anchors. In Act 1 that is the salt trader and his guard,
the sick crewman, the silt runners, the kanks, the wall-walkers, the floaters and the Watcher. No helper changes.

**Reverse Winds, Turn Undead and two helms** (Wake of the Ravager, #1352, #1370, branch `claude/winds-turning-helms`, from
[the audit](reports/audit-2026-12-22.md)). **Fixed: DSCLOG2**: Reverse Winds' -5 to missiles no longer carries into the next
fight, and ends with the winds with New spells off too. The Cloud Helm and the Helm of Might give the AC 1 that every helm
gives. Dispel Magic weighs Turn Undead's fear at the turner's priest level (recorded as spell 306, not 310).

**The slig is large** (Shattered Lands, #1354, #1370, branch `claude/book-sizes`, Daaki's choice from
[the audit](reports/audit-2026-12-22.md)). **Changed**: the Slig is large, 7 feet as *Terrors Beyond Tyr* has it (p. 98),
man-sized before: weapons roll their dice against the large (a long sword 1d12, not 1d8), and the cahulaks and the trikal
can't tangle one. Wake of the Ravager has no slig. Both mastyrials stay large though the book has them smaller, as the
game draws them taller than a half-giant. **Docs**: the audit's report said the Terror Blade does 2d4 in Shattered Lands.
It does 1d4 in both games.

**The README shortened, weapons in one place** (#1343, branch `claude/docs-readme-and-weapons`). **Docs**: the two DOSBoxes and Dark
Sun Recompiled with its wide view have pages of their own (`ENGINES.md`, `RECOMPILED.md`), with a short section for each left
in the README. The magic weapons by class tables are on the items pages, one for each game. Each class's weapons are listed
in full once, under "What each class may use". **Dev**: `tests/test_classweapons.py` checks that list, and the clerics' by
sphere, against the game's item types and the Loader's class rules.

**The docs tested** (both games, #1342, branch `claude/docs-tested-2026-12-22`). **Changed**: the manual's search finds the words
players type (quicksave, hotkeys, revive), whole questions, and each word of the glossary (`manualsearch.js`). **Docs**: about 80
wrong statements put right, and new sections in the player's guide: falling, dying and raising the dead, leaving a fight,
difficulty and common questions. Steps for Linux in the README. What was tested, and what is left open:
[the report](reports/docs-review-2026-12-22.md).

**Dev: the Druid's isle and the giants' isle laid out like the game's own maps** (#1305, #1309). The staged Act 3
maps, with a map able to borrow Shattered Lands' cliffs in its own colours.

**The kank, the giants and the heir's bed redrawn** (Grey Isles, both games, #1337, branch `claude/heir-in-bed`). **Changed**:
the kank is a giant black ant with six long legs, no longer a recoloured beetle. The giants' legs pass each other when they
walk sideways. Their chief wears the crown and string of teeth of his portrait, and is a little larger than his people. The
sick heir lies in a bed like the game's own patient's, and tosses and turns in it (`isles.RESTLESS`).

**New maps entered from Tyr** (area editor, both games, #1334, branch `claude/doorway-from-tyr`). **Fixed**: a new map with a
doorway from Tyr was left out of the start ("Unexpected end of MAS 50") since the feyrs came to its streets, as was one
entered from any other map whose script the Loader adds to (54, 55 and 65 in the sequel; 4 and 26 in Shattered Lands).
The doorway now goes before such a script's first command (`areas.doorway`).

**Eight open issues** (#1338, branch `claude/open-codex-issues`). **Fixed** (both games): a Battle Dancer's dance and Wild
Fighting end with their fight even when the next one's first rounds were lost from the log (#1333). The log tells a
preserver who knows more spells than INT allows the limit as well as the count (#1324). A new map's wells and borrowed
fire rings work with no `actors` in its layout (#1329). **Fixed** (Shattered Lands): a write refused during Dinos's meal
no longer leaves part of the party unrested (#1307), and Hayneedle's script edit leaves a cut-short script alone (#1335).

**Fixed** (Wake of the Ravager): the log names Fermin's Dusk Robe for its +1 on saves (#1312). **Docs**: when Windows
can ask again about a downloaded file (#1331), and what the arena's body holds (`worldgear.py`, #1316).

**A memory pass** (both games, #1345, branch `claude/memory-pass-dec-22`). **New: Wake of the Ravager**: the Loader watches the
game's memory as it does Shattered Lands', so a crash report gives it and the log says to save and restart when it runs
low. **Fixed**: Celgor's show could write past the game's table of 192 effects, or undo an effect the game changed at that
moment; Kurzak's door was looked for in DOS's own memory while the map was away. **Changed**: the area editor's undo list
takes 5 MB for 40 steps on the Merchants' Isle, not 151, and a step is quicker. **Dev**: every map toured again and again
in both games ([the figures](reports/memory-pass-2026-12-22.md)).

**The mod's figures in the area editor** (both games, #1323, branch `claude/redrawn-in-editor`). **Fixed**: the editor showed
Wake of the Ravager's old figures, and a Shattered Lands map that borrowed one got the old one. Both have the redrawn
figures now, and the weapons people carry. **New**: Celgor (3150), the thri-kreen's body (2666) and Tyr's small feyrs
(7000) can be placed in either game (`areaart.modded`, `celgor.py`).

**Borrowed torches and wells work** (area editor, both games, #1319, branch `claude/borrowed-torches`). **Fixed**: torches,
candles, braziers, wells, fire rings, shutters, wardrobes and chests taken from the other game came as pictures only.
Now Use lights a torch or puts it out, a well gives a drink, a fire ring a rest, a chest opens, and Look names each. They
light the ground at night, as recoloured lights of the same game now do too. Their shade no longer turns pink. A
game's own wells work on a new map without a script (`areaart.py`, `worldlights.py`). **Fixed** (Shattered Lands, Day
and night): a candle or candelabra that is out no longer lights the ground.

**Scenes the party can miss** (area editor, both games, #1318, branch `claude/missed-story-check`). **New**: Check area
shuts each trigger drawn across a way and walks the map from every arrival. If the party still gets to the other side,
it names a square on the way round. `missable` in the trigger's instructions silences it (`areaways.py`). It also
warns of four or more people, creatures or beds in even rows, which the games' own maps do once each (`arealook.py`).

**Figures on film** (#1325, branch `claude/figure-film`). **Dev**: `playtest/figfilm.py` films a test fight in either game and
lists which of an Isles figure's pictures were drawn, checked pixel by pixel against the art. All 35 redrawn figures
were filmed with it ([log](playtest/logs/2026-12-22-figures-on-film.md)).

**Tyr no longer stays black by day** (#1320, branch `claude/tyr-day-black-screen`). **Fixed**: the elven evenings (#1314)
ended the area's own script early in both games. In Wake of the Ravager the screen was then never lit on coming into
Tyr by day, and in Shattered Lands' Elven Caravan one place of the game's own, at (8, 88), did nothing. The evenings'
script now goes back to the area's with 19h (`elvenevenings.py`).

**Elven evenings** (both games, #1314, branch `claude/elven-evenings`). **New**: with Day and night on, from 18:00 to 06:00
elves dance round a fire at Shattered Lands' Elven Caravan and in Tyr's Shadow Square, and an elf throws dice with the
party for 5, 20 or 50 ceramic pieces. In the caravan Madame Larissa reads the moons for 50, and tells of something the
party has yet to see to. In the square a Night Trader sells twelve scrolls, potions and fruits no shop of the sequel
has. The day's people and shops all stay. No saved number is used (`elvenevenings.py`). **Fixed**: a game saved in Tyr
with feyrs about keeps their hooks (`tyrfeyrs.py`: they had no entry point, by which a save keeps a script's part). The sequel's scripts
for the feyrs and the elves stay out when their objects could not be made (another mod's file with their numbers).

**Shade in the right colours on entering an area, Wake of the Ravager** (#1310, branch `claude/wall-shade-area-change`).

**Fixed: DSCLOG2**: after a move to another area the shade beside walls and under figures was drawn through
the last area's table of darker colours, as pink or black specks, until the party walked. The table is now
made for the area the party is in, looked at while the view stands still too, and the view is drawn again
when it changes. Areas that turn more colours round than most (the mosaic museum) no longer have it made
again every second. Shattered Lands draws its walls' shade into its ground, and was not affected.

**Docs** (#1302, branch `claude/thieves-tools-ring-note`): the module index says the party keeps old Thieves' Tools, renamed and
repainted (#1289), and `ring.py`'s note on its item history no longer names a report that is gone (#1300).

**The area editor's Scripts window has pages for This map, Visits and Hours** (#1296, branch `claude/area-settings-pages`): the
sky and night flag, arrival squares, needed maps and shared flags, who may be there when the party arrives, and the
game's own people by the hour. A disguised figure's unmasked stats are on Placement. Talk lines can have names
(`Line @thanks`), Check area warns of a bare map, and a layout is saved in one format whose changes read as a few lines.

**People the party killed stay dead when the hour brings the others back** (#1296, branch `claude/area-settings-pages`). A group's
`shifts` can name a counter (`"left"`, on the **Hours** page) that keeps how many of them are alive, in both games.

**The area editor knows the hour** (#1292, branch `claude/area-hours`). `if hour 6 18` makes a talk, answer, trigger or
scene keep hours. A layout's `shifts` take some of the game's own people off their map, or to another square, outside
the hours given, in both games ([DEVELOPMENT-AREAS.md](obsidian-edition/DEVELOPMENT-AREAS.md#linked-maps-and-the-clock)).

**Cliffs and coasts drawn by hand** (#1304, branch `claude/cliff-brush`).

**New**: the area editor's **Cliffs** turns an outline or a line into a coast, a crag, a rock face or a rim, laid by the
game's own rules over your map's ground, in both games ([AREA-EDITOR.md](obsidian-edition/AREA-EDITOR.md#draw-cliffs-and-coasts)).

**Copy a piece, and does it look like the game** (#1303, branch `claude/area-look-tools`).

**New**: the area editor's **Copy a piece** takes a house, a ruin or a cliff from any map of either game and sets it on
yours, in your map's colours. **Check area** now also warns of wide empty edges, mirrored halves, repeated rooms,
evenly spread scenery and plants over walls, each measured against the games' own maps
([DEVELOPMENT-AREAS.md](obsidian-edition/DEVELOPMENT-AREAS.md#pieces-of-the-games-own-maps)).

**The area editor's Test from here** (#1288, branch `claude/area-test-here`).

**New**: a click on the map starts the game with the party going to that square, at the hour and with the story
flags you tick, in either game. The map needn't be saved first, and saves made in a test aren't kept.

**The area editor adds to the games' own talks and scenes, and checks all maps together** (#1285).

**New**: a layout can add scenes to an original script in either game (`hooks`), bring its own people into one
(`spawn`, `send`) and ask questions that read and set flags in a Shattered Lands talk. **Check all maps** finds
what one map's check can't: missing maps, moves into walls, flags nobody sets, saved numbers running out.

**Two keys pressed close together no longer stop the game** (both games, #1308, branch `claude/keys-freeze-fix`). **Fixed: a bug
of the original game**: its keyboard interrupt looks for a key and then reads it, and the test that should keep a second
keyboard interrupt out in between was never true. A key pressed or let go in that moment took the first one's key, and
the game waited for a key for ever, deaf to every key and click. One byte in each game's copy (`keys_once`) mends the
test. Found in Wake of the Ravager during a fight in Tyr.

**The area editor shows how the game's own maps work** (#1288, branch `claude/stock-map-view`).

**New**: **What's here**, over a map opened with **Open area** or seen through **View**, marks its exits,
triggers, foes, talks, things to use and chests in either game. A click shows what each is, what it carries
and what its scripts do in plain words. Steps nobody has worked out say so (100 of 67,566 commands in
Shattered Lands, 263 of 108,215 in Wake of the Ravager).

**Arant's camp sleeps at night** (Shattered Lands, #1301, branch `claude/arant-night-guards`). **New**: with Day and night on,
arriving at the camp between 18:00 and 06:00 finds ten of the twelve guards in their tents and two on watch by
torchlight. By day all twelve are back. Once the camp has been attacked nobody moves with the hour, so the guards
the party killed stay dead. No saved number is used (`arantnight.py`).

**Feyrs in Tyr's streets at night** (Wake of the Ravager, #1306, branch `claude/feyrs-in-tyr`). **New**: with Day and night
on, one pack of 1-4 common feyrs a night, 18:00 to 06:00, in the first of three of Tyr's streets the party walks: before
the Pyramid, the middle street or the south road. They have the *Monstrous Manual*'s numbers (AC 2, 4 hit dice, THAC0
17, one bite for 1-4, 975 XP), the game's own fear for a feyr's bite, and the Great Feyr's figure made small. Sunlight
ends them, and they stop once the Mistress of the Garden is dead. The night of the last pack is Wake of the Ravager's
saved number 197 (`tyrfeyrs.py`).

**Hunters after dark in Shattered Lands' wilderness** (#1298, branch `claude/hunters-after-dark`). **New**: with Day and
night on, arriving on a wilderness map between 18:00 and 06:00 doubles the chance of wandering foes, and the
rampager comes only at night, as the so-ut does in *Terrors of the Desert* (15% of the draws on its maps, was 5%
at any hour). The Loader's copy of GPL 98 reads the game's clock (`nighthunters.py`), so no saved number is used.
The switch counts from the next start for this. Story rampagers stay. Shattered Lands only: Wake of the
Ravager has no shared script for wandering foes.

**Area builder: sounds, people who speak first, and neighbours who help** (#1291, branch `claude/isles-content-additions`).

**New (the area builder, both games)**: a `sound` instruction, and any "gains N experience" notice plays the games'
own fanfare. A creature can act on **First sight**, **When attacked** and **When killed**: call out under its own
face, open its talk, raise its group. A visit flag can be one bit of a word. A world gift can be on sale in a shop,
and things dearer than 9,998 sell. **Fixed (the area builder)**: an `every` group placed a second copy of anyone
still alive from the last visit, in the shipped Act 1 maps too. **Fixed (the dice log)**: someone who spoke first
could be named after a creature off the screen. **Changed (Grey Isles, Act 1)**: Garr, who guards the salt, no longer offers
salt that can't be bought, and stone breaks as the tunnel's elemental rises.

**Memory tools: a layout with a bad text length is refused** (#1287, issue #1284, branch
`claude/memory-string-lengths`). **Fixed (the Loader)**: **Reload layout** took a name or text field whose
length was negative or not a whole number. Reading a character then failed, or showed the name cut short.
The Loader now says what is wrong and keeps the working layout, in both games. The shipped layout is unaffected.

**Grey Isles: the rest of Acts 3 and 4 placed in the staged maps** (#1279, branch `claude/isles-acts-3-4-placed`).
**Dev**: the drafts of slices 3A-3C and 4B-4D (the Druid's isle, the giants' isle, the cure and the peace, the
ruins, the fear maze) go into the staged layouts with the drafts' `place.py`, on the merged outer maps (#1272)
and the wording pass (#1273); Toma's cure goes in a staged copy of the Cliff, as the live Cliff ships in Act 1.
The staging tests follow the new requires and lines. Played: logs 2026-12-21-isles-druid-and-giants and
2026-12-22-isles-ruins-and-maze. Still unplayed: the bound ruler, the prisoner, the dark hall, the lost-way rooms.

**Grey Isles: the night and starlight clocks need a flag each** (#1280, issue #1274, branch
`claude/shared-clock-flag`). **Fixed (the area builder)**: a layout could name one flag as both its
`night flag` and its `starlight flag`. The Loader wrote night, then starlight, to the same number, so night
held only from 00:00 to 03:00. The builder now refuses it, and also refuses a `starlight flag` in
a layout with no `sky`. No shipped or staged layout did either.

**Changed: the party's bare skin, both games** (#1226, branch `art/bare-body-skin`, Codex's art) A bare Gladiator's
body and the skin under every outfit now follow each race's own default party figure, with the game's dark outline
and arm strokes (`spriteskin.py`, with `sprites.py`, `spritegear.py`, `figures.py`, `ravdress.py`). In Wake of the
Ravager the skin takes our redrawn figures' rosy tan instead of pink. The women keep their pose.

**Fixed: Tab and Shift+Tab pressed quickly before the first choice, both games** (#1224, branch `claude/tab-batch-garyn-end`,
#1219). When two or more Tabs reached the Loader between two of its reads, before any enemy was chosen, it chose the
nearest (or with Shift+Tab the farthest) and dropped the rest, so Enter could attack another enemy than the one
stepped to. The first press now chooses and the rest step on from it, as single presses do (`targeting.py`; the test
compares a batch with single presses, 1 to 8 each way).

**Fixed: Father Garyn's tome patch on a script that ends at the pith flag** (#1224, #1223). The Loader's patch jumps back to
the command after the one setting flag 625; a shortened or edited script 174 with none there stopped the Loader with
an error. Such a script is now left as it is. The game's own script still gets the tome, as before (`garyn.py`).

**New: the Grey Isles, Act 1** (#1161, branch `codex/grey-isles-act-1`, Codex's maps and art, and #1208, branch
`codex/grey-isles-outdoor-edges`; Shattered Lands) The first part of SSI's dropped expansion, built with the area
editor: a pass through the Elven Slavers' east ridge (20), the Far Sands (19), the Cliff (1) and the Collapsed Tunnel
(22), with Laussa's and the sage's new answers about the tunnel, kanks, night floaters, wall-walkers, the greater earth
elemental and the Old Watcher (a halfling raaig); the Skimmer Key, the caravan locker and Arrowbane. Sky and night words
by the clock (`areaweather`), linked layouts (`requires`), `trial.py`. #1208 smooths the Far Sands' wash and the
Cliff's inland ledges. #1209 (branch `claude/grey-isles-act-1-playable`) moves the four Act 1 layouts from
`grey-isles/areas/sl` to `areas/sl`, which the Loader builds, so every Shattered Lands game has Act 1; the release
zip ships them, and `grey-isles/` stays the staging folder for later acts.

**Grey Isles: scenery keeps a proper name in the Look box** (#1278) A piece of Isles scenery a script searched or
switched was named "Junk" or "Lever" in the Look box; it keeps its own name now.

**Grey Isles: wording fixes** (#1273) Every Isles line, Act 1's and the staged acts', read again against the writing
guide, and the lines that failed rewritten. No flags, items or squares change.

**Dev: the four outer isles' maps** (#1272, with #1258, #1260-#1264, Codex's) Raised walls and fuller ground on the
staged outer isles (areas 12, 21, 25, 37), Daaki's pick of the versions.

**Dev** (#1269) Play log of Grey Isles Act 1's fights at levels 5 to 10, and a guide recipe for letting the game play
whole fights by itself.

**Grey Isles: a search marks itself with one bit** (#1277, branch `claude/isles-search-bits`).

**Fixed (the area builder)**: a one-time search took a whole saved number of its own, and with every
Acts 3 and 4 draft placed the 47 free numbers ran out: the tunnel, the Cliff and the Druid's isle were
left out of the start. A search now takes a bit of its layout's "Finds" word, sixteen to a word. A layout
that names a search's word under `counters` keeps it; the Act 1 layouts' three (157-159) are dropped, as
no released save has them. Played: the Isles maps all build, and the maze's searches work.

**Grey Isles: the area builder's tools for Acts 3 and 4** (#1271, branch `claude/grey-isles-story-tools`).
**Dev**: from the drafts of the rest of Acts 3 and 4. A search can set its own named flag (`"flag"`) and
give its own "closed" message. New tests: `gone` (nobody of a group left on the map, in either form) and
`member` (anyone in the party of a class). A talk can give a world gift. `reveal-bound` changes the
ruler into his bound form. A map can have a starlight flag. `rest` can take a number of hours. `member` walks
the party with the game's own 34h, as GPL 74 does: the draft's field reads of objects 1 to 3 read object
templates, so a druid second in the party went unseen (played).

**Grey Isles: the greater doppelgangers' mirror images** (#1266, branch `claude/grey-isles-mirror-images`).

**Dev (DSCLOG)**: at its first turn of a fight, a greater doppelganger (kind 24 at THAC0 11 or better: the
patriarch and Dirssa, plan decision 29) makes 1d4 + 3 mirror images of itself, the way DJINN_TURN does for the
manual's djinn, without the djinn's invisibility. The dice log says "makes N mirror images of itself". Staged
content only, so no player sees it yet. The helper changed: Recompiled needs new entry lists for it.

**Grey Isles Acts 3 and 4: faces in the night and the unmasking** (#1265, branch `claude/grey-isles-night-faces`).
**Dev**: a `reveal` can name the speaker and a group at once (`{"reveal": ["self", "Hall masks"]}`, `reveal
self, Hall masks` in the editor): two reveals in one script left the first only half changed. An actor's
`"unmasked"` gives the stats of its true form. A message in a talk shows with no face and puts the speaker's
face back after it (it showed under the speaker's portrait). `areacheck` counts an encounter's `if`/`unless` as
tests and skips "never tested" for names other maps read. Staged, not loaded: by night two house guards on the
isle stand at the gate and on the pier, and the pier one can't say what the party told the gate one; a hunter
sits at the village fire while the same hunter watches the lane; caught, they turn into doppelgangers. Kivssan's
spirit tells how Dirssa came home from the black ruins without the hunting songs. Then the matriarch asks her
husband, in his hall, what he called their daughter at her birth, and the whole tribe hears Dirssa asked for a
hunting song: both are greater doppelgangers (9 HD, 65 HP, AC 0, THAC0 11) and change with their guards. The
matriarch gives the house's signet and the shaman a black relic, each 4,000 XP, once the item is in a pack.

**Wake of the Ravager: the game no longer stops answering after an attack** (#1270, branch `claude/ravager-interrupts-back`).

**Fixed: DSCLOG2**: four of the helper's routines on the way of an attack (the quiver's last arrow, `AMMO_TURN` and
`AMMO_OKAY`; the gladiator's armour bonus, `GL_ARMOUR`; the thri-kreen's claws, `KREEN_CLAWS`) handed the game its flags
with `RETF 2` and left the interrupts the INT had turned off as they were. Until something else turned them on again
the game heard no key and no click: a sword pointer's click on the shopkeeper south of the opening ambush in Tyr stopped
it for a minute or more. Each now puts them back as the game had them (`KP_IF_FRAME`). A freeze report of 6 December
from the opening ambush (no timer tick noted) shows the same signs. Shattered Lands' helper had every such routine right.
**Dev**: `test_dsclog2_room` reads both helpers' sources and fails on a `RETF 2` with nothing before it to turn interrupts
back on.

**Shadows no longer flash white, gold or blue for a second** (#1270, branch `claude/ravager-interrupts-back`, both games).

**Fixed: DSCLOG, DSCLOG2**: the shadows of walls and figures take their colours from a table made from the screen's
palette. The helpers read that palette in one run of 768 reads. The games turn their moving colours (water, fire) round
from the timer, and that reads the same port: when it fell inside the helper's run, the run went on from colour 32, and
the table came out wrong until the next look a second later. The combat log's labels and the cinematics' pointer took
their colours the same way. Every read now takes one colour at a time with interrupts off, as the games' own do
(`DAC_READ`, `dos/shared_routines.inc`; `tests/test_palette_read.py`). Seen in Wake of the Ravager's Tyr with a spell
pointer over a target; Shattered Lands has the same read and the same moving colours.

**Grey Isles Act 2: the tribe's village and the matriarch's plea** (#1259, branch `claude/grey-isles-act-2-village`).
**Dev**: the builder refuses a death counter written under `flags` (`"Deaths: X"` goes under `counters`): as a
flag it crashed the game on entering the map. Staged, not loaded: a skimmer pilot on the house's docks rows the
party to the tribe's isle for 20 ceramic, or it wades the shallows east of the market; a ranger or druid spots
the blackwash sinkhole (City by the Silt Sea p. 24), anyone else risks a Strength check or a drag back to the
shore. Dirssa sneers until the party wins a trial against his champion or frees the young; the shaman tells of
Kivssan and gives the glyph's word ('salt road'), and thanks a party that frees the young (1,000 XP each).
Kivssan's grave has a horned stone. The plea ends the act: the matriarch, to a party that kept the house's
secret, or her daughter at the halfling landing if the young were freed, tells of her son's grey scales and his
father, the Druid. The outpost's pens guard death counter is pinned to word 174.

**The Warden's Plate moved to Wake of the Ravager** (#1257, branch `claude/ravager-wardens-plate`). **Changed**: the plate mail
+1 set is no longer placed in Shattered Lands (Dagolar, the Lower Castle's and the Wagon Train's chests and Balkazar have
the game's own loot and the mod's other items again) but in the sequel, one piece each on Raenika (the helm), in the
Underdark's kitchen crate (the arms), on Keign (the legs) and on the Templar who breaks the volcano core's bridge (the
chest). The same pieces: AC 10 to −2 as a set, Resist Fire and Cloak of Bravery. New games only; pieces a saved game
holds stay, Alagorn still tells of them, and they cross with the party.

**Fixed: Wake of the Ravager**: Raenika, Fermin and the Runner carried none of the mod's items: the pass that turns their
bracers into Bracers of Defense had written their packs first, and the mod's gear left a pack already written alone.
Raenika has her Ring of Protection +3, Circlet of Clarity, Double Spear +3, Trikal +2 and spellbook, Fermin the Dusk Robe
and a spellbook, the Runner the Cahulaks +2 and Stone Dagger +3 (new games). **Dev**: `startat.py --long N=V` sets one
of the scripts' long numbers before the move (the volcano's countdown), and a test reads every carrier's pack in the
copy the Loader makes.

**Grey Isles Act 2: the pens, the glyph door and the choice** (#1255, branch `claude/grey-isles-act-2-pens`).
**Dev**: the area editor's talk and scripts gain `if purse N` (the party has N ceramic), `pay N` (takes it) and
`leave GROUP` (a whole group leaves the map); a `switch` on scenery with a second frame no longer flips its picture
at every Use (only `toggle` changes it); a message in a walk trigger's `when` clears the last talker's face. Staged,
not loaded: the pens' guard sells the word for 100 ceramic, or his key tells it once he's dead; the glyph door opens
on it (Black Spine pp. 88-89); a dozen ssurran young in the pens can be freed, which brings the captain and four
guards down on the party and bars the house to it; or the patriarch pays 1,000 for silence.

**Area editor: terrain brushes** (#1245, branch `codex/area-editor-round-8`, Codex's) Ctrl-drag fills a rectangle on
Ground or Blocking (one Undo takes it back); Isles shore and tunnel brushes match corners along a stroke, with a
reverse brush for each; **2 x 2 detail** places pictures 13-16 in one click. SL shore solids use 67-72.

**Area editor: working scenery** (#1244, Codex's) The Glyph Door, Hold Bars and Crawl Seal get working Door controls
in both games; silk, spice and relic stalls can shut at 18:00 and open at 06:00 (the picture only); staged layouts'
area numbers, flags and counters are reserved in the editor, while the Loader installs active files only.

**Dev: Grey Isles art** (#1252, Codex's art) The Grey Scale helm and four elemental reagents, staged for later acts.

**Docs** (#1253, branch `claude/opends-ledger-answers`) A community note for OpenDS: answers to three open
contradictions in their ledger cross-check, and our Alhena reading corrected (visitor 212 has no creature record).

**Grey's Scale +2** (#1251, branch `claude/grey-scale-plus`). **Fixed: the game**: Arant's Grey's Scale arm and leg armour
showed no plus. The game gave each piece a type of its own at AC 2 and no plus; the cluebook (p. 121) calls them "Scale,
+2 to AC". The Loader made the types AC 3 (2.21.x) but left the plus at 0, so the name showed no "+2", a ring or cloak of
protection still counted over them and a party taken into Wake of the Ravager got plain chain armour. Now each type is
scale's AC 1 (the Campaign Setting's piecemeal table, p. 72: scale mail's two arms 1, two legs 1) and each piece +2:
AC 3 each, as before, named "Grey's Scale +2", magic armour to the protection rules. A saved game's pieces are given
their plus as it plays. In the sequel a party's pieces come across as their own objects, +2, the arms on a new metal
arm type at AC 1 (the sequel's metal arm armour is chain's 2), so both are AC 3 there too. Played in both games.

**Grey's Scale into Wake of the Ravager on every path** (#1256, branch `claude/grey-scale-transfer`, #1254). **Fixed: ours**:
the transfer above depended on the Loader's own copy of Shattered Lands' objects and on the save. With no copy yet (a
fresh install) the arm piece still crossed as the sequel's chain arm armour, +2 on AC 2: AC 4; and a save from before
it, not opened in the game since, brought both pieces with no plus: AC 1. Now the transfer makes the pieces +2 itself
before it picks their objects and copies the save's plus, so both arrive as Grey's Scale +2 at AC 3 either way. The
save itself is only read, and CHARTRAN's own way is unchanged. Played in both games.

**Grey Isles Act 2: the night raid on the docks; flags shared between maps** (#1250, branch `claude/grey-isles-act-2-raid`).
**Dev**: a layout's new `shared` names flags that another layout it requires owns, so two maps can read and set the same
bit (the isle reads the outpost's `Hired`, the outpost the isle's `Raid fought`); Check area treats them as set
elsewhere. Staged, not loaded: once hired, six ssurran raiders climb onto the pier after dark (Terrors Beyond Tyr
p. 103), a dying raider names the house's secret after the fight, and the patriarch pays 500 ceramic; the captain
notices (#1249 built the house's people and the offer).

**Playtest kit on Recompiled: the title bar** (#1247, branch `claude/recompiled-loadsave-bar`). **Dev**: since Recompiled
draws its own title bar and grip, the kit's grabs of the program's window took them in, so every pixel check read 28 rows
off. `start_recomp.sh` and `ravload_recomp.sh` now make the window 330x273 (a 320x240 picture under the bar), and
`grab320` (env.sh), `shot.sh` and `pixmatch.py` cut the frame off; `ravclick_recomp.py` aims inside the picture. Played:
`loadsave.sh pens-after-arena` and `fountain-user` and `ravload_recomp.sh ravager-after-ambush` on Recompiled.

**Grey Isles: no talker's face on a used thing; Act 2's house begun** (#1249, branch `claude/grey-isles-act-2-house`).
Fixed: narration from a thing the party uses (a switch, a search, a water source, a door) showed the last speaker's
portrait, as Act 1's lamps and boxes did after a talk; it now shows the stone emblem, as a walk trigger's words do.
**Dev**: Act 2, still staged and not loaded: the house's gate (barred at night), the house agent in the market, the
patriarch's offer to stop the night raids, the matriarch, the daughter, the fevered heir, the captain and the halfling
bell hung in the hall (#1246 built the way over: the Watcher's promise, the five lamps, the crawlway). Check area
reaches a figure lying on a bed from beside it.

**Grey Isles: the far cliff lip** (#1243, Codex's art) The far edges of the Grey Isles' cliffs are drawn in Acts 1
and 2, so the Far Sands' drop no longer ends in a flat cut (`areas.py`, `islesart.py`).

**Dev: Grey Isles Act 2 staged** (#1227, Codex's art: the Merchants' Isle, the Tsalaxa outpost and the ssurran village;
#1246, the way over: the Watcher's promise, the five lamps, the crawlway and the isle stair). Staged in `grey-isles/`,
not loaded by the Loader.

**Dev** (#1248, branch `claude/party-start-here`) `startat.py` puts the party in a chosen area and square for a test;
a shipped layout wins over its staged copy.

**Grey Isles Act 1: a style pass** (#1239, branch `claude/grey-isles-style-pass`). Every Act 1 line checked against the
writing guide: Toma says "I did." for an old "Aye.", his dead crewman is no longer "my mate", Hadra's brother went
"around" the silt, the camp's crate names its hooded lantern instead of "a light", and the Old Watcher's lines on a cure and on the
Druid read as talk. **Dev**: the guide's checklist
gains item 13, what a speaker knows and would say to strangers.

**Grey Isles Act 1: kanks return, thief XP, a healer's look** (#1235, branch `claude/grey-isles-kanks-return`). The Far Sands'
soldier kanks come back on later visits (35% each), even after a win. XP for a thief's skill goes to the thief alone,
named in the message: picking the Cliff locker pays the thief 250 XP (its key gives each member 100), and a thief who
opens the tunnel's trapped box rolls their own skill and earns 250 (anyone else leaves it to the party's best, for no
XP). A cleric or druid can look at Toma's bite. Speakers say only what they would know: Toma no longer knows halfling
lore, Hadra sends the party to the tunnel's halfling lamp keeper for a cure, the Watcher answers "Someone's been
bitten. Can you help?" (his kin had healers, gone over to the isle), and he speaks of the Druid's Grey Scale as
traders' talk. Hadra's handover line loses a comma splice. **Dev**: a search's `"skill_xp"` pays a thief's XP to the acting
character, `"key_xp"` the party's share when the key opens it.

**Grey Isles Act 1: Hadra goes to Toma** (#1233, branch `claude/grey-isles-hadra-goes`). Once Hadra has her brother's tally
cord she leaves the Far Sands for the Cliff, whatever he said, and Garr keeps the camp. On the Cliff she waits by Toma
and asks the party to find a cure for his bite; she points to the halflings, whose tunnel runs to the isles. Toma
greets the party with "Hadra came anyway." The Journal's "Hadra's brother" ends on her plea. Toma's lines about the
guards at the dock read plainer, and the invented halfling sign on his bite is gone. Fixed: asking Hadra about Toma a second time sent
"We found Toma" to the wrong line. **Dev**: an `"every"` encounter's group may be friendly.

**Grey Isles: Toma's one tally cord, the "Goodbye." route** (#1232, branch `claude/toma-one-cord-goodbye`). Fixed: taking
Toma's cord, answering "Goodbye." to "Take her my tally cord" and going straight to Hadra still let him give a second
cord (Codex's follow-up on #1230). His line now marks the cord taken as soon as the party has it, whatever the reply;
a full pack still leaves it on offer. `test_grey_isles` walks every talk with Toma and Hadra, full pack or not, and
finds one cord at most. Played: full pack, then the cord, "Goodbye.", and no second offer.

**Grey Isles Act 1: the review's last gaps** (#1231, branch `claude/grey-isles-act-1-last-gaps`). The night floaters on the
Cliff come back on a later night once the party has left (they came once per save). A sledge guard lies crushed under
fresh rubble by the tunnel's warning line, his sword snapped. Fixed: Toma offered a second tally cord once Hadra had
the first (#1230); he now offers it only until the party takes it. The patch notes and the manual name the traders,
Toma and the returning foes. Played: M on the Far Sands and the Cliff draws their maps.

**Grey Isles Act 1: people on the road** (#1228, branch `claude/grey-isles-act-1-people`). Salt traders camp in the Far
Sands: Hadra and her guard Garr, with a sledge and a salt stack. Hadra talks of the old tunnel, the house that buys
her salt and the silt runners, and asks after her brother Toma. Toma lies hurt by the wreck on the Cliff (1,000 XP
for hearing him out); he sends his tally cord back to Hadra, who pays her salt money (300) and 1,500 XP. Silt runners
(Terrors of the Desert: runners, spearmen and a leader) raid the Far Sands by day on half the visits, coming back
after every win, never at night. The Journal shows "The road to the Grey Isles" and "Hadra's brother". Fixed: an item given in
a built area's talk vanished without a word with a full pack; the talk now says "You can't carry any more!", and
Toma offers the cord again. **Dev**: a layout's `encounter` can be a list, and `"every":true` with `"if"`/`"unless"`
gives foes who come back; Journal conditions `B(number, bit)` read a layout's packed flags.

**Grey Isles Act 1: art** (#1220, branch `codex/isles-act1-art`, and #1221, branch `codex/isles-review-art`; Codex's
art) #1220 adds the figures for Act 1's people: silt runners (runner, spearman, leader), the salt trader, the mul
guard and the wreck survivor, with a salt stack and a sledge as scenery in the area editor. #1221 trims the tunnel's
stepped paving edges, wrecks the wheeled skimmer on the Cliff and redraws the wall-walkers.

**Fixed: the half-elf woman's hair recolouring** (#1229, Codex's #1225) The Loader's fallback recolouring
(`halfelf._hair`) read a row past the end of a frame whose only drawn row was its last, and stopped with an error. The
seed rows now stay inside the frame; every stock frame is taller, so no stock picture changes.

**Grey Isles Act 1: more to find on the road** (#1222, branch `claude/grey-isles-act-1-polish`). The Collapsed Tunnel
gets a trapped keeper's box near the entrance (300 ceramic pieces), water jars and a fire pit to rest at by the Old
Watcher, and a line that warns of the stirring stones before the earth elemental's bend. Deeds now give experience:
the Cliff's locker (since 100 to each member by its key, 250 to a thief who picks it), the Watcher's tale of the islanders 2,000 and reaching the fall 3,000, each once. Laussa now
says the old tunnel is blocked. Fixed: a trapped chest or search in a built area rolled the disarm for whoever clicked,
so a fighter in front always failed it; the party's best at find/remove traps now rolls, as for the stock chests. Fixed: M showed
an empty window and an hourglass in every new area (Isles maps included), because only the shipped areas have an
overhead map picture; the Loader now draws one from the built map.

**Grey Isles Act 1 takes three of our magic items** (#1210, branch `claude/grey-isles-act-1-items`). Kel's Amulet of Magic
Resistance goes to the greater earth elemental in the Collapsed Tunnel, which drops it where it dies. The Upper Castle
skeleton's Great Sword +2 lies under the rubble at the fall, and a Hot Springs Guard's Lotulis +1 lies under the jars
by the Cliff's wreck. That thins the stock game's loot (Daaki's picks). A search whose finder has a full backpack now puts everything back and stays unused, instead of losing the item. The area builder's `gift` now moves items off
foes and bodies as well as merchants, and a `loot` list takes a gift. A peaceful creature may carry loot when a fight
instruction names its group. Without the Isles each item stays where it was.

**Fixed: the area editor's layouts** (#1268, #1267) An empty `reveal` list in a hand-written layout now leaves only
that layout out, where before it stopped the whole area install.

**Dev** (#1237, Codex's test) `test_dust_palette_bounds` checks the dust palette's bounds when the Loader switches
between the two games.

**Dev** (#1236, Codex's #1234) The Hadra playtest log's two jump strings had a byte missing; `playtest/probecheck.py`
makes `kalprobe.py` and `ravprobe.py` refuse a probe whose return and exit would be swallowed.

**Dev** (#1214, branch `codex/review-tests`, Codex's test) `test_names_migration`: old saves' Thieves' Tools are
renamed through an inventory with two paths to one item and a link back to its container; nothing else changes, and
a second pass renames nothing.

**Dev** (#1215, branch `claude/spells-books-checks`; #1204 from Codex) Play log: Dust Cloud blocks only the squares
under its pieces, a made save against Psychic Crush takes no damage, and Wake of the Ravager's off-hand Spiritual Hammer
gets the first-swing plus (code read). A test of overlapping signed words across saved search refinements.

**Fixed** (#1172, branch `claude/codex-issues-1158-1169`; Codex's issues #1158-#1169) An older lock key in
`settings.json` counts as a thing number only when it is plain digits below the game's count, so a damaged entry bars
nothing (#1158). F10's three writes (route step, steps left, the walk bit) are all or none after a refused write
(#1159). A Wake of the Ravager seller gets its new items only when the free list holds the whole batch and its
reserve, else nothing and a later look gives all of it (#1160). The Characters tab keeps a melee weapon's rate
beside a bow's with no specialization, "3/2 a round with Sword, 1 with Bow" (#1167). In Shattered Lands a newcomer
in a gone creature's slot under the same name gets its armour (#1168). The Leather Helm +1's record is made only on
the object the call made (#1169). Patch notes give a bold subheading its own anchor (#1166); a docstring link (#1164).

**Fixed: thri-kreen bodies** (#1173, branch `claude/thri-kreen-body`; Shattered Lands, Codex's #1157) The champion
body picture (BMP 2666) was darkened against every palette slot, so 40 of the 45 regional palettes, the Gemfields
among them, turned some of its pixels grey and magenta. Only the steady slots (`spritegear.STEADY`) are used now:
the same brown shell in every area.

**Fixed: area editor** (#1174, branch `claude/area-editor-apply-selection`; Codex's #1170, #1171) Apply replaces
only a node's `if`, `unless` and `actions`, so a placed object's `use.trap` stays; after a move or edit the same
placement stays selected (a gem dragged onto a chest's spot no longer selects the chest).

**Fixed: area editor** (#1185, branch `claude/area-art-install-kits`; #1178, #1181, #1183) Ground byte 0 is drawn
as cleared ground in both games, and an imported zero-bit PLAN frame stays clear. Install checks stock slots on
their own, a malformed picture file is handled alone, and the character sheet checks an explicit kit against the
class group (0 for none). Played: Wake of the Ravager's area 68 in DOSBox.

**Changed: the mod's game text in the games' style** (#1188, branch `claude/apply-writing-style`, and #1190, branch
`claude/kreenfang-story`; both games) The 572 new or changed script lines, item blurbs and spell texts were checked
against the writing style guide (#1186): speech without colons or semicolons, the games' American spelling, the
festival merchants' line, the sage Alagorn's 38 item stories one box each, and filler cut from his stories and
Semyon's lines (Kreenfang's story ends on its clutch).

**Fixed: NPC pictures** (#1197, branch `claude/npc-frame-edits`) An NPC picture edit missing part of a pixel
raises an error, so the Loader keeps the game's own picture rather than a broken one.

**Docs** (#1186, branch `claude/grey-isles-writing-style`; #1198, branch `claude/grey-isles-plan-note`) The writing
style guide, `obsidian-edition/grey-isles/WRITING-STYLE.md`, drawn from both games' text, with its checklist; it
covers every line the mod adds to either game (AGENTS.md, CLAUDE.md). AGENTS.md and CLAUDE.md point to the Grey
Isles plan in the private repository.

**Dev** (#1149, #1177, #1182, #1199 from Codex; #1154, branch `claude/calendar-click-check`; #1196, branch
`claude/night-light-playtest-tools`) Tests for the shop sale rollback, weapon grips and belt loops across poses,
and NPC picture choice for paired clubs and Wake outfits; play logs for the calendar opened from the date and the
undrawn light case in both games.

**Fixed: the Elven Leader's "can't carry" line** (#1216, branch `claude/elven-leader-cloak-line`, #1213). When the cloak
couldn't be carried he said "You can't carry this either, so it waits here with the other", even when the Gythka
had gone into a pack. Both of the Gythka's outcomes reach the same click, so he now says "You can't carry this
cloak, so I'll leave it here for you.", which is true after either (`elvenleader.CANT`; the test covers both).

**Insect Plague and Magical Stone checked in play, both games** (#1212, branch `claude/spells-books-rest`). Insect Plague
already did 1 a round to a creature in its cloud that fails its save in Shattered Lands (with Afraid; no spells for a
round either way): its description now says so. The sequel's record had no damage and no save:
it takes Shattered Lands' 1d1 and save vs spell (`insect_plague_damage`), and Shattered
Lands' description. Magical Stone needed no change: both games already double a stone on an undead (2 to 8, the
*Player's Handbook*'s 2d4's range); the dice log now says "(doubled: Magical Stone against an undead)". Played in both
games (`playtest/logs/2026-12-20-body-weaponry.md`).

**Dev: room in both helpers' segments** (#1211, branch `claude/helper-segment-room`). Both helpers' 64 KB segments were
16 bytes past their test's margin, so the next feature in either would have failed the tests. Tables and routines
that few callers use moved to the helpers' tails, with no change in play: DSCLOG's new spells' record changes
(`NS_PATCHES`), the Effects screen's weapon kind names (`EF_KINDS`) and the Whirlwind funnel's turning (`WHIRL_TICK`),
640 bytes; DSCLOG2's weapon kind names, the XP table's corrections (`XP_FIXES`), the psionicists' picks (`PSI_ASK`)
and the tome's reading (`TOME_READ`), 720 bytes. Old and new were run side by side on random memory, and Whirlwind
and the Effects screens were played in both games ([test log](playtest/logs/2026-12-20-helper-segment-room.md)).

**Dev: a new item name's steps, both games** (#1207, branch `claude/item-name-test-message`, #1203). The item-name test
and comments sent a contributor to a list DSCLOG no longer has (`EXTRA_NAMES`). They now give the real steps, in
`names.py`'s docstring: the next entry in `names.NAMES`, `names.EXTRA` and DSCLOG's `NAMES_EXTRA` raised together, the
helper rebuilt, and in Wake of the Ravager a place of its own in `ravager.mod_name` (the next one falls on the party
transfer's keepsakes). Comments only in the helpers: both build byte for byte as before.

**Fixed: Show Save leaves out no one named "?" or "-"** (#1202, branch `claude/save-leader-mark-search-doc`, #1200). The
save reader took a party member whose name read as the Loader's own marks for an unknown or unreadable value as an
empty slot: a leader so named was left off, and a later one was shown with the sheet slot one's place gave, not its
own. It now looks at the stored name itself, in both games. **Docs:** DEVELOPMENT-INTERNALS says only `search` takes
`--near` and `--range`, while both `search` and `next` take `--limit` (#1201).

**The combat log steps aside while the map scrolls at the edge** (#1192, branch `claude/log-edge-scroll`). In DOSBox and
DOSBox-X the panel's border could show twice or more for a frame at each step of an edge scroll (the game slides the
screen, panel and all, before the helper puts it back). The panel now goes off at the first step and comes back when
the pointer leaves the edge or the map stops (DSCLOG and DSCLOG2's `EDGE_HOLD`). Dark Sun Recompiled draws the panel
itself and keeps it shown. Both games.

**Area editor: Search once at a shared spot, and Check Area's death counts** (#1191, branch `claude/area-search-deaths-check`).
Two Search once objects placed at the same spot each keep their own used counter, so searching one no longer
uses up the other (#1176); a lone search keeps the counter name older saves use. Check Area counts the death
count a `dead` test registers, so a trigger testing `Deaths: Raiders` is no longer called unreachable (#1189).

**Fixed: an unlit lamp no longer lights a target at night** (#1193, branch `claude/unlit-wick-night-penalty`, #1162). The
Loader took any map light whose picture was loaded as lighting the people beside it, while the helpers draw only
lights on the game's draw list. A lamp the game had taken out of the area drew no light but still waived the
moonlight or starlight penalty for an attack on someone beside it. The Loader now uses the helpers' rule, in both
games. The draw list holds the whole area, so panning the view changes nothing (played in both games).

**No Kalzith in a game saved in the slave pens** (#1184, branch `claude/kalzith-gone-on-load`). A game from before the arena's
opening show was the Loader's, saved inside the slave pens, still had Kalzith in his pen until the party next came
in, since a load runs none of the pens' scripts. He is now taken off the map as such a game loads, by the game's own
routine (DSCLOG's new `THING_OFF`), and the game's number 138 set as the pens' script would. Shattered Lands only:
Wake of the Ravager never had him.

**Body Weaponry as a broadsword, both games** (#1187, branch `claude/body-weaponry-broadsword`). The power's own text
says the arm is "equivalent to a broadsword", but it only made unarmed blows 2d4, crushing. Now they cut, and do
the *Arms and Equipment Guide*'s 1d6+1 to a large target (the creature size rule's): DSCLOG's `NS_FIST` and
`SIZE_DICE`, DSCLOG2's `KREEN_CLAWS` and `SIZE_DICE`, the dice log's note, and a description saying so in both games.
The spells like it, by the books (*Player's Handbook*, *Complete Psionics Handbook*), both games: Animal Affinity's
claws cut; Flame Blade +2 against undead and Spiritual Hammer +1 for every 6 caster levels (+3 at most), in a new
`SPELL_BLADES` swing hook, named in the dice log; Entangle holds 10 rounds, not 1; a save takes all of Psychic
Crush. True descriptions for those and for Synaptic Static, Insect Plague and Summon Insects (Shattered Lands'
own records; the sequel keeps its texts for those two, its records differ). Played in both games
(`playtest/logs/2026-12-20-body-weaponry.md`). Left for later: Magical Stone's 2d4 against undead, Insect Plague's
1 a round (new hooks, and the sequel's helper has no site numbers free), and Dispel Evil.

**Party shields in both games** (#1180, branch `claude/wood-shields`). Wood and leather use subdued browns with a small highlight
on the boss. Metal shields keep their brighter finish.

**Party weapons in both games** (#1163, branch `claude/player-weapon-art`). Characters in class outfits now show the missile they fire
instead of drawing a bow for every shot. Melee weapons and shields have clearer heads, edges
and materials. The figures keep their movements, attack timing and magical glints.

**Docs: weekly review over #1004-#1156** (#1165, branch `claude/docs-review-2026-12-20`). PATCH-NOTES gained the 2.21.6
changes it never had (looking round in the enemies' turns, the area editor, the restored conversations, script slips
in both games, spell slots past 20th); the Loader's pages after the Options tidy (#1151: no Squares in reach switch,
the whole DOSBox section greyed when Recompiled starts the Loader, Day and night under On the map); FEATURES entries
for the area editor and the people's weapons; RAVAGER rows for looking round in the enemies' turns and the people's
weapons, and the Dragon Kings' slots past 20th; GAME-BUGS' Kraxis row and a section on the restored conversations
and visitors; the Draj customs and prize senders in Festivals; DEVELOPMENT-MODULES' 21 missing modules (a new area
editor and Grey Isles group); misplaced area-test blocks in PLAYTESTING put with the other recipes; the reports
and play-log indexes completed; the Grey Isles art READMEs, which ship, no longer link to reports outside the zip.
Report: `reports/docs-review-2026-12-20.md`.

**Docs review, 21 December** (#1242, branch `claude/docs-review-2026-12-21`, report `reports/docs-review-2026-12-21.md`), over
#1157-#1241. Every page read in full, 39 pictures retaken in both games, Recompiled's five wide-view pictures too, and the
Isles' people added to PEOPLE. The Grey Isles, Act 1 has a player's section in Playing with the mod, an entry in Features, a row in the
sequel's feature table and a line in both READMEs. An update notes that a player's own layout for area 1, 19, 20 or
22 now clashes with Act 1's. Items gives Windlash's and Arrowbane's new places (the Far Sands crate, the Cliff
locker). Game bugs lists the sequel's Insect Plague. The player's guide says a lamp put out gives no light, and
the gear table and patch notes say a class outfit shows its sling or thrown weapon in hand. The Loader page counts
49 quests. The README says the wide view's shop shelf names the good under the mouse. **Dev**: DEVELOPMENT-AREAS is
cut to the developer's side, with a contents list and links into the area editor's how-to. The module map gains six
modules. The Dragon Kings' slot tables, Bigby's Fist and the sequel's spell texts are documented, and the zip ships
Act 1's layouts. Strays in `reports/` and `playtest/logs/files` are moved or removed, and ROUTE tells the fire ring
and the well apart.

**Branch cleanup holds nothing back** (branch `claude/cleanup-keep-list`). **Dev**: `claude/map-day-night` and
`codex/light-items` are off its keep list. It can also delete branches the user approved from a one-time list
(`DELETE_ONCE`), each only at the commit that was checked. Eleven old ones went that way, and the list is empty again.

**A test that crashed the one after it** (branch `claude/viewer-test-crash`). **Dev**: `test_viewer_options.py` before
`test_theme.py` in one process ended in a segmentation fault: Tk keeps a pointer to a main window that shrank away from under the mouse
and was then destroyed. The test makes its window wide again first. The Loader has one main window, so it never met this.

**Sick Toma redrawn, and no more floating** (Grey Isles, both games, #1340, branch `claude/toma-sickbed`). **Changed**: the bitten
crewman lies on a hide on the ground, his head on his pack and one knee up under a blanket, and tosses and turns with the waits of
the game's own sick patient (`isles.RESTLESS`). **Fixed**: he and the heir threw a standing figure's shadow, which left a gap
under them, so they seemed to float. The game's own patient throws none, and now they don't either (`isles.no_shadow`: the
top row of each picture is listed last, and DSCLOG and DSCLOG2 throw a shadow from the last row listed).

**The mod's saves in a folder of their own when Dark Sun Recompiled asks** (both games, #1339, branch
`claude/launcher-saves-folder`). **New**: RecompLauncher keeps a game's saves in its own data folder. When Dark Sun
Recompiled starts the Loader from there (`DS_LOADER_SAVES`), the Loader reads and writes the saves and the roster in
that folder, and leaves the game's folder as it was. Without it nothing changes (`ownsaves.py`).

**Fixed** on the way (Wake of the Ravager): older saves keep their dates when the Loader makes their character sheets
bigger, so a quick save still replaces the oldest one and quick load still loads the newest (`ravager.widen_files`).

## Pull request #1155 ([merged 2026-12-19](https://github.com/daaki85/darksun-obsidian-edition/pull/1155))

Obsidian Edition 2.21.7 ([release notes](release-notes/v2.21.7.md)).

**Changed: item blurbs in the world's voice** (#1152, branch `claude/lore-item-blurbs`; both games, the wide item
parchment): the cooked vulture's blurb told the player what to do with it ("carry it to Dinos, the pens' cook"); it and
39 other story things (9 in Shattered Lands, 31 in Wake of the Ravager) now say what the thing is, never who wants it,
where to sell it or how a quest uses it. With the cooked vulture switch on, its line still hints at a meal. Text only
(`widesheet.py`'s table); `tests/test_widesheet_items.py` checks every blurb fits its 128-byte field.

**Fixed: the game** (#1153, branch `claude/trustee-key-dinos`; Shattered Lands) A thief who picked the **Trustee's** key and then asked him the way to
Dinos in the same talk never got it: his talk hands the key over (and gives the 250 XP) only when it ends
with Goodbye, and the yes to "Would you like to meet Dinos?" ends it another way, so he kept the key and
his pocket was out of reach for good. The key and the XP now come before he sets off, and in a game
already caught he can be picked again while he still carries it (`pensasks.key_kept`; played: both cases).

**Changed** (#1151, branch `claude/loader-options-tidy`) The Loader's Options tab is tidier. **In the game** is split into **In fights** and
**On the map** (Steady pace moved there from Game speed, as it works on Dark Sun Recompiled too).
**Rule changes** and **More character customization** are one section, **Rules and characters**.
**Engine**, **Game speed** and **Picture and music** are one section, **DOSBox**, and in a Loader
window opened from Dark Sun Recompiled all of it is greyed out, as Recompiled reads none of it. With
the wide view off, Smooth scrolling, the map zoom and Wake of the Ravager's map edge are greyed out.
The red ring is one tick box. The count of attacks of opportunity a walk draws has a box of its own,
*Attacks of opportunity before a walk* (it was under *The chance to hit under the pointer*). The
boxes *Squares in reach* and *Showing what can be used* are gone: each showed only while its key, R
or Alt, asked for it, so both are always on. A section remembered open in an older Loader opens the
one it went into. Docs: LOADER (the Options table), FEATURES, README, PLAYER-GUIDE,
PLAYING-WITH-THE-MOD, DEVELOPMENT-SCREENS.

**Changed: the area editor** (#1148, branch `claude/editor-pillow-install`). Area Editor.bat installs Pillow for the user when it is
missing, as the launchers install Python, and shows the command only if that fails.

**Changed** (#1137, branch `claude/npc-gear`; play log on Dark Sun Recompiled #1150) In both games, the people you fight now show their own weapons
and shields in the reviewed figures. Kraxis carries his sword and axe, Chahl
takes two swords and the Draxans carry different weapons even when they
share a face. Attacks take the same time. Party weapons work as before.

**Fixed: seven findings from Codex's review** (#1147, branch `claude/codex-issues-1140-1146`; issues #1140-#1146): the
fight summary credits a spell's damage to its caster when a weapon hit lands in the same HP sample (both games); a
party member named like a monster (a human called Shadow) gets the cahulaks' petrification save like anyone else (both
games); the shop's S sale is undone whole when a write is refused, item and purse as they were (both games); the music
device field outside Windows is read whole, so a bad entry keeps the saved port; Wake's item shine leaves an icon that
another object shows, and its glow matching leaves a picture it can't decode; at INT or WIS 18 a level-0 power is named
in the dice log's immunity line ("immune to Graft Weapon"). Tests `tests/test_codex_1140_1146.py`, `test_cahulaks.py`.

**Fixed: three findings from Codex's review** (#1138, branch `claude/codex-issues-1133-1136`; issues #1133, #1135,
#1136): a save window an older Loader gave four buttons gets its QUICK button (both games); a refused write during a
Shattered Lands buyback puts every earlier write back and the sale is kept for the next pass, once; a defiler's scroll
is given inside the undo guard, so a refused write no longer uses up a free item record, and the spell won is kept
for the next pass while the defiler is still in the fight (both games).

**Fixed: Check area and Save counted discarded wall pictures** (#1132, branch `codex/area-wall-counts`, Codex's; issue
#1128; Shattered Lands): a copy of an area into a slot that still held wall pictures (slot 32 has 30) was charged for
them, though the Loader drops them, so Save refused at 302 of 300 pictures. Preview, **Check area**, Save and the
install now share `areas.apply_art`, which clears the slot's wall keys for a Shattered Lands copy. Played in DOSBox:
log `playtest/logs/2026-12-19-walls.md`.

**Fixed: the text log after an overrun** (#1131, branch `claude/codex-issue-1130`; issue #1130; both games): after the
helpers' text buffer overran, a byte inside a record that looked like a record's start stopped the parse and dropped
every whole message after it; it is now passed over until the first real record (`tests/test_textlog.py`).

**Fixed: hay sneak rolls after a load, and the calendar's notes** (#1127, branch `claude/codex-issues-1124-1126`;
issues #1124, #1126; Shattered Lands): a save restored with Merzol's hay-sneak words at 0 no longer logs two d100s of 1
("the hay searched unseen"); dice log only. `tyrcalendar`'s notes give the openings' place in the season right; dates
unchanged.

**Fixed: seven findings from Codex's review** (#1123, branch `claude/codex-issues-1114-1122`; issues #1114-#1116,
#1119-#1122): the readable dice log's "Round N" words use body ink; Shattered Lands' Alt rings drop the cached palette
as soon as drawing stops, so a refused write can't leave them hidden, and Wake's go red again before the gold is
forgotten; Wake keeps its own interface colours when a region palette is short; a roster without its GFFI signature is
never rewritten by the volume setting; a PREPCACHE.JSON record with no `result` builds the copy again; the walk warning
re-reads the walk map with the threats, so a square blocked since drops the warning. Docs: hover.py,
DEVELOPMENT-SCREENS.md (a prediction is reused for up to half a second).

**Fixed** (#1118, branch `fix/kraxis`) In Shattered Lands, Kraxis fights with Dragonsbane in his right hand and
his Great Axe +3 in his left. Both can be looted. Winning the war in the arena
still gives Dragonsbane. If a saved battle already has Kraxis without the
sword, the ending still awards it.

**Dev: Codex's regression tests** (#1096, #1125, #1129, #1134, #1139, branch `codex/review-tests`, Codex's): item
removal keeps the RDFF links and nested items (`test_dataitems_remove.py`); the walk warning goes when a destination
becomes blocked and comes back when it opens (`test_aoo_walk_map.py`); every one of the 375 birthdays rolls over at
midnight in both games, New Year included (`test_calendar_midnight.py`); the Alt rings come back after refused writes
(`test_ring_retry.py`); a defiler's scroll is given once after refused writes, through both games' inventory layouts
(`test_defilerscrolls.py`). Tests only.

**Dev: the NPC weapons on Dark Sun Recompiled** (#1150, branch `claude/npc-gear-recompiled-check`): play log and
pictures for #1137 in both games (`playtest/`). No code.

## Pull request #919 ([merged 2026-12-18](https://github.com/daaki85/darksun-obsidian-edition/pull/919))

Obsidian Edition 2.21.6 ([release notes](release-notes/v2.21.6.md)).

**New: double gates, stock gear on people, spell sets and safe camps in the area editor** (#1108, branch
`codex/round7-paired-gates`, Codex's; both games): a double gate takes one native pair of leaves, matched by stock
spacing with the same lock on each side, and both leaves and their levers move the whole gate (SL area 28 GPL 10 and
Wake 58 GPL 91 as models); the party passes once it opens. People can wear stock gear, fitted from the outfit
renderer and the Isles layers to their own frames, apart from their loot (Wake's stock layers need the linked SL
install; the fit on non-party bodies is approximate). New spell picks are limited to sets seen for the same stock
class mix. A safe camp stays open where ordinary rest is forbidden, and a cleared group no longer breaks later rests.
Manual rebuilt. Log `playtest/logs/2026-12-18-paired-gates.md`. Helpers unchanged.

**Changed: Free areas and New from fit a 1024 x 768 screen** (#1111, branch `codex/editor-screen-1097`, Codex's; issue
#1097; both games): the area editor's two lists keep their title and buttons in place and scroll whole rows in the
room left; the wheel works over labels and Open buttons; long rows keep both ends with an ellipsis in the middle,
the whole text on hover.

**Dev: Grey Isles content kept out of the active area folders and the release zip** (#1112, branch
`codex/isles-content-isolation`, Codex's): `obsidian-edition/grey-isles/areas/sl/` is reserved for unreleased campaign
layouts; both git-archive workflows exclude the root areas and grey-isles folders, and the release test checks that
`art/grey-isles` stays in. The Loader still reads only the active folders. How to test: DEVELOPMENT-AREAS.md
"Testing the Grey Isles"; log `playtest/logs/2026-12-18-isles-isolation.md`.

**Fixed: a creation figure after a refused write** (#1113, branch `claude/creation-figure-rollback`; issue #1110;
Shattered Lands): `Figures.put` saves the moved pictures and their offsets first, and a failed write puts both back
before the game runs on, so the store is still found and a retry works (`tests/test_creationfigure.py`).

**New: shop prices and item search in the area editor** (#1101, branch `codex/area-shop-prices`, Codex's; both
games): quest items get 9999 at +6, so both stock shops refuse them as the games do (a zero price had let a shop take
the device for nothing; rebuild before handing one out, existing inventory records are not rewritten); **Find base**
searches the game's items, **Find picture** also offers the other game's icons, **Set price** writes a price into one
copy in a merchant's pack (zero restores the item's value). Fixed on the way: packing areas took the room kept for
in-place updates of party pictures, so Gerakis in Grey's Scale was drawn plain (12,170 bytes needed, 11,413 left);
the object repack now keeps that room. Wake of the Ravager needs both games' folders to draw outfits. Log
`playtest/logs/2026-12-18-area-items.md`. Helpers unchanged.

**New: more of SSI's conversations** (#1093, branch `codex/cut-content-round-2`, Codex's; found by ElWardoLoco,
Preserver Engine; helpers unchanged; report `reports/2026-12-18-cut-content-round-2.md`).
In Shattered Lands, tell the palace psurlon and Cragg what you want the genie for.
Ask about the wyvern hook, Ssovan's totem, Teaquetzl's well and the wagon train.
The Blind One's advice now lets you finish bluffing the guards on your return.
In Wake of the Ravager, Surrakina's surviving hires can flee El's Temple if she falls.

**Fixed: two findings from Codex's review** (#1106, branch `claude/codex-issues-1104-1105`; issues #1104 and #1105):
a bulk-loot rollback whose look at a saved place fails writes the saved bytes all the same, in reverse order, so the
body keeps its items (`loot._loot_writes`); the fight's square marks are drawn again after a refused map write, the
cached state going off as soon as the marks are switched off for a refresh (`squares.Squares.update`).

**New: the area editor's round 7 follow-up** (#1103, branch `codex/area-editor-book-rules`, Codex's; both games):
Wake's fountain takes the receiving floor's palette; doors open from their native door numbers and let the party
pass (a double gate's passage was still blocked: opened by #1108); the healer and shop were checked in play (payment refused when short, HP and disease restored; S and Sell
refuse quest items, which now carry the stock refusal price); placed gear shows in motion; Grey Isles creatures take
their numbers from the Dark Sun books (*Dune Trader*, *Terrors Beyond Tyr*, *City-State of Tyr*). Log
`playtest/logs/2026-12-18-area-round7-followup.md`. Helpers unchanged.

**New: the marked doppelganger ruler** (#1091, branch `codex/marked-ruler`, Codex's art; both games): the Grey Isles
ruler in the common doppelganger's grey, larger (26 x 39 front pose), with raised scars and a glass point on the
brow; all 15 base and 11 combat frames and both talk banks replaced; `reveal-ruler` ends on it as before. Log
`playtest/logs/2026-12-18-marked-ruler.md`.

**Dev: `sizes.size`'s docstring** (#1102, branch `claude/sizes-docstring-1095`; issue #1095): it now says the race comes
first for peoples 1-8, then the name table, as the code does. No change in play.

**Changed: Wake of the Ravager's fire rings and Volcano floor at Shattered Lands' angle** (#1099, branch
`codex/ravager-volcano-floor`, Codex's art): the rest fire ring (lit and unlit), the glowing pit, the Volcano's engraved
disc and three floor patch designs are redrawn flat at SL's perspective by `ravfigures.py`, placement unchanged
(`tests/test_ravfigures.py`; log `playtest/logs/2026-12-18-ravager-floor.md`; review `reports/ravager-furniture/`).
Helpers unchanged.

**New: the area editor's round 7** (#1089, branch `codex/area-editor-round-7`, Codex's; both games): new items, NPC
gear and sheet fields; shops (on the stock Jark and Weaponer patterns), chests, searchable crates, locked doors and
levers, healers, water to drink and camp rests at a fire ring; foes' gear goes into their loot. **Check area** warns
at the games' area limits (276 people and things in Shattered Lands, 275 in Wake of the Ravager). Played in both
games' free slots 1 and 53 (log `playtest/logs/2026-12-18-area-items.md`; byte survey `reports/round-7-records.md`).
Its gaps (a fountain drawn pink on one Wake floor, door pictures that stayed shut, the healer unchecked) are
closed by #1103. Helpers unchanged.

**New: SSI's unused art in the area editor** (#1094, branch `claude/unused-ssi-art`; both games): art the games ship
but never use can now be placed in your areas: Shattered Lands' campfire (cold, or lit with a light at night) and magic
circle, Wake of the Ravager's giant 2900 as a creature, and Wake's 11 unused portraits as talk faces. Played in DOSBox
by day and at 23:00 (log `playtest/logs/2026-12-18-unused-ssi-art.md`). Helpers unchanged.

**New: restored conversations and visitors** (#1083, branch `codex/cut-content-restore`, Codex's; findings by
ElWardoLoco, Preserver Engine; helpers unchanged).
In Shattered Lands, Semyon and the Trustee explain the danger to the villages earlier.
The pens and temple have more answers, and the temple remembers what the party has learned.
Ssovan's tribe joins him in the salt flats. Alhena visits the peaceful caravan after victory.
In Wake of the Ravager, Danya returns from hunting with advice about the drakes and El's
spirit speaks in the Yuan-ti Tunnels.

**Fixed: two findings from Codex's review** (#1090, branch `claude/codex-issues-1082-1087`; issues #1082 and #1087):
`heapcheck.Watch` reads the overlay and see-through words each until they read whole, apart, so a failed read of one
neither loses nor repeats the other's dice-log warning (`tests/test_codex_1082.py`); DEVELOPMENT-CONTENT says Kurzak's
and Dinos's lines turn on saved flag 797 (Legcrusher seen dead), not a distance test.

**Dev: a second calendar click while Recompiled's page is pending** (#1067, branch `codex/review-tests`, Codex's): a
test only.

**New: Grey Isles art for the area editor** (#1076, branch `codex/grey-isles-assets`, Codex's; both games):
**Ground → Isles tiles** offers nine tile sets; **Objects → Isles art** adds the doppelganger ruler and 23 scenery
choices (the Green Age tunnel, psionic orbs, the fear maze, the device and cure among them; blocking follows the
object's base unless the grid is painted); **Talk → Face** offers five new faces and four installed Shattered Lands
portraits (34, 89, 90, 111); `reveal-ruler self` plays the disguise's change and ends as the crowned ruler. Eight
item icons and worn layers are ready for a later item editor. No item definitions, story maps, music or quests are
installed. Played in both games' free areas 1 and 53 (log `playtest/logs/2026-12-18-grey-isles-assets.md`; review
`reports/grey-isles-assets/README.md`). Helpers unchanged.

**New: the area editor's round 6** (#1072, branch `claude/packed-quest-flags`, Codex's): the editor packs 16 flags
into a saved number, a layout owning a whole number from its first bit (stock scripts, Loader words, counters and older
whole-number flags left out: up to 752 flags in Shattered Lands, 656 in Wake of the Ravager); older assignments keep
their reads and writes, so no save conversion. Conversations can loop, pick a greeting and run to 128 lines (split
talks keep two saved numbers per layout). Lines, answers and triggers can test party items, counts, dead groups, d20
rolls, chance, class and race. **Check area** visits the square or opens the script for each warning (an unlinked
line, a missing reward, an impossible condition, identical trigger rectangles hiding an earlier event); warnings
don't stop a save. The flag toggle is "Suppress never-set warning" (Codex's review). Played in both games: log
`playtest/logs/2026-12-18-area-quests.md`. Helpers unchanged.

**Fixed: Shattered Lands placements from the area editor** (#1085, branch `claude/sl-placement-flags`): In Shattered Lands a placement added in the editor, or a
borrowed or Grey Isles thing with no rules record, was written without flag 08h. The
game stops reading an area's things at the first such row, so it and everything after
it never appeared. The Loader now sets 08h on every SL placement it writes.

**Fixed: the original games' script slips** (#1075, branch `codex/script-slips`, Codex's; findings by ElWardoLoco
of the Preserver Engine; the Loader's script and object copies only, helpers unchanged):

**Shattered Lands.** The Mayor of Gedron and the Lava Rift hermit pay the promised XP.
Arant can accept 7,000 ceramic. Selling Karas and his men pays the agreed price and leaves Gedron
undefended. The village keeps its record of Wyrmias. The Blind One's advice helps with Balkazar's
guards on a return visit. Two failed checks can destroy Tynan's diary. The prisoner, the dome's
thri-kreen, surrender and closing doors by Strength use the intended rolls. Teaquetzl's trader
can give brigandine leg armour. The Announcer's money box, quirri feathers and temple Helm +1 appear.

**Wake of the Ravager.** Beating the yuan-ti pays 125,000 XP each and clearing rubble pays 3,500.
The ore car, fire elementals, Sultan's guard, psurlons and kartangs appear where expected.
Alhena drops her armour, the chest and miner use real coins, and the bird and companions remember
earlier choices. Corrected a state check and restored the empty rack, the crossing for the Verini
children and missing bodies, including the miner in the hole.

**Fixed: six findings from Codex's review** (#1079, branch `claude/codex-issues-1068-1078`; issues #1068, #1069,
#1070, #1071, #1073 and #1078): a Loader tool's item write outside a pass is refused while the game's item or creature
table is still null, as in a pass (#1078); `guestmem.undone_on_error` makes no write after a short read of the old
bytes and puts back a process write that failed part way (#1068); plain paragraphs after the patch notes' lede (the
Ravager save conversion and backup notice) reach both HTML pages (#1073); `docicons` finds game files whatever their
case and names a missing one (#1069); DEVELOPMENT-CONTENT counts the three greater Chitinward pieces among the stock
`OBJEX.GFF`'s missing names (#1070); a `tables.py` comment gives the druid's 20th level as 5,500,000 XP (#1071).
Helpers unchanged.

**Changed: Draj's own customs in the arena's festival lines** (#1077, branch `claude/draj-arena-festival-lines`, Shattered
Lands; Daaki's ask after ElWardoLoco's Draj notes): the Announcer's festival openings name Draj's customs from the
books (the Flowery Wars on Highest and Lowest Sun, captives in their pens, the Jaguar Warriors and war drums, the Moon
Priests' rite for the fields on Zenalia), and the prizes come from House Tsalaxa, the Moon Priests, the noble clans
and the Master of the Two Moons. The prizes are no longer named, in the arena or in Chahl's line in Teaquetzl
(Daaki's ask). Wake of the Ravager has no arena: unchanged. Log
`playtest/logs/2026-12-18-draj-festivals.md`.

**Changed: The Merchants' Calendar** (#1077, same branch; both games; Daaki's pick): the calendar's name, The Calendar of
Tyr up to now, is the book's own: *The Ivory Triangle* p.7 calls the 375-day calendar of months and festivals the
Merchants' Calendar, kept by the merchant houses of many cities. The board and window titles, the docs, the
manual's year picture (`docs/merchants-calendar.png`) and the in-game pictures are renamed; the days are unchanged.

**New: Grey Isles creatures in the area editor** (#1059, branch `codex/area-editor-new-creatures`, Codex's): **Objects →
Isles art** places #1052's 16 figures (six portraits, nine disguises) in either game, with **Edit** for their stats; a
talk reply can **reveal self** or **reveal Masks** for a group, a short walk before the fight. A layout keeps a bank
name, a base number and stat overrides; only the Loader's working copy gets the game records, and missing art leaves
the layout out (named in "Started without"). Helpers unchanged. Log `playtest/logs/2026-12-17-area-creatures.md`.

**Fixed: free look only in a real fight** (#1065, branch `claude/free-look-fight-test`, Shattered Lands): #1058 told a
fight by DS:1168h, which the game leaves at 1 out of a fight, so the creation screen's waits could run free look and
move the hidden map. It now uses the game's own fight test (the fight state's +19h, as DSCLOG2 does), and `fl_wait`
tests for a foe's turn before letting interrupts on (a tick there left Recompiled's PICK A PSIONIC POWER window deaf to
the mouse). DSCLOG `e803e61c` (DSCLOG2 `c237afa3` unchanged); Dark Sun Recompiled's lists: its #279.

**Fixed: three findings from Codex's review** (#1066, branch `claude/codex-review-fixes`; issues #1064, #1061 and
Codex's PR 1062): Wake of the Ravager's Free Action potion rebuild leaves an altered or short `OBJEX.GFF` alone instead
of writing into it (`tests/test_ravobjects_short.py`); the area editor's installs check again at launch that an area
number is still free, and write their files all together or not at all; the developer docs give the icons' right
sizes. The helpers are unchanged.

**Fixed: every spell of the sequel's highest levels works** (branch `claude/spells-all-levels-review`, #1022; phase
1): real descriptions for the 21 spells that had only a name or another spell's text; Bigby's Clenched Fist summons
its own fist, Monster Summoning VI and VII their own monsters, Mordenkainen's Sword and Laeral's Blade strike,
Incendiary Cloud's damage grows with the caster, Mass Charm spares the caster's side, Level Drain drains, and
Disjunction, Magical Plague and Disruption can be cast; Prismatic Sphere no longer quits the game; Wall of Ash raises
its wall; Reverse Winds puts missiles at -5, Disruption stops foes casting for the fight, Rift strengthens the undead.
Report `reports/spells-all-levels-review.md`; plays in `playtest/logs/2026-12-17-*`.

**New: Dragon Kings' spell slots past 20th, and the thief's XP** (branch `claude/high-level-slots-dk`, #1053; phase
2): in Wake of the Ravager a preserver gets 10th-level slots and a cleric 8th to 10th from 20th, by Dragon Kings'
tables (a druid's stop at 7th); a preserver's level up offers the 10th-level spells but Rift, the monsters'; Reverse
Winds is every elemental cleric's, Disruption and Insect Host the air clerics'. A thief's XP past 20th is Dragon
Kings' (28th at most).

**New: thieves' illusions past 20th, and more for the Shinobi** (branch `claude/thief-illusions`, #1063; Daaki's
phase 3 of the high-level spells plan): in Wake of the Ravager, with AD&D's tables, a thief with no preserver or
wizard class casts Dragon Kings' illusions from 21st: the rogues' slots, cast at its thief level less 14, from 14
spells of 1st to 7th level (an ordinary thief's slots stop at 6th level up to the 28th-level cap), one learnt a level up and from scrolls. The Shinobi past 20th has slots of its own (up to
7 7 7 7 6 5 3) and casts at its thief level less 5 with no most; its list gains Fear and Rainbow Pattern (both games),
Summon Shadow and Mass Invisibility (the sequel's). An Elementalist's least slot at the 8th to 10th levels now waits
for a cleric's own first (20th, 23rd, 26th; it came at 15th, 17th and 19th). Played in both games.

**Docs** (#1063, phase 4): the magic page's slots and highest-level spells, the Shinobi and the kits' slot table past
20th, characters past 20th.

**Helpers after the spell work** (#1022, #1053, #1063): DSCLOG `dcf658f4`, DSCLOG2 `c237afa3` (Dark Sun Recompiled's
lists: its #282; #1065 then made DSCLOG `e803e61c`).

**New: free look in the enemies' turns, Space snaps back** (#1058, branch `claude/enemy-turn-free-look`; Daaki's
choice): while a foe acts, the screen's edge and a wheel drag move the view, and once moved it stays put through the
foes' turns (a shot or blow may still show where it lands, then the view goes back). **Space** in a foe's turn puts the
view on the foe acting and hands the camera back to the game. Shattered Lands: DSCLOG sites 152-155 (`free_look`,
`fl_plan_far`); Wake of the Ravager: DSCLOG2 sites 179 and 187 (`fl_look`), `camera_walk` holds the walk drift. Both
helpers change: DSCLOG `746e3cf0`, DSCLOG2 `414db2e8` (Dark Sun Recompiled's lists: its #279). Played in DOSBox and on
Recompiled, both games (`playtest/logs/2026-12-17-free-look.md`). Carries #1048's guide notes.

**Dev: the wide look box played** (#1060): `playtest/logs/2026-12-17-wide-look-box-278.md`. Log only.

**New: the area editor and script writer** (#1041, with #1051; Codex's, for the Grey Isles expansion): `Area Editor.bat`
(`dsloader/editor.py`, `editormenu.py`, `areaart.py`) edits a map from either game's own pictures (borrowing the other
game's tiles and object pictures where a layout asks) and joins it to the world with two-way doors; the script writer
adds talk, encounters, loot, quest flags and sight or rectangle triggers. Layouts are JSON; `dsloader/areas.py` builds
each on a copy of the scripts at the Loader's start, and leaves out (naming it in "Started without") one that fails
instead of stopping the start. Both helpers change for the new regions (COPY rows for every region; DSCLOG2 opens the
`RGN0xx2` copies): DSCLOG `e04ea710`, DSCLOG2 `10e20c0f`, so Dark Sun Recompiled needs their entry lists. Docs:
`AREA-EDITOR.md` (manual page *Make your own area*), `DEVELOPMENT-AREAS.md`.

**Dev: a test for one summon at a time in Wake of the Ravager** (#1029, Codex's): `tests/test_rav_summon_guard.py`.
Test only.

**Changed: fewer `.bat` files** (#1057, branch `claude/trim-bat-files`; Daaki's review of the `.bat` files):
`Start Game with Dice Log.bat` and `Play Wake of the Ravager.bat` are gone, as they only did what the Loader's
**Play Shattered Lands** and **Play Wake of the Ravager** buttons do. The two that start a game with no Loader window
are renamed for what sets them apart: `Play Shattered Lands (no Loader window).bat` and `Play Wake of the Ravager (no
Loader window).bat` (were `Play Dark Sun (in-game rolls).bat` and `Play Wake of the Ravager (in-game rolls).bat`;
every way of starting has the in-game rolls). The docs, the manual and their message boxes' titles follow.

**Dev: the Grey Isles art bank** (#1052, Codex's): creature figures, disguise reveals and six talk portraits for a
future Grey Isles area, with per-game palettes and review sheets, all under `reports/grey-isles-creatures/`. Nothing
in the games uses them yet, and nothing of it ships.

**New: Gaze Reflection and Spell Immunity with icons of their own** (#1055, branch `codex/spell-icons`, Codex's): on
the USE screen Gaze Reflection shared Minor Spell Turning's icon and Serten's Spell Immunity shared Spell Turning's. Now
Gaze Reflection shows a mirrored eye and Spell Immunity a blue shield, each drawn on its old icon's stone (Shattered
Lands' SEGOBJEX copy, Wake of the Ravager's RESOURC2.GFF; the Turning icons unchanged). Played in both games
(`playtest/logs/2026-12-17-spell-icons.md`).

**Dev: the hit chance test checks the Golden Girdle of Urnst with real sword types** (#1056, Codex's #1054). Test
only.

**Fixed: shadows and see-through figures after a restart** (#1050, branch `claude/reattach-shadows-ghosts`; Codex's #1049):
after the game was started again inside the same DOSBox, the dice log kept the last game's shadows and see-through
figures, which write only what changed since they last wrote. The new DSCLOG's switches, left 0, were never set: no
shadows, and an invisible member could be drawn solid. Attaching now makes both afresh, as it does the dust and the
rings (Wake of the Ravager's own ghosts were already made again; its shadows are made afresh the same way).
`tests/test_codex_1049.py`.

**Fixed: the manual's search opens what was typed** (#1047, branch `claude/manual-search-enter`; Codex's #1046): an edit and
Enter within the box's 120 ms wait opened a result of the search shown before the edit (`gythka` up, `bracers of
defense` typed: the gythka's section). Enter now makes the results again when they were made for another search, and
keeps the one picked with the arrows when the search is the same. `tests/test_codex_1046.py` (Chromium with its clock
held, `tests/manual_search_enter.js`; skipped without node and Playwright).

**New: search in the manual, and its pages in menus** (#1042, branch `claude/manual-search`; Daaki's asks): the bar's nineteen
page links are now four drop-down menus (Getting started, Rules and play, Wake of the Ravager, Spoilers; the page on
show's menu marked; one open at a time, Escape or a click elsewhere closes it), and a search box under them (or
**/**) finds words anywhere in the manual's nineteen pages as they are typed. Each result names its page and section
with a line of its text, the words marked; Enter or a click opens the page at that section with the words marked
there. It runs in the page from `manual/search.js` (`dsloader/manualsearch.py` reads the made pages back section by
section and puts them before `manualsearch.js`), so it works opened from the disk by the Loader's **Help** button as
online, and sends nothing anywhere. `tests/test_manual_search.py`.

**Docs: the GFF free list and header** (#1044, branch `claude/gff-free-list`): DEVELOPMENT-INTERNALS and `gff.py`'s
comments describe a save's GFF layout: the 28-byte header, the table of contents ending in a free list of holes, and old bytes after it. Docs and
comments only.

**Fixed: Put a save in a slot keeps every earlier backup** (#1038, branch `claude/replaced-backup-name`; Codex's #1036): the
"Replaced - ..." copy of the save a restore replaces took the first name `os.path.exists` called free, and that is
false on a disk error too, so an earlier backup whose details couldn't be read was written over. Now a name is free
only when it is known not to be there (a link going nowhere counts as taken); any other error stops the restore, the
slot and every backup as they were, and the Loader shows it. Both games. `tests/test_codex_1036.py`.

**Fixed: a Battle Dancer's starting bow comes with its arrows** (#1040, branch `claude/battle-dancer-arrows`; Codex's #1039):
with kits and Fuller starting gear on, the bow was given with one free item record past the game's reserve, the arrows
were then refused, and every later pass found a missile weapon and gave nothing, so the Dancer had no arrows even once
room came back. Now the bow is given only with room for both, and taken back if its arrows are refused all the same,
so a later pass gives the two together. Both games (`startgear.fill`). DEVELOPMENT-CHARACTERS.md names the Battle
Dancer's bow and every missile kind that counts. `tests/test_codex_1039.py`.

**Fixed: no item list made from a damaged free object list** (#1037, branch `claude/free-object-cycle`; Codex's #1035): the
Loader made a new item list for a creature (a backpack list in `npcitems`, a worn one in `pickpocket`; Kalzith's stock
and Semyon's list use the same check) after checking only how many objects were free. A damaged free object list, an
object naming itself or an earlier one as the next, handed out the same object again: two creatures got the same item
list, and the list's head was left on an item. `ring.Items.spare_things` now walks the list, as `spare_items` walks
the free item records (#897), and refuses one that loops. Both games' real lists end cleanly (read in memory: 138
objects in the pens, 135 in Wake of the Ravager), so play is unchanged. `tests/test_codex_1035.py` (four kinds of
damage, both ways a list is made, both games' layouts); the tests' fake games end their free object lists as the game
does.

**Fixed: two developer tools refuse what they can't use** (#1034, branch `claude/codex-import-layout-checks`; Codex's
#1031, #1033, #1032): `python -m dsloader.inventoryart import` refuses a class outside 1-8 (or a figure outside
its list) before reading or writing anything; class 0 or 9 used to rewrite the garment archive with a broken or
miskeyed layer. The Memory tools' Reload layout refuses a sheet link Assign can't use (no match, a match that
isn't three numbers, a link to an unknown record, or one the sequel's layout loses), keeping the working layout
and saying why; Assign used to raise. And `icons.py`'s notes give the bracers' six tiers and the cloak's real
colours. Test: `tests/test_codex_1031_1033.py`.

**Fixed: a thri-kreen's chatkcha kept on a refused move** (#1030, branch `claude/keep-chatkcha-refused`; Codex's #1028): in
Wake of the Ravager, a new warrior's first missile pick (a thri-kreen's sling) made the weapon in the missile slot
the new +1 weapon when that weapon couldn't go into the backpack (no free cell, or the item list at its reserve),
so the chatkcha +1 was lost. Now nothing changes then and a later pass moves it and gives the new weapon, as a
shield that can't move (#855). Test: `tests/test_codex_1028.py`.

**Dev: two notes put right** (#1026, branch `claude/playtest-zombie-quest-count`; Codex's #1021, #1024): the playtest
guide no longer tells a tester to kill a `<defunct>` DOSBox with -9 (it has already exited; its parent reaps it)
apart from restarting a wedged Xvfb, and `questdraft.SEQUEL`'s comment no longer says 93 of Wake of the Ravager's
350 scripts are left out: all 350 decode, as `test_ravquests` checks.

**Fixed: the Sunking Crown stays gold as an elf ages** (#1025, branch `claude/crown-stays-gold`; Codex's #1018): the
crown's gold shares colours with elven hair, and hair aging greyed the hair's places after the gear was drawn, so on
an old elf or half-elf part of the crown turned grey. Now the pixels a helm (and its sparkle) is drawn on are left
out of the hair greyed, also where the helm's colour matched the hair under it; the hair showing still greys. Both
games (the sequel's party pictures are made the same way). Tests: `tests/test_greyhair_crown.py` (Codex's, from PR
#1020, and one more).

**Docs: the Healer's and the Poisoner's kit texts** (#1023, branch `claude/athas-kit-texts`): CHARACTERS names the
Poisoner's Forest Ridge (the jungle beyond the Ringing Mountains, named at last), and the Healer walks the caravan roads and city gates tending the dying
instead of serving before the temples (Daaki's pick); the halfling race line stays as it was. Dark Sun Recompiled's
wide creation panel reads these words from CHARACTERS (`creationinfo.py`).

**Dev: the multiclass kit groups' comments** (#1017, branch `claude/kit-group-comments`; Codex's #1015): `kitpages.py`'s
docstrings and DSCLOG's comments still gave the multiclass groups as 9-13 and pairs of classes; they are 9-19,
one of them three classes (the thri-kreen Wasteland Seer). Comments only: DSCLOG assembles the same (4d90d285).

**Fixed: outfit pictures written into a new copy** (#1014, branch `claude/outfit-copy-stamp`; Codex's #1011): an
outfit update wrote its pictures at the places it had read, even when the Loader had since put a new copy of
the objects file there with another layout, so other pictures were overwritten and the update counted as done.
Now the file opened must be the one those places came from (its time, size and file number); else nothing is
written and the next update reads the new copy. Both games (Shattered Lands' SEGOBJEX copy, Wake of the
Ravager's OBJEX2.GFF). Test: `tests/test_codex_1011.py`.

**Docs: an editorial pass for clearer player pages** (#1013, branch `claude/editorial-review-pass`; Daaki's editorial review): the README and patch notes open with what the mod does; the Loader page names who does what, what named saves keep, and when the AC breakdown shows dashes; the dice log says to untick Show details to hide the working; Ravager's save conversion gives the `.42H` copy's lifetime and the cost of converting back before the command; night fighting, EXIT at creation and at a level up, the Seeker's slots (now a table), spell immunities, festival prizes and Celgor's page put the condition first. Contributor and playtest pages open with their routes.

**Docs: Codex's second documentation review** (branch `claude/docs-review-two`): each finding checked against the code. The README's antivirus advice no longer says to allow a detection (a SmartScreen notice isn't one; report a detection); updating names `dos/RAVITEMS.GFF` at the first step; the Loader's engine label is quoted as it reads; Restore defaults leaves For developers alone (LOADER table and heading); the GUS row's fallback (MT-32 before FM, the sequel's CD audio); festival prizes' Where cells and the CHA table's festival row; up to six Kalzith scrolls; transfer button names; the Characters card's birthday; `reports/README.md` lists the newer reports.

**Fixed: spell arrows go back to a Spellarcher's stack with room** (branch `claude/arrows-split-stack`, #997), Codex's
#993, both games: the return pass tried only the archer's first stack of that spell, so with it full and the pack full
the arrows stayed with a member who can't ready them though a second stack had room; `spellarrows._to_archer` takes the
first stack with room for them all (Codex's `tests/test_stray_stacks.py`, from #996).

**Changed: the Loader's carved stone look and summary cards** (branch `claude/loader-carved-stone`, #984, Codex), both
games: a 50 px title strip in the installed game's font (a system font otherwise) holding the status line and the
connection light; carved tabs and buttons, weathered stone borders, silver name plates and portrait backdrops; each
live party card opens as a summary (portrait, HP, PSP, condition, AC, scores, race, classes, age, Move, armour) with
**Show details** / **Hide details** for the full sheet, and a wide pane doubles the portrait with the scores beside
it (`partyview.py`, `theme.py`). Original GPL v3 artwork (README and manual credit lines); review pictures in
`reports/loader-ember/` and `reports/loader-character/`.

**Fixed: one Ctrl+0 puts the party divider back** (branch `claude/zoom-reset-once`, #994), Codex's test #989, both games:
`Viewer.zoom` measured the widgets before Tk's pending geometry work, so the divider was placed for the old font
sizes and a second Ctrl+0 moved it again; it runs `update_idletasks` first (`tests/test_party_zoom_reset.py`).

**Fixed: one unreadable sequel spell icon no longer replaces all nine** (branch `claude/ravager-icon-one-fails`, #990), Codex's #988,
Shattered Lands with Wake of the Ravager installed: `wotrart` dropped every picture it took from the sequel when one
lookup or decode failed, so all nine fell back to tinted Shattered Lands stand-ins. Each icon now falls back alone;
an unreadable shared resource still falls back whole.

**Fixed: Options stays shown when a tall section closes at the bottom; the dice log names a fight slot's new creature** (branch `claude/codex-options-dicelog-name`, #983), Codex's #979 and #980, both games. Closing a section scrolled to the bottom shrank the Options frame wholly above the view, which sends no resize, so the tab went blank: the scroll area now fits again when the frame is unmapped. The tracker kept a combatant slot's cached name while another creature took the slot, so a Defiler's death was logged as the Mountain Stalker's: the name is kept only while the slot holds the same creature.

**Changed: the Loader's character cards framed** (branch `claude/loader-stone-edges`, #982, Codex), both games: stone borders round the party cards, gold name plates, and a connection light by the status line (hollow when not attached, amber during a reported Recompiled build, green when attached). Original GPL v3 artwork (README and manual credit line); before and after pictures in `reports/loader-borders/`.

**Dev** (#925, Codex's tests; #976): a test that Restore Youth keeps a 365-day save's natural birthdays, with Codex's tests for interrupted equips, Tari stat updates and birthday writes; design proposals for Recompiled's launcher and the Loader in `reports/launcher-loader/`.

**Docs: a Calendar of Tyr section** (branch `claude/calendar-docs`, #968): PLAYING-WITH-THE-MOD's section with Codex's
picture of the year (`docs/calendar-of-tyr.png`), a FEATURES entry, a RAVAGER row, and the start dates as 15 Macro / 15
Octavus.

**New: festivals of the Calendar of Tyr** (branch `claude/tyrian-festivals`, #971, Daaki's), both games: the three
five-day festivals, Highest Sun and Lowest Sun told in the dice log and combat log; shops 10% less on a festival day
(40% the most; DSCLOG's FIRE_SUNS bit 7 = FESTIVAL_DAY, DSCLOG2's header word at +2140: both helpers changed); three
merchants' greetings in each game; Shattered Lands' arena: the Announcer's festival opening, double purses (the awed
crowd's too), two prizes on each festival of the first year, the king's thousandth-fight gifts at the next festival
(`dsloader/festivals.py`, game numbers 140-146 / 165). The games now open on 15 Macro and 15 Octavus
(`tyrcalendar.START_DAY`). Played in both games (`playtest/logs/2026-12-16-festivals.md`).

**Docs: updating, antivirus advice and the Loader's labels** (#1010, branch `claude/docs-review-two`, Codex's second documentation review; each finding checked against the code)
- Corrected: the upgrade checklist names `dos/RAVITEMS.GFF` at the first step, and the README's antivirus advice no longer says to allow a detection (a SmartScreen notice isn't one; report a detection).
- Matched to the controls: the Loader's engine label as it reads, Restore defaults leaving For developers alone (LOADER table and heading), the GUS row's fallback (MT-32 before FM, the sequel's CD audio) and the transfer buttons' names. The Characters card's description adds the birthday.
- Added: where each festival prize is found, and the festival row of the CHA table. Celgor's shop holds up to six scrolls, not always six.
- Updated: `reports/README.md` lists the newer reports.

**Fixed: roofed squares after a refused map read** (branch `claude/roof-map-retry`; Codex's #1007): with Day and
night on, one refused read of a region's map file kept that region open ground for the rest of the session, so
a roofed square (a Shattered Lands town's house, Wake of the Ravager's Ptar's cave) was drawn in the blue
outdoor night. Now a map that couldn't be read is read again when the party comes back to the region, or five
seconds on; a map read is kept. Both games. Test: `tests/test_codex_1007.py`.

**Fixed: Spellarcher buttons after a refused read** (branch `claude/arrows-retry-read`; Codex's #1004): in Wake of
the Ravager, one refused open of the Loader's `OBJEX2.GFF` (locked for a moment, say) kept the spell arrow buttons
off for the rest of the dice log, and for a new log in the same Loader too. Now a read error isn't remembered,
and while the arrows' objects aren't found the log looks again every 5 seconds; a copy without them still
keeps the buttons off. Shattered Lands' arrows read no such file. Test: `tests/test_codex_1004.py`.

**Fixed: starting gear after a refused move** (branch `claude/kit-armour-retry`; Codex's #998 and #999): when
the item list was full at its reserve, the game refused a move and the Loader didn't notice. In Wake of the
Ravager, a kit's leather armour, made in place of packed ring armour, then stayed in the backpack for good,
because later passes saw allowed leather and left it there. Now a later pass moves that leather onto the body
while its place is empty. In both games, fuller starting gear logged "takes the ... from the backpack in hand"
even when the weapon stayed in the backpack; now that line is written only when the move is made. Tests:
`tests/test_kit_armour_retry.py` (Codex's, from PR #1001), `tests/test_codex_999.py`.

**Fixed: a repeat transfer's items** (branch `claude/transfer-cache-chunks`; Codex's #995): a second party
transfer used an earlier transfer's own object from `RAVITEMS.GFF` when only its object was there, so an
item whose item record was lost became a money bag in Wake of the Ravager, and a lost picture was never
made again. Now an earlier object is used again only with its object, item record and picture all there;
one with any missing is made anew. Test: `tests/test_codex_995.py` (real game files).

**The Loader's tabs trimmed** (branch `claude/loader-tab-trim`; Daaki's choice): players see Characters | Dice log,
Journal, Options. **Changed:** the Dialogue tab is folded into the Journal, each talk with its speaker's portrait (Wake of
the Ravager's faces now too, from its own files), **Name speaker...** and the right-click on a name; with Keep a journal
off the tab shows this session's talk. The Spells tab is gone (the manual's MAGIC.md has the spells). All fields and
Memory tools are hidden unless the Options tab's new **For developers** switch shows them. **Docs:** LOADER.md, the
patch notes, `docs/dicelog.png`, `docs/journal.png` (was `dialogue.png`) and `docs/options.png` retaken.

**Festival prizes in Teaquetzl** (branch `claude/teaquetzl-festival-gifts`; Daaki's ask): the party leaves
Draj's arena early, so its festival prizes could be missed. Now Chahl names a festival day when the party
talks to him (script 184's welcome), and in the game's first year that festival's two prizes, if no arena
visit gave them, lie in the party's hut where the council's alliance rewards go (the tiles 107-109, 61). The
game's own reward routine isn't used: when those tiles are full it moves things off the map. Each pair still
comes once a game. Shattered Lands only (the sequel gets no prizes, Daaki's choice).

**Docs: the sources credited in full** (branch `claude/rules-sources-credits`): the project page's
credits now name every book the mod's rules come from, the calendar's among them: the Dark Sun boxed set
(the year and its names), *The Ivory Triangle* (the months and festivals), the *Dark Sun Campaign Setting*,
*Spells & Magic*, the *Arms and Equipment Guide*, the *Encyclopedia Magica*, the Forgotten Realms books and
athas.org's "Dark Sun Races". Wake of the Ravager is credited beside Shattered Lands, with both games'
manuals and clue books.

**Docs: the in-game Calendar of Tyr pictured** (branch `claude/calendar-screenshots`): the manual's
calendar section showed only the drawn year, not the calendar the combat log's date opens. It now has two
grabs of that screen, taken in play: Shattered Lands on 1 Dessalia and Wake of the Ravager on 1 Assalia.

**Dev: room in Wake of the Ravager's helper** (branch `claude/ravager-helper-room`): DSCLOG2's segment was 128
bytes past its 2 KB margin. `PROT_SCAN`, `CON_SHARE` and `WS_BUILD` now run from its tail behind segment stubs
(as `CHA_PRICE` does), freeing 1,040 bytes: 1,168 past the margin, upper memory 3 paragraphs more. No change in
play; Dark Sun Recompiled has entry lists for the new helper.

**Docs: how to open the calendar** (branch `claude/calendar-open-in-game`, #986, Daaki's question): the Calendar of
Tyr section and FEATURES say to click the combat log's date to pause and see the year.

**New: the Calendar of Tyr screen** (branch `claude/playable-calendar`), both games. Click the date in the
combat log to pause and browse the year. Recompiled shows the calendar in its own window, with all three
festival ranges beside the month in wide view. DOSBox uses the Loader’s full-screen calendar.

**Fixed: a surviving NPC's staged light taken back after a short read** (branch `claude/staged-light-short-read`),
Codex's #972, both games: the light put in a hostile NPC's pack for the death pass stayed there for good when the
first look at the survivor after the fight read its record short (the short record failed the alive test and the
staging was forgotten). A short read now keeps it for the next whole look.

**New: `dsloader transfer`, the party transfer for Dark Sun Recompiled's picker** (branch `claude/mod-party-transfer`),
both games: the Options tab's **Take the party to Wake of the Ravager...** as a command of its own, with no Loader
window (`viewer.take_party_window`, `take_party_alone`; `--game-dir` and `--ravager` name the folders, else the
Loader's own). Recompiled's picker hands its **Transfer a party** to it when the mod is there, where it ran SSI's
CHARTRAN, which turns the mod's items into money bags (Daaki: "a pretty big issue"; darksun-recompiled's
`claude/mod-party-transfer`). Played: the picker, the Loader's save choice and report, and the party's Shocking
Arrows, Ring of Protection and short sword in the sequel where CHARTRAN gave money bags.

**Fixed: the Ravager portrait import takes .PNG and .Png from a folder** (branch `claude/portrait-import-case`),
Codex's #967 (a maintainer tool): on Linux a folder's pictures were taken by a case-sensitive `*.png`, so 13.PNG
and 14.Png were left out without a word (a zip's were taken). Now any case of `.png` is taken, regular files only.

**Fixed: no wound lost to a cut read, and none put on an attack from before a record reset** (branch
`claude/dice-log-short-snapshot`), Codex's #960 and #961. Both games: one creature record read short took a half-read
name for a new creature and its HP for the last seen, so the next whole read saw no fall and the wound went unlogged
(a two-byte read raised IndexError): a short record now tells that pass nothing. The readable log left an earlier
hit's HP slot open past "its record set anew" (#954), so the next wound filled that old row: the reset line now
gives that target's slot up and shows as its own row.

**Fixed: a save from a lost journal never shows another campaign's dialogue** (branch `claude/journal-next-id`),
Codex's #963, both games: the id of a save's head that the journal file lacked was kept past only in memory, so
after a Loader restart a new campaign's entry took it and that save showed the new campaign's dialogue. The file now
keeps the id as a `{"next": N}` line (skipped as no entry by older Loaders), read back before ids are given out.

**Fixed: a save slot that can't be checked is never taken for an empty one** (branch `claude/save-slot-unknown`),
Codex's #957 and #962, both games. "Put a save in a slot" with a game folder that can't be listed (Linux: write
and search, no read) found no save in an occupied slot, so it asked nothing, kept no "Replaced" copy and wrote over
it: the slot's save is now found by its name, and a file whose metadata can't be read counts as a save
(`namedsaves.existing_slot`). F5 and the autosave counted a save whose
date couldn't be read as an empty slot and wrote over it with a slot free: now a free slot is only one with no save,
and with none free and a date unread nothing is written (the dice log says why).

**Fixed: the item watch counts each hand-over once** (branch `claude/itemwatch-one-handover`), Codex's #956, both
games: two copies of the same item gone and one come back under a new number (handed to another member) left
no line and no report, as each copy took the one arrival for its own hand-over. Each arrival now stands for one
hand-over (#883's check kept: an arrival before the item went is none), so the lost copy is reported; a copy
still whole outside the party takes no arrival (Codex's review).

**Fixed: quick keys use the running Recompiled game's own folder** (branch `claude/quick-save-game-folder`), Codex's
#955, Shattered Lands: attached to a game running as Dark Sun Recompiled with DOSBox chosen for the next start,
the Loader refused the game folder when it had no bundled DOSBox, so F5 and F9 chose their slot from another
install found on the drives (F5 could write over slot 1 with slot 5 free) or did nothing. A running Recompiled
game's folder now needs only DSUN.EXE (`launch.find_game_dir(..., recompiled_running=True)`).

**Fixed: a record set anew read as damage** (branch `claude/record-reset-not-damage`), both games: when the game
set a creature from one record to another, its most HP changing with its HP, the dice log read the difference as a
wound, or as the damage of a spell still in its window: as the arena's opening show ended, Celgor's change from 25/45 to
his pens' record, 18/18, read "Defiler takes 7 from Magic Missile, now 18/18 HP". A change of the most HP now reads
"now 18/18 HP (its record set anew: was 25/45)" (tests/test_record_reset.py).

**New: Tyrian birthdays** (branch `claude/tyrian-birthdays`), both games: each character has a birthday on the
Calendar of Tyr (375 days: twelve months, three festivals; the TSR boxed set's year names, the Ivory Triangle's
months), worked out from the name and race (no save change; old saves get one too), and ages on it instead of at
each 375 days of the clock (`16 Fortuary is Gerakis's birthday: Gerakis is 35.`). Shattered Lands begins in the Year
of Priest's Defiance, Wake of the Ravager in Wind's Reverence. The day and the birth year go to Dark Sun Recompiled's
wide inventory (`Born 16 Fortuary`, the year under it; with Dark Sun Recompiled 0.2.6) and the Characters tab.
The birthday line shows in the in-game combat log out of fights. The calendar's day replaces "Day N" in the combat
log's header, the save names and the Journal (`16 Fortuary, 14:20`; the Journal's headings with the year; Wake of the
Ravager's narrow autosave names drop the hour where the area would be cut). SL's year count stays, for Restore
Youth's floor only. Played in both games on Recompiled: the birthday line, AGE one on, the birth year the same. New `dsloader/tyrcalendar.py`, `tests/test_tyrcalendar.py`.

**Fixed: Codex's #950** (branch `claude/celgor-asks-once`), Shattered Lands: Dinos's and the Trustee's questions
about Celgor stayed in their menus after they were answered, where the game's own questions and Semyon's go until
the next talk, as PEOPLE.md and the manual say. Celgor's questions now have flags of their own (766, 768 and 773,
those Kalzith's questions had), cleared as each is answered (tests/test_codex_950.py, on the game's own scripts).

**Fixed: Codex's #946** (branch `claude/quick-save-running-engine`), Shattered Lands: a Loader attached to a Dark
Sun Recompiled game it hadn't started (no game in its lock file), with DOSBox chosen for the next start, took the
quick saves from GOG's cloud_saves, which Recompiled doesn't use: F5 wrote over an old quick save although a slot was
empty in the game folder, and F9 chose that empty slot. The quick save keys now go by the engine the Loader is
attached to (tests/test_codex_946.py).

**Changed: picking pockets takes lights by day only** (branch `claude/pickpocket-lights-by-day`), both games, the
user's rule: a torch or a hooded lantern can now be lifted by day only, the lantern though it weighs 20 (2 lb); at night
it is lit and its owner would see the light go, so the thief leaves it (`pickpocket._light`, by the item's picture); with nothing else to
lift, the thief takes no coins, so the person can be tried again by day. In play that is a
seller's stock (Melkor, the Bowyer, the Armor Merchant; Notaku and the sequel's stalls). New test in
`tests/test_pickpocket.py`.

**Fixed: helm bands in both games** (#939)
- Half-giants and halflings keep their helm band across the brow when they
  raise a bow, with or without a class outfit.

**Fixed: Codex's #943** (branch `claude/semyon-refused-write`), Shattered Lands: with New items on, a write refused
while Thornwall went onto the pens' weapon rack (the game busy with its items) left the item record it took in no list,
one spare record fewer each time, and with the game's spare records near the reserve the shipment never came: Semyon's
tip led to the plain polearm alone. A refused write now puts back everything written before it, and the next pass
ships Thornwall (tests/test_codex_943.py).

**Fixed: starting ages that changed at each load** (branch `claude/steady-starting-ages`), both games: a character with
no age yet (Wake of the Ravager's own party, a save from before ages) got one rolled with fresh dice each time the
Loader saw it, so loading such a save again without saving gave other ages (Ar'Anda 24, 22, 20 in three loads). The
dice now go by the character's name, race and scores (`aging.starting_rng`): the same age at every load, and a save
keeps it as before. Played in both games: Wake of the Ravager's `ravager-after-ambush` loaded twice gave the same
four ages; a save after them kept them on reload. New test in `tests/test_aging.py`.

**Fixed: Codex's #936 and #937** (branch `claude/codex-936-937`), Shattered Lands:
- #936: Celgor's opening show took a short read of a fighter's record (memory read only in part) as that fighter
  beaten, so the arena could be told the wrong winner and the pens show the wrong people. Nothing is decided on a
  short record now (`celgor._whole`); after the fight the fighters are kept until a whole record tells the end.
- #937: a damaged RESOURCE.GFF whose title font (FONT 100) had a glyph past its end stopped the Loader's window
  from opening. A font with any glyph outside its chunk is now treated as missing (`art.Font.whole`): the Loader's
  own letters, the rest of the game's pictures kept. The games' own fonts are whole.
New `tests/test_codex_936_937.py`.

**Fixed: DSCLOG** (branch `claude/def-line-align`), Shattered Lands: the inventory's "DEF" and its value sat one
pixel below "AC" on the same line (the helper wrote them at row 72h, the game writes AC at 71h); now at 71h, as Wake of
the Ravager's helper already had it. The wide inventory copies those glyphs, so its AC, DEF and PSI line is level too.

**Fixed: Codex's #934** (branch `claude/freeze-running-engine`), Shattered Lands: a Loader attached by Reconnect
to a running game it didn't start chose the freeze report's saves by the Options tab's engine for the next start:
on Dark Sun Recompiled (which uses the game folder) with DOSBox chosen for next time, the zip carried
`cloud_saves`' copies, and the other way round. A game seen in memory now decides by the engine it runs on
(`freeze.loader_bundle`); with no game seen, the lock file's game or the Options tab's choice, as before. Wake of
the Ravager mounts no overlay and was right. New `tests/test_codex_934.py`.

**Fixed: Codex's #929 and #931** (branch `claude/freeze-zip-slots`), both games: a freeze report's five newest
saves. #929: with `SAVE01.SAV` and `save01.sav` side by side (Linux), the zip took whichever spelling the folder
listed first under the slot's name, not the file the game loads; it now takes `namedsaves.visible_save`'s. #931:
any `SAV<letter><two digits>.SAV` counted as a save, so newer files named like slots the game can't load
(`SAVE00`, `SAVE11`, `SAVQ99`, `SAVX01`) could take all five places; only the save window's slots (SAVE, SAVB,
SAVC, SAVD, SAVQ, 01 to 10) count now. New `tests/test_codex_929_931.py`.

**Fixed: Codex's #927 and #928** (branch `claude/codex-927-928`), Wake of the Ravager:
- #927: a party loaded with an earlier Loader's 365-day-year birthday in its age (day 370), watched past day 375,
  then moved on more than two days at once, lost that birthday's credit: the watch began again where the old and
  new years agree (day 378), so Restore Youth took a lived year back as magic's, with a system shock roll. The same
  party with the clock moved on now keeps the credit it had (`aging.old_year_credit`); another party, or the clock
  set back, starts again. Shattered Lands keeps its own count of years and never had this.
- #928: Mystic Shield kept Minor Globe's 1d1 duration die and lasted a round more than its "1 round per level";
  its record now takes Iron Body's time (1 round a level, no dice).
New `tests/test_codex_927_928.py`.

**Fixed: Codex's #924** (branch `claude/outfit-refresh-retry`), both games: in Wake of the Ravager, when a short read of the
game's memory stopped the Loader halfway through making the game load a party member's new outfit picture (its
cache entry made stale, the map figure's slot emptied), the picture was already counted as shown and never
loaded: the old outfit could stay on screen though the copy had the new one. The reload is now tried again on
the next pass until it finishes (`RavDresser._reloads`); a reconnect over an already dressed copy still loads
nothing anew. Shattered Lands' Dresser had the same gap (a short read after the copy was written left the
outfit unmarked, and the next pass's reconnect shortcut then loaded nothing): `Dresser._reloads` there too.
New `tests/test_codex_924.py`, both games.

**Changed** (branch `claude/athasian-year-375`): for *Ages and magical aging* (always on), a year passes each 375 days
of game time, Athas's year by the Calendar of Tyr (the Dark Sun boxed set), not 365, both games (`aging.YEAR`).
A save counted on the old year may hold more years than its clock now gives: they stay lived (Shattered Lands
keeps its count; no one ages till the clock passes it), and Restore Youth never takes them back as magic's
(Codex's review). CHARACTERS.md, FEATURES.md, DICE-LOG.md and
DEVELOPMENT-RULES.md describe it.

**Fixed: Codex's #921** (branch `claude/effect-records-113-118`): the descriptions of Wake of the Ravager's
"ns_effects" patch (`ravspells.effect_patch`, its comment in `ravager.py`, `test_ravspells`) said it writes the
effect records 113-116; it writes 113-118, Iron Body's 117 and Immunity to Undeath's 118 too. Words only; the
new `tests/test_codex_921.py` checks the span.

**Fixed: Codex's #916** (branch `claude/quest-filter-progress`): the Journal's Quests view, filtered with
"Only entries with", finds an open quest by the progress line it shows ("Done so far: 2 of 3"), both games.
Before, typing "2 of 3" hid the quest it was drawn under. A finished quest, or one with no such line, is still
not found by it, as LOADER.md now explains.

**Fixed: Codex's #914** (branch `claude/item-move-refused-write`): an item the Loader moves from one of a
creature's lists to another (an arena champion's armour put on, `pickpocket.place`; a gift put in the list that
counts it, `mend_npc_lists`) stays in its own list when one of the move's writes is refused, and the next pass
moves it, both games. Before, it was taken out of its list and never put in the other: the mul's scale chest
armour was lost. The moves run under `guestmem.undone_on_error`, as Pick Pockets' (#906). Codex's test (#915)
is taken in.

**Fixed: Codex's #908** (branch `claude/ravager-panel-load-clicks`): in Wake of the Ravager, a click while a
saved game is loading (the dragon-and-orb picture up, the combat log's panel unseen) no longer reaches the
panel: where + or − would be, it made the log bigger or smaller and kept that size in the settings. DSCLOG2
counts a press on the panel only while the map's main loop has run in the last two BIOS ticks (`PANEL_HERE`,
as L's `L_ON_MAP` already did); a game loading keeps the screen word the map's. Shattered Lands' DSCLOG checks
the page on show and was not touched. DSCLOG2 now `2c28ef6a`.

**Docs: a thief's skills in the manual's wide view** (branch `claude/manual-thief-skills`): the
start page's wide inventory part names the SKILLS column a thief's page gets, with a picture of
Cilla (Shattered Lands) and Ar'Anda (Wake of the Ravager), 4:3 beside wide (Daaki's ask).

**Docs: the wide view in the manual, and the latest releases** (branch `claude/manual-wide-view`): the start
page's Dark Sun Recompiled section has a new "The wide view" part (the map, zoom, the inventory and item
parchment, the creation board's panel and pick buttons, the other screens), with pictures from both games
of the game's own 4:3 beside the wide view, a GIF of the zoom and four pages of the creation panel; every manual page's bar, and the start page's "Where to start",
link the latest release of Obsidian Edition and of Dark Sun Recompiled.

**Fixed: Codex's #909** (branch `claude/birthday-refused-write`): with ages on, a year of the game's clock
passed while one of the Loader's writes is refused (by its guard) is taken back whole and passed on the next
look, both games. Before, Shattered Lands counted the year with no one older, or made a member older without
the score changes, or changed a score on the sheet but not on the creature; Wake of the Ravager lost the year
the same way. The undoing (`guestmem.undone_on_error`, Pick Pockets' since #906) is shared. Codex's test
(#910) is taken in.

**Fixed: Codex's #905** (branch `claude/pocket-refused-write`): a pocket picked when one of the Loader's
writes into the thief's backpack is refused (by its guard, or the game busy with its items) leaves the pocket
as it was, and the next try takes the item, both games. Before, the item was gone from the pocket and never in
the backpack, and the retry, finding the pocket empty, paid ceramic pieces instead.

**Fixed: Codex's #901** (branch `claude/monster-mend-retry`): with the manual's monsters switched on, a Styr or
a Tari of a saved game that the Loader had begun to change (to the manual's numbers or back) when one of its
writes was refused is finished on the next pass, either way. Before, it stayed with some of the game's
numbers and some of the manual's (a Tari of the manual's kind with the game's THAC0, Hit Dice and AC, say),
and switching the option back didn't mend it either. A change undone part way is undone from its far end, so a
second refusal on the way back leaves a creature the next pass still finishes. Numbers set any other way are
still left alone. Codex's test (#902) is taken in.

**Changed: no Kalzith anywhere, Shattered Lands** (branch `claude/remove-kalzith-mentions`, Daaki's ask of
2026-12-15): Celgor replaced him, so the pens' defiler is only ever Celgor (after a win in the arena's opening
show) or nobody. The Options switch reads "Celgor, the defiler of the arena's opening show: a fairer match for
the rampager, and the slave pens' scroll seller if he wins" (its settings key stays `kalzith`, so settings.json
files keep working); the Loader's two "left out" messages name Celgor. A game from before 2.21.5 (number 138 at
0, its show the game's own) has no defiler in the pens either: the pens' master script takes him off their map
as the party comes in, as it does when Celgor died, and sets 138 to 7 (`celgor.OLD_GONE`). Dinos's and the
Trustee's questions about Kalzith and his "Kalzith. I kept the tallies..." story are gone, and the dice log's
"leaves:" line names Celgor. The manual (features, people, items, the Player's Guide, Loader, dice log, Ravager
pages, the patch notes) describes Celgor only; `docs/celgor-shop.png`, `pens-asks.png` and `pens-asks-dead.png`
retaken in the game with Celgor, `kalzith-body.png` and the scroll icon renamed for him. The code keeps its
names (`kalzith.py`). The sequel had no Kalzith. Log: `playtest/logs/2026-12-15-no-kalzith.md`.

**Docs: plain words for "says so"** (branch `claude/plain-says-so`, #985, Daaki's ask): every "says so", "say so"
and "said so" in the players' and developers' pages and this changelog now says what is shown or told ("the
Announcer declares him the winner", "the dice log shows the roll"). Code comments, the archived changelog and
published release notes are left as they are.

**Docs: the reorganisations from Codex's documentation review** (#949, #953): the README's tour one line a family
of changes, a table of which engine starts, where each engine reads Shattered Lands' saves, what the mod writes and
how to recover, the speed table without cycles (they differ by engine: PLAYING-WITH-THE-MOD's table) and a shorter
FEATURES catalogue; the module map moved to DEVELOPMENT-MODULES.md; the playtest guide's fight and spell recipes
moved to PLAYTESTING-FIGHTS.md and PLAYTESTING-SPELLS.md; `docs/dicelog.png` retaken on an acid round (the old one
showed a fixed attribution bug); the weapon picker's old picture removed.

**Docs: the review before 2.21.6** (branch `claude/docs-review-before-2-21-6`): the festivals' full text and
prize table moved from FEATURES (now a catalogue line, **Always on**) to PLAYING-WITH-THE-MOD's new Festivals
section, and a Festivals row in RAVAGER's sequel table; the Loader's page without the removed Spells and Dialogue
tabs, with the connection light and the game's font on the cards; PATCH-NOTES with the Calendar of Tyr, festivals,
birthdays on the 375-day year and lights lifted by day only (the log's date was still `Day 47`); the rest-and-ageing
sum corrected (5000 rests are 4 or 5 years); developer sections for the calendar screen, the festivals and the
For developers switch, and the clock counted from each game's first day; credits for Codex's Loader art and calendar
picture. Report: `reports/docs-review-2026-12-17.md`.

**Changed: no "GOG" in the Loader's option labels** (branch `claude/docs-review-before-2-21-6`, Daaki's rule): the
engine choice reads **DOSBox 0.74, which comes with the game** and the first game speed **As the game ships** (were
"GOG's DOSBox 0.74, ..." and "GOG's own"), with the status line "Engine: DOSBox 0.74, from the next start."; the
setting's values (`gog`) are unchanged, so saved settings keep their choice. LOADER, PLAYING-WITH-THE-MOD, FEATURES,
README and DEVELOPMENT-INTERNALS name the speed the same way; `docs/options.png` retaken.

**Docs: no BORN line on the creation screen** (Daaki, 2026-12-17): Dark Sun Recompiled 0.2.6 no longer writes the
birthday on its wide creation board (it was drawn over the class line once a class was chosen); CHARACTERS says
the birthday shows on the wide inventory and in the Characters tab. Neither helper ever drew it.

## Pull request #813 ([merged 2026-12-15](https://github.com/daaki85/darksun-obsidian-edition/pull/813))

Obsidian Edition 2.21.5 ([release notes](release-notes/v2.21.5.md)).

**Docs: the release made level** (branch `claude/release-2-21-5`): the version is 2.21.5 in `dsloader`, the
patch notes and the front page; the release notes; the manual pages rebuilt. #797 had no entry of its own: it is
the next one.

**Changed: the weapon specialty window, both games** (branch `claude/weapon-picker-art`, pull request #797, Codex's):
PICK A WEAPON SPECIALTY has its own background of crossed bone and obsidian swords, where it borrowed the psionics
window's, shows only the specialties the character can take, and fills its grid in weapon order, six a row, after
each pick, as the spell picker does; drawing, hover text and clicks use one slot map in both helpers
(`dos/shared_routines.inc`). Both helpers changed (DSCLOG `5d0a3237`, DSCLOG2 `cfdb39cf`; Recompiled's entry lists in
its pull request 198). With `tests/test_weapon_grid.py`.

**Fixed: Codex's #897** (branch `claude/free-list-loop`): the Loader's count of the game's free item records
(`Items.spare_items`, both games) walks the list to its end and gives nothing from one that comes back to a
record it passed. A damaged list that looped counted as 21 free records, so the Ring +1 (and the other items
the Loader hands out) could take a record that stayed on the free list for the game to hand out again. The
Ring +1 tests' arena now ends its free list as the game does, not in zeroed records that loop on record 0.

**Fixed: Codex's #895** (branch `claude/gpl-text-end`): the Loader's game-script reader reads an 8-bit text
(the kind a translation for Dark Sun Recompiled uses) to its closing 03h even when it is the full 299 bytes
long; before, the 03h and the commands after it were read as the wrong commands. A text longer than 299 bytes
is now refused as a broken script instead of being cut. Neither stock game has such a text.

**Fixed: Codex's #891 and #892** (branch `claude/codex-891-892`): Dark Sun Recompiled's wide item board (both
games) looks an item's name up again when the names' table wasn't readable on an earlier poll (the row stayed
missing until the cache was cleared); and the outcome of Shattered Lands' opening show is kept when the game's
numbers table is away on the first pass after the fight, and written once it is back (Celgor's walk and lines
after a win, or the pens' defiler gone after a loss, could be lost).

**Fixed: Codex's #889** (branch `claude/figures-pack-guard`, maintainers' tool): `python -m dsloader.ravfigures
pack` stops with an error and leaves `ravager-figures.zip` as it was when the import folder isn't there, one of
its files can't be read, or nothing changed (a mistyped folder had replaced the archive with an empty one).

**Fixed: Codex's #885, #886 and #887** (branch `claude/codex-transfer-gear-files`, Wake of the Ravager): the
party transfer shows its error for a roster character whose record is cut short (it stopped without a word);
the sequel's new gear, arrows, glows and icons read Shattered Lands' `SEGOBJEX.GFF` and `GPLDATA.GFF` and the
sequel's `RESOURCE.GFF` and `ITEMS.BIN` whatever case their names have (a copy with small letters stopped the
start on Linux); and the region palettes are found in a folder named with brackets (`Dark Sun [GOG]`) and under
any case of `RGNnnn.GFF`, so the gear's colours hold across regions there.

**Fixed: Codex's #881, #882 and #883** (branch `claude/codex-three-more`): Wake of the Ravager's CD sheet for
DOSBox-X writes the install folder's own bytes on Linux and macOS (UTF-8), so a folder named `José` or `東京`
keeps its CD (it was written as Latin-1, or not at all); one of two transferred characters of one name, in
the party alone after a load, is no longer paid the other's ceramics (the name's Nth member is its Nth roster
place, paid or not); and the item watch (both games) reports an item picked up and then lost, its own arrival
no longer taken for a hand-over.

**Fixed: Codex's #875, #877, #878 and #879** (branch `claude/codex-four-issues`, both games): a GPL script
already too long for the game is left as it is before a repair's jump address could overflow (it raised an
error at the start); the manual's third heading of one name gets its own anchor (`magic-2`, not a second
`magic-1`); DOSBox-X's blank `memory file=` setting no longer reads the next line as the file, and a
relative memory folder is made a whole path so the Loader and the emulator mean one file; the sequel's start
converts only its own save names (`SAVEnn`, `SAVBnn`, `SAVCnn`, `SAVDnn`, `SAVQnn`, 01 to 10, files only),
not a copy named `SAVE01-backup.SAV` or a folder, and RAVAGER.md lists the three extra save pages.

**Fixed: the game: the music no longer stays 15 quieter after every fight** (branch `claude/preserver-quirks`,
Shattered Lands; found by the Preserver Engine): a fight's start raises the music by 15 and its end lowers it by
15, but the raise is cut at the driver's top (100, the game's default), so with the music at or near the top every
fight left it at 85 until a load or the music switched off and on. The fight's end now sets the music back to the
game menu's MUSIC volume. Seen in DOSBox: 100 before the fight, 100 after (85 before the fix, four fights in two
regions). Not needed in Wake of the Ravager: its music is the CD's, and its program has neither change of volume.

**Fixed: dwarves' and halflings' saving throws** (branch `claude/dwarf-halfling-saves`, both games; found by the
Preserver Engine, Daaki's go with Dark Sun's Tables 9 and 11): the games took a dwarf's or halfling's CON bonus off
all five saves of a fighter, gladiator or ranger only, and added it again to everyone's paralysis/poison/death save
against anything, CON's adjustment on top. Now every dwarf or halfling adds Dark Sun's bonus by CON (+1 at 4-6 up to
+5 at 19-21, a dwarf's +6 at 22 and up) against rods, staves and wands, wizard spells and poison, at the roll, and
CON's adjustment is not added then; the stored saves are the Handbook's (an old party's put right at load). The
dice log names it ("+4 dwarf CON 17"). Played in both games. With tests that failed before.

**Fixed: a freeze report no longer keeps part of a home folder's name where its log is cut** (branch
`claude/freeze-log-cut`, Codex's #873, both games): the report's text takes the end of Dark Sun Recompiled's
dsun.log (its last 4,000,000 bytes) and of DOSBox's or DOSBox-X's output (their last 20,000 characters). A cut
that fell inside a line holding a home folder's path kept the rest of it ("ExamplePlayer/game") without the part
the report's redaction looks for, so the name stayed in the text. Each now starts at its first whole line, as
the log files attached to the report already did. With tests that failed before.

**The Loader says how far Dark Sun Recompiled's first-start build has got** (branch `claude/build-progress`,
with darksun-recompiled#211, both games): while Recompiled built the game, the Loader's status line said it couldn't
find DOSBox's memory for minutes on end, which looked like a fault (Daaki, 2026-12-15). Now, while the builder's
`build/<tag>/progress.json` beside the program is fresh, the line says "Building Shattered Lands (Obsidian Edition)
for Dark Sun Recompiled (first start only): 62%, step 7 of 8 (compiling), 56 of 65 files done, 9 compiling, 4:12 so
far, about 3 min left.", then that it is built and the game is starting, or that the build stopped (its window says
why). `launch.recompiled_build_line`, tests in `tests/test_recompiled_build_line.py`.

**Fixed: the party's own figures no longer overwrite another mod's pictures** (branch
`claude/party-pictures-log-scroll`, Codex's #867, Shattered Lands): each party figure gets its own pair of
pictures in the Loader's copy of SEGOBJEX (2450 on), with room for what they wear. In a modded game file that
already used one of those numbers for its own people, the Loader replaced those pictures, so the modded person
and a party member were drawn alike. Now a figure whose numbers are taken keeps the game's own look, and the
Dresser leaves those pictures alone in play too. Stock files are unchanged. With tests that failed before.

**Fixed: the combat log, scrolled back, keeps its place once it holds 200 lines** (Codex's #870, both games):
with the log's 200 lines all kept, each new line pushed the oldest out, so the view crept forward by a line and
the Latest chip counted nothing new. The rows pushed out are now taken off the place in view, so the same line
stays at the top and the new ones are counted. With a test that failed before.

**Fixed: Celgor named where the pens' defiler is spoken of** (branch `claude/celgor-pens-mentions`, Daaki's
question, Shattered Lands): once Celgor has won the opening show and is the pens' defiler, two places still said
Kalzith. Alagorn's word on the Ashen Robe now says "the defiler of the slave pens took it from her", and the dice
log says "Celgor leaves: ..." when he is killed. The items and people pages name him beside Kalzith too. His Look
box, his talk, Dinos's and the Trustee's questions and the Journal already named him.

**Fixed: Celgor drawn with his own figure only, never another mod's picture at its number** (branch
`claude/celgor-picture-shinobi-darts`, Codex's #862, Shattered Lands): the Loader adds his two pictures (3150,
3151) to its copy of SEGOBJEX only where both numbers are free, but the check that switches him to them looked
only for a picture at 3150. In a modded game file that already used 3150, Celgor was drawn with that other
picture (and had no fighting one). Now he is switched only when both pictures in the copy are his own, and
otherwise keeps the arena Defiler's look. With a test that failed before.

**Docs: the Shinobi's weapons include darts** (Codex's #863): KITS.md and the manual's kits page listed the
Shinobi's weapons without darts, which the kit has always allowed in both games (DSCLOG and DSCLOG2's Shinobi
mask, `kits.py`), as the player's guide already said.

**Fixed: the dice log names a power's flat damage right** (branch `claude/acid-damage-source`, both games): a
monster's power that does a set amount of damage, with no dice (the rampager's acid: 20, 10 on a save), was put
down to an earlier spell whose unused roll matched it ("Defiler takes 20 from Fireball", "takes 5 from Fireball
(all it had: 28 rolled)"). Now the power's own damage, whole, halved or all that was left, is the power's. A loss
read just before the next attack's roll in the same pass was also given no source at all ("Defiler now 15/45 HP
(-20)"); it is now the power's as well. With tests that failed before.

**New: Celgor's own figure and face** (branch `claude/celgor-own-figure`, Daaki's ask; pictures by Codex,
pull request #854, Shattered Lands): Celgor was drawn as the arena's other defilers and talked with Kalzith's
face. Now he has a figure of his own (a bald gladiator in a grey mantle, walking and fighting) in the opening
show, on his walk to the party and in the slave pens once he has won, and a portrait of his own for his line at
the gate and his talk in the pens. The waves' Defilers and Kalzith keep theirs. Played in a new game's show
and in the pens. With tests.

**Fixed: world gear no longer overwrites an object a changed game file already uses** (branch
`claude/world-gear-clone-numbers`, Codex's #859, Shattered Lands): a person given gear of their own (a Castle
Guard's polearm) is made a new object at a number the stock game leaves free (2560). In a SEGOBJEX.GFF that
already used that number for someone else, the Loader's copy replaced that character's look and records with
the guard's, and the guard was never placed. Now a clone whose number is taken in either half is left out, with
a warning in the log, and the object already there is kept. Stock files are unchanged. With a test that failed
before.

**Fixed: Ar'Anda's sword checked again just before it becomes Shadowseeker** (branch
`claude/ravager-blade-fresh-records`, Codex's #856, Wake of the Ravager): the Loader read her Longsword +1 (and
Terrannus's hands) before waiting for the game to leave its item lists alone, then made the change from what it
had read. Moving the sword into a backpack list during that wait doesn't change the counts the wait compares, so
the Loader could put the sword's old hand slot and list link back, cutting off the items after it, and still give
her Detect Invisible. Both are looked at again now, with the game held still, right before anything is written.
With a test that failed before.

**Fixed: the sequel's first-pick +1 weapon no longer leaves a shield beside a two-handed weapon** (branch
`claude/ravager-first-pick-shield`, Codex's #855, Wake of the Ravager): a New character whose first weapon pick
takes both hands (a lotulis) had the +1 weapon made before the shield was moved. When the game was short of
objects and the move was refused, the character held both, and no later pass tried again. As in #853, the shield
now moves first, and if it can't, the starting weapon stays as it was until a later pass can make the change.
With a test that failed before.

**Fixed: three things the Loader did when the game ran short of objects, and one menu dropped without a word**
(branch `claude/codex-merchant-menus-shield`, Codex's #849, #851, #852): the Loader keeps a reserve of the
game's free item records and objects for the game's own use, and some steps went wrong when that reserve
stopped them halfway. Kalzith (or Celgor) in the pens was marked stocked even when the game had too few free
item records for his gear and scrolls, so he stayed empty or partly stocked for the rest of the save. Now he
gets everything once there is room, and nothing before then (#849, Shattered Lands). A New character's
two-handed starting weapon was made before the shield was moved to the backpack. When the move failed, the
character held the weapon and the shield together, the log said the shield had gone into the backpack, and
nothing tried again. Now the shield moves first, and if it can't, the starting weapon stays as it was and a
later pass tries again. That applies to Shattered Lands' starting weapons and to Wake of the Ravager's kit replacements (#852); the
sequel's first-pick +1 weapon since #857 (#855).
A kit's forbidden item is reported as moved to the backpack only when it really moved. Alagorn's copied menus
(220-222) are told in the Loader's "left out" list when his talk script (211) is missing, where before they
were dropped without a warning (#851, Shattered Lands). With tests that failed before.

**Fixed: outfits drawn after the Loader writes the game's object file anew with more room** (branch
`claude/dresser-copy-room`, Codex's #846, Shattered Lands): when the copy of SEGOBJEX the Loader dresses had no
room for an outfit, the party's map and fight pictures were built plain to fit, and kept. Written anew with room
(the same Loader running), those plain pictures were found already in place, so the outfit was never drawn. The
built pictures are forgotten with the old copy now, as the sequel's Dresser already did. With a test that failed
before, and Codex's test of the item walk's picture switch after a container loop (#845).

**Fixed: a damaged container list no longer stops the Loader's passes over the items** (branch
`claude/container-loop-icons`, Codex's #842, both games): a container whose contents led back to itself, or two
holding each other, sent the item walk round and round until Python gave up, so that pass (the pictures switched
between the game's and the Loader's, and every other walk of the region's items) stopped before the items after
it. Each object's list is now walked once in a walk. With tests that failed before.

**Fixed: the dice log's creation lines after the screen is left before they come** (branch
`claude/creation-hp-sheet`, Codex's #840; the mix-up was Shattered Lands'): the creation lines wait 300 ms for the die to stop, and
checked the hit points and abilities the screen shows then. Left in that wait (DONE, EXIT), the screen's
pointers had moved to the party's first character, or to nothing in a game loaded first, so the log gave that
character's hit points, or low memory's, with "some of its rolls came too fast to record". The sheet the rolls
were made on is kept now, taken only while the screen is up (its creature straight after its sheet, so a roll read
after the screen was left takes none), and the screen's numbers are checked only while it still shows that sheet;
the sequel's creation sheet is its own and needs no such check. With tests that failed before, Codex's queued
last roll among them.

**New: Celgor, the defiler of the arena's opening show, a fairer match for the rampager, and in Kalzith's place
in the pens if he wins** (branch `claude/celgor-wins-show`, Daaki's asks of 14 December). **Shattered Lands**, with
Kalzith's switch: in the show only, Celgor is a 7th-level fighter dual-classed to a 10th-level defiler (STR 18,
45 HP, THAC0 14), with Erdlu Claw for his bone dagger and the Ashen Robe; his base AC is a human's 10, and he comes
in with Spirit Armor (AC -3), Stoneskin (1d4+5 blows), Mirror Image (1d4+3 images) and Blur (-2 to hit him, +1 on his saves, the rampager's Fear and acid among them) cast. He won 1 show in 13 before, 16 in 20 now. The outcome goes in the game's number 138, and the
arena's script waits for it: if he wins, the Announcer declares him the winner and Celgor walks up to the party at the gate with a
word for them. In the slave pens he then takes Kalzith's place, as strong as in the arena (the same sheet, AC 1 with the robe and Bracers of Defense, no spells on him,
saves the better of a 7th-level fighter's and a 10th-level wizard's, worth 2,000 XP), with his name and story, a
question on how he beat the rampager, and Dinos and the Trustee naming him; if he died there is no pen defiler and no scroll shop. A game from
before keeps Kalzith. Also fixed: what the Loader gives anyone not in the party to wear (Kalzith's Ashen Robe, Cloak and
Bracers of Defense, Celgor's robe) went in an item list the game's AC routine never reads, so it gave no AC, and
Kalzith's Quarterstaff in one he doesn't fight from; worn things go in the worn list now and weapons in the held one,
as the game's own people keep theirs (six saves looked at, the mod's own gear on Kurzak, Legcrusher, Pehtucl and
Churrr included: all in place), and a save's Kalzith is mended (his Look box AC 10, now 9). The sequel has no such show and no such gifts. Log: `playtest/logs/2026-12-14-celgor-replaces-kalzith.md`.

**Fixed: the game, one charge for a blow and the power it carries** (branch `claude/celgor-show-spells`, Daaki's
asks of 14 December; DSCLOG and DSCLOG2). A blow that carries a power, as the rampager's acid claw, used a charge of
Stoneskin, Ironskin or Armor for the blow and another for its power: two for one attack. Now the power rides on the
blow's charge (played in both games: one charge a claw in the opening show, one a blow in the sequel's Draxan
ambush; Armor in the show spent two a claw before). With the mod's image rule, a power riding a blow that got past
the images gets past them too, where it could strike an image of its own. Minor Spell Turning was looked at and
needs nothing: it never turns a blow's power and spends no charge on one. A blow is the attack it came with only: each round forgets it (Codex's review), so the same attacker's spell a round later rolls against the images and uses its own charge. **Fixed: the dice log** (both games): a
blow Stoneskin stopped showed as damage split "X from the acid and Y from the hit"; it now says "the blow stopped,
one charge used", and the acid is the damage that got through. In GAME-BUGS.md.

**Fixed: the Loader, two of Codex's findings** (branch `claude/speaker-names-null-tables`, Codex's #837, #839 and
test draft #838). **Settings between two Loaders**: naming a portrait, a portrait name the dice log learned, and
the Options tab's save read and wrote settings.json under this process's lock only, so a second Loader (the window
and `play`) saving between the read and the write lost its change, or theirs undid it; they take the file's lock
too, as every other change does. **All fields** (both games): while the game's creature or sheet table pointer
read null (between screens), the party was read from the low memory under it, with false names and stats; a null
table now gives no address. With tests that failed before (Codex's own for #837).

**Fixed: the Loader, two of Codex's findings** (branch `claude/ravager-arg-and-layout`, Codex's #832, #835 and
test draft #833). **`--ravager ""`**: `launch` and `play` given an empty Ravager folder (a script's empty
`"$folder"`, or `--ravager=`) started Shattered Lands; they now stop with a message and start nothing. **Reload
layout while Wake of the Ravager runs**: a field with no offset (null, as the layout notes allow, or left out)
stopped the reload, or showed the sequel's HP under its label, and a `base` that named no record stopped it too,
each time leaving Shattered Lands' record spacing in use. Such a field is left out of the sequel's layout, a base
takes its field's record as in Shattered Lands, and the sequel's layout is made before it replaces the working
one, so a file that can't be made the sequel's leaves the window as it was. The shipped layout makes the same
sequel layout as before. With tests that failed before (Codex's own for #832).

**Fixed: the Loader on Linux finds the game's memory whatever files the game has open** (branch
`claude/linux-maps-filenames`, Codex's #829 and test draft #830): the list of a process's memory read
`/proc/<pid>/maps` as text, so one mapped file whose name is not in the locale's letters stopped the whole list,
and with it the direct attach to either game. The list is read as bytes now; it needs only the addresses and
permissions. With Codex's test, which failed before.

**Fixed: the Loader's Memory tools, three of Codex's findings** (branch `claude/codex-memory-tools-fixes`, Codex's
#822, #825 and #827). **Slot 1 assigned again**: the slots placed by the stride from slot 1 kept the sheets linked for
the last party, so a member showed another's Max HP and a saved layout kept it; their linked records are now found
again (a slot assigned by hand keeps its own), and the same after a new stride. **Record bytes**: a byte clicked
right after switching slot or record was decoded against the new base in the old row, and the decode stayed over
another byte after the refresh; a click now decodes the row shown, a switch clears the pick, and the value under a
pick follows the bytes. **DOSBox-X closed**: after the first read found it closed, reads and writes within the next 100 ms
used the file left behind; the check is now only skipped after DOSBox-X was seen running. With tests that failed
before (Codex's own for #822, from #826).

**New: DSCLOG, DSCLOG2: the weapon window can open from Dark Sun Recompiled's wide creation board**
(branch `claude/board-weapons`, Daaki's ask): the header's +174 is now `BOARD_OFF`, the offset of `BOARD_WEAPONS`, a
far routine Recompiled calls with a new member before DONE: it asks the member's weapon specs on the game's weapon
window as DONE would (DSCLOG's `LV_CHECK` on a sheet with no specs, DSCLOG2's `WP_ASK` with no defaults on EXIT), keeps
the kinds picked in `BOARD_SPECS` (`BOARD_WHO` the member + 1) and puts the sheet's specs back. At DONE, `BOARD_PUT`
puts them in before the helper asks, so the window opens then only for picks left. Without Recompiled's board nothing
changes. The internals page's memory figures are this build's.

**Dev: the game-files job no longer stops at the runner's Microsoft package source** (branch
`claude/ci-drop-microsoft-apt`): `packages.microsoft.com` answered 403 to `apt-get update` and failed the tests
workflow's `game-files` job before any test (run 49220006983, on the 2.21.5 release pull request). The job removes
the runner image's own Microsoft source first, as Dark Sun Recompiled's build workflow does since its #204; no job
installs anything from it.

**Fixed: the Loader, three of Codex's findings** (branch `claude/codex-play-log-layout`, Codex's #818, #820 and
draft #811, its retest of #808). **The Ravager folder**: a folder chosen on the Options tab that was missing when
the Loader started (a drive not plugged in) stayed missing for the run, so once it was back, choosing it again
still played another GOG copy, or nothing; the chosen folder is now looked at each time before the search's kept
answer. **The dice log and the talk log** (both games): with Readable layout unticked, the window dropped its oldest
line one line before Save did, so Find could not reach a line the saved file still had; the row after the last
newline is no longer counted as a line. **Memory tab**: Reload layout took a layout whose `count` was 0, below 0
or not a whole number, and left Assign with no slot; such a layout is refused with the error box and the working
one is kept. With tests that failed before (Codex's own for #811).

**New: DSCLOG, DSCLOG2: the psionic powers' pop-up can open from Dark Sun Recompiled's wide creation board**
(branch `claude/board-psionics`, Daaki's ask): the helpers' header gets `BOARD_PSI` (+172) and `BOARD_DISC` (+173).
While Recompiled sets `BOARD_PSI` and opens the game's own PICK A PSIONIC POWER for a new member before DONE, the pop-up
opens for one pick, leaves out powers known, and its discipline button turns through all three for a psionicist or
keeps the discipline picked on the panel (`PSI_ON`, in `shared_routines.inc`). With neither set, nothing changes.
The internals page's memory figures are this build's.

**Fixed: DOSBox-X's louder start for Shattered Lands' sound effects moved the music volume too** (branch
`claude/dosbox-x-music-volume`, a lead of the audit of 13 December, Daaki's decision of 14 December). **The
Loader, Shattered Lands**: the level it starts the game at in DOSBox-X was (159, 79), written when the first
number was taken for a slider of the effects. It is the game's music volume, which the music driver plays as 100,
so nothing was louder; but the game then made 159 the top of the preferences window's music bar. Played in
DOSBox-X: after a load the bar stood under two thirds at full volume and its up arrow pushed the number to 106;
with the music switched on in the menu the bar was full and the down arrow did nothing nine times before it
lowered the music; a save kept the 159 in the roster, for GOG's DOSBox afterwards too. The level is (100, 79) now,
the effects' notch alone, and a start puts a roster right that holds what the 159 left: a music volume or a bar's
top above 100 is written as 100, which is what it played as, and a music volume the player set under 100 stays.
The notch follows the effects' volume alone: the two bytes were matched as a pair, so a roster whose music the
player had set got no notch in DOSBox-X and kept the notch in GOG's DOSBox. Played again in DOSBox-X and in GOG's
DOSBox over the roster the old Loader left: the bar full, and the first press of the down arrow lowers the music.
**Wake of the Ravager** has no music volume bar (the bar beside its music note is MESSAGE DELAY; played) and is
unchanged. No helper changed. With tests that failed before. The playtest kit has `volbytes.py` (the volume bytes
of a running game or a roster) and `PT_ROSTER` for `loadsave.sh` and `start_dosboxx.sh`. Log:
`playtest/logs/2026-12-14-music-volume-notch.md`.

**Fixed: round two's open leads, the Loader** (branch `claude/round-two-loader-leads`, the second audit round's
list of 13 December): after the game was started again in the same DOSBox, the combat log's panel did not show
again in a fight, and an L pressed before the restart hid it (both games); the sequel's dust did not come back
either. With the New spells box unticked, Wake of the Ravager's own Sunstroke kept the program's two patches for it
but lost the record they rely on: the record, its text and the patches now go in together, box ticked or not (a bug
of the game's put right, GAME-BUGS.md). A switch typed into settings.json as null now reads as its default and a 0
as off, for every switch (a 0 left eight of them on). An item's power is read as the sequel's word for a figure's
glint and the champions' plain weapons (latent). A stale comment in `dsclog2.asm` (the helper builds the same).
With tests that failed before.

**Fixed: round two's open leads, the dice log** (branch `claude/round-two-dice-leads`, the second audit round's
list of 13 December): an item's save against acid was told twice in both games, the helper's line and the d20 again
as nameless dice; the d20 is left to the helper's line now. Wake of the Ravager's second saving-throw routine
(8DF0Eh) has a saving throw line (who, the save, the number on the sheet, a natural 1 or 20), and five rolls of its
spell switch have their own: Power Word Stun's rounds, Heal's and Harm's 1d4, Reincarnation's race and sex. With
tests that failed before.

**Fixed: the New spells box ticked in play listed spells Wake of the Ravager had no record for** (branch
`claude/new-spells-next-start`, a lead of the audit of 13 December, Daaki's decision of 14 December). **The Loader,
Wake of the Ravager**: in a game started with New spells unticked, ticking the box in play switched the helper's rule
on at once, over a copy of the game's files with no record, icon or text for the new spells (they are made as the
game starts, with the box ticked). Played: a wizard who knows them got five slots with no icon before her own
1st-level spells, and an air cleric of level 12 one for Whirlwind; a slot's name was a stray character read from the
interrupt table and its description UNKNOWN, and aiming one answered OUT OF RANGE, NO TARGET or YOU WERE HIT. Nothing
was cast and nothing crashed in the playtest's DOSBox, though the numbers read depend on where the program is loaded.
The sequel's dice log now asks the file the game runs on before it switches the rule on (the new spells' records in
the index of its RESOURC2.GFF) and holds it back while they are missing, so a box ticked in play takes effect from
the next start, as the Options tab's note and the Loader page already say; unticked in play, the new spells still go
at once. The Spells tab leaves them out while the rule waits. No game file is refused and no helper changed.
**Shattered Lands** has no such hole and is unchanged: its records are DSCLOG's own, made in the game's memory when
the rule comes on, and its copy holds the icons and descriptions whatever the box says (played: ticked in play, a
wizard's five new 1st-level spells and a druid's five new 6th-level ones listed at once with icons, names and
descriptions, and Friends cast). With tests that failed before for the sequel, and three that pin why Shattered Lands
needs none. The playtest kit's `ravstart.sh` makes the sequel's copies with the Loader's saved switches when asked
(`RAV_SETTINGS=1`). Log: `playtest/logs/2026-12-14-new-spells-mid-game.md`.

**Fixed: Codex's review finding on the Options tab's Wake of the Ravager folder** (branch
`claude/ravager-folder-check`, issue #808): **Choose its folder...** checks the folder chosen (and the folders in it)
alone, so a folder without the sequel is refused and the one remembered kept, where it was taken because another
installation found in GOG's usual places passed the check (Play then started that one). A folder with the sequel's
pictures but no DSUN.EXE of GOG's release is said as such, not as one Play Wake of the Ravager starts. With a test
that failed before.

**Fixed: Codex's review findings on the Options tab's Game window and Restore defaults** (branch
`claude/options-reset-and-scale`, issues #805 and #806): a Game window line picked while settings.json was held for a
moment is saved as the line picked (it could be saved as Full screen when the held read made the list Dark Sun
Recompiled's); Restore defaults saves the game's speed in the same write as the switches and says "set back to their
defaults" only once that write went in, else it says it couldn't and to press Restore defaults again. With tests that
failed before.

**Dev and Docs: Dark Sun Recompiled as loud as DOSBox** (branch `claude/recompiled-sound-levels`, Daaki's ask of 13
December; goes with Recompiled's pull request 195): the recompiled program now plays the Sound Blaster's volumes by
the rule of GOG's DOSBox 0.74, so both games' sounds, speech and music are as loud there as in GOG's DOSBox
(measured sound for sound: `playtest/logs/2026-12-13-recompiled-sound-levels.md`). The mod's part is words and the
playtest kit; the Loader does what it did (the program already took the levels GOG's DOSBox takes: the sequel's
full, Shattered Lands' own). `sfxvolume`'s and the launch's notes and the bugs page's "Quiet speech" row say what
the program does now. The kit records the program's sound (`PT_AUDIO` in `start_recomp.sh` and
`ravload_recomp.sh`), measures a list of sounds in a recording (`soundlevels.py`), loads the sequel at the Loader's
full volume (`RAV_FULL_VOLUME`), with the CD's music in DOSBox (`RAV_CD_MUSIC`) or without it on the program
(`RAV_NO_MUSIC`), stops the program at the sequel's title menu (`RAV_MENU`), makes the Loader's copies of the sequel
for the program when a checkout has none, and has a DOS test tone for every step of the card's volume
(`playtest/sound/`).

**Fixed: Codex's review finding on the Options tab's music device** (branch `claude/music-device-save-error`, issue
#801): a music device that couldn't be saved (settings.json held by a backup or a scan) keeps the line that tells you it wasn't saved and how
to retry, as the picture does, where "Music device: from the next start." went over it with the old device still on disk.
With a test that failed before.

**Fixed: Codex's review finding on a freeze report's attached settings** (branch `claude/freeze-report-quoted-home`,
from its review of #792): a freeze report takes the player's own home folder out of its text and its attached files
by the folder's name, but looked for each letter as plain text has it, and `settings.json` writes a double quote as
`\"` and a control character as `\t` or `\u0007`. A home folder with such a letter in its name (Linux and macOS
allow them) stayed whole in the attached settings when it is not under `/home` or `/Users`; under them it kept what
follows the quote, and the attachment no longer read as JSON. Each letter is now looked for as the JSON encoder
writes it too. With a test that failed before.

**The opening show's Defiler carries a torch** (branch `claude/opening-defiler-torch`, Daaki's ask). **New: the
Loader, Shattered Lands**: Celgor, the Defiler the Rampager kills in the arena's opening show, now carries a torch
(an hour of fuel), found on his body (beside his Bone Dagger with Kalzith's switch off; since #834 he can win the show, and then there is
no body to loot). Only in that show: the champions' Defiler and Kalzith,
of the same object, carry none. With Day and night on, as every person's light. Wake of the Ravager's opening has no
such fight; its Draxans' torches in the Tyr ambush already drop.

**Fixed: Codex's review findings on the CLI's saved search and the Linux item pause** (branch
`claude/codex-search-gate-fixes`, issues #793, #795): each saved search writes a file of its own beside `search.json`,
so two saves at once both finish, where they shared `search.json.part` and one failed at the swap (#793, after #791);
on Linux the Loader reads a thread's state from `/proc` as bytes, so a thread name that Linux cut in the middle of a
letter no longer raises after the game is stopped for an item write, and any failed look lets the game go again,
where the game could be left stopped (#795). Each with a test that failed before, and Codex's retry-after-a-failed-read
test from #794.

**The audit's open leads, second round** (branch `claude/open-leads-round-two`; the report, with what is left for
Daaki, is `reports/audit-2026-12-13-round-two.md`). Every fix has a test that failed first; no helper changed.
**Fixed: the Loader, Wake of the Ravager**: after the game was started again inside the same DOSBox, the red ring
under the enemy chosen with Tab and Alt's gold rings never showed again (the dice log kept what it had written to
the old DSCLOG2). The dice log now names the summoning spells' picks (Monster Summoning IV and V, Conjure Elemental,
Conjure Greater Elemental), shows Mirror Images' roll against a spell and a double spear's "-1 second head", names
the dice of Aid, Vampiric Touch and Life Drain, and no longer writes the creation screen's ability dice a second
time as "Dice: 4d4". With a game file that is not the GOG release's (another mod, a translation), three parts go in
whole or stay out whole: the small talk faces, the pick pointer, a Spellarcher's arrows buttons.
**Fixed: the Loader, both games**: the dice log kept a half-seen roll when rolls were lost or the game was
started again (a break check or a hit die was then shown with a first roll that was not its own), kept the round of
the fight left behind in view after a save was loaded, kept a double spear's "-1 second head" for the next hit when
the turned swing missed, and put hit points changed after a load down to a spell of the game left behind. Shattered
Lands' Conjure Elemental's pick is named. The readable layout coloured every "Dispel Magic ... dispelled" as bad
news: by whose spell went now. A freeze report's text said Dark Sun Recompiled's `dsun.log` was "(not found)" while
its zip carried it; the player's own home folder is taken out of a report by its name as the machine has it (a
path in apostrophes that ends at a name like `D' Angelo` kept part of it; a home not under `Users` or `/home` was
not touched). The cooked vulture's switch was read two ways (a hand-edited `null` gave Dinos's question and no full
rest). A start of Shattered Lands that failed still changed the roster's sound effect volume. A patch table entry
longer or shorter than what it replaces is refused by its own name.
**Changed**: Shattered Lands on Dark Sun Recompiled no longer gets DOSBox-X's louder starting sound effect volume.
Measured: Recompiled does not apply the Sound Blaster's mixer, so the notch changed no sound there; it changed the
program's copy, which a Recompiled mod build is made from, with whether a DOSBox-X was found.
**Docs**: the Loader page and the Options tab's note say the New spells box counts from the sequel's next start;
the dice log page's Summoning row; the features page.
**Daaki's answers to the first round's questions** (13 December): `RAVAGER.md`'s last section said "Nothing is
missing now" under a table with "partly" rows: it now says that no part of the mod waits to be brought to the
sequel, and what those rows are. The Options tab's *The chance to hit under the pointer* says on its label that it
also shows the attacks of opportunity a walk draws, over the member whose turn it is (one switch for both, by
choice; unticking it hid the count without a word); the guide, the features page and the Loader page say the same.
Guard keeps striking an enemy that begins its move already beside the guarding member, before its first step, as
in the game: the guide and the developer page now describe it. The fourth answer, Dark Sun Recompiled's sound levels
made DOSBox's, is a change to Recompiled and comes in pull requests of its own.
**Dev**: the lights' readers take a game's map thing layout from one place; the sequel's dead off paths for two
switches gone from the tab are removed; new tests for six of the tab's switches on the sequel's path, Steady pace
off, the dice tab's Readable layout and the tab's open sections.

**A bug hunt, a cleanup and a feature review** (branch `claude/bug-fixes-and-cleanup`; the report, with the feature
review and what is left open, is `reports/audit-2026-12-13.md`).
**Fixed: the Loader, Wake of the Ravager's dice log**: an ability check's line read the difficulty's modifier at
Shattered Lands' table address, where the sequel has code, so "needs N or less" and the result were wrong (the
sequel's own table now); Dispel Magic's, Abjure's and the game's own Turn Undead's lines never showed (the sequel's
code after each roll differs from Shattered Lands' by one jump's length).
**Fixed: the Loader**: Shattered Lands' third summoning pick's line never showed. With "Show unlabelled rolls"
on, a pick the game sizes by a local of its routine read "rand() = raw" (one site in Shattered Lands, two in the
sequel; "0-5 = 3" now). A freeze report's `settings.json`
kept part of a player's name that has a letter outside ASCII ("Jörg Müller" left as `<you>örg Müller`) or an
apostrophe (`O'Brien` left as `<you>'Brien`, `D' Angelo` as `<you>' Angelo`; in a log's path written in
apostrophes too, `'C:/Users/D' Angelo/Games/save'`), a log written to while it was read
lost its first line, a log cut to its end lost a whole line when the cut fell just after a line's end, and a save
that could not be read was left out without a word (the report's list names it). The second name, the path in
apostrophes and the cut are from Codex's reviews of the pull request. The crash, freeze and item reports' list of switches left out Day
and night. A read of DOSBox-X's memory file below address 0 gave bytes from the file's end (Windows). The sequel's
small talk faces were patched in though the `RESOURCE.GFF` copy could not take their window (a file not the GOG
release's).
**Dev**: sixteen tests pin the helpers' night sight, UNSEEN and Guard handlers in both games, with DSCLOG2's twin of
`test_vectors_distinct` (no helper change). The speaker lookup is one for both games (`speakers.py` holds
`RAV_PORTRAITS`), the Journal reads `quests.GAME`, and a map thing's offsets are one named layout a game.
`test_codex_issues_736_742.py` is `test_memory_tab_slots.py`, and five overlapping test files are three.
`test_a_reconnected_game_seen_gone` no longer fails on a busy machine (it read nothing from its stand-in game).
**Docs**: LOADER.md's table of settings kept outside the Options tab lists the squares' shown-or-hidden state.

**Fixed: Codex's review findings on the command line's saved search and `play`** (branch `claude/codex-cli-fixes`,
issues #787-#789): a saved search is written whole beside its file and then put in its place, so a write that fails
part way (a full disk) keeps the last search to try again, where it left half a file that `next` couldn't read (#787);
the candidates shown walk only the rows printed, where `--limit 0` copied every match first (#788); `play` with a game
folder that isn't there ends with status 1, as `launch` does, where it was told and then ended with 0 (#789). Each with
a test that failed before, and Codex's signed and unsigned word comparisons test from #786.

**Dev: the lines that were missing.** #785, #802 and #804 (Codex's tests): `find-text` given text that begins
`hex:` searches for the letters as typed; a word search's `--near`/`--range` window keeps only whole words at both
its edges; a Picture that couldn't be saved in a Single window keeps the retry message, and the retry saves it.
#850 and #894 (Codex's tests): both helpers, run in Unicorn, let a blow and the power it carries share one charge
and one pass of the images only within the blow's round; and KITS.md's and the manual's Shinobi weapons are held
against the kit's allowed kinds in `kits.py` (they failed on the pages before #865's darts).

**Docs: the review of 15 December** (branch `claude/docs-review-2026-12-15`, pull request #866; the report is
`reports/docs-review-2026-12-15.md`): Codex credited for its art, its code (#576, #578, #580) and its reviews, and
the Preserver Engine for the shop's stack price and its notes on the game's quirks, in both READMEs and the pages
that show their work; the rules books the pages cite and the combat log's 5x7 font in the Credits. Celgor (16 of
20 shows), one charge a blow, the wide creation board's three buttons and Codex's Loader fixes brought into the
pages; the manual and the patch notes made again.

**Docs: 2.21.4's notes on `hex:`** (branch `claude/codex-issue-782`, issue #782): the bullet on `hex:` with no bytes
is marked Memory tab only, since `find-text` has no `hex:` and searches for the letters as typed. With Codex's
test of a saved CLI word search against a shorter memory snapshot, from #783.

## Pull request #764 ([merged 2026-12-13](https://github.com/daaki85/darksun-obsidian-edition/pull/764))

Obsidian Edition 2.21.4 ([release notes](release-notes/v2.21.4.md)).

**Docs: the release made level** (branch `claude/release-2-21-4`): the version is 2.21.4 in `dsloader`, the
patch notes and the front page; the release notes; the manual pages rebuilt.

**Fixed: Codex's review findings on the ceramics carried into Wake of the Ravager and the CLI's value search**
(branch `claude/codex-issues-775-780`, issues #775, #778, #780): a party taken across into a Wake of the Ravager folder
whose roster is `charsave.gff` gets its own ceramics, where it kept the new game's 5,000 (the payment pass read
the roster by its capital name, after #774 let the transfer find it) (#775); `search --near N --range R` takes the
bytes on both sides of N, where it left out the right-hand one (`--range 0` found nothing) (#778); `next` with a value
the search's type can't hold (`256` for `u8`) is refused and the candidates kept, where it emptied the search (#780).
Each with a test that failed before, and Codex's roster-spelling test from #779.

**Dev: stale code comments** (branch `claude/stale-code-comments`, from the docs review of 2026-12-13): `game.py`,
`dicelog.py`, `quests.py` and `ravlog.py` no longer say the flags and numbers are read at DS:1352h/1356h (15F2h/15F6h)
or that their pointer is null "in the arena"; `ravscripts.py` names the Loader's numbers 160-164 and 198-199.
Comments only.

**Docs: the weekly documentation review of 2026-12-13** (branch `claude/docs-review-2026-12-13`, over #691-#774;
the report is `reports/docs-review-2026-12-13.md`): the Loader's flags and numbers read through the game's own
pointers in DEVELOPMENT-SCREENS (no longer DS:1352h/1356h, nor null "in the arena"), the memory search's and the
command line's rules in DEVELOPMENT-INTERNALS, the sequel's numbers 160-164, `speakers.py` in the module map, the
ceramic pieces in FEATURES, DICE-LOG and RAVAGER (first day only), `--game-dir` in DEVELOPMENT, the sequel's saves'
folder in LOADER; RESEARCH-CODE's bullets put back in order, the logs' picture table mended, `reports/thief-hoods/`
indexed; the pictures #733 and #752 made stale put on DEVELOPMENT's retake list.

**Dev: the lines that were missing.** #753 (`claude/attack-object-dicelog`): attacking an object in a fight played on
DOSBox and Recompiled (the click ends the turn, nothing crashes; the sequel has no melee attack on an object;
[log](playtest/logs/2026-12-12-attack-an-object.md)). #773 (Codex): `codex-notes/2026-12-13-audit-workflow.md`, the
audit workflow handed to Claude.

**Fixed: edge cases found the way Codex reviews, the Loader's memory search and the party transfer** (branch
`claude/loader-edge-cases`, issues #771, #772): a Memory tab or `find-text` search with a letter the game's code page
lacks (`€`, `Ł`) tells you it can't search for it and keeps the last result, where it searched for `?` and listed every question mark in the
game's memory; `find-text`, `search` and `next` refuse a negative `--limit`, `--context` or `--range` (#771). The party
transfer into Wake of the Ravager finds both games' files whatever the case of their names, as the rest of the Loader
does, where a folder with `gpldata.gff` or `charsave.gff` stopped it (#772). Each with a test that failed before.

**Fixed: Codex's review finding on overlapping matches in the memory search** (branch `claude/codex-issue-768`, issue
#768): the Memory tab's search and `find-text` list every address the bytes or the name start at, where a match that
began inside the last one was left out (`hex:41 42 41` in `ABABA` found 0, not 2). With tests that failed before, and
Codex's test of the relocated flag and Journal tables from #766.

**Docs: the manual's map outfit pictures redrawn** (branch `claude/outfit-pictures-refresh`): `python -m
dsloader.docoutfits` run again since #752, so OUTFITS.md's map figures (six races, the human walk and the sequel's
human) show the new Thief hoods and the women Fighters' shoulder caps. The paintings were already current.

**Fixed: Codex's review finding on the Memory tab's search** (branch `claude/codex-issue-765`, issue #765): `hex:`
with no byte values says to give some and keeps the last result, where it listed every address of the game's
memory and one past its end; `GuestMemory.find` finds nothing for an empty pattern. With a test that failed before.

**Dev: the creation screen's paintings by script, both games** (branch `claude/fable-hair-repaint`, #760):
`playtest/paintshots.py` shoots the creation screen's big painting for a list of figures and class builds in either
game, reads the sheet's race and classes back after each, and its `diff` counts the painting's differing pixels
between two pictures. Made for a hair-only repaint of five figures' paintings, tried in both games and not taken: the
hair stays as it is and no art changed ([log](playtest/logs/2026-12-13-hair-repaint-options.md)). Noted on the way: the
sequel makes a painting's colours the nearest steady ones by plain RGB distance and a map figure's in Lab, so one
Shattered Lands colour can differ between the two (DEVELOPMENT-GRAPHICS, the playtest guide).

**Fixed: Codex's review findings on the Loader with Wake of the Ravager attached, and its memory search** (branch
`claude/codex-issues-756-759`, issues #756, #757, #759): a Shattered Lands party is taken across with the sequel attached
(its items read by Shattered Lands' own offsets: the roster written is byte for byte the one made without it, all 27
archived SL saves) (#756); Shattered Lands' named saves are kept with the sequel attached (its saves checked by its own
sizes) (#757); the Memory tab's `hex:` search finds those bytes only, and a name search (and `find-text`) finds any case of
CP437's letters, É and é too (#759). Each with a test that failed before, and Codex's save-command test from #754.

**Fixed: the Journal, the quests and the Loader's flags in a new game, both games** (branch
`claude/journal-new-game`): the Loader read the game's flags and numbers through the save table's copies of their
pointers, which stay 0 until a game is first saved or loaded, so in a new game the Journal's place wasn't kept, the
quest list and the arena count weren't read, and a Loader flag set then was lost. It now reads the game's own
pointers (`game.flags_pointer`, `numbers_pointer`), as does DSCLOG's script-roll probe for the searches' counts.
Played in both games' new games ([log](playtest/logs/2026-12-12-journal-new-game.md)).

**New: the party's ceramic pieces go on into Wake of the Ravager** (branch `claude/ravager-carry-ceramics`, Daaki's
ask): the transfer shares the save's money among the members (each roster place's CERA chunk in CHARSAVE.GFF), and
the dice log adds each member's share to the party's money once a new game has started with it, in place of the
new game's own 5,000 (Daaki's word), once a roster place (the game's number 164, kept in a save), in a game's first
day only. `icons.with_chunks` adds a type the file lacks. Played: trap-user's 1,810 is 1,810 in the sequel,
nothing more on the dice log's reattach. Found on the way: the sequel's DS:15F6h (`RAV_NUMBERS_PTR`) is the save
table's copy of the numbers' pointer, 0 in a new game until a save or a load; the live one is 2E8h:347h.

**Changed: the Thief hoods, and the women Fighters' shoulder caps, both games** (branch `claude/hoods-and-caps-import`, from Codex's PRs #747 and #737): every race's Thief hood redrawn on the map (shaded folds, openings centred on the eyes, broader dwarf rims, the human woman's shoulders closed, the human man's hood as he had it), multiclass Thieves too; elves' and half-elves' ears still show. The human woman's Warrior and the elf woman's six Fighter roles lose the white band drawn across the chest: bone caps at the outer shoulders, as the men's. Only the class outfit layers change; played in both games ([log](playtest/logs/2026-12-12-hoods-and-caps.md)).

**Fixed: Codex's review finding on finding the game on Linux** (branch `claude/codex-issue-748`, issue #748): the
Loader reads process names as bytes, so one program whose name is outside the system's encoding no longer stops it
finding DOSBox and the game. With a test that failed before, and Codex's check of the save-slot confirmation in both
games from #746.

**Fixed: the code and documentation audit of 2026-12-12** (branch `claude/audit-2026-12-12`, over #669-#743; the
report is `reports/audit-2026-12-12.md`): a game that restarts in the same DOSBox keeps its last quest reading, as
a close and a reconnect already did; by day nobody stays marked as standing in last night's light; the Loader writes
the sequel's wide Effects byte only to a helper whose header reaches it; in Shattered Lands an ink that falls short
on the log panel's well is chosen apart from the inks kept, not from ones discarded. One hour of day and night
(`game.hour_of`, `stealth.night_hour`), the colour maths in `palette.py` (`combatlog.py` back under 1,000 lines),
and the night pass asked of the log (`night_pass`). `playtest/dbxdebug.py` kills only its own processes, a
lost DOSBox-X no longer hangs a command, and a late reply no longer mixes into the next; `gameclock.py` never
writes a clock below 0. Docs: the night example's numbers (PLAYER-GUIDE), the sequel's speaker names (RAVAGER),
the patch notes' RESTART and speaker names, the night rule's wording (README, PLAYING-WITH-THE-MOD, FEATURES).

**Dev: the lines that were missing.** #692 (`claude/trailer-wide-view`): the trailer's footage taken on
Recompiled's wide view (`playtest/trailer/*_wide.py`). #698 and #723 (Codex's tests): the slave pens' starlight
rule across game switches, and Kael's opening portrait in the sequel's dialogue log.

**Fixed: Codex's review findings on the Loader's quests, Journal and memory tools, both games** (branch
`claude/codex-issues-734-742`, issues #734 and #736 to #742): the last quest reading is kept when the game closes
with the Loader still open, or the Loader reconnects (#734), and is written again when the other game reads the same
(#741); Journal entries keep their own game's area names when read later without the game or with the other one's
layout (#742); Assign leaves a party slot as it was for a hit before the name's offset (#736), and the memory
search's hits go with the game they were found in (#738); the party slots empty when the game's creature table does
(#740). LOADER.md says Put a save in a slot takes either game's saves (#739). Each with a test that failed before
(#734's from Codex's #735).

**Fixed: the non-human inventory paintings, both games** (branch `claude/nonhuman-painting-repairs`, Codex's
repairs from #494): the paintings in the inventory and the creation screen's big picture no longer show the
parchment through their cloth. 677 pinholes are filled, and so are the larger holes in the half-giants' laps and
three embroidered panels. The half-giant man's stock teal is gone, the staff is in front again on 23 elf men,
four heads have their race's dark hair, the dwarf women read as women, and the mul Fighter/Psionicist wears a
jerkin with a blue collar. The thri-kreen's one painting (all 16 of its builds) has 21 see-through
pixels filled, its arms as before. Humans and Cilla are as they were.

**Fixed: Codex's review finding on closing the Loader** (branch `claude/codex-issue-730`, issue #730): the game's
last quest reading is kept before the dice log lets go of the game, so a quest changed in the last few seconds before
the Loader closes shows in Quests the next time it runs without the game. With a test that failed before, and Codex's
widget check for #726 from #731.

**Fixed: Codex's review findings on the Loader's logs** (branch `claude/codex-issues-725-728`, issues #725, #726,
#728): the find box goes to the first match left when the dice log trims away the match shown (#725); naming a
speaker leaves the Journal's Quests where the reader was, not at the top (#726); Clear in the readable dice log
lets go of the marks of attacks still waiting for their damage (#728). Each with a test that failed before
(#725's from Codex's #727).

**Fixed: Codex's review finding on the logs' find box** (branch `claude/codex-issue-722`, issue #722): when the
dice log trims its oldest lines, Next goes to the match after the one shown instead of skipping one. A Tk mark
keeps the shown match's place. With a test that failed before.

**New: the Loader names every dialogue portrait, both games** (branch `claude/portrait-speaker-names`, Daaki's
ask): every script line of both games was read with the face it shows, and each face named from what is said
under it (`dsloader/speakers.py`). The Dialogue and Journal tabs, the quests' journal and the command-line log
show `Kurzak`, `Matthias Morthen` and the rest from the first line instead of `Portrait 57`; a face the game
gives several people shows its role or the two it stands for until a talk teaches the name, and the player's
own name still wins. `tests/test_speakers.py` checks the tables against both games' scripts.

**Fixed: Codex's review findings on the Loader's Journal** (branch `claude/journal-filter-fixes`, issues #717,
#718): with a filter on, a new entry no longer throws a reader who scrolled up back to the end (#717); the
"Only entries with" box finds a talk by the speaker's name as shown now, a portrait named after the talk was kept,
and keeps the chosen reply with it (#718). Codex's tests from #719, which failed before.

**Fixed: Codex's review findings on the Loader's window** (branch `claude/codex-issues-714-715`, issues #714,
#715): the memory view labels a record near the start of RAM with the addresses and offsets its bytes were read
from (#714, as #711 for `dump`); the party view's THAC0 row keeps one cell a character when a save can't be read,
so the later characters' weapons stay under their names (#715). Each with a test that failed before.

**Fixed: Codex's third review findings, the Loader's command line** (branch `claude/codex-issues-710-712`, issues
#710-#712): `find-text` shows the whole match and the context after it (#710); `dump` from below address 0
labels the bytes with the addresses they were read from (#711); `launch` and `play` with `--game-dir` naming a
folder that isn't the game report the wrong folder, never starting the remembered Shattered Lands copy in its place (#712;
`--ravager FOLDER` already did). Each with a test that failed before.

**Fixed: Codex's second review findings** (branch `claude/codex-issues-706-708`, issues #706-#708): a thri-kreen's
dodged missile no longer moves the dice log's wait for the target's HP onto itself, so an earlier hit's damage is
still seen (#706); windowless Play goes on to build the other game when Build both closes the game before the dice
log could read it, and an engine failing that early is told with a crash report, not left silent (#707); `checks --game-dir` checks the folder given and says when it is wrong, never a remembered
one in its place (#708). Each with a test that failed before.

## Pull request #694 ([merged 2026-12-10](https://github.com/daaki85/darksun-obsidian-edition/pull/694))

Obsidian Edition 2.21.3 ([release notes](release-notes/v2.21.3.md)).

**Docs and Dev, merged into the release branch** (#695-#697): #695, 6th-level priest names checked in both games
and engines (not reproduced, `playtest/logs/2026-12-09-priest-six-names.md`); #696, the playtest guide on the
labels over figures in a wide fight (recompiled #176); #697, Shattered Lands Enhanced's 31 new kept-bug entries
checked (`reports/enhanced-kept-bugs-2026-11-29.md`).

**Docs: the release made level** (branch `claude/release-2-21-3`): the version is 2.21.3 in `dsloader`, the
patch notes and the front page; the release notes; the manual pages rebuilt.

**Docs: the race notes kept short** (branch `claude/release-2-21-3`, Daaki's ask): CHARACTERS.md's race table, which the
creation screen's race box in Recompiled's wide view reads, says "poison saving throw bonus" for dwarves and halflings
(the +1 per 3.5 CON is in HOW-THE-GAME-WORKS) and "infravision" alone for dwarves, elves and half-elves.

**Fixed: Codex's review findings, both games** (branch `claude/codex-review-fixes`, issues #699-#704): a band
of people none of whom was left at the last look is a new band, so the next encounter's newcomer in an old
creature slot carries its light (#699); a thri-kreen's dodged missile takes only its own damage roll off the dice
log's tally, not the earlier hits' (#700); a damaged or empty `inventory-garments.zip` gives the Characters card
the game's own figure (#701); the sequel's spells past 255 (Id Insinuation, 261) get their immunity line, Free
Action and the rest (#702); the freeze report clean-up removes only the Loader's own `freeze-<date>-<time>.zip`,
not a player's `freeze-before-upgrade.zip` (#703); Build both is offered only when the other game is found, even
with the flag handed down from the Loader's own environment (#704). Each with a test that failed before.

**Fixed: worn things carried into Wake of the Ravager** (branch `claude/nameless-items-check`): the Drake Armor,
Shimmer Armor, Drake Shield, Storm Ring, Iron Necklace and Serpent Boots crossed as keepsakes, worn nowhere, their
item box only a value. SSI's pairs for them name objects the sequel lacks, so the Loader's objects took no type of
theirs; they now take the sequel's own leather armour, leather shield, ring, necklace and boots types
(`ravitems.SL_WORN_TYPES`), and an earlier transfer's are made again. Played in both engines: the box reads
Leather, AC bonus 2, and Jenna wears the Drake Armor, AC 3 to 2
([log](playtest/logs/2026-12-09-ravager-carried-names-and-armour.md)). The names that went blank on Recompiled were a
test run without the dice log, which writes them; no change there.

**Docs: tonight's changes checked** (branch `claude/docs-tonights-merges`): the dice log page gives GUARD's line
(`Seneca, on Guard, strikes Templar as it steps into reach`), and RAVAGER.md's Day and night row names the sequel's
bands that carry lights. Everything else from #683 to #689 was already in the guides, the catalogue and the manual.

**Dev: a script for DOSBox-X's own debugger** (branch `claude/moolite-claims-check`): `playtest/dbxdebug.py` runs
the stock game in a heavy-debug DOSBox-X and drives its debugger over its control port (breakpoints, memory
dumps), to find which code reads or writes a value. Three rules claims from moolite/darksun checked against the
game ([log](playtest/logs/2026-12-09-moolite-claims.md)): no rule changes.

**Changed: more torches and lanterns, both games** (branch `claude/more-torches-lanterns`, Daaki's ask after the
night rules): one in three of a band of people carries a light (`npclights.SL_BANDS`, `RAV_BANDS`: Renegades,
Slave Hunters, Wild Muls, Silt Runners, Drajian and Teaquetzl guards and more in Shattered Lands; Draxans,
Mercenaries, Tyrian Soldiers, guards and the Pyramid's defilers in the sequel), random encounters included; a
foe's is a real torch or lantern left at death, a friend's only drawn. Sold too by Teaquetzl's Bowyer and Armor
Merchant, and the sequel's three Salespersons and the mines' shop (a saved game's are topped up); a torch in the
slave pens' chest and on the Crypt's Urik dead, a lantern in the deepest mine's crate.

**Fixed: Guard strikes again** (branch `claude/guard-strikes-again`, Daaki's report): since attacks of
opportunity (#437) GUARD did nothing, in both games: the rule had taken the game's may-react byte, which Guard
sets, and struck only for a walk out of reach. A turn ended on Guard now sets the byte's top bit, and the member
strikes the first enemy that steps beside it with its whole set, as in the game; foes that end a turn without
attacking guard again too. DSCLOG +32 bytes (79,392 with the night rules), DSCLOG2's tail +48 (97,888). Played in both games
([log](playtest/logs/2026-12-09-guard-strikes.md)).

**Changed: Combat & Tactics' moonlight and starlight at night, both games** (branch `claude/night-visibility`,
Daaki's pick): at night under the open sky every attack, melee or shot, by a race without infravision at a
target in no light is 1 worse to hit (moonlight), and 3 worse from midnight to 03:00 (starlight); it was a shot's
−2. The Loader sets `DN_STARLIGHT` (80h) in KIT_OUTDOORS; DSCLOG's and DSCLOG2's `NIGHT_HIT` read it, with no
growth in either helper. Only the to-hit, as Daaki chose: saves, AC and STR damage stay. The dice log names
`-1 moonlight` or `-3 starlight`; the race notes, guides and patch notes give these penalties.
By starlight such an attacker can't shoot or throw at a creature in no light at all (Daaki's "starlight only,
any distance"): DSCLOG's new site `LINE_SITE` (`UNSEEN`) and DSCLOG2's `INT VEC_UNSEEN` (F6h) make the game's
line test answer "a wall" for the attack pointer's click and the computer's choice of a target, so the click
does nothing and the computer picks another target or walks up; a creature beside the attacker can still be
struck. DSCLOG 112 B bigger (79,360), DSCLOG2 176 B (97,840).

**Changed: no READ LANG. on the Effects screen in Recompiled's wide view** (branch `claude/wide-effects-read-lang`,
both games): the wide inventory's Skills already give a thief's read languages as READ, so the Loader sets the
helpers' new `EF_WIDE` byte (DSCLOG's +307, DSCLOG2's +2079, both unused till now) for a wide game and
`EF_LINES_OF` leaves the line out. The game's own 4:3 picture, Recompiled's with the wide view off and DOSBox keep
it.

**Changed: the race notes say infravision** (branch `claude/infravision-race-notes`, Daaki's ask): the creation
screen's race box (Recompiled's wide view, both games) and the guides call it what it is, infravision, where they
said "sees in the dark" for dwarves, elves and half-elves.

**New: RESTART in Wake of the Ravager's game menu** (branch `claude/ravager-restart-button`, Daaki's ask): the
sequel's LOAD/SAVE GAME window had left out Shattered Lands' third button. It is back under SAVE (in a fight, LOAD
and RESTART under the title LOAD/RESTART GAME), and as in Shattered Lands it goes back to the title menu, through the start-over flag the game keeps
for a party's death (`ravager.RESTART_PATCHES`). Played in both games (logs/2026-12-09-ravager-restart.md).

**Docs: Recompiled's wide-view picture retaken** (branch `claude/wide-pictures-retake`): the README's
`recompiled-wide-view.png` shows #676's log colours now. It is a 1920x1080 grab, so each game pixel is a whole
number of screen pixels, saved as a palette PNG; the old one was resampled. The play log
([log](playtest/logs/2026-12-08-wide-pictures-retake.md)) also covers Recompiled's two README pictures, retaken in
its own pull request for #677's lights.

## Pull request #681 ([merged 2026-12-08](https://github.com/daaki85/darksun-obsidian-edition/pull/681))

Obsidian Edition 2.21.2 ([release notes](release-notes/v2.21.2.md)).

**Docs: the release made level** (branch `claude/release-2-21-2`): the version is 2.21.2 in `dsloader`, the
patch notes and the front page; the release notes; the manual pages rebuilt.

**Docs review of 2026-12-08, the evening** (#679, branch `claude/docs-review-2026-12-08-evening`,
[report](reports/docs-review-2026-12-08-evening.md); no change in play): after the lights, the night's to-hit rule on
PLAYER-GUIDE, #676's readable log colours written up, four wrong facts fixed, repeats cut to links.

**Changed: no -2 to shoot in the dark at a target standing in a light, both games** (branch
`claude/lit-target-shots`, Daaki's pick): at night a shot by a race without infravision is 2 worse only at a target
in no light; a party light's, a map light's or its own pool counts (`worldlights.lit_things`), and the dice log
names the -2 only when it applies. DSCLOG and DSCLOG2 +32 bytes each. Played in the pens' ambush at 23:00
([log](playtest/logs/2026-12-08-lit-target-shots.md)).

**Changed: brighter, wider lights at night, both games** (branch `claude/brighter-wider-lights`, Daaki's ask):
every carried light reaches about half as far again (torch 30 pixels, lantern 44, Eternal Light Coin 60), candles 18
and banked coals 24 (were 10 and 14) and as bright at the heart as a torch, and every pool's bands brighter. The
sizes are one file, `dos/light_sizes.inc`, which Dark Sun Recompiled's wide view reads too. DSCLOG2 +608 bytes. Dev:
`playtest/lightprobe.py` and `playtest/ravclock.py`; before-and-after pictures in [the play's
log](playtest/logs/2026-12-08-brighter-wider-lights.md).

**Docs: the docs-review skill's page list after the splits** (branch `claude/docs-review-skill-pages`): the skill
names CHARACTERS, MAGIC, PLAYING-WITH-THE-MOD, LOADER and ITEMS-RAVAGER.

**Fixed: the combat log's colours readable on its panel, both games** (branch `claude/ravager-log-contrast`, Daaki's
AODA check): in Wake of the Ravager the panel's well fell on a lighter blue-grey and a purple, hits lost their green,
monster names their red and party member 1 shared the saves' blue. The sequel's well now takes its palette's darkest
blue-grey, and each line's colour is the nearest of the palette's that reads at 5:1 on the well and stays apart
from the others; in Shattered Lands a line whose area colour reads under 4.5:1 (Legcrusher's red) takes the nearest
that does. The monster names' red is lighter (`#FF8484`), in the Loader's dice log too. A test holds every colour at 4.5:1 or better.

**Docs: Shattered Lands Enhanced's two new original-game bugs checked in both games** (branch
`claude/enhanced-two-new-bugs`, [report](reports/enhanced-kept-bugs-2026-11-29.md#two-later-entries-2026-12-08);
no change in play): a memory move of 1 byte doing nothing (a picture's frame removal) and a shop opened with a thing
that is not a creature keeping the last shop's trade cells. Both are real in both games and reached by nothing the
game or the mod does (no picture has a frame under 5 bytes; every SHOP in both games' scripts names a creature), so
both join the game's bugs left alone in DEVELOPMENT-INTERNALS.md.

**Docs: the four largest pages split** (branch `claude/docs-page-splits`, the docs review's decisions 1-4): the
player's guide by the player's task into PLAYER-GUIDE (the rules of play), CHARACTERS, MAGIC and
PLAYING-WITH-THE-MOD; the README's Loader window, Options table and accessibility into LOADER.md; the sequel's items
into ITEMS-RAVAGER.md; the dice log's "lines above, in more detail" folded into its tables' rows. Links, the
manual and the creation panel's readers follow.

**Docs: pictures retaken** (branch `claude/docs-pictures-retake`): 22 of the docs' pictures, for Cilla's own
outfit, the human paintings' repaint, the Characters cards' paintings and the clock from 08:00
([log](playtest/logs/2026-12-08-docs-pictures-retake.md)); `steady-pace.gif` 608 KB, was 1.7 MB.

**Docs review of 2026-12-08** (branch `claude/docs-review-2026-12-08`, [report](reports/docs-review-2026-12-08.md);
no change in play): redundancy, irrelevancy and bloat cut across the shipped, DEVELOPMENT and playtest pages
(PLAYTESTING.md 170 to 140 KB), 12 wrong facts fixed (the combat log's clock from 08:00 among them), and lines added for #664's cards and #666's dodge.

**Code audit, memory pass and docs review of 2026-12-08, the second** (branch `claude/audit-2026-12-08-morning`,
[report](reports/audit-2026-12-08-morning.md); no change in play): one table of class groups (`game.CLASS_GROUP`,
`game.class_group`) in place of `ravager.CLASS_ROWS` and #664's `inventoryart.CLASS_GROUP`; the combat log's clock
line is `journal.time_of`, and `game.CLOCK_START` the clock's only name (`nighttint.START` gone); `immunity.Rules`
says a rule a game lacks with `None`, not 0 or −1. The helpers are unchanged and their figures hold. Docs: the
patch notes' dice log line names the immunity and dodge lines, and two autosave names made before day 1 began at
08:00 now read 08:06.

**Dev: the bite and claw THAC0 on Dark Sun Recompiled's wide inventory checked** (branch
`claude/natural-attack-thac0`, Daaki's Ravager screenshot with "-" under a bite's THAC0; no change in play): the
row is right when the program reads the Loader's party file (the "-" was a Windows build reading the item file in its
place, Recompiled's to mend). The play kit gives the program the wide sheet files (`PT_WIDE_SHEETS=1`, `widedice.py`)
([log](playtest/logs/2026-12-08-natural-attack-thac0.md)).

**Docs: the thri-kreen's race notes name the missile dodge and the Hold/Charm Person immunity** (branch
`claude/thri-kreen-race-text`, Daaki's ask): the Player's Guide's Races table, whose notes the wide creation screen's
panel shows before a class is chosen, in both games: "four claws and a bite; paralysing bite at 5th level; dodge missiles at 7th level;
immune to Hold Person and Charm Person" ("(others 12)" after the move dropped). A new test
(`tests/test_creation_panel_fit.py`, with the game's font) fails if any race's panel would drop a note or shrink its font.

**Changed: the Loader, both games** (branch `claude/elementalist-sphere-name`, Daaki's ask): an Elementalist's
second sphere is named "Elementalist (water)", not "Elementalist (and water)", on the Characters tab and the
wide inventory's kit line.

**Changed: the dice log shows a thri-kreen dodging a missile** (branch `claude/thri-kreen-missile-dodge`, Daaki's
ask). Both games give a thri-kreen of the 7th level or higher a d20 against every arrow, sling stone and thrown weapon
that hits it: over 8 (60%) the hit does nothing, with no saving throw and, until now, no word. The dice log now prints
the roll (`Draxan (a thri-kreen of the 7th level or higher) dodges a missile: d20 = 11, needs 9+ -> dodged: no
damage`). Melee blows and spells don't roll it. The Loader alone, no helper memory. Played in DOSBox, both games.

**Changed: the Chitinward spread over Shattered Lands' thri-kreen** (branch `claude/chitinward-spread`, Daaki's ask:
the champion at AC −6 was hit 10% of the time). The champions' Tohr-kreen wears only the chest now and has DEX 18 (Daaki's), not 22 (AC −3: its own 3,
DEX 18's 4, the chest's 2; +2 with the chatkcha, not +4); the arms are carried by the Wyrm School's thri-kreen Guardian (with Ironbulwark), the
legs by Skycutter's Gemfields thri-kreen (with the world's magic items on). Wake of the Ravager has no thri-kreen
foes, so Gamemaster Yiss keeps the whole greater set.

**Fixed: the Loader, both games** (branch `claude/party-panel-portraits`, Daaki's "these still show the old portrait
art"): the Characters tab's cards drew the game's stock creation-screen figure for each race and sex. They now show
the inventory's picture, the mod's class painting for the character's race, sex and classes (a human's active class),
made from the same layers (`inventoryart.figure_rows`); the stock figure stays where a build has none. Seen in the
Loader with Shattered Lands' and Wake of the Ravager's parties.

**Dev: a pointer fault on Dark Sun Recompiled measured and recorded** (branch `claude/playtest-pointer-recording`;
no change in play): playtest/RESEARCH-CODE.md's recipe for the doubled arrow of 2026-12-08.

**Fixed: the Loader, both games** (branch `claude/panel-clock-time-of-day`): the combat log's header, the journal
and the autosave and quick save names said the game's time from 00:00 of day 1, while the light (day and night)
counts the clock's start as 08:00: at 11 at night by the light the header said "15:00". They all count from 08:00
now (`game.CLOCK_START`), so a new game starts at "Day 1, 08:00", and the hour shown is the hour the map is lit for.

**Changed: a spell that can't touch its target says why** (branch `claude/spell-immunity-lines`, Daaki's ask after
the thri-kreen Hold Person: "perhaps all spells should say when a creature is immune"). Both games drop a spell on an
immune target before any saving throw, with no word; the dice log now names the reason for a spell aimed at one
creature (`Hold Person: Templar has Free Action: can't be Paralyzed -> unaffected (no saving throw)`): Free Action and
Protection from Paralysis, WIS or INT of 19 and more, the undead against mind-affecting spells, poison and draining,
Hold Undead on the living, a Minor Globe, a 5th-level fire cleric against fire, a second Graft Weapon; Wake of the
Ravager's Spell Invulnerability and Absorbing Spells. The Loader alone (`dsloader/immunity.py`), no helper memory.
Played in DOSBox, both games.

**Code and memory audit of 2026-12-08** (branch `claude/audit-2026-12-08`, [report](reports/audit-2026-12-08.md);
no change in play): Build both's second build is a parameter from `launch()` down, not a module global, and
Dark Sun Recompiled starts through one `_start_recompiled` for both games; the Options tab's two lists are
one `_choice_row`. The report measures the helpers' memory: on Dark Sun Recompiled Shattered Lands' helper
can grow about 70 bytes, and moving code to the tail frees nothing there.

## Pull request #658 ([merged 2026-12-08](https://github.com/daaki85/darksun-obsidian-edition/pull/658))

Obsidian Edition 2.21.1 ([release notes](release-notes/v2.21.1.md)).

**Docs: the release made level** (branch `claude/release-2-21-1`): the version is 2.21.1 in `dsloader`, the
patch notes and the front page; the release notes; the manual pages rebuilt.

**Fixed: Scar's three henchmen, and every person given a weapon of their own** (branch `claude/scar-third-henchman`,
Daaki's report of 2026-12-07: Scar's bout had two henchmen). The Loader gives one of a group their item through
an object of their own, but the game's scripts name people by object, so that one stayed out of the group's moves
and fights: Scar's third henchman stayed in the pens, and so for the trikal gladiator, the Castle Guard, the Fields' and castles' guards, the Ssurans, the Magera, Arant's guard, the miner and the
Gemfields' thri-kreen, whose groups' scripts name them the same way. The dice log now gives each such person
their kind's number on the map and in their creature record, their item kept (`worldgear.mend_kin`); a saved
game's too. Played: a new game's pens had the third henchman apart; on the fix all three came to Scar's bout. Scar's henchmen, all with the same axe now, share their object again.

**Changed: Hold Person and Charm Person on a thri-kreen say why they do nothing** (branch
`claude/thri-kreen-person-spells`, Daaki's find of 2026-12-07: four shots of a priest's Hold Person at the Tohr-kreen
champion, no roll in the dice log). The games' own rule, kept on Daaki's choice: these spells take only the peoples
human to mul (Charm Person or Mammal a mammal too), so Shattered Lands spent the shot on a thri-kreen or a monster with
no save and no word. The dice log now says `Hold Person: Champion is a thri-kreen, not a person -> unaffected (no saving
throw)`, and the spell texts name thri-kreen. Wake of the Ravager refuses such a target as it is aimed at. Played in
DOSBox.

## Pull request #654 ([merged 2026-12-07](https://github.com/daaki85/darksun-obsidian-edition/pull/654))

Obsidian Edition 2.21.0 ([release notes](release-notes/v2.21.0.md)).

**Docs: the release made level** (branch `claude/release-2-21-0`): the version is 2.21.0 in `dsloader`, the
patch notes and the front page; the release notes; the manual pages rebuilt.

**Fixed: figures stuck in an attack pose, Wake of the Ravager** (branch `claude/ravager-held-step-drawn`, Daaki's
find of 2026-12-07: Gerakis after a free attack): a bug of the sequel's engine. Its strike loop ticks the animations
once more to draw the stand after a blow, but that tick waits for the game's timer, so it mostly did nothing and the
figure stood in the blow's last frame. The tick now runs (`held_step_drawn`). Shattered Lands draws the stand as it
stops a figure, so it hasn't the bug. Played on Recompiled: 3 figures held in a blow's frame before, 0 in two
fights after.

**New: Build both with Dark Sun Recompiled** (branch `claude/recompiled-build-both`, Daaki's ask of 2026-12-07, both
games): Recompiled's build question gets a **Build both** button (darksun-recompiled's branch
`claude/builder-hover-build-both`). The Loader builds the other game after the first, then shows its window with the
Play buttons; no game starts by itself. Offered only when the Loader finds the other game (and, for Wake of the
Ravager, the program has its mod).

**Changed: the Loader's Options tab, both games** (branch `claude/recompiled-options-section`, #648): a section of
its own, **Dark Sun Recompiled (from the next start)**, holds the switches only Recompiled reads (wide view, smooth
scrolling, map zoom, the sequel's map edge, MT-32 ROMs, GUS patches, full log); one left at its default leaves the
program's `dsun.ini` to decide. The sequel's start on Recompiled now gets them too (it had only the window's size).

**Dev** (#646, #647): `playtest/regionmap.py` draws any region of either game, ground, walls and objects, from the
game's files with no game running; ported from John Glassmyer's dsun_music region-tool (MIT, credited in the README).
Its pictures may go in `playtest/maps/`.

**Dev** (#634, #637, reverted by #644): Wake of the Ravager's party waited in a fight standing in place of Shattered
Lands' ready crouch; taken back, so fights are drawn as Shattered Lands draws them. Nothing changed in a release.

**Fixed: the purse's sound after S's TAKE IT** (branch `claude/sell-sound-now`, Daaki's find of 2026-12-07, both
games): the sound of a sale waited for the map's main loop, so it played only once the shop was left; now it plays on
the shop's screen as the sale is made. Played in DOSBox, both games.

**Fixed: dust behind a fast walk, both games** (branch `claude/dust-fast-walk`, Daaki's recording of Wake of the
Ravager on Recompiled's wide view): with the game walking fast, new puffs of dust took over old ones before they
spread and faded, so the party left rows of small solid pale dashes. Now fewer puffs are raised on a fast game, each
spreading and fading as it should.

**Fixed: the pause after T (loot) and S's TAKE IT (sell)** (branch `claude/auto-loot-pause`, Daaki's videos of
2026-12-07 on Recompiled, both games): the Loader read the item lists a record at a time while it held the game still,
so on Windows a sale froze the game for most of a second and cut its sound. It now reads them in one go, with a
fraction of the reads.

**Changed: both games, every item on the wide parchment says something** (branch `claude/item-blurbs-everything`,
Daaki's ask, 2026-12-07): Shattered Lands' story things, Silk Armor and the sequel's coins, stick, hoe and jar get
blurbs, and any armour or named item still without one a general line (the map's scenery, never in the pack, has none).

**Fixed: the Loader, both games, every engine** (branch `claude/freeze-empty-item-lists`, Daaki's freeze report of
2026-12-06): the game stopped for good a few steps out of a slave pens room. When the Loader took the last item out of
a character's list (a sale, kit gear, a burnt-out torch...) it left an empty list the game never makes, and a script
went round in it for good. Emptied lists are now given back as the game does, and those left in saves are mended on
loading, so a save that froze plays on. Played from Daaki's save in DOSBox.

**Fixed: the Loader, both games** (branch `claude/ravager-combat-log-shown`, Daaki's find, 2026-12-07): the combat
log still started hidden for a player who had hidden it with L before #620, since that choice was kept: Wake of the
Ravager started with it hidden in the 2.21.0 test. Settings version 3 forgets a `combat_log_open` saved before it,
once, so the panel shows after the upgrade; hidden again with L, it stays hidden.

**Fixed: the dice log and the combat log, both games** (branch `claude/spell-kill-damage-name`, #636): a spell's
killing blow was put down to the wrong spell. A kill's loss is only what the creature had left, so it matched no roll,
and an earlier round's unmatched roll of the same amount named it (`Rampager takes 21 from Ice Storm` after a
Fireball's 38). The spell being cast's rolls are tried first, and the line says what was rolled.

**Changed: the creation screen, both games** (branch `claude/creation-nothing-selected`, #626): it starts with
nothing chosen. No class, discipline, sphere or kit is marked when the screen opens or the race changes; the die
rolls all six scores before a class is picked (it changed only the age); **DONE** waits for a class, a discipline
and a priest's sphere. The sequel's kit stays open through the dice; the dice log names no sphere before one is
chosen.

**New: nine 8th and 9th-level wizard spells, Wake of the Ravager** (branch `claude/ravager-high-wizard-spells`,
#619, with the New spells switch): Lightning Storm, Sunstrike, Laeral's Invisible Blade, Mystic Shield, Sunburst,
Iron Body, Tempest, Volcanic Circle and Immunity to Undeath, learnt at a level up, each with its own icon and
description. Played (playtest/logs/2026-12-06-ravager-high-spells.md). **Fixed** (same branch): a rest's free cure
in DSCLOG2 wrote over a few bytes of the helper's own code.

**Fixed: Bestow Curse lasts until Remove Curse ends it** (branch `claude/bestow-curse-until-removed`, Daaki's choice of
2026-12-06, both games, with the spells as the manual describes them; played in Shattered Lands): a bug of the original
games, whose curse wore off by the target's next turn and which Remove Curse could not end. Now it lasts until Remove
Curse ends it, and Dispel Magic and Bless leave it alone, as in AD&D; the 1st-level Curse and the sequel's Heat
Exhaustion go the same way (Daaki: fine).

**Changed: the Loader, both games, every engine** (branch `claude/freeze-report-bundle`, Daaki's ask, 2026-12-07):
a freeze report (the button's, or the one written when Recompiled stops) now carries what it takes to play the freeze
again, so a tester sends one zip: the game's save files, the five newest saves, the Loader's settings and the logs.
The player's user name is taken out of paths in its text.

**Changed: both games, the Eternal Light Coin** (branch `claude/light-coin-value`, Daaki's choice, 2026-12-06): the
coin is worth 500 (it was 0, so shops paid nothing), and a merchant keeps it to buy back like a magical item. More
items get wide-parchment blurbs, in our own words from Daaki's Encyclopedia Magica and DMG pages. A coin already in a
save keeps its old value.

**Changed: DSCLOG and DSCLOG2, both games** (branch `claude/fire-sun-new-priest-spells`, Daaki's answer, 2026-12-06):
a fire priest in the sun casts the mod's new priest spells a level higher too (Shattered Lands' Heal to Restore
Youth, 202-211; Ravager's Whirlwind and Restore Youth), as the game's own; in Shattered Lands the sky kits count
them as priest spells as well. Four of DSCLOG's tail stubs folded into their routines to pay for it.

**Fixed: DSCLOG, Shattered Lands** (branch `claude/scroll-nudge-walk`, Daaki's find on Recompiled, 2026-12-06): after
a scroll's spell was learnt, the party would no longer walk on Dark Sun Recompiled: the helper's nudge that shows the
scroll's message called the game's mouse routine in a way Recompiled's lift lost its way back from. It now calls it as
before. DOSBox was not affected. Played on both (playtest/logs/2026-12-06-scroll-nudge-walk.md).

**Fixed: the Loader's Options tab** (branch `claude/options-picture`, the docs review of 2026-12-06): the GUS patches
row's name has a line of its own; beside the three buttons it pushed **No patches** off the pane's edge at the
window's own width. `docs/options.png` retaken (Day and night, GUS patches).

**Fixed: Bestow Curse's description, and the docs** (branch `claude/bestow-curse-check`, played in DOSBox, 2026-12-06):
the spell box said -4 to attacks and saves until dispelled or removed; in the game it was -1 to hit, wore off by the
target's next turn, and only Dispel Magic ended it. The box, HOW-THE-GAME-WORKS and RAVAGER.md now describe it that way. No rule
changed.

**Fixed: the Loader** (branch `claude/audit-2026-12-06`, the code audit of 2026-12-06): Wake of the Ravager's night
tint, ghosts and Dresser are made again when the game restarts in the same Loader window; a fire priest's sun line no
longer stops the cast's other lines; the sequel's read languages can't raise an error; one routine writes the freeze
report; the sequel's own spell slips (#613) are in GAME-BUGS.

**Changed: both games** (branch `claude/shop-s-sell-offer`, Daaki's ask, 2026-12-06): **S** on a shop's screen no
longer shuts the shop. It shows the game's own sell box with the total for the member's plain gear (TAKE IT, LEAVE
IT, or NOTHING TO SELL); TAKE IT sells and shows SOLD!, the money and the backpack anew. Quest items such as the
cooked vulture are never sold. Played in Kalzith's and Notaku's shops.

**Fixed: DSCLOG and DSCLOG2, both games** (branch `claude/save-name-l-key`, Daaki's find on Recompiled, 2026-12-06):
L could not be typed in a save's name: with the combat log panel up, the helpers took every L while the map was on
show. L is now the panel's only while the map's own loop reads the keys. Played in DOSBox and on Recompiled, both
games.

**Changed: the Loader, both games** (branch `claude/freeze-report-recompiled`, Daaki's ask, 2026-12-06): the freeze
report works with Dark Sun Recompiled, reading the program's own status record (recompiled #119) and the end of
`dsun.log`. The Loader also writes one by itself when Recompiled's window or game stops answering, before Windows
closes it.

**Changed: the Loader, both games** (branch `claude/combat-log-open-default`, Daaki's ask, 2026-12-06): the combat
log's panel is shown on the map from the first start, where it waited for L. L still hides it, and the choice is
remembered as before (`combat_log_open`: missing now means shown).

**Fixed: the game, Shattered Lands** (branch `claude/arena-prisoner-name-loop`, Daaki's find, 2026-12-06): the
arena's tied-up prisoner, asked "who are you?", took the party's name and only mumbled again at random (that question
too), and the name stayed in his menu, so the talk went round in circles. A script repair takes the name's flag off
and gives his own plea for water. The game's bug: the GOG release's script has it.

**Fixed: Wake of the Ravager's spells** (branch `claude/ravager-spells-manual`, Daaki's choice, 2026-12-06): where the
sequel's spell records slipped from its own manual (durations, damage, saves and protections of Lower Resistance, Sand
Spray, Confusion, Sandstorm, Heat Exhaustion, Thorns of Binding, Sunray, Symbol of Persuasion, Ironskin and Bestow
Curse), they follow it. What is left, and why: [the report](reports/ravager-spells-against-the-manual.md).

**Fixed: the game, both games** (branch `claude/main-hand-first`, Daaki's ask): with a weapon in each hand the
main hand (the right) swings first, so a hidden thief's backstab is the main hand's; the game swung them in the order
the items were got. The chance to hit shown before the swing follows the new order. Played in the sequel's street
thieves' fight.

**Changed: the Loader, both games** (branch `claude/wide-ravager-sweep`, Daaki's play, 2026-12-06): every item of Wake
of the Ravager opened on Recompiled's wide parchment and the blurbs fixed (gloves, gems, clothing, neck things and
arrows read right), with new blurbs for the potion, the Eternal Light Coin, several spells' items and 45 of the
sequel's story things, each a short hint that gives nothing away.

**Changed: the Loader, both games** (branch `claude/wide-trait-texts`, Daaki's ask, 2026-12-06): on Recompiled's wide
item parchment a weapon's trait says its whole effect, the armour blurbs fit any piece, and more items have a short
blurb (the vulture, shovel, rope, books and journals, Shimmer Armor, the story things). The cahulaks need both hands
on the board for a half-giant too, as the game's rule has it.

**Changed: the Loader, both games** (branch `claude/wide-item-full-names`, Daaki's ask, 2026-12-06): the wide item
parchment on Recompiled names items in full where the game cuts the name short (Ring of Protection +1 for
Ring/Protection +1, Bracers of Defense, Boots of Elvenkind and 13 more).

**New: Wake of the Ravager, the thief's sounds** (branch `claude/ravager-thief-sounds`): the sequel now has Shattered
Lands' two sounds of the mod's own, the breath as a thief or ranger hides in shadows in a fight and the purse's jingle
for a picked pocket, a body looted with T and gear sold with S. Played in DOSBox and matched to the clips.

**Dev** (same branch): `ravsound.py` asks DSCLOG2 for a sound; `ravstart.sh` records the sound to `PT_AUDIO`.

**Fixed: the Loader, both games** (#607, Daaki's find, 2026-12-06): a thief or ranger who hid and saw the fight end
in the same turn stayed hidden: drawn see-through after the fight, and its next attack, in any later fight, was from
behind. Hiding now ends once no fight is on (`dicelog._end_hiding_after_fight`). In the sequel a thief coming out of
hiding turns solid at once, not at the next step (DSCLOG2's `VIEW_REDRAW`).

**Fixed: the combat log, Wake of the Ravager** (#608, Daaki's find): the panel's and the floating labels' letters
shimmered orange to yellow several times a second: their colours came from the palette's 16 on, and the sequel
cycles 1-31 for fire. There they start at 32 (`combatlog.SEQUEL_FIRST`).

**Dev** (#610, #617): playtest notes on the ring line on Recompiled's wide talk box (`swapline.py`), and on
Inixhide's +1 hidden by the ring of protection rule.

**Fixed: the Loader, both games** (branch `claude/docs-review-leftovers`, from the docs review of 2026-12-06): turning
**Day and night** on or off on the Options tab reaches the thief's hiding rule at once (halved only by day); before,
the rule kept the old setting until the next start. The dice log's `night_tint` sets `stealth.CLOCK` with it.

**Docs** (same branch): DEVELOPMENT-CONTENT's new section on day and night and the lights (the hour's colours, carried,
world and people's lights, the lantern square, torch fuel); the player's guide's race table says what holds in the sequel.

**Docs** (branch `claude/docs-review-2026-12-06`, the weekly docs review, [report](reports/docs-review-2026-12-06.md)):
the changelog, patch notes, README's Options table and FEATURES caught up with day and night, the lights, the
elf's bonus and Recompiled's window sizes; the sun bonus's maps, Recompiled's window and the hiding rule's wording
corrected; the psionic defence table and the lights' notes each in one place; an orphan picture moved out of the zip.

**Changed: the Loader, both games** (branch `claude/crash-report-freeze`, Daaki's freeze on Dark Sun Recompiled): a
game closed by Windows after it stopped responding is named a freeze in the log and the crash report, not a bare
code, and a crash report for Recompiled carries the end of its `dsun.log`, which the next starts would otherwise
lose. Recompiled's side of the freeze: darksun-recompiled #108.

**Fixed: the helper, Wake of the Ravager** (branch `claude/poisoner-spell-weapons`, the user's choice): a Poisoner's
first melee hit with a weapon that has a spell of its own (the Terror Blade's Poison) now gives the dose too, as in
Shattered Lands: two saves, the dose's 10 damage and the weapon's spell. Before, the weapon's spell was cast alone.

**New: the Loader and the helpers, Dark Sun Recompiled's wide view** (branches `codex/wide-size-export`,
`claude/wide-creation-info` and `claude/wide-item-weapon-rows`): the Loader hands the program what its wide screens
show beside the game's: the creation board's texts for each race, class, kit, sphere and discipline, the inventory's
classes, kit, languages, bare-handed THAC0 and damage against a large target, and each item's kind, hands, trait and
a line on what it is. The guide and the Kits page gained the multiclass combinations and the creation texts.

**Changed: the Loader, both games** (branch `claude/haystack-stealth-night`, the user's ask): a thief's hiding in
shadows is halved only by day (06:00 to 18:00) under the open sky; at night it is whole, and under a roof at any hour
as before, following the game's clock with Day and night on. The roofless slave pens, Gemfields and serfs' field count
as open sky. Rangers, the Cloak of Elvenkind and the outdoor kits still go by the sky alone.

**New: Shattered Lands** (same branch, the user's ask): Merzol, the named gladiator who warns the party off his
haystack in the slave pens, can be slipped past: the party's best thief or ranger rolls hide in shadows and move
silently, and with both the hay is searched unseen, with no warning and no fight. The dice log tells both rolls.

**Changed: the Loader, both games** (same branch, the user's picks): at night a lit torch, lantern or Eternal Light coin halves its bearer's hiding (`stealth.carried_light`), and people are drowsy: +10 to picking a pocket and to slipping away (`pickpocket._drowsy`), and to moving silently past Merzol to his hay.

**New: the helpers and the Loader, both games** (branch `claude/day-night-rules`, the user's picks 2, 4 and 5): with
Day and night on, undead hit 1 better at night and count a hit die more against Turn Undead; at night under the open
sky a shot by a race without infravision (all but dwarves, elves and half-elves) is 2 worse to hit; by day under the
open sky a Cleric (fire) casts priest spells a level higher. The dice log names each.

**Changed: the helper, Shattered Lands** (branch `claude/day-night-room`, Recompiled's Curse memory check): DSCLOG
gave back most of the room the night rules took, so Dark Sun Recompiled keeps its spare memory at Curse. The rules
are unchanged.

**Changed: the Loader and the sequel's helper, both games** (branch `claude/fire-priests-sun`, Daaki's choice): the
sun's extra casting level goes to every fire priest, Druid (fire) and Ranger (fire) as well as Cleric (fire). The
creation screen's race notes (Recompiled's wide view) say which races see in the dark, and the Sphere of Fire's
paragraph says its priests draw on the sun.

**Fixed: the Loader, Shattered Lands** (branch `claude/two-handed-no-shield`, Daaki's playtest): the arena's
gladiators and the pens' Templar carried a shield beside the two-handed weapon the Loader gives them; the shield is
gone now. Scar's three henchmen all carry the bone great axe (the user's choice). People already met in a save keep
what they had.

**New: the Loader, both games** (branch `claude/loader-wide-window-sizes`): with Dark Sun Recompiled as the engine
(and its wide view on), **Game window** offers 16:9 sizes, 960x540 to 2560x1440 (those that fit the screen; 1280x720
at first), and Full screen, remembered apart from DOSBox's choice. The Loader passes it as `DS_WINDOW` and
`DS_FULLSCREEN`; the sequel's start on Recompiled had no window choice before.

**Fixed: the game, both games** (branch `claude/floor-last-row`, from the user's recording of Dark Sun Recompiled's
wide view): the game's floor drawing could stop one row short, so that row kept its old picture and the night colours
and shadows went on it twice: thin dark lines along the tiles' edges as the party walked. It now draws the last row.

**Fixed: the Loader, both games** (branch `claude/lantern-off-creation`, Daaki's playtest): the lantern square no
longer shows beside a new character's scores on the creation screen. The Loader painted it into the stone picture
(BMP 13001) that the inventory and the creation screen share; the inventory draws the square itself (`lightslot`'s
frame 23), so the painting is gone. Checked on Dark Sun Recompiled: both games' inventories still show the empty square.

**Fixed: DSCLOG** (branch `claude/lantern-site-clash`, Daaki's crash report): opening the inventory ran the psionic
defence in place of clearing the inventory's squares, as the two shared a number; the game could end with "Null
pointer assignment", or on Recompiled close right after a fight's loot. They no longer share one, and the build checks
it. The sequel was never affected. Played in DOSBox in both games.

**Fixed: the rules, both games** (branch `claude/psionic-defence-modes`, the user's ask): the psionic defence modes
work as both manuals say: against a psionic attack the game uses a party member's best mode it knows and has the PSP
for, at the manual's power score; before, a mode helped only once raised from the USE screen, so Mind Blank and
Thought Shield never did. The sequel's dice log now shows power checks and defences. Played in DOSBox in both games.
Dark Sun Recompiled needs its helpers' rebuild.

**Docs** (#587): the player's guide and How the game works told the psionic defence as the game then had it
(WIS − 7 for everyone, a mode only once raised from the USE screen), before `claude/psionic-defence-modes` changed it.

**Fixed: the Loader, Wake of the Ravager** (branch `claude/spell-slots-creature-index`, issues #583 and #584, found
by Codex): the sequel's spell slots checked Shattered Lands' test switch as well as its own, so a stray 1 there gave
a non-caster 19 slots; a creature number outside 0 to 511 is now no creature, as elsewhere. Both games share the
second fix.

**New: the rules, both games** (branch `claude/elf-weapon-bonus`, the user's ask): an elf is 1 better to hit with a
bow, a long sword or a short sword (the sequel's Bloodletter too, a long sword; not a spell's weapon), as a
halfling is with a sling; always on, for anyone of the race. DSCLOG's and DSCLOG2's `ELF_HIT` after the Fine Bow's;
`+1 elf` in the dice log and in the THAC0 the Loader shows. Dark Sun Recompiled needs its helpers' rebuild.

**New: the Loader and the helpers, both games** (the stack of pull requests #497 to #580, ending in branch
`codex/eternal-light-coin`): **Day and night**, a switch on the Options tab, on by default. Open ground follows the
game's clock and roofed places take a dim warm light at night; a torch, a Hooded Lantern (in a new square below the
waist) and the Eternal Light Coin light their bearer's surroundings, torches burn down and are relit by a rest, and
flames, fires and 48 of the games' people light the map.

**Dev: DSCLOG, DSCLOG2** (same stack): the dust drawing and its row buffer, Shattered Lands' dust tables and the
sequel's item-charge text moved into the helpers' tails, leaving 2,000 and 2,496 bytes past their reserved margins.

**Fixed: the game** (branch `claude/kreen-bodies-arena`, the user's find): a dead thri-kreen's body (the mod's own
picture, since 2.20.1) is cleared when the party leaves an area, as the game clears every other body; the arena's
lay there from one visit to the next. The game's routine that clears the bodies now takes both (`bodies_cleared`).
Shattered Lands only: Wake of the Ravager has no thri-kreen body of its own.

**Fixed: the Loader, Wake of the Ravager** (branch `claude/ravager-aranda-short-sword`, the user's choice): Ar'Anda
starts with Shadowseeker (Shattered Lands' short sword +1 of Detect Invisibility) in place of the Longsword +1 that no
psionicist may use, readied with its power, as a game is begun or loaded; with the new items, whose picture it has.

**Fixed: the Loader, Wake of the Ravager** (branch `claude/shadowseeker-effect-cap`, issue #577, found by Codex):
Shadowseeker's power is never written past the game's 192 active effects (both games' own limit, now
`game.EFFECTS_MAX`, checked against each executable); with the table full, Ar'Anda keeps the Longsword +1 until a
later load has room.

**Fixed: the Loader, both games** (branch `claude/codex-loader-bugs`, issues #565 to #568, found by Codex): a new
area's monsters are named afresh, so a kill no longer takes the last area's name for its slot (#565); a sequel
defiler can drop the six new wizard spells' scrolls (#566); the sequel's party card ranks weapon specs by kind (#567);
a human's thief or ranger class, asleep after a change of class, no longer hides or picks pockets until it wakes (#568).

**Fixed: the Loader** (branch `claude/dice-log-tari-kill`, issue #558, found by Codex): a Tari's 1 on the special
effect's d10 says its d2 decides, not "it works" before the d2's "no disease"; a kill waiting for its HP line is
still said when the area changes before it comes. Both games for the kill.

**Fixed: the Loader** (branch `claude/delayed-kill-xp`, issue #562, found by Codex): that kill's XP in the dice
log's XP line is the monster's own, read as it falls, not the XP of the next area's monster given its sheet. Both
games.

**Dev** (#563, #589, #595): a report on where figures appear at the edge of Recompiled's wide view
(`reports/2026-12-widescreen-pop-in.md`); the playtest notes on the tools in Recompiled's wide view and its Look box.

## Pull request #560 ([merged 2026-12-02](https://github.com/daaki85/darksun-obsidian-edition/pull/560))

Obsidian Edition 2.20.4 ([release notes](release-notes/v2.20.4.md)).

**Docs: the release made level** (branch `claude/release-2-20-4`): the version is 2.20.4 in `dsloader`, the
patch notes and the front page; the release notes; the manual pages rebuilt.

**Fixed: the game** (branch `claude/dice-log-arena-order`): a creature's AC in a fight no longer depends on what an
earlier routine left on the stack. The effects' part of AC read an effect's AC limit even when the creature hadn't
that effect; under Dark Sun Recompiled that made Merzol's AC -21724. Both games (`ac_limit_unset`).

**Fixed: the Loader** (same branch): Shattered Lands' dice log names the special-effect d10 (a Tari's 1 in 20) as
its own roll again, not "Acid: 1d10" on the next spell; "is killed" comes after the blow's HP line; the hover
and Tab hit chance put the gythka's -4 on its first swing even after a sword in the other hand; the "memory in
pieces" warning no longer shows when one piece is big enough for the map (Recompiled's new game).

## Pull request #554 ([merged 2026-12-02](https://github.com/daaki85/darksun-obsidian-edition/pull/554))

Obsidian Edition 2.20.3 ([release notes](release-notes/v2.20.3.md)).

**Docs: the release made level** (branch `claude/release-2-20-3`): the version is 2.20.3 in `dsloader`, the
patch notes and the front page; the release notes; the manual pages rebuilt for the new tag.

**Fixed: the Loader** (branch `claude/rav-power-dice`, issue #550): Wake of the Ravager's dice log names a monster's
power past 255 by its damage, "Fire attack (6d6 fire)" where it said "special attack 278": the damage lookup took
Shattered Lands' 256 spells as the limit, not the sequel's own table. Its effects list reads those powers' records too.

**Fixed: the Loader** (branch `claude/four-open-issues`, issues #547, #545, #530): with New spells turned off, the
dice log takes a Reflected Image's images at the helpers' 75% against a foe's spell, not 50%, in both games (#547).
Wake of the Ravager's party sheet counts its own Ring and Cloak of Protection and the Veiled Robe in "Saves now",
as the roll does (#545). While a Shattered Lands game runs, "Put a save in a slot", the named copies and the quick
saves use the folder its engine keeps saves in, not the one the Options tab chose for the next start (#530).

**Fixed: DSCLOG, DSCLOG2** (branch `claude/shop-stack-price`): a stack sold in a shop is offered at its total, in
both games: the offer showed the price of one while TAKE IT paid for all (the Preserver Engine's find, OpenDS
issue #33). A stack bought for more than 65,535 is shown at its full price in both games (the sum under it lost
what went past 65,535) and, in Shattered Lands, charged in full too (the sequel's charge had the room).

## Pull request #543 ([merged 2026-12-02](https://github.com/daaki85/darksun-obsidian-edition/pull/543))

Obsidian Edition 2.20.2 ([release notes](release-notes/v2.20.2.md)).

**Docs: the release made level** (branch `claude/release-2-20-2`): the version is 2.20.2 in `dsloader`, the
patch notes and the front page; the release notes; the manual pages rebuilt for the new tag.

**Fixed: the dice log on Dark Sun Recompiled** (#533) no longer notes a lack of room for the overlay buffer:
Recompiled's game answers the overlay manager itself and takes no buffer. The README says the picker's
Obsidian Edition buttons open the Loader's window (Dark Sun Recompiled #51).

**Changed: DSCLOG, DSCLOG2.** O no longer opens the overhead map, in both games (the user's ask): the game's O
opened it and couldn't close it, and the mod's M does both, so M is now the one map key. O over a screen, a
menu or a typed name is still the game's.

**Fixed: DSCLOG, DSCLOG2.** With the combat log's panel up, scrolling the map at the screen's edge no longer
leaves a row of pointers (or white ticks, the pointer's edge at the right side) on the map: the panel's quick
redraw of its copy, in the middle of the game's scroll, put the pointer on again, so the next step copied it. The
whole view is now drawn again on the map's next pass after such a move. The pointer is drawn again over the
panel only when the panel covered it (the mouse wheel scrolling the log with the pointer on the map).

**New: DSCLOG, DSCLOG2, the Loader.** While a thief's pick is ready (the Pick Pockets button pressed), the pointer
over someone shows a purse in its box instead of the face, in both games (the user's ask). The game's boxed face
with a purse in its window (`icons.pick_pointer`: SL's ICON 6011, the sequel's 19123, made from the face the copy
shows), chosen at the game's pick of the talking pointer (SL 1D757h, DSCLOG's site NS_IMAGE+144; the sequel's
20586h, DSCLOG2's site 127). Over no one the game's red ring stays.

**Dev: both helpers (a memory pass).** 33 short routines of DSCLOG and 31 of DSCLOG2 now run from the helpers'
tails, unchanged but for `cs:` read as `gs:`, behind stubs of the same names (DSCLOG's `TAIL_GO`, DSCLOG2's
`TAIL_CALL`): Shattered Lands' segment has 1,504 bytes free (1,248 past the margin; it had 0), the sequel's
4,208 (2,160 past; it had 672), for 20 and 35 paragraphs more upper memory. Nothing a player sees changes.
DSCLOG2's USE screen buffers moved to the tail's start so the emulator tests' return spot stays in a buffer.
The routines and the rules for choosing them: DEVELOPMENT-INTERNALS' "The limits".

**Fixed: the party's outfits in the new game's opening.** Gerakis stood at the arena gate in the stock
half-giant figure through the opening (the announcer's messages and the show fight) and changed only at "Step
forward", in DOSBox and on Dark Sun Recompiled alike. Shattered Lands' Loader waited three seconds after a game
began or loaded before dressing the party, and the opening is drawn once and holds still behind its messages,
so the outfit came after the only drawing of the gate. The party is now dressed the moment a game begins or
loads, as the sequel's Loader already did.

**Fixed: DSCLOG, DSCLOG2.** The party follows its leader through doors again, in both games (the user saw it on
Dark Sun Recompiled at the slave pens' fire-room door and the arena's bone gates; DOSBox the same). Keeping members
off a creature's feet (#414) counted a door's leaves and posts as creatures, since they stand where squares meet
too: the open doorway was marked taken while the party walked, so only the leader went through. Only things whose
kind in the game's things table isn't an object's (1) count now: creatures (2), scenery figures (0, the pens'
gladiators) and the sequel's Reyhan (5) are still kept clear. The list of marked squares is 16 long now (24: the doors'
pieces took most of it), which keeps DSCLOG's segment within its margin.

**Fixed: DSCLOG, DSCLOG2.** The Pick Pockets button no longer leaves a picture of the pointer on the map where
the purse was pressed (a walk arrow, or the boxed eye when the look pointer was up), in both games: the pick's
pointer stops the map, so the view is now drawn again once as that pointer is first drawn.

**Dev.** A **Branch cleanup** workflow deletes stale branches every day and after every merge: a merged
pull request's branch, a closed one's after two days, one already in `obsidian-edition` or `main` after
three; never a branch with an open pull request, `main`, `obsidian-edition`, release branches or the held
`claude/map-day-night` and `codex/light-items`. Run by hand it is a dry run unless told otherwise.
GitHub's own auto-delete covers merged pull requests only; cloud sessions can't delete branches.

## Pull request #531 ([merged 2026-12-01](https://github.com/daaki85/darksun-obsidian-edition/pull/531))

Codex's follow-up audit of upgrades, save recovery and the manual (ten findings, all taken).

**Fixed: backups written whole before anything is changed.** The sequel's conversion writes each `.42H`/`.48H`
copy whole or not at all before the file is converted, so a full disk no longer leaves an older copy cut short; the
first party transfer's `CHARSAVE.GFF.BAK` likewise, and a transfer stops, changing nothing, if an existing one
can't be read; a restore's `Replaced -` copy is never left part-written under a backup's name.

**Fixed: the party transfer.** An unreadable `RAVITEMS.GFF` (the items of earlier transfers) stops the transfer
instead of being written over with this party's items alone; the report's names are read before the roster is
written, so an error always means nothing was taken across; a roster character of a member's name is named, with
its place, and replaced only if the player agrees (else the party takes free places).

**Fixed: the Journal's quests without the game** are read with the quests of the game they were read from (the
reading now says which), so the sequel's open quests show after the Loader is opened again.

**Docs:** 128 patch-note links went to manual pages at the site's top, where nothing is: they go to
`obsidian-edition/manual/`, a test holds every link to the online manual to the published layout, and the site
gets pages at its top that send the older releases' links on. Updating names `dos/RAVITEMS.GFF` and the numbered
`settings.json.bad` copies; the sequel guide says six quests can appear while still in progress.

## Pull request #507 ([merged 2026-12-01](https://github.com/daaki85/darksun-obsidian-edition/pull/507))

**Fixed: Wake of the Ravager's Chitinward arm piece counts as armour** for a thri-kreen gladiator's armour bonus,
as all three pieces do in Shattered Lands; DSCLOG2's armour check took it for bracers (#528). The Loader's
sequel figures now match (its override dropped).

**Dev: DSCLOG2's attacks of opportunity share one pair test** (`AOO_PAIR`): the step-away and the shot or
bare-hands paths each had their own copy, so #492's fix was made three times. Behaviour unchanged; a new
emulator test drives it. Played in the sequel: a step out of a thief's reach drew its blow.

## Pull request #529 ([merged 2026-12-01](https://github.com/daaki85/darksun-obsidian-edition/pull/529))

Codex's repository audit of 2.20.1 ([its report](reports/repository-audit-2026-12-01.md)) and five of its issues.

**Fixed: a Wake of the Ravager save put back in a slot went where the game doesn't look**, when the game folder had
a `cloud_saves` folder: the sequel's DOSBox mounts the game folder alone, so the restore, the named copies and the
quick saves' slot now use it too; and so does Shattered Lands on Dark Sun Recompiled, whose C: is the game folder
(DOSBox and DOSBox-X keep `cloud_saves` over it). Save files named in lower case are found in both games (Linux).

**Fixed: the Loader's figures for the sequel as its helper makes them**: the party tab's unarmed THAC0 counts Erdlu
Claw (#527); "Saves now" counts Life Drained, Heat Exhaustion and effect 88 (#523); a ranger's caster level takes
the Seeker's and Justifier's kit and the XP cap's most (#525); the acid log tells Free Action armour safe, as the
game keeps it, not CORRODED (#526). In Shattered Lands the gladiator's armour bonus shown counts the Chitinward
as the game does (#528).

**Fixed (the Loader's own):** a Linux memory write that went only partly through is finished; a quest snapshot
that fails to write keeps the last one; a start-copy cache entry with no stamp is rebuilt.

**Docs:** the upgrade checklist names `Named saves (Wake of the Ravager)`; the notes no longer say the games' files
are never changed (the roster's sound level, and the sequel's saves converted in place with backups); the
champions' bout needs Scar killed in the arena; the sequel's forty manual slots. **Playtest kit:** the start
scripts stop only the DOSBox and dice log they started.

## Pull request #522 ([merged 2026-12-01](https://github.com/daaki85/darksun-obsidian-edition/pull/522))

**Fixed: a damaged settings.json kept for mending** (closes #521; Codex's regression tests), both games: when the
Loader couldn't rename an unreadable `settings.json` aside, the next option change wrote just that change over it;
now that change stops with the file left as it was (`SettingsUnreadable`, as for a file held a moment). And with
backups up to `settings.json.bad-100` already there, the next was renamed over the hundredth; now it takes the first
free number.

## Pull request #520 ([merged 2026-12-01](https://github.com/daaki85/darksun-obsidian-edition/pull/520))

**Fixed: Put a save in a slot... for a Wake of the Ravager save** (closes #519; Codex's regression test): the Loader's
window asked only for a slot (1 to 10) and always put the save on page 1, from before the sequel's save window had
four pages; a named copy from page 3 slot 4 went to SAVE04.SAV, over page 1's. Both games now ask for a page and slot
(as 2-5), the named copy's own the default, so it goes back to SAVC04.SAV.

## Pull request #515 ([merged 2026-12-01](https://github.com/daaki85/darksun-obsidian-edition/pull/515))

Obsidian Edition 2.20.1 ([release notes](release-notes/v2.20.1.md)).

**Docs: the release made level** (this pull request, branch `claude/release-2-20-1`): the version is 2.20.1 in
`dsloader`, the patch notes and the front page; the release notes; the lines below for the pull requests that came
without one.

**Dev: the audit before 2.20.1** (#504, #506, Codex's #510; `reports/audit-2026-12-01-before-2-20-1.md`): a missing or
broken `ravager-talk-faces.zip` makes every face smaller as before #502 instead of failing the sequel's copy; the
bundle now holds picture chunks (`icons.encode`, the same 176 faces, 161 KB); the Chitinward mend reads every item
record, so a pre-#496 +2 piece in a bag is repointed too; test guards (unicorn/nasm skips, the drawn pictures'
objects 19900-19909 pinned); contributor docs in step.

**Fixed: a write to DOSBox-X's memory file cut short** (#514, closes #513; Codex's regression test): on Linux and macOS the
Loader writes the game's memory through DOSBox-X's memory file with `pwrite`, and took one call for the whole write; a
call that wrote only part of it left the rest unwritten with no error. `process._pwrite` now writes again for what is
left, and a call that writes nothing is an error the caller sees (a `ProcessError`). Both games.

**Fixed: the sequel's window options from the command line** (#511, closes #505; Codex's regression test from #508):
`play --ravager` and `launch --ravager` skipped `_game_dir`, the one place `--windowed`, `--fullscreen` and
`--window-scale` were saved before the start; both games now save them through `_remember()`.

**Fixed: attacks of opportunity** (#492, closes #488; tests from Codex's independent review of #437). **DSCLOG,
DSCLOG2:** with all 16 places of `AOO_PAIRS` taken, `AOO_MAY` strikes the blow and keeps no pair, where it refused the
seventeenth before; the blows a round still cap it. **Loader:** `aoo.Count` reads the threats again whenever the
mover changes, so a new mover no longer shows the last one's count. **Dev:** Unicorn tests of both helpers' eligibility
routines and a hover test.

**Changed: the Chitinward's icons** (#491, Codex's `codex/chitinward-icons`): jointed chitin shell armour, a thoracic
shield over two lower plates and paired arm and leg guards, green shine along the rims, both games; the items page's
six pictures rebuilt. **The greater set amber-bronze** (#496): the sequel's +2 set (Gamemaster Yiss) uses seven
amber-bronze shell shades, objects 19907-19909; a transferred +1 keeps 22740, 22742 and 22744 and stays green; older
saved +2 records are repointed when loaded. [Played in both games](playtest/logs/2026-11-30-chitinward-icons.md).

**Changed, then undone: Kael's talk face** (#490, reverted by #500): a painted 32x32 face for Kael in the sequel;
Daaki preferred the Loader's shrink, so every sequel talk face is the shrink again (until #502, below).

**Changed: Cilla redrawn** (#503, Codex's `codex/cilla-character-art`): a three-class painting (inventory-garments.zip),
replacing the one kept in #296, and a matching map and fight outfit instead of the bare figure (elf_outfit_layers.zip,
`classoutfits.CILLA_CLASSES`/`CILLA_ROLE`), both games; docs pictures, OUTFITS.md and a test of her 15 walk and 14 fight
frames.

**Changed: the sequel's talk faces touched up** (#502, Codex's `codex/sequel-talk-faces`): the Loader bundles
Daaki's accepted touch-ups (option B) of all 176 character PORTs, the shrink with a few feature pixels (3 to 27 a face against the shrink, Codex's count) changed
(eyes, nose shadow, mouth); PORTs 165 and 178 (a triangle, an emblem) keep the shrink, 68 and 116 lose their cycled
colour 1. [The review](playtest/logs/2026-11-30-portrait-touchups.md).

**Docs: the champions' dwarf trimmed** (#516; the user's ask). The people page's table names him plain "Dwarf", like the
other champions, and the paragraph about who he is goes; his stats stay in DEVELOPMENT-CONTENT.md.

**Docs: the champions' dwarf throughout** (#512; the user's ask). The people page says who the dwarf is (Krikor's
likeness, a 7th-level fighter, 35 HP, STR 19, DEX 18) and what is on his body afterwards; the items page lists him
among the bone scale set's and the Bone Helm's carriers.

**Changed: a dwarf among the champions, and the Tohr-kreen throws a chatkcha** (#509; the user's asks). A seventh
champion, a dwarf in Krikor's likeness (his figure; made a 7th-level fighter as the elf is, 35 HP, STR 19 and DEX 18), takes the
metal great axe in full bone scale and a bone helm; the half-giant wields a metal great sword in its place. The
Tohr-kreen carries the game's plain obsidian chatkcha in its missile slot beside Kreenfang (held), thrown twice
a round as every thri-kreen's; each champion's gear is on its body afterwards. Shattered Lands' alone (the bout
is its story). **Docs:** the people page's champions table, the items, features and content pages, the patch
notes.

**Changed: the human portraits repainted** (#495). The human man's and woman's inventory and creation paintings, all
eight classes, are whole new figures in the style of the other races' (Codex's roster, branch
`codex/human-whole-figure-roster`), faces and hair too: the first fittings were outfits drawn over the stock
figure, keeping its face. Both games. **Dev:** `inventoryart` keeps no stock head any more (its `HEAD` box and
`--repaint-head` are gone, the user's call). **Docs:** the outfits page's human paintings and text, the
class-outfits notes.

