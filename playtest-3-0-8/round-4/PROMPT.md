Please play what has changed in two role-playing games since their last release, then the things your last round didn't reach, and tell me what breaks. Don't fix anything.

This goes on from your third round on Dark Sun Obsidian Edition 3.0.8 and Dark Sun Recompiled 0.3.8 alpha. Thank you: the faults you found are being mended now. I own both projects and both games.

**The build for parts 1 to 6**

- daaki85/darksun-obsidian-edition, commit e97bdc8092a3a337d99dc20d3323c854c93b3927
- daaki85/darksun-recompiled, commit e375c0d9e2c0693f34422890a3265676f117f546

Stay on these two commits for parts 1 to 6, even if something newer comes out. Only part 7 takes a newer build. The games come only from my private daaki85/darksun-installation-files. Never put game files anywhere public. Pictures and saves are fine.

In the mod's repository run `git fetch origin pr-assets` and take the folder `playtest-3-0-8/` out of FETCH_HEAD. Read `playtest-3-0-8/round-4/README.md` first. It has the build steps, what each change should do, ways to set up each test, and what is known already. The set-up and the wide view tools are in `playtest-3-0-8/README.md`, as before.

If you can't get the games running, stop and tell me what is missing. Don't replace the play with unit tests or code reading.

**How to spend the time**

About four hours in all. Parts 1 to 3 matter most.

- Play each fight once. If you lose or it drags on, weaken the foes or heal the party with the playtest tools and go on. Say so in the report, and never save over a save you still need.
- Jump to a place when the walk there isn't what you are testing.
- Repeat something only to see a fault a second time.
- If one part takes more than about 45 minutes, write down where you stopped and go on to the next.
- Leave out Wake's last battle and Kovar. They are being mended.

**Part 1. How far everybody moves in a fight, both games**

Creatures and the party now move as far in a round as the rulebooks say. That touches every old save and every fight, so look for a fight that breaks because of it.

- Load an old save in each game with a dwarf or halfling, a half-giant and a thri-kreen. Each one's turn must start with the right number in the fight's box: 6, 15 and 18. Save, load, and look again. The number must not change a second time.
- Play one whole fight in each game with a slow party against fast foes, without weakening them at first. Does everybody reach somebody? Does a turn ever hang? Do foes stand still out of reach?
- Put Wake's water elemental, fire elemental and a verini in front of the party. Nobody has played them. They should move 6, 12 and 15, and keep that number for the whole fight.
- Let a druid change shape in a fight and change back. The movement must go back to what it was. Do the same with a spell or item that speeds somebody up or slows them, until it ends.

**Part 2. The double spear and the lotulis, both games**

These two weapons used to feel like one. Play one fight with each in both games.

- The double spear with a weapon spec: count the attacks against one enemy, against two beside the wielder, and when the second one dies first. The extra attack must come only with a second enemy there.
- The twirl: an intelligent enemy gets -1 to hit and damage for that round and the next, once a fight. Try it on an animal too, and with two party members who both hold one.
- The lotulis with a weapon spec: AC 1 better against melee, and not against arrows.
- Foes who hold these weapons should get the same. Check the combat log's numbers against what happens, and read both weapons' item boxes.
- Change weapons in the middle of a fight, save and load after it, and look that no bonus stays behind.

**Part 3. Tend Wounds and spellbooks**

- Both games: a Rescuer (half-elf cleric and ranger, ranger level 6 or more) heals the wounded after a fight. Try a party with a Seeker and a Rescuer together, one with a dead member, one with nobody hurt, and a fight that ends because the foes run or the story stops it. Each healer must roll once, the dead must get nothing, and nobody may go over their maximum.
- Wake: a thief of level 21 and a Shinobi learn from spellbooks. Learn one, fail one, and try one that isn't on their list. Then save, load, and cast the new spell. Try a spell the thief knows already. Your worst finds here would be a book that vanishes without a roll, or a spell that is gone after loading.

**Part 4. Magic items that shine, from the map editor**

Make a small test map for each game, with a chest. Put in magic items with the new choices of shine: color and movement. Look at them in the chest, in the pack, on the ground and worn or held by a party member. Nobody has seen the new colors on armor in the game. In Shattered Lands also make a cloak, a wand, a necklace and a small flask magic, because those used to lie still. Put two items side by side that differ only in their shine: they must not blend. Save the map, close the editor, open it again, and see that your choices are still there.

**Part 5. The lines still to be seen**

`round-4/lines-left.md` has the 45 lines left from your last round, each with a way to it. Take the people first (numbers that begin with 1 to 5), then the Loader's and the combat log's messages, then the item and spell boxes. Does the line come at the right moment, does it fit in its box, is the speaker right, and does the reply after it make sense? Mark each one "seen" or "not seen". Don't mark a line as seen from the files.

**Part 6. What your window round didn't reach**

- A chest in both games and a body in Wake, with all four packs full. Nothing may vanish: what doesn't fit must still be there when you open it again. Then free some room and take it.
- Wake's world map: make a journey that arrives.
- Shattered Lands, the Grey Isles: the wall-walker walking in the open, the wood golem walking, striking and falling, and the obsidian golem and one silt horror falling with nothing in front of them.
- Leaving a window. For each of these try Done or Exit, Esc, its own key and a click outside, in both games: inventory, Use, the character sheet, a shop, the loot window, the world map, the Journal, the calendar, the Keys page, the level-up windows, and the Options and Saves windows of the game menu. After each, can the party walk, and is anything still on the pointer?

**Part 7. The newest build**

Now take the newest commits of both repositories' development branches (`obsidian-edition` and `main`) and build once more. The README has the three changes to look for and a short check that the two fit together. Play only those that are merged in both repositories, and skip the rest:

- Thieves: Juggling from level 3 catches a dart, chatkcha, sling stone or thrown dagger once a round. Close-quarter Fighting from level 6 gives +2 to hit under a roof. Five kits differ: Assassin, Shinobi, Ghetto Fighter, Military Scout and Swashbuckler. The pull request lists how.
- A new game of Shattered Lands: Gerakis starts with a double spear and its weapon spec. Thornwall is a double spear +1. An old save keeps what it has, and there must never be two of it.
- Mind Warrior: one power pick a level, and full PSP. A new one starts with 9 picks in Shattered Lands and 13 in Wake. In an old save the missing PSP comes back once.

Load two saves from parts 1 to 6 on this build too, one for each game, and play ten minutes from each.

If none of the three is ready, skip this part and say so.

**How to report**

- After each part, put a short report in `playtest-3-0-8/reports/round-4/part-N/` on the pr-assets branch, with your pictures and saves, and send me three or four lines at once. Then go on to the next part without waiting for me. Don't force-push that branch.
- Open one issue for each new fault, in the repository it belongs to: what the player sees, the steps, how often you saw it, the game, a picture, and a save from just before. See it twice first, and check the README's list of known things and the open issues. If the original game does it too, say so.
- A lost save, a lost item, a crash or a story that can't go on: open that issue at once and start its title with "URGENT".
- If a fight stands still for good on a bow shot, add your save, the log, whose shot it was and where the pointer was. We know of it and every extra case helps.
- Write down both commits in every report and issue. Keep guesses about the cause out, or call them guesses.
- Open no pull requests and push to no branch but pr-assets. End each issue and report with "Played by Codex".

When you stop, send me one last summary: the worst finds with links first, then what you didn't reach.
