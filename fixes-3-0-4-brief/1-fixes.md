# Fixes for Obsidian Edition 3.0.4: scripts, Loader, text and docs

Brief for Codex, 29 December 2026. Daaki wants you to **make** these fixes this time, not only report them.

Dark Sun Obsidian Edition is a fan mod of two DOS role-playing games, *Dark Sun: Shattered Lands* (1993, "SL") and *Wake of the Ravager* (1994, "Wake"). Daaki owns the project. Eight long playtests on 28 December left the faults below. 3.0.4 holds **fixes only**: no new features, and no changes to rules, balance or what a quest is meant to pay.

This brief covers the Python Loader, the games' quest scripts and talk as the mod mends them, our own maps, and the manual. Faults that need the mod's DOS helper or a patch to the game's program are in the second brief, `2-program-fixes.md`. If a fix here turns out to need one of those, stop, write down the cause you found, and leave it for that brief.

## Where everything is

- Everything here is on the `pr-assets` branch of `daaki85/darksun-obsidian-edition`, folder `fixes-3-0-4-brief/`:
  `git fetch origin pr-assets && git show FETCH_HEAD:fixes-3-0-4-brief/1-fixes.md`
- `pictures/` and `saves/` in that folder are named below. The saves come from Dark Sun Recompiled. To use one, put it in the game's folder as `SAVQ10.SAV` and load it from the game's LOAD window.
- The game files come only from Daaki's private repository `daaki85/darksun-installation-files`. Never commit them, or anything taken out of them, to a public repository.

## How to work

1. **Start from `origin/claude/release-3-0-4`** (1a837d7bf when this was written; fetch it again, it moves). It already holds the playtests' finished fixes, so look there first: if a fault below is already mended, skip it and say so.
2. **One branch and one pull request a fix**, `codex/<what-it-is>`, aimed at `claude/release-3-0-4`. The small items of one part may share a pull request. **Don't merge.** Daaki approves each one, then Claude joins them.
3. Read `CLAUDE.md` and `AGENTS.md`. Before a play in the game, read the startup procedure in `playtest/PLAYTESTING.md`.
4. **Find the cause before you change anything.** Below, "known" means read in the code or seen in play, and "guess" means nobody has checked.
5. Write a test that fails before the fix and passes after it. Then see the fix in the game, on the case that failed, with a picture on the pull request (Recompiled's wide view, 1920x1080, if you can run it). If you couldn't play it, say so plainly.
6. **Look at the other game too.** If it has the same fault, mend both.
7. Any line a player reads follows `obsidian-edition/grey-isles/WRITING-STYLE.md`. Read it in full, run each line through its whole checklist, and say in the pull request which checks ran.
8. Add a short line to `CHANGELOG.md`. Before each push that touches the Loader, run `obsidian-edition/tests/test_start_files.py` on both games' real files, as `CLAUDE.md` says.

## Part 1: do these first, in this order

### 1. Wake, and the same check in SL: the difficulty, volumes and menu switches fall back after a quick save

A game set to Balanced comes back as Easy after F5 and a load. New games are already mended.

- **Known.** The roster file `CHARSAVE.GFF` keeps these settings in its `PREF` chunk, number 100. Only the game's own SAVE window writes it, and every load reads it. F5 and the autosaves leave it out.
- **A draft exists: take it over.** Branch `claude/quick-save-preferences`, commit c5169304f, one commit on this base, Loader only (`quicksave.py`, `ravlog.py`, `sfxvolume.py`). After a quick save or autosave it copies the settings from the running game into the roster. Push your version to a `codex/` branch.
- **Missing.** Unit tests (`test_quicksave.py`, `test_ravquicksave.py`, `test_sfxvolume.py`), the whole test suite, a changelog line, and play in both games: change the difficulty and a volume, F5, F9; then the same with an autosave.
- **Done when** both games keep all of these settings, a save that fails leaves the roster as it was, and other characters in the roster are untouched.

### 2. Both games: S in a shop sells things a quest needs

In Wake, S offers the Stone Pick just bought, which the Sorrows need (`s-key-offers-the-stone-pick.png`).

- **Known.** `dsloader/sell.py`, `plain_gear()`. An item record's first word is its object number, negated (608 is stored as -608). Keep a list of quest things for each game and leave them out of the sale. The two games' numbers mean different things, so Wake's list must be set for Wake in `dsloader/ravlog.py`, as its other values are.
- **Wake**, things its scripts ask for: 628 (Stone Pick), 608, 841, 30050.
- **SL**, found by reading the scripts, not played: 1093 Silk Talisman, 1094 Nagi's Talisman, 1381 and 1382 pick, 1605 Talisman Venom, 30035 Golden Pendant, 30039 Wyvern Hook, 30050 A'poss's Heart, 30101 Nagi's Journal, 30102 Striker, 30107 Elder's Bowl, 30108 Bellows, 30109 Metal Rod. Look at three more before you decide: 1107 Necklace (script 15), 1508 Ring (scripts 124, 180), 1510 Ring (script 85).
- Plain gear that scripts also name (1012 to 1031, 1184 to 1190: swords, armour, clubs) must still sell. Those uses are mostly gifts and swaps.
- Check the mod's own items and the Grey Isles and Draj quests for things S would sell.

### 3. SL: Legcrusher can shut the party out of the arena

After a win and a rest, Kurzak calls for the next fight. If the party dawdles, Legcrusher comes to fetch it. Once in two tries he stopped in the gate's doorway (1608,520) with the party just inside the pens (1592,552). Every click past him said NO PATH FROM HERE, and about 40 seconds later the alarm fight began. Picture: `f5-legcrusher-in-the-doorway.png`.

- Cause not found. Kurzak's call is script 136, his talk script 141. `dsloader/kurzak.py` and `kurzakdoor.py` already change that scene, and `stuckwalk.py` frees people whose walk stopped.
- To see it: win a fight, rest, wait near the gate until he comes. `playtest/saves/pens-after-arena` and `legcrusher-fountain-user` are near it.
- **Done when** the party can always get by, he still fetches them, and a party that truly ignores the call still gets the alarm.

### 4. Wake: El's temple can pay its 125,000 XP twice

- **Known, by reading.** Script 245 at 6C2h pays when 433, 434, 467, 432 and 6 are all more than 900 away. Two places call it: script 245 at 6BBh, as a fight ends, and script 246 at 74Fh, as El dies. It keeps no mark that it has paid.
- **Guess.** It measures from big number 39, while the tests nearby use 37, the leader. If 39 always reads as "not there", El's death pays while the yuan-ti are still alive.
- **Trap.** An earlier try lost the reward altogether. In a death's script the dying one still counts as near, which may be why. The mod's own changes sit close by in `ravscripts.py`: `yuan_ti_xp` (758h) and `deserters_after_victory` (762h).
- **Done when** it pays exactly once in each of these: El killed first, the yuan-ti first, and a second visit. Also check a save made before the fix.

### 5. Wake: Oberhan's key opens his east door from only one small spot

Templars' offices, the door by square 107,8. The key works only with the leader right at the door and the pointer about 100 dots above the door's ring at 1920x1080. Elsewhere nothing happens, and a click a little to the side drops the key behind the wall. Pictures: `key-behind-the-wall.png`, `oberhans-door-open.png`.

- Cause not found. The words THE DOOR WON'T OPEN are not in Wake's scripts, so the look comes from the program.
- Guess: the door stands edge-on, and using an item picks a different thing under the pointer than the eye does. Fayina's key may be the same fault.
- A mend in the script or the Loader is welcome: the key used on the door from any square beside it should open it. Saves near it: `playtest/saves/ravager-offices-chest`, `ravager-templar-offices`.

### 6. Wake: the second meeting with Verini waits for a click

Verini temple. Show Nortemus the scroll from the statue. After "You follow Nortemus to the meeting hall." the hall stands still, with no box, until the floor is clicked. Then everything runs on. Two tries of two, waited 70 and 45 seconds. Script 211, cause not found.

- **Done when** the meeting starts by itself, once, and a click during it does no harm.

## Part 2: small faults whose place is known

| # | Game | What the player sees | What is known |
|---|---|---|---|
| 7 | Wake | The journal and talk log call Prosser "Winter" | `speakers.py:161` gives script 227 to Winter alone, but both speak in it: "Winter / Prosser" |
| 8 | Wake | A seller is "The Alliance trader" from the first day, which gives away that Tasarla is a spy | `speakers.py:77`, face 33. Use a plain name that keeps the secret |
| 9 | Wake | The bald man in the overheard scene is "Kalaobuta" | His face is 10052, hers is 10057. She speaks under his face in script 301 before her fight, so tell the lines apart (`speakers.py:158`) |
| 10 | Wake | Reyhan's goodbye is said by "the head digger" | `speakers.py:152`, face 24, scripts 140 and 280 |
| 11 | Wake | "-1 moonlight" and "under the open sky" inside the templars' offices and the skeletons' house in Tyr | `TYR_BUILDINGS` in `ravlog.py` |
| 12 | Wake | Prismatic Sphere is told as "Prismatic Wall" in the combat log | The sphere (spell 109) uses the wall's own crossing code, so its layers arrive as spell 100. Say Sphere when the lasting area under the creature belongs to 109. `dicelog.py`, `ravlog.py` |
| 13 | Both | T can put things in the pack of a member who is Gone (status 8) | `STATUS_GONE` in `loot.py:35`; for Wake `RAV_DEAD_STATUS` in `ravlog.py:718` |
| 14 | SL | Coins taken with T stay in the pack as a "Ceramic Piece" until clicked (`f2-coins-as-thing.png`) | `coins()` in `loot.py:45` should put them in the purse. Why it missed this one isn't known |
| 15 | Wake | Alt gives no ring and no name to Reyhan, Sirah, Aleka, Kimindi, Slobogan and the Gaunt's miner (`alt-reyhan-no-name.png`) | They are scenery things, not creatures. See `labels.py`. If the names are drawn by the helper, leave it for brief 2 |
| 16 | Wake | Script 99 at 702h plays two moving effects and then acts on "the one noted last", which can have become somebody else | Only read, never seen to go wrong. Act first and play the effects after, as `claude/noted-creatures` does in SL |
| 17 | SL | "Mirlon sent me" at the pens' main gate gets the arena's answer, "You got here fast!..." | With Mirlon along |
| 18 | SL | The stalker's pen finds its cracks and button again after the button is pressed | |
| 19 | SL | The haunted cell's door (pens, 1408,856) says it is shut while it stands open (`f1-door-open-still-locked.png`) | |
| 20 | SL | A Skull Elder says "Is there nothing more you would ask?" twice in one box (`f8-line-twice.png`) | After asking for the staff, then "Thank you for sharing your wisdom." |
| 21 | SL | The obelisk in the Fields of Draj shows a gem before one is put in, and an empty hole after (`f13-*.png`, save `fields-obelisk-gem-in-pack.SAV`) | The gem isn't lost: flag 348 is set, so only the picture is the wrong way round. Script 83 handles the gems |
| 22 | SL | Tanelyv, the temple's guardian, is "chaotic evil" on the look page | The sheet is a shadow's. Real shadows that share it must stay evil |

**Talk with slips still in it (Wake).** Many were mended already, so check `ravscripts.py` first, and look for each fault in the script itself.
- "I'm pretty sure she's her quarters in the northern wing." (Verini guard: in her quarters)
- "I can only help you if have a specific task in mind" (Tasarla: you have)
- "Where am I suppose to get snake eggs?" (Notaku: supposed)
- "the monster dissipates" (no capital, no full stop)
- "I'll meet you back At the village." (Firegazer)
- Spaces missing: "It is magical.I don't have" (Dariya), "so keep sharp.Enough talk." (Snaggle), "but only for food.Two have risen" and "I'm sorry.Let's not dwell" (Jestris), "but not fawning.Let me just finish" (Paviss)
- "Shandra gives Devouring Brain to Mindflayer" is the wrong way round.
- Matthias puts Aleka's office "west" of the entry hall. It is east.
- The Trader says the thieves' way is "beneath a table in the back room". It is inside the big chest in the one room.
- Bloodletter's book leaves a quote open on page 5.

**Combat log and boxes (Wake).**
- Loot taken with T is written twice, "takes" and "receives".
- Names say only the kind: "Fruit" for an orange, "Key", "Scroll".
- Nothing is written for a defeat, or for one thing sold with SELL.
- A chest's trap is only "takes 18 from Magic Missile".
- With the full dice log on, a script's effect and the Elder Brain's jar are "?", and the rocks of the cave-ins are "Trash".
- One creature has two names: "Mindflayer" and "Mind Flayer", "Int.Devourer" and "Int. Devourer".
- "Leave the underdark?" has a small letter.
- After a change of race on the creation screen, the log's line about age names the character made before.
- S says NOTHING TO SELL over a pack with ten gems. Keep the gems unsold, but let the words be true.
- The Cosmic Scepter's note says "its magic answers a command word". It is for the runes at the gates.

**Manual.**
- `FIRST-EVENING.md:58` says somebody at 0 hit points wakes when the fight is won. It leaves out bleeding, which is on by default since 3.0.2.
- `PLAYING-WITH-THE-MOD.md` tells of the spell icon at the top right of an item's page for scrolls only. A fruit is eaten the same way.
- Follow the documentation rules in `obsidian-edition/DEVELOPMENT.md`: short, plain, no new sections.

## Part 3: cause not known. Look, and mend only what is clear

Give each a fair look. If you find the cause and the mend is small and safe, make it. If not, write what you ruled out. Don't guess a fix.

**Shattered Lands**
- 23\. Clicks among a web's squares after a fight are ignored without a word (save `fields-web-before-north-gate.SAV`). Webs hold nobody after a fight since 3.0.1 (`area_holds_*`), so look first at way-finding and at squares left marked as taken.
- 24\. Color Spray thrown at a foe seven squares off: spell and turn gone, nobody hit, no line. At five squares it works. Seen once.
- 25\. Tab and Enter while stuck in Entangle: "Ulf can't move, and Slig is out of reach", though a sling can shoot. A click with the attack pointer does shoot. The hint "To shoot, right-click to the attack pointer" is missing there.
- 26\. Talking to a Skull Elder or Ssovan opens with their numbers in a talk window (`f10-ssovan-numbers-window.png`). Toonuu and Maris don't do it.
- 27\. The first look at a member's psionic page in USE is wrong, but only right after the program starts and a save is loaded, three of three (`f11-*.png`, save `nazca-lines-ulf-leads.SAV`: press U, click T'Sharr).
- 28\. Old One-Eye runs back and asks "Keep in sight..." again and again, nine times on one walk.
- 29\. The party wasn't drawn for one text box in the healing chamber, once in five tries (`party-not-drawn-once.jpg`).

**Wake**
- 30\. The loading picture comes up at half size on loads across regions (`loading-picture-small.png`).
- 31\. Creation: the new THAC0 is drawn over the old number (`thaco-over-old-number.png`), and stray letters stand beside the spell window (`stray-letters-beside-spell-window.png`).
- 32\. Inventory: a yellow scrap "er" stays at the window's left edge while Ulf holds Promere's Hammer (`W1-er-scrap.png`, save `underdark-hammer-taken.SAV`: wield the hammer, open the inventory, click another portrait). Guess: the end of the long name "Promere hammer".
- 33\. Dead skeleton warriors, laboratory guards and arena giants lie on flat green patches (`C1-green-bodies.png`). Giant skeletons leave a man in green (`giant-skeleton-leaves-a-mans-body.png`).
- 34\. Tab and Enter on a foe with no free square beside it send the member about 25 squares round. "can't reach" comes after the turn is spent.
- 35\. At the dark hole, and when Arslan reads the note, the story's words stand under the last speaker's face (`hole-text-with-frangels-face.png`).
- 36\. "NO LINE OF SIGHT" to Gargal at the Sorrows' entrance from three sides, though he is in plain view.
- 37\. After a load, animations are off again, whatever was set before. Item 1 may mend this, so look after it.
- 38\. In the Alliance, a walk click on the stairs' steps does nothing. Only the one square at their foot works (save `rested-in-alliance.SAV`).
- 39\. Four different keys are all called "Key", and a wrong one at a door is refused without a word (save `underdark-brain-door-open.SAV`).

**Both games**
- 40\. Entering an area, the new map shows in full color, goes dark red, then fades in, about a second in all (`arrival-flash.jpg`, seen in Draj, two of two). Seen in Recompiled only, so compare with DOSBox and the original first. Possible place, not checked: Recompiled's picture before the first flip on a new map (its `docs/SHATTERED-LANDS-WIDE.md`, "a new map fades in first").

Some of 23 to 40 may lie in Dark Sun Recompiled (`daaki85/darksun-recompiled`). A fix there starts from its `main` and aims its pull request at `main`. Don't merge it.

## Leave these alone

- Finished or being finished by Claude: Crumble, the range of Channel Stench, Symbol of Pain and Symbol of Persuasion; the names MIND BLANK WIZARD and PROTECTION FROM EVIL 10; "from spell -980" in the log; every leftover of the Grey Isles; Draj's sick wizards and the old pens' guard; the psurlons in House Gazit.
- Left as the original has them: Talo's walk, the Maze's tapestry with two ways out, the pyramid's cabinet, what Dagolar says when Goburnix lags behind, "Blind One lies!", the healing chamber.
- A rule, so Daaki's choice: Aid's extra hit points, XP for a confused or fallen member.
- New art, new features, and anything in the second brief.

## When you report

One table: item number, what the cause was, pull request, how you tested it, whether you saw it in the game, and which games you checked. Then the items you left, each with what you found out. Sign *Codex*.
