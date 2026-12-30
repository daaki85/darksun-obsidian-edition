Please playtest two role-playing games for me and report what you find. Don't fix anything.

I run Dark Sun Obsidian Edition, a fan mod of two DOS games from the 1990s, Dark Sun: Shattered Lands and its sequel Wake of the Ravager. Dark Sun Recompiled runs both on modern computers. I own both projects and both games. We released Obsidian Edition 3.0.4 and Recompiled 0.3.4 alpha on December 29. Play those two releases as a player would.

**Start here**

1. You need three of my repositories, side by side: daaki85/darksun-obsidian-edition at tag v3.0.4, daaki85/darksun-recompiled at tag v0.3.4-alpha, and the private daaki85/darksun-installation-files. The games come only from the private one. Never put game files anywhere public. Pictures and saves are fine.
2. In the mod's repository run `git fetch origin pr-assets` and take the folder `playtest-3-0-4/` out of FETCH_HEAD. Its README.md has the setup, tools that play both games in the wide view, two saves and our list of known finds.
3. Read CLAUDE.md and AGENTS.md in both repositories, and the startup procedure in playtest/PLAYTESTING.md.

If you can't get the games running, stop and tell me what is missing. Don't replace the play with unit tests or code reading.

**What to play, in this order**

Part 1. What 3.0.4 changed and nobody has seen in play:
- Both games: the combat log when you sell with SELL, lose a fight, set off a chest's trap, cast Prismatic Sphere, or cast Color Spray or Fear and reach nobody. An archer who is held in place and still shoots. Aid cast twice, or together with Vampiric Touch. On Recompiled, the light of a bonfire and a candle at night.
- Wake: Rybochka's hold with her there. Sunray on the undead. Elemental Swarm by air, earth and fire clerics. A newly found key's name in the pack. House Gazit's psurlons fought with spells, on Hideous. El's temple fought to the end: it should pay its 125,000 experience once.
- DOSBox: the dark violet hood of an elf preserver and thief in a Wake fight and on Shattered Lands' creation screen.

Part 2. Shattered Lands, on from the save at the Nazca Lines: Teaquetzl and as far as you get. Take the Grey Isles and the City of Draj when the story opens them.

Part 3. Wake, on from the save in Tyr, with the Veiled Alliance's quests begun: Kovar, the pyramid and as far as you get.

Part 4. A new party in each game, with other classes than ours and a ranger in each. Refuse, threaten and pick the odd reply. Save, quit and load often.

**How to play**

- Use Recompiled's wide view at 1920x1080, unless a part says DOSBox. Try a fault in the other game too when it could have it.
- In parts 2 to 4 play fair: no raised hit points, weakened foes, edited items or jumps between areas. In part 1 you may use the playtest tools to set a scene up. Say so in the report.
- Look at the picture after each step. Report anything odd: a figure, a color, a word, a click that does nothing, a fight that is far too hard or too easy.
- See a fault twice from a save before you report it. Then check known/, the 3.0.4 part of CHANGELOG.md and the open issues, so that you don't report an old one. If you know that the original game does it too, say so.

**How to report**

- Open one issue for each fault, in the repository it belongs to: what the player sees, the steps, what should happen, how often you saw it, the game and the engine, a picture, and a save from just before. Leave guesses about the cause out, or call them guesses.
- A lost save, a lost item, a crash or a story that can't go on: open that issue at once and start its title with "URGENT".
- After each part, add a report to `playtest-3-0-4/reports/` on the pr-assets branch, with your pictures and saves: what you played, what worked, what you found, and what you did not reach. Then go on to the next part. Don't force-push that branch.
- Open no pull requests and push to no other branch. End each issue and report with "Played by Codex".

When you stop, send me a short summary, worst finds first, with links. Say plainly what you didn't play.
