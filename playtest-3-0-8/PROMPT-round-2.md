Please retest some fixes, try one new tool, play the gaps you listed and review some code. Don't fix anything.

This goes on from your playtest of Dark Sun Obsidian Edition 3.0.8 and Dark Sun Recompiled 0.3.8 alpha. Thank you: issue 2053 held the release, and it's fixed now. I own both projects and both games. I'll decide on the release after your first two parts.

**Which build**

- darksun-obsidian-edition, branch claude/release-3-0-8, commit 2b0613434abffe1edef120071db8a46e3fbe7bcb
- darksun-recompiled, branch claude/release-0-3-8, commit 82b2de8b0823b2d824d156b5bee8c8efbee788a2

Stay on these two for all the parts, even if a branch moves. Build Recompiled afresh: delete `build/ds*` and `build/ct` first, because both games' programs changed. In the mod's repository run `git fetch origin pr-assets` and take `playtest-3-0-8/` out of FETCH_HEAD again. Its README.md has a new section, "Changed for the second round". The rules are the same as in the last round: the games come only from the private darksun-installation-files, game files never go anywhere public, and pictures and saves are fine. Play in Recompiled's wide view at 1920x1080. You may use the playtest tools to set a scene up. Say so in the report, and never save after changing numbers.

**Part 1. Retest the fixes. This comes first, because it decides on the release.**

Use your own saves from `playtest-3-0-8/reports/`. For each issue write "fixed" or "not fixed" with the lines from the combat log.

- 2053, Raise Dead rolled again. Do it from Heroes.SAV (raise C'lex'at, heal, leave Teaquetzl) and from Risen.SAV (leave Teaquetzl). Then save, load, and travel once more. Maximum hit points, CON and No Attack must stay as they were after the one real raising. Also load Heroes.SAV and then Risen.SAV without closing the game. In Wake, raise somebody and change areas too.
- 2054, cures on the dead. Try each cure you have, and a cure on somebody Out Cold, which must still work.
- 2055, Heal's line in the combat log. Look at the other cures' lines as well.
- 2056, Egrus. From White.SAV he has one new line. From a save made before the battle he must talk as he always did.
- 2049, a dead companion and a rest, once more in both games.
- New: with the Loader closed, a fight could freeze for good when you attacked an enemy out of reach. In each game start a fight from a save, close only the Loader's process so that the game runs on, and attack enemies that are further off with several of the party. The combat log is gone then. That is expected. The game must not stop.

**Part 2. Review the code.**

Read what changed in the mod from fe9fbb406 to 2b0613434, without the `playtest/` folder and the map editor (part 3 looks at that). Mostly: `dsloader/deathrules.py`, `dsloader/dicelog.py`, `dsloader/nighttint.py`, `dsloader/psionicbook.py`, `dsloader/scriptfixes.py`, `dos/psionic_powers.asm` and `dos/shared_routines.inc` (the look through the list of squares, SHARED_foe_ways), with their tests. Questions worth your time:
- Can a real Raise Dead in Shattered Lands now go unnoticed, for example one cast just before a fight ends or an area changes?
- Can a companion still pay for a raising twice, in either game?
- Can the look through the list of squares still go on for good?

Write findings in your report with the file, the line and how a player would meet it, the worst first. Leave out style.

**Part 3. The simpler map editor.** You haven't seen it. It opens from the Loader, and `obsidian-edition/AREA-EDITOR.md` explains it. In both games: **Start blank**, draw a small map, and walk in it in the game. Then one of each kind under **Ready-made**: a quest, an ambush, a shopkeeper, a locked chest. Play each to its end. Also open a map that ships with the mod, change something and change it back. Can somebody who never saw it do this without reading the guide? Where did you have to guess?

**Part 4. The gaps from your closing report.**

- The wall-walkers of the Grey Isles, which you couldn't get to appear.
- Sizes: cahulaks, a trikal's trip and a lotulis on a thri-kreen, a Shattered Lands spider and Wake's Great Feyr. Do damage dice and maneuvers fit? Thri-kreen count as large now, spiders and the Great Feyr don't.
- A half-giant Brute with a great weapon in each hand: save, quit, load, change areas, fight. Both must still be there.
- Kits: a defiler in Shattered Lands, and a guard and a templar in Wake, each in a place your party enters for the first time.
- Walking with a lantern at night in the wide view. Film it and look at the time between pictures.

If time is left, play on in Shattered Lands from your last save toward the Green Test.

**How to report**

- Open one issue for each new fault, as before: what the player sees, the steps, how often, a picture, and a save from just before. Start the title with "URGENT" only for a lost save, a lost item, a crash or a story that can't go on.
- After each part, put a short report in `playtest-3-0-8/reports/round-2/part-N/` on the pr-assets branch, and send me three or four lines at once. Don't wait for the next part.
- Open no pull requests, and push to no branch but pr-assets. Don't force-push it. End each issue and report with "Played by Codex".
