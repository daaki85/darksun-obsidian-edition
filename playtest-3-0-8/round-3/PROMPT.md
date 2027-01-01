Please play the parts of two role-playing games that nobody has played yet, and tell me what breaks. Don't fix anything.

This goes on from your two rounds on Dark Sun Obsidian Edition 3.0.8 and Dark Sun Recompiled 0.3.8 alpha. Thank you: both are released now, with your finds fixed. I own both projects and both games.

**One build for the whole job**

- daaki85/darksun-obsidian-edition, commit 9142b96edb0ef7319c7cbf22e4dd8628fd0becc8
- daaki85/darksun-recompiled, commit b84f96eee7227eeaa1a3189d1caf814d263c91a6

This is the released version plus the new writing from your review. Stay on these two commits to the end, even if something newer comes out. Build once, and don't look for updates between parts. The games come only from my private daaki85/darksun-installation-files. Never put game files anywhere public. Pictures and saves are fine.

In the mod's repository run `git fetch origin pr-assets` and take the folders `playtest-3-0-8/` and `writing-review-3-0-8/` out of FETCH_HEAD. Read `playtest-3-0-8/round-3/README.md` first. It has the build steps, the saves, the way through both endings and what is known already. The set-up and the wide view tools are in `playtest-3-0-8/README.md`, as before.

If you can't get the games running, stop and tell me what is missing. Don't replace the play with unit tests or code reading.

**How to spend the time**

Your last big round took about eight hours. This one should take about four. How hard the fights are is settled, so:

- Play each fight once. If you lose or it drags on, weaken the foes or heal the party with the playtest tools and go on. Say so in the report, and never save over a save you still need.
- Jump to a place when the walk there isn't what you are testing.
- Repeat something only to see a fault a second time.
- If one part takes more than about an hour, write down where you stopped and go on to the next.

**Part 1. Wake of the Ravager, from Kovar to the ending**

Start from `before-crypt.SAV` and jump to Kovar in the Crypt, as the README says. Free him and let him come along. Go on through the Crypt and the King's House to the Temple of the Cosmos, win the last fight, lay down the four artifacts, and watch the ending film and the credits to the end. Then start the program again and load a save. There is a save for each stage, in case you get stuck.

Look for: a story step that doesn't come, an item that is gone, a fight that never ends, a black film, a save that won't load afterward. Save and load once in the Crypt and once in the Cosmos. Watch the ending film three times from `ending-three-placed.SAV`, because it was black now and then on an older build.

**Part 2. Shattered Lands, the last battle and the victory scene**

Start from `before-last-battle.SAV`. Use the genie's bottle and fight Draj's army to the end. Watch the whole victory scene and the credits. Then walk round Teaquetzl, talk to the people there, save, quit, start again and load that save. Then travel on once, to see that the game goes on after the ending.

**Part 3. Raise Dead at awkward moments, and paralysis in Wake**

Only tests have checked these. In both games cast Raise Dead on a dead companion and, as fast as you can:

- leave the area at once (`Heroes.SAV` at Teaquetzl's south gate is a good place),
- save and load at once,
- in a fight, cast it just before the last enemy falls.

Do each twice in each game. Each raising must be rolled once, in the log. It takes one point of CON and the hit points that go with it once, and the raised one can't attack or cast until a rest or Heal. Write down the maximum hit points and CON before, right after, and after one more trip. A second loss, or no roll at all, is what I'm looking for.

Then, in Wake, let something paralyze a party member, as in your issue 2065, and do it three times. The combat log must give one duration, and it must match how long the member really stands still.

**Part 4. The new lines**

`round-3/new-lines.md` lists 96 new lines with the place of each. We saw four of them in the game. See as many of the others as you can in about an hour. Set the scene up with jumps and story flags. Take them in this order:

1. the talks and replies of the Grey Isles and Draj, above all the ones that appear only after something happened (numbers 1.1, 2.3, 3.2, 3.8, 4.1, 4.2 and 4.8),
2. the Journal's lines in both games,
3. the people of both games (numbers that begin with 5),
4. items, spells, and the Loader's messages.

For each line: does it come at the right moment, does it fit in its box, is the speaker right, and does the reply under it still make sense? Also try the talk a second time, and with another choice. Mark each line "seen" or "not seen". Don't mark a line as seen from the files.

**Part 5. Windows and animations that nobody has opened or watched**

Do these in both games where both have them. Open each window, press every button, and leave it every way you can: Done, Esc, its own key, a click outside. Film the clicks with `wide/film.sh`.

- The game menu (Esc): every button in its three columns, on the map and in a fight.
- A level-up with a spell to pick, one with a psionic power, and a ranger's species enemy window. Leave each once without picking.
- The world map: travel to a place and arrive. Waiting at a fire. The overhead map (M).
- A shop: buy, sell with S, say no to the offer, and leave with an item still on the pointer.
- A chest and a body: take all with T, with a full pack too.
- A druid's Shapeshift into each form: walk and fight in it, then change back.
- Shattered Lands: the silt skimmer's ride in the Grey Isles, both ways.
- Shattered Lands, the eight creatures drawn new for the Grey Isles (three silt horrors, silt spawn, razorwing, wall-walker, wood golem, obsidian golem): watch each one stand, walk, strike and fall. In your last round you saw only parts of that.
- Both games: figures that move while they stand, in a town, for two minutes by day and two by night. F6 stops them and starts them again.

**How to report**

- After each part, put a short report in `playtest-3-0-8/reports/round-3/part-N/` on the pr-assets branch, with your pictures and saves, and send me three or four lines at once. Then go on to the next part without waiting for me. Don't force-push that branch.
- Open one issue for each new fault, in the repository it belongs to: what the player sees, the steps, how often you saw it, the game, a picture, and a save from just before. See it twice first, and check the README's list of known things and the open issues. If the original game does it too, say so.
- A lost save, a lost item, a crash or a story that can't go on: open that issue at once and start its title with "URGENT".
- Write down both commits in every report and issue. Keep guesses about the cause out, or call them guesses.
- Open no pull requests and push to no branch but pr-assets. End each issue and report with "Played by Codex".

When you stop, send me one last summary: the worst finds with links first, then what you didn't reach.
