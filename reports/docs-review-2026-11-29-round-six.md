# Docs review, round six (2026-11-29)

A full review of the documentation after the merges #359-#374, following `.claude/skills/documentation-review`, on
branch `claude/docs-tonight-merges`. The pass was split six ways (player rules pages; item, creature, people, bug
and dice log pages; features, the sequel's page and the Loader's manual; patch notes and changelog; contributor
docs; screenshots). Each part's own report follows. Fixes are in the same branch; "Proposed" items were left for
the owner or a later round.

## Summary

- **Wrong facts fixed:** the sequel's quick saves (now the QUICK page, RAVAGER); when Dark Sun Recompiled starts (a
  found program runs unless DOSBox-X is chosen outright; README, FEATURES); "sixteen weapon specs" (twenty-two);
  the sequel's new characters' starting level (6th to 8th); switch wording for rules that are always on now (eight
  places); squares in reach hidden at first (#369); bone and obsidian axe weights in tenths of a pound (ITEMS);
  the README's dice log picture's description; DSCLOG's memory figures (rebuilt from source).
- **Missing, added:** six CHANGELOG entries (#359, #361, #363, #364, #365, #373); the dice log's squares, F10 and
  intellect devourer lines; *In Wake of the Ravager* lines for resting (PLAYER-GUIDE, HOW-THE-GAME-WORKS), items
  against acid (ITEMS) and PEOPLE; 41 modules and DSCLOG2 in DEVELOPMENT's module map.
- **Duplicates turned into links:** FEATURES' list of glow colours (ITEMS is the home); the sequel's thieves' and
  shops' rules in RAVAGER; the Recompiled start (README is the home).
- **Pictures:** `options.png` and `save-pages.png` retaken; `ravager-save-pages.png` added to RAVAGER; three of
  Tyr's redrawn shopkeepers in CREATURES. Still dated, on DEVELOPMENT.md's release retake list: `weapon-picker.png`
  (sixteen slots), `kalzith*.png`, the map pictures from before the colour rounds, and every fight picture that
  shows the squares in reach (hidden by default since #369).
- **History cut** from player pages (FEATURES, RAVAGER, GAME-BUGS, ITEMS).

## Open for the owner

1. **Code question:** choosing GOG's DOSBox on the Options tab does not stop a found Dark Sun Recompiled program;
   only DOSBox-X does (`launch.recompiled_now`). The docs say exactly that now; the code may want GOG's DOSBox to
   win too.
2. **DSCLOG2's segment** has 2,208 bytes free, 160 past its room test's 2 KB (DEVELOPMENT-INTERNALS "The limits").
3. **CREATURES.md's generator** (`dsloader/doccreatures.py`) now draws the Tarrasque as a tail fragment and writes
   a stale RAVAGER anchor: fix it before the page is next regenerated.
4. **Structural proposals** (below in each part): a DEVELOPMENT-RAVAGER page for the sequel's internals; cut
   RAVAGER's "The mod in the sequel" to what differs (~6-8 KB); CHANGELOG: move 2.12.1-2.17.1 to the archive
   (~157 KB); PLAYER-GUIDE cuts (~8 KB); DICE-LOG's "in more detail" bullets folded into its table (~15%).


---

# Part: player-rules


Read: PLAYER-GUIDE.md (all), KITS.md (649-end + headings), WEAPON-SPECS.md (all), HOW-THE-GAME-WORKS.md
(headings, intro, resting, protection), and the FEATURES.md entries that pair with them (squares in reach,
chance to hit, ages, dual class, level cap, resting, picking pockets). Code read for this: dsloader/tables.py,
kits.py (slots), game.py (AD_D_THIEF, DEX_ADJUST, RULE_SETTINGS, ALWAYS_ON), aging.py, intlearn.py, prices.py,
sizes.py (LARGE_DICE), pickpocket.py (log lines), ravager.py (rest patches, spells_manual), and
playtest/RESEARCH-RAVAGER.md (creation levels, resting).

## 1 Redundancy
- The Ravager highest levels are in three places in the guide: the classes summary table (~l.327), each
  class's *In Wake of the Ravager* paragraph, and the XP table under "In Wake of the Ravager" (~l.1123). The
  last is canonical. PROPOSED: drop the "Highest level" column from the classes summary, or drop the level
  numbers from the class paragraphs and link to the table.
- The Ravager spell lists (~l.1871-1908) repeat the SL lists in full. Levels 1-5 differ only by a few spells.
  PROPOSED (not done: full tables are easier to look up): print only the sequel's added/removed spells for
  levels 1-5.
- FEATURES.md vs the guide: the pattern is sound. FEATURES gives a summary and links to the guide's section
  as "Rules". The guide is canonical for rules and tables. Nothing duplicated wholesale.
- WEAPON-SPECS and KITS are canonical for their tables. The guide's weapon-spec paragraph (~l.959) is a
  short summary with a link. That is fine.

## 2 Irrelevancy
- FIXED: contributor or history detail in *In Wake of the Ravager* lines: "its program's table ... byte for
  byte", "every one tried on its creation screen (2026-11-29)", "the sequel's table, read from its program".
- KITS "Past 13th level" and WEAPON-SPECS "Past 13th level" say "(the owner's choices, 2026-11-26)". That is
  history. PROPOSED: cut it.
- WEAPON-SPECS's last line ("the four more go in the sequel's sheet's last three bytes, five bits each") is
  contributor detail. PROPOSED: move it to DEVELOPMENT-KITS or DEVELOPMENT-RULES.

## 3 Bloat
- PLAYER-GUIDE is 141 KB and still is (141,179 bytes). The safe cuts made were small; the cuts listed here
  would save the most:
  (a) "The chance shown before the swing" (~4 KB). Its "Under the pointer" bullets repeat the Tab bullets.
      This could be one list with two columns (dice log/header vs pointer), about 1.5 KB less.
  (b) Picking pockets "In more detail" (~1.8 KB). The "Who remembers" paragraph could go to FEATURES.
  (c) Ages bullets (~2 KB). They repeat the table's facts (Haste, grey hair twice).
  (d) The Ravager spell lists (1 above, ~1.5 KB).
  (e) "XP stops at the cap": the human "room left" table (13 rows) is lookup data that few readers need.
      It could move to FEATURES#level-cap-by-xp.
- HOW-THE-GAME-WORKS (84 KB) was not trimmed (outside the focus).

## 4 Inconsistency
- FIXED PLAYER-GUIDE l.972: "the sixteen weapon specs" now reads "twenty-two" (WEAPON-SPECS, RAVAGER and the
  manual all say twenty-two; specialize/sizes have 22 kinds).
- FIXED WEAPON-SPECS l.268: "The sequel's new characters start at 7th level" now reads "6th to 8th". This
  matches the guide (l.1144) and RESEARCH-RAVAGER l.192: creation puts a class at 6th or 7th, then one more
  where the XP allows, 8th at most. "So a gladiator picks three" still holds.
- FIXED the order of each class's kit paragraphs in PLAYER-GUIDE (Ranger, Thief, Preserver, Cleric, Druid,
  Psionicist). They now follow the classes table and KITS.md.
- FIXED stale switch wording for rules that are now always on (game.ALWAYS_ON / RULE_SETTINGS_GONE:
  spells_manual, aging, dual_class, protection_rules):
  - guide Ages: "With Ages ... on" now reads "(always on)";
  - Cat's Grace: "*Without the manual's spells:* DEX + 1d6" cut;
  - Heal: "(with the manual's spells, Feeblemind)" now reads "disease, blindness and Feeblemind cured";
  - Restore Youth: "needs the Ages and magical aging rule" cut;
  - Turn Undead: "(with the manual's spells)" now reads "(part of the manual's spells, above)";
  - KITS l.879: "2nd with the manual's dual-classing off" cut;
  - HOW-THE-GAME-WORKS l.391: "with AD&D's rules for them off, all of it as Ring of Protection" cut.
  The "New spells" switch is still a switch (RULE_SETTINGS), so "with the new spells on" stays.

## 5 Clarity and reorganisation
- FIXED: Moving in a fight had two bullets on R (l.1269 and l.1275). They are now one bullet, and it says the
  crosses are hidden at first (#369; FEATURES#squares-in-reach).
- FIXED PLAYER-GUIDE ~l.2252: "each class's list in The classes" was the wrong section. It now links to
  "magic weapons by class".
- PROPOSED: HOW-THE-GAME-WORKS has no page-level sequel note. Only "Weight", "Backstabs" and now "Resting"
  mention the sequel. Add one line to its intro: the sequel's engine is SL's, and the differences are noted
  where known. Each section still needs a check against RESEARCH-RAVAGER.

## 6-8 Patch notes / loader / other docs
Not in this area. Note for the lead: the Ravager rest at an inn room is in CHANGELOG (l.959) and GAME-BUGS
(l.234), and is now in the guide.

## 9 Missing
- FIXED: Resting had no *In Wake of the Ravager* line. It now says: the same rules; rests at a fire ring or
  in a room paid for at an inn (the same 8-hour rest, the room working as a fire ring per GAME-BUGS l.234);
  no camping. No place names. A matching line went into HOW-THE-GAME-WORKS#resting.
- PROPOSED: the cleric's sphere weapons table (guide ~l.731) lists SL's plain weapons. KITS#sphere-weapon-limits
  says the sequel's weapons are sorted by material and links there. A line on the sequel's weapons is missing.

## 10 Screenshots
Not opened (outside the focus). The pictures in these pages are effects-pages, effects-shinobi,
dual-kit-menu, creation-weapons, weapon-picker, weapon-of-choice and effects-weapons; none was checked.

## 11 Tables (checked against code, all rows)
- SL XP table 2-13 and the highest levels for one, two and three classes, with "left over": all match
  tables.XP under a 749,999 cap (computed).
- The SL "room left" table for a human who changes class: all 77 cells match.
- Ravager XP: highest levels 1/2/3 classes, XP for 20th, 21st and 30th, the steps, and the psionicist's
  21-30: all match tables.RAV_XP under a 5,625,000 cap.
- SL slots (cleric/druid 1-12, preserver 1-11) and Ravager slots 12-30 (cleric, druid, preserver), and the
  ranger's: all match PRIEST_SLOTS, WIZARD_SLOTS, RAV_*_SLOTS and RAV_RANGER_SLOTS.
- KITS "Kits' spell slots", 30 rows × 6 kits: all match kits.slots() on rav_slots (computed). No "n/a"
  anywhere in the four pages.
- Saves (5 groups, every band), THAC0 1-13 and 14-30, thief skills 1-17, DEX thief adjustments, ages table,
  aging changes, system shock %, CHA prices, INT learning, and the weapon large dice and grand mastery: all
  match.

## 12 Features
- Tonight's merges in this area: #369 (squares hidden by default) was stale in the guide and is now fixed.
  Nothing else from #364-#374 bears on these four pages.

## Spoilers (guide)
- FIXED: "the sewers, the lava caverns" cut from Hiding in shadows. "the Trustee" is now "the one pocket the
  story itself has you pick". The dice log example "Kurzak's pocket" is now "Kalzith's" (Kalzith is named
  by the Options tab). FEATURES#picking-pockets still names the Trustee: the lead may want the same change
  there.

## FIXED (summary)
PLAYER-GUIDE: squares-in-reach bullets; sixteen to twenty-two; kit order ×6; Ravager resting line; spoilers
×3; magic-weapons link; stale switch wording ×5; history trims ×3.
KITS l.879; WEAPON-SPECS l.268; HOW-THE-GAME-WORKS l.391 and its Ravager resting line.
No heading or anchor changed. The tests pass (doclinks, kitpages, ravkitpages, patchnotes) except
test_manual up_to_date, which needs the regeneration.

## UNVERIFIED
- The guide's WIS bonus table: "WIS 25 a 7th-level slot, of no use in Shattered Lands". Whether the sequel
  gives the 7th-level WIS slot (it has 7th-level priest spells) was not found in ravager.py.
- The inn room rest using the AD&D healing (inferred because it is the same fire-ring rest routine per
  GAME-BUGS; not played).
- The Ravager entries of the KITS "In Wake of the Ravager" table (read, not checked against code).

---

# Part: content-pages


Read in full or by section: ITEMS.md (87 KB), CREATURES.md (36 KB), PEOPLE.md (14 KB), GAME-BUGS.md (44 KB),
DICE-LOG.md (59 KB). Checked against: dsloader/dicelog.py, ravlog.py, moveback.py, ravager.py (RAV_WEIGHTS,
item-save patches), npcitems.py (weights), itemtables.py, scriptfixes/ravscripts TEXT_FIXES, doccreatures.py
(regenerated into the scratchpad from /tmp/playtest/inst + /tmp/playtest/rav and diffed), CHANGELOG.md, git log.

## 1 Redundancy
PEOPLE (canonical story) vs FEATURES (one-paragraph summaries + "In Wake of the Ravager: no") - clean split, no copy.
GAME-BUGS "Rules it got wrong" correctly links to FEATURES instead of copying. Nothing to merge.
## 2 Irrelevancy
Dated play notes ("(2026-11-28; played: ...)") on player pages: dates cut (GAME-BUGS x10, ITEMS x3); the played
evidence kept. DICE-LOG:260's "from 2026-11-27 to 28" kept (a player needs it: which saves had bad numbers).
## 3 Bloat
DICE-LOG's "in more detail" bullets repeat each table row's line; ITEMS' sequel intro is long. Not cut (no fact
loss without restructuring); see PROPOSED.
## 4 Inconsistency
ITEMS weights: "weighs 30" (tenths) beside "11 lb" - now all in lb. Weights SL vs RAV_WEIGHTS: tests/test_item_weights.py
run on the real game files: 3 passed, 90 subtests (both games agree). Bone axe 30 = 3 lb, bone 2h sword 110 = 11 lb,
obsidian/metal 150 = 15 lb (npcitems.py) - doc right.
## 5 Clarity / reorganisation
GAME-BUGS' last section "Saved games" sat after the sequel's section and applies to every table: folded into the
intro, section + contents line removed (only its own contents line linked to #saved-games; grep'd repo).
## 6-7 Patch notes / loader: not my area.
## 8 Other docs
DICE-LOG vs code: lines missing for tonight's #369 (`Squares in reach: hidden (R shows them)` / `shown (R hides them)`,
dicelog.py:2064, ravlog.py:1921) and for F10's `F10: X's move taken back (can walk again)` (moveback.py:119) - added.
Sequel-only lines missing: intellect devourer Death Spell / Protection from Evil (dicelog.py:3331-3337, MANUAL_DEVOURER
/BAY, DEVOURER_CHANCE 25) - added to "Only in the sequel". Spot-checked present: swept off its feet, side this turn,
rests 8 hours, bite, mirror images, stinkpot, trip, second swing.
GAME-BUGS counts checked: TEXT_FIXES 25 (SL) / 56 (sequel); 71 of 102 weightless types (ravager.py comment); 327 vouchers.
## 9 Missing
Sequel lines on: ITEMS "Items against acid" (rule always on in the sequel: ravager.py item_weapon/item_skip/
item_armour) - added; PEOPLE (no sequel note at all) - added (Shattered Lands' story only; Notaku sells the new
spellbooks there). CREATURES has both games' tables. GAME-BUGS sequel column present in every table.
## 10 Screenshots
Every docs/items, docs/creatures(/ravager) PNG (658) referenced, none missing (refs grep over .md/.html/.py).
Regenerated creatures: Armorer, Weaponer, Salesperson are now redrawn (Codex's merchants, #313, picture 691) but the
page showed the stock figures and "the game's" - 3 PNGs replaced from the generator, rows set "redrawn".
## 11 Tables
Column order consistent within each family (magic: Icon|Material|Item|Bonus/power|Where; SL mundane has Notes, the
sequel's plain table has none - acceptable, its notes are in prose). GAME-BUGS' sequel column words match its legend.
## 12 Features: n/a beyond the cross-links checked above.

## FIXED
- DICE-LOG.md Fights table (after the Look row): two rows, Squares in reach (R) and F10 - vs dicelog.py:2064, moveback.py:119.
- DICE-LOG.md In Wake of the Ravager "same" list: "the squares in reach shown and hidden with R" - ravlog.py:1921.
- DICE-LOG.md "Only in the sequel": two devourer rows - dicelog.py:3331-3337.
- GAME-BUGS.md sequel's message box row: rewritten for #372 without the history (box as brief as SL's ~0.05 s,
  MESSAGE DELAY starts lowest and adds time, click/key closes) - CHANGELOG.md:62, commit d3211567.
- GAME-BUGS.md: 10 dates cut from sequel cells; "Saved games" folded into intro.
- ITEMS.md: bone/obsidian axe weights "30" -> "3 lb" (HEAVY = over 3 lb) - npcitems.py, ravager.py:1834.
- ITEMS.md: three "2026-11-28" play dates cut; *In Wake of the Ravager* line under Items against acid - ravager.py:648.
- PEOPLE.md: *In Wake of the Ravager* note in the intro.
- CREATURES.md + docs/creatures/ravager/{armorer,weaponer,salesperson}-human.png: redrawn (generator output).
  NOTE: the PNGs are outside my five files - they are only referenced by CREATURES.md; revert if unwanted.
No heading text changed (no anchor changes) except the removed GAME-BUGS "## Saved games" (no inbound links).

## PROPOSED
- dsloader/doccreatures.py:295 writes the anchor RAVAGER.md#the-mod-in-the-sequel; the hand-fixed page has
  #shattered-lands-look-in-the-sequel (correct). Fix the generator or the next regeneration reverts it.
- dsloader/doccreatures.py now draws the Tarrasque wrong (regenerated picture is a tail fragment, 102x111; the committed
  100x68 one is right). Don't regenerate CREATURES before fixing it. CREATURES.md is generated: prose edits must go in
  doccreatures.py too.
- DICE-LOG (59 KB): the "lines above, in more detail" bullets restate each row; fold each into its row's Meaning or cut
  the repeated example lines (~15% saving).
- GAME-BUGS sequel message-box row links bare RAVAGER.md; point it at the bullet's section anchor.
## UNVERIFIED
- That ravlog emits the devourer lines through dicelog's decoder (shared code path assumed, not run).
- Shopkeepers' redrawn figures seen in play: relied on #313/#316 commit messages and doccreatures' rav_redrawn().

---

# Part: features-loader


Read: all five files (FEATURES in its contents, intro, In the game, engine, Wake of the Ravager, saves,
controls, magic items' icons, Effects; RAVAGER whole down to the gap list; README whole outline, Recompiled,
Other ways to start, Options table, Elsewhere table, Accessibility, Troubleshooting). Code: dsloader/launch.py
(recompiled_now, recompiled_program), dosboxx.py (chosen, engine), __main__.py (subcommands, --recompiled,
--dosbox, cmd_launch), viewer.py (every Options label, defaults, tab names and Alt keys, window sizes, log
checkboxes), quicksave.py, ravlog.py QUICK_LAYOUT, dos/dsclog2.asm (SAVE_TICK, PAGE_BACK), icons.py (glows),
the six .bat files, find-python.bat, gamepatch.py; tests/test_launch.py; CHANGELOG unreleased; ITEMS "Icons and names".

## 1 Redundancy
- FEATURES "Magic items' icons" kept its own list of which mod item glows in which colour, a copy of ITEMS'
  "Icons and names" that had already drifted (no Ironbulwark, no bracers after #361). FIXED: the list now links to ITEMS.
- RAVAGER "The mod in the sequel" restated Shattered Lands' rules in full (the thief skill formula, the
  backstab maths, the CHA shop percentages). FIXED for Thieves and Shops (now a short line and a link). The
  other bullets are mostly what is different in the sequel; see PROPOSED.
- FEATURES "## Wake of the Ravager" / "### Taking the party to Wake of the Ravager" is a one-line stub that
  only links RAVAGER (PROPOSED).

## 2 Irrelevancy (history on player pages)
FIXED: date stamps and "until/before" history cut: RAVAGER combat log bullet (the lead's #2), "the owner's
choices of 2026-11-26", "(2026-11-28)" on item pictures, "(2026-11-27)" and "(2026-11-29)" on the outfits,
"the owner's choice, 2026-11-27", "that went missing before"; FEATURES "(2026-11-28)" x3, the wheel's "it was
taken as the arrow keys", "no longer ends it". Left: gap-list dates (#375's area), the FEATURES Windows test
date (a tested-on claim, a player needs it), RAVAGER:112 "a game saved before this fix is mended too" (players need it).

## 3 Bloat
FEATURES 125 KB, RAVAGER 40 KB, README 64 KB. Trimmed ~1.5 KB. Biggest cut available: RAVAGER's "The mod in
the sequel" (about 13 KB) repeats FEATURES entries whose own "In Wake of the Ravager" lines already say yes (PROPOSED).

## 4 Inconsistency
- Dark Sun Recompiled vs the engine (the lead's #3): FIXED, below.
- FEATURES:22 called the README's "Options tab at a glance" "the player's guide's". FIXED.
- RAVAGER "Saves in the sequel" said F9's window goes back to "the game's own ten" (pre-#374). FIXED.

## 5 Clarity and reorganisation
Canonical home for Recompiled: README "Dark Sun Recompiled". FEATURES' engine section now names it and links there.

## 6 Patch notes
Not in my files. CHANGELOG's unreleased entries checked against my pages (below, 12).

## 7 The Loader
Checked and correct: every Options tab label in README's table matches viewer.py exactly (script compare);
every switch defaults on (viewer.py); the multi-choice defaults (in short, under the chosen enemy, Fastest 35000,
Plain, default music device); the window sizes; the dice log checkboxes; tab names and Alt keys (underline
indexes); the six .bat files exist and run view / launch / launch --ravager / play / play --ravager / save as
the README says; `dsloader view|launch|play|dicelog` exist; --recompiled/--dosbox/--game-dir exist; every
settings key the pages name exists in the code; DSUN.EXE 611,408 bytes; Python 3.8 64-bit with tkinter (find-python.bat).
- FIXED README:279-282 and README:628 (and FEATURES:1080): `launch.recompiled_now` returns None when the Options
  tab's engine is DOSBox-X chosen outright (`dosboxx.chosen`), so a found or remembered Recompiled runs only with no
  engine chosen (or GOG chosen) or with `--recompiled` for that start. The README said "from then on" and the table's
  default "DOSBox, unless Recompiled is found".
- CODE QUESTION (for the lead, not a doc bug): choosing **GOG's DOSBox** on the Options tab does NOT stop a found
  Recompiled program (only DOSBox-X does), so a player who picks GOG's DOSBox still gets Recompiled. The docs now
  say exactly "unless DOSBox-X is chosen". Probably the code should also yield to GOG chosen; worth asking.

## 8 Other documentation
Root README: version 2.19.2 matches the latest tag; links fine. index.html: a redirect only, no hand text, fine.

## 9 Missing
- #359/#361 (named icons redrawn; Ironbulwark and the bracers' colours) were missing from FEATURES: FIXED with the
  link to ITEMS. #364/#367 now in README already (checked). #366 wheel, #369 squares hidden (R), #371, #372, #373,
  #374 all reflected (checked FEATURES Squares in reach/Scrolling/More saves, RAVAGER bullets).
- README has no section for the **Memory tools** / **All fields** tabs beyond README:335's line (it is contributor
  material, linked to DEVELOPMENT-INTERNALS); acceptable.

## 10 Screenshots
Not opened (none of my edits touch a picture's subject; save-pages.png in FEATURES "More saves" may predate the
QUICK button: its caption says PAGE 1 to PAGE 4 only. UNVERIFIED, worth a look by the screenshots helper).

## 11 Tables
README Options table and "Elsewhere in the Loader" checked (labels, defaults); RAVAGER's party table not re-checked.
FIXED the Recompiled row's default.

## 12 Features
FEATURES entries checked against tonight's merges; each has an "In Wake of the Ravager" line where read.

## FIXED (file:line, what, checked against)
- RAVAGER.md:122-126 F9 / QUICK page / back on the page of 1 to 4 shown last; vs dsclog2.asm PAGE_BACK/SAVE_TICK comments, quicksave.py, commit 28324037 (#374).
- RAVAGER.md:140-142 combat log history cut; vs CHANGELOG #373.
- README.md (obsidian-edition):279-282 Recompiled unless DOSBox-X chosen; launch.py:146-151, test_launch.py:114.
- README.md:628 the table's default; same.
- FEATURES.md:1080 Recompiled named in the engine section, link to README#dark-sun-recompiled.
- FEATURES.md:1777-1783 glow list -> link to ITEMS#icons-and-names, the named icons and bracers (#359, #361); icons.py.
- FEATURES.md:22 "player's guide's" -> "README's".
- FEATURES.md:393, 867, 1678, 1483, 1802 and RAVAGER.md:96, 239, 324, 340, 342, 421 history and dates cut.
- RAVAGER.md:181-183, 224-226 Thieves and Shops bullets cut to the sequel's facts + links.
No heading text changed (no anchors moved).

## PROPOSED (not done)
1. RAVAGER "The mod in the sequel": cut each bullet to what differs in the sequel (or only a link), since FEATURES'
   per-entry "In Wake of the Ravager" lines are the canonical yes/no; keep sequel-only facts (Double Spear range,
   weights, Terrannus, END MOVE and F10, MESSAGE DELAY, Pick Pockets' button). Big structural cut, ~6-8 KB.
2. FEATURES "### Taking the party to Wake of the Ravager": a one-line stub; fold into the parent "## Wake of the
   Ravager" paragraph. Only CHANGELOG.md:802 links its anchor (would need that link changed).
3. FEATURES' intro paragraph (lines 15-24) repeats the README's "Every switch is on by default" and the defaults:
   shorten to a link to README#the-options-tab-at-a-glance.
4. Ask whether GOG's DOSBox chosen should also stop a found Recompiled (code, launch.recompiled_now).

## UNVERIFIED
- RAVAGER's party table, XP transfer cap wording, Double Spear range claims (not re-read against ravager.py).
- The sequel's F9 choosing the newest quick save (taken from quicksave.py's shared code; not played).
- docs/save-pages.png showing the QUICK button.
Tests: doclinks, manual (except test_up_to_date: the lead regenerates), patchnotes, kitpages, ravkitpages pass.

---

# Part: patch-notes


Checked against: `dsloader/__init__.py` (`__version__ = "2.19.2"`), tags (latest `v2.19.2`, 2026-11-20),
`git log --first-parent v2.19.2..HEAD` (every merged PR to #374), each tonight's merge's diff
(`git diff M^1 M`), README "Dark Sun Recompiled", RAVAGER.md, GAME-BUGS.md, PLAYER-GUIDE.md.
Note: HEAD is 6be9b191 (#372); origin/obsidian-edition has since gained #376 (also `ravager-popup-pause`)
and a play log commit. Not reviewed here; check it has a CHANGELOG line.

## 1. Redundancy
- PATCH-NOTES Graphics' glow line and the Ravager section's "Magic items glow alike in both games" say
  much the same (round five merged three into one; this second one remains). Proposed: cut the Ravager
  line to its sequel-only facts (Mace +2, Gythka +3, Dragonsbane blue; carried items now shine) or fold
  them into the Graphics line.
- Ravager section: "The mod's rules, screens and keys in the sequel: ... the kits ..." and "Every kit
  whole" overlap. Proposed: drop "the kits" from the first.
- No duplicated paragraphs or lines in CHANGELOG / archive / PATCH-NOTES (script over every >80-char
  paragraph; the only repeats are the archive's deliberate "Shortened:" notes).

## 2. Irrelevancy
- PATCH-NOTES "The Loader" had two **[Fixed]** lines for the Loader's own bugs (dice log age vs AGE;
  Linux "Connected to the game"). The page is "changes from the original game"; these are mod bugs fixed
  in 2.19.0 and are in its release notes. Removed (see FIXED).

## 3. Bloat
- CHANGELOG.md 302 KB: Unreleased 100 KB; #144-#119 (2.19.x) 17 KB; #96-#95 (2.18.0) 26 KB;
  #94-#74 (2.17.1 back to 2.12.1) 157 KB. See PROPOSED trim plan.
- PATCH-NOTES.md 49 KB: fine for a cumulative page; Ravager section (~26 bullets) is the longest.

## 4. Inconsistency
- Version: PATCH-NOTES "Current version 2.19.2", `__version__` 2.19.2, latest tag and release-notes
  v2.19.2.md agree; test_version passes. CHANGELOG's release list tops at 2.19.2 (#127): right.
- Levels to 30th / 5,625,000 XP / "was a stop at 15th": agrees with RAVAGER.md:220 and PLAYER-GUIDE:323.
- Squares in reach "hidden at first, R shows and hides them" (#369): agrees with the CHANGELOG entry.
- Save pages "40 saves on four pages and the QUICK page" in the sequel (#374): agrees.

## 6. Patch notes (tonight's merges #359-#374)
CHANGELOG had **no entry** for six merged PRs (their diffs touch no CHANGELOG): #359 named icons
redrawn, #361 bracers/Ironbulwark glow colours, #363 Tyr tavernkeeper, #364 Recompiled picker hands
starts to the Loader, #365 a play-test save (Dev), #373 L hides the Ravager log at once. Added (FIXED).
These are the PRs' own entries, not one for this review.
PATCH-NOTES coverage of player-visible changes:
- #364/#367 Recompiled: the Loader line said only "can run the game as Dark Sun Recompiled". Updated
  (both games, first-start build, its OBSIDIAN EDITION buttons go through the Loader).
- #366 wheel: the wheel-walking bug came with DOSBox-X as engine (#185, after 2.19.2), never shipped:
  no patch-notes line needed. The line "the mouse wheel pressed and dragged scrolls the map" stays true.
- #369, #371, #374: already covered (squares line; "class paintings on ... the creation screen";
  "40 saves on four pages and the QUICK page").
- #372: Bug Fixes' sequel line "the message box never stayed on screen" stays right; GAME-BUGS:230
  has the detail. #373, #370, #359, #361, #363: fixes/art within the mod's own new features, covered
  by the existing feature lines (glow line already says "fire only for the burning ones").
- patch-notes.html regenerated with `python3 -m dsloader.patchnotes`; test_patchnotes passes.
- manual/changes.html is stale against PATCH-NOTES (test_manual up_to_date fails for it and 10 others):
  the lead's regeneration fixes it.
- release-notes: v2.19.2.md agrees with CHANGELOG #127 (one F10 fix). No notes exist for the
  unreleased work: expected until a release.

## 7. Loader
Only the PATCH-NOTES Loader section was in scope: checked against README:270-300 (Recompiled) and
`__main__.py`'s `--recompiled` (#364).

## 9. Missing
The six CHANGELOG entries above. Nothing else found missing from PATCH-NOTES for tonight.

## 10-12. Screenshots, tables, features
No pictures in these files. PATCH-NOTES has no tables. Feature lines spot-checked as in 4 and 6.

## FIXED
- CHANGELOG.md:62-81 (top of Unreleased): "Entries missing from this section until now" list with
  #359, #361, #363, #364, #373 and Dev #365, each from the merge's commits and diff.
- PATCH-NOTES.md, The Loader: Recompiled line now "either game", the first-start build and the picker's
  hand-off (README:272-300, #364/#367).
- PATCH-NOTES.md, The Loader: removed the two Loader-bug [Fixed] lines (in release-notes/v2.19.0.md:44-45).
- PATCH-NOTES.md, Improved Thieving: "(was ... the game's attack routine never clears it)" made player
  wording: "(was the first attack's "from behind" kept for the whole round)".
- PATCH-NOTES.md, Wake of the Ravager "The speech is heard": dropped "the emulators made them 16 to
  24 dB quieter" for "(was half volume, far quieter than the music)".
- patch-notes.html regenerated. No heading/anchor changed.

## PROPOSED (not done)
1. **CHANGELOG trim**: move #94-#74 (2.17.1 to 2.12.1, 157 KB) into CHANGELOG-archive.md, keeping
   2.18.0 onward; update the release list's anchors to `CHANGELOG-archive.md#...` for those (and any
   repo link to those anchors: grep `CHANGELOG.md#pull-request-` first). Main file 302 -> ~145 KB.
   At the next release, condense the 100 KB Unreleased into the release's entry the way the archive's
   "Shortened:" note does (full text kept via a commit link), and enforce the header's "kept short"
   rule: many tonight entries still carry site numbers, labels and byte counts (e.g. popup-pause's
   MSG_SHOWN/52 ms, page-buttons' WIND 18500/site 238) that belong in commits.
2. Fold the Ravager glow line into Graphics; drop "the kits" from the Ravager rules line (see 1).
3. PATCH-NOTES' Ravager section (26 bullets) could group as its Bug Fixes are (Rules / Look / Quality of
   life / Fixes) for scanning.
4. Several **[Fixed]** entries in the Ravager section (#weights, weapons keep material, score items)
   fix the mod's own crossing-over; the tag legend says [Fixed] is the game's bug. Either retag as
   [Changed] or widen the legend.

## UNVERIFIED
- Not played: none of the claims were checked in game; all against code, diffs and docs.
- #376 (on origin after this tree): not reviewed.

---

# Part: contributor-docs


Scope: obsidian-edition/DEVELOPMENT.md and DEVELOPMENT-{INTERNALS,KITS,CONTENT,SCREENS,RULES}.md,
playtest/TOOLS.md, playtest/RESEARCH.md (index), AGENTS.md, CLAUDE.md. No playtest/README.md exists.
The method was sampling plus mechanical checks (scripts in the scratchpad review folder: cdlinks.py, idcheck.py).

Checks run:
- Links and anchors in all of these pages and in playtest/*.md: a test_doclinks-style script, because
  test_doclinks covers obsidian-edition/*.md only.
- Backticked file paths and `module.name` references against dsloader/, tests/, dos/, playtest/ and .github/.
- The module map against `ls dsloader/`.
- TOOLS.md against playtest/: regenerated with tools_index.py, no diff, 221 tools.
- DSCLOG and DSCLOG2 rebuilt from source with `[map all]` (byte-identical to the committed EXEs) and the
  limits compared with the symbols.
- Contents lists against `##` headings.
- `game.ALWAYS_ON` against the RULES switch list (41, they agree).
- The header's last field, `HDR_SIG`, `manual.PAGES`, the CLI subcommands and the workflow files.
- A search for verbatim sentences repeated across DEVELOPMENT-* and RESEARCH-*: none apart from the
  intro boilerplate.

## 1 Redundancy
- No sentences are copied verbatim between the DEVELOPMENT-* pages.
- Topic overlap: the sequel's internals live in playtest/RESEARCH-RAVAGER*.md, and DEVELOPMENT-RULES/KITS/
  CONTENT/SCREENS cover pieces of them ("In Wake of the Ravager" paragraphs). This is the same subject in
  two homes (see PROPOSED).

## 2 Irrelevancy
- INTERNALS "The limits" opened with a 25-line history of each memory pass (what #115, #116, #149 and the
  memory passes freed or took). FIXED: cut, with a pointer to the CHANGELOG and the memory-pass logs the
  section already links.
- DSCLOG2's segment section still carries old figures (59,925 to 51,616, then 65,311, then 57,440 "with
  every open PR joined").
- Many "the owner's ask, DATE" credits remain in the module docstrings and in CONTENT.
- Not changed beyond adding a "Now" line: see PROPOSED.

## 3 Bloat
Sizes: INTERNALS 73 KB, KITS 74 KB, CONTENT 137 KB, SCREENS 144 KB, RULES 164 KB, DEVELOPMENT 53 KB.
- Dated mentions: RULES 51, INTERNALS 32, CONTENT 30, SCREENS 28.
- CONTENT "The game's spells" holds about 70 lines on the sequel's item shine, icons and glow (the 3
  bullets from "A shop's magic items shine" to "No magic item fire by default"). They are not spells:
  move them to a section of their own and cut their dated asides. That would save about 25%.

## 4 Inconsistency
- DEVELOPMENT.md said DOSBox-X has started on Windows. SCREENS' engine section said "Windows and macOS:
  written, not run". FIXED: SCREENS now matches the CHANGELOG (#146/#178/#185 entry) and the README.
- The SCREENS "More saves" section put the sequel's paragraph before the "How:" text it builds on.
  FIXED: moved after it (no anchor change).

## 5 Clarity and reorganisation
See PROPOSED: a DEVELOPMENT-RAVAGER page or section, and a new home for the shine bullets.

## 7 The loader
- DEVELOPMENT.md "From a command prompt" lacked `play --ravager`. FIXED.
- The engine order at a start did not cover the #364 `--recompiled` hand-off or the #367 builder check.
  FIXED (SCREENS engine section: `launch.recompiled_now`, `RECOMPILED_NOW`, `recompiled_has_sequel`).

## 8 Other docs
- CLAUDE.md and AGENTS.md: the facts checked out. Saves pens-after-arena and fountain-user exist; env.sh
  uses DISPLAY :55; picpattern's dbpat; the autosave and quick_save keys; the skills' paths. No change.
- RESEARCH.md lists all 7 RESEARCH-* pages. OK.
- TOOLS.md is up to date (generated).

## 9 Missing
- The module map lacked 41 modules: every rav*.py, the outfit, armour-dye and sprite-fit modules,
  creationfigure, inventoryart, itemtables, namedicons, savemend, sfxvolume, shopstock and files.py.
  FIXED: rows added to the right groups, plus a new "Wake of the Ravager: the sequel's side" group of 20.
  Every file in dsloader/ is now named.
- The glossary and architecture never named DSCLOG2, DSUNLOG2.EXE or the sequel's copies. FIXED: a
  glossary entry and two lines in the architecture.
- The contributor checklist had no both-games step. FIXED: step 4 (`ravager.PATCHES`, dsclog2.asm,
  test_dsclog2_room, shared_routines.inc).
- The folders table lacked RAVAGER.md among the player's pages and pages.yml among the workflows. FIXED.
- Nothing in DEVELOPMENT-* explained the inventory paintings (inventoryart.py), nor #371's class-less
  creation picture in the sequel. FIXED: a paragraph in CONTENT "What the party wears", checked against
  inventoryart.py (`picture_id`, `FIRST` 0x6000, `rav_chunks`) and the dsclog/dsclog2 sites
  (CREATION_PORTRAIT, INVENTORY_FIGURE, INVENTORY_LOAD, INV_FIGURE, INV_LOAD, CR_KEY).
- #373 (L hides the sequel's log at once): no internals line existed. FIXED: SCREENS "The panel", checked
  against VIEW_AGAIN in dsclog2.asm.
- #366, #369, #372 and #374 were already in SCREENS: `mouse_wheel_key=0` row; `squares_shown` off by
  default, `dicelog.SQUARES_SHOWN`; MSG_SHOWN 52 ms; sites 238/216/239.
- RULES' Contents lacked "Item weights in Wake of the Ravager". FIXED.

## 10 Screenshots
None in scope (the DEVELOPMENT pages show none). Release step 4's list of pictures to retake was left as is.

## 11 Tables
- INTERNALS "The limits" (DSCLOG) was stale against the build. FIXED to the map:
  - EXE 69,248 to 70,112; image 64,576 to 64,016; tail 4,640 to 6,064.
  - resident_end 62,944 to 63,024; kept_end 63,936 to 64,016; spare 1,600/1,344 to 1,520/1,264.
  - UMB_NEED 6,471 to 6,476 (spare 1,706); UMB_KEPT 8,093 to 8,098 (spare 84 = 1,344 bytes; 832 past
    the 32-paragraph margin).
  - Install code 955 to 949; padding 37 to 43.
  - FAR_END 65,500 and SQ_MAP 130 are still right.
- DSCLOG2: added a "Now" line. IMAGE_END is 63,328 (the page said 62,800), so 2,208 bytes are free, only
  160 past test_dsclog2_room's 2,048 margin. The tail is 16,176 bytes (the page said 8,512). UMB_NEED
  5,055 and UMB_KEPT 5,339 paragraphs.
- DEVELOPMENT.md Tests: test_squares_drawing was listed twice in the unicorn list. FIXED.
- The header-field example was `+1892` after `+1890`, but `fig_due` +1892 and `small_pics` +1893 are
  taken. FIXED: now `+1901` after `SMALL_PICS`.
- The contributor checklist's step 3 line was duplicated. FIXED.
- The release section said the Markdown pages link the developer pages "at `main`". FIXED: they link
  `obsidian-edition`.

## 12 Features
Not in scope: these pages explain the features and FEATURES.md lists them.

## FIXED (file: what, checked against)
- DEVELOPMENT.md:
  - glossary DSCLOG2 (ravager.py PATCHED_EXE/HELPER_EXE, ravlog HDR_SIG)
  - architecture sequel line (RESOURCE_COPY, SCRIPT_COPY, OBJECTS_COPY)
  - folders: RAVAGER.md, pages.yml (.github/workflows)
  - release `main` to `obsidian-edition`
  - unicorn list duplicate
  - command list `play --ravager` (__main__.py, the .bat)
  - module map, 41 rows (each docstring's first line)
  - checklist duplicate step 3, new step 4
  - header example +1901 (dsclog.asm hdr)
- DEVELOPMENT-INTERNALS.md: the limits' text and table, install and padding, DSCLOG2 "Now" line (nasm map
  of the committed source, byte-identical).
- DEVELOPMENT-SCREENS.md:
  - "More saves": the sequel paragraph moved after "How"
  - the panel: #373 line (dsclog2 VIEW_AGAIN)
  - engine order: #364/#367 (launch.py)
  - Windows/macOS status (CHANGELOG, README known issues)
- DEVELOPMENT-CONTENT.md: inventory paintings paragraph and #371 (inventoryart.py, dsclog*.asm).
- DEVELOPMENT-RULES.md: Contents entry for Item weights.
- No heading was changed, so no anchors moved.

## PROPOSED (not done)
1. A contributor home for the sequel. Either a DEVELOPMENT-RAVAGER.md, or move the contributor halves of
   playtest/RESEARCH-RAVAGER{,-RECORDS,-SCREENS}.md into the DEVELOPMENT pages. The sequel's
   architecture (ravager.py, the port's steps, the transfer, the copies) is now only in playtest research
   notes, which have no `###` sections to link to. Those notes also mix test recipes with design.
   Structural, so not done.
2. CONTENT: take the shine, icons and glow bullets (lines ~281-363) out of "The game's spells" into a
   "## Magic items' shine" section with its own Contents entry. Point the module map's ravshine, ravicons
   and ravglow rows at it (they link "The game's spells" for now).
3. INTERNALS DSCLOG2 section: cut the old resident_end chain (59,925 to 51,616, 65,311, 57,440) and the
   592-byte pass note, keeping only the "Now" line.
4. RAVAGER.md (a player page) cites `dsloader/ravgear.py`, `dsloader/shopstock.py` and `ravquests.py`.
   This is contributor detail on a player page, and it is not my file.
5. The DSCLOG2 segment margin is down to 160 bytes over test_dsclog2_room's 2 KB. This is for the code
   owners, not the docs.

## UNVERIFIED
- DOSBox-X on Windows "a fuller play is under way": taken from the CHANGELOG, not checked.
- The narrative numbers in DSCLOG2's section that I did not rebuild for (the 83,392 bytes free in upper
  memory, 4,151 paragraphs, 2026-11-27).
- The "43 tests more" claim in the release steps (needs the game's files).

## Outside my files (for the lead)
- playtest/RESEARCH-RAVAGER-AUDIT.md:196 links `#a-control-run-rav_skip`, an anchor that does not exist.
- test_manual and test_patchnotes up_to_date fail because of other helpers' edits to player pages. The
  manual needs regenerating. Every other test in the brief's set passes.

---

# Part: screenshots

Every picture in `docs/` (67 at the top, 277 items, 189 + 192 creatures, 320 class-outfit stills) was listed with
its date and references; every top-level picture was opened and compared with its text and the code.

- **Missing pictures:** none; no picture link goes to `blob/main`. **Orphans:** none at the top level;
  `docs/class-outfits/equipment-staged-map.png` (referenced only by a playtest log). Items and creatures: none.
- **Retaken in this round:** `options.png` (squares in reach's label, the sequel section's Shattered Lands' screens
  box; every label checked against `viewer.py`), `save-pages.png` (QUICK button). **Added:**
  `ravager-save-pages.png`.
- **Stale, most misleading first** (all now on DEVELOPMENT.md's release retake list):
  1. `weapon-picker.png`: the level-up window with sixteen slots; it has four rows of six.
  2. `kalzith.png`, `kalzith-body.png`: Gerakis's inventory without his class painting; old figures.
  3. The Effects pictures (`effects-charges`, `effects-weapons`, `new-spells-effects`): old small figures.
  4. Map pictures before the outfit colour rounds: the listed ones plus `floating-names`, `floating-charges`,
     `hit-chance-hover`, `squares-in-reach`, `picture-modes`, `fogbolt`, `show-usable`.
  5. The squares in reach, hidden by default since #369, show in every fight picture: retake with them hidden.
  6. `ravager-small-portraits.png`: taken before the empty frame's emblem.
  7. `docs/class-outfits/human-inventory*.png` (galleries, not shipped): before #285 and #370.
- **Fixed alt text:** README's `dicelog.png` (it described an older round), FEATURES' `save-pages.png` (QUICK).
- **Format:** 13 pictures are RGB (PNG8 would halve them); `wand-charges.png` and `new-spells.png` were scaled
  with smoothing; `show-usable.png` is 640x480 where the other map pictures are 640x400.
- **Duplicates:** `weapon-of-choice.png` in KITS and WEAPON-SPECS with the same alt.
- **Sequel pictures that could go beside SL's** (in `playtest/logs/img/`, to convert to 320x200 at 200%):
  weapon of choice, Alt's rings, the combat log (and L hiding it), the creation screen with no class, shadows, dust,
  see-through, Whirlwind, the miss labels, the outfits on the map, the Effects panel.
- **Missing:** no picture of Dark Sun Recompiled's picker in the README.
