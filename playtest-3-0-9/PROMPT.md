Please play the finished build of the next release of two role-playing games, and tell me what breaks. Don't fix anything.

This goes on from your fourth round on Dark Sun Obsidian Edition and Dark Sun Recompiled. Thank you: the faults you found are fixed in this build. It is version 3.0.9 and 0.3.9 alpha, and it goes out after your play, so tell me at once about anything that should stop it. I own both projects and both games.

**One build for the whole job**

- daaki85/darksun-obsidian-edition, commit 512a008bc8cbe2b4b0fa98e4cac1f3dceca19d42
- daaki85/darksun-recompiled, commit d04e760f57b8a7423f1945825fa9b47903e7bfbf

Stay on these two commits to the end, even if something newer comes out. They fit together: we built them and started both games. The games come only from my private daaki85/darksun-installation-files. Never put game files anywhere public. Pictures and saves are fine.

In the mod's repository run `git fetch origin pr-assets` and take the folders `playtest-3-0-9/`, `playtest-3-0-8/` and `playtest-3-0-5/saves/` out of FETCH_HEAD. Read `playtest-3-0-9/README.md` first. It has the build steps, what is new, ways to set up each test, and what is known already.

If you can't get the games running, stop and tell me what is missing. Don't replace the play with unit tests or code reading.

**How to spend the time**

About four hours in all. The parts stand in order of the worst loss, so go through them in order.

- Play each fight once, except where a part says more. If it drags on, weaken the foes or heal the party with the playtest tools and say so in the report. Never save over a save you still need.
- Jump to a place when the walk there isn't what you are testing.
- Repeat something only to see a fault a second time.
- If one part takes more than about an hour, write down where you stopped and go on to the next.

**Part 1. Wake of the Ravager's last battle and the ending**

In 3.0.8 the program closed when the Tarrasque died, so nobody could finish the game there. Your save from round 3 stands at the west gate.

- Kill the Tarrasque three times: with a plain weapon, with a spell or a power, and with Shandra's backstab as in your report. Use different characters and come at it from different sides, and have HD-2D on for at least one of the three. Each time its death scene must play on the wide map at a pace you can follow, with the screen shaking at its last roar and nothing wrong on the map around it, the experience must be paid and the fight must go on.
- Once, go on from there to the end: win the fight, lay down the four artifacts, watch the ending film and the credits, start the program again and load a save.
- Meet Kovar in the Crypt, ask for thanks, and read his replies. Two were blank. Then fight beside him with a Greater Earth Elemental there. The combat log must stay and Tab must go on finding foes.
- Watch the breaking of the Elder Brain's tank twice, in the normal wide view and with HD-2D on. It must play on the wide map, slowly enough to follow, and the story must go on after it. The end of it with HD-2D on matters most, because we last saw that on an earlier build.

**Part 2. An update with the old version beside it, and saves**

The worst thing this release could do is lose somebody's saves, options, Journal or maps. Play as a player who has 3.0.8 and 0.3.8 and now gets the new version. The README says how to lay the folders out.

- Before the update, change some options, write a few Journal entries, name a save, make a small map and save a game in each of the two games.
- Start the new version and choose to copy. Is everything there? Does each save load and play on?
- Do it again from a fresh copy and choose **Start fresh**. The old folder must be untouched, nothing copied, and the question must not come back. Then delete `carried-over.txt` and start again: the question must return, and copying must work, with nothing you made in the new version lost.
- Do it once with two old versions, and once with **Old version**. Close the question with its cross and with Esc, too.
- Load five older saves of each game on this build, from different places. Save, load again and compare the party, its items and its quests.

**Part 3. Psionic picks that were skipped**

Leave a level-up with psionic picks unused. In both original games they were lost. Now the window comes back at the next load with the picks that are left.

- In both games: skip two, save, load, take one, skip one, save, load, take the last. After that it must never ask again.
- Two members with skipped picks at once. A member who is dead at the load. A ranger with a species enemy still to choose in the same party.
- A load in a place where a talk or a fight starts at once. Two saves, one with picks left and one without, loaded one after the other.
- A Mind Warrior, who gets one pick a level and starts with 9 in Shattered Lands and 13 in Wake.

**Part 4. The HD-2D view against the normal view, both games**

This is a new option of the Recompiled program, off at first. Walls, trees and tents stand up in 3D and F7 changes the angle. The games must play the same with it. Play about half an hour in each game, and compare every doubt with the normal view.

- With the option off, nothing may be different and F7 must do what it did before.
- Turn it on. The first start cuts the maps and shows its progress. Does it finish, and does the second start go fast? Stop it once in the middle and start again.
- Walk through towns, indoor rooms, caves and open desert, by day and by night, in all five angles. Look for people hidden behind walls with no way to see them, holes, floating or missing things, black areas and clicks that land on the wrong square.
- Play one whole fight in each game: Tab, the ring round the foe, the squares in reach, arrows, spells with an area, and somebody falling. Talk, open doors, loot, shop, rest at a fire, open every page (inventory, Use, Journal, world map, overhead map) and come back.
- Save with the view on, load with it off, and the other way round. Change the window's size, go to full screen and back.
- Raised things, such as hanging banners, trees and roofs, came apart or stood too high until yesterday. Look at many of them, in every angle.
- In Wake, watch for a figure drawn as one solid orange shape with nothing in front of it. We saw it once, just after a load and a press of F7, and couldn't make it come back. If you meet it, keep the picture and write down what you did just before.
- Write down the frames a second you get in both views, if you can.

**Part 5. The other changes, both games**

- Stereo sound and an underground echo are new, and both are on at first. Attacks, screams and spells come from their side of the picture and are quieter farther away. Music, talk, doors and menus stay in the middle. Sounds echo in caves, mines, tunnels and sewers, and not outdoors or in houses. Play one fight outdoors with the party at the left edge of the picture, and one underground, such as the sewers in Shattered Lands and the volcano in Wake. Play one of them with HD-2D on. Then do it with **Stereo sound** off, and with **Underground echo** off, on the Options tab. You can measure it from a recording if you can't hear it; the README says how. No sound may be lost, cut short, crackle or go on for good, and a fight must not run slower.
- A bow shot with the pointer at the screen's edge, and with the map held by the wheel. In 3.0.8 a fight could stand still for good on it. Play one fight with several archers.
- After a rest and after a wait at a fire, the pointer must be the walk arrow and time must go on.
- F6 stops and starts the animations, in both games.
- A psionicist's Flesh Armor: the power check's roll now sets it, from AC 9 to AC 2. Check the log's roll against the sheet and the foes' attacks.
- Thieves: Juggling from level 3 catches a dart, chatkcha, sling stone or thrown dagger once a round. Close-quarter Fighting from level 6 gives +2 to hit under a roof. Five kits differ: Assassin, Shinobi, Ghetto Fighter, Military Scout and Swashbuckler. The README lists how.
- A new game of Shattered Lands: Gerakis starts with a double spear and its weapon spec. Thornwall is called Spellthorn now and is a double spear +1, and Alagorn tells a new story of it. An old save that has it keeps a bone polearm +1 under the new name, and there must never be two. Cross to Wake with it once.
- Bags open in about 0.2 seconds again. Open a few in both games, one of them full.
- Five small faults that your review of the manual found. A new thri-kreen fighter in Shattered Lands starts with the weapon you choose and the chatkcha. After **NO KIT** on the creation screen you can still pick a kit. A right-click on Turn Undead in Wake describes Turn Undead. A Scholar's Acid Arrow in Wake is 1 worse to hit. A thief with a second class gets the CON bonus on the tenth hit die.
- Start each game about ten times while the computer is busy with something else. The sound card check could stop a start with "DSP Detect Fail".
- The five faults of your fourth round (mod 2097, 2100 and 2101, Recompiled 562 and 563): try each one again with your own steps.

**Part 6. What was left of round 4**

- Four of the six lines you didn't see: a robe's, a spell scroll's in Shattered Lands, the Loader's when something couldn't be made, and the combat log's after **Build both** with only one game's folder there. The README has a way to each.
- A fight with a party of four slow members (dwarves and halflings) against fast foes, in both games.
- Haste until it ends, in Wake.
- The double spear's extra attack when its second target dies after the swing is chosen and before it lands.
- A magic necklace lying alone on the ground: does it shine?
- Wake: leave the inventory, Use, the character sheet, a shop, the world map, the Journal, the calendar and the Keys page each in every way, and take a step after each one.

**How to report**

- After each part, put a short report in `playtest-3-0-9/reports/part-N/` on the pr-assets branch, with your pictures and saves, and send me three or four lines at once. Then go on to the next part without waiting for me. Don't force-push that branch.
- Open one issue for each new fault, in the repository it belongs to: what the player sees, the steps, how often you saw it, the game, a picture, and a save from just before. See it twice first, and check the README's list of known things and the open issues. If the original game does it too, say so.
- A lost save, a lost item, a crash or a story that can't go on: open that issue at once, start its title with "URGENT" and tell me before you play on.
- Write down both commits in every report and issue. Keep guesses about the cause out, or call them guesses.
- Open no pull requests and push to no branch but pr-assets. End each issue and report with "Played by Codex".

When you stop, send me one last summary: first whether anything should hold the release, then the worst finds with links, then what you didn't reach.
