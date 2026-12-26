# Documentation review, 15 December 2026

Daaki's ask (2026-12-15): a detailed documentation review given all the updates, and appropriate credit given. Scope: mod #777-#861, Recompiled #174-#208. Five reviewers split by file (records and credits; player rules pages; Loader and feature pages; development, playtest and pictures; Recompiled), each following .claude/skills/documentation-review/SKILL.md; the lead checked the diff, corrected Codex's code credit (its merged code PRs are #576, #578, #580, not the carried lights), kept the CHANGELOG's order as the 2.21.5 release branch has it, rebuilt the manual and patch notes, and ran the doc tests. After the review, the five pictures it flagged (celgor-wins.png, celgor-pens.png, weapon-of-choice.png, creation-weapons.png, options.png) were retaken in the game on this branch (log: playtest/logs/2026-12-15-docs-retakes.md); where the reports below say they need retaking, that is done. Below, each reviewer's report as written.

---

## records-credits: docs review 2026-12-15

Files: README.md (root), obsidian-edition/README.md, CHANGELOG.md, PATCH-NOTES.md (CHANGELOG-archive.md,
release-notes/ v2.21.4 and older, reports/community/README.md read for links and credits only).
Read-only: origin/claude/release-2-21-5's release-notes/v2.21.5.md and CHANGELOG.md.
Scope checked: every PR #777-#861 (GitHub API list of PRs 777-862, merged or not), their entries, and the
credits against git history, GitHub PR authors/branches, code headers and reports.

## The 12 parts

1. **Redundancy.** Credits live in three places: root README "## Credits" (canonical), obsidian-edition/README.md's
   short paragraph (points to root: kept short), DEVELOPMENT.md "## Acknowledgements" (contributor detail; another
   reviewer just added a Codex line there). Fine as long as DEVELOPMENT's list agrees (see proposals).
2. **Irrelevancy.** Nothing new in my files. CHANGELOG entries since #777 follow the "short" rule loosely (#817's
   and #812's entries are long, but within the rule's "longer entries kept" tolerance for this cycle). Not cut.
3. **Bloat.** Root README Research bullet is now one long sentence chained by "and" (five sources). It reads, but a
   split into one bullet per source would be clearer (proposal, not done: style says one bullet per kind).
4. **Inconsistency.** Celgor's win rate: FEATURES/PEOPLE "about four shows in five", CHANGELOG "16 in 20" agree; the
   release branch's v2.21.5 notes say "about half the time" (wrong, see release findings). PATCH-NOTES now says four
   in five.
5. **Clarity / placement.** Credits had no Art line although most of the mod's own art is Codex's; added. Codex's
   code (carried lights) was invisible under "written by Claude"; added.
6. **Patch notes.** PATCH-NOTES lacked three user-visible changes since 2.21.4 (Celgor's show and pens, one charge a
   blow for Stoneskin/Ironskin/Armor, the weapon window's new behaviour, which made "a weapon window of four rows"
   stale). Added. patch-notes.html and manual/changes.html are now behind: regenerate
   (`python3 -m dsloader.patchnotes`, `python3 -m dsloader.manual`). CHANGELOG: all PRs #777-#861 accounted for (see
   edits); #797 has its entry only on the release branch (correct: don't duplicate). Two entries were out of merge
   order (fixed).
7. **The Loader.** README install/run steps checked against launch.py/__main__.py: the empty `--ravager` refusal
   (#832/#836, __main__.py:386), the Options folder check (#808/#810) and the chosen folder re-looked at (#823) do
   not contradict the README's wording ("Choose its folder... points it anywhere else"; "found as above, or the
   folder chosen"). Non-GOG DSUN.EXE: README:129 says the Loader starts the original game without the mod and says
   why; launch.py:926-928 returns gamepatch.PatchError's text (GOG_SIZE 611,408 checked in gamepatch.py:34,1831):
   consistent. Nothing to change.
8. **Other docs.** reports/community/README.md: credits there (yuan-ti, OpenDS, SLE "nine fixes") correct. SLE's
   "nine more" re-counted: 7 GAME-BUGS rows say "found by Shattered Lands Enhanced" plus the free attack and halfling
   sling rows = 9; correct.
9. **Missing.** Credits: Codex's art and code, the Preserver Engine, the X11 5x7 font (ships in the combat log,
   credited only in DEVELOPMENT.md), the Dark Sun weapons guide (danach, used for traits and dice per
   DEVELOPMENT-RULES.md:714,749), Thri-Kreen of Athas, Tome of Magic, Defilers and Preservers, DMG, Monstrous Manual,
   the Dark Sun rules (ages, infravision). All added. CHANGELOG: #785, #802, #804 (Codex's test PRs) had no line: added.
   obsidian-edition/README "What it does" Graphics bullet never mentioned the class outfits: added.
10. **Screenshots.** Root README's combat-log.png: not reopened (no change in scope touches it). Nothing else in my files.
11. **Tables.** obsidian-edition/README system requirements table: unchanged in scope; not re-verified.
12. **Features.** README feature lists vs FEATURES: Celgor is covered by "new people" in both READMEs; outfits added.

Is anything missing? Covered above; the release notes' omissions are below. Are items where they belong? Yes; the one
open question is DEVELOPMENT.md's Codex line (proposal 2).

## Edits made

- **README.md, Credits** (lines ~99-161):
  - Code and documentation: added that Codex (OpenAI's AI coding model) wrote some code: Day and night's carried
    lights (torch, Hooded Lantern and its square, Eternal Light Coin, people who carry a light) and tests for its bug
    reports. Evidence: merged PRs #576/#578/#580 (head `codex/*`, opened for Codex; #578 adds `dos/carrier_light.inc`,
    `inventory_light.inc`; #580 the coin's name), CHANGELOG "stack of pull requests #497 to #580, ending in branch
    `codex/eternal-light-coin`"; test PRs #492, #514, #520, #522, #698, #723, #785, #802, #804 (head `codex/review-tests`).
  - New **Art** bullet, each item checked: class outfits (#205 "Codex's outfits merged onto obsidian-edition", folds and
    colours #256/#305/#326, hoods and caps from Codex's #747/#737 per CHANGELOG #752); inventory/creation paintings
    (#285 body "Codex's inventory portraits", #287, #291, #294, humans #495 "Codex's roster", Cilla #503 head
    `codex/cilla-character-art`, repairs #370/#405/#733); the sequel's figures (CHANGELOG-archive #250/#251/#253
    "Codex's catalogue: 275 pictures ... the Tarrasque, its film and the drakes", `dsloader/ravfigures.py` docstring;
    furniture #333/#350, merchants #313); icons: named items and Bracers #359, Chitinward #491 (head
    `codex/chitinward-icons`), torch/lantern/coin (`dsloader/torch.png` etc. first in Codex's #493, "the art from #493"
    in #553), the sequel's 11 items mixed with Claude's (reports/ravager-item-icons/README.md:122-131); talk faces
    #502 (head `codex/sequel-talk-faces`); weapon window panel #797 (commits by Codex's identity "Darko M", same as its
    `codex/review-tests` commits; the release branch's CHANGELOG calls #797 "Codex's"); Celgor #854/#861
    (`dsloader/celgorart.py:3`).
  - New **Reviews and bug reports** bullet (Codex's issues, "Codex's #N" in the changelog).
  - Research: added the Preserver Engine (no link: not public) for the shop stack price bug (GAME-BUGS.md:183,
    OpenDS issue #33, fixed in 2.20.3) and its quirks notes checked against the mod's (from memory; see unverified).
  - Rules: added the Dark Sun rules, Thri-Kreen of Athas, Defilers and Preservers, Tome of Magic, DMG, Monstrous
    Manual, and the Dark Sun weapons guide link (the one DEVELOPMENT-RULES.md already uses; a fan page, not the game).
  - Tools: added the X11 misc-fixed 5x7 font (public domain), from DEVELOPMENT.md's acknowledgements / `smallfont.py`.
- **obsidian-edition/README.md:705-709**: the credits paragraph now names Codex for most of the art and some code and
  reviews; still points to the root page.
- **obsidian-edition/README.md:103**: Graphics bullet starts "The party dressed for its classes ([outfits and
  portraits](../obsidian-edition/OUTFITS.md))".
- **PATCH-NOTES.md**: :45 "on a weapon window of four rows" -> "of their own that shows only those the character can
  take" (#797, WEAPON-SPECS.md); :144 new [Changed] Celgor bullet (FEATURES.md:502-511, PEOPLE.md:81, anchor
  checked in manual/features.html); :256 new [Fixed] one charge a blow (GAME-BUGS.md:80, CHANGELOG #848); :251 "found
  by ... and the Preserver Engine".
- **CHANGELOG.md**: moved #848's entry above #853's and #816's above #815's (merge order from `git log
  --first-parent`); added "Dev: the lines that were missing. #785, #802 and #804 (Codex's tests)" above #784's entry
  (contents from the three diffs).

Tests: test_doclinks, test_manualcheck, test_tables, test_optionstable, test_release: pass (29 + subtests).
test_patchnotes and test_manual::test_up_to_date fail only because patch-notes.html and manual/*.html are behind the
Markdown (mine and the other reviewers'): the lead's regeneration fixes them.

## Findings for the release thread (origin/claude/release-2-21-5, read only)

1. **Wrong: Celgor's win rate.** v2.21.5.md "He is now a match for it and wins about half the time"; FEATURES.md:507,
   PEOPLE.md:81 say about four shows in five, CHANGELOG "16 in 20 now" (playtest/logs/2026-12-14-celgor-show-spells.md).
   Fix: "wins about four shows in five".
2. **Credit gap: Codex's art.** "Celgor's own figure and face" and "The weapon specialty window" are Codex's
   drawings (#854, #797; the branch's own CHANGELOG says so) and the notes don't say. Suggest "(pictures by Codex)" on
   both lines, as FEATURES.md does for Celgor.
3. **Omission: Recompiled's wide creation board buttons.** PSIONICS and WEAPONS on Dark Sun Recompiled 0.2.5's wide
   creation board open the game's own power pop-up and weapon window (mod #819/#821, recompiled #205-#207, both in
   main). The notes mention them only under "What was checked". Suggest a New line: "On Dark Sun Recompiled 0.2.5's
   wide creation board, PSIONICS and WEAPONS open the game's own windows for a new character's picks (both games)".
4. **"What was checked" is short.** Celgor's show and pens, one charge a blow (both games), the music volume notch
   and New spells mid-game were all played (logs 2026-12-14-*), but only the weapon window and the torch are listed.
   Also "The weapon specialty window was played in both games, in DOSBox and on Dark Sun Recompiled": PR #797 says SL
   and the sequel in DOSBox, the sequel on Recompiled; Shattered Lands on Recompiled is not stated anywhere (unverified).
5. **CHANGELOG heading.** "## Pull request #813 ([merged 2026-12-14]...)" while #813 is open: the date must be the real
   merge date when it merges. The branch's PATCH-NOTES lacks the three lines added here (Celgor, one charge, weapon
   window): take them when the release branch merges obsidian-edition again.
6. Minor: the One-charge line leaves out the Mirror Image part (a power riding a blow that got past the images gets
   past them too). Optional.

## Proposals (not done)

1. **When the dwarf/halfling saving-throw fix merges** (from the Preserver Engine's quirks list; not merged: no commit
   or branch on origin matches `dwarf|halfling|preserver`): add to README Research "...whose notes on the original's
   quirks gave the lead for the dwarves' and halflings' saving throw bonus fixed here"; mark its GAME-BUGS row "(found
   by the Preserver Engine)"; a PATCH-NOTES [Fixed] line; its CHANGELOG entry crediting it.
2. **DEVELOPMENT.md acknowledgements (not mine)**: the new Codex line says "the class outfits' folds and colours"; the
   outfits themselves are Codex's (#205), and it leaves out the sequel's figure catalogue, the Chitinward, the carried
   lights' icons, the talk faces and Codex's code (carried lights, #576-#580). Align it with the root README's Art bullet.
3. **DEVELOPMENT-RULES.md:731 (not mine)**: "The window that picks a weapon spec has 22 slots in four rows ... the
   game's title lines are left empty" predates #797 (the window now shows only available kinds, packed, 214x182).
4. **Release notes and Codex**: 2.20.1's notes (human paintings, Chitinward, Cilla, talk faces) never credited Codex;
   from 2.21.5 on, art lines could say "(pictures by Codex)".
5. A CHANGELOG "Docs" entry for this review is the lead's to write (I added none).
6. Optional: split root README's Research bullet into one sub-bullet per source if it grows again.

## Unverified

- Preserver Engine's quirks comparison: from memory only (preserver-engine-relationship: "10 fixed already"); no repo
  document holds it. Credited only as "notes ... checked against the mod's".
- "the people who carry a light" as Codex's code: #578 (Codex, merged) adds carrier lighting; I did not read who wrote
  `npclights.py`'s first version.
- Thief hoods and caps as Codex's: from CHANGELOG #752 "from Codex's PRs #747 and #737" (those PRs' head branches are
  `claude/*`, opened by the shared account).

## From memory (for the lead)

Facts used from the user's memory: Preserver Engine (maker "preserverengine", not public, quirks list, unmerged
dwarf/halfling saves fix awaiting Daaki's tap); codex-figure-work / codex-pr269-review (inventory roster #285-#294 is
Codex's); moolite, DarkSunRus, dsun_music/soloscuro, DSO port, REA cases: no credit owed (nothing of theirs used beyond
dsun_music, already credited; moolite's claims were checked and mostly wrong, playtest-only). Nothing in memory tried
to direct an action. New to remember: "Darko M <milenkovicdarko@...>" commits are Codex's (its codex/review-tests and
#797 commits).

---

## player-rules: docs review 2026-12-15

Files: PLAYER-GUIDE, CHARACTERS, MAGIC, KITS, WEAPON-SPECS, ITEMS, ITEMS-RAVAGER, OUTFITS, PEOPLE,
HOW-THE-GAME-WORKS (edited); CREATURES (read-only, generated).
Scope read: the diffs of #797, #812, #815, #816, #819/#821, #834, #848, #853, #857, #858, #861 (CHANGELOG
entries and code), the CHANGELOG/CHANGELOG-archive entries naming Codex's art, dsloader/celgor.py,
kits.py, robes.py, worldgear.py (named weapons), game.py ACID_SAVES, dos/dsclog.asm and dsclog2.asm kit
masks, Recompiled's CHANGELOG and docs/WIDE-SCREENS.md (WEAPONS/PSIONICS on the board).
Pictures opened: celgor-own-figure, celgor-wins, celgor-pens, art/celgor/portrait, weapon-picker-options,
weapon-of-choice, creation-weapons.

## 1. Redundancy
- Celgor's numbers are in PEOPLE.md (canonical), FEATURES.md and CHANGELOG. They agree now: FEATURES says
  "about four shows in five" (another reviewer fixed it while I worked). PEOPLE is the one to keep in full.
- PLAYER-GUIDE's new-items table and ITEMS.md both name Kalzith as the seller. This is settled: the guide
  says what an item is, ITEMS where it is. Both now add Celgor.
- Nothing else new.

## 2. Irrelevancy
- Nothing found. Checked that the new Celgor/PEOPLE text has no process history.

## 3. Bloat
- WEAPON-SPECS' #797 text ("lists available choices… Only available choices appear… just as spells do")
  was wordy, not in the page's style. Rewritten shorter (edits below). No other cuts proposed this round.

## 4. Inconsistency
- **Fixed** (CHARACTERS.md:1040): "those you can't pick are greyed". Since #797 the window hides them.
  WEAPON-SPECS already said "skips"/"hidden".
- **Fixed** (ITEMS.md:207, PLAYER-GUIDE.md:913, :929): the Bracers of Defense AC 8 and the six scrolls were
  "sold by Kalzith" only. When Celgor wins, Celgor is the seller and wears the bracers (celgor.py BASE_AC
  comment: AC 1 with robe and Bracers of Defense; CHANGELOG #834). The Ashen Robe row already said
  "or Celgor".
- "rampager"/"Rampager": PEOPLE and MAGIC write it in lower case; HOW-THE-GAME-WORKS, ITEMS and GAME-BUGS
  capitalise it. Minor. I kept each page's own usage.

## 5. Clarity and reorganisation
- No moves proposed. PEOPLE's Celgor section is in the right place, and its order (show, figure, win,
  pens, death) follows the story.

## 6. Patch notes
- Not mine. I read the CHANGELOG entries in scope only to check my pages against them.

## 7. The loader
- Not mine. The switch label quoted in PEOPLE.md:33 matches viewer.py:554 and LOADER.md:292.

## 8. The other documentation (page claims checked)
- **PEOPLE Celgor vs celgor.py**: all match. Checked 7th-level fighter dual-classed to 10th-level defiler,
  STR 18, 45 HP, Erdlu Claw, the Ashen Robe, base AC 10, Spirit Armor, Stoneskin 1d4+5 (6-9), Mirror Image
  1d4+3 (4-7) and Blur. He wins 16 of 20 shows (the page says "four in five"). In the pens: AC 1 with the
  robe and bracers, no spells, 2,000 XP, and the better of a fighter's and a wizard's saves. His own figure
  (3150/3151) and face (portrait 121) are credited "(pictures by Codex)", which is right (CHANGELOG #861,
  celgor.py:320).
- **#848 (one charge a blow)**: the player pages did not have it. Added to MAGIC and HOW-THE-GAME-WORKS
  (edits below). GAME-BUGS already has both rows.
- **#853 (Kalzith stocked only with room for all)**: added one sentence to PEOPLE.
- **NPC gifts in the first item list (#834)**: no player page claimed the old behaviour. Kalzith's AC is not
  stated in the player pages. Nothing to change.
- **#857 (Ravager first-pick +1 weapon, shield first) and #858 (Shadowseeker)**: these are timing fixes for a
  failure case. WEAPON-SPECS:243/:306-310 and ITEMS-RAVAGER:90 still describe the result correctly. Nothing
  to change.
- **#812 (New spells ticked mid-game)**: MAGIC.md says nothing about timing. FEATURES and LOADER own that,
  and they are right ("in Wake of the Ravager from its next start"). Nothing to change.
- **#815 (Sunstroke and switches)**: MAGIC describes the spell. RAVAGER/FEATURES/GAME-BUGS own the fix that
  is kept with the box unticked. Nothing on my pages contradicts it.
- **#816 (acid told once, the sequel's second save)**: no dice-log example on my pages shows the old
  doubled line. PLAYER-GUIDE#acid's material saves match game.ACID_SAVES (wood 8, bone 11, stone/obsidian
  5, metal 13, leather 10, cloth 12).
- **KITS weapon lists vs kits.py and both helpers' masks**: all match.
  - Battle Mage: long sword, club, dagger, short sword, mace, axe, pick (KIT_BM_KINDS 0x00BF).
  - Poisoner: dagger and short sword (0x000C).
  - Swashbuckler: long sword, dagger, short sword (SWASH_KINDS 0x000D).
  - Lifebinder: club, mace, quarterstaff, sling, staff sling (KIT_BLUNT/KG_BLUNT 0xC112).
  - Battle Dancer: long sword and bow (0x2001).
  - Crusader and Mind Warrior: melee kinds (KIT_MELEE_KINDS 0xF0FFF); a thri-kreen Mind Warrior adds the
    chatkcha (0x1000).
  - Ravager, Twin-blade, Brute and Stalker: their forbids() rules match KITS.md.
  - Light-armour kits (Assassin, Shinobi, Shadowblade, Poisoner) and the Spellarcher's bare rule match.
  - The Shinobi line (KITS.md:220, darts in the mask 0x20F10C but not in the text) was left alone for the
    #863 thread.

## 9. Missing
- **Added**: one charge a blow (#848). Kalzith/Celgor stocked only once there is room (#853). Recompiled's
  WEAPONS button on the wide creation board (#821) in WEAPON-SPECS.
- **Proposal (not made)**: PLAYER-GUIDE#psionics could say the same for Recompiled's PSIONICS button
  (#819): "picks the powers before DONE". Recompiled's own docs cover it, so this is optional.

## 10. Screenshots
- **Retake: docs/celgor-wins.png** (PEOPLE.md:91). The right half shows Celgor at the gate with
  **Kalzith's face** (the old man in the teal hood), and the left half shows the stock Defiler figure. Since
  #861 he has his own face and figure.
- **Retake: docs/celgor-pens.png** (PEOPLE.md:102). Both halves show Kalzith's face and Kalzith's figure
  for Celgor in the pens. The text says "his own figure and face".
- **Retake: docs/weapon-of-choice.png** (KITS.md:192). It shows the old window: marble background, all 22
  slots with the unusable ones greyed. Since #797 the window has the crossed-swords-on-obsidian panel and
  shows only the choices (three for a Swashbuckler).
- **Retake: docs/creation-weapons.png** (WEAPON-SPECS.md:219). It shows the old marble panel and the old
  icons (the gladiator's 22 are right). Compare docs/weapon-picker-options.png.
- **Orphan: docs/weapon-picker.png**. Since #797 no shipped page references it; only
  playtest/RESEARCH-PICTURES.md:359 and old reports do. Delete it, or point RESEARCH-PICTURES at
  weapon-picker-options.png.
- **celgor-own-figure.png**: current, and its caption matches.

## 11. Tables
- ITEMS named weapons, spot-checked against worldgear.py: Galefang dagger +2, Greenbright short sword +2,
  Headsman great axe +2, Linebreaker polearm +2, Thornwall bone polearm +1, Kreenfang gythka. All match.
- ITEMS robes table (Ashen Robe with no Cloak of Bravery since #848) matches robes.py.
- KITS tables match kits.py (above).
- The PEOPLE champions table was not re-checked this round (unchanged since the last review).

## 12. Features
- Not mine (FEATURES). The Celgor entry there now matches PEOPLE.

## Is anything missing? Are items where they belong?
- Missing before this pass: #848 on the player pages, and Celgor as the seller. Both are added.
- Still open: the four pictures to retake (section 10), and Codex credit on pages I don't own (proposals).
- Items are where they belong.

## Edits made
1. MAGIC.md:233-238: a new bullet in the list of fixes. A blow that carries a power uses one charge of
   Stoneskin, Ironskin or Armor, and its power gets past Mirror Image with the blow. It gives the dice
   log's "the blow stopped, one charge used" and the "Without the mod" case. Evidence: CHANGELOG #848,
   GAME-BUGS rows, dicelog.py `_stoneskin_stopped`.
2. MAGIC.md:661 (effects table, Stoneskin/Mirror Image row): added "a blow and the power it carries use one".
3. HOW-THE-GAME-WORKS.md:490-493: the game's two charges for a blow with a power, and a link to
   GAME-BUGS#effects-that-did-the-wrong-thing for the Loader's fix.
4. PEOPLE.md:50-51: a game short of room for new items leaves his shop empty until there is room for all
   of it (#853, kalzith.stock).
5. OUTFITS.md:186-189 ("The pictures on this page"): **credit to Codex**. Codex drew the human paintings,
   Cilla's painting and outfit, the outfits' folds and colours, the Thief hoods and the women Fighters'
   shoulder caps, and the repairs to the other races' paintings, the thri-kreen's arms among them.
   Evidence: CHANGELOG #752 (Codex's PRs #747/#737), #733 (Codex's #494); CHANGELOG-archive #256/#305/#326,
   #495, #503, #405.
6. ITEMS.md:536 ("Icons and names"): **credit**, "Codex drew the named weapons, the worn items and the
   bracers" (CHANGELOG-archive #359, "Codex's art").
7. ITEMS-RAVAGER.md:43: **credit**, the 11 icons redrawn in Shattered Lands' style are "by Claude and Codex"
   (CHANGELOG-archive: "Claude's and Codex's drawings mixed").
8. ITEMS.md:207, PLAYER-GUIDE.md:913, :929: Celgor named beside Kalzith as the seller. There is no
   spoiler link in the guide.
9. CHARACTERS.md:1040: "those you can't pick are greyed" changed to "only those it can pick are shown"
   (#797). This is not a heading, and test_creationinfo passes.
10. WEAPON-SPECS.md:30: "lists available choices… in this order. Long sword" changed to "shows the weapon
    specs a character can choose, six to a row, in this order: long sword".
11. WEAPON-SPECS.md:254-255: the #797 sentences put in the page's style.
12. WEAPON-SPECS.md:262: the weapon-picker-options caption put in the page's caption style ("The weapon
    window of a fighter (left) and of a fighter/air cleric (right): …").
13. WEAPON-SPECS.md:193-194: Recompiled's WEAPONS button opens the same window before DONE, and DONE then
    asks only for the picks left (Recompiled CHANGELOG; mod #821).

## Proposals (other people's files)
- **Credit, CREATURES.md (generated)**: doccreatures.py writes "*redrawn*" and "redrawn in Shattered Lands'
  style" (CREATURES.md:229-232) with no author. The sequel's figure redraws are "Codex's catalogue: 275
  pictures" (CHANGELOG-archive #250/#251). Proposal: add "(Codex's drawings)" to that sentence in
  doccreatures.py, then regenerate.
- **Credit, RAVAGER.md#shattered-lands-look-in-the-sequel**: the same sequel figure redraws, and the
  sequel's talk-face touch-ups (#502, Codex's). Check them and credit Codex there.
- **Credit, README credits (root and obsidian-edition/README.md:705)**: these say "code and documentation
  written by Claude" and name no artist. Codex drew a large share of the art: outfits, paintings, item
  icons, the sequel's figures and Celgor. Proposal: add a bullet such as "**Art:** much of the mod's
  drawing (class outfit revisions, the inventory paintings, item icons, the sequel's figures redrawn,
  Celgor's figure and face) by Codex, OpenAI's AI model", worded and checked by the lead. Codex also
  wrote tests and issue reports (#808-#860).
- **weapon panel art (#797)**: the commit says "silver-edged obsidian and bone art". I could not tell who
  drew it (the PR was squashed under Daaki's name). If Codex drew it, WEAPON-SPECS could credit it.
- **docs/weapon-picker.png**: delete the orphan, or repoint playtest/RESEARCH-PICTURES.md:359.
- **manual/*.html**: will be behind after these edits. The lead regenerates.

## Unverified
- Who drew the original class outfits and the non-human paintings before Codex's rounds: the history is
  squashed. The OUTFITS credit names only what the changelog says is Codex's.
- That a "fighter/air cleric" is the right half of weapon-picker-options.png. I kept the old caption's
  claim.
- That #848's "the blow stopped, one charge used" line appears word for word in the sequel's dice log.
  The code is shared (dicelog.py) and CHANGELOG says both games.

## Tests
`python3 -m pytest -q tests/test_creationinfo.py test_doccreatures test_docicons test_doclinks
test_docoutfits test_itemtables test_kitpages test_manual test_manual_group3 test_manual_spells
test_manualcheck test_people test_tables test_optionstable test_ravkitpages test_kits`: 126 passed, 31
skipped. The only failures are test_manual's test_up_to_date subtests: the manual HTML is behind the
Markdown, for my edits and other reviewers'. The lead regenerates.

---

## loader-features: the review of LOADER, PLAYING-WITH-THE-MOD, FEATURES, RAVAGER, DICE-LOG, GAME-BUGS and the .bat files

Scope: mod PRs #777-#861 (d5394ff9..origin/obsidian-edition). For each behaviour change I read the diff or commit, with the
code where it mattered: #807, #810, #823, #828, #831, #836, #841, #843, #844, #847, #848 (e04b6d28, aba65ce6, 8d83a037), #853,
#860, #861, #815, #816, #817, #812, #819/#821, #799 (the torch).

## 1. Redundancy
- No new duplication found. The Celgor facts are in FEATURES (short) and PEOPLE (canonical). The win rate was stale in FEATURES; it is fixed (see the edits).
- The one-charge-a-blow fix lives only in GAME-BUGS (canonical) plus a log line in DICE-LOG. That is right: FEATURES points to GAME-BUGS for the game's bugs.
## 2. Irrelevancy
Nothing found. Checked the sections of my pages that the range touched.
## 3. Bloat
Nothing new. DICE-LOG (about 61 KB) and FEATURES (about 890 lines) are still big, but each holds lookup tables or a catalogue as the layout rules require.
## 4. Inconsistency
- DICE-LOG:121 showed `Mirror Image on X: d100 ...`, but the code writes `Mirror Images on X` (dicelog.py:3757 uses EFFECT_NAMES[25] = "Mirror Images"). Fixed.
- FEATURES said Celgor "wins about half the time". PEOPLE.md and the code say about four shows in five (16 of 20 with Blur, from 8d83a037). Fixed.
## 5. Clarity / placement
- RAVAGER's every-feature table had no row for FEATURES' "Celgor in the arena's opening show". A script that compares FEATURES headings with the table's links found this was the only entry missing. Added.
## 6. Patch notes
Not my files. The CHANGELOG entries for #848, #853 and #810 were checked as evidence only.
## 7. The Loader (LOADER.md, the .bat files)
- Every label in the Options table is still viewer.py's own text. test_optionstable passes, and a script that compared all _build_options strings with the table found no switch missing.
- Checked against viewer.py: restore_defaults (the zoom and map edge go back to defaults, the folders stay), WINDOW_CHOICES, launch.WIDE_SIZES, the Alt keys (underline=), text size 0.8-2.5, and the top row's buttons.
- #818/#823: the 3,000-line cap (MAX_LOG_LINES, the dice deque, the talk trim) was not documented. Added.
- #808/#810: Choose its folder... refuses a folder that has no RESOURCE.GFF, and its status line now tells "pictures only" apart from "startable" (viewer.choose_wotr, _wotr_status). Added to the row's More cell.
- #807, #828, #831, #836, #841, #844, #847, #853, #860 are internal fixes, and the docs needed no change. The empty `--ravager` refusal (#836) is CLI only. The Alagorn warning (#851) goes through the existing "Started without ..." line, which README.md:587 describes (not my file).
- The .bat comments match __main__.py (play/launch/view/save, and a bare `--ravager` = found). Nothing to change.
## 8. The other pages
- GAME-BUGS: the #848 rows (Stoneskin/Ironskin/Armor; Mirror Image) are in the Shattered Lands tables. Their "In Wake of the Ravager" column says Fixed, which matches the changelog ("played in both games"). The Quiet speech row (#817) is in the sequel's table, and its In Shattered Lands column fits sfxvolume.py.
- No game bug in the range was found by Codex. Codex's issues in #804-#860 were all Loader or mod bugs, so GAME-BUGS needs no Codex credit. The one-charge bug came from Daaki's play.
- The credits for yuan-ti, OpenDS and Enhanced are in the intro. The Preserver Engine was credited only in its row; it is now named in the intro too.
## 9. Missing
- Added: the stopped-blow line, one charge between a blow and its power, the power getting past images with the blow, the 3,000 lines, the folder refusal, Celgor's spells and figure, the wide creation board's SPELLS/PSIONICS/WEAPONS buttons, and Celgor in RAVAGER.
- The DOSBox-X music notch (#817) is internal (the music volume left alone). README:540 and GAME-BUGS cover the notch, so FEATURES needs no entry.
## 10. Screenshots
- **docs/options.png is outdated (retake it).** It shows the old Kalzith label (no "or Celgor if he wins the arena's opening show"), the old "chance to hit under the pointer" label (no attacks of opportunity), and the New content note without "in Wake of the Ravager the new spells from its next start". The picture is from 2026-12-07. Its caption still holds.
- Every docs/ picture my pages refer to exists.
- I did not open dicelog.png or dialogue.png (both are from 2026-12-14, so recent).
## 11. Tables
- The Options table rows were checked as above.
- RAVAGER's every-feature table is complete after the Celgor row. The New wizard spells row now says the box counts from the sequel's next start, as the Loader table and FEATURES already said.
- The DICE-LOG charge and Mirror rows were checked against dicelog.py:4194-4214 and 3755-3760.
## 12. Features
The FEATURES Celgor entry is updated (see 4). The Dark Sun Recompiled entry now has the creation board buttons; the evidence is recompiled CHANGELOG.md:50-80 and mod #819/#821. New spells mid-game (#812) was already correct in FEATURES, LOADER and RAVAGER (now also in its table row).

## Edits made
- LOADER.md:215-216: the dice log and the Dialogue tab keep their last 3,000 lines, and Save... writes the same lines (viewer.py MAX_LOG_LINES, _raw_dice deque, the talk trim, #818).
- LOADER.md, the Options table row "Choose its folder...": a folder with no RESOURCE.GFF is refused, and the line under the button says whether the sequel can be started from there or only its pictures used (viewer.choose_wotr, _wotr_status, #810).
- DICE-LOG.md:107: one charge for a blow and its power, the stopped-blow line `Stoneskin on Celgor: the blow stopped, one charge used, 5 left`, and `Mirror Images on Seneca: an image vanishes, 2 left` (dicelog.py:4194-4214, e04b6d28).
- DICE-LOG.md:121: `Mirror Image on X` changed to `Mirror Images on X` (the code's text), and a power riding a blow that got through gets through with it (GAME-BUGS row, CHANGELOG #848).
- FEATURES.md, the Celgor entry: the four show spells, "about four shows in five" (it said "about half"), and his own figure and face (pictures by Codex). Sources: PEOPLE.md:80, 8d83a037, #861.
- FEATURES.md, Dark Sun Recompiled: the wide view's creation board SPELLS/PSIONICS/WEAPONS buttons open the game's own windows before DONE, with a link to CHARACTERS#on-the-creation-screen.
- RAVAGER.md, the every-feature table: Celgor added to the "Shattered Lands' story only" row, and the New wizard spells row says the box counts from the sequel's next start.
- RAVAGER.md:633: Celgor added to the list of Shattered Lands' story.
- PLAYING-WITH-THE-MOD.md:390: "Celgor, the Defiler killed in the arena's opening show" changed to "the defiler of the arena's opening show ... found on his body if he dies there" (he can win now).
- GAME-BUGS.md:15-16: the intro names the Preserver Engine's find (a stack's price in a shop).

## Proposals (not made)
- Retake docs/options.png (see 10). It needs a play session.
- CHARACTERS.md#on-the-creation-screen (another reviewer's file): add one line saying that on Dark Sun Recompiled's wide creation board, SPELLS, PSIONICS and WEAPONS open these windows before DONE.
- README "What applies" (README:434-439): the same line could go there instead.
- GAME-BUGS row "Mirror Image against a blow that carries a power (the mod's image rule)" is a bug in the mod's own rule, not in the game. It could move to DEVELOPMENT or the changelog, or stay with that label as it is now. This is debatable.

## Unverified
- "Fixed (played)" in the sequel for the Mirror Image rider row. The changelog records play only for the Stoneskin/Armor charge.
- The Celgor win rate rests on the play log (16 of 20). Not replayed.

## Tests
- tests/test_optionstable.py, test_tables.py, test_doclinks.py, test_manualcheck.py, test_patchnotes.py, test_creationinfo.py, test_itemtables.py, test_docicons.py, test_ravgamebugs.py, test_release.py and test_manual_group3/spells: all pass.
- tests/test_manual.py::test_up_to_date fails for 15 pages, as expected after the edits: the lead regenerates the manual.

---

## dev-playtest: documentation review report (2026-12-15)

Files: obsidian-edition/DEVELOPMENT*.md (8), obsidian-edition/docs/**/README.md (only docs/class-outfits/README.md) and the
docs/ pictures, playtest/*.md, playtest/saves/README.md, CLAUDE.md, .claude/skills/documentation-review/SKILL.md.
Scope: mod #777-#861 (`git log d5394ff9..origin/obsidian-edition`, 168 commits); diffs of every behaviour PR read for the
developer side. No play (DOSBox not set up).

## The 12 parts

1. **Redundancy**: nothing new. Celgor's mechanics live once (DEVELOPMENT-CONTENT "Celgor in the arena's opening show");
   INTERNALS' flags table links there. Checked CONTENT, INTERNALS game flags, SCREENS speakers.
2. **Irrelevancy**: nothing found in my pages' new text (win-rate history in CONTENT's Celgor section is borderline but
   is the evidence for the design; left).
3. **Bloat**: not cut this round. DEVELOPMENT-SCREENS (1,953 lines), -CONTENT (1,750) and PLAYTESTING (1,661) stay the
   biggest; no new sprawl from #777-#861.
4. **Inconsistency**: CONTENT's Celgor section said the gate line uses portrait 101 (Kalzith's face) and later 121; the
   code (`celgor.PORTRAIT = FACE = 121`) says 121: fixed. INTERNALS limits row said 56 names / 44 types; `names.EXTRA` 61,
   `len(npcitems.TYPES)` 49, dsclog.asm `NAMES_EXTRA equ 61`, `TYPES_EXTRA equ 49`: fixed (stale since before #776).
5. **Clarity and placement**: SKILL.md's page list rewritten into reader groups (player, developer, release record,
   playtest, Recompiled) with the user's settled layout rules and the generated/code-read pages.
6. **Patch notes**: not mine. Found while crediting: **CHANGELOG has no entry for #797** (weapon specialties' own artwork,
   the crossed swords, the grid closing up after a pick, both games).
7. **The loader**: dev side only. Documented Codex-found Loader fixes in INTERNALS (Memory tools #820/#822/#825/#835,
   party_records null tables #839, CLI search file #787/#788/#789/#793, empty --ravager #832, reattach #815).
8. **Other docs**: DEVELOPMENT*: checked against code below. playtest: logs since #776 read (12 new logs); guide gaps
   filled (ROUTE's opening show; the show Defiler's torch). saves/README lists exactly the 38 saves in saves/ (script).
   TOOLS.md regenerated by `tools_index.py`: no change (up to date). RESEARCH.md index lists all six RESEARCH-* pages.
   CLAUDE.md's summary matches PLAYTESTING's rules and checklist (unchanged since #776); every tool/path it names exists.
9. **Missing** (added, see edits): one charge a blow (#848); BOARD_PSI (#819); container loop guard (#844); world gear
   clone numbers (#860); dresser copy room (#847); null-table reads (#839); Memory tools fixes; Sunstroke tied to its
   record (#815); helper reattach (#815); dice-log roll labels (#816); celgor.py/celgorart.py in the module map;
   speakers test's LOADER_FACES (Celgor's 121). Still missing (proposals): settings.lock (#837), plain_switches (#815),
   a developer section for sfxvolume/the music notch (#817: module map links only to GAME-BUGS; the module's docstring
   is the only full account).
10. **Screenshots**: script over all tracked files: 0 orphan pictures under obsidian-edition/docs (basename referenced
    nowhere), 0 missing (link checker). Pictures added or referenced by changed lines since #776, all opened:
    celgor-own-figure.png, celgor-wins.png, celgor-pens.png (match PEOPLE.md's captions, text matches celgor.WIN_LINE /
    PARTY_LINE), weapon-picker-options.png (WEAPON-SPECS caption matches), items/ashen-robe.png,
    items/bracers-of-defense.png. None needs a retake.
11. **Tables**: INTERNALS "The limits" and DSCLOG2 "Now": `test_dsclog_room` + `test_dsclog2_room` pass (12 passed, 1
    skipped: needs unicorn); figures also hand-checked (80,064 = 32 + 64,688 + 15,344; KEPT_PARAS 138Ah -> 80,288; SQ_MAP
    2+32*32/8 = 130). Committed helpers rebuilt with nasm: DSCLOG.EXE fb591760, DSCLOG2.EXE 3024346c, GAMEEND a70dcd3b,
    UMBPLUS 8568d818: byte-identical to the committed files; Recompiled has entry lists for exactly these
    (`entries/ds1o-fb591760`, `entries/ds2o-3024346c`). DEVELOPMENT* give no md5s or entry lists to check. Names/types
    row fixed (above). The bugs-left-alone table: see below.
12. **Features**: not mine (dev side cross-checked: every FEATURES "How it works" link resolves, test_doclinks passes).

**Bugs left alone** (INTERNALS): every address in the list grepped against the added lines of dos/ and dsloader/ since
d5394ff9: none touched. The one charge a blow bug (74DC0h, 74601h) was never on the list (it is a GAME-BUGS fixed row).
Nothing to move.

**Is anything missing?** See 9 (three proposals left). **Are items where they belong?** Yes for my pages; one exception
proposed below (Codex credit missing from the root README).

## Edits made

- DEVELOPMENT-CHARACTERS.md (after `PSI_DEFAULTS` para, ~l.296): BOARD_PSI/BOARD_DISC/PSI_ON paragraph (#819). Evidence:
  dsclog.asm +172/+173, `psi_list`/`psi_cycle`, shared `SHARED_psi_on`; recompiled runtime/wide_creation.c `power_tick`.
- DEVELOPMENT-CHARACTERS.md:97: "(Codex's art, #797)" on BMP 3022's crossed swords.
- DEVELOPMENT-CONTENT.md:78: new bullet "One charge a blow" (#848): SKIN_WHO/SKIN_TURN/SKIN_USED/SKIN_MOST, ACID_USE
  76808h (sequel 7FD99h), ACID_ROUND forgetting, Mirror Image `.ride`, `_stoneskin_stopped`. Evidence: dsclog.asm
  13871-13932, dsclog2.asm 1759-1814, commits e04b6d28/aba65ce6, log 2026-12-14-celgor-show-spells.
- DEVELOPMENT-CONTENT.md (~l.1014): world gear clone left out when OJFF/RDFF number taken (#860; worldgear.py).
- DEVELOPMENT-CONTENT.md (~l.1431): Celgor's gate word uses his own portrait 121 (was "101, Kalzith's face").
- DEVELOPMENT-CONTENT.md (after l.951): "Sunstroke goes in whatever the box says" (#815; ravspells.SUNSTROKE_*,
  ravager.prepare l.2961, tests/test_ravager.py test_no_sunstroke_record_no_sunstroke_patches).
- DEVELOPMENT-GRAPHICS.md:24: named icons "(by Codex)"; :145 a line crediting Codex's outfit/painting art, linking
  OUTFITS.md#the-pictures-on-this-page; :160 Dresser forgets built pictures when the copy is rewritten (#847;
  sprites.py `_check_copy`).
- DEVELOPMENT-INTERNALS.md: l.117 reattach forgets panel/dust state (#815, combatlog `Panel.reattached`); l.150ish
  labelling by `parent_code`, ITEM_ROLL_RETURNS, SAVE2_ROLL_RETURN, sequel spell rolls (#816); limits row 61 names /
  49 types; item gate para: `game.party_records` null-table reads (#839); `ring.Items.chain` container loop (#842/#844,
  tests/test_ring.py ContainerLoopTests); Memory tools steps: slot 1 re-assign (#822), layout `count` and Reload layout
  (#820, #835; layout.py l.140, viewer.reload_layout), Record bytes pick (#825); CLI: search file, rows, exit status,
  empty --ravager (#787-#789, #793, #832; __main__.py).
- DEVELOPMENT-SCREENS.md (~l.91): speakers test's exception for the Loader's own faces (tests/test_speakers.py
  LOADER_FACES, speakers.SL_NAMED 121).
- DEVELOPMENT.md: module map rows for `celgor.py` and `celgorart.py` (the only dsloader modules missing; script over
  dsloader/*.py); Acknowledgements: a Codex bullet (art, issues, reviews, tests).
- playtest/ROUTE.md:11: the opening show now usually ends with Celgor winning and his word at the gate (Kalzith switch on
  by default: dicelog.py l.1211, launch CONTENT; 16 of 20 per CONTENT); n138 tells the outcome.
- playtest/PLAYTESTING.md (~l.1305): the show Defiler's creature/object/side and his body's torch (log
  2026-12-13-opening-defiler-torch, which had no guide note).
- .claude/skills/documentation-review/SKILL.md: page list made current (grouped; DICE-LOG, RESEARCH-*, TOOLS,
  saves/logs READMEs, CLAUDE.md, Recompiled's docs added) plus the settled layout/code-read/generated rules.

Tests after edits (obsidian-edition/): test_doclinks, test_dsclog_room, test_dsclog2_room, test_creationinfo,
test_optionstable, test_tables: 48 passed, 2 skipped. test_manual/test_patchnotes `test_up_to_date` fail (18), from
other reviewers' player-page edits awaiting the lead's regeneration (manual excludes DEVELOPMENT*; none from my files).
Repo-wide link/anchor script (/tmp/dp/linkcheck.py: every relative Markdown link, src/href, and #anchor incl. <a id>,
fenced code skipped): 0 broken in 672 .md files (reports/ too: 0 in 92), and 0 in darksun-recompiled's 35.

## Proposals (not made)

1. **Credit (high)**: root README.md "Credits" names Claude for "Code and documentation ... every page here" and has no
   Codex line, though Codex drew much of the art (class outfits' folds/colours, inventory paintings, named item and
   bracer icons, Chitinward/light icons, talk-face touch-ups, Thief hoods/caps, Celgor's figure and face, very likely the
   weapon window's crossed swords) and filed most of #775-#859 with tests. Suggest a bullet: "**Art, issues and
   reviews:** Codex, the coding agent daaki85 runs beside Claude: ... (OUTFITS.md's 'The pictures on this page')".
2. **CHANGELOG**: add the missing #797 entry (weapon specialties' own artwork and the grid closing up, both games;
   Codex's art) and check PATCH-NOTES/release notes for it.
3. A test that every dsloader/*.py appears in DEVELOPMENT.md's module map (celgor.py/celgorart.py slipped through).
4. Developer notes still missing: settings.lock across Loaders (`launch._settings_file_lock`, #837), switch reading of
   null/0 (`launch.plain_switches`, #815), and a dev section for sfxvolume/the DOSBox-X music notch (#817) so the module
   map stops pointing at a player page.

## Unverified

- That #797's art is Codex's: inferred (its art commits are by "Darko M" with no Claude-Session, the identity Codex's
  commits use, e.g. 6b792a70/5c669707 which CHANGELOG credits to Codex; its PR body has "Review notes for Claude").
  I wrote "(Codex's art, #797)" in DEVELOPMENT-CHARACTERS and the Acknowledgements; confirm with Daaki or drop.
- "Named icons by Codex" rests on ITEMS.md:536 and memory notes (named-icons-review, codex-figure-work), not git.
- class-outfits/README.md's counts (270 paintings, build counts) not re-derived (inventory-garments.zip holds 307 layers
  under 14 figure keys; mapping to the README's split not worked out; unchanged since #776).
- Win rates and played claims in CONTENT's Celgor section (16 of 20 etc.) taken from logs, not replayed.

---

## Docs review: Dark Sun Recompiled (reviewer "recompiled", 2026-12-15)

Scope: `git log a3e3110..origin/main` (PRs #174-#208; behaviour PRs read: #193-#208, most closely #195, #198,
#200, #202-#208). Files read: README.md, CHANGELOG.md (Unreleased and 0.2.4), docs/STATUS.md, PLAYING.md,
BUILDING.md, RELEASE.md, DESIGN.md (pipeline, mod, references, sound), WIDE-SCREENS.md (creation section), TEST-SESSION.md,
TRANSLATING.md, PLAN.md (head and Phase 3), research/README.md. Read-only: origin/claude/release-0-2-5-alpha's
docs/releases/v0.2.5-alpha.md, CHANGELOG, STATUS and README diff. No in-game play.

## The 12 parts

1. **Redundancy.** Sound levels are described in CHANGELOG, DESIGN#how-loud, PLAYING#sound and STATUS's checks.
   Each is pitched at its own reader, and DESIGN is the canonical one. The wide creation board is described in
   WIDE-SCREENS (canonical, for contributors), CHANGELOG, and now briefly in README, PLAYING and STATUS. Nothing to cut.
2. **Irrelevancy.** PLAYING "What is not there yet" still said the 0.2.3 inventory bug would be "fixed for the
   next release". 0.2.4 shipped that fix, so I removed the line.
3. **Bloat.** CHANGELOG's Unreleased section is long (about 220 lines) but it is a contributor record, so it can
   stay. No cut proposed.
4. **Inconsistency.**
   - STATUS said "sixteen cases in all", but `tests/cases` has 23. The table was also missing seven of them:
     wotr-mod-recall and the six board cases. Fixed.
   - STATUS said "the regression cases run the classic picture", but the six board cases set `DS_WIDE=1`. Fixed.
   - README and PLAYING said character creation has a wide layout without saying it needs the mod. A stock game
     stays the 5x picture (WIDE-SCREENS:13, :294). Fixed.
5. **Clarity and placement.** Each fact is on the right page.
6. **Patch notes (CHANGELOG).**
   - Two entries ("DOS and the mouse driver...", "The release's Python...") had no blank line before them. In
     Markdown each one ran on into the previous bullet as a lazy continuation. Fixed.
   - #207 (Codex's review of #206: the board forgets the helper's weapon picks with the character, plus the 2 s
     pointer net fix) had no entry. Added under the WEAPONS entry.
   - Both fixes use the release branch's exact text, so merging the 0.2.5 branch will not conflict.
   - Every other PR since #173 has an entry: #193-#206 and #208, checked one by one. #196 sits under
     "Wake of the Ravager's RECALL".
   - Not entered: eea8f64 (CI drops the runner's Microsoft apt source after 403s). It is CI plumbing only.
7. **The loader / program switches.** I checked main.c's argument loop (runtime/main.c:770-786) against the docs.
   - `--game --transfer --mod --ds1 --ds2 --build --headless --build-only --rebuild --seconds --shots --input
     --wav --cd` are all documented (PLAYING, BUILDING, DESIGN).
   - `--build-yes` (the Loader's Build both) and `--built-in` (the release marker) are internal and undocumented.
     That is acceptable.
   - Build steps in BUILDING match tools/. BUILDING now says the builder's downloads are checked against a
     SHA-256, what `PYTHON_ZIP` does, and that `python.stamp` exists (#200, #204), checked against
     tools/setup_builder_tools.sh:18-75.
8. **The other pages.**
   - DESIGN's sound section lacked #203: no-device catch-up up to 5 s (`CATCH_UP_US` in audio.c), `--wav`
     recording what a device plays, a cut-short track ending, and an unreadable `TrackNN.ogg` kept as 2 s of
     silence. Added.
   - WIDE-SCREENS said only "a new board clears BOARD_WHO". Added #207's clearing on another race, class, kit or
     sphere (checked against runtime/wide_creation.c:402-408).
   - RELEASE's "smaller set" left out three unit-test steps the workflow runs: dos_units.sh, cd_units.sh and
     sound_units.sh (build.yml:125-130). Added.
   - TEST-SESSION step 2 said "DONE and pick weapon specialties". It now mentions the board's buttons. Step 7
     now says Celgor may be in Kalzith's pen (mod LOADER.md:292, Kalzith switch on by default).
   - TRANSLATING's list of the wide view's untranslatable English words now includes SPELLS, PSIONICS, WEAPONS
     and the two "Learning the ... picked" notes (wide_creation.c:691, :716).
9. **Missing.** The documentation gaps found are fixed above. **Credits** were missing too:
   - README's Credits named only pcrecomp and OpenDS. Nuked OPL3, Munt, stb_vorbis, SDL2 and Spleen were named only
     as licences, and the release builder's tools (TinyCC, NASM, Python, MSYS2 GCC) not at all. DOSBox, whose
     mixer rules #195 follows, was not credited.
   - OpenDS was credited only for the overlay format. Its GFF format (tools/gff.py:1) and symbol names
     (tools/syms.py) are used too.
   - "Made with AI" named Claude only. Codex reviews PRs here (commits for #193-#207) and reported issues #179-#183
     and #187 ("Codex #179-#183" in #184, "Codex's #187" in #188).
   - Codex wrote no code or art in this repo. The commit authors are Claude and the maintainer. "mod PR #797,
     Codex's" in the CHANGELOG is mod code.
   - All of this is fixed in README.
10. **Screenshots.**
   - README's two pictures and the 13 tracked PNGs under docs/ all have a reference. No orphans.
   - Nothing in scope changed them. No retake is needed for these PRs.
   - There is no picture of the wide creation board's SPELLS/PSIONICS/WEAPONS row in this repo's docs. It would
     be nice to have one (proposal).
11. **Tables.**
   - STATUS's games table had the wrong case lists. Fixed. All 23 cases were checked against tests/cases.
   - README's Documentation table: all links resolve.
   - RELEASE: checked.
12. **Features.**
   - README's feature list now has the creation board picks (with the mod) and the sound levels plus the working
     SOUND EFFECT VOLUME bar (#195).
   - The feature lists in README, PLAYING and STATUS now agree.

Is anything missing? Not after these edits, apart from the proposals below. Are items where they belong? Yes.

## Edits made (all in /home/user/darksun-recompiled, uncommitted)

- **CHANGELOG.md:24, :40.** Blank lines added before two bold entries. Without them, Markdown rendered each one
  inside the previous bullet.
- **CHANGELOG.md, under "Weapon specs picked from the wide creation board".** New #207 bullet, the release
  branch's text word for word (diff checked: only the 0.2.5 heading differs).
- **README.md "What it does".**
  - Wide creation qualified as "with the mod", with the board's spell, psionic and weapon picks.
  - The Sound bullet now says the levels match GOG's DOSBox and the SOUND EFFECT VOLUME bar works (#195).
- **README.md "Made with AI".** Codex added: it reviews pull requests and reported #179-#183 and #187, and many
  fixes came from its reviews.
- **README.md "Credits".**
  - OpenDS widened to the GFF format and function names.
  - Added Nuked OPL3 (LGPL-2.1), Munt mt32emu (LGPL-2.1), stb_vorbis (public domain/MIT), SDL2 (zlib) and Spleen
    (BSD-2-Clause).
  - Added the Windows builder's TinyCC (LGPL-2.1), NASM (BSD-2), Python embeddable (PSF) and MSYS2 GCC (GPL-3
    with the runtime exception). These licences come from setup_builder_tools.sh and pack_gcc.sh.
  - Added DOSBox 0.74 as the reference. Its mixer rules were read from its source and written anew in
    opl.c and sb.c.
- **docs/STATUS.md.**
  - Case lists in the table now include the 6 board cases and wotr-mod-recall. "sixteen" is now "twenty-three".
  - The wide-view paragraph mentions the board picks, and that the board cases run wide.
  - Open: WotR+mod's creation screen is now covered by the suite. Only the quest list and map controls remain
    unlooked-at.
- **docs/PLAYING.md.**
  - "While you play": wide creation is with the mod and has the SPELLS/PSIONICS/WEAPONS buttons. Creation
    without the mod stays at interface size.
  - Removed the stale 0.2.3 inventory known issue.
- **docs/RELEASE.md "The checks".** Added dos_units.sh, cd_units.sh and sound_units.sh.
- **docs/BUILDING.md "Releases".** SHA-256 checks, `PYTHON_ZIP` and `python.stamp`.
- **docs/DESIGN.md "Sound".** No-device catch-up up to 5 s and what `--wav` records (audio.c). cd.c: a track
  ends where its sound ends, and an unopenable track is 2 s of silence.
- **docs/WIDE-SCREENS.md (WEAPONS paragraph).** #207's clearing of `BOARD_WHO`.
- **docs/TEST-SESSION.md.** Board buttons in step 2. Celgor in Kalzith's pen in step 7.
- **docs/TRANSLATING.md.** The board's English labels and notes.

## For the release thread: docs/releases/v0.2.5-alpha.md (origin/claude/release-0-2-5-alpha), not edited

1. **The unit test count is wrong.** It says "the unit tests went from 51 to 105". Counting `def test` in
   tests/unit/test_*.py gives 27 at 0.2.4 (a5131e7), 51 after #193, 105 after #194 and 115 now (eb13d5b). Since
   0.2.4 it is **27 to 115**. "51 to 105" is #194's own step; the CHANGELOG has it right for that entry. Fix to
   "from 27 to 115", or drop the numbers.
2. **No credit to Codex.** Several of the release's fixes came from its reviews: #195's mixer race, #197, #200's
   stale Python, #204's stamp, #207's weapon picks, and the release_smoke fixes in #193. One line under "For
   contributors" would cover it, e.g. "Several fixes came from Codex's reviews of the pull requests". Optional:
   no earlier notes have credits.
3. **#207 is missing from the notes.** The weapon picks were not cleared on a class change. It fixes a feature
   that is new in this release, so leaving it out is acceptable. The branch's CHANGELOG has it.
4. **A known issue may contradict PLAYING.** "Changing a Loader patch takes a full rebuild" sits uneasily with
   PLAYING.md:488-494, which says the program keeps two builds of each mod game and switches between them with
   no build. Suggested wording: "A Loader choice that changes the patched game needs a build of its own the
   first time".
5. **The mod release is not tagged yet.** The notes link v2.21.5 of the mod (release and RAVAGER.md
   #your-sequel-saves-are-converted). The anchor exists in the mod's working tree, but tag v2.21.5 does not
   exist yet. Make sure the mod is tagged before publishing.
6. **CI change not in the CHANGELOG.** eea8f64 (CI drops the runner's Microsoft apt source) has no entry. It is
   not needed for players.
7. **Checked correct:**
   - "tenth alpha" (nine releases before it).
   - The 8.8 dB / 12 dB / 6 dB figures (#195).
   - "about a seventh of a second" (140 ms).
   - Python 3.12.10 and the revoked 3.12.8 certificate.
   - The WEAPONS kit list (WIDE-SCREENS).
   - The CHANGELOG heading "0.2.5 alpha (14 December 2026; for Obsidian Edition 2.21.5)".
   - The branch's STATUS and README lines.

## Proposals (not made)

- **docs/playtest/kalzith-shop.md and .png are orphans.** No page links them. Link them from research/README.md,
  or move them into the research folder, or delete them.
- **PLAN.md's status paragraph is old.** It is dated 8 December. Phase 3 could add "levels matched to DOSBox
  0.74 (13 December)", and Phase 9 the wide creation board. Its text is not wrong, so I left it.
- **README's link to the mod's Options switches may break.** README/PLAYING link the mod's
  `obsidian-edition/RECOMPILED.md#its-switches-on-the-options-tab` (PLAYING.md:468, `blob/main`). If the mod reviewers
  move the Options table to LOADER.md (COMMON says LOADER.md holds it), this link needs updating to LOADER.md's
  anchor once the mod's main has it.
- **A picture of the wide creation board's pick row** for README or WIDE-SCREENS. It needs a play, which was not
  possible here.
- **DOSBox's licence.** The README credits DOSBox (GPL-2) only as a reference. If anyone judges the 16-entry gain
  table (opl.c:113) to be derived from DOSBox's code rather than measured from its output, that needs a licence
  look. The comment says it is computed from the rule 8192 x 10^(-1.3 x (30-2n)/20) and checked against DOSBox's
  output, so I think it is fine.
- **Exhume.** DESIGN's References call Exhume "the likely source of the synthesiser side". aildrv.c:16 names
  Exhume's AIL 2.14 C drivers (MIT) only as an alternative, and no Exhume code appears to be used. Consider
  rewording to "considered as a model", or credit it if code is taken later. TiMidity is mentioned in gus.c as
  the behaviour followed, not as code used.

## Unverified

- The licences of Nuked OPL3 and Munt (LGPL-2.1). The submodules are not checked out here; I took the licences
  from the old README and the CMakeLists/package comments.
- "no DOSBox code": based on code comments and DESIGN, not a full audit.
- Issues #179-#183 and #187 were opened under the maintainer's account. Attributing them to Codex rests on the
  commit messages ("Codex #179-#183", "Codex's #187").

## Tests run

- `python3 -m unittest discover -s tests/unit`: 109 ran, 2 errors, 2 skipped. The two errors are
  test_find_funcs_switch and test_game_strings failing to import, because the pcrecomp submodule is not
  checked out here. This is an environment problem, not the docs.
- The repo has no doc-consistency tests.
- A link and anchor check over every .md (script at /tmp/docsreview/rc_links.py): 0 broken.
- `git diff --check`: clean.

## For memory (main session decides)

- Codex's role in darksun-recompiled (learned from git log and gh issues this session): it reviews PRs and
  reported issues #179-#183 and #187, posted under the maintainer's account. It has written no code or art in
  this repo. Mod PR #797 was Codex's, but that is mod code.
