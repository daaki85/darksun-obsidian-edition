# Changelog archive

Pull requests #1 to #487 (Obsidian Edition 1.0.0 to 2.20.0) as the [changelog](CHANGELOG.md) recorded them, newest first; newer ones are in the changelog. A release's line is its entry's **Release** bullet.

## Pull request #487 ([merged 2026-11-30](https://github.com/daaki85/darksun-obsidian-edition/pull/487))

Obsidian Edition 2.20.0 ([release notes](release-notes/v2.20.0.md)).

**Docs: the release made level** (this pull request). The release's own work (branch
`claude/release-2-20-0-prep`): the version is 2.20.0 in `dsloader`, the patch notes and the front page, and the
release notes, the patch notes and this changelog are level with every pull request merged up to #486. **Docs:** the
release notes gain the sequel's added items and their carriers (#445, #447, #450), its items' names (#452), its timers
on the game clock (#449), the logos skipped by a click (#434), the Chitinward (#454), the rangers' rest cures (#459)
and the manual's new pages (#460, #461, #462); the patch notes gain the Chitinward, the sequel's Ring and Cloak of
Protection and Robe +3, its items' names and its Ioun Stone; the lines below for the pull requests that came without
one.

**Changed: softer magic item glows, in both games** (#485, branch `claude/softer-item-glows`; the owner's ask,
2026-11-30: the glows were too strong). A Loader glow lights at most 15% of an icon, as sparks spread along it, the
stock games' look (`icons.glow`, `icons.shining`, `namedicons.sprite`); smaller glows are unchanged. Spell arrows glow
at their heads, the Chill Arrows in ice blues, the Vampiric Arrows in the cycled violet. About 85 Shattered Lands
icons and 73 of the sequel's pictures change, and `docs/items/` with them.

**New: Gravis UltraSound patches for Dark Sun Recompiled** (branch `claude/gus-patches-option`; the user's go,
2026-11-30, for darksun-recompiled issue #1). The Options tab's Picture and music section has **GUS patches (Dark Sun
Recompiled only)**: a folder of GUS patches (Gravis's `ULTRASND\MIDI`) or a TiMidity `.cfg` (freepats, eawpats),
remembered as `gus_patches` and given to the recompiled program as `DS_GUS_PATCHES` (`launch.recompiled_env`), which
then plays Shattered Lands' GUS music from them (darksun-recompiled #42). DOSBox and DOSBox-X are not given it.
**Docs**: FEATURES (Picture and music), DEVELOPMENT-SCREENS.

**Fixed: five of the sequel's weapons usable by Shattered Lands' classes** (branch `claude/magic-weapons-by-class`;
the user's ask, 2026-11-30, "fix them first"). Bloodletter, the Promere Hammer, Jasmine, the Crystal Sword and the
wooden long sword (Agafari Sage) kept SSI's class lists: now Shattered Lands' metal long sword's, metal mace's and
obsidian two-handed sword's, and for the wooden long sword (none in SL) its wooden weapons' (an earth or water
cleric's). Bloodletter's type also has the armour bit, so thieves and druids were refused it: DSCLOG2's
`ARMOUR_TYPE` and `restrict.is_armour` no longer count a weapon as armour (one byte). Dark Sun Recompiled needs
its usual converge. **Docs**: the player's guide has the sequel's magic weapons by class; ITEMS names Agafari
Sage and Sandstrider in its sequel table.

**Changed: the Pay Schedule takes an INT roll** (branch `claude/pay-schedule-int-roll`; the user's ask, 2026-11-30: the
thief's read languages first, INT a roll that a cleverer character makes more often). Before, INT 17 read it at once; now
a thief rolls read languages first, and anyone it fails rolls a d20 no higher than INT less 16 (5% at INT 17 to 30% at
22, never below 17) at each look (`ravscripts.PAY_INT_LESS`). Reading it sets nothing the story checks. **Docs**:
FEATURES, DEVELOPMENT-RULES, the player's guide, the 2.20.0 notes.

**New: thieves read old writing, in both games** (branch `claude/read-languages-writing`; the user's ask, 2026-11-30:
"Do the story writing for read languages", "make sure it won't break something"). Three script detours roll the game's
own read languages check where the story has writing not everyone reads: Shattered Lands' slime book (GPL 56, before
only a cleric, druid, preserver or psionicist), the sequel's Pay Schedule (GPL 38, before only INT 17) and Zydeko's
shelf (GPL 220: once a game by number 163, a thief reading the old quake records earns 500 XP and a Stone Skin scroll,
the user's choice). The story's own readers read as before and no story flag is set earlier. The game's thief skill
routine adds INT's adjustment for read languages in both helpers (DSCLOG `RL_INT` in `PROBE_BELT`, 16 bytes past the
segment's margin now; DSCLOG2 in `BELT_SITE`), and the Effects screen's `READ LANG.` line is every thief's, not a
Shinobi's alone. Dark Sun Recompiled needs its usual rebuild for both games. **Docs**: FEATURES' new "Reading old
writing", the player's guide, KITS.md, HOW-THE-GAME-WORKS, DEVELOPMENT-RULES, the patch notes and the 2.20.0 notes.

**New: INT adjusts thieves' read languages, in both games** (branch `claude/int-read-languages`; the user's ask,
2026-11-30, the DEX table's steps, capped at find/remove traps' +17): −15 at INT 8 or less, −10 at 9, −5 at 10, 0 for
11-17, then +5, +10, +12, +15, +17 for 18-22. Neither game's scripts roll read languages, so it changes a Shinobi's
scroll roll and the Effects screen's `READ LANG.` line. Shattered Lands' chance is the Loader's
(`game.int_read_adjustment`); the sequel's DSCLOG2 `SH_READ_LANG` (`RL_INT`, its table in the tail: 64 bytes of the
segment). Dark Sun Recompiled needs its usual rebuild for the sequel. **Docs**: the player's guide's thief tables, the
features page, KITS.md, DEVELOPMENT-RULES, the patch notes and the 2.20.0 notes.

**New: the gythka's piercing attack, in both games** (branch `claude/gythka-piercing-attack`; the user's ask,
2026-11-30, with *Thri-Kreen of Athas*' rule). The first gythka swing of each round is a called shot at −4 to hit;
its hit pierces the foe's hide, every attack on it then against an AC 1 worse till the fight ends, a wound a hit,
never worse than AC 10 (the user's choices: the wound to the fight's end, the −4 kept, the +1 initiative left out).
Anyone with a gythka, any foe. DSCLOG and DSCLOG2 (`PIERCE_SWING`, `PIERCE_HIT` on the cahulaks' sites, SL's in the
tail), the dice log's `-4 piercing attack` and its `pierces` line. Dark Sun Recompiled needs its usual rebuild.
**Docs**: the features page, the player's guide, the dice log page, RAVAGER.md, the patch notes, the 2.20.0 notes,
DEVELOPMENT-RULES and the helpers' limits.

**Changed: missile weapons shoot at the books' rates, in both games** (branch `claude/missile-rates-books`; the
user's rule, 2026-11-30: "they shouldn't be off"). A specialist's rate of fire is Player's Option: Combat & Tactics'
(the bow 2, 3, 4 a round by 1-6, 7-12 and 13+, was 3, 4, 5; the staff sling 1, 3/2, 2, was 3/2, 2, 5/2; darts 4,
5, 6, was 3, 4, 5; the sling and javelin as before) and Thri-Kreen of Athas' for the chatkcha (anyone else's 3/2,
2, 5/2 as before; a thri-kreen's 3, 4, 5, was 5/2, 3, 7/2: DSCLOG's and DSCLOG2's `KREEN_AT`). A warrior's missile
weapon of a kind not chosen keeps the weapon's own rate, as AD&D (from 7th level it shot a band behind a
specialist). A grand master still shoots once more a round (C&T). The Loader's figures follow
(`specialize.MISSILE_RATES`, `KREEN_RATES`). Both helpers change, so Dark Sun Recompiled needs its usual converge.

**Changed: every missile weapon throws or shoots at least once a turn, in both games** (#472, branch
`claude/missile-shots-label`; the user's rule, 2026-11-30). The sequel rates darts, the net, the throwing dagger and
arrows at one shot every two rounds, so in every other round the shot was lost, with or without an attack of
opportunity before it. The helpers (DSCLOG `probe_attacks`, DSCLOG2 `missile_floor`) now raise a missile's rate to
one a round, and the Loader's hit chances follow (`game.MISSILE_LEAST`); the sequel's own darts (type 38, Darts
and Darts +1) are rated 2 a round, as SL's darts (`ravager.RAV_RATES`, `RAV_SKIP=dart_rate`). No SL weapon is rated below that, so SL
plays as before. The helpers change, so Dark Sun Recompiled needs its usual converge.

**Fixed: the attack pointer's chance over a far enemy is the missile weapon's** (#472): a thrown weapon needs no
quiver (`quiver.loaded`), so darts no longer showed the hand weapon's chance.

**Changed: a halfling's +1 to hit is the sling's and the staff sling's alone, in both games** (#470, branch
`claude/halfling-sling-only`; the user's rule, 2026-11-30). #395's fix gave it for any thrown weapon and any
that shoots without ammunition (the chatkcha, javelins and darts; in the sequel the net, the Spirit Hammer and the
Rainbow as well), and by the first such weapon the game's finder met, not the one the attack was made with. The
Loader's patches (`halfling_sling`, `halfling_sling_types`, in place of `halfling_weapon` and `halfling_thrown`)
now read the item type of the weapon of the attack from the attack set-up; the dice logs' `+1 halfling` and the
THAC0 shown follow (`game.halfling_shot`). The patched programs change, so Dark Sun Recompiled needs its usual
rebuild. **Docs**: the player's guide's race table, Game bugs, the dice log page, the patch notes and the 2.20.0
notes. [Played in both games](playtest/logs/2026-11-30-halfling-sling.md).

**New: the Chitinward, armour only a thri-kreen can wear, in both games** (#454, branch `claude/thri-kreen-armour`;
the user's ask, 2026-11-30). Chest, arm and leg pieces of chitin, the one armour the game's thri-kreen rule lets a
kreen put on (anyone else is told they can't use it), not armour to the class rules, so a druid kreen wears it. In
Shattered Lands a +1 set (2, 1 and 1 better: AC 5 to 1), worn by the champions' Tohr-kreen; in Wake of the Ravager a
+2 set (3, 2 and 2: AC 5 to −2, the chest with Free Action), carried by Gamemaster Yiss. Both glow green.
**Docs** (branch `claude/chitinward-champion-docs`): People's champions table and the champions' bout in Features
name the Tohr-kreen's set; DEVELOPMENT-CONTENT.md has a section on it.
[Played in both games](playtest/logs/2026-11-30-chitinward.md).

**Changed: Kalaobuta's book and club when a charm ends her fight, in the sequel** (#474, branch
`claude/ravager-kalaobuta-reload`; the owner's choice, 2026-11-30). Charmed, she left with the Pebble to Boulder book
and her Toothed Club +2; a script detour in GPL 133 (`ravscripts.py`) now drops both where she stood, as her death
does. Played both ways, killed and charmed.

**Fixed: Kalaobuta's fight after a load, in the sequel** (#469, branch `claude/ravager-kalaobuta-reload`). The curtained
cabinet's portal in Tyr's Templar building (GPL 300) moved the party into the meeting room without setting the view's
limits, which each save slot keeps, so after a load from a slot made in the east wing the meeting never began (a stock
bug). The `portal_view` detour (`ravscripts.py`) sets the region's sector and whole map first, as the game's other
in-region moves do. GAME-BUGS.md has its row; [played](playtest/logs/2026-11-30-ravager-kalaobuta-reload.md), with the
`ravager-oberhan-done` save.

**Fixed: DSCLOG, DSCLOG2: the formation sites' skips** (#429, branch `claude/formation-skip-fix`). #414 counted
`FR_OUT_SKIP` and `FR_SKIP` from the site's end, not from just past its number as every other skip, which left the
direction flag set after `formation_out` and the stack 4 bytes high on `formation_site`'s "goal already" path (the
recompiled program's opening bout crashed about 83 s in). Played in both games in DOSBox.

**Docs: the sequel's redrawn figures in the manual** (#456, #458, #460, #462; branches `claude/drake-redraw-gif`,
`claude/danya-figure-row`, `claude/ravager-redraws-section`, `claude/drop-unplaced-creatures`). RAVAGER.md has a
section on the figures redrawn in Shattered Lands' style: 16 monsters before and after, the Crypt's skeletons rising,
the skeleton warrior and umber hulk, the furniture's squash, the air drakes and the Aurumvorax as GIFs; FEATURES.md
a short entry under Graphics. The six creatures the sequel defines but never places (Danya, Jhathar, Jumper, the
halfling Prisoner, the Fleeing Dwarf and Human) are off the creatures' table.

**Docs: the backstab from hiding as a GIF** (#457, #463; branches `claude/backstab-gif-manual`,
`claude/remove-see-through-still`). FEATURES.md's See-through figures shows the trailer's backstab from the shadows,
in place of the arena still.

**Dev: play logs and saves** (#440, #453, #455, #464; branches `claude/recompiled-ravager-offices`,
`claude/aoo-recompiled-play`, `claude/ravager-aurumvorax-save`, `claude/ravager-templar-quarter`): the sequel's
offices leg and its Templar quarter on DOSBox and the recompiled program, attacks of opportunity played on the
recompiled program, and the `ravager-aurumvorax` play-test save.

**Docs: Outfits and portraits, a page of the manual** (branch `claude/manual-outfits-portraits`; the owner's ask,
2026-11-30: the manual had no section on the class outfits or the inventory paintings, only links to the galleries on
GitHub, which the release zip leaves out). [OUTFITS.md](obsidian-edition/OUTFITS.md) (`outfits.html`): which outfit a
character wears, a count table, and every race's outfits on the map and paintings on the inventory, both games;
Features, Wake of the Ravager and the start page link it. Its 22 pictures (`docs/outfits/`, under 1 MB) are drawn by
`dsloader/docoutfits.py` from the game's files with the Loader's own code; `tests/test_docoutfits.py` holds the page's
counts, class lists and pictures to the rosters.

**Changed: a ranger casts its cures at a rest, in both games** (branch `claude/ranger-rest-cures`; the user's ask,
2026-11-30). The rest's first pass (Resting as in AD&D) counted only clerics' and druids' levels (Shattered Lands'
5B8:B1h and B6h, the sequel's classes 1-8 and 19), so a ranger's priest slots were left unspent at a rest. Now a ranger
casts at its casting level (its level less 7, a Seeker's less 5, a Justifier's less 9), in party order with the
clerics and druids and before Cell Adjustment; its level never counts for the rest's free cures (5th-level clerics
and druids). **Dev:** DSCLOG's `RP_RANGER` (SL's segment 80 bytes more: 576 left, 320 past the margin) and DSCLOG2's
`RP_PRIEST` AH, `RANGER_DROP`, `RANGER_MOST` (48 bytes of its segment); tests/test_group4.py `test_rest_ranger`, the new
tests/test_ravrest.py. [Played in both games](playtest/logs/2026-11-30-ranger-rest-cures.md).
**Fixed** on the way: the sequel's dice log put a rest's Cell Adjustment healing down to the cure cast before it
("regains 3 HP from Cure Light Wounds"); a rest's cast line now names the healing that follows it (`dicelog._rest`).

**Added: names for the sequel's items of a power of their own** (branch `claude/ravager-item-names`; the user's ask,
2026-11-30). The sequel showed "Longsword", "Dagger", "Gloves", "Boots", "Amulet", "Ring", "Helm" for them; DSCLOG2's
ITEM_NAMES had room (160, the mod's 56 and the keepsakes'), so its last 16 are `ravager.RAV_NAMES` and the keepsakes end
before them. Agafari Sage (685), Sandstrider (688), Drakeclaw Glove (680), Ranger Boots (1603), Scarab/Protectn
(30010), Ring/Strength (31200), Cloud Helm (805), the Robe +3 the Dusk Robe, and the transfer's Rings, Belt and Helms
their Shattered Lands names (31205-31208, 836, 844, 837): the object mend `item_names`, ravgear's copies and the
transfer's items (`ravobjects.named`). New games and new transfers; Shattered Lands unchanged. Not played.

**Docs: the attacks a round table to 13th level, and a ranger's spell slots in the guide's tables** (branch
`claude/attacks-table-level-13`; the owner's asks, 2026-11-30). [The attacks a round
table](obsidian-edition/WEAPON-SPECS.md#attacks-a-round) stopped at 7th to 10th level, with the 13th-level rates in a
line under it. They are a column now: the level ranges are the columns (1–6, 7–12, 13+) and the three weapon groups
(melee; bow and darts; sling, staff sling, chatkcha and javelin) are sections of the one table, since three more
columns ran off the side of the manual's page. 13th is the last step with level: both programs set a warrior's
attacks in one routine, one more half at a level above 0, 6 and 12 (Shattered Lands' 875DFh, the sequel's 952C5h),
and the mod's rates (`specialize.MISSILE_RATES`, `expert_attacks`) end there too; past it only skill moves a rate (a
fighter's second weapon spec at grand mastery, 21st). Only the sequel reaches the last column. [The spell slots
section](obsidian-edition/MAGIC.md#spell-slots) had a ranger's slots in two sentences; both tables have a
Ranger column now: Shattered Lands' to its 10th level (1 at 8th, 2 at 9th, 2 1 at 10th, the game's own count), the
sequel's from 11th (to 3 3 3 from 16th), with the lines that a ranger has none for WIS and casts at its level less 7.
The sequel's "without the mod" line now has the 4th-level slot the game's own rule gave a ranger at 14th. **Dev:**
`test_specialize.AttacksTableTests` holds every cell of the attacks table to the rules and reads the three steps in
both programs; `test_tables.GuideSlotTests` holds the guide's three slot tables (WIS's too) to `tables.py` and the
games' own rule, whose tables it reads in both programs where their slot routines read them (5E4C2h, 62A10h).
**Changed: the sequel's story timers run on the game clock, with more time** (branch
`claude/ravager-timers-game-clock`; the owner's choice 2026-11-30, the limits approved by them). The volcano's
countdown, the escape after it and the earth temple's hours counted passes of their scripts, so they ran with the
computer's speed, stood still in the Look pointer and the menus, and were short enough at the GOG speed for the
walkthrough to call the hardest impossible. Both games' clocks are the same code (real time: 1.5 game seconds a
second with the walk pointer up, a minute a round, a rest's hours), so the change is the sequel's scripts alone
(`ravscripts.py`): the volcano 4 h / 3 h / 2 h 30 / 2 h by difficulty, the escape 90 / 75 / 60 / 45 min, 30 min
left back in the temple, the red flash at each quarter kept, the fire ring's rest still sets off the eruption; the
temple's hours from the clock (a rest's hours count once), its crafts 4 hours where they took 24 (Kell's progress
lines and the craftsmen's "a day or so" to match), Romila's wait 6 to 15 minutes. Aravinda, the Cup of Life and
Shattered Lands unchanged. The game's own scripts use long globals 1-15; the clock's marks are 18 and 19.
`test_game_clock_timers` holds it. RESEARCH-CODE.md's "the clock stands still while the party does" was wrong and
is corrected.

**Added: a Ring of Protection +3 and a Cloak of Protection +2 in the sequel** (branch `claude/ravager-protection-gear`;
the user's ask, 2026-11-30). Shattered Lands' Ring and Cloak of Protection +1 (the ring the sequel's Ring type 45, the
cloak the mod's type 103: DSCLOG2's PROT_RING and PROT_CLOAK count them for AC and saves as AD&D has it) with a bigger
plus, their names, pictures and glows, 15,000 a plus (`ravgear.MAGIC`). New games: the ring on Raenika in Kalak's
pyramid, the cloak on Keign on the Silt Sea Islands, both killed on the story's path (the walkthrough). Shattered Lands
has only the +1s, so a transferred party can't bring a second. With them a third robe after SL's Ashen and Veiled
Robes: a Robe +3 (the mod's robe type, the Veiled Robe's powers by its plus and AC 3, the sequel's name "Robes"), on
Fermin at the Crypt's door. Each new item's carrier checked against the user's rule (people the party fights, its
shops, chests and bodies it loots; optional places count): the Cahulaks +1, Polearm +1, Arrow of Harm and the plain
weapons on friendly people (Alhena, a VA guard, Surrakina, Humbleton's halflings, Irma, Jumah, Dhukkar, Arslan, a
Thief never fought) moved to Draxans, templars, a gladiator and Tantris. Not played.

**Docs: the sequel's armour and worn items in Shattered Lands' groups** (branch `claude/sequel-worn-item-groups`;
the owner's ask, 2026-11-30). [The items page](obsidian-edition/ITEMS-RAVAGER.md#body-armour-in-the-sequel) had one table,
"Armour and worn items in the sequel", whose Material column was a dash for twelve of its 23 rows (the bracers, the
belt, the boots, the cloak, the amulets, the Ioun Stone, the Circlet and the ring). It is five now, each with the columns of Shattered
Lands' table of the same name: body armour, arm and leg armour (a Slot column), head (the Circlet of Clarity with the
helms, its material "none (not armour)" as Shattered Lands' circlets'), shields and gloves, and other worn items (a
Slot column in the material's place: head for the Ioun Stone, then arms, waist, feet, cloak, neck, finger, each read
from the item type's place on the body in the Loader's copy of `OBJEX.GFF`). Promere's Armor and the Scale Armor +1 were a row for the three pieces; each piece has its row and its
own icon (four new pictures, `docicons.RAV_ICONS`: objects 804, 803, 850, 851). The mod's Bone Helm and AC 8 bracers
have their icons and an Item cell, where the name stood in the Icon column. The Net +1's material reads "none", as
the Silk Armor's. No row's facts change.

**Changed: the sequel's Darts +1 shows the sequel's own darts, the same in both games** (branch
`claude/sequel-darts-own-picture`; the docs review's open question, the owner's choice 2026-11-30). The picture #392 gave it was
the Loader's stand-in drawing (17 by 16), beside darts of the sequel's own drawing (15 by 11: what a party brings from
Shattered Lands). Now it is the sequel's own darts with their points and their flights in the green
(`ravicons.OWN`), read from the sequel alone: without Shattered Lands it had no green at all. Shattered Lands'
Darts +1, drawn from the same picture when the sequel is found, has its flights in the green too (two pixels more),
so the item is one drawing and one glow in both games. Seen in the sequel ([the
log](playtest/logs/2026-11-30-ravager-darts-plus1.md)): in the inventory, its item box and View Character, the points
and flights shimmering green and nothing else; Shattered Lands' picture is checked in the Loader's built copy. The
[items page](obsidian-edition/ITEMS-RAVAGER.md#plain-weapons-and-armour-in-the-sequel) no longer sends a reader to "a body"
for the sequel's plain darts: the one body that holds them (2204) is in Limbo's entity table alone and the one script
that names it (GPL 137) sends it to Limbo, so no play meets them (they have no picture either, and would show as an
empty slot: seen with a test edit). The review's other open call is answered with it: the guide's table of the room
left for a new class stays out, the rule and its two worked examples in its place.

**Docs: the note for Shattered Lands Enhanced set beside their own page** (branch
`claude/enhanced-note-community-report`; follows #441). Their list loaded on a second try, so [the
note](reports/community/2026-11-29-enhanced-kept-bugs.md) names each of the 37 entries as their page does, with file
offsets for the routines the list names by `sub_...` alone. It is shaped to what their `CONTRIBUTING.md` asks: [the
index](reports/community/README.md#for-shattered-lands-enhanced-2026-11-29) has their rules, what is kept out of the
text (the bugs whose leads were yuan-ti's, so nine more bugs and not 14) and a short text for an issue. The read
corrected three things of ours: script 62's place is 5749 decimal, the sound entries' places, and the 37 entries being
34 faults. [The bugs left alone](obsidian-edition/DEVELOPMENT-INTERNALS.md#the-games-bugs-left-alone) have the
corrected places, and one more: the roster's DELETE leaving its file open. Still not sent: the owner's call.

**Docs: a draft note for the makers of Shattered Lands Enhanced, with the notes for OpenDS and yuan-ti** (branch
`claude/enhanced-note-community-report`; the owner's ask). `reports/community/` has the project in its list and
[the note](reports/community/2026-11-29-enhanced-kept-bugs.md): what became of each of its list's 37 entries, what
our reading adds to the nine fixed and the four fixed before, why nothing reaches 19, where SSI's sequel has a
routine mended, and 14 more of the program's bugs with their places. Not sent: that is the owner's call, and their
list is to be read again first (GitHub limited the fetch that day).

**Changed: a click skips the opening logos at once** (branch `claude/sl-splash-click`). The owner found a click on
Shattered Lands' SSI logo did nothing, where Wake of the Ravager's intro skips at a click. The logo is one long hold in
the scenes' wait, which looked at nothing pressed, so the click ended the scene only once the hold was over. Each tick
of that wait is now a scene step for the mouse (DSCLOG's CINE_WAIT), so a click ends the SSI and AD&D logos and any
scene's hold there and then; keys skip as before. The grey screen after the skipped logos (about 5 seconds, the stock
game's too) was the game held while the intro's song faded out: a script's song change now fades over 1 second, not 5
(the owner's ask; Wake of the Ravager's script command for it does nothing, so it never waits). Played
(playtest/logs/2026-11-29-splash-click.md).

**New: the USE screen shows a psionicist kit's PSP cost under the pointer, both games** (branch `claude/kit-psp-hover`).
A power's line under the pointer read the powers' table, so a Mind Bender, Kineticist, Titan Mind or Wasteland Seer saw
the cost before the kit's change, though a use took the kit's. SL's `PSP_HOVER` (site `PSP_HOVER_SITE`, 890A1h) and
DSCLOG2's (site 109, 97135h) give the kit's cost for the character on show (`KIT_PSP_OF`), as the use does.
Emulated: test_dsclog `test_psp`, test_ravkits `test_psp_cost`.

**Fixed: the sequel's rest cures by sphere, and four checks of "a fight"** (branch `claude/ravager-parity-followups`).
DSCLOG2's RP_FIND asks the game's own 62C00h (RP_KNOWS, as the USE screen's list does, the kits' sphere hooks in it)
before a priest casts at rest, as SL's RP_KNOWS: an earth cleric no longer casts a druid's Neutralize Poison or Cure
Serious Wounds. REST_PRE, Turn Undead's new-turn reset, the Boots of Speed's AC and SWEPT_NOW read "a fight" from
DS:13FAh, which is the party not in one figure (PARTY_APART) and reads 1 on the map since the party is spread after a
load: the priests' rest pass had stopped. They ask PP_FIGHTING (the fight's state) as SL's do. Reflected Image has its
own icon on the Effects screen (EF_ICON, site 108). With the new items off, the sequel's two shops sell the AC 9
Bracers of Defense, not the leather bracer. Stale "not ported" comments put right. Played:
logs/2026-11-29-ravager-parity-followups.md.

**New: Shattered Lands' DUAL, kit and weapon-spec rules in Wake of the Ravager** (branch `claude/ravager-sl-gaps`).
Seven of the sequel's gaps closed, as SL's code does them (DSCLOG2): after DUAL a new warrior picks its weapon specs
at once, an Elementalist its second sphere, the window greys the classes a kit bars (sites 89 and 103) and a Healer's
sphere menu reads WATER ONLY; a dual-classed human's old weapon specs come back once the new class's level passes the
old (SL's `SPECIALIZED_BACK`); a creation pick left unmade goes to the kit's weapon first (`weaponchoice.kinds_for`'s
order); EDIT gives a kit back after the classes are changed and changed back. The save pages' code moved to the tail
for room. **Fixed:** the sequel's own party gets full spell slots only in a game just begun, not on a later load with
weapon specs or kits just switched on (code audit #427). Played: logs/2026-11-29-ravager-sl-gaps.md.

**Docs: Shattered Lands Enhanced credited with its link and its makers** (branch
`claude/shattered-lands-enhanced-credit`; the owner asked whether the credit was proper). The pages named the
project and said exactly what was taken from it, but none linked it or said whose it is, where yuan-ti and OpenDS
have had both from the start. The root README's Research credit and GAME-BUGS.md's opening now link [Dark Sun
Shattered Lands Enhanced](https://github.com/Arkana-Mechanika-Studios/dark-sun-shattered-lands-enhanced) and name Arkana-Mechanika-Studios, the 2.20.0 notes link it at both mentions,
DEVELOPMENT.md's Acknowledgements has its entry (it had none), and the patch notes' line on who found the bugs
links the credits. What was taken is as before: its list of the bugs it keeps, as leads, each read again in the
games' programs, and none of its code or text.
**New: attacks of opportunity, both games** (branch `claude/attacks-of-opportunity`). Player's Option: Combat &
Tactics' threatened squares as Daaki approved them: walking out of an enemy's reach draws its blow, and so do a
shot in the round an enemy came beside the shooter (at anyone but that enemy) and a bare-handed attack (but at an
unarmed character); casting doesn't. Blows a round by class and level, one a striker a mover till its next turn, a
character's one swing, a monster's whole set, free to the striker. R's squares in reach are red where a walk draws
blows, with the count over the member on hover. Always on. **Dev:** `aoo.py`, `test_aoo.py`; the sequel's squares
drawn by its tail (`SQUARES_T`); `aoo_unarmed`, `aoo_old` shared. Played in both games
([log](playtest/logs/2026-11-29-attacks-of-opportunity.md)).

**Docs: level with #427, and #422** (branch `claude/helper-sizes-in-docs`). #425 changed both helpers and #426 the limits'
table within the hour, and DEVELOPMENT-INTERNALS.md was left with the figures of the build before (DSCLOG.EXE
70,912 bytes and 720 of its segment spare, where the build has 70,880 and 1,440): they are the committed builds'
again, with no date of their own, and a day's measurement there gives that day's size, not its distance from now.
DICE-LOG.md names #426's memory line, DEVELOPMENT.md says a push with no installers' secret fails (#427), and the
2.20.0 notes say "more than 3,400 tests" and "the pull requests from #392 on", so neither wants a new figure at
every merge. #424, #426 and #427 get their entries, below. **Fixed: the Loader's line** for upper memory too
small for the see-through tables (#426) said "figures behind walls aren't seen through", which no part of the
mod does: it says the hidden and the invisible are drawn solid, and names Dark Sun Recompiled, where Shattered
Lands' helper gets no room for them, beside another DOSBox. **Dev:** `test_dsclog_room` and `test_dsclog2_room`
fail when the page gives another build's figures (`test_the_page_gives_this_builds_room`), and say which to write.
#422 merged while this was up: the test named its build's figures (its page gave 71,120 bytes and a segment's
image of 64,848, where the build has 71,104 and 64,144).

**Changed: one pick window at a time after DONE** (branch `claude/psionic-picks-after-weapon`). The owner's ask:
the psionic powers' window opened inside what was left of the weapon window. Both games now ask a new character's
preserver spells, then its psionic powers, then its weapon specs, and each window is taken away once its picks
are made: the helpers keep the creation screen in a block of XMS before each window and put it back after (the
game left a closed window's picture on the screen). Each helper's segment 48 bytes more (DSCLOG 1,392 free, DSCLOG2
3,504), the work in their tails. Dark Sun Recompiled's XMS copy reads and writes video memory (its own pull request). Played in both
games (playtest/logs/2026-11-29-one-pick-window.md).

**Dev: the helpers' room** (branch `claude/helper-memory-pass-2`; `reports/memory-pass-2026-11-29.md`). DSCLOG2's
header room (DSCLOG's fields the sequel lacks, +360 to +1813) holds three of its routines instead of zeros: its
segment 2,128 -> 3,552 bytes free. DSCLOG's Look box description (`LOOK_FULL`) moved to its tail, as DSCLOG2's, and
two routines into the header room it left: its segment 720 -> 1,440 bytes free. The report ranks what is left and
answers whether DOSBox-X must be required (no). New playtest tool `helpervars.py`.

**New: Wake of the Ravager** (branch `claude/ravager-true-thac0-saves`). The inventory panel and View Character show
THAC0 and the saves as they stand, as in Shattered Lands: the Loader's numbers (the weapon in hand, gear, spells) in
DSCLOG2's tail, asked for fresh as a screen is drawn; each weapon's THAC0 at the end of its damage line (site 104);
a thief's skills with its kit and spells; a ranger's move silently and hide in shadows. The sheet's numbers come back
with the Loader silent. Off the gap list in RAVAGER.md. Tests: `test_ravstats.py`. Both games: the THAC0 at the
top (STATS +1) is the base THAC0 now, the creature's, not the main weapon's again (the user's ask: each weapon's is on
its line).

**Docs: the game-file tests run on GitHub now** (branch `claude/docs-game-tests-in-ci`). The owner set the
`INSTALL_FILES_TOKEN` secret, and the tests workflow's `game-files` job ran the whole suite with both games' files
on #421's head: 3,427 tests, OK. CLAUDE.md and DEVELOPMENT.md say the secret is set (a pull request from a fork
still gets none, and the job then skips, passing), and DEVELOPMENT.md says which command counts the tests: the
2.20.0 notes gave pytest's count (3,709, which runs inherited and imported test classes again) and give the
repository's own command's now (3,427), with the word that the tests pass on GitHub's machines with the games'
files too.

**Docs: the seventh review** (branch `claude/docs-review-round-seven`; `reports/docs-review-2026-11-29-round-seven.md`).
One reviewer read the player pages in full and across each other, with the code, the data and the tests beside them.
Wrong facts fixed: RAVAGER's "nothing is missing in the sequel" (eight things are, now listed), the sequel's own
party's weapon specs, grey hair in the sequel, the quest count (47, and 43), the material of the sequel's clubs, bows
and slings, the sequel's Rock (1d4), the helpers' sizes, the first start on Dark Sun Recompiled ("a few minutes,
once"), the screen of the EXP line (View Character), and the contributor pages' word that the sequel has no kits,
weapon specs, starting gear or new spells. Structure: RAVAGER's "The mod in the sequel" says only what differs (15.2 KB
to 9.2 KB), one table for the cap's left-over XP and the sequel's spell lists as differences in the guide, the patch
notes' sequel section grouped and each bug-fix group saying which game, FEATURES' sections in the Options tab's order,
the releases 2.12.1 to 2.17.1 moved to `CHANGELOG-archive.md`. The bug list: a column for how each of the sequel's bugs
stands in Shattered Lands, five rows it lacked (the sequel's opening party's spell slots among them), the patch notes
naming the nine fixes found from the Enhanced list; the race table has the halfling's +1 with a sling or a thrown
weapon and a thri-kreen's paralysing bite from 5th level. Contributor pages: how the sequel's own party is fitted, the
sequel's weapon picks, new spells, kits' gear, starting gear, thief gear and bracers (AC 9, 8, 4, 2), the sequel's item
box line, the code in DSCLOG2's tail, the tests' command with both games' files, and the checklist's word on the
game's bugs left alone. Pictures: the Crystal Rod's icon, the Tarrasque's front half, two of RAVAGER's comparison
pictures cut to what is now. The 2.20.0 release notes and the patch notes brought up to #420 (members kept off people's
feet, Gerakis's gythka hand, the dice log after RECALL), with the entries this section lacked, and both games played
under DOSBox-X on Windows said in every page (the owner's plays; only macOS is untried). The helpers' sizes after
#414: DSCLOG 70,912 bytes, its upper memory 34 paragraphs spare (2 past the test's margin: the next change that adds
to it frees room first); DSCLOG2 82,192. The item box test's step list (#411's commit) comes with this branch. No
change to the game; in the Loader only a help text, comments and the docs' generators.

**Fixed: the dice log after RECALL** (branch `claude/dicelog-recall-hp`). RECALL on the creation screen rolls
no die, so the dice log said nothing and its last hit points line was the last roll's, not the recalled one the
character gets. It now gives the recalled roll's lines again (a roll changed by clicks before STORE: its scores and hit
points in one line), and in Wake of the Ravager, whose hit dice come as level lines, each roll ends with the hit points
the screen shows. Both games; the Loader only, no helper byte. Played (playtest/logs/2026-11-29-dicelog-recall.md).

**Changed: Gerakis starts with the gythka in his weapon hand** (branch `claude/gerakis-gythka-main-hand`). The
owner's ask: Shattered Lands' own party's Gerakis (his club made a bone gythka with the half-giants' rule) now has the
gythka in the right hand, the one the attacks a round count for (1.5x on its DAM line), and the long sword in the
left, in a new game. Wake of the Ravager's Gerakis carries two long swords, no gythka: nothing to change there.
Played (playtest/logs/2026-11-29-gerakis-gythka-hand.md); `docs/default-party-gerakis.png` retaken.

**Entries missing from this section until now** (merged 2026-11-29 with no entry), each in short:
- **Fixed: party members kept off people's feet** (#414, both games; the owner saw Gerakis drawn half inside Reyhan in
  the sequel's Roost). Someone standing where squares meet marks only one of them as taken, so a member following the
  leader could stop on another, and a member whose own square was taken walked up to the leader and stopped in the
  leader's figure. While the party walks, every square under such a person's feet counts as taken, and a member with
  no square of its own takes the free one round the leader nearest it; nobody else is moved. `FORMATION_IN`,
  `FORMATION_OUT` and `FORMATION_SITE` (`dos/shared_routines.inc`; DSCLOG2's sites 105 to 107); DEVELOPMENT-SCREENS.md
  has the routine. Played in both games (playtest/logs/2026-11-29-party-formation-npc-feet.md).
- **Fixed: nine bugs of the original games, found from Shattered Lands Enhanced's list** (#395, #401;
  `reports/enhanced-kept-bugs-2026-11-29.md`). In both games: after a free attack the game looked up another
  creature's turn; a halfling never got AD&D's +1 to hit with a sling or a thrown weapon; a creature sent to someone
  measured its way to the wrong square; a talk menu of more than one page paged on from where the last one stopped;
  a spell's area was laid out with a gap at each square where a creature stood; View Character's EXP label lost its
  space. In Shattered Lands alone (the sequel's program has them right): Extra Hit Points' renewals looked in
  another effect's record; a monster could get a thri-kreen's paralysing bite by chance; the six recent spells'
  panel greyed a psionic power by the wrong number. GAME-BUGS.md has a row for each, and the patch notes their
  lines. #401 also lists the game's bugs left alone (DEVELOPMENT-INTERNALS.md), with the rule to fix one before a
  change that could reach it.
- **Fixed: the Dialogue tab keeps every reply on Dark Sun Recompiled** (#390, both games). The game flashes a chosen
  reply for about 7 ms on the recompiled program (27 to 40 ms in DOSBox), and the log's passes, 20 ms and more
  apart, missed many; the stats thread's millisecond look now notes each reply flashed. **Dev:** Shattered Lands
  played on the recompiled program from the sewers to Mikquetzl's temple, and its saves
  (playtest/logs/2026-11-29-recompiled-sewers.md).
- **Changed: the thri-kreen keeps its one painting on the creation screen with no class picked** (#397, both games).
  It was the stock figure there, so a female thri-kreen changed pose as a class was picked or dropped.
- **Fixed: the thri-kreen's painting has its two folded arms again** (#405, Codex's repair, both games): both right
  forearms had been joined at the upper arm's elbow (playtest/logs/2026-11-29-thri-kreen-arms.md,
  `reports/thri-kreen-portrait/`).
- **Dev: the sequel's last eight Shattered Lands engine fixes checked** (#388): Bless and Aid in melee, the
  archer's pointer after a kill, an arrow at a turned back, the roster's DELETE with the list scrolled and Absorb
  Disease played; the walls were played before, Slay Living's record was read and Negative Plane Protection is held
  by two emulated tests. GAME-BUGS.md's column for the sequel says which
  (playtest/logs/2026-11-29-ravager-unplayed-fixes.md).
- **Dev: the tests run in CI with both games' files** (#410): the tests workflow's `game-files` job on Linux, once
  the `INSTALL_FILES_TOKEN` secret is set (the owner set it on 2026-11-29; the job's first run with the games, on
  #421's head: 3,427 tests, OK). **The online manual's workflow builds and deploys in two jobs** (#408),
  so the deploy finds the site just uploaded.
- **Dev: the tests workflow runs on every pull request**, whatever it touches (#416): the tests read the playtest
  kit, the reports and the root's pages too, and a pull request that touched only `playtest/` had gone unchecked.
- **Dev: Shattered Lands played on both engines** from the bone crank to the Skull Temple (#413), with five saves for
  the kit (playtest/logs/2026-11-29-recompiled-sewers.md, `playtest/saves/README.md`).
- **Dev: Shattered Lands' helper counted against the upper memory the Loader really gets** (#426, the owner's
  choice): what DSCLOG keeps once installed (`UMB_KEPT`) is checked against DOSBox 0.74's block as `UMBPLUS.COM`
  moves it (`UMB_ROOM`, CA0Ah to F000h: 9,718 paragraphs, 1,536 more than before), and what it takes as it loads
  (`UMB_NEED`) still against the unmoved block (`UMB_PLAIN`), so it loads high on any DOSBox. Where a DOSBox's upper
  memory can't be moved and the see-through tables find no room, the dice log says so (`heapcheck.GHOST_LOW_LINE`).
- **Dev: the fifth code audit** (#427; `reports/code-audit-2026-11-29-round-five.md`), over #376 to #421. The tests
  workflow's `game-files` job now fails on a push or a run by hand with no installers' secret (a pull request still
  skips, passing), so a secret gone or expired can't leave `obsidian-edition` green with those tests unrun.
- **Dev: the trailer's tools and cuts** (#394, #396, #400, #406, #409, #412, #417, #418, #419, #424, #432, #435; `playtest/trailer/`).

**Changed: the sequel's bracers are Bracers of Defense** (branch `claude/leather-bracers`). The owner's calls
(2026-11-29): Wake of the Ravager's Bracers +1 and +3 are the mod's Bracers of Defense AC 4 and AC 2 (not armour,
every class, BRACERS/DEFNS+6 and +8), so they match Shattered Lands' and aren't outclassed by them; the Armorer and
a Salesperson sell Bracers of Defense AC 8 in place of the plain leather bracers, and the plain pairs its people
carry (the Runner, VA Members, a Guard) are Bracers of Defense AC 9. In Shattered Lands Kalzith wears and sells the
AC 8 pair. Every pair is priced as the *Dungeon Master's Guide* has them, 3,000 a point of AC (was 5,000). New
pictures: the AC 8 pair's laced leather cuffs and the AC 9 pair's plain hide bands, both shimmering green. A saved sequel game's Armorer and
Salesperson get the AC 8 pair beside their leather one; Kalzith's comes in a new game (played in both games:
playtest/logs/2026-11-29-leather-bracers.md).

**Thief-skill gear in Wake of the Ravager** (branch `claude/ravager-thief-skill-items`). The owner found the items
that raise thief skills in Shattered Lands did nothing in the sequel. Now, as in Shattered Lands, a worn belt adds 5
to picking pockets and opening locks in the game's own rolls, and the inventory's thief skills count a belt, a cloak
(+10 hiding), boots (+10 moving silently) and the Cloak and Boots of Elvenkind (95); the item box says so
("Hide +10", "Pick +5, Lock +5"). The owner chose two of the sequel's own to do more: its Boots (movement +6) +20 to
moving silently, and Elovan's Gloves +3 +10 to climbing walls. DSCLOG2's THIEF GEAR; room for it by moving four tables
to the helper's tail. Played (playtest/logs/2026-11-29-ravager-thief-gear.md).

**Fixed: spell slots on USE at the sequel's start** (branch `claude/ravager-spells-left`). The user's report: at the
start of Wake of the Ravager, Terrannus's USE screen at CLERIC LEVEL 4 showed SPELLS LEFT with nothing under it, and
Thy'rokh "PRI 1/2" with nothing cast. SSI's opening data starts the party with some slots spent (stock: Ar'Anda WIZ
3/4, Thy'rokh 6 5 4 1); the Loader now fills them as it makes the opening party ready, once, as Shattered Lands'
party starts full. And a level a kit empties but WIS fills (a Crusader cleric's 4th, from 7th level) was hidden,
though the game casts there: such a level now has its line, in both games. Played
(playtest/logs/2026-11-29-ravager-use-slots-start.md).

**Fixed: a weapon's dice ran into the item box's INFO button** (branch `claude/item-box-dice-fit`, both games). In Wake
of the Ravager a tall weapon picture (the gythkas, the two-handed weapons) pushed the box's text down a row, so a line
like the Bone +1 Gythka's `2D4+1/1D10+1` sat on INFO's row and ran into it (Daaki's find). The sequel's box now shows
those pictures 16 pixels at most, as Shattered Lands' does (DSCLOG2's `BOX_PICS`, the copies in the Loader's
OBJEX.GFF), so the line has its own row again. And in both games every item one carries now gets the small
picture when its own is taller than 16, not only weapons (Daaki: always room for the box's three rows): ten more
in Shattered Lands (a Genie Bottle among them) and 24 in the sequel (its quarterstaffs among them). And in both games a dice line that still lands on INFO's row and
would reach the button shows only the weapon's own dice (`2D4+1`), as the stock game's box
(DSCLOG's and DSCLOG2's `SIZE_PRE` now make the line before the game draws it; `SIZE_LINE`'s redraw is gone).
Played in both games (playtest/logs/2026-11-29-item-box-dice.md).

**Fixed: the sequel's thief skills line up** (branch `claude/ravager-thief-skill-column`). Wake of the Ravager's
inventory drew PICK..CLMB 3 pixels below STR..CHR, and AGE close above STR: the game draws the abilities where
Shattered Lands does (y 35h), not a row lower as DSCLOG2 assumed. Both now sit where SL's do (played, both games:
playtest/logs/2026-11-29-ravager-thief-column.md).

**The sequel's lost items, and materials as in Shattered Lands** (branch `claude/ravager-hidden-items`). The owner's
ask (2026-11-29): the sequel's items that are there only for SSI's transfer, or that no one gives, findable with the
sequel's stats, and its items of no material given one as Shattered Lands' were. Every holder in OBJEX.GFF and every
MAKE, GIVE, DROP and random pick in its scripts was read: 20 of its magic objects were in Limbo alone, two of them (the Wooden
Longsword +1 of INT +3, 685, and the Stone Dagger +3 of movement +1, 688) what CHARTRAN made of Draketooth and Dag's
Dagger. `ravgear.OWN` places them, each as the sequel has it, on its people, bodies and stalls (checked against the walkthrough, 2026-11-30: each on someone a usual playthrough kills and loots or a body on its path; the javelin first given Zorani, who is only scared off, and the items on a Mind Flayer, the Mosaic's dead, a body of the Crypt off the path and two pyramid people moved to Keign, Raenika, Tantris and the Urik team's dead); the Helm +3 (805), the
clue book's "Cloud", drops in the air drakes' nest beside the Lyre (`ravscripts` `nest_helm`). Left out: the Belt and
the Helms of STR +1 and Gaze Reflection (the transfer's pairs for the Belt, Helm of Might and Helm of Contemplation)
and the Ioun Stone of movement +0, which changed nothing (since made WIS +1, the AD&D incandescent blue stone, and
placed on Tantris: the user's ask, 2026-11-30, `ravobjects`' `ioun_stone` mend, at the CON +1 stone's price).
`ravager.RAV_MATERIALS` gives the arrows and darts wood, the gloves leather, the
helms leather or metal, the Crystal Sword obsidian and the Promere Hammer metal, the weapons' 80h kept (no attack
changes); Bloodletter was metal already (the docs said none). The transfer's Chameleon Gloves (31210) had type 53,
which a gem and a sceptre share: they take a type of their own now (`ravager.GLOVES_OWN`, 147, after the bone long
sword's), Shattered Lands' record (leather, a weapon worn in a hand: `SL_GLOVES_RECORD`, `RAV_OBJECT_TYPES`). In
Shattered Lands they were always leather; the -3 to hit was the Quicksilver Glove's, mended there since 2026-11-09.

**Helmine gives a Net +1** (branch `claude/helmine-net`). Wake of the Ravager's only Nets +1 were the two Helmine
carries, and no script gave one, so the player never had one. The owner chose (2026-11-29) that freeing her in the
air drakes' nest gives one of them with the Stalkercloak: her talk (GPL 3) now takes one net from her, makes it
and hands it over the way it hands over the cloak (`ravscripts` `helmine_net`, a detour after the cloak's hand-over).
Played through the game's own interpreter (playtest/logs/2026-11-29-helmine-net.md): the cloak and the Net +1
arrive in the active member's pack.

**Docs: the net, exactly** (branch `claude/net-mentions`). The owner's 2026-11-23 rule was that the net is no weapon
spec, as it does no damage; the pages now say so where they said only "the sequel's net is left out". Checked: neither
game's weapon window offers it (the sequel's Net counts as no kind), and Shattered Lands has no net item. Played
(playtest/logs/2026-11-29-ravager-net.md): the sequel's Net +1 sits in the bow's place, is thrown (never at a foe right
beside), does its +1 and casts Hold Person on a hit (a saving throw allowed), and isn't used up; ITEMS.md says so. The
owner chose to leave Shattered Lands without a net.

**Pictures for four of the sequel's magic items** (same branch). The Net +1, the metal Dagger +1 and +2 and Darts +1 had
no picture in Wake of the Ravager's data and showed as an empty slot. A new mend (`ravobjects.pictureless_items`) gives
each a picture of its own (3990-3993), and ravicons fills them as Shattered Lands' look: the mod's metal dagger (fire
shine for +1, violet for +2), the mod's Darts +1 (green), and a net drawn for the mod (violet knots).

**Docs: the release prepared** (branch `claude/prepare-release`). `release-notes/v2.20.0.md`, and the pictures on
DEVELOPMENT's retake list taken again (outfit colours round two, squares in reach hidden until R), their captions
matched, and this section's longest entries cut to a few lines each (109 KB to 73 KB, every pull request's number kept).

**Fixed: the prime requisite bonus kept across an area change** (#384, both games). Leaving an area the game copies
the party's sheets out and back as the next one loads, and a bonus the Loader wrote in between was lost (on Dark Sun
Recompiled after the slave pens' grate: "XP: Cromwell -400"); a bonus undone so within `REGRANT_WAIT` is written
again. **Dev:** the play log of Shattered Lands into the sewers on the recompiled program.

**Fixed: Kurzak at the slave pens' door (Shattered Lands)** (branch `claude/kurzak-arena-choice`). With Mirlon's gem given, Kurzak led the party to the way to Pehtucl whatever they said at the pens' main door, even "Summon Kurzak! I want to fight!" (the user's find in the game): his script asked whether Mirlon had the gem, not what was said. Each reply at the door is now kept (the game's number 137) and Kurzak reads that: only "Let me in! Mirlon sent me." opens the way to Pehtucl. Played both ways. Wake of the Ravager has no such door, and a sweep of its menus found no reply forgotten the same way.

**Changed: the Journal's quests (Wake of the Ravager)** (branch `claude/ravager-journal-awards`). The last item of RAVAGER.md's "Not in the sequel yet": the eight awards in the sequel's scripts whose cause wasn't known were read from the scripts, the clue book and the walkthroughs. Breaking off the branch in the yuan-ti tunnels is a quest of its own (flag 537), and telling Fayina her debt is settled now ends hers; the other six (the tree ambush in Humbleton, Firegazer sent adventuring, Snaggle's request, Gilad's herb, the warning tied to the rock for Tantris, and one award no script can reach) are left out for their causes, as Shattered Lands' table leaves its like out. 43 quests; the list is empty. Shattered Lands' two unknown awards were read the same way: Semyon let into the Veiled Alliance in the arena (flags 30, 29) and the Wyvern Master slain in Tara's castle (flag 64) are quests of their own (47 quests), so neither game's table leaves out an award for a cause not known.

**Changed: faster starts (both games)** (branch `claude/faster-ravager-start`). The Loader made its copies of the
game's data again at every start: Wake of the Ravager's took about 17 seconds before DOSBox opened (its portraits
made smaller, its party figures redrawn, its inventory pictures), Shattered Lands' about 2. A copy is now kept from
the last start while nothing it is made from has changed (the game's data files, the mod's own files, the options,
the party transfer's items), noted in `dos/PREPCACHE.JSON` (`prepcache.py`): a start after the first takes well
under a second for either game. The first start, or one after a change, is quicker too (the sequel's portraits made
smaller in half the time: about 12 seconds in all). The copies are byte for byte as before.

**Changed: Bloodletter's curse (Wake of the Ravager)** (branch `claude/bloodletter-curse`). The Sorrows' sword now has the curse the clue book gives it, which its record never had: while it is in a hand its wielder's AC is 4 worse (no worse than 10). DSCLOG2's CURSED_AC at the AC function's end (PROBE_AC, beside the kits' AC; PROT_SCAN's new P_CURSED_AC); the owner's choice. Seen in play on the inventory (AC 4, 8, 4); test `test_ravprotect.CursedTests`.

**Fixed: script bugs, round two (both games)** (branch `claude/script-bugs-round-two`). Wake of the Ravager: Kell's
and Elovan's crafts counted their hours on the mines' cart and lift station numbers, so each put the other out; they
have numbers of their own now (`ravscripts.CRAFT_CLOCKS`). 19 more typos in the sequel and 7 in Shattered Lands. The
Sorrows: three worthless "Bag" items in Under Tyr made coin bags in the Loader's copy of the region (`RGN0452.GFF`,
`playtest/ravcopied.py`), and its chests disarmed with find/remove traps, not pick pockets. What was read and left:
`reports/script-bugs-round-two-2026-11-29.md`.

**Changed: Wake of the Ravager** (branch `claude/sequel-gaps`). The last of RAVAGER.md's "Not in the sequel yet"
but the Journal: a second party member with the same figure gets a picture of their own (their outfit and gear),
and the hair greys with age, as in Shattered Lands; Sunstroke paralyses and burns for 2 rounds a level unless
saved, nothing on a save (the sequel's held its target for good, and a save gave Heat Exhaustion for good), and the
dice log names its heat; the cahulaks spare the shapeless, Shattered Lands' named creatures and the Enlarged; a
thri-kreen throws its chatkcha once more a round, in the attack and the DAM line (DSCLOG2's OWN_THROWS); the
Journal opens Velden's armour once he offers it. A fight's music: the sequel hasn't Shattered Lands' fault.

**Changed: the Loader opened from Dark Sun Recompiled says its engine** (branch `claude/recompiled-engine-note`). A Loader
window that Dark Sun Recompiled's picker opened starts both games on Dark Sun Recompiled, whatever the Options
tab's engine. The tab now greys its engine choices and the DOSBox-X button there, and a line says why and how to
choose another (start the Loader on its own). **Dev:** the round-four audit's smaller items: `ravshine.icon_of`
is the one reader of an object's icon in the sequel's files (ravglow and ravdress use it; the glow copies are
byte-identical), `savepages.LOOKS` moved into its test, and DSCLOG2's EL_MARK says what it reads from CX.

**Dev: code audit, round four** (branch `claude/code-audit-round-four`, [the report](reports/code-audit-2026-11-29-round-four.md)).
The code merged since round three (#336 to #375) was reviewed in both games. What a figure wears is one rule
for both games (`sprites.worn_gear`; the sequel's copy in `ravdress` gone), the sequel's five figure-offset
mends are one table (`ravfigures.OFFSET_MENDS`), and the sequel's monster powers are named by Shattered
Lands' routine (`GameData.sl_power_effect` the one difference). Nothing in either game changes: the figure
copies are byte-identical, and the worn gear the same for 12,000 random parties.

**Fixed: DSCLOG2, the save and load page buttons on Dark Sun Recompiled** (branch `claude/ravager-page-buttons-recomp`). The sequel's LOAD SAVED GAME window crashed the recompiled program: the page buttons' routines returned by jumping into popped memory, which the recompiled program can't follow. They now return with a plain RET; DOSBox plays the same.

- **Docs: a full review after #359-#374** (report `reports/docs-review-2026-11-29-round-six.md`). Pictures retaken
  and added (the Options tab, both load windows, Tyr's redrawn shopkeepers); facts brought up to date (the sequel's
  quick saves, when Dark Sun Recompiled starts, twenty-two weapon specs, squares in reach hidden at first);
  DEVELOPMENT's module map names every module; duplicated lists made links.
- **Changed: an engine chosen on the Options tab wins over a Dark Sun Recompiled program found** (same PR, both
  games); a start the picker hands over with `--recompiled` is still the program's.

**Entries missing from this section until now** (merged 2026-11-28/29 with no entry), each in short:
- **Changed: the mod's magic items' icons redrawn** (#359, Codex's art): the named weapons, worn items and the four
  Bracers of Defense, shimmering in each item's colour in both games.
- **Changed: Bracers of Defense and Ironbulwark glow in their story's colours, not fire** (#361).
- **Fixed: Tyr's tavernkeeper drawn behind his table** in Wake of the Ravager (#363).
- **Changed: Dark Sun Recompiled's picker hands the mod's starts to the Loader** (#364), so the mod's rules and
  graphics are on (`dsloader play --recompiled <program>`, `--ravager` too).
- **Fixed: L hides Wake of the Ravager's combat log at once** (#373), in DOSBox-X too.
- **Dev**: the `ravager-templar-offices` play-test save (#365).

**Fixed: Wake of the Ravager's short notices pause no longer** (branch `claude/ravager-popup-pause`). Its message box (ONLY ACTIVE CHAR CAN CAST, NO PATH FROM HERE, a scroll's YOU LEARN THE SPELL) held the game for the options' MESSAGE DELAY, five seconds at first (two at the least); it now waits as briefly as Shattered Lands' own box, which counts 10,000 passes of its event loop and is gone in about 0.05 s: DSCLOG2's MSG_SHOWN waits 5 of the game's clock (52 ms), plus whatever the MESSAGE DELAY slider is past its lowest, and the Loader starts that slider at its lowest (it was in the middle), so the slider still gives more reading time to whoever wants it. A click or a key still closes it at once. Every one of the box's 56 messages is a short notice (talk, fight and spell lines use other windows). Measured in play: Shattered Lands' box on screen 0.08 s; the sequel's 0.22 s (the USE screen keeps it until its next picture), was 5 s (playtest/logs/2026-11-29-ravager-popup-pause.md).

**Changed: Wake of the Ravager's save and load pages as Shattered Lands'** (branch `claude/ravager-page-buttons`). The sequel's save and load window has Shattered Lands' PAGE 1 to PAGE 4 and QUICK buttons under EXIT (made from its EXIT in its own window, WIND 18500), the page shown greyed, in place of the "PAGE 2 / PGUP PGDN" label that overlapped the window's edge. As in Shattered Lands, a button shows its page even when empty (LOAD greyed), Enter does nothing on a row with no save, the save window can go on to QUICK, and the window opens on the page of 1 to 4 shown last. DSCLOG2's site 238 takes the clicks too; its label and mouse code are gone (16 bytes freed) (`playtest/logs/2026-11-29-ravager-page-buttons.md`).

**Fixed: character creation's EDIT in both games, and the dice log's HP lines around it** (branch
`claude/creation-edit-crash`). In Wake of the Ravager with the kits on, changing a character's race or sex in EDIT
quit the game ("Illegal Op"; the user's crash report): the kits' panel was opened again from inside the game's code
in a way the overlay manager couldn't follow when it moved the creation screen's code. Shattered Lands had the
same fault (EDIT, then a class click that changes the panel, as taking the class off, quit the game). Those panel
changes (a race's, and a class click's: the disciplines, a kit page, back) now go through a frame it fixes up, in
DSCLOG and DSCLOG2. Checked in DOSBox on EDIT and NEW in both games. The dice log no longer prints HP, PSP or score
changes while the creation screen is up or at its first look after it, nor for a record it sees under a new name:
lines such as "now 155/84 HP" or "0 HP (-72)" were its first look at a member just made or edited, not a wound.

**Changed** (branch `claude/squares-hidden-default`). The squares in reach start hidden: R in a fight shows them,
and R again hides them, as before; the choice is still remembered (settings.json's `squares_shown`, now false
when missing). The same in both games, in DOSBox and on the recompiled program (one Loader setting). The
Options switch (`squares`) stays on, so R works. **Fixed**: a held R flipped the squares at every look (the
keyboard's repeats, which DOSBox-X puts in the buffer: five flips on one turn in Wake of the Ravager); a held R
is one press now (`keywatch.KeyWatch.pressed`). **Docs**: the feature page, the player's guide, the Ravager
page, the patch notes and the switch's label say so.

**Fixed** (branch `claude/preserver-portrait-fixes`). The human Preservers' inventory and creation-screen paintings: both lose the flat mauve band under the jaw (the bare neck shows to the mantle's collar, as on the Rangers), and the woman's skirt keeps Codex's shape, but its near-black and navy pixels are plum and its doubled dark violet fold lines are single creases, so no black wedge hangs between her knees, and the parchment notch between her knees is filled with the cloak hanging behind them, against which her back knee keeps Codex's lit edge (Fable's knee fix), and no plum strays into her boots; no navy is left in either mantle. Both games.

**Fixed** (branch `claude/human-portrait-hems`, Codex's art). The human inventory and creation-screen paintings: both
Rangers wear the original boots again from the cuff down (the trousers had been painted over them) and lose the
pale green band across the chin, and the man's Preserver mantle hangs open behind his legs instead of
a dark ragged panel between them. Both games. [Before and after](reports/inventory-portrait-hems/README.md)

**Fixed: DSCLOG and DSCLOG2, a fight with the dice log attached** (branch `claude/ravager-dicelog-crash`). Since 28 November the helpers' labels ("Miss", a spell's name, put again by the timer) worked out their edge in EAX and ECX but kept only their low halves, under game code that does fixed-point sums in them: Wake of the Ravager's opening ambush with the Loader attached hung, died ("Illegal GRP4 Call"), printed "Stack overflow!" or wrote over the game's data and the helper by round 1-5. LABEL_STAMP now keeps all 32 bits (both games), and DSCLOG2's call into its tail (FAR_NEAR) gives back the call word a timer tick may change. Played: the ambush 8 rounds with the full dice log, 23 labels, no fault; Shattered Lands' ambush fought out the same way (playtest/logs/2026-11-29-ravager-dicelog-crash.md).

**Fixed: the sequel's dice log names its monsters' powers** (branch `claude/ravager-dicelog-crash`). A thri-kreen's bite read "Mons305: lasts 5 rounds" (the sequel's own label for it); the powers are now named as Shattered Lands' are, by the effect they put on ("Paralysing attack"), matched by the effect's name since the sequel numbers its effects its own way.

**Fixed: the sequel's weapons usable by Shattered Lands' classes** (branch `claude/ravager-dicelog-crash`). 19 of Wake of the Ravager's plain weapon types had other class lists than Shattered Lands' weapon of the same kind and material (the kit sweep found three: the obsidian axe a gladiator's alone, the gythka no air cleric's, the staff sling's). The Loader's copy now gives each Shattered Lands' list (`ravager.SL_CLASSES`, checked against SL's own file), the polearm's and the daggers' earlier fixes among them.

**Fixed** (branch `claude/wheel-no-move`). In DOSBox-X, turning the mouse wheel walked the party (up or down, a step a
notch): DOSBox-X's default makes the wheel the arrow keys for a DOS program. The Loader now turns that off
(`mouse_wheel_key=0`), so the wheel does nothing in either game, as on GOG's DOSBox and the recompiled program;
pressing it to drag the map still works, and the combat log's panel still scrolls with it on Windows.

**Fixed** (branch `claude/ravager-noclass-portrait`). In Wake of the Ravager the creation screen's full-length
picture with no class picked is Shattered Lands' own for the race and sex, as there (it was the sequel's stock
picture); the small figure at the top wears the class's outfit from the screen's first draw (it opened in the stock
suit until a class was clicked); and a newly made member's small figure in the party column keeps its outfit (the
game leaves its creation pointers on that member after DONE, and DSCLOG2 took it for the character being made: a
stock figure until the next NEW or EDIT). Checked on screen for all 14 figures, EDIT and DONE.

**Changed: the Loader** (branch `claude/recompiled-builder`). Dark Sun Recompiled's releases now carry none
of the game and build it from the player's own copy on first start (darksun-recompiled's builder). The
Loader starts such a release for Wake of the Ravager too (its `builder` folder, before `build\ds2o` exists)
and waits while it builds; the README says what the first start does.

**Changed** (branch `claude/weapon-of-choice-title`). The weapon window says **PICK A WEAPON OF CHOICE** and
**WEAPON OF CHOICE** under the pointer for a Swashbuckler, whose pick gives a warrior's THAC0 alone, not
specialization (it said SPECIALIZE IN); true specialists keep SPECIALIZE IN, in both games. In Wake of the
Ravager a Spellarcher is due one weapon spec at every level (the bow), not a second at 13th as a fighter: it
already got none (nothing but the bow to pick), now the rule says so. **Docs**: the Spellarcher's limits name
it; the fighter's second weapon spec from 13th in the sequel said plainly.

**Docs: the docs review's leftovers** (branch `claude/docs-release-leftovers`). The Loader's banner names Wake of
the Ravager, its three pictures retaken; the patch notes link the online manual, built from `obsidian-edition`, so
their links work between releases; twelve unused class-outfit stills removed. **Broken links** (the owner found
two): links to `main` that it doesn't have yet, relative misses and links to private files mended, and
`test_doclinks` now checks every Markdown page and fails on a link to `main`. KITS' spell slots go to 30th, and the
player's guide gives each class's levels and growth in Wake of the Ravager (both the owner's finds).

**Fixed** (#333). In Wake of the Ravager, the jars and sacks show above the walls in Tyr, Alliance headquarters and Under Tyr. Wall-side beds and drawers meet the wall again. Tyr’s banquet table and four market stalls join correctly, as do the four crate-and-barrel stacks in Tyr and the Pyramid. Two identical Forest beds now share the same height. [Room comparisons](reports/ravager-furniture/coverage-audit/README.md).

**Docs: the documentation audit, round five** (branch `claude/docs-audit-round-five`; report
`reports/docs-review-2026-11-29-round-five.md`). Stale "still to come" lines dropped; the Loader's text names the
sequel and RAVAGER.md; GAME-BUGS' tables and the player's guide cover Wake of the Ravager (its spell lists and slots
to 30th); the sequel's classes by race and multiclass combinations checked to be Shattered Lands'
(`playtest/ravmulticlass.py`); RAVAGER gathers Shattered Lands' graphics in the sequel into one section.

**Docs: the online manual from `obsidian-edition`, and the sequel's items as deep as Shattered Lands'** (branch
`claude/ravager-items-creatures-manual`). The online manual was built from `main` (26 November: no Wake of the
Ravager page, items or creatures); `.github/workflows/pages.yml` now publishes it from `obsidian-edition` on every
push (Pages' source set to GitHub Actions), its links to GitHub read from that branch too, not the release's tag. ITEMS gains the sequel's magic weapons by weapon spec and its plain
armour's AC, as Shattered Lands' lists have.

**Docs: the manual caught up with 2026-11-29's changes** (branch `claude/manual-tonights-changes`). FEATURES'
outfits paragraph no longer says the sequel's figures lack the worn gear; the outfit gallery's ten magic gear
loops re-rendered (`prototypes/magicgearreview.py`, fixed for `files.find_file`), so Inixhide, the Boots of Speed
and Deepbiter glint green as their icons, on today's outfits; the one DOSBox capture is marked as older.

**Fixed: Wake of the Ravager on Dark Sun Recompiled** (branch `claude/ravager-recompiled-graphics`, #346). The
sequel stopped at its first map loop on the recompiled program (a stack overflow at load, from DSCLOG2's
Whirlwind tick): DSCLOG2 now reaches a near routine by an indirect call, not a RET to a pushed address, the
same in DOSBox. Both games played on the program beside DOSBox (`playtest/logs/2026-11-28-ravager-recompiled-parity.md`).

**New: worn gear on Wake of the Ravager's party figures** (branch `claude/ravager-worn-gear`). The sequel's dresser
(`ravdress.RavDresser`) now draws what each figure's first member wears over the class outfit, as Shattered Lands'
Dresser does (`spritegear.armed`, by code: no new art): the sequel's worn items read through the dice log's rebound
item fields (`ravdress.worn`), each sequel type read as Shattered Lands' of its kind and material (`gear_types`), a
magic item's glint in its icon's colour, kept cycling in the sequel's run of that colour (`Colours`). Played in the
Tyr street and the Draxans' ambush (`playtest/logs/2026-11-29-ravager-worn-gear.md`).

**Changed: no magic item glows fire by default** (branch `claude/magic-glow-playcheck`). The fire left in both
games' glows was the Loader's own choice, not the games': about 30 of the Loader's magic items (Kreenfang,
Thornwall, Gutterknot, Deepbiter, Inixhide, Glasshewer, Linebreaker, Gutterward, Dunesong, the Terror Blade,
Dag's Dagger, Hornblade, Blackmace, Light of Dawn, the mod's short swords, picks and Bone Great Axe +2 in the
sequel, the Toothed Club +2...) now shine in their story's colour or the sequel's own of the kind; fire kept for
the burning and drake things. The sequel's Javelin +2 green as its own. Played: both games' glows checked in the
inventory with a transferred party of heirlooms (`playtest/logs/2026-11-29-magic-glows.md`).

**Changed: magic items glow alike in both games** (branch `claude/magic-glow-parity`). A survey of both games'
copies found the transfer's own objects, the mod's gear and spell arrows in the sequel lying still
(`ravitems.picture` made SL's cycled colours still: now the sequel's of the same colour), the sequel objects
SL's magic items cross into shining in other colours (new step `shine_match`, `dsloader/ravglow.py`: SL's colour),
swapped icons whose SL still greys 16-31 flickered fire in the sequel (`ravicons.in_sequel`), SSI pairs giving
SL magic items plain objects (made instead: `ravtransfer.loader_pairs`; the Helm of Contemplation the sequel's
Helm 837), and one- or two-pixel glints in both games (12 more in `icons.SHINE`, the sequel's by rule).

**Fixed: every kit and multiclass kit made and compared in both games** (branch `claude/kits-both-games-check`).
All 37 made on each game's creation screen and compared, then a kit party through each game's first fight. Wake of
the Ravager no longer closes ("Failed to open window") at a fourth character made in one sitting (its psionic picks
are asked once the creation screen has closed, as in Shattered Lands); an Elementalist's second sphere is chosen in
the sequel too and no longer carries over to the next character; the sequel's Wanderer, Shinobi, weapon window,
polearm, forbidden backpack weapons and Battle Dancer's bow now match Shattered Lands. **Dev:** `playtest/kitsweep.py`,
`ravkitsweep.py`, `kitspecs.py`, `kitbegin.sh`, `kitdrive.py`.

**Docs: documentation audit, round four** (branch `claude/docs-audit-round-four`, [the
report](reports/docs-review-2026-11-28-round-four.md)). The patch notes caught up with the sequel's port and the
class paintings; RAVAGER.md's gap list and KITS brought up to date; RAVAGER's furniture entry cut to a summary and a
link; `creation-store-recall.png`, `creation-weapons.png`, `default-party-gerakis.png`, `gear.png` and ITEMS.md's 36
sequel icons #328 changed made again; DEVELOPMENT's release steps name the pictures to retake and the changelog trim.

**Entries missing from this section until now**, each in short:
- **Changed: the class outfits' folds and colours, round one** (#256, #305, Codex's): the cloth folds and
  the Gladiator's contrast fitted to the moving figures, then darker Fighter leather, robe shadows and
  leather ridges in steady colours (round two is #326, below).
- **Dev: room in both helpers** (#338): Shattered Lands' DSCLOG labels keep only their ink mask (the edge
  worked out when drawn), the copies' table packed, one shared way back: 1,424 bytes of upper memory free
  (was 704); the sequel's DSCLOG2 segment 144 bytes smaller. Played: `playtest/logs/2026-11-28-helper-room-play.md`.
- **Dev: Shattered Lands offers Detonate at a level up** (#339), played: the sequel's missing Detonate is
  its own bug (`playtest/logs/2026-11-28-sl-detonate-level-up.md`).
- **Dev: the sequel's furniture in the five open regions against stock** (#336,
  `playtest/logs/2026-11-28-ravager-furniture-remaining.md`); **Dev: a jump to any of the sequel's
  regions** (#259, `ravjump.py`); **Docs: the sequel's maps beside Shattered Lands'** (#261,
  `reports/ravager-map-comparisons/`); **Docs: the sequel keeps its own colours** (#284, the long-term
  plan in Dark Sun Recompiled); **Dev: the last files only branches had** (#258).

**Docs: more of the games' bugs on the bugs page** (branch `claude/more-bug-fix-entries`). GAME-BUGS.md now lists fixes the mod already made but the page left out. In Shattered Lands: F10 on a held or stuck member, the leather chest armour's 75 lb, and saves under 2 and worked out again at a load. In Wake of the Ravager's own bugs: Terrannus's hands, items weighing nothing, the Double Spear's range, the club, bow and sling of no material, SSI's transfer that changed weapons' materials and lost the score items, and the quiet speech. A held weapon's score in the sequel is in its fix table, and the script buffer's row is out of Shattered Lands' fights table and into the sequel's.

**Changed: Wake of the Ravager's item pictures match Shattered Lands'** (#328). Of the 428 pictures of items the
party carries, 62 of the sequel's own drawings where Shattered Lands has the item (the armour pieces, boots,
bracers, belt, gloves, plain bow, club, daggers, the obsidian sword and axe, pick, javelins, scroll, bags, SL's
heirlooms) now show SL's picture, read from the player's own game; magic ones shine in their own colour. 11 the
sequel alone has (Life Stealer, the pants, hats, sandals and the Stalker Cloak) are redrawn in SL's style
(Claude's and Codex's drawings mixed). The report: `reports/ravager-item-icons/`. **Dev:** `dsloader/ravicons.py`,
step `item_icons`.

**Docs: the sequel's powerstone and lemon played** (branch `claude/ravager-powerstone-play`). Their Psionic
Restore, which ITEMS.md had from the program only, tried in play: the powerstone took PSP 50 to 98 and spent a
charge, the lemon 30 to 98 and was eaten (logs/2026-11-28-ravager-item-powers.md).

**Fixed: Shattered Lands' score items keep their score in Wake of the Ravager** (branch
`claude/ravager-item-effects`). As in Shattered Lands, a weapon in a hand now counts its ability score or
movement (the sequel counted worn items only: the Loader's `held_scores`, one compare in the ability routine at
8548Fh, no helper memory); the party transfer gives Draketooth STR +3 and Dag's Dagger CHA +1 as the sequel's own
score effects (`ravtransfer.item_spell`: SL's powers 250-255 the sequel's 140h-145h), and the Helm of Might and
Belt of Might come across as the sequel's Helm +1 of STR +1 (844) and Belt of STR 24 (836) in place of SSI's
plain Helm +1 and leather chest piece (`PAIR_FIXES`). Played: a longsword of INT +3 in the right hand took INT
18 to 21, a dagger of CHA +1 in the left CHA 18 to 19, and in the pack neither counts
(logs/2026-11-28-ravager-item-powers.md). Tests: `test_own_objects`, the patch list.

**Docs: what Wake of the Ravager's items really do** (branch `claude/ravager-item-effects`). ITEMS.md's
sequel rows that said "a power of its own" now say what the program does with it: an ability score (the Ring
of Strength's STR +1, the Belt's STR at least 24, an Ioun stone's CON +1, the Scale Armor's STR +1), movement
(the Boots' +6; Promere's Armor 3 less for the chest, 2 for the arms and legs) or Psionic Restore (the
powerstone, the lemon), and that the sequel counted a score only on a worn item (fixed, above).
Charges added for the rods, the deck, the Helm of Domination and the charged weapons, and in Shattered Lands'
tables for the wands, the Storm Ring and the necklaces; worn spells marked "on its wearer while worn". Two
sequel objects only SSI's transfer gives (the Wooden Longsword +1 of INT +3, the Stone Dagger +3) added; four
transfer losses found (Draketooth's and Dag's Dagger's scores, the Helm and Belt of Might: fixed, above). Played: logs/2026-11-28-ravager-item-powers.md.

**Dev: ravager.py split** (branch `claude/ravager-module-split`, held in the round-three audit). The sequel's
script fixes (SCRIPT_FIXES, SCRIPT_DETOURS, TEXT_FIXES, the potion clock, script_fixed) move to
`dsloader/ravscripts.py`, and its object mends (the free action potion, the intellect devourers, the crystal
rod, OBJECT_MENDS) to `dsloader/ravobjects.py`. Nothing in the game changes: the patch lists, the fix names and
the copies written are the same as before.

**Dev: audit, round three** (branch `claude/audit-round-three`, [the report](reports/audit-2026-11-28-round-three.md)).
The code and docs merged since round two were reviewed in both games. One case-blind file finder
(`dsloader/files.py`) replaces four copies, and the sequel's three launchers share one preparation
(`launch._prepare_wotr`). A devourer is known one way (`ravager.is_devourer`), and gamepatch's New-as-Okay
builders serve both games. `objects_fixed`'s mends are now a table, and a few magic names and addresses are
named. Every patch list is byte-identical. **Docs:** "Not in the sequel yet" no longer lists the Healer's
cosmos spells (in since #331), and the changelog has the five PRs it lacked. The patch notes now cover
everything since #322.

**Fixed: Wake of the Ravager's intellect devourers, the rest of the rulebook** (branch
`claude/ravager-devourer-rules`). Death Spell slays one a time in four (a d100 in the dice log), Power Word
Kill always, and Protection from Evil keeps one from touching its wearer. A devourer is now known by its name,
so a game saved where the devourers already stand gets the rules too (played: +1 swords did nothing, a +3
blade 1 a hit, Death Spell rolled for two chosen victims, a 2 slain and a 96 spared, Power Word Kill, a blow on a protected Terrannus stopped).
Magma Blade's hit played: its spell went off and the blade stayed. **Dev:** DSCLOG2's DV_IS, DV_KILL (site 101, patch
`devourer_death`: Death Spell's own slaying routine), MN_DEVOURER and MN_BAY (dicelog's MANUAL_DEVOURER,
MANUAL_BAY); DSCLOG2's kit tables `av_heals`, `av_harms` moved to its tail for room.
**Fixed: spells of several shots, and Wake of the Ravager's intellect devourers** (branch
`claude/ravager-spell-rules-2`). Hold Person and the like stopped with a right-click after a shot spent no slot,
**in both games**; in the sequel a recast before the last shot (U, C or I) started it again with fresh shots and
never spent it: now each such cast is spent (played with controls in both). The sequel's intellect devourers as
the Monstrous Manual has them: only a +3 weapon or better harms one, 1 point a hit, and a spell does 1 point a
die (played); the Look box and its description say so. Magma Blade checked in play: held 14 rounds, never
vanished. **Dev:** DSCLOG's MS_SPEND (site NS_IMAGE+132), DSCLOG2's sites 223, 224, 228, 229; patches `ms_spend`
(both), `ms_setup`, `devourer_class`, `devourer_dice`, `devourer_hit`; `ravager.devourer_objects`.
**New: Wake of the Ravager, the spells as Shattered Lands'** (branch `claude/ravager-spell-rules`; the owner's rule that
a spell in both games works as in Shattered Lands). Whirlwind and Restore Youth, Codex's work taken over and finished:
an air priest's Whirlwind with its turning funnel, 2d8 at the start of each round and as cast, a failed save sweeping
the creature off its feet (played: the Draxans' ambush), and Restore Youth for druids. The sequel's 6th-level spells
sorted as Shattered Lands': Blade Barrier for air (cosmos in the sequel), Sunstroke for fire alone (air and fire),
Wall of Thorns for earth (played: an air cleric's list Whirlwind and Blade Barrier, a fire druid's Restore Youth,
Fire Seeds, Heal, Harm, Sunstroke). Produce Fire 1d6, as Shattered Lands' (the sequel's 1d4). Water of Life passes
the target's wounds to the caster, as Shattered Lands' (the sequel's healed as Heal), with the manual's spells.
**Fixed:** weapons that cast a spell on a hit (Life Stealer, the Beast Club, the Javelin of Lightning, Magma
Blade...) spent a charge each hit and vanished with the last; a hit's spell is free now, as in Shattered Lands.
Energy Containment (Energy Control in the sequel) shut out every spell of no damage kind, a heal or Bless as well,
**in both games**; it now stops fire, cold, electricity and magic damage alone (played: a Heal under it now heals; without the fix it gave nothing).
**Dev:** DSCLOG2's tail code (`tail_call`, `seg_call`: routines past the segment's 64K), sites 222 and 225-227,
`SHARED_whirl_clear`; patches `priest6_spheres`, `hit_spends_none`, `water_of_life_lends`, `energy_kinds` (both),
`ravager.RAV_SPELL_FIXES`.
**Kovar’s shackles in Wake of the Ravager.** Freeing Kovar now leaves both wall plates where they were while he was chained. [Rescue comparison](reports/ravager-furniture/crypt-kovar-shackles.png)

**Cloud pottery in Wake of the Ravager.** The open jar outside Melantha’s hut has a visible rim behind the foreground cloud. The loose lid and the jar with a leaning lid use the same gentler squash. [DOSBox comparison](reports/ravager-furniture/cloud-pottery.png)

**Jann camp baskets in Wake of the Ravager.** Three produce baskets and Utella’s weaving basket now sit lower beside the empty baskets. Both handles and the tools over the rim remain visible. [DOSBox comparisons](reports/ravager-furniture/jann-filled-baskets.png)

**Dev: the dice log on Dark Sun Recompiled** (branch `claude/dice-log-recompiled`). The dice log played against
the recompiled program beside DOSBox (`playtest/logs/2026-11-28-recompiled-dice-log.md`); `start_recomp.sh`
passes `--build`.

**Fixed: Wake of the Ravager, Terrannus's hands in a game under way** (branch `claude/shield-hand-fix-2`). The swap
of his shield and long sword (above) now also runs once each time a game is loaded, so a game begun before the fix
is mended without a swap by hand. Gerakis's, Thy'rokh's and Terrannus's Effects panels seen in play.

**Fixed: Wake of the Ravager's own party, the weapon hand and the Effects panel** (branch `claude/shield-hand-fix`).
The sequel starts Terrannus with his Shield +1 in the right hand and his Longsword +1 in the left, so he swung once a
round whatever his specs: the Loader now swaps them as a new game starts (the dice log says so), whatever the rules.
The same check (a shield out of the weapon hand, a lone weapon into it) runs on every new character's starting gear
in both games, a safety net behind the sequel's fixed gear table; Shattered Lands' own party and new characters
already started right. The sequel's Effects panel now lists the own party's features of their own, as Shattered
Lands' does for Cilla: Ar'Anda's was empty (SHADOW-WALKER, LIGHT ARMOUR CASTING), Gerakis WILD FIGHTING, Thy'rokh
GROVE WARDEN AC. **Dev:** `startgear.weapon_hand`, `defaultparty.rav_hands`, DSCLOG2's `EF_OWN_LINES`.

**Changed: the class outfits' colours, round two** (#326, Codex's). Fighters' leather dark on every race, a
deeper teal and linen, and a smoother human Priest, in both games (the sequel's party wears the same layers;
`playtest/logs/2026-11-28-outfit-colours-round2.md`).

**Dev: Wake of the Ravager on the recompiled program beside DOSBox** (branch `claude/ravager-recompiled-compare`):
`playtest/ravload_recomp.sh` loads a sequel save in both to compare them.

**Fixed: both games, quiet speech and sound effects** (branch `claude/ravager-voice-volume`). Wake of the Ravager's
spoken lines came out 24 dB under their recording in DOSBox-X and 16 dB under in GOG's DOSBox, while its CD music
played at full: the game menu's SOUND EFFECT VOLUME starts at half, and the emulated Sound Blaster's mixer makes
half far quieter than a card did. The sequel now starts it at full (its speech and effects as recorded, as loud as
the music, in both emulators), and Shattered Lands, whose music is MIDI, a notch up in DOSBox-X only (79 of 127,
which plays its effects as loud as GOG's DOSBox at the game's 63). A loaded game takes the volume from the roster,
so the Loader sets it there too, but only where it is still the starting value: a volume set in the menu stays,
and the menu works as before ([the measurements](playtest/logs/2026-11-28-ravager-voice-volume.md)). **Dev:**
`sfxvolume`, the patches `sfx_volume_full` (sequel) and `sfx_volume_dosbox_x` (`gamepatch.SFX_VOLUME_DBX`).

**Fixed: Wake of the Ravager, the bugs players report** (branch `claude/ravager-walkthrough-bugs`). The 49 bugs in
the owner's walkthrough checked against the sequel ([the report](reports/ravager-walkthrough-bugs-2026-11-28.md)).
Mended: Resist Fire, Resist Cold, the Protections and Fire Shield halve fire or cold damage (the game's test was the
wrong way round); Detonate offered at a level up; the forest ambush's warning; Xarax's Free Action potion, order flag
and brewing clock. A mod bug: items with an effect of their own were taken for a new spell's scroll; only scrolls,
spellbooks and rods are now, and the crystal rod has a picture. **Dev:** patches `protection_halves` and
`detonate_listed`; DSCLOG2's `NS_BOOK` and `NS_INFO`.

**Dev: memory pass, both helpers** (branch `claude/helper-memory-pass`, [the report](reports/memory-pass-2026-11-28.md)).
DSCLOG walks a creature's items once (`WORN_ALL`, `WORN_ON`) in place of four copies: 208 bytes of Shattered Lands'
helper back, in its segment and in upper memory. DSCLOG2 keeps the kits' names in its tail, as DSCLOG does
(`kit_names_table.inc`, one table for both), with one `KIT_NAME_PTR`: 592 bytes of the sequel's segment back.
A second pass runs ten of DSCLOG's self-contained routines from its tail (`TAIL_GO`): 1,200 bytes more of its
segment (1,664 free now). Nothing a player sees changes (the same screens under both builds, in both games, and
the fountain ambush fought with the moved routines). **Dev:** `playtest/scwatch.py` watches the shadow cache.

**Fixed: Wake of the Ravager, the rest of Shattered Lands' engine fixes** (branches `claude/ravager-engine-fixes`
and `claude/ravager-dam-freeze`). An audit of Shattered Lands' engine fixes against the sequel found these
missing, now in its copy too: an archer whose quiver runs dry keeps the turn while shots are due; Scare lets an
elf or half-elf priest save; a natural 20 no longer saves against "can't save"; a New character counts as Okay
(its thief skills no longer 0); the scripts' buffer as large as Shattered Lands'; the creation screen's least
scores the manual's; the DAM lines of a hasted or slowed character by the sequel's own speed rule; and a person's
scripted walk set going again after a load (played: Scare, the last arrow, the least scores, Hasted and Slowed
lines, Tyr's walkers; [the table](obsidian-edition/GAME-BUGS.md#shattered-lands-fixes-in-the-sequel)).
**Dev:** DSCLOG2's sites 217-221 (`AMMO_CAP`, `AMMO_TURN`, `AMMO_OKAY`, `SAVE_SUM`, `SAVE_NAT`, the last shared
with DSCLOG), `SPEED_HALVES`; `dos/rav_least_scores.asm`; ravlog's `SPEED_EFFECTS` and the walkers' pass.

**New: Wake of the Ravager as Dark Sun Recompiled** (branch `claude/ravager-recompiled-launch`). **Play Wake
of the Ravager** starts the recompiled program instead of DOSBox when the one found has the sequel's mod built in
(`build/ds2o` beside it: darksun-recompiled's new fifth build), after the same copies and widened sheets as a
DOSBox start; an older program is passed over, and DOSBox-X chosen on the Options tab still comes first. The log's
start line names the sequel. **Dev:** a launch test with a stand-in program.

**Fixed: both games, race and sex in talk and the typos** (branch `claude/ravager-script-room`). Wake of the
Ravager's 17 lines that read a character's race or sex straight off the combat record (always 0: a thri-kreen
never a "bug", a woman never "lass") now read the character's own record, as Shattered Lands' same fix; seen in
play (a thri-kreen woman's race and sex read 8 and 2, 0 before). The text's typos mended in both games: 56 in
the sequel, 25 in Shattered Lands, from one dictionary sweep. Both ride on the sequel's bigger script buffer
(#315): a lengthened command runs from after its script's end, Shattered Lands' detour. **Dev:**
`scriptfixes.text_repairs` and `TEXT_FIXES` (both games; `ravager.TEXT_FIXES`, `ravager.RACE_SEX`),
`ravager.SEQUEL_LONGEST` now `pensasks.LONGEST`, `ravager.script_fix_names()`, `gpl.op_at`; `ravjump.py` and
`ravprobe.py` find Reyhan's talk by the copy's index.

**Fixed: Wake of the Ravager, the game's own script bugs** (branch `claude/ravager-script-bugs`). A sweep of
all 350 of the sequel's scripts ([the report](reports/ravager-script-bugs-2026-11-28.md)) found, and the Loader's copy
now mends: the sleeping giant Ptar's pocket could be picked again and again (a key
and 2,000 XP each time, and he still had the key: what asks whether it is gone read a flag nothing sets); the ore
voucher cashiers paid a negative sum past 327 vouchers, so cashing them in took money away (a sale now takes 327
at most, the rest kept for the next); four developers' DEBUG
messages printed in play (a creature seeing the party, Surrakina's talk, Kalak's pyramid); Ptar called a druid or a
cleric "warrior" and not a fighter; his "I let Magnolia go!" missed one of the two ways she is freed; one of a camp's
peons had no look text; an air cleric or a druid wasn't a "magician" in a forest talk. **Dev:** `ravager.SCRIPT_FIXES` takes a region's master script too (`("MAS ", 52)`), and
`ravager.SCRIPT_DETOURS` longer fixes through `scriptfixes.repaired` (now given its repairs and length limit);
tests that every fixed script decodes, stays short enough and jumps onto commands.

**Fixed: saving throws, both games** (branch `claude/ravager-saves-on-load`): a loaded party's saves
are worked out again as the game would at a level up (`savemend.py`, the dice log's `mend_saves`), so a
sequel party made while its saves were nonsense (81/2/235/0/208), or one from before the Handbook's
tables, is right at once; and no save goes under 2 (a high-level dwarf or halfling warrior's went under
0 with the CON bonus, a byte of 254). **Dev**: `test_tail_reads` checks both helpers' save bands are in
the tail and every table is read through the segment it is in (no other found wrong). DSCLOG's four scroll-learning messages move to its tail, for the segment's room.

**Fixed: Wake of the Ravager, the hands-on checks of the quality-of-life port** (branch
`claude/ravager-play-checks`). Every saving throw the sequel worked out with AD&D's tables (a new character on
the creation screen, every level up) was nonsense since the helper's tail moved out of its segment (2026-11-27):
DSCLOG2's SAVE_BASE read its bands through the tail's segment while they stayed in the segment (a new 7th-level
fighter's 81/2/235/0/208; now 10/12/11/12/13, as the Player's Handbook has it). View Character's DAM line takes a
wood, bone, stone or obsidian weapon's damage off as the inventory's line and the attack do (an Obsidian
Dagger's 1D4+4 beside 1D4+3; SL's VIEW_MATERIAL, now in both games). The arrows label reads "Arrows: 24 left"
in the sequel (its arrows are named "Arrow"). The Journal tab: Fayina's debt and the hermit's student show while
open, and Dariya's quest says what its reward is for (her judgment, not the root). **Dev:** the level-cap rig
reads the save bands where the helper keeps them; a VIEW_MATERIAL test.

**New: Wake of the Ravager, the Journal tab's quests** (branch `claude/ravager-quests`). The Quests list
shows the sequel's own: 42 deeds read from its scripts (`dsloader/ravquests.py`), each finished by the flag set
beside its reward (the sequel's flags at DS:15F2h, SAVE chunk 30) or by its reward's message; three show while
open. The script reader now reads all 350 of the sequel's scripts (257 before). **Dev:** the sequel's thief and
game-bug test rigs moved past the helper's grown tail, and the sheet test on the game's files narrows its copies
first, so a played folder tests as a stock one.

**New: Wake of the Ravager, the small figures in their class outfits** (branch `claude/ravager-small-figures`).
The inventory's party column shows each member's small figure in their class outfit,
as Shattered Lands' does, and so does the creation screen's small figure, which changes as the class, race or sex does:
DSCLOG2's SMALL_FIG (site 254) asks for the Loader's frame for the figure and its classes (BMP 7000h + the figure
* 256 + a bit per class group in OBJEX2.GFF, 290 of them made at the copy by `ravdress`), which INV_LOAD reads.

**New: Wake of the Ravager, the class outfits** (branch `claude/ravager-class-outfits`). The party wears its
class outfits there too, on the map and in a fight: the Loader's copy holds each party picture as the Loader's
own Shattered Lands figure with room for an outfit, and the dice log writes each member's outfit into it and
has the game load it again (`ravdress`). Worn gear over the outfit and a second member with the same figure
are still to come (RAVAGER.md's "Not in the sequel yet").

**New: Wake of the Ravager, the view in fights, the whole party in view and steady pace** (branch
`claude/ravager-view-and-pace`). Three of Shattered Lands' controls the sequel lacked: in a fight the view
stays put while a walker is on the screen, the party is spread out after a load and after a fight (6 still
gathers it), and the steady pace switch now works there. DSCLOG2's sites 230-234, from Codex's unmerged
`codex/ravager-map-controls` branch, reviewed and played (`playtest/logs/2026-11-27-ravager-view-and-pace.md`).

**New: Wake of the Ravager, the creation screen's age and quicker screens; Fixed: "Out of arrows" after a
chatkcha throw** (branch `claude/ravager-creation-age`). The sequel's creation screen shows the age the
character will start at beside PSP, rolled with the die and kept by CON and RECALL, as Shattered Lands' does;
the new member keeps it. Its inventory, View Character, USE and talk screens no longer wait for the screen's
refresh at each page flip (the pointer stalls less as items are moved). In both games the arrows left float
only over a weapon that shoots ammunition: a thrown chatkcha said "Out of arrows" after every throw. DSCLOG2's
sites 235-237 (`playtest/logs/2026-11-28-ravager-creation-age.md`).

**New: Wake of the Ravager, more saves** (branch `claude/ravager-save-pages`). The sequel's save and load
window has Shattered Lands' four pages of ten and, in the load window, the QUICK page: PgDn and PgUp, or a click
on PGUP or PGDN under EXIT, turn the page (the load window passes by empty pages and chooses the page's first save), the page's name shows under
EXIT, and the window opens on page 1. The sequel's RESOURCE.GFF has no PAGE buttons, so the label stands in for
them. Each page's saves keep their map limits apart, and the named saves copy all four pages. DSCLOG2's sites
216, 238 and 239, and its mouse handler (`playtest/logs/2026-11-28-ravager-save-pages.md`).

**New: Wake of the Ravager, the journal follows the saves, and the freeze report** (branch
`claude/ravager-journal-freeze`). The Journal tab shows a loaded game's own journal in the sequel too: its
place is kept in the last two of the sequel's 200 global numbers (found at DS:15F6h, saved as SAVE chunk 31),
which its scripts don't use. DSCLOG2 notes where the game was as its timer strikes, as DSCLOG does, and the
freeze report reads it and names the sequel's places (`playtest/logs/2026-11-28-ravager-journal-freeze.md`).

**New: the inventory's class pictures for every race, in both games** (#285, #287, #291, #296). The inventory's
full-length picture shows the selected character's classes for every race and every class or multiclass its
race can take (306 pictures, and Cilla's elf Druid/Preserver/Thief), in Shattered Lands and in Wake of the
Ravager, where they are made from the player's Shattered Lands folder in the colours no area changes
(`RAV_SKIP=inventory_art` leaves them out). The light cloth's pinholes and the Cleric's linen were repaired
(#291).

**New: the creation screen's full-length picture is the inventory's, in both games** (#294). The picture at
the creation screen's top left shows the painting for the classes being picked and changes with each class,
race or sex click; with no class picked it is the game's own.

**New: Wake of the Ravager's mouse as Shattered Lands'** (#295). The films and the narrated opening show the
arrow and a click skips them; the pointer moves as fast up and down as across and keeps its place between
screens; the middle button drags the map; NO PATH FROM HERE and the other pop-ups close on a click or key.

**Fixed: Wake of the Ravager's combat log panel takes clicks, and L hides it** (#297). A click on the panel's
header walked the party there and was mostly missed by the panel; now the panel takes it, and L shows and
hides the panel on the map.

**Fixed: shadows from the figures' feet, in both games** (#293, #307). The redrawn figures' frames have clear
rows under the feet, so their shadows fell below them and they seemed to float (Ar'Anda most of all); a
shadow now starts at the lowest drawn row. The sequel's air drakes and the Tarrasque cast shadows (their
pictures are drawn another way and were skipped), and a big figure whose picture is out of memory keeps its
shadow's foot.

Pull requests #146 to #268 (merged 2026-11-25 to 2026-11-27), by subject. Each entry names its
pull request; [the features page](obsidian-edition/FEATURES.md) and [Wake of the Ravager's
page](obsidian-edition/RAVAGER.md) have the detail.

**Changed: the small party figures in their class outfits** (branch `claude/small-party-figures`)
- The inventory's party column drew each member's small figure from the game's own picture, read once at
  start-up, so it kept the stock clothes (and two members of one figure looked alike). DSCLOG now has the
  game draw each member's own walking picture from the Loader's copy, standing: their class outfit and
  what they wear, as on the map. The helper's signature goes to `DSCLOGvf` (a new header field, +1893).

**Changed** (Wake of the Ravager)
- The furniture squash finished in every area: about 400 more placements of tables, shelves, stands, chests, beds,
  braziers and pottery lowered under the redrawn, smaller figures in the Forest, the Alliance, the Volcano, the Mines,
  the Yuan-ti tunnels, the Crypt, the Cloud, El's Temple and Tyr, their goods keeping their shapes; two-piece beds
  continuous, the Elderbrain's approved tank drawn, the Mines 3 loot chest matching the Pyramid's. The
  [all-area furniture review](reports/ravager-furniture/README.md) has the detail.

**Docs: the sequel's creature figures as the game draws them** (branch `claude/ravager-creature-figures`)
- CREATURES.md's Wake of the Ravager figures are the pose each one's animation script stands in, not the
  picture's first frame: a redraw that adds its frames after the game's (Ptar, the Beasthead Giant, the
  village giants, Magnolia and the jann, the great elementals, the Magma Golem) showed the game's figure.
  *Redrawn* now means the figure shown differs from the game's; the four the redrawing kept say *the game's
  (kept)*; the Tarrasque shows its fight's figure; the colours are Tyr's map palette (no magenta).

**Docs: a readable priest spells picture, a shorter Ravager page** (branch `claude/docs-review-trims`)
- `new-priest-spells.png` shows the ten 6th-level priest spells' description boxes at full size, not ten
  whole USE screens shrunk to fit (1920x1600 to 592x840).
- RAVAGER.md's "The mod in the sequel": the 45-line kits entry split into kits, weapon specs, new wizard
  spells, the creation screen, the screens and choosing an enemy; the level cap and first spells entries
  cut to the sequel's own facts. The detail stays on KITS, WEAPON-SPECS and PLAYER-GUIDE, linked.

**Changed: Shattered Lands inventory portraits** (branch `claude/inventory-redraws`)
- Both human figures have a separate fitting for each of the eight active classes. The Preserver wears the open plum mantle, the Gladiator has a single guard and diagonal strap, and the Fighter wears paired bone caps. [Human portraits and their map outfits](obsidian-edition/docs/class-outfits/README.md#human-inventory-fittings)

**Docs: Wake of the Ravager's side of the features, creatures and dice log pages** (branch `claude/ravager-docs-side`)
- CREATURES.md covers both games: the sequel's 198 creatures from its own data, each in the figure the mod
  draws (183 redrawn, marked), its size by the sequel's table and the cahulaks' answer as the sequel decides
  it (`doccreatures.write_ravager`). Six man-sized monsters named in `sizes.RAV_NAMES` (no change in play).
- Every FEATURES entry ends with a line saying whether the sequel has it. Its sequel-only passages (the
  sequel's own party, its quick saves, its named saves) moved to RAVAGER.md; the gaps found (the four
  controls, more saves, steady pace, the arrows left over an archer, the cahulaks sparing only by size) are
  on RAVAGER's "Not in the sequel yet". DICE-LOG.md has a sequel section.

**Changed: the sequel's no-speaker box and shop panel as Shattered Lands'** (branch `claude/portrait-empty-shop`)
- A message with no speaker shows Shattered Lands' stone dark-sun emblem, not a grey wash.
- The shop's right-hand panel is Shattered Lands' (the merchant's face, SELL, MORE), its picture dithered to the
  sequel's colours so its shade and grain hold (the owner asked for the texture). Played against Shattered Lands'
  own shop. Tests: `test_ravportraits.py`, `test_ravui.py`.

**Changed: the sequel's talk portraits at Shattered Lands' size** (branch `claude/ravager-portrait-size`)
- Wake of the Ravager's faces (72 by 72, frame drawn in) made Shattered Lands' 32 by 32 in a 48 by 46
  frame by `dsloader/ravportraits.py`: the faces in GPLDAT2.GFF (each start, from the game's own, the
  frame its own cut down), the empty frame's two pictures (BMP 12000) and the talk window (WIND 12500: 58
  high, the text at x 58, as Shattered Lands' WIND 3007) in RESOURC2.GFF, and five patches to the face's
  routine (88E67h) putting it at (8, 6), the shop's in the middle of its old place. The owner's ask.
  `RAV_SKIP=small_portraits` is the control. Played: Uhubito's and Notaku's talks, the opening talk,
  Notaku's shop, the first fight's XP message, against the control. Tests: `test_ravportraits.py`.

**Docs: the research recipes split by subject** (branch `claude/research-guide-split`)
- The playtest kit's research recipes (`playtest/RESEARCH.md`, 42,000 words in one page) are seven pages
  now: memory edits for a test, sounds and pictures, the game's code and other targets, and four on Wake
  of the Ravager (starting and driving it; its pictures and screens; its records, kits and saves; the port
  audit's notes). The text moved as it was; `RESEARCH.md` is their index, so old links still land, and
  every link into a moved section points at its new page.

**Fixed: one Dragonsbane, metal in both games; the sequel's item box shows the damage against large foes** (branch `claude/dragonsbane-metal`)
- SSI made the sequel's Dragonsbane (object 675, +4) an obsidian long sword; Shattered Lands' is metal. The
  user's call: "It is metal in Shattered Lands, then it should be metal in the sequel". The Loader's copy makes
  it the sequel's metal long sword (type 97; `ravager.RAV_OBJECT_TYPES`, `RAV_SKIP=object_types` the control),
  4 lb as in Shattered Lands, so SL's Dragonsbane crosses as the sequel's own again (one sword, not a second
  Loader-made one). `test_item_weights.py` has no Dragonsbane exception left. Played: logs/2026-11-27-dragonsbane-metal.md.
- The sequel's item box shows a weapon's damage against a large foe too, as Shattered Lands' (`1D8+4/1D12+4`):
  DSCLOG's SIZE_LINE and SIZE_PRE ported (DSCLOG2 sites 249, 250 in the line routine 7AF9Eh; Shillelagh's line
  1D6+1/2D4 as SL's). Tests: `test_ravsizeline.py` (emulated).

**Fixed: weapons keep their material and kind in Wake of the Ravager; the bone great sword 11 lb in both games** (branch `claude/ravager-weapon-materials`)
- A party taken across lost five backported weapons' material; they are now the mod's own types there (141-145).
- Every Shattered Lands weapon kind and material now exists in the sequel (the user's ask): SSI's `ITEMS.BIN` pairs
  that crossed 20 weapons to another material or kind are dropped, a bone long sword type is added (146), and the
  sequel's club, bow and sling get Shattered Lands' wood and leather, so earth and water priests can use them.
- The bone great sword weighs 11 lb in both games; darts cross as the mod's wooden darts; the sequel's item box no
  longer names a Great Sword "Long Sword" (the keepsakes' names moved to 312).
- Tests check every Shattered Lands weapon object on the real files. Played: logs/2026-11-27-ravager-weapon-materials.md.

**Docs: Wake of the Ravager's items, and pictures and gaps** (branch `claude/docs-pictures-sequel-gaps`)
- ITEMS.md has every item of Wake of the Ravager: its magic weapons, missile weapons, armour, worn and held
  items, scrolls and the like, and its plain weapons and armour by type and material, the mod's among them,
  each with where it is (from the sequel's data, the story's rewards from a play) and the sequel's own icon
  (`docicons --ravager`, which reads its PLNR and PLAN pictures); and what Shattered Lands' items become.
- Kalzith's talk and body pictures retaken with the class outfits.
- RAVAGER.md: the seven features the full review couldn't confirm in the sequel, settled from its patches:
  the Effects screen's click works there; more save pages, the 29-character roster, steady pace, the view
  in fights, the pointer in scenes and the whole party in view are on "Not in the sequel yet".

**Docs: the Options tab's reference in the README** (#268)
- "The Options tab at a glance" (every switch, its default and when it counts) and "Elsewhere in the
  Loader" moved from the player's guide to the README, after the Loader's window, where a player looks
  for the Loader; the links to it follow.
- The list of what is always on is kept once, in the features page's "Always on": the Options reference
  and the README's Loader paragraph link it instead of repeating it.

**Docs: the full docs review** (branch `claude/docs-review-full`)
- Fogbolt's picture retaken in play with the class outfits; the gear picture's caption names Gerakis a
  half-giant, not a mul.
- The README no longer says the game starts in GOG's DOSBox, and its two Linux lines (which
  contradicted each other) are one; the Options tab's Wake of the Ravager section is described whole.
- The sequel's magic weapons and spellbooks moved from the features page to Wake of the Ravager's page;
  that page now mentions the combat log in the game, and lists the mouse-wheel map scrolling as not in
  the sequel yet.
- The player's guide's "Quality of life" (a third copy of the features page) cut to links.
- Report: [the full docs review](reports/docs-review-full-2026-11-27.md).

**Fixed: the same item weighs the same in both games; the follow-up code audit** (#260)
- Shattered Lands' leather chest armour weighs 9.6 lb, as in Wake of the Ravager (the game's 75 lb, five
  times AD&D's whole suit), and the sequel's small things 0.1 lb, as Shattered Lands' (SSI's 1 lb). No
  rule reads either weight, so nothing plays differently. `test_item_weights.py` checks every item both
  games have against their real files; Dragonsbane stays apart (a metal sword in one, obsidian in the other).
- Report: [the follow-up code audit](reports/code-audit-followup-2026-11-27.md).

**Dev**: `ravitems.region_palettes`, the sequel's region palettes read once for the four modules that read
them; `launch._clear_end_files`; `test_dosboxx_pin.py` (the release and the test package bring the same
DOSBox-X).

**New: Defilers' scrolls in Wake of the Ravager** (branch `claude/sequel-defiler-scrolls`)
- A defiler in a fight carries a scroll one time in 20 in the sequel too, with the switch: its seven defiler
  objects (`ravlog.RAV_DEFILER_OBJECTS`), any of its wizard spells of levels 1 to 9 and the new ones, and the
  sequel's kind of scroll that teaches, a Spellbook (`ravlog.rav_book`, 3,000 a level). The dice log's
  `item_watches` step, the defilers' part (the people's gear is still to come).
- `ravdice.py`'s `RAV_DEFILER_CHANCE` for a test.

**New: Wake of the Ravager's dice log with the missing-item report** (#281)
- The sequel's dice log watches the party's items as Shattered Lands' does, and saves an item report when
  one is gone with nothing ordinary to show for it. The ordinary losses are the sequel's own item types
  (`ravlog.RAV_USED_UP`, `RAV_SPELL_MADE`, `RAV_BROKEN`, from the item weights report's table): arrows, coins
  and keys, gems and berries, scrolls and powerstones, the Flameblade, Rainbow, Shillelagh and Spirit hammer,
  a Broken Weapon. That was the last dice log gap on the sequel's list.

**New: Wake of the Ravager's dice log with the XP lines, the prime requisites' bonus and the level-ups** (#278)
- The sequel's dice log runs Shattered Lands' tracker whole: after a kill the XP each member gained and for
  which kills, the 10% for high prime requisites added to the sheet as in Shattered Lands (`XP: Terrannus
  +1100 (+100 for Cleric, WIS 19) ... (for Draxan 4000)`), the level-ups with their hit points, and XP held
  at the sequel's own cap (5,625,000: `tracker.CAP`, `SHARE`). The party's sheets' XP is made writable for
  it: the sequel's log writes nowhere else.
- The round's initiative line comes as the round's rolls end, as in Shattered Lands (it waited for the
  next roll before).

**New: the kits on Wake of the Ravager's DAM lines and creation THAC0** (#277)
- The inventory's and View Character's DAM lines show the kits' part as Shattered Lands' do: a Ravager's 1 more
  damage, a Brute's 2 with a two-handed weapon, a Ghetto Fighter's 1 with a dagger, and a Battle Mage's,
  Crusader's or Mind Warrior's attacks with its chosen weapon (DSCLOG2's `DAM_KIT_MELEE`, `DAM_EXPERT`).
- The creation screen's THAC0 line has a new Scholar's 1 worse as soon as the kit is chosen or taken back
  (`CR_KIT_THAC0`); before, only after the next roll.

**New: the Scholar kit in Wake of the Ravager** (#270)
- A Scholar there is as in Shattered Lands: its THAC0 1 worse (from creation and every level up), one more
  spell on CHOOSE A SPELL at each preserver level up, and, made new, one more 1st-level spell for each of its
  preserver levels (DSCLOG2's `SCHOLAR_THAC0`, `SCHOLAR_LEVEL_UP`, `CR_SCHOLAR`).

**New: Wake of the Ravager with the in-game rolls, no Loader window; Show Save for its saves** (#264)
- **`Play Wake of the Ravager (in-game rolls).bat`** (`python -m dsloader play --ravager`) starts the sequel
  as `Play Dark Sun (in-game rolls).bat` does Shattered Lands: its folder found as for the Loader's button,
  the dice log unseen with the sequel's own rules and lines, a problem in a message box and `play.log`. The
  in-game-rolls start now makes its dice log by the helper the game loaded, as the window does.
- **`Show Save.bat`** (`python -m dsloader save FILE`) shows a Wake of the Ravager save's party too (its
  sheets read as the game wrote them, 42h, or as the Loader widened them, 48h).
- The follow-up code audit's P1 (the sequel figures zip) settled by the owner: it stays in the mod.

**Docs: the follow-up docs review** (#263)
- [Wake of the Ravager's page](obsidian-edition/RAVAGER.md#not-in-the-sequel-yet) now ends with what
  Shattered Lands has from the mod and the sequel doesn't yet, each checked against the code.
- The README says the in-game-rolls start and Show Save are Shattered Lands only; DEVELOPMENT-KITS no
  longer calls the Shinobi's casting, the arrows' cast sound and `ARROWS_FORBID` missing in the sequel.
- Report: [the follow-up docs review](reports/docs-review-followup-2026-11-27.md).

**New: DOSBox-X, the default engine** (#146, #178, #185)
- The Options tab's **Engine** section chooses DOSBox-X or GOG's DOSBox 0.74; DOSBox-X is the default whenever one is
  found. The Windows release brings DOSBox-X's 64-bit build (its GPL licence and `SOURCE.txt`, the source beside the
  zip); on Linux and macOS the player's own (2025.01.01 or later) counts. Played on Linux; on Windows it starts with
  its music (2026-11-27); not yet run on macOS ([known issues](obsidian-edition/README.md#known-issues)).
- The Loader writes DOSBox-X its own configuration and follows the game through its memory file (no root on Linux);
  window sizes, pictures, speeds and music work as on 0.74, and a **soundfont file** setting plays the music (#146).
- 48 KB more upper memory for DSCLOG under DOSBox-X (#178). Wake of the Ravager starts in it too (#185).

**New: class outfits** (#205)
- Each party member is dressed for their class before any gear goes on, every race but the thri-kreen (whose figure
  is the game's) ([what the party wears](obsidian-edition/FEATURES.md#what-the-party-wears)); the galleries are in
  `obsidian-edition/docs/class-outfits/`, left out of the release zip.
- The creation screen's small figure wears the outfit of the classes picked and changes with each click (#231).
- The outfits keep their colours in every area: drawn in colours no area's palette changes (#230).

**New: Wake of the Ravager's weapons in Shattered Lands** (#149, #154, #157)
- Six weapons the game has none of: the two-handed sword, lotulis, double spear and trikal (gladiators only), javelin
  and darts, with names, icons and six new weapon specs (the weapon window four rows of six; specs saved in a v3
  layout, older saves read as before). The sequel's net isn't brought over: it does no damage, so it is
  no weapon spec in either game.
- Their traits for a specialist: the lotulis and double spear swing at a second foe, a trikal hit can trip, the trikal
  reaches two squares, javelins and darts are thrown faster.
- Carried by the arena's gladiators, Scar's henchmen, Drajian Guards, Silt Runners, White Sand Outlaws and Teaquetzl's
  people (#154); sold by Teaquetzl and Kel's caravan; metal ones by Melkor, obsidian and bone ones for clerics, and
  +1 to +3 versions placed along the way ([the table](obsidian-edition/ITEMS.md#weapons), #157).
- Their icons are the sequel's own from the player's copy, recoloured to each material and glowing in the sequel's
  colour (the Loader's own drawings without it).

**New: Wake of the Ravager, started from the Loader** (#148 to #249)
- **Play Shattered Lands** and **Play Wake of the Ravager** buttons, and `Play Wake of the Ravager.bat` (#156, #197).
- **Taking the party across** from a Shattered Lands save, with every item, effect, kit, spec and spell and the time
  between the games (#151, #155; [taking the party](obsidian-edition/RAVAGER.md#taking-the-party-to-wake-of-the-ravager)).
- **The mod's fixes, rules and displays ported** (#148): the dice log and combat log panel (#172, #188, #232); weapon
  specs and the creation pick (#158, #194); kits in fights, the second sphere and choosing a kit (#161, #163, #164);
  thieves, backstab and stealth (#152, #162); damage lines and the Effects screen (#160, #245, #249); shop prices and
  buying back (#166); Tab, Enter and the red ring (#167, #169); two weapons in heavy armour (#170); F5, F9, autosaves
  and named saves (#173); the Dialogue and Journal tabs (#175); T, Shift+T, S, M, U and I (#176); STORE, RECALL and
  starting gear (#182); first spells and powers at creation (#183); R, F10 and Alt (#186).
- **A level cap by XP of its own**, 5,625,000 shared between a character's classes, levels to 30th by AD&D's tables
  (#189), and **kits and weapon specs past 13th** by the owner's tables, in both games' helpers (#199).
- **All 22 weapon specs** kept across and used in the sequel (#181, #192); magic weapons for them and the mod's gear
  placed, sellers stocked once in a saved game (#191, #193).
- **The six new wizard spells**, cast, learnt and sold as in Shattered Lands (#200, #201, #202).
- **The kits whole**: spell slots (#214), gear forbidden and allowed and a new character's gear (#213, #215), the
  first spec's +1 starting weapon (#209), the sequel's own party fitted to the rules (#207), PSP costs, hit dice and
  a Battle Mage's casting after a hit (#218), casting levels, cures and spells known (#219), the Shinobi's spells
  (#220), the lotulis', double spear's and trikal's traits (#221), the Poisoner's poison and the Spellarcher's arrows
  and Fine Bow (#222, #223, #229).
- **Picking pockets** on a thief's USE screen (#204); **shadows, dust, shine and see-through figures** (#203).
- **DSCLOG2 has room again**: its tables in a resident tail past its 64 KB code segment (#228).

**New: Wake of the Ravager's figures in Shattered Lands' style** (#250, #251, #253)
- The approved redraws of the sequel's figures (Codex's catalogue: 275 pictures, 32 objects given figures of their
  own, the Tarrasque, its film and the drakes) shipped as `dsloader/ravager-figures.zip` and written into the
  Loader's copies by `ravfigures.py`; `RAV_SKIP=figures` the control (#250, #251).
- Tyr's furniture lowered for Shattered Lands' steeper view, walls kept (the owner's choice), in the same zip (#253).
- Codex's fixes after the stock comparison: the Tarrasque's attack run, side poses and walk, and the fire drake's size;
  Tyr's ten shopkeepers redrawn on Shattered Lands' human body. The mod's copy of the catalogue is
  `reports/ravager-figure-redraws/`.

**New: Shattered Lands' screens and icons in the sequel**
- `dsloader/ravui.py` puts Shattered Lands' 45 interface pictures and 221 icons (130 from another number:
  the sequel renumbered its spells) from the player's own Shattered Lands RESOURCE.GFF into the Loader's
  RESOURC2.GFF, in the colours every region of the sequel keeps, as darksun-recompiled's `sl_figures.py
  build-ui` made them on 2026-11-20 (byte for byte the same chunks on the GOG files); the icon pairs, which
  that tool matched by look, are kept as a table. Put in last, and only where the copy still has the game's
  own chunk; the MORE and scroll buttons stay the sequel's. A box on the Options tab (its Wake of the Ravager
  section, `sl_interface`, on by default) turns it off; `RAV_SKIP=sl_interface` is the test control. Played:
  the USE screen and the inventory from `ravager-after-ambush`, with and without. Tests: `test_ravui.py` (#255).

**Changed**
- **XP stops at the cap** in Shattered Lands: a character's XP is held at its share of the 749,999
  cap (one class all of it, several divided, a human less its old classes'), the share `LEVEL_ROOM`
  caps levels by, so none is banked past the top level; the dice log says what wasn't counted. The
  Loader's (`tracker.py`, `game.xp_share`), no DSCLOG memory (#187).

**Fixed: the game**
- **Saves keep improving past 9th level** by the Player's Handbook's tables, and **psionicists save by Dark Sun's own
  table**, in both games (#210). The Military Scout's open-sky +1 is the bow's, sling's and staff sling's only (#210).
- The window routine's failure exit no longer jumps into the middle of a patch; a test scans for any other (#159).
- Copies of the docked combat log panel no longer stay beside it while the view moves (#254).
- A thief who failed more than four locks at one level in a region could try the latest one again (#235).

**Fixed: Wake of the Ravager**
- Most of Shattered Lands' engine fixes, and some of the sequel's own bugs mended: a new character's hit points and
  weapon hand, the message box, a worn item's spell that never ended, saves, the Tyr inn's room
  ([which](obsidian-edition/GAME-BUGS.md#in-wake-of-the-ravager)) (#148 to #195).
- **Items weigh what they do in Shattered Lands** (SSI left 71 of 102 types at 0): heavy weapons, HEAVY in the item
  box, backstab and pockets by weight (#211; `reports/wake-of-the-ravager-item-weights.md`).
- A Justifier has no priest slot before 10th (#214); a double spear swings as a melee weapon (#221); Shattered Lands'
  fixes of the bugs the sequel shares carried over, and a failed lock out of reach until a level
  ([GAME-BUGS](obsidian-edition/GAME-BUGS.md#shattered-lands-fixes-in-the-sequel), #232).
- A berserk creature's side given back as Berserk ends; the dice log counts kills and says a killed creature's last
  HP; DSCLOG2's header says its length (#240). A human with three classes keeps its kits (#239). The dice log shows
  held dice after a second (#235).

**Fixed: the Loader**
- Every Shattered Lands start failed before the game ran (the weapon window's colours read before they were set);
  `test_start_files` now prepares the game from the player's own files (#196).
- With DOSBox-X chosen and none found, the message says so and names the folder it looked in (#227).
- With no Loader window, a change to `autosave` or `quick_save` in `settings.json` is taken within a second (#254).
- Shattered Lands started after a game of Wake of the Ravager has its own new items, people and icons again (#235).

**Docs**
- DOSBox-X the engine in FEATURES, the README, the player's guide, DEVELOPMENT and the patch notes (#146, #178,
  #225); the weapon specs page and the others with the six new weapons and their traits (#149, #257).
- GAME-BUGS says which fixes Wake of the Ravager has (#210's saves too) and its own bugs mended (#206, #217); the port's audit (#208);
  notes for OpenDS and yuan-ti in `reports/community/` (#153).
- The release record caught up (#224, #226; with #218 to #254, #257); a documentation review (#233); **Wake of the Ravager has a page
  of its own**, [RAVAGER.md](obsidian-edition/RAVAGER.md) (#234); nineteen party pictures retaken in the class
  outfits (#252) and the Loader's three (#262); the code audit of 2026-11-27 (#237, #248).

**Dev**
- DOSBox-X: `dsloader/dosboxx.py`, `process.FileMemory`, their tests, and the playtest kit's `PT_DISPLAY`,
  `start_dosboxx.sh`, `dbxadopt.sh` and `dosboxx_memtest.py` (#146).
- Memory passes six and seven: 2,400 bytes of upper memory back for DSCLOG, the item tables moved into the
  Loader's GPLDATA copy, nothing the player sees changed (#150, #179). DSCLOG's and DSCLOG2's room tested and their
  builds failing past the limit (#238, #242).
- A start-up test for Wake of the Ravager and the rule to run both before a push (#198); tests put the rules back
  (#147); the sequel's pick-pocket, game-bug and lock tests (#204, #232); the weapons' play log (#149).
- Refactors with the same output: the dice log's pass as named steps (#246), the outfits' placement tables (#244),
  the sequel's layout holders (#247), the 65 routines both helpers share in `dos/shared_routines.inc` (#243).
- `playtest/`: `RAV_SKIP` writes OBJEX2.GFF once (#235), its controls listed in one place (#236), and the pictures'
  kit (#252).

## Pull request #144 ([merged 2026-11-21](https://github.com/daaki85/darksun-obsidian-edition/pull/144))

No release: these fixes come with the next one.

**Fixed**
- The Loader stops at startup and names the file if it cannot remove a stale game data override.
  This prevents DOSBox and Dark Sun Recompiled from loading incompatible files together (#137).
- The `dicelog` command stops its stats worker and closes its process handle before reconnecting
  after DOSBox exits. It also releases those resources when the command stops or setup fails (#139).
- Autosaves for a new area or a finished fight wait for any quick-save or quick-load request to
  clear. When the Loader detects a loaded save, it drops any autosave that was waiting (#138).
- The journal commits entries before giving their ID to the game. A Loader window opened
  earlier refreshes its journal before recording, and loading an older save keeps later entries
  with the same game time on their original branch (#135).
- Named Saves checks the party records before restoring a file and refreshes changed saves
  even when their file size and timestamp match (#135).
- Bulk loot (T and Shift+T) restores the container and backpack lists when a transfer write fails.
  It leaves the items in place if it cannot pause the game (#136).
- The dice log reports a timed spell reapplication when the caster and effect handle are reused
  and the scheduled expiration changes (#141).

**Docs**
- The upgrade instructions include the `Journal` folder and ask players to verify their history
  before deleting the old Loader folder (#135).

**Dev**
- A play log: [pull requests #136, #140 and #141 in the game](playtest/logs/2026-11-20-open-prs-checks.md),
  with #140's round count fixed and played again (#142).

## Pull request #143 ([merged 2026-11-20](https://github.com/daaki85/darksun-obsidian-edition/pull/143))

No release: the dice log's fix below comes with the next one.

**Fixed: the dice log**
- DSCLOG records the fight, round and combatant with each initiative tie-break, so the log counts
  the rounds that pass between its looks even when creatures out of the fight have old tie-breaks
  in the game's table, and a long burst of skipped rounds that overruns the log's ring is counted
  from the last round shown (`Rounds 4-383 go by at once`, not `232-383`). The in-game panel keeps
  the skipped rounds' marker at every detail level and under the combat filters (#140).

## Pull request #133 ([merged 2026-11-20](https://github.com/daaki85/darksun-obsidian-edition/pull/133))

No release: the dice log's two fixes below come with the next one (2.19.2 doesn't have them).

**Fixed: the dice log**
- An effect put on someone who has it already (Rainbow Pattern or a second Hold Person on a held
  creature) takes the old one's place in the game: the log said `Paralyzed ends on Y` beside the new
  caster's line though the hold went on, or nothing at all when the caster stayed the same. It now
  says `..., in place of the one it had` and no end (records told apart by spell and handle too) (#131).
- With no one in a fight able to act (the whole party Paralyzed and the foes held) the game plays
  the rounds through in a blink. The log put them all under one `Round 1` heading listing everyone
  once a round, most of them as `?`, and took the fight for a new one (a dance rolled again,
  the foes' ACs forgotten). It now says `Rounds 3-7 go by at once: no one in the fight can act`
  and goes on with the right round's order and number (`Round 8: ...`); the combat log's panel
  and its header follow (#132).

**Dev**
- A play log: [the "Paralyzed ends on Templar" of the F10 real-pin play](playtest/logs/2026-11-20-paralyzed-ends-oddity.md).
- A play log: [the "Round 1" at the whole party's hold](playtest/logs/2026-11-20-round-one-oddity.md).

## Pull request #127 ([merged 2026-11-20](https://github.com/daaki85/darksun-obsidian-edition/pull/127))

Obsidian Edition 2.19.2 ([release notes](release-notes/v2.19.2.md)).

**Fixed**

- **F10 moved a held member**: the game's F10 put a Paralyzed or Stuck party member back on its
  turn's first square, with its points. It now does nothing for such a member (#126).

## Pull request #124 ([merged 2026-11-20](https://github.com/daaki85/darksun-obsidian-edition/pull/124))

Obsidian Edition 2.19.1 ([release notes](release-notes/v2.19.1.md)).

**Fixed**

- **F10 gave a held member its walk back**: a member Paralyzed or Stuck after its last step got
  the walk back on F10 (and took a step before the game ended its turn), since the game's pin
  leaves the turn's flags as the last step did. The Loader now gives no walk to a member with
  either effect on it (#123).

**Docs**

- 2.19.0's release notes: the saved-games section's last bullet split and its repeat removed (#122).
- The first code and memory audit's report archived in `reports/archive/` (#121).

## Pull request #119 ([merged 2026-11-19](https://github.com/daaki85/darksun-obsidian-edition/pull/119))

Obsidian Edition 2.19.0 ([release notes](release-notes/v2.19.0.md)).

**New**
- **Tanelyv's chest piece shines** as its arm and leg pieces do (#106).
- **A journal** (the Loader's new **Journal** tab): every talk with the reply chosen, every reward
  and message, under the game's day and area, kept on disk (`Journal/`) and following the saves
  (its newest entry's id in the game's global numbers 198 and 199).
- **Picture and music device** (Options, from the next start): Plain, Scanlines, TV or Sharp for
  the game's picture (DOSBox 0.74's scalers and `openglnb`), and the music sent to any MIDI
  device of Windows'. Seen on Linux only; the music device not heard.
- **The chance to hit before the swing**: with an enemy chosen with Tab, what the d20 must show
  and the chance, on the dice log's line and in the combat log's header, worked out as the game's
  attack does (`hitchance.py`; DSCLOG unchanged).
- **Quick save, quick load and autosave**: F5 saves at once, F9 opens the load window on those
  saves, and the game saves by itself after an area change and a fight, all on a fifth page of the
  save window, QUICK (`quicksave.py`; DSCLOG's `QS_KEY` and `SAVE_TICK`, four header fields from
  +1878, signature `DSCLOGvd`).
- **Quests on the Journal tab**: open and finished, read from the script flags and numbers the
  story is kept in (45 quests: `quests.py`; `questdraft.py` drafts the table for developers).
- **Showing what can be used**: hold Alt on the map, out of a fight, for a gold ring under every
  door, container, body, item and person a click does something with, and the nearest ones' names
  (`usable.py`; DSCLOG unchanged).
- **Squares in reach**: on a party member's turn a small cross on every square one click can
  still walk to, by the game's own rules of movement (`squares.py`, DSCLOG's `TINT_PASS`; header
  field `SQUARES_ON` +1890, signature `DSCLOGve`). **DSCLOG's room**: #112 left 224 bytes of the
  segment and 36 paragraphs of upper memory, less than quick save and the squares needed, so their
  two long routines run from the tail (`TAIL_CALL`: code in the tail is new) and the squares' map
  lies in DSCLOG's own PSP (71,440 bytes then, 48 bytes and 1 paragraph left). With the room #115
  freed and #116's 48 bytes: 70,304 bytes, 1,184 bytes of the segment and 72 paragraphs of upper
  memory left.
- **The chance to hit under the pointer**: on a party member's turn the roll needed and the chance
  float over the enemy the game's pointer rests on (`hover.py`; DSCLOG unchanged).
- **R hides and shows the squares in reach**, the owner's request: on the map in a fight, kept in
  `squares_shown`, said in the dice log and over the member. Read from the BIOS keyboard buffer
  (`keywatch.py`), so DSCLOG is unchanged; R is in none of the game's key tables (A, which the
  owner named, toggles the game's animations: every key the game binds is now in
  HOW-THE-GAME-WORKS.md).
- **F10 takes a whole move back**, the owner's request (`moveback.py`; DSCLOG unchanged): after the
  last step the game's F10 put a member back unable to walk; the Loader gives the walk back when
  it has seen the last step and then F10's doing in one turn, never after an attack (one that
  kills leaves the member its turn: seen in the game). Switch `move_back`.

**Changed**
- **Fewer switches** (#110), for a simpler Options tab and the mod's rules as meant: the combat
  log, the rule changes but hit dice, half-giants' weapons and helms, weapon specialization, STORE
  and RECALL, the shops and thieving, the graphics and the controls are always on; an older
  settings file's False for one is passed over.
- **Spell arrows' item box heads its list SPELLARCHERS:** (#109), and with no Spellarcher in the
  party, spell arrows another member has readied (an old save) go back into its pack.
- **Spell arrows shot by anyone outside the party cast their spell** (#108), at the archer's
  highest level, so the elf champion's Chill Arrows chill as a Spellarcher's do.
- **The champions' bout** (#107): the halfling's staff sling, DEX 22 for the Tohr-kreen, the
  halfling and the elf, the elf's Fine Bow and 24 Chill Arrows, and the defiler in the Bracers of
  Defense AC 6 that were Mikquetzl's.
- **The Flame Blade is the Searing Blade** (#106), an obsidian short sword +2, so the priest
  spell's weapon alone has the name; a saved game's is remade as the dice log runs.
- **Magic items glow in the colours their stories call for** (#106): the game's colour cycler turns
  green and violet too, not only water and fire (Greenbright green, Mindshard violet).
- **The release zip** leaves out the developer pages, the tests and `docs/viewer.png`; the manual
  links to them at the release's tag (#97).
- **The chance under the pointer shows nothing with the look pointer**, whose click only looks (the
  owner's request).
- **The combat log's panel is put away while the map is not the screen** (the owner's report: it
  covered the save and load windows' QUICK button and list), and comes back with the map.
- **The Loader's tabs show their names whole** ("Dice lo", "Journa" with six tabs): the divider
  leaves the right-hand pane the width the names need. Seen on Linux only, where they were whole
  before too.
- **The new switches** are in the Options tab's In the game section (the chance to hit, the squares,
  F10, Alt) and Saves (quick save, autosave), "Fewer switches" having taken the Controls section.

**Fixed**
- **The code audit, part 1** (#111): Negative Plane Protection's save no longer writes past the new
  spells' records; a magical item sold with the Loader's window closed is no longer lost; the
  Loader moves items only with the game held still, so no list is cut into another.
- **Smaller, from the same audit** (#111): the Elven Leader's Gythka +1 isn't drawn as Kreenfang; a
  Ravager at kit level 0 has the table's first AC; a second new character's gear isn't skipped; a
  file held a moment by a virus scan no longer starts the game without the dice log; settings
  changed by two Loaders at once are both kept; the item lists' writes hardened.
- **DSCLOG's interrupt handling and memory margins** (#112): its handlers leave interrupts as the
  game had them (the game's clock lost ticks), copies clear the direction flag, a removed mouse
  handler is forgotten, A20 is turned on again if found off, upper memory starts at CA00h for more
  room beside DOSBox's tables, and memory in pieces is warned of too.
- **The elven slavers' leader's Goodbye** no longer goes straight to the arrest, from OpenDS's
  triage (no pull request: committed to the branch).
- **The Characters tab with a game attached** stayed empty since "Fewer switches" (`KeyError:
  'stealth'`): `viewer.py` still asked for a switch gone from the tab. Found with the Loader's
  window on a running game and fixed alike by #115 and this branch (one fix kept);
  `test_switch_names`.
- **A thief's later attacks in a round after a backstab** are judged on their own (#116): they
  were 2 worse to hit and still counted as from behind, the target's DEX and shield ignored.
- **Three older Loader bugs** (#118): the dice
  log no longer gives the character being made an age of its own after each roll of the creation
  screen's die (it now says the screen's AGE once, at DONE); on Linux a DOSBox the Loader's window
  didn't start is seen to close (it said "Connected" on), and a reload no longer logs "Loader error
  in the party table" from the closed game's empty memory.

**Docs**
- **The change records** (#98): shorter patch notes, each release's news in its notes, the
  CHANGELOG's older entries archived and its labels made New, Changed, Fixed, Docs and Dev.
- **The player pages' small fixes** (#100): troubleshooting for a Python the `.bat` files don't
  take and for the wrong game folder, Linux's window, every save name Show Save takes, the
  README's version, licence and credits, lighter GIFs.
- **The player's entry points reordered** (#101): the folder README in the order a player needs
  it, the root README a pitch and three steps, the guide's shared notes said once.
- **The developer pages restructured** (#102): `DEVELOPMENT.md` the entry point (architecture,
  glossary, a map of every module, a contributor checklist), the rest in `DEVELOPMENT-INTERNALS.md`.
- **In-game checks of the pages** (#103): the look box's picture retaken, with a creature's
  defence line; the combat log's buttons measured for the playtest guide.
- **One home for each reference** (#104): weapon specialization a page of its own, the kits a line
  and a section each, a place for every item, each rule said in one page.
- **Features a catalogue, and a People page** (#105): FEATURES.md one short entry for each switch,
  in the Options tab's order; the story's people on a spoiler page of their own.
- **Named saves aren't a backup history**, and DSCLOG's room recomputed for this build (#112).
- **The second documentation review's fixes** (#113): the multiclass rule as the code has it,
  rules now always on no longer written as switches, the random monsters' divide by zero and "Out
  of memory in OEOpenGraph" out of the game's bugs, more troubleshooting, the Elvenkind picture
  retaken; this section sorted and numbered; `.gitattributes` and `.gitignore` out of the zip.
- **The final documentation review's fixes** (#117): the CHANGELOG's header back, the multiclass rule, always-on rules no
  longer written as switches, the removed off paths out of the developer pages, the dice log's
  picture retaken.

**Dev**
- **The playtest kit** (#99): one startup checklist, the memory edits in RESEARCH, HISTORY by
  topic, the logs indexed, finished reports archived.
- **The code audit's tests** (#112): DSCLOG's header fields at their offsets, its interrupt
  handling in the emulator, the Loader's names within DSCLOG's room, every player's page in the
  manual; a release step runs the tests with the game's files; the start-up hook no longer takes
  a branch with `-2` on it for a session's handed random name.
- **Tidying** (#102): `dsloader/guidepage.py` taken out, the combat log's design brief archived,
  the rest-order prototype moved to `playtest/logs/files/`.
- **DSCLOG's room freed** (#115): the off paths of
  the switches always on since #110 taken out of DSCLOG (their rules' tests, the game's ways behind
  them, `MANUAL_ON`) and of the Loader, about 1.1 KB freed for what comes next; the rules switched
  still are kept.
- **The final code audit's fixes** (#117): the
  Loader's rules start at the always-on ones and its dead off-branches are gone, the header test
  ties each constant to its own field, temporary files are each writer's own and never left behind.
- **The last audit's two small items** (#118): the
  stats thread takes its idle step while no game is attached (it looked every millisecond), and
  `crash-logs` keeps the newest 20 freeze reports. Tests for these and the three bugs above.
- **`dsloader/questdraft.py` is left out of the release zip**; `test_release` checks the zip and that
  no module that ships imports it.
- **DSCLOG's header fields by name** (`test_header_offsets`): two branches had added fields at the
  same offsets under one signature, and every constant still named a field.
- **The playtest kit**: tools for the additions (`picpattern.sh`, `tabhit.sh`, `qsave.py`,
  `usable.py`, `squarewalk.py`, `hoverlabel.py`, `gamekeys.py` and more), `PT_NO_EDIT=1` for a
  fight and an arena trip with no memory edit, the game's key tables, the Loader's window on a
  second display.

## Pull request #96 ([merged 2026-11-17](https://github.com/daaki85/darksun-obsidian-edition/pull/96))

No release: nothing in `obsidian-edition/` changed.

**Dev**
- **Session branches named after the task** (CLAUDE.md): a cloud session makes `claude/<task>` before
  its first push instead of using the random name it is given, since a session can make branches but
  not delete them.

## Pull request #95 ([merged 2026-11-16](https://github.com/daaki85/darksun-obsidian-edition/pull/95))

Obsidian Edition 2.18.0 ([release notes](release-notes/v2.18.0.md)).

**Changed**
- **DSCLOG's room: a fourth memory pass** (the kit rebalance had taken the helper's segment from 960
  bytes spare to 320, and upper memory once installed from 83 paragraphs to 43). It freed 304
  bytes: two routines in place of sequences written out at each site, `ES_THINGS` (the things'
  segment in ES, 23 sites) and `SHEET_OF_AX` (a sheet by its number, 19), and
  `CREATURE_SHEET_AX` for two more; the table of the Loader's file copies keeps each name once and
  makes its `D:\` path as the file is opened (`COPY_PATH`), not a 16-byte path an entry. Now 624
  bytes of the segment spare and 62 paragraphs of upper memory ([DEVELOPMENT.md's
  limits](obsidian-edition/DEVELOPMENT-INTERNALS.md#the-limits)). Checked in the game
  (playtest/logs/2026-11-16-memory-pass-4.md): the copies opened (`objects_on` 1), a fight (hiding,
  a backstab, poison and its save, specialization), the see-through figure, View Character and
  Effects. Tests: the byte patterns of `test_saves` and `test_shadow_gone`, and
  `test_regions_opened` (the table's names). DSCLOG 70,464 bytes.
- **A warrior's THAC0 with the kit's chosen weapon only** (after The Complete Thief's Handbook's Swashbuckler): the Swashbuckler, Battle Mage, Crusader and Mind Warrior no
  longer have it with every weapon. `PROBE_THAC0` and `CR_THAC0_BASE` leave it out (the sheet's
  THAC0 is the classes'), and the new `WAR_HIT`, in `PROBE_ATTACKS` after `KIT_TO_HIT`, takes the
  creature's THAC0 (+1Fh) less a warrior's (21 less the kit's level, 1 at best) off the attack's
  THAC0 with a weapon of the kit's chosen weapon spec (with weapon specialization; without it the
  kit's kinds: `SWASH_KINDS`, `KIT_BM_KINDS`, melee). The Swashbuckler picks its weapon of choice
  on the weapon window after DONE (`LV_DUE` one, `KINDS_ALLOWED` the long sword, dagger and short
  sword; no specialization's bonus or attacks: a thief's chosen kind is plain); its thief skills'
  −10 went too, for bad luck (below). The Loader's THAC0 for each weapon (`game.weapon_hits`) and the dice
  log (`_kit_attack`) show it as "Swashbuckler (a warrior's THAC0)" (`kits.war_hit`). Tests:
  `test_dsclog`'s `test_war_hit`, `test_thac0`, `test_thac0_line`, `test_swashbuckler`.
- **The Scholar: a spell more learnt, no slot more** (after trying a sure scroll
  learning and INT's bonus slots on this branch): one more spell at each level up (`LV_SCHOLAR`), one
  more for each level at creation (`KIT_MADE` in the picks) and on changing class to preserver
  (`PROBE_DUAL_SPELLS`), as up to 2.17; its slot more at each spell level is gone (`PROBE_SLOTS`,
  `kits.slots`), and it learns from scrolls as any preserver. Its −1 to hit stays, which its touch
  spells, Minute Meteors and Turn Pebble to Boulder roll with, and Acid Arrow too: `SPELL_HIT` makes its
  fighter's THAC0 1 worse for a Scholar (the dice log says so). Test: `test_spell_to_hit`. KITS.md's slot table has
  no column for it. Tests: `test_scholar_picks_one_more`, `test_slots`, `test_int_learn`'s Scholar,
  `test_slots`' `test_kits`.
- **The Arcanist: its preserver spells cast a level higher** (in place of two spells a turn): `PROBE_SPELL_LEVEL`'s new `ARC_LEVEL` adds 1 to a party Arcanist's wizard spells'
  level for their duration and damage (the new wizard spells, 196-201, too; `kits.arc_level`). The
  two-spells probes are gone: `PROBE_CAST_MARK`, `PROBE_CAST_DONE`, `PROBE_END_TURN`,
  `PROBE_ROUND_MARK` (vectors 93h-96h free again) and `ARC_HOLD`'s clearing in `PROBE_SCROLL`. Its
  d3 hit die stays. Test: `test_arc_level` in place of `test_arcanist_second_spell`.
- **The Poisoner: each melee weapon poisons once a fight** (as a dose is used
  up): `PROBE_POISON` poisons a party Poisoner's hit only if that hand's weapon hasn't this fight
  (`POISON_USED`, a new header byte at +1860: bit N main hand, N + 4 off hand, cleared by the dice
  log as each fight starts, `kits.TSR_POISON_USED`); the hand from `KIT_OFF` (+1861), which
  `NOTE_SHOT` sets for a melee attack with the left hand's weapon (its item's +11h 10). Tests:
  `test_poisoner`, `test_note_off_hand`; the dice log's "is poisoned by the hit" follows the same
  doses (`_poison_dose`). Checked in the game (playtest/logs/2026-11-14-quiver-turn.md part 6).
- **One kit a character**: `DK_ASK` asks no kit after DUAL of a human that has a
  kit already (the kit byte's places, its low six bits, not 0; not `KIT_OPEN`; the game's own
  party's `OWN_BIT` isn't a kit); one with none is asked as before. KITS.md's kit pairs stand for
  older saves' characters. Test: `test_dual_kit` rewritten.
- **The Myrmidon: its second weapon spec the polearm** (after *The Complete
  Fighter's Handbook*'s military weapons; in place of melee specs only, tried first): a new
  Myrmidon picks one weapon spec as any fighter (the bow too, not the polearm: `KINDS_ALLOWED`'s
  `MYRM_POLEARM`, `restrict.allowed_kinds`), and the Loader gives it the polearm as its second
  (DSCLOG's `MYRM_POLEARM` at DONE, after the weapon window, so the roster's copy the game writes then
  has it, and `weaponchoice.kinds_for`, `kits.POLEARM`), both going on to mastery and grand mastery as before;
  `LV_DUE` no longer asks for two. Its starting gear's plain polearm goes in the backpack. A
  Myrmidon of an older save keeps its two. Checked in the game (playtest/logs/2026-11-15-kit-rebalance-checks.md,
  with every other kit changed on this branch). Tests: `test_myrmidon_polearm`, `test_myrmidon_polearm_second`,
  `test_myrmidon_two_weapons`, `KindsAllowedTests`.
- **A second documentation review** (five read-only reviews: player pages and the Loader's wording,
  the reference pages, the developer pages, the playtest kit, the pictures): every kit changed since
  2.17 marked "(was ...)" in the patch notes, the Spellarcher's line shortened, the Loader's items in
  order and the mod's own fixes apart; a kit's warrior THAC0 where it shows (not the creation
  screen's), the Swashbuckler's pick, the Fine Bow with the mundane bows, the Spellarcher's dice-log
  lines; the developer pages' sizes after pass 5, STORE and RECALL's ids (8B0h, 8B1h), the stand-in
  rule, the quiver's write-up, the spell grid with the screens, contents lists; the playtest guide's
  creation section regrouped, the unchanged game in RESEARCH.md, `levelup.sh` on the first icon
  (113,71: it clicked the 7th place since the grid changed). The Loader says "from the next start"
  one way, "Connected to the game (process N)" for DOSBox or the recompiled program, and Names over
  figures says it covers the arrows left. Pictures retaken: dicelog, dialogue, viewer (the status
  line), kalzith-body (his Ashen Robe); new-spells-2 without Fogbolt's box, shown in new-spells
  already. Test: `test_doclinks` maps the features page's Kits to DEVELOPMENT-KITS.md. Checked in
  the game (playtest/logs/2026-11-16-doc-review-2.md): levelup.sh at a real level-up.
- **DSCLOG's room: a fifth memory pass** (96 bytes): `NS_FLAGS_IRET` keeps the six-instruction way
  back of 14 sites once (each a jump to it), `FINE_ITEM` the Fine Bow's name look-up for `FINE_HIT`
  and `IB_MATERIAL`, and the never-shown "BURNING ARROWS" is gone. 688 bytes of the segment spare,
  65 paragraphs of upper memory once installed. Code audit: one comment fixed (the Fine Bow's name is
  `spellarrows.FINE_BOW`). Checked in the game (playtest/logs/2026-11-16-memory-pass-5.md): the Fine
  Bow's box and shot, Entangle, the DUAL window. DSCLOG 70,416 bytes.
- **CHOOSE A SPELL's icons centred**: the game fills its window's 21 places
  (WIND 17500) middle five columns first, then the right-hand column, then the left, so past 15
  spells (the game's own 4th level, 16; the 1st with the new spells, 18) the grid sat right of
  centre. Compared with the unchanged game (its window the same; at creation the unchanged game
  offers no picks). The Loader's RESOURCE.GFF has the first 18 places six to a row, filled row by row,
  centred (`spellgrid.py`, from `icons.py`). Tests: `test_spellgrid`. Checked in the game: a
  Spellarcher's 1st-level picks in the new grid, a click on Shocking Grasp's new place taking it.
- **No Loader gear on the creation screen's stand-in**: a character left a while on the creation
  screen with its kit marked had its gear given then too (the dice log's "starts with ..." lines
  before its spell picks), and again after DONE; the game threw the first away. `game.being_new`
  now passes over a New record while the creation screen is up (`GameData.creating`), only the one
  DONE made (`making`). Test: `test_dicelog`'s `test_being_new`. Checked in the game: a Spellarcher
  renamed and left 25 s with its kit marked, no gear lines until after DONE, then once.
- **The Spellarcher: no Burning Arrows, saves as the spells', a Fine Bow and arrows to start** (after the game's manual and The Complete Fighter's Handbook): **Burning Hands**, a
  cone from the caster in the manual, is not a touch, so it makes no arrows (`ARROW_KNOWS` skips the
  first of `ARROW_SPELLS`, its place kept so the Loader's `USE_WHO` stays; `spellarrows.RETIRED`,
  and `SpellArrows.make` refuses it); Chill Touch, a touch in the manual, keeps its arrows. An
  arrow's target saves only as against the spell ("all normal saving throw attempts"): against
  Chill Touch, not Shocking Grasp or Vampiric Touch (`ARROW_SAVE` and `spellarrows.SAVED`, added
  earlier on this branch, gone). A new Spellarcher has a **Fine Bow** (name 173h, DSCLOG's 50th
  extra name: `NAMES_EXTRA` 50): **+1 to hit**, not magic (`FINE_HIT` in `PROBE_ATTACKS`; its item
  box "Hit +1", `IB_MATERIAL`; "+1 fine" in `game.weapon_hits` and the dice log's THAC0 line), and
  **24 Chill or Shocking Arrows** for the touch spells it picked as it was made (24 of each for
  both, no plain arrows), else 24 plain arrows (`spellarrows.starting_gear`, from
  `weaponchoice.kit_gear`; startgear's bow is the Battle Dancer's alone now). The arrow buttons'
  texts say a save stops Chill Touch, and none the others. Tests: `test_spellarrows`'
  `StartingGearTests` and `test_burning_hands_retired`, `test_dsclog`'s `test_fine_bow`,
  `test_item_box_material`, `test_spell_arrows` and `NamesTests`. Checked in the game
  (playtest/logs/2026-11-16-spellarcher-fine-bow.md): Spellarchers made with Shocking Grasp, with
  Chill Touch and Shocking Grasp, and with neither (their arrows as above, the Fine Bow in the
  missile slot, "Hit +1" in its box, "T16" on its weapon line); the USE screen with no Burning
  Arrows button for one knowing Burning Hands; a shot with "+1 fine" in the THAC0 line.
- **The Spellarcher, after *Dragon* #214's "The Complete Half-Elf"**: a spell slot makes
  **one** spell arrow (was 5 a preserver level); one stack of each spell, 24 at most, the arrow
  joining it wherever it is (a new stack in the quiver if empty, else the pack; a full stack takes
  none, no slot used); the arrows **last until shot** (no fading at a rest: the rest hook,
  `vanish` and `REST_REQUESTS` gone); the quiver no longer keeps them (`PROBE_TAKE`, its vector
  F7h, `QUIVER_KEPT` and `QUIVER_LOCKED` gone, and the game patch `take`); only a Spellarcher
  carries them (`ARROWS_FORBID` for readying; the game asks nothing of a backpack move, so
  `spellarrows.return_strays` takes any another member is given back to the Spellarcher, out of
  fights with the inventory shut); its plain arrows no longer 1 better: its
  **spell arrows** are +1 from 5th preserver level and +2 from 9th (`PROBE_ARROW`'s
  `ARROW_PLUS_NOW`, `kits.arrow_plus`); it wears **no armour, helm or shield** (`KIT_LIGHT`'s
  `BARE`, `kits.BARE_KITS`; bracers, robes and a cloak of protection allowed), its class's armour
  left behind at creation (`weaponchoice.kit_gear`). Tests rewritten: `test_spellarrows`,
  `test_dsclog`'s `test_spellarcher_arrows` and `test_spell_arrows_spellarchers_only`
  (`QuiverTests` gone), `test_kits`' `SpellarcherBareTests`, `test_dicelog`'s rest test.
  KITS.md, the player's guide, ITEMS.md, DICE-LOG.md, FEATURES.md, DEVELOPMENT-RULES.md and the
  patch notes say so. DSCLOG 70,256 bytes.
- **The Wayfinder: initiative only**: its Move +2 is gone (`KIT_MOVE`'s path
  block, the viewer's line); its initiative as below (its own +2, no penalty when down). Test:
  `test_scout_and_path_finder`.
- **The Sentinel: no initiative, −1 to hit without a shield**: its +2 initiative
  is gone (`PROBE_INIT`); `KIT_CHAMPION` now takes a Sentinel's melee attack without a shield in a
  hand 1 worse (`kits.champion`); its AC 2 better with one stays. Tests: `test_champion`,
  `test_dsclog`'s Sentinel cases.
- **The Grove Warden: its sphere's weapons** (in place of no metal weapons):
  `KIT_FORBIDS` gives the Grove Warden the Seeker's `SPHERE_ALLOWS` path (no bow kept),
  `KF_SPHERE` now the kit's class less 1, mod 4 (a druid's sphere as a ranger's); `kits.forbids`.
  Its kit gear is fitted as any kit's (`kit_gear`). Tests: `test_kits`' `test_seeker`,
  `test_dsclog`'s `CanUseTests.test_kits` (a Warden of each sphere).
- **The Crusader and Mind Warrior: their extra attacks with the chosen weapon alone**: with weapon specialization on, `WAR_KIT_HALVES` gives no warrior's 3/2 from 7th level
  with every melee weapon; the chosen weapon spec's expertise (3/2, 2 from 7th) is the extra
  attack (`kits.warrior_attacks`' `spec`). Without the rule, as before (their weapon kinds are any
  melee weapon). Tests: `test_warrior_kits_attacks`, `test_war_kit_expertise`.
- **The Mind Warrior: a fifth fewer PSP** (was a tenth): `PROBE_MAX_PSP` and
  `PROBE_CR_PSP` divide by 5 (`kits.MIND_PSP`). Tests: `test_max_psp`, `test_cr_psp`.
- **The Justifier: its chosen weapon spec specialized, the bow at expertise**:
  `SPEC_OF_SHEET`'s ranger bow path (a bow not chosen) skips the Justifier's step up
  (`specialize.skill` the same); a bow it chose is specialized. Test: `test_justifier`.
- **Two weapons: always on** (on purpose: the ranger's, Twin-blade's and Battle Dancer's two-weapon exceptions mean nothing without the rule): the Options switch
  "Two weapons" is gone (`game.RULE_SETTINGS`, the viewer's list, the player's guide's table);
  `game.RULES_ALWAYS` puts `RULE_TWO_WEAPONS` in every rules word, an older settings file's False
  passed over. Test: `test_viewer_settings` uses another switch.
- **The Twin-blade and the Brute: the cahulaks the Twin-blade's**: `KIT_FORBIDS`
  lets a Twin-blade hold them (a blade in each hand) and keeps a Brute from them (`KF_CAHULAKS`;
  `kits.forbids`' `cahulaks`), so a Brute can't dual to air cleric either (`DUAL_BANS`, `dual_bans`:
  no two-handed melee weapon it may use). In light armour a Twin-blade's cahulaks have no penalty
  on either head (`PROBE_TWO` passes it over before `CAH_ADJUST`, as before). Tests: `test_kits`'
  `test_cahulaks` and `test_brute_no_air_cleric`, `CanUseTests.test_kits`.
- **The Seeker: no bow exception, no bow expertise**: its bow follows its sphere
  (a fire Seeker has none; `KIT_FORBIDS`, `kits.forbids`), and it has no ranger's bow expertise unless
  the bow is its weapon spec (`SPEC_OF_SHEET`, `specialize._skill`). A forbidden missile weapon goes
  into the backpack at creation (`weaponchoice.kit_gear`). The weapon window offers it only its
  sphere's weapons, the bow among them where the sphere allows one (`KINDS_ALLOWED`,
  `restrict.allowed_kinds`: no other ranger is offered the bow). Tests: `test_seeker`,
  `test_seeker_bow`, `test_ranger_expertise`, `KindsAllowedTests`.
- **The Swashbuckler: bad luck** (in place of a flat penalty to every skill): each thief skill
  roll 0 to 25 worse, rolled each time: the game's (`PROBE_BELT`, a d26 less 1 from the game's seed,
  kept in the header's `BAD_LUCK`, +1862, and `BAD_LUCK_WHO` for the dice log's line, "-N
  Swashbuckler's bad luck") and the Loader's (`kits.bad_luck`: pickpocket.py, stealth.py). The
  skills shown are without it. Tests: `BeltTests.test_swashbuckler`, `BadLuckTests`.
- **The Lifebinder: Cell Adjustment a d4 more** (a non-psionicist picks four powers of
  one discipline, so a Lifebinder may have it): `CELL_SITE` (`kits.CELL_MORE`); the dice log shows
  "1d4 = 4, +1d4 = 3 (Lifebinder)"; the Healer's and Rescuer's 1 more (`kits.CELL_PLUS`, as their cures
  1 more a die: "1d4 = 3, +1 (Healer)"). Tests: `test_cell_lifebinder`, `test_manual_lines`.
- **The Wild Fury's check at −4 again** (after trying it without): `WILD_CHECK` −4.
- **The Shinobi's spells** are said to be its own short list (21), not every preserver spell.
- **The Wayfinder: its own +2 initiative, no penalty when down**: `PROBE_INIT`
  adds a Wayfinder's own 2 (`WAYFINDER_INIT`, `kits.WAYFINDER_INITIATIVE`) to the party's Path-finder
  1; `PATH_DOWN` and `GameData.path_lost` are gone. Test: `test_scout_and_path_finder`.
- **The Assassin's and Shinobi's light armour sleeps with the kit**: `KIT_FORBIDS`
  tests `KIT_AWAKE` before `KIT_LIGHT`, and `restrict.kit_forbids` and `forbidding_kit` take only
  awake kits'. Test: `CanUseTests.test_kits` (a human Assassin asleep, then awake).
- **The Healer and Lifebinder never know the harming spells**: Cause Light, Serious
  and Critical Wounds, Cause Disease, Poison, Slay Living (`AV_HARM` in `AV_KNOW` and `AV_GRANT`) and
  Harm (`NS_PRIEST_KNOWS`); `kits.NO_HARM`, `knows_heal`; the Healer's cosmos spells given by the
  Loader leave them out, and one made before has them taken away (`kits.avenger_heals`). Tests:
  `test_avenger_spells`, `AvengerHealTests.test_healer_and_lifebinder`.

**Fixed**
- **A code audit of the branch** (its findings, each fixed):
  - The dice log counted a Poisoner's dose only on a helpless target's hit, so after a weapon had
    poisoned an awake foe, its next hit on the same foe, held, was logged "poisoned by the hit"
    though DSCLOG poisons once a weapon a fight: every melee hit counts now (`_poison_dose`).
    Test: `test_poisoner_on_a_helpless_target`.
  - A Poisoner's `POISON_USED` (+1860) was cleared by the dice log at the first round's line, a pass
    after the round began at times (a first hit before it poisoned twice), and never without the
    dice log: DSCLOG clears it itself at a fight's first round (`ACID_ROUND`).
  - The Loader's figures (`game.weapon_hits`, the dice log's THAC0 line) gave the Swashbuckler's,
    Battle Mage's, Crusader's and Mind Warrior's warrior THAC0 with the rule for kits off, which
    DSCLOG doesn't: `kits.war_hit` takes the rule (`kits_on`). Test: `test_war_hit`.
  - `MYRM_POLEARM` put the polearm in a Myrmidon's second spec slot with nothing in the first (the
    weapon window closed without a pick): without the Loader, `LV_DUE` would then take it for the
    one pick and never ask. It waits for a first now (the Loader fills both). Test:
    `test_myrmidon_polearm`.
  - `GEAR_GIVEN` was left set once `GEAR_HOLD` had the gear in, and the Loader ORs into it: a
    needless redraw later. `GEAR_HOLD` clears it. Test: `test_gear_hold`.
  - Left as it is: the dice log reads the Swashbuckler's bad luck (`BAD_LUCK`, the last roll's)
    when it reads the roll, so two thief rolls in one pass show the second's luck on both.
- **The dice log's damage on a held target** (found in the kit checks): a Paralyzed creature takes
  a spell's most (the game's rule, as for one Out Cold), but the dice log said so only for Out Cold,
  so a held Arena Guard's "takes 15 from Magic Missile" stood under a roll of 9 with no word why.
  The line now says `(Paralyzed: the most the dice can do)` too (`_paralyzed`, `game.helpless`).
  Checked in the game (playtest/logs/2026-11-15-kit-rebalance-checks.md part 11): a held Templar,
  8 rolled, "takes 10 from Magic Missile (Paralyzed: the most the dice can do)". Test:
  `test_paralyzed_takes_the_most`.
- **A Brute could still change class to air cleric** (found in the game): the DUAL window greys
  only whole classes, so CLERIC stayed open for earth, fire and water, and the game's sphere menu
  makes its title row, or the menu closed, the air class. `PROBE_SPHERE` now checks the class the
  answer makes against the member's kits (`SPHERE_BARRED`, `KIT_BANS`) and, for a barred one, sends
  the game to the window's close (86B68h) with no change; EARTH, FIRE and WATER as before. Checked
  in the game (playtest/logs/2026-11-15-kit-rebalance-checks.md part 9): before, Cermak (a Brute in
  memory) became an air cleric on closing the menu; after, no change, and EARTH made him an earth
  cleric. Test: `test_sphere_barred`. DSCLOG 70,768 bytes.
- **A new character ADDed in a later session lost the Loader's creation gear** (found in the kit
  checks: a Myrmidon's polearm, a Swashbuckler's armour, a fighter's chosen weapon in place of the
  bone long sword). The game writes the character to the roster (CHARSAVE.GFF) at the end of DONE,
  after the psionic powers; the Loader's gear came after it, in memory only, for three reasons:
  the character reads Okay, not New, until after that write (`finish_new`, `class_gear`, `kit_gear`
  and `startgear.fill` give only to New ones); the Loader cleared `GEAR_DUE` while DSCLOG's weapon
  window was up, giving nothing; and `GEAR_WAIT` (VIEW CHARACTER's) cleared it when STATS weren't
  fresh, which on the creation screen they never are. Now DSCLOG names the character (`GEAR_WHO`,
  +1867; `game.being_new`), the Loader leaves `GEAR_DUE` set while the window is up, `GEAR_WAIT`
  and the new `GEAR_HOLD` (at the end of `CR_WEAPONS`, before the roster write) test for the Loader
  by its heartbeat (`LOADER_BEAT`, +1865, from the dice log's stats thread), and `GEAR_HOLD` waits
  for its gear (up to about ten seconds). Checked in the game
  (playtest/logs/2026-11-15-kit-rebalance-checks.md part 7): two fighters, slots 1 and 2, given a
  short sword and sling, and a bow, arrows and short sword, ADDed after a restart with them. Tests:
  `test_gear_hold`, `test_gear_due`, `test_being_new`. With weapon specialization off,
  `CR_WEAPONS` returned before naming the character, so `GEAR_HOLD` waited for nothing and the kit
  gear and fuller starting gear (which need no weapon specialization) still missed the roster: the
  new `GEAR_MARK` names it there too (not an EDIT that kept its race, classes and kit), and
  `GEAR_HOLD` holds the write. Checked in the game (playtest/logs/2026-11-16-roster-gear.md): a
  Swashbuckler made with the rule off, and the Myrmidon of the kit checks (long sword picked, the
  bone polearm in the backpack, the sling), each ADDed after a restart with all of it and, the
  Myrmidon, both weapon specs. Tests: `test_creation_weapons_site`,
  `test_creation_gear_held_rule_off`. DSCLOG 70,688 bytes.
- **An archer's turn lost with its last arrow** (the game's bug): the weapon
  attack routine (5883Ah) cuts a shot's attacks ([BP-8]) to the arrows left (5899Ah; "Out of ammo"
  with none) and, once that many are made, writes 63h to the attacker's +181h (58C45h), which ends
  the turn (5844Eh). A kill with attacks left lets anyone go on (the caller's loop), so an archer
  that killed with its last arrow lost a turn any other kill keeps. DSCLOG's new sites `AMMO_CAP`
  (5899Ah: the round's attacks before the cut kept) and `AMMO_TURN` (58C38h: a party member's attacks
  made compared with them) keep it; monsters as the game has them. Against a target still standing
  the turn ends as before (the game's rule: an attack command spends the turn unless it kills).
  Checked in the game (playtest/logs/2026-11-14-quiver-turn.md): Ester, one arrow and two shots,
  killed the Templar and kept her turn (walked on); without the two patches the turn went to Jenna.
  DSCLOG 70,208 bytes (+80).

**New**
- **An archer's arrows left, and its turn when the quiver runs dry**:
  `quiver.py`: after each party shot, "Arrows: N left" (the quiver's count) or "Out of arrows"
  floats over the archer (labels.py, the charges' blue and priority). A party member whose volley
  its quiver cut short keeps its turn against a target still standing: DSCLOG's `AMMO_OKAY` sites
  (5843Fh, 584A4h, 5850Eh) make the attack command's "target still Okay" tests answer "fallen" for
  it, NEW_AS_OKAY's jbe/ja kept in the same patches. A top-up of the quiver from the pack at each
  turn's start was built and seen working (the log's part 4), then taken out on purpose:
  reloading stays the player's. Tests: `test_quiver.py`; `test_gamepatch`'s
  `test_new_counts_as_okay` counts the three. DSCLOG 70,272 bytes.

**Changed**
- **Wild Fury's Wild Fighting is The Complete Barbarian's Handbook's again**: fighting wild is −3
  to hit and AC 3 worse (no worse than 10) for the fight whatever the check, and a passed check
  adds the extra melee attack and +3 damage on top; a failed one still gives the penalties alone.
  Before, a passed check gave the gains with no penalty, which made the kit near free at a mul's
  CON (70% to 95%). Gerakis's Wild Fighting, the same code, changes with it. The Loader (`wild.py`)
  sets KIT_WILD's bit N for anyone fighting wild and bit N + 4 as well when the check passed;
  DSCLOG already read the two bits apart, so only its comments changed (DSCLOG.EXE rebuilt
  identical). The Loader's to-hit figures (`game.weapon_hits`) and the dice log (`_kit_attack`)
  count the −3 either way. Tests: `test_wild.py`, `test_dsclog`'s `test_wild_fury` (bits 0x44:
  +1 attack, −3 to hit, +3 damage) and `test_wild_ac`, `test_now`'s `test_unarmed_kits`.
  KITS.md, DICE-LOG.md, DEVELOPMENT-RULES.md and the patch notes say so.

## Pull request #94 ([merged 2026-11-11](https://github.com/daaki85/darksun-obsidian-edition/pull/94))

Obsidian Edition 2.17.1 ([release notes](release-notes/v2.17.1.md)): an audit of 2.17.0 (the
DSCLOG changes, the Loader's Python and the documentation, each read by a reviewer of its own).
DSCLOG unchanged (70,128 bytes). The reviews found no correctness bug in the code.

**Fixed**
- **A manual page's title escaped once** (`manual._page`): a heading with "&" gave "&amp;amp;" in
  the page's `<title>`. Test `test_title_escaped_once`. The release test reads pictures (`src=`)
  as well as links on the patch notes page.

**Docs**
- The player's guide's "Making a party" and KITS.md's "Choosing at creation" name the psionic
  picks after DONE; GAME-BUGS.md has Kurzak's door; PATCH-NOTES.md lists all ten manual pages and
  moves the ranger's window title from Bug Fixes (it was the mod's own window, at creation and at a
  level up) to weapon specialization; the #93 entry has its release line and DSCLOG's figures,
  and DEVELOPMENT.md's limits are 2.17.0's (`UMB_KEPT` 83 paragraphs spare); DEVELOPMENT-RULES.md's
  lock playtest is back with the locks, the pocket tests named in tests/test_pickpocket.py; the
  README says the patch notes page is in the release's folder; the playtest kit's notes: the
  doorway save opens within 10 game seconds, the weapon window's title for the Crusader and Mind
  Warrior, and the walkthrough no longer named by its public source.
- Left as it is: a thief caught at a pocket under 2.16 stays barred from that person for good in
  a save of then; the "until a level" rule counts from 2.17 on.

## Pull request #93 ([merged 2026-11-11](https://github.com/daaki85/darksun-obsidian-edition/pull/93))

Obsidian Edition 2.17.0 ([release notes](release-notes/v2.17.0.md)).

DSCLOG.EXE 70,128 bytes (64,576 in its segment), 960 of its segment spare; `UMB_NEED` 6,477
paragraphs (1,705 spare), `UMB_KEPT` 8,099 (83 spare). 2.16.1's: 69,360 and 1,728 spare.

**New**
- **Psionic powers picked at creation**, for full psionicists and for others. The game gave every new character of a
  discipline the same four powers and Mind Blank, and every psionicist its level's row of a
  table (5, 6 or 11). Now DONE opens the level up's PICK A PSIONIC POWER window for as many picks
  (four; a psionicist 4, 5 or 10), after a warrior's weapon window: one not a psionicist picks from
  its own discipline (the discipline button stays on it), a psionicist from all three. Mind Blank
  is still everyone's; powers known are left out of the list; EXIT leaves the game's own for the
  picks unmade; EDIT with the same classes and discipline keeps the powers; the game's own party
  (START GAME) keeps the game's. DSCLOG's `PSI_GRANT` (66DDEh), `PSI_ASK` (from `CR_WEAPONS`),
  `PSI_LIST` (86143h) and `PSI_CYCLE` (8631Ah), gamepatch `psi_grant`, `psi_list`, `psi_cycle`.
  DSCLOG.EXE 70,128 bytes. Seen in the game: a fighter (telepathy: two picked, two the game's on
  EXIT), a 3rd-level psionicist (ten picked across the three), EDIT, a character dropped and added
  back from the roster with its picks, and START GAME's party with the game's powers
  (playtest/logs/2026-11-11-psionic-picks.md).
- **The manual: the player's pages as web pages that link to each other, in the download.** The
  zip's `manual` folder has ten pages, each made from its Markdown (which stays the source and
  reads the same on GitHub): `index.html`, the start page, from the README; the player's guide,
  features and rules, kits, items (spoilers), creatures (spoilers), the game's bugs fixed (some
  spoilers), the dice log line by line, how the original game works, and the changes from the
  original game (`changes.html`, from PATCH-NOTES.md through `patchnotes.py`). Each page has a bar
  of all ten (the one on show marked, the spoiler pages marked so, their own warnings kept) and an
  index of its sections and subsections; they share `manual/manual.css` (the patch notes' look and
  fonts, loaded once, not in every page). Links between the pages go to the HTML files with the
  same anchors (`KITS.md#x` is `kits.html#x`, the README `index.html`, the patch notes by path or
  GitHub address `changes.html`), pictures to `../docs/`, and the development pages, the changelog
  and the rest of the repository to GitHub. The Loader's **Help** button opens
  `manual/index.html` (`viewer.HELP_PAGE`, `manual.START`); `player-guide.html` beside the Loader
  is gone, now `manual/player-guide.html`.
- **`dsloader/manual.py`** makes them (`python -m dsloader.manual`; `python -m dsloader.guidepage`,
  now its alias, too), from the guide's converter made general: Markdown blocks parsed
  recursively, so a list item can hold tables, code, pictures and paragraphs (the guide's two
  tables inside list items, its CHA prices and DEX modifiers, showed as raw `|` rows), fenced code,
  block quotes (the Announcer's and Legcrusher's lines), `***bold italics***`, `<https://...>`
  addresses, a numbered list's start, table column alignment, lazy continuation lines, and
  GitHub's anchors for repeated headings (`-1`, `-2`), with links' text in a heading's anchor as
  GitHub has it. `patchnotes.body` takes the manual's link rule for its copy; the root's
  `patch-notes.html` is unchanged. Tests `tests/test_manual.py` (replacing `test_guidepage.py`):
  each page and the style up to date (the failure names the command), every relative link and
  picture a file in the zip and every `page.html#anchor` one that page has, no link to a `.md`
  file, no id twice on a page, no Markdown left showing, the converter's pieces, and Help's page
  read from `viewer.py`'s source (no tkinter needed); `test_help_opens_the_manual` in
  `test_viewer_options` with tkinter. The README, its front page's documentation list, the
  player's guide and DEVELOPMENT.md (the folders, Build, the tests, Making a release) say so.

**Fixed**
- **Kurzak's door, open but barring the way** (a save named "error doorway blocked"). The
  pens' entryway (squares 99,33-34) was drawn open and both its leaves (objects 2145-2146) were
  open, but the game's live walk map still had square 99,34 shut: the party could not step into
  the doorway, and Legcrusher, sent to fetch them, stood still for good (his only way to them).
  The dice log now puts it right (`kurzakdoor.py`): in the pens, out of fights, with both leaves
  open (their map record's +12h, bit 08h) and the square shut for 10 game seconds (longer than a
  door's swing), the square is floor again, and the log says "Kurzak's door: open, but its doorway
  was barred on the map; opened". On that save Legcrusher walked through at once and said
  his line, and the party walked through to Kurzak ("I'm glad you listened to Legcrusher"). The
  game's own call was checked too, unchanged: it opens the door, and Legcrusher comes through it.
  Tests `tests/test_kurzakdoor.py` (playtest/logs/2026-11-11-doorway-blocked.md).
- **Kalzith's background fits Athas** (a sorcerer's apprentice doesn't, where wizardry is
  a crime and the sorcerer-kings keep magic to themselves and their templars). He kept the tallies
  for a merchant house in Draj, was taught in secret by a defiler among its caravan hands, and was
  caught by the templars drawing life from a noble's garden; then the arena's line as before, on a
  second page (`kalzith.py`'s "Who are you?"). Seen in the game: both pages fit his window
  (playtest/logs/2026-11-11-kalzith-background.md).
- **A pocket is barred until a level only when the thief is caught**. With **Thieves as in AD&D**, a fumble the thief slipped away
  from barred that thief until a level gained, and the game said "Magramar needs another level to
  try them again", which told the player more than the thief could know. Now a thief who slips away unnoticed may try
  again at once; one caught (the pick and the move silently both failed) is remembered as
  `pickpocket.caught_key` and may try that person again once a thief level is gained, others at
  once (without the switch, caught is for good, as before). The game's words stay in the story:
  "Kurzak catches Magramar's hand!", and a try too soon "Kurzak remembers Magramar, and keeps a close
  hand on their purse."; the rule's reason is in the dice log alone. An older save's fumble keys
  are ignored. Tests `test_caught_with_thieves_as_in_add`, `test_slips_away_with_thieves_as_in_add`.
- **A ranger is asked for a weapon of expertise, not a specialty**. Creation's
  weapon window had a fixed title, "PICK A WEAPON SPECIALTY,", though a ranger (or a Battle Mage, a
  Crusader, a Mind Warrior) takes expertise and each weapon's box already said "EXPERT IN". DSCLOG's
  `LV_TITLE_OF` now gives "PICK A WEAPON OF EXPERTISE," when `PK_WORD` judges the first kind
  expertise. DSCLOG.EXE 69,424 bytes. Seen in the game (a new human ranger); test `test_pick_title`.
- **The release has the patch notes' web page** (2.16.1's didn't). The page is
  made at the repository's root, beside PATCH-NOTES.md, and the zip is the obsidian-edition folder
  alone, so no release had it. The Release workflow now adds it to the zip's folder, next to
  the manual's folder (`.github/add_to_zip.py`), and attaches it to the release on its own too.
  Its links are all web addresses, so it works from the zip. Test `tests/test_release.py`; the
  README's documentation list names it.

## Pull request #92 ([merged 2026-11-11](https://github.com/daaki85/darksun-obsidian-edition/pull/92))

No release: nothing in `obsidian-edition/` changed (it is 2.16.1's, byte for byte).

**Dev** (the playtest kit)
- **The installers from a private repository.** `env.sh` names `INSTALL`, the private
  `daaki85/darksun-installation-files` checked out beside this repository (`PT_INSTALL_FILES` to
  override). `setup_game.sh` and `setup_ravager.sh` run its `join.sh`, which rebuilds both
  installers in `$WORK/dl` and checks their checksums; `setup_guide.sh` takes the walkthrough from
  it. Tried from an empty work folder: game extracted, walkthrough made into text. The guide and
  CLAUDE.md say how.

## Pull request #91 ([merged 2026-11-11](https://github.com/daaki85/darksun-obsidian-edition/pull/91))

Obsidian Edition 2.16.1 ([release notes](release-notes/v2.16.1.md)).

DSCLOG.EXE 69,360 bytes (63,808 in its segment), 1,728 of its segment spare; `UMB_NEED` 6,429
paragraphs (1,753 spare), `UMB_KEPT` 8,051 (131 spare). 2.16.0's: 69,344 and 1,744 spare.

**Fixed** (from a review of the repository by ChatGPT, checked against the code first)
- **S never takes an item without paying for it.** `sell.sell` unlinked every item and paid the
  total at the end, so a failed money write left the gear gone and the purse unchanged (and, with
  the key counted once, never retried). Now each item is paid for, then unlinked, and the pay taken
  back if it can't be. Tests `test_a_failed_money_write_takes_nothing`, `test_a_failed_unlink_is_not_paid`.
- **A save put back in a slot with its old time is copied to Named saves.** `namedsaves.sync`
  skipped a slot whose copy was as new or newer, whatever it held, so a restored older backup left
  the named folder offering the newer save. A copy is now the slot's only with the same time and
  size, or the same bytes. Tests `test_older_backup_put_back`, `test_same_name_other_bytes`.
- **"Copy as Markdown" on the patch notes' page says "Copied" only when it was:** a failed copy
  shows the text selected, with a note to press Ctrl+C.
- **The Help page (player-guide.html):** its index has each section's subsections, as the guide's
  contents do (Fighter, Thief, Saving throws...), and its links to the mod's other pages (KITS.md,
  FEATURES.md...: 37) go to their GitHub copies, whose heading anchors a browser follows (a local
  .md file opens as plain text, or not at all). Test `test_index_and_other_pages`.
- **Links that left the zip:** DEVELOPMENT.md's links to `../playtest/` and `../CHANGELOG.md` go
  to GitHub; `test_shipped_pages_stay_in_the_zip` keeps every shipped page's links inside the
  folder.
- **A failed lock is remembered by what it is, not its map number** (the 2.16.0 audit's leftover).
  `locks.py` kept the thing number the lock's script was started on; the game hands map things'
  numbers out again as it makes and drops them, so a lock could be forgotten, or another barred.
  A failure is now remembered as the lock's object and place (`o1568@201,1402` for Pehtucl's
  chest), and the table DSCLOG reads is made from whatever things are that lock now
  (`locks.things_now`); an older key's bare number is read as before. Seen in the game: Gerakis's
  failure at the chest barred his next try. Test `test_a_lock_by_what_it_is`.
- **A second body's T no longer replaces one not yet taken** (the audit's other leftover). DSCLOG
  kept one pending T; a second, before the Loader had taken the first, overwrote it. Now
  `LOOT_KEY` leaves a T as the game's key (the window stays open, to press again) while
  `LOOT_THING` isn't FFFFh, and the Loader sets it back once it has taken the body
  (`loot.release`). Seen in the game: Pehtucl's body and a guard's, one after the other, both
  taken. Test `test_one_pending_at_a_time`.
- **Caps Lock no longer swaps T and Shift+T** (from the 2.16.0 audit). `LOOT_KEY` took the mode from
  the letter's case, which Caps Lock turns round; it now reads the Shift keys held (the BIOS
  keyboard flags, 0:0417h bits 0-1). S has no mode, so either case already sold the same. Tests
  `LootKeyTests` (test_dsclog_drawing).
- **A T or S whose work fails is counted once** (from the audit): an error other than the game
  being busy with its lists left the key unhandled, so the dice log tried it again each pass.

**Changed**
- **The playtest kit no longer fetches the game, Wake of the Ravager or the walkthrough from public
  links** (sharing them would be piracy). The setup scripts take one's own copies
  put in place by hand, and say so when they're missing; the Drive copies' downloads are
  restricted.
- **Code tidying from the audit:** a stack is priced by its count as stored, as the game's own
  sale (83D6Bh) does (was at least 1). `test_worn_and_held_kept` is now `test_a_body_slot_kept`
  (what it tested: plain_gear's slot test), and `test_worn_and_held_lists_untouched` checks that a
  worn and a held sword are left alone. Old switch names in comments (`RULE_HI_BACKSTAB`,
  `RULE_HI_BUYBACK`, "RULE_HI 64") now the merged rules' (`RULE_THIEF_TABLE`, `RULE_HI_CHA_PRICES`).

**Docs**
- **Reorganised, from the review**:
  - The player's guide's **Options tab at a glance** is a table of every switch: its Loader label,
    default, when it takes effect (at once, next start, new characters, first visit) and where its
    details are; `tests/test_optionstable.py` keeps it in step with the Loader's labels. The guide's
    opening names the places and people the labels show.
  - The packaged README's **What it does** is eight short families with links; its update section
    has Updating, Backing up your saves, **Compatibility with older saves**, What the Loader writes
    and Uninstalling; its documentation index links **Weapon specialization and damage**.
  - The Loader's longest option texts are shortened to the switch's effects (the names kept; the
    detail is in FEATURES.md).
  - DICE-LOG.md: looting and selling under a new **Inventory and shops**. ITEMS.md: the item
    indexes first, the mod's own items' details after.
  - PATCH-NOTES.md is **Changes from the original game**, with an **At a glance** summary, a
    **Documentation** section (How the game works, moved out of The Loader), and a subtitle that no
    longer promises every change; the web page carries the note on unreleased changes.
  - The old combat log design handoff moved out of the shipped `docs/` to
    `reports/combat-log-design-handoff.md` (now `reports/archive/`).
  - The root README's What's new holds the current release only.
  - The playtest guide: a **Startup procedure** first (about 1,900 words, read in full), then
    **Recipes** by job and **The route through the story**; dated incidents moved to
    `playtest/HISTORY.md`. CLAUDE.md's summary cut to the essentials.
- **From the review:** the 2.16.0 release notes said each merged switch keeps its saved choice;
  it does only when the old pair agreed (`game.fold_merged`: one off, the merged one off), now
  said, and in the changelog. The update steps (the release notes, the README) name the **Named
  saves** folder with `settings.json`, and the backup steps the `cloud_saves` folder the game
  reads first. The guide's weapon table gives the bow (1d8) and sling (1d4) their own dice, as the
  game rolls them (was "by the missile"), and its opening names what has no switch (the keys, the
  game's fixed bugs, the footman's pick; was "every rule change"). The patch notes' Spellarcher
  says its arrows fade at the next rest. `docs/viewer.png` retaken (the toolbar's Help button).
- **The combat log's pictures retaken with the panel's present font** (8 pixels a line, 7 lines
  docked, 12 expanded): `docs/combat-log.png`,
  `combat-log-expanded.png`, `combat-log-detail.png` (now from Pehtucl's ambush, not the alarm
  fight) and `combat-log-live.gif`, with their alt texts. The GIF is DOSBox's own 320x200
  screenshots taken about 14 a second (Ctrl+F5 in a loop), not window grabs: the window is 4:3
  (playtest/logs/2026-11-11-combat-log-shots.md).

## Pull request #90 ([merged 2026-11-11](https://github.com/daaki85/darksun-obsidian-edition/pull/90))

Obsidian Edition 2.16.0 ([release notes](release-notes/v2.16.0.md)).

DSCLOG.EXE 69,344 bytes (63,792 in its segment), 1,744 of its segment spare; `UMB_NEED` 6,428
paragraphs (1,754 spare), `UMB_KEPT` 8,050 (132 spare). Before the T and S keys, 69,136 (63,584,
1,952 spare); before the pointer and lock changes, 68,976 and 2,112 spare. The polearm's reach took 384
bytes of the segment (68,592 bytes before it).

**New**
- **Selling plain gear in one go** (the member on show, plain gear only):
  on a shop's screen **S** sells the plain weapons, armour, shields and clothing in that member's
  backpack (no plus, no power; not worn or held; not ammunition or metal; not keys, nor what
  the shop won't buy), each
  at the game's price (its value, times the count for a stack; 60% with Shops as in AD&D, as DSCLOG's
  SELL_PRICE). DSCLOG's `SELL_KEY` (only while the shop's loop has run in the last two BIOS ticks:
  `SHOP_LOOP` now marks the time) makes the key Escape and notes the member on show (the game's
  3931h:25Bh) and the merchant (header +1852 to +1858); `sell.py` sells once the shop is shut. Seen in
  the game with a save (Kalzith's shop, before ammunition and metal were kept: Gerakis 10 things for 119, K'ratchek 12 for 98, the
  magic ones kept: playtest/logs/2026-11-11-selling.md); tests/test_sell.py.
- **Legcrusher at the fountain**: sent to fetch a party that is in the fountain's
  room or the passage before it, he says they are out of their cells, yells for the guards (the
  fountain drowns it) and attacks alone, instead of his warning (`kurzak.with_fountain`, script 136).
  Seen in the game; tests `FountainTests`.
- **Looting a body in one go**: with a body's (or any container's)
  window open, **T** takes everything in it into the party's backpacks and **Shift+T** all but plain
  weapons (no plus, no power); what has no room stays. DSCLOG's `LOOT_KEY` (in the INT 16h hook)
  makes the key Escape, which shuts the window, and counts it with the container (the game's
  DS:05E6h, its map thing while the window is open) and the mode (header +1846 to +1850); the
  Loader's `loot.py` moves the things once the window is shut (each to the first member, in the
  party's order, with a free backpack cell, as a picked pocket's), links the container's list again
  from what stays or gives it back when empty, and logs who took what, with the purse's sound. Seen
  in the game (Pehtucl's ambush: his body with Shift+T, all 11 things taken; a guard's with Shift+T,
  the bow and sword left, then T: playtest/logs/2026-11-11-looting.md); tests/test_loot.py.
- **A lock or a pocket a thief failed is tried again by that thief only after a level gained**
  (*Player's Option: Skills & Powers*' open locks), with **Thieves as in AD&D**. A new
  site, `LOCK_SITE` (803D3h, the game's skill check's chance), makes a lock the member failed at its
  thief level now out of reach (`LOCK_BARRED`, at DSCLOG's header +1844, kept by the Loader's
  `locks.py`); a fumbled pocket (failed, unnoticed) is refused to that thief the same way
  (`pickpocket.fumble_key`). Another thief of the party may try either. Being caught stays final.
  Traps: the mod's only trap, Pehtucl's chest's needle, is spent whether found or sprung, so no
  rule is needed there. DSCLOG.EXE 69,136 bytes. Seen in the game (Pehtucl's chest:
  playtest/logs/2026-11-11-lock-retry.md); tests/test_locks.py.
- **Staff sling stinkpots** (AD&D's Arms and Equipment Guide), under the cahulaks' switch, now
  **Weapon traits** (the setting `cahulaks` as before, so a 2.15.0 settings file keeps its choice;
  `RULE_HI_CAHULAKS`; `game.RULE_STINKPOTS` names it). It had a switch of its own on bit 2 of the
  rules for a while; merged, bit 2 is free again. The staff sling's shot is a clay pot of burning sulphur: 1d3 crushing against any
  size (DSCLOG's `STINK_SIDES` makes item type 0's sides 3 in the game's type table, at its read and
  at each pass of the main loop; 4 again with the rule off), and a hit that did damage (`STINK_HIT`,
  from the cahulaks' `CAH_HIT` site) makes a target that is neither undead (the game's test, 7BE20h)
  nor immune to poison (7B492h's share of the poison damage kind) make the game's own save against
  power 176 (paralysis/poison/death, every modifier counted). A failure is Nauseated, a new effect
  (75), for 1d3+1 rounds, added through 76442h under Stinking Cloud's number: `NS_HIT` takes 2 off the
  nauseated creature's attacks, and `NS_ENTRY` names it NAUSEATED with Stinking Cloud's icon (the
  game's table of effect names ends at 74; its entry is kept past Reflected Image's). The dice log
  names the save for the stinkpot and gives the rounds (`MN_STINK`, `MN_NAUSEA`), and the to-hit
  breakdown `-2 Nauseated`. (Tests: tests/test_stinkpots.py; `test_to_hit_effects`. Seen in the game
  2026-11-10: a held target nauseated, a free one's save, a nauseated attacker's -2,
  playtest/logs/2026-11-10-stinkpots.md.)
  Dispel Magic doesn't end Nauseated: the game's weighs only effects 0 to 73 (its loop, 7936Ch).
- **Polearm reach**, under **Weapon traits** too: a combatant, party member or foe,
  whose hands hold a polearm and no other weapon (a shield beside it, or a bow in the missile slot, is
  fine) strikes in melee at two squares as well as at one. One new site, `REACH_SITE` (`gamepatch`
  "polearm_reach", 2211Fh: the end of the combatant distance routine, 1A0A:2BA5h): a distance of 2 is
  1 for the game's melee tests (the pointer's sword, the attack pointer's click, the walk arrow's
  click on a foe, the walk to attack arriving, the step switch's case 19, and the computer's attack
  choice in overlay 612Eh), told by the way back, when the attacker's hands qualify (`REACH_HANDS`,
  `kind_of_type`'s polearm) and the game's line test (898:00A4h) finds no wall between. The type's
  range byte stays 1 (above 1 the attack routines take a weapon for a missile weapon, playtest/logs/
  2026-11-10-polearm-reach.md). Two squares diagonally count 3 (no reach); the reach goes over a
  creature between; the computer still walks up beside its target and uses the reach only on a foe
  already two away. (Tests: tests/test_reach.py. Seen in the game 2026-11-10: a polearm swung from two
  squares with no movement left, the bow in the missile slot left alone, playtest/logs/2026-11-10-polearm-reach.md.)

**Fixed**
- **From the code audit before 2.16.0:**
  - The stinkpot and the cahulaks' tests at a hit (DSCLOG's `CAH_HIT`, and the cahulaks' second
    swing) read the attack's item type, `[BP+14h]`, which the game leaves unset for a natural
    attack (no item, `[BP+12h]` -1). A claw or fist with a stale 0 there would have been a
    stinkpot. Both now need an item, and the stinkpot a shot (`[BP+16h]` over 1), not a blow with
    the staff sling. Test `test_not_a_natural_attack_or_a_blow`.
  - T could lose things when the game had too few free things to make a member's backpack list:
    they were unlinked from the body before the list was asked for. `loot.take` now makes or finds
    each taker's list while planning, before anything moves. Test `test_no_list_to_be_had`.
  - A game restarted in the same DOSBox keeps DSCLOG's header address: the dice log's lock table,
    and its T and S counts, are now taken afresh on attaching.
  - S cleared the shop's stamp as it counted, so a Loader pass before the shop had shut could
    sell while the shop's code still ran. The dice log now waits `SHOP_FRESH` ticks after it sees
    the S, and the shop's loop re-stamps if it is still running. Seen in the game: the sale comes
    as the shop shuts.
- **The sewer grate's hack wants a melee weapon**. The weapon search (script 137
  at A79h) took whatever was in the weapon hand, a bow too; now the first item in either hand that
  is a melee weapon, and with none no "Hack the lock off." is offered. The scripts can't read an
  item's type, so the test leaves out the kinds held in a hand that aren't melee weapons
  (`scriptfixes.NOT_MELEE`, checked against the game's data by `test_not_melee_kinds`). And the
  hack named the wrong weapon: on a find the game looped once more, and that step copied the next
  item over the found one ("hacks the lock off with his Bow" with an axe in hand); now the search
  ends on the find. Seen with a grate save: the axe used, and with only a bow in hand no
  hack (playtest/logs/2026-11-11-grate-melee.md).
- **Semyon's shipment reaches an emptied weapon rack** (his tip, then an empty rack). A rack the party had emptied has no list of contents, and `semyon.ship` only added to one;
  now it makes the list (`semyon._new_contents`, from the game's free things). Seen with a save (playtest/logs/2026-11-11-semyon-rack.md); test `test_rack_emptied`.
- **Every thri-kreen leaves a thri-kreen's body** (the arena's died as a human's
  Dead Body). DSCLOG's body choice (PROBE_WORN at 59412h) names the dead Tohr-kreen's body (2666) for
  any dying thri-kreen (its sheet's race), once the game has the Loader's objects (OBJECTS_ON), not
  only the champions' Tohr-kreen; the body is added to the Loader's SEGOBJEX copy whatever the
  switches (`champions.body_chunks`). Seen in DOSBox (a guard made a thri-kreen: its body 2666).
  (Test: `test_champion_body`.)
- **Pehtucl's chest spoke with the last face shown** (Kalzith's, after talking
  to him). Its script set no portrait, so the dialogue window kept the last one; it now sets the
  window's emblem first (GPL 54h with 0, `pehtuclchest.EMBLEM`), and the dice log names the lines
  "Narration". The script is the Loader's copy, so saves already past the pens have it too. Seen in
  the game (playtest/logs/2026-11-11-lock-retry.md).
- **The pointer left images of itself on the map** (in a fight, after 2.15.0).
  2.15.0's audit turned interrupts on for the whole of PROBE_SCROLL's pass (the map's main loop), so
  the game, which draws its pointer from the mouse's interrupt (keeping what is under it, to put back
  when it moves), could draw it in the middle of DSCLOG's own drawing. Now they are off again while
  DSCLOG draws (`DRAW_MASKED`: the dust and whirlwinds, the view drawn again, the panel, the labels,
  a drag's or the Loader's scroll), as before 2.15.0, and on for the rest (the sounds, the clicks).
  DSCLOG.EXE 16 bytes larger (68,992). Not reproduced here before the fix (sweeps of the pointer with
  the view drawn again 30 times a second showed none); seen not to recur after it in the same test.
  (Tests: tests/test_scroll_interrupts.py.)
- **The Spellarcher's arrows play their spell's cast sound as they are made** (no sound). The Loader asked for it from the map's main loop (`SOUND_REQ`), which doesn't run while the
  USE screen, where the arrows' button is, is open. Now it hands the sound over with its answer
  (`PICK_SOUND`, as a picked pocket's), and DSCLOG's `ARROWS_ASK` plays it at once (Burning Hands'
  and Shocking Grasp's 81, Chill Touch's 78, Vampiric Touch's 82). DSCLOG's size unchanged (the 8
  bytes in the segment's padding).
- **The stealth rule's "enemy beside" counts a big creature's every square** (a thief hid in shadows next to an otyugh). The test measured from each foe's own square; a creature
  bigger than one square (the sheet's byte +3Dh: & 7 its squares to each side, / 8 its squares north,
  as the game's distance routine, 1A0A:2BA5h through 1A0A:2AB4h, has them) could stand beside the
  thief with its square two away. `stealth.footprint`, `stealth.touching`. (Tests:
  `test_big_enemy_beside`, `test_big_enemy_north`.)

**Changed**
- **The hide and pickpocket sounds about 5 dB louder** (still too quiet). DOSBox plays every
  clip at the same peak (the descriptor's +0Ah, 6Eh, isn't a volume: from 20 to 127 the output
  peaked the same), so `sound-data/make.py` puts each through its soft limiter harder (hide 12 dB,
  was 3; pick 9, was none): in DOSBox's output their loudest 400 ms went from -32.9 and -36.1 dBFS
  to -27.5 and -30.5, against the game's fight sounds' -26.7 to -31.2
  (playtest/logs/2026-11-10-sounds-denser.md).
- **The combat log panel's font a pixel bigger**: the X11 misc-fixed 5x7 glyphs (public
  domain, as the 4x6 were) in a cell 5 wide and 8 high with the shadow, so 7 lines docked (was 8) and
  12 expanded (was 14). `smallfont.py` keeps each glyph's 7 rows as two hex digits.
- **Six switches merged into three**, freeing three of DSCLOG's rule bits with bit 2
  already freed (the Weapon traits merge): four free now, room for the rules to come. Each keeps one
  setting's name, so a saved choice carries over (`game.fold_merged`: if the old pair differed, the
  merged switch is off): **Saving throws against spells** (`spell_save`:
  the spell save and DEX instead of a doubled d20; bit 8, the spell save's, which only the Loader
  acted on, free), **Shops as in AD&D** (`cha_prices`: the leader's CHA and buying back magical
  items; RULES_HI 64 free), **Thieves as in AD&D** (`thief_table`: AD&D's thief skills and the
  backstab's dice; RULES_HI 128 free). `game.RULE_SPELL_SAVE`, `RULE_BUYBACK` and `RULE_BACKSTAB`
  name their switches' bits; the Options texts, FEATURES, the guide and DEVELOPMENT-RULES name the
  switches. A 2.15.0 settings file's `no_doubled_save`, `buyback` or `backstab_dice` unticked unticks the
  switch it joined (`game.setting_on`), and the first save folds it in and drops the old key
  (`game.fold_merged`, from `launch.save_settings`), so a player keeps the game's rule they chose.
  (Test: `test_merged_switches`.)
- **The pick is the footman's pick and the axe the battle axe** (*Player's Option: Skills & Powers*): every pick (the game's type 112, Deepbiter's and the stone picks', and the
  Loader's Metal Pick, 127) 1d6+1, was 1d4+1 (the horseman's); against a large target 2d4 (was 1d4),
  and the axe 1d10 (was its 1d8). DSCLOG's PROBE_TYPES_FILL sets type 112's sides (no switch, as
  the Great Axe's material), `npcitems` the Metal Pick's; LARGE_DICE and `sizes.LARGE_DICE` the
  large dice (with **Creature size as in AD&D**). KITS', FEATURES', the guide's and
  HOW-THE-GAME-WORKS' tables. (Tests: `test_room_and_filled`, `test_sizes`, the KITS table's. The game's
  type table read 1d6+1 for both picks in the game, playtest/logs/2026-11-10-stinkpots.md.)
- **Grand mastery's die is the next greater die size, against every target** (Player's Option:
  Combat & Tactics). It was 2 more sides (a d12 became a d14) and was lost against a large target:
  the creature size rule's large dice (SIZE_DICE, at the swing) replaced the step PROBE_SPEC_DAMAGE
  had made. Now DSCLOG's NEXT_DIE (d2, d3, d4, d6, d8, d10, d12, d20) steps the die at the attack,
  the View Character and inventory lines, and a grand master's large dice: a long sword 1d10, and
  1d20 against a large target. The dice log says `(1d20 for 1d8: a large target, grand mastery)`.
  (Tests: `test_grand_mastery_next_die`, `SizeTests.test_grand_master_on_large`, `NextDieTests`. Seen in
  the game 2026-11-10: a grand master's long sword 1d20 on a large Templar,
  playtest/logs/2026-11-10-grand-mastery-large.md.)

**Docs**
- docs/options.png retaken: the Options tab with the merged switches (Weapon traits, Saving throws
  against spells, Shops and Thieves as in AD&D), Rule changes and New content open; 706 x 2473.
- KITS: a table of every weapon spec's dice, man-sized and large, with and without grand mastery
  ([Grand mastery's damage](obsidian-edition/WEAPON-SPECS.md#grand-masterys-damage); `GrandMasteryTableTests`
  keeps it in step with `sizes.LARGE_DICE` and `specialize.next_die`). The staff sling's row is its
  stinkpot's: 1d3, 1d4 under grand mastery.
- The stinkpots in FEATURES ([Staff sling stinkpots](obsidian-edition/FEATURES.md#staff-sling-stinkpots)),
  DEVELOPMENT-RULES, ITEMS, DICE-LOG, the player's guide and the patch notes; DEVELOPMENT's sizes.
- The polearm's reach in FEATURES ([Polearm reach](obsidian-edition/FEATURES.md#polearm-reach)),
  DEVELOPMENT-RULES, ITEMS, the Options text, the player's guide and the patch notes; DEVELOPMENT's
  sizes.
- The player's guide's magic items: "Six scrolls" named as Kalzith's, and the defilers' scrolls listed
  (any preserver spell; the champions' bout's defiler always has one); ITEMS likewise.

## Pull request #89 ([merged 2026-11-10](https://github.com/daaki85/darksun-obsidian-edition/pull/89))

Obsidian Edition 2.15.0 ([release notes](release-notes/v2.15.0.md)).

DSCLOG.EXE 68,032 bytes (image 68,000: 62,480 in its segment, 5,520 in the tail), 3,056 of its
segment spare.

In short:
- **Three new rules**, each a switch on by default: **held targets** as in AD&D (a blow on a held or
  sleeping creature hits automatically, for normal damage), **creature size** (AD&D's weapon dice
  against large targets; Hold and Charm Person fail on them) and **cahulaks** as Dark Sun has them
  (a head in each hand, and a hit that can tangle).
- **Spells, psionics and monsters as the manual describes them**, Turn Undead by AD&D's table among
  them; the missile and hostile touch spells **roll to hit**.
- **Resting** heals by the priests' spells and natural healing; **dual-classing** as the manual has it.
- **New gear:** the Boots of Speed; more cahulaks (a Cahulaks +2, metal and obsidian cahulaks); the
  game's own Polearm +1, never placed before; foes who fought with their fists are armed.
- **Air clerics may use cahulaks**, and the Brute may dual-class to air cleric; **every thri-kreen**,
  foes too, throws a chatkcha twice a round.
- **The dice log** has a readable layout, a summary as each fight ends, and Turn Undead's rolls.
- **The combat log panel** has a smaller font (8 lines docked, 14 expanded), and its Short lines
  read as the readable layout does.
- **The Loader** has a Help button that opens the player's guide; Fastest is the default speed.
- **Smoother play:** steady pace without the choppy walking; shadows, dust and see-through figures
  drawn for less.
- **Graphics no longer disappear in a busy area** (the game's 300 picture slots reused), nor do
  figures after many gear changes.
- **The creatures' table** (CREATURES.md): every creature, its figure, its size and whether it can
  be tangled.
- **Fixes:** the game's (Scare's save, "can't save" that saved, Pehtucl's ambush, missiles from
  behind, the Quicksilver Glove, Alagorn's stories) and the Loader's and DSCLOG's, from a full code
  audit.
- **Docs:** the game's bugs, the manual's spells, the new items and weapon specialization moved out
  of FEATURES into pages of their own; ITEMS checked against the game's data; screenshots retaken.

**New**
- **Scar fights with a pair of obsidian cahulaks** in place of his obsidian long sword, in the arena and when breaking out with him (`worldgear`'s gift, object 87). The arena's
  people are made at its first visit, so a game already past the first bout keeps the old Scar
  (seen 2026-11-10: `pens-fire-count4`'s Scar still swung his long sword). He also wears a full leather suit with a helm (leggings and
  a helm added to his chest and arm armour: AC 3 with the Helms give AC 1 rule, 4 without, from 5), a
  step above Merzol (chest and arm) and below the champions after him; his henchmen, who wore
  nothing, get Merzol's leather chest and arm armour (AC 8, from 10), and each now swings a bone
  great axe (1d10, two-handed) in place of the mod's bone axe. (Scar's gear and the henchmen's
  armour seen in the game 2026-11-10, playtest/logs/2026-11-10-scar-bout-gear.md; the great axes
  not yet.) Their gladiator peers in
  Merzol's gang wear one brigandine arm piece and a shield.
- **New rule: held targets as in AD&D** (Options, Weapons and armour; on by default; `RULE_HELD`,
  the Loader's `held_hit`, DSCLOG's `RULE_HI_HELD` 8000h and HELD: `HELD_HIT` at 589E9h,
  `HELD_DAMAGE` at 58B0Dh): a blow on a Paralyzed or Out Cold creature hits automatically and does
  normal damage, as the 2nd edition PHB's Table 51 has it ("defender sleeping or held: automatic"),
  where the game rolls the d20 and doubles the damage. Both sides alike; AD&D's killing blow once
  no other fighting is going on is left out. The dice log:
  `    Paralyzed: hit automatically, for normal damage (AD&D's held target)` under the attack.
  With the rule off, the dice log now shows the game's own rule: the hit's line ends
  `x2 Paralyzed: a helpless target takes double` (the attack routine, 5883Ah, doubles the damage at
  58B0Dh when the target's effects have bit 34 or its creature +1Ch is 3; the save routine's same
  test, 79B0Ch, fails such a target with no roll), and a Poisoner's melee hit on a helpless target
  names its poison and puts the 10 down to it when it lands (`GameData.helpless`,
  `DiceLog._poison_taken`). DSCLOG writes the target's state into the ring entry as the dice are
  rolled (+188, `HELPLESS_OF`, which HELD's own test uses too; only in an attack roll's, a save's
  or an AC's entry), so a kill or a Hold ending before the line is written doesn't change it
  (`Entry.helpless`; an older helper's entries: the game's state). The panel's short levels take a
  hit line whose working opens with a bracket (a backstab's or this x2) as the attack's damage.
  How: [Held targets](obsidian-edition/DEVELOPMENT-RULES.md#held-targets). Seen in DOSBox
  (playtest/logs/2026-11-10-held-damage.md): with the rule, d20s of 8, 5 and 9 against "only a 20
  hits" all hit a held Templar for their damage; without it, the misses and the doubled backstab.
  `tests/test_held.py` runs both sites in Unicorn.
- **New rule: creature size as in AD&D** (Options, Weapons and armour; on by default; `RULE_SIZE`,
  DSCLOG's RULE_HI_SIZE and SIZE): a large target takes AD&D's large weapon dice by kind
  (`sizes.LARGE_DICE`, DSCLOG's `large_dice`, SIZE_DICE from CAH_SWING): a long sword 1d12, a short
  sword 1d8, a dagger and a club 1d3, a mace 1d6, a pick 1d4, a great axe 2d8, a polearm 2d6, a
  gythka 1d10 (the Dark Sun weapons guide's 2d4/1d10), a chatkcha 1d4+2 (AD&D's 1d6+2/1d4+2); the
  axe, quarterstaff and cahulaks as against a man-sized one; the Spiritual Hammer 1d4, Shillelagh
  1d6+1 against smaller ones (its 2D4 the large). FEATURES' table names the sources: the Player's
  Handbook (the pick as the horseman's pick), the *Complete Book of Dwarves* for the great axe (its
  two-handed battle axe, 1d10/2d8) and the Dark Sun weapons guide. Hold Person, Charm Person and
  Charm Person or Mammal (a person) are saved against at once by a large target (SIZE_SPARED from
  SAVE_SUM). Large is a half-giant, anyone Enlarged, or a creature large or bigger in sizes.py (the
  Loader's LARGE_BITS, in the tail, the header's +1842, written before the Loader's cosmetic steps
  so a failure in one can't leave it stale). An item box's damage line gives both
  (`1D8-1/1D12-1`; Shillelagh's `1D6+1/2D4`; DSCLOG's SIZE_PRE at 72A8Ah and SIZE_LINE at 72AA7h,
  round the game's damage line at 7286Fh); the inventory and View Character keep the game's lines.
  The dice log notes both ("1d12 for 1d8: a large target", "Guard is too big for Hold Person ->
  unaffected"). How: [Creature size](obsidian-edition/DEVELOPMENT-RULES.md#creature-size). Seen in
  DOSBox: playtest/logs/2026-11-10-creature-size.md.
- **Creature sizes** (`dsloader/sizes.py`, for rules to go by; the game keeps none): AD&D's T to G,
  people by race (half-giants L, halflings S, thri-kreen M, a guess at 7 feet), the rest by name from
  AD&D's and Dark Sun's monster books; judgement calls: the Drummer, the monster Slave, the Xorn,
  the Psurlon and the Psurlon Adept large, and the six of the great tusked figure (the game's race
  12, kind 31: the Magera, Blind One, Slave Leaders, Wagon Guard, Worker and the monster Guard; the
  human Guards stay man-sized); 25 the mod's guesses (UNSURE, marked "?").
- **The creatures' table** (obsidian-edition/CREATURES.md, made by `dsloader.doccreatures` from the
  game's data, tested against sizes.py): every creature the game defines (189, one a name and race,
  the default party left out), its figure as the game draws it standing (docs/creatures/, each its
  own picture; the fighting picture for the Bulette, the Fire Eel and the Silt Horror, which come up
  from the ground or the silt to fight: `doccreatures.BURROWERS`), its size, and whether the
  cahulaks can tangle it (`cahulaks.why_not`).
- **New rule: cahulaks as Dark Sun's rules have them** (Options, Weapons and armour; on by default;
  `RULE_CAHULAKS`, DSCLOG's RULE_HI_CAHULAKS and CAHULAKS): a head in each hand, the off head's one
  attack more a round under AD&D's two-weapon penalties whatever that rule (-2 the main head's
  swings, -4 the off head's, the round's last; DEX's reaction adjustment added, no better than 0);
  a hit that does damage tangles a man-sized or smaller target failing a save against
  petrification: it loses its next turn, as Whirlwind's sweep. Not tangled (CAH_HIT asks IS_LARGE,
  and the far block's bit for each combatant, the header's +1840, written before the Loader's
  cosmetic steps): half-giants, anyone Enlarged, whatever sizes.py makes large or bigger
  (`big_table`, by each creature's race and name), the bodiless (`cahulaks.SHAPELESS`: elementals,
  slimes, swarms, the Shadow and the greater shadows, the game's kind 13: the Shadow Guard, King,
  Prince and Worker, Cragg, Tanelyv, Tristram and Tynan), and, a judgement call, the spiders (Dark
  Spider, Spider Mage, the "-tunk!" princes), the Sand Howler, Screamer Beetle, Xorn, Strine,
  Daggoran, Magera and Alita (`cahulaks.UNTANGLED`). The cahulaks take both hands, a half-giant's too
  (DSCLOG's PROBE_TWO_HANDED, TH_CAHULAKS), so a Twin-blade or a Battle Dancer can't use them
  (KIT_FORBIDS, restrict.py). The figure holds a pair: a short haft and a hooked four-bladed head in
  each hand, both at the hips walking (spritegear's CAHULAKS shape). The dice log names each head's
  penalty and the tangle's save. How: [Cahulaks](obsidian-edition/DEVELOPMENT-RULES.md#cahulaks).
  Seen in DOSBox: playtest/logs/2026-11-09-cahulaks.md. Tests: `test_shadows_shapeless`,
  `test_shadow_kinds_in_data`.
- **More cahulaks in the world** (with the new magic weapons, `worldgear.cahulaks_chunks`):
  Legcrusher's two clubs a **Cahulaks +1** (a copy of the game's with its fire shimmer, its Cause
  Light Wounds taken off: a plain +1; `dataitems.with_items_removed`, new); the elven caravan's
  buried Cahulaks +1 made a **Cahulaks +2** (32,400), with an object and a picture of its own (object
  2672, picture 2673 and its item box copy: its blades in the water's blues); the arena's dead body
  by the stone arch plain bone cahulaks, in place of the game's plain gythka; and the champions' mul
  **metal cahulaks** for his two bone axes.
- **Metal and obsidian cahulaks:** two new item types, the game's Cahulaks in metal (146, DSCLOG's
  METAL_CAHULAKS; its icon 2670/2671 the bone one's heads in the metal polearm's colours) and in
  obsidian (147, OBSIDIAN_CAHULAKS), counted as cahulaks by every rule (the cahulaks' rule, the
  hands, the kits, restrict.py, the dice log, specialization, the figure). Earth clerics may use
  the metal ones, earth and fire clerics the obsidian ones; an earth or fire cleric-warrior who picks
  the cahulaks as its weapon spec starts with obsidian ones (`weaponchoice`).
- **Two magic cahulaks of the new materials**, each named and with its own glow, and a story Alagorn
  tells: **Emberlash**, obsidian cahulaks +1 (earth, fire and air clerics may wield it), carried by
  Uzoma, who leads the Drajian patrol west of the Hot Springs; **Ironwhirl**, metal cahulaks +2
  (earth and air clerics), on the Subterranean Temple's weapon rack. Their names take two more of
  DSCLOG's extra names (49 now). Plain obsidian cahulaks are sold by Jark (15), metal ones by the
  Weapon Merchant (200).
- **The Boots of Speed** (the DMG's), worn on the feet by anyone: in a fight the
  wearer's movement doubled and AC 2 better while it can move (not Stuck, Paralyzed or Slowed);
  nothing out of a fight. DSCLOG's type SPEED_BOOTS (the 31st extra type, the game's Boots'), name
  170h, BOOTS_MOVE (PROBE_MOVE) and BOOTS_AC (PROBE_AC); a red icon, and a glow on the figure.
  Dagger, chief of the White Sand Outlaws, wears them; Hototo, their other chief, carries the
  Gythka +3 (its 1000th-trip gift kept). Seen in DOSBox: movement 240 for 120, foes' shots at AC 0
  for her 2 (playtest/logs/2026-11-09-boots-of-speed.md).
- **The game's Polearm +1 in play:** the game defines it (object 1577, a stand-alone object in
  RGNFF.GFF) but no script creates or gives it and nothing holds one. Seref, the Draj agent at the
  Elven Caravan, where the cluebook puts it, carries it, with the new items on (`worldgear.MAGIC`):
  his object (203), which his encounter on the road copies too.
- **People the party fights who had nothing to fight with** (they struck with their fists), with
  the new mundane items on (`worldgear.fighters`): Seref's Drajian Guards (213) and the slave
  village's (195) the armed Drajian Guard's kit; the Lower Castle's unarmed Guard (281) the other
  Guards'; Arant's lazy guard (267) his guards'; the White Sand Outlaws (Slave Hunters 199 and 201,
  Hototo and Dagger, script 133: "swords readied") a bone long sword and leather, the chiefs leather
  arm armour too; the final battle's Psionicist (257) a stone dagger; the arena's Tohr-kreen (292),
  whose picture holds a gythka in every frame, a bone gythka. (Thri-kreen fight with their claws, as
  their pictures show; Jake and Mow are Dagolar's guises; Egrus is dead.)
- **Spells and psionics as the manual describes them** (a new rule change, on by default, from the
  next start: `spells_manual`, `gamepatch.SPELLS_MANUAL`; the spell records and DSCLOG sites; from
  reports/spells-against-the-manual.md, which now says what was done with each of its points). Tests:
  `test_manual_spells`. Seen in DOSBox: playtest/logs/2026-11-08-manual-spells.md,
  2026-11-08-hd-spells.md, 2026-11-09-group-3.md, 2026-11-09-group-4.md,
  2026-11-09-turn-undead-meteors.md.
  - *The records:* Bestow Curse and Blood Flow allow a save; a save negates Flaming Sphere; Solid
    Fog 1d3 rounds + 1 a level (was until removed); Minor Spell Turning 3 rounds a level (was one
    spell, never ending), turning every 1st- to 3rd-level spell for its whole time; Cause Fear 1d4
    rounds (was 1 a level); Quicksand no save; Turn Pebble to Boulder 3d6+8 (was 6d6); Ironskin a
    blow a caster level (was 1d6). Left as they were, after a DOSBox run: Magical Stone (the game
    already throws three stones of 1d4) and Quicksand's time (its Stuck is put on again while the
    quicksand's own 5d3 rounds last).
  - **Stinking Cloud** 1d4+1 rounds (was 1d6; DSCLOG's STINK_SITE adds the round); **Chaos** lets a
    creature of INT 21+ or 4 or less save as well as warriors (CHAOS_SITE, 79F80h); **Free Action**
    also frees the Stuck (Web, Solid Fog, Quicksand, Entangle, Grease): its handler, shared with
    Remove Paralysis and Protection from Paralysis, made a loop over the effects to remove (a
    Poisoned creature still stays Paralyzed, as the game has it). FEATURES lists what is left as it
    is and why (Protection from Normal Missiles, Deflection and Inertial Barrier: one effect;
    Confusion's and Chaos's one save; Mirror Image's images until struck).
  - **Hold Undead** holds only undead of the caster's level or lower (HOLD_HD_SITE, 7A345h);
    **Color Spray** gives no save to creatures of the caster's level or lower (SPRAY_SITE, 79F83h);
    for saving throws a monster with no class counts its hit dice as its level (HD_SAVE_SITE,
    79D8Ch: the game gave it 0, so a 14-HD Rampager was Scared like a 1st-level one, and Dismissal
    was easy on elementals and slaadi).
  - **Minute Meteors:** five globes of 1d4, each rolling to hit at +2 with spells that roll to hit
    (the record's repeat count 5; was one roll of 1d4 a caster level). **Flame Arrow:** a bolt for
    every 5 caster levels, 5d6 each (FLAME_SITE; was one sum of 5d6, 10d6 at 10th), no attack roll.
    Only the party's casts repeat: a monster's Magical Stone, Minute Meteors or Flame Arrow lands
    once.
  - **Turn Undead the AD&D way** (TURN_SITE, 7AE01h): AD&D 2e's turning table by the undead's hit
    dice and the priest's level, where the game's formula put 2- and 3-HD undead a row easier and
    5 HD a row harder; a turn makes the undead flee, Afraid for 3d4 rounds (the game had no fleeing:
    every success destroyed); D destroys, D* destroys and up to 2d4 more of its kind reached by the
    same turning; "---" no chance. A priest who fails against an undead can't try it again that
    fight. The dice log says which (`turned: flees 3d4 = 9 rounds`, `destroyed automatically (D*)`,
    `can't try again`). The record carries the priest's and the undead's creatures, so a turning out
    of a fight names them.
  - Fire Shield +2 on saves vs fire and cold; Blur +1 on saves; Chill Touch's Weakened lasts an hour
    (its record gave 0 rounds), and undead touched take no damage and flee 1d4 rounds; Cloudkill
    kills under 4 HD with no save and those of 4-5 HD that fail, 6+ HD take its damage; Feeblemind
    stops psionics and Heal cures it; Lower Resistance takes 30% + 1% a caster level off magic
    resistance (was halving it); Strength's die by class (warriors 1d8, priests, rogues and
    psionicists 1d6, wizards 1d4) and the mod's Cat's Grace's (rogues 1d8, wizards, warriors and
    psionicists 1d6, priests 1d4), the best die for a multiclass character, at most 24, neither
    stacking with Adrenalin Control; Rainbow Pattern a round a caster level, ended by damage on the
    creature it holds; Cell Adjustment heals 1d4; Biofeedback's -2 leaves a blow at least 1.
  - **Monsters as the manual describes them:** Shadows and Greater Shadows drain 1 STR a hit (no
    save, for 2d4 turns, stacking) in place of their cold damage and paralysis, and both are
    unaffected by cold; the Babau's and Blue Slaad's deadly poison (save or die) in place of the
    corroding touch and disease; the Tari a 3-HD bite of 1d3 with a 1-in-20 chance of disease; the
    Styr a 3d6 fire breath, +1 weapons to hurt it, HD 14 and THAC0 7; the Djinn turns invisible and
    makes mirror images at its first turn.
- **Spells roll to hit** (a new rule change, on by default, from the next start: `spell_to_hit`,
  `gamepatch.SPELL_TO_HIT`): the missile spells (Acid Arrow, Turn Pebble to Boulder, Magical Stone,
  Condense, each of Minute Meteors' globes at +2; the Strine's spines) roll a d20 against the
  target's AC with the caster's THAC0 (Acid Arrow a fighter's of the caster's level) and DEX, and the
  hostile touch spells (Chill Touch, Shocking Grasp, Vampiric Touch, Cause Light, Serious and
  Critical Wounds, Cause Disease, Poison) with STR, at a creature of another side; 20 always hits, 1
  always misses. A miss does nothing: "Miss" floats over the target and the dice log says
  `-> MISS: the spell does nothing, the 2 damage rolled lost`. Each of Magical Stone's three throws
  rolls on its own. Spells carried by a weapon's hit (spell arrows) don't roll again; Magic Missile
  and the areas are untouched. The panel at Short: `Cermak's Minute Meteors hits Kalzith for 2 (8 vs
  7+)` / `... misses Kalzith (4 vs 7+)`, in the hits' and misses' colours; in the readable layout an
  event row, as a weapon's attack is. DSCLOG's SPELL_HIT_SITE (7A15Ah, armed by CAST_SITE) and
  SPELL_STUB_SITE (78BA3h). Seen in DOSBox (playtest/logs/2026-11-08-spell-to-hit.md). Tests:
  `test_spell_to_hit`.
- **Resting heals by spells and natural healing** (a new rule change, `rest_heal`, on by default):
  before the rest each priest spends the slots left on Neutralize Poison for the Poisoned, Cure
  Blindness, Cure Disease (when no cleric or druid of 5th+ casts it free), and the Cure Wounds
  spells or Heal on the most wounded, and psionicists use Cell Adjustment, each through the game's
  own cast (`At rest: Cilla casts Cure Critical Wounds on Gerakis (5th-level slots: 8 left)`); then
  each heals 3 HP and CON's hit-point bonus (`Gerakis rests 8 hours: +3, +6 (CON 22) = +9`) instead
  of all of them, CON 20+ regeneration coming on top. The HP given back are in the damage colour on
  the panel and in the Loader's log.
- **Dual-classing as the manual has it** (a new rule change, `dual_class`, on by default): at 3rd
  level of the old class, and every prime requisite checked (the old class's at 15+, the new one's
  at 17+; the game checked one, WIS for rangers, druids and psionicists). Seen in DOSBox:
  playtest/logs/2026-11-09-group-4.md.
- **A fight's summary as it ends** (mock-up G's): `Fight over: 2 rounds, 1 kill; the party dealt 28
  damage and took 6`, then each member's attacks hit, damage dealt, kills and damage taken, written
  once the game's fight flag has been down 2 seconds (each arena wave gets its own). A kill goes to
  whoever hurt the creature last. A spell's damage counts for the party only when a saving throw
  against it or its attack roll names a party member as its caster. The readable layout shows it as
  the fight's close. (`fighttally.py`; tests: `test_fighttally`, `test_ledger`.)
- **The dice log window has a readable layout** (mock-up G of the combat log research, on by
  default, **Readable layout** to switch back; `dsloader/ledger.py`). Each event is a line with its
  outcome first (`● Seneca hits Arena Guard for 11 — backstab, Bone Hayneedle +1`), the HP it left
  and the roll in columns at the right, and the working under it, smaller and dim: the to-hit sum
  with the AC it would have hit, the damage dice, the save's line in full, each initiative score.
  Pips for whose line it is, a rule for each round, `▸` for each turn; the outcome coloured by the
  party's view of it (sky blue good, coral bad, dim for misses and monsters' saves, gold for kills;
  each at 4.5:1 or more on the log). A hit's damage and the HP left are filled into its line as
  their own lines arrive. The log's own lines are kept: Save..., the crash and freeze
  reports and the layout switched off use them. (Tests: `test_ledger`.)
- **Help in the Loader's window:** a **Help** button at the top opens the player's guide
  (`player-guide.html`, beside the Loader) in the browser (`viewer.open_guide`), and the status line
  names the guide's place whenever Help is clicked (an opener can report success and find no
  browser, as `gio` did). Tested in `test_viewer_options`.

**Changed**
- **Air clerics may use the cahulaks** with the class restrictions: Dark Sun's
  cahulaks can be thrown, as AD&D's daggers can, and the air sphere's weapons are missile and thrown
  ones and daggers (the game throws neither). The game's own class list already had the air
  cleric's bit; the restriction took it away. An air Seeker goes by its sphere too.
  (`restrict.AIR_KINDS`, DSCLOG's SPHERE_ALLOWS; `test_restrict`.)
- **A Brute may dual-class to air cleric** (was barred, with no two-handed melee weapon the class
  could use): the cahulaks are its two-handed weapon now. A Brute still can't dual to psionicist.
  (`kits.py`.)
- **Every thri-kreen throws a chatkcha twice a round** (AD&D's 2/1): DSCLOG's
  OWN_THROWS and PROBE_MISSILE_LINE go by the sheet's race (8), foes too, whatever the rules
  (`GameData.weapon_hits` the same); was K'ratchek's alone, her own feature with the kits on. Her
  Effects line `CHATKCHA 2/ROUND` and the Characters tab's "One more chatkcha throw" are gone; the
  Attacks line shows the rate for any thri-kreen.
- **The metal pick's and Deepbiter's icons** are drawn from the Hot Springs' stone pick (object
  1381: a whole head, slate grey, gold fittings), not the pick's own object (1210), whose near-black
  head is in two pieces: the metal one in the metal long sword's greys, Deepbiter's head in the
  game's fire (`icons.PICK_PICTURE_FROM`); both in the item box's list of tall pictures (the Loader's
  and the helper's). The item pictures in `docs/items` drawn again.
- **Spell descriptions that said something else:** with the manual's spells, Strength, Ironskin,
  Free Action, Solid Fog, Minor Spell Turning, Bestow Curse, Blood Flow, Chaos, Flame Arrow and Cell
  Adjustment describe what they now do (`spelltexts.MANUAL_TEXTS`); with Creature size, Hold Person
  (both), Charm Person and Charm Person or Mammal say they don't take on a large target
  (`SIZE_TEXTS`). Each fits the game's box (a seven-line box of 128 pixels), and the four spell
  arrows' texts end "casts it on a hit" (Vampiric Arrows' had run past the edge):
  `test_spelltexts_fit` wraps every text the Loader writes in the game's font.
- **The Options tab's texts:** each switch named as FEATURES.md names it, in FEATURES' order within
  each group; the manual's spells' text 1,267 characters to 349. The Graphics and Controls boxes
  open with their FEATURES names too (See-through figures, Choosing an enemy, Scrolling the map,
  The view in fights, The pointer in scenes, Where the pointer starts, Spells on the Effects
  screen).
- **The mod's magic gear with no plus or power glows on the figures:** the Cloak and Boots of
  Elvenkind, the Girdles of Back Defense and of Urnst (and the Amulet of Magic Resistance, should a
  figure ever show the neck), by type (`sprites.MAGIC_TYPES`): the glow had gone by a plus or a
  power only.
- **The move-silently labels say "Silent"**: the inventory screen's thief row reads `SLNT` (it read
  `MOVE`, beside View Character's MOVE, the character's movement), and the item boxes' stealth lines
  `Silent +10` (boots) and `Silent 95%` (the Boots of Elvenkind) for `Move +10` and `Move 95%`. DSCLOG's L_MOVE, IB_QUIET and IB_ELF_QUIET. Seen in DOSBox:
  playtest/logs/2026-11-09-silent-labels.md.
- **Item boxes show a weaker material's to-hit** under a plain weapon's damage: `Hit -3` wood,
  `Hit -1` bone, `Hit -2` stone and obsidian, as the game's attack takes it. Not with a plus, nor
  for the game's exempt weapons (clubs, staves, the chatkcha: type +08h 80h), nor metal (DSCLOG's
  IB_MATERIAL, always on). And the box alone draws a weapon picture taller than 16 pixels (the
  polearms', staves', gythkas', a stone pick's, the cahulaks', the striker's, up to 36) as a copy 16
  high, so the last row no longer sits at the box's edge (`icons.BOX_TALL`, `BOX_SMALL`; DSCLOG's
  BOX_PICS, always on); the inventory and the ground keep the game's own picture (the Polearm's too,
  which the Loader had drawn 22 everywhere). Seen in DOSBox: playtest/logs/2026-11-09-hit-line.md.
- **Turn Undead in the dice log:** `Seneca turns Guard: d20 = 11, needs 7+ (priest level 3 vs 2 HD)
  -> destroyed` / `-> not turned`, and `Zombie is destroyed by Turn Undead` in place of its HP line;
  the floating name over the cleric says "Turn Undead" (was "special attack 190"); the panel colours
  a turning as a hit or a miss. The game's own Turn Undead (spell 190, no slot) tries each undead in
  its area with a d20 against 10 + 3 x (its row - the level's), and a success destroys it, with no
  limit of uses (HOW-THE-GAME-WORKS's new Turn Undead section; playtest/logs/2026-11-08-turn-undead.md).
- **The combat log panel's lines are in a smaller font,** 7 pixels a line where the game's is 9: 8
  lines docked (was 6), 14 expanded (was 11). The glyphs are the X11 misc-fixed 4x6 font's (public
  domain) with the game's drop shadow (`smallfont.py`); the header, buttons and filters keep the
  game's font. `docs/combat-log.png`, `combat-log-expanded.png` and `combat-log-live.gif` retaken.
- **The panel's Short level reads as the readable layout does:** what happened first, the roll in
  brackets after it, the damage on the attack's line (`Seneca hits Slig for 11 (15 vs 4+, backstab)`,
  `Guard misses Lex (6 vs 13+)`, `Slig fails vs Fireball (11 vs 16+)`, `Rampager fails to resist
  Fireball (MR 25%: 28)`, `Cilla hides in shadows: seen (85 vs 25 or less)`); was `Rampager attacks
  Defiler: 20 vs 16+ HIT, 4 damage (2d6)`. (`combatlog.shorten`, `Log.at`.)
- **Steady pace keeps the game's real schedule,** and the choppy walking is gone. The game moves
  everything on the map a step at each tick of its clock (96 a second: DS:1F7Eh), so a tick that
  passes while a picture is drawn is a step lost. Steady pace assumed 70 pictures a second, while
  the map draws only when something moved (about 17), so it left most of them out: 6 shown a second
  at 20,000 cycles. Now it counts the steps lost against an allowance of 1.5 ticks a picture, about
  what the unmodded game's own pictures lose, and leaves a picture out only while more are lost.
  (DSCLOG's STEADY PACE; tests: `SteadyPaceTests`. `playtest/framerate.py` reports the steps run and
  lost and the walking speed.)
- **The helper draws shadows, dust and see-through figures for less.** Shadows are worked out only
  for figures whose shadow can reach the part of the view being drawn; the shadow cache remembers
  each figure's slot; spans and see-through pixels are looked up with XLAT; the lean comes from a
  table; the dust's thickness table is built once; the combat log panel is put back only when the
  redrawn rectangle overlaps it; dust settling after a walk redraws only its rectangle; the floating
  names' timer code returns at once with none shown. A floor pass takes 32% fewer instructions with
  everything on, see-through figures 12% fewer, every screen byte-identical
  (`tests/test_dsclog_drawing.py`). In DOSBox, the whole party walking in the slave pens, everything
  on: 20,000 cycles with steady pace, 15.5 pictures a second and 112 map units a second (was 10.2);
  35,000 cycles, 18.9 pictures and 141 (was 16.0 and 113)
  (playtest/logs/2026-11-08-drawing-savings.md).
- **Fastest (35,000 cycles) is the default game speed** (was Faster, 20,000). With the cheaper
  drawing it shows about all the pictures the game draws while the whole party walks and walks
  fastest, for about 30% of a core in DOSBox. A speed already chosen is kept; Faster stays for older
  computers.

**Changed: DSCLOG's room**
- **The helper's room** ([DEVELOPMENT.md's limits](obsidian-edition/DEVELOPMENT-INTERNALS.md#the-limits)): the
  cheaper drawing made the helper 944 bytes bigger and its far block 2 KB, and the new rules and
  items took more. Three memory passes made room:
  - The first freed 3,136 bytes of the segment and 190 paragraphs of upper memory: the colour, ring
    and dust-walked tables moved to the far block (FAR_DAC, FAR_RING_TAB, FAR_RED, FAR_WALKED: the
    header fields now offsets there, the Loader reading them at far_seg); the AD&D XP table stored in
    fiftieths; the 134 vector installs a table and a loop; the extra names packed
    (playtest/logs/2026-11-08-memory-pass.md).
  - The second freed 4,000: the sites' dispatch a jump table (688 bytes); the rings' outlines kept as
    one quarter and mirrored (336); a new tail section after the image, kept with the helper and
    found through header +1834 (`tail_seg`), holding the floating names' slots, the extra item names
    and types and the timer notes (the Loader's labels.py and freeze.py read them there); the dust's
    LIGHT, puffs and DARK in the far block; the crash report writing the stack straight from SS
    (playtest/logs/2026-11-09-memory-pass-2.md).
  - The third freed about 2,400 more: the AD&D XP, slot, thief and DEX tables and the kits' names
    moved to the tail; SEG_MOVE's two game tables moved to the tail; the helper's zero buffers laid
    over the install code.
  - Each pass checked in DOSBox (shadows, dust, see-through, the ring, the panel's colours, labels,
    to-hit, Turn Undead, item names and types, next-level XP, the Effects screen, Look, creation, a
    shop). Now: `kept_end` 62,480, 3,056 of the segment spare; `UMB_KEPT` 7,968 paragraphs, 214
    spare.
- The helper counts the game's page flips (`flip_count`, header +1832), for a frame rate:
  `playtest/framerate.py` reads it beside steady pace's frames left undrawn.

**Fixed: the game**
- **Graphics disappeared in a busy area** (SSI's technical note 2712 for Wake of the Ravager, the
  same engine): the game's picture cache (DSUN.EXE 25FA6h) has 300 slots for every wall, door,
  figure and item picture drawn and gives none back until an area loads, so past 300 a new picture
  had no slot and wasn't drawn. DSCLOG's PIC_REUSE (sites 26009h, 260CCh, 2612Bh; always on): with
  all taken, a slot out of memory that no wall (DS:574Eh) and no map thing (+0Fh) names is reused,
  the Loader's STALE ones first, searching round from after the last reused; its picture goes in the
  first gap of the store it fits, else past the furthest end. A slot reused for a picture whose read
  then fails is let go again (PIC_FAIL, at the loader's way out, 25FD0h; `gamepatch`'s `pic_fail`),
  not left with the new number and the old place. Seen in DOSBox: 145 items of different kinds
  dropped in the pens, 300 slots at the 9th dozen, then 18 reused, every thing with its own picture
  (playtest/logs/2026-11-09-picture-slot-reuse.md). Test:
  `test_failed_read_lets_the_reused_slot_go`. Dark Sun Recompiled needs `tools/build_mod.sh` again
  for the new sites.
- **Alagorn told two items wrong** (script 212 and the Loader's copies of it): the Quicksilver Glove
  as "Quicksilver Gauntlets" that graft a weapon to the hand (it casts Detonate on every hit), the
  Helm of Contemplation as a shield against psionic attacks (it is Gaze Reflection). His menus name
  the glove as the game does, and the two stories say what they do (`alagorn.retold`, always).
- **The Quicksilver Glove fought as a wooden weapon** (-3 to hit, -2 damage): its type has no
  material (40h, a ring's), and the game's to-hit and damage (DSUN.EXE 5EB49h, 5EBC1h) read only the
  low nibble, 0, wood. Its type made leather, as the Chameleon Gloves' (DSCLOG's
  PROBE_TYPES_FILL): "Leather Quicksilver Glove", 1D6+2.
- **Scare allowed no saving throw at all,** so the 2.14.0 fix (`scare_elves`: an elf or half-elf
  priest's save) never ran, nor the game's own rule that 6th level and up always save: its record's
  save byte (+1Fh) had "a save allowed" clear. The bit set (`scare_save`, 4222Fh A0h -> A1h): 6th
  level and up save, below 6th no one can, but an elf or half-elf priest
  (playtest/logs/2026-11-08-scare-no-save.md).
- **"Can't save" saved:** the game compared a save's total with the number needed unsigned, so
  every -100 (Chaos, Cloudkill, Scare under 6th level, Color Spray with the manual's spells) wrapped
  round and the creature saved (seen in DOSBox: Arena Guards "unable to save" took half Cloudkill's
  damage). The compare made signed (`save_signed`, 79BBDh `jae` -> `jge`), always on: -100 fails,
  even on a natural 20 (`save_natural`; DSCLOG's SAVE_SUM makes a natural 20 a save unless the total
  is the -100's, and keeps the sum in its byte, so a doubled 19 or 20 with Scare's +100 no longer
  wraps round to a failure). The dice log's line for it is `none allowed (cannot save) -> failed`.
- **Resting while poisoned killed a member just cured:** the rest read each member's effects
  before casting its free cures and never again, so a 7th-level druid's Neutralize Poison was cast
  and the member died of the poison anyway (playtest/logs/2026-11-09-rest-poison.md). The cures now
  come before the read (`rest_cures_first`, `rest_cures_loop`: the game's own bytes reordered;
  always on).
- **Pehtucl's ambush brought every guard in the pens:** his script (GPL 145) made its five guards
  at the fountain, then sent the whole kind hunting: up to ten more Arena Guards and Guards from
  across the map (a player's save). Now each of the five is made alone and given the hunt, the
  no-orders handler and the sight trigger itself, Pehtucl his by kind. And the fountain's
  yell-masking zone (GPL 137 at FB5h) takes in the passage before it, where the party stands as he
  turns: a fight there set off the alarm. (`scriptfixes.py`; `test_scriptfixes`; seen in DOSBox with
  the player's save: playtest/logs/2026-11-08-fountain-needle.md.)
- **An arrow or sling stone was from behind by the target's facing, at any distance** (+2, the
  target's DEX and shield lost: a ranger's three arrows from across a room, a player's log), melee's
  rule. A missile is now from behind only as a hidden archer's shot (the stealth rule), and the dice
  log says "unseen" for it. (DSCLOG's `MISSILE_REAR`, first in `PROBE_STEALTH`. Tests:
  `test_missile_from_behind_only_unseen`, `test_unseen_shot`.)

**Fixed: the Loader and DSCLOG** (most found by the code audit, 2026-11-10, each with a test that
failed before)
- **Alagorn told of none of the 14 new weapons:** with every switch on, his weapons copy (222) was
  12,405 bytes, past the scripts' buffer (11,376), and was quietly left out. Their stories are now a
  script of their own (224, 4,047 bytes) the copy calls; 222 is 8,444. A menu left out for length is
  reported (`alagorn.LEFT_OUT`, cleared at each start so an earlier start's lines don't linger).
- **DSCLOG's KEEP never shrank its block** (the resize read the PSP after zeroing it): a
  16-paragraph hole in upper memory; now ES from SS. **PROBE_SCROLL ran each map pass with
  interrupts off** (redraws, the panel, the retrace wait): on when the caller had them on, off only
  round the pointer's read and TARGET_CLICK's calls.
- **A Spellarcher's spell arrows could be swapped out of the quiver:** QUIVER_KEPT (PROBE_CAN_USE)
  read the character's segment 2 bytes off (`CU_MEMBER_SEG` counted from 6EF38h; the INT's way back
  is 6EF36h), so putting other arrows in the quiver wasn't refused (`QuiverTests.test_quiver_kept`).
- **A thief's later attacks in a round could still backstab:** with **A backstab multiplies the
  weapon's dice only**, only the round's first attack is meant to be a backstab, but the count it
  read (`[BP-14h]`) leaves the off-hand swing out, so a thief with two weapons and a weapon spec's
  extra attack whose first swing missed had the off-hand one multiplied, and every swing after the
  first had the backstab's +2 to hit. A later attack in the same round is no backstab now, its +2
  taken back. (DSCLOG's `STAB_FIRST`, in `PROBE_STEALTH`; `test_backstab_first_attack_only`.)
- **VIEW CHARACTER showed a new character's gear from before the Loader's** (a Poisoner's bone long
  sword where it had a bow and daggers) until another member was chosen and this one again. At DONE
  the helper raises `gear_due`; the Loader's next pass (tens of milliseconds) gives the gear and says
  whose items it changed (`gear_given`); VIEW CHARACTER's probe waits for it (at most a second, and
  only with the Loader there) and has the game's own routine draw the screen again. (`GEAR_WAIT` in
  `PROBE_VIEW`; header +1830, +1831; `test_gear_due`. Seen in DOSBox.)
- **In the helper's drawing:** a walker raised a dust puff on nearly every pass, not one per 6
  pixels walked (AX overwritten before the add), so there is less dust now, as designed; walkers off
  the view raised dust and widened the redrawn area; the whole view could be drawn twice in one pass;
  a dark area retried its shadow tables on every pass (now every 9 BIOS ticks); rings alone widened
  the redrawn rectangles by the shadows' 72/44 (now 16/8).
- **Whirlwind's lost turn worked only for the first 64 creatures on the map:** its per-fight table
  had a bit for each of 64 combatants. It and the new ones (Turn Undead's once a creature, the
  Djinn's first-turn tricks) cover every one up to MAP_COUNT (520), in the far block (FAR_SWEPT,
  FAR_TU, FAR_DJ). (Tests at combatants 64, 300, 519 and 520;
  playtest/logs/2026-11-09-audit-fixes.md.)
- **The mod's two sounds were hard to hear** (hiding in a fight, a picked pocket): saved at 55% and
  70% of full scale, and at the lowest priority, so a hide during a fight sound was skipped. Now as
  loud as the game's typical clip (`sound-data/make.py`) and at priority 10, the game's fight
  sounds' highest (DSCLOG's `mod_desc`) (playtest/logs/2026-11-09-sounds-louder.md).
- **Figures vanished from the map after many gear changes in one area:** each new outfit took a new
  slot at the end of the game's picture store (a fixed 741,376 bytes), which the game gives back only
  when an area loads; after some 30 to 60 changes a picture went past the store's end and the party's
  and the monsters' figures weren't drawn. Now a figure dressed anew takes no new slot: the Loader
  puts its pictures into cells the store already has (one holding the very picture; the figure's
  own, out of memory; else the smallest unused cell with room), writing the store (the game's XMS
  block) while DOSBox is paused. A picture with no cell takes a new slot only while the store and the
  table keep room for it and for the game's own pictures (64 KB and 24 slots, measured from the
  slot furthest in the store); else the figure stays as it was until the next area. In DOSBox about
  290 outfit changes took 9 new slots (was one each), every figure drawn. (`sprites.Store`,
  `Dresser._in_store`, `sprites._room_for`; tests: `test_no_room_in_the_games_store` and 6 more;
  playtest/logs/2026-11-09-missing-figures.md, 2026-11-09-picture-store-fix.md.)
- **Reconnecting filled the picture store:** the first dressing after the Loader connected again
  reloaded up to 8 pictures into new slots with no room check. Now a copy that already holds the
  dressed pictures is left as it is, and a first dressing asks for room as any other change does
  (`Dresser._same_in_copy`).
- **settings.json:** read strictly where losing it matters (when the Loader attaches, and the
  pickpocket history before a pick is saved): a file held for a moment by another program is waited
  for, never taken for the defaults, so the pockets tried and the rule switches can't be lost; a
  temporary file of its own per write; a file that can't be read is never saved over with the
  defaults (`SettingsUnreadable`; the Options tab saves only what changed); values of the wrong type
  are dropped as read.
- **Two Loaders on one game:** `game.lock` (an OS lock, by pid where none can be had) is taken by
  `launch`, the window and `dicelog`; a second refuses, naming who has the game. The lock follows the
  game: while a game a Loader started still runs, even with that Loader's window closed, no Loader
  starts it again from that folder and rebuilds the files under it (`running_game`;
  `test_gamelock`).
- **A copy that couldn't be made was silent:** the game then ran on its own objects, scripts or
  texts, which a save made with the mod's may not load. `prepare_patched_game` keeps what it left
  out (`LEFT_OUT`, `left_out_line`), and the window (a warning and a log line), `play` and `launch`
  say it; an objects copy that can't hold Kalzith is kept, and Kalzith reported left out. The copies
  are written whole or not at all, with no stray `.tmp` (`gff.write_atomic`).
- **A `dsun.exe` beside the mod was run in place of DOSBox:** Dark Sun Recompiled is found only in
  the mod's folder or its own, or by `--recompiled`.
- **The window attached by process name:** now the DOSBox it started (its pid) first.
- **The dice log stopped for good on a bad ring read:** reported once, attached again if it lasts.
  An entry being written (seq FFFFh) or read while DOSBox wrote over it (a torn entry) is skipped
  and counted as missed, never taken for a real one.
- **A hit landing mid-pass was later called "takes none of the damage":** the HP were read after
  the ring, so a fall could be seen before its roll; each pass now reads the records first
  (`_records_now`).
- **Pehtucl's chest could be shut for good:** `pehtuclchest.watch` made it the shut type whenever
  the party was in the pens, though only the mod's script ever opens it. Now it is shut only while
  the game's scripts have its USE command (`has_use`); without it, it is the game's plain chest.
- **Pehtucl's chest opened anyway in a game from before 2.14.0** ("You must be next to the chest
  ...", then its window): such a game's plain chest gets the USE command all the same, and the game
  opens a plain chest as a USE script ends. The Loader now shuts a chest that isn't unlocked: locked
  and trapped as in a new game (`test_an_older_games_chest_shut`; seen in DOSBox with a player's
  save).
- **A needle avoided said nothing:** with Pehtucl's chest's needle sprung and the party's best at
  traps rolling clear of it, the game showed nothing, and it read as no trap. The Loader sees that
  roll and sets the needle's flag (DISARMED); the script then says "The needle is seen in time, and
  it hurts no one." (`DiceLog._needle_check`; `test_needle_avoided`; seen in DOSBox.)
- **Put a save in a slot replaced the slot's save with no copy kept:** the save it replaces is now
  kept as `Replaced - Page P slot NN - NAME.SAV` in Named saves (which sync never removes), and the
  slot is written through a temporary file.
- **An item report said a new character's bone long sword "vanished"** when the Loader had made it
  the bow its weapon spec asks for, in the same record. An item made into another where it was is no
  loss (`itemwatch.changed_in_place`; `test_changed_in_place`).
- **A Poisoner's poison was put down to another spell** ("Merzol takes 10 from Shocking Grasp"): the
  list of recent damage rolls kept an earlier fight's. A new fight forgets them, and a poison's
  fixed damage (10 or 30) is its own when its save is the latest (`DiceLog._damage_source`;
  `test_poison_damage_named`).
- The dice log's notes called the "special effect: d10" roll a thri-kreen's bite: it is the
  disease roll, the game's Blue Slaad's (with the manual's monsters, the Tari's, 1 in 20); a
  thri-kreen's bite from 5th level paralyses with no d10.
- **A game or mod folder whose path has letters outside Windows' code page** gave DOSBox a broken
  configuration; the Loader now stops at start-up with a clear message saying what to move
  (`launch.conf_encoding`; README's troubleshooting).
- A game restarted in the same DOSBox gets fresh dressing and its own item gate; a creature
  destroyed outright whose fall wasn't seen is forgotten (no later "destroyed by Turn Undead"). The
  girdles, the amulet and the Boots of Speed take their header numbers from the game's Belt,
  Necklace and Boots (`BASE_TYPES`). The .bat files work from a network share (`pushd`); the layout
  is saved whole; the GFF reader refuses impossible run counts. The window's dialogs open over it
  (parented to it). The freeze report's dump of the helper's header runs to +373 (UMB_NEED; was to
  +361) (`freeze.HEADER_BYTES`). Writing the picture store no longer pauses DOSBox a second time
  while it is already paused.

**Docs**
- **Rules the game got wrong counted as fixes:** twenty-one PATCH-NOTES bullets move from `[Changed]`
  to `[Fixed]` (saves against spells, the doubled d20, the manual's spells, psionics and monsters,
  spells rolling to hit, Enlarge, rangers' casting level, preservers' INT, dual-classing, class
  restrictions, multiclass hit points, the class tables, CON 20 and up, two weapons, warriors' attacks,
  held targets, acid, thief skills and backstabs, the air cleric's daggers, Turn Undead): each a rule
  the game gets wrong against its manual, itself or the Player's Handbook. The mod's own choices
  (helms' AC, resting, the level cap, hit dice, creation scores, half-giants, creature size,
  cahulaks, ages, the bone scale set) stay changes. GAME-BUGS gets a table of them (the game's rule,
  the rulebook's, the switch) and two original-game bugs it lacked (Alagorn's clothes when none are
  carried; the Effects screen's "(15 CHARGES)" on an item's power); FEATURES' Rule changes says
  most are bugs, and Enlarge quotes the Player's Handbook (p. 173).
- **FEATURES.md split:** the game's bugs fixed are a page of their own, `GAME-BUGS.md`, grouped by
  kind (spells and psionics, fights, characters and items, screens and memory, people and quests),
  each topic in tables by kind of bug; the detail of the manual's spells (each spell, AD&D's turning
  table, the monsters, the known differences) is in HOW-THE-GAME-WORKS beside the game's own spells
  and Turn Undead; the new items' prices, the Warden's Plate, bracers of defense, robes, icons and
  names, Alagorn's stories and Pehtucl's chest are in ITEMS.md; weapon specialization is in KITS.md,
  now "Kits and weapon specs" (the attacks a round, the sixteen weapon specs, choosing at creation,
  the starting weapons, a level gained). FEATURES keeps each switch's summary and a link where each
  block was; every link follows, and `test_doclinks` checks the new pages' "How it works" links too.
- **ITEMS.md checked against the game's data** (every item record, item type, region placement and
  script that hands an item out, with the cluebook): the Helm of Contemplation's power is Gaze
  Reflection, and the Quicksilver Glove's Detonate; where the Draketooth, the Belt of Might and the
  Orb of Knowledge lie, the Mace +2, the Bow +2, the Serpent Boots and El's Drinker; the Sling +2's
  chest that isn't; Dag's Dagger's "extra damage" that isn't; the Terror Blade's acid chance; 15
  kinds of magic fruit and 19 spell scrolls; Grey's Scale's arm and leg icons swapped back; the
  Wand of Metal Detection, the plain stone pick, the gloves against acid and the missing finds
  added. Where each script-given item comes from (Dragonsbane, the Teaquetzl rewards, the warrens'
  sewer holes, the Terror Blade, Notaku's payments, Tanelyv's gifts, Laussa's ring and others);
  "—" now only where nothing gives the item (the Golden Torque). The champions' gear in the mundane
  tables; the polearms' doc icons at the game's own 36 pixels. The acid and corroding touch take
  only a held weapon of reach 1 (DSUN.EXE 5900Ah), so chatkchas, slings and bows are out of the acid
  table.
- **The player guide's XP left over at the top:** each class's highest level under the 749,999 cap
  and the XP left over, and for dual-classing humans the room a new class has by the level the old
  class changed at (DSUN.EXE 86D38h); FEATURES links to it.
- **The review's fixes across the pages:** the player's pages, the reference pages and the
  development notes put right where they had fallen behind (air clerics' and air Seekers' cahulaks,
  every thri-kreen's chatkcha, what can't be tangled, the gythka's large die, the Polearm +1 and the
  armed foes in PATCH-NOTES, and more). FEATURES' "Helms" is "Helms give AC 1", the switch's name;
  DEVELOPMENT-SCREENS gives M, U and I, the whole party in view and the view in fights headings of
  their own; DICE-LOG has a row for Spook's save part; PATCH-NOTES' Bug Fixes link GAME-BUGS.md.
- **Screenshots retaken:** `options.png`, `dicelog.png` and the load window (plain save names);
  `inventory.png` and `inventory-ranger.png` (SLNT), `hit-line-box.png` and `shadowseeker-box.png`
  (the large dice), `new-spells.png` (Cat's Grace's by-class text), `tome.png` (the box alone),
  `gear-boxes.png` and `elvenkind.png` (Silent); the small shots at 2x; the GIFs trimmed. `gear.png` is a picture of Gerakis in his gear (it
  was a before-and-after at an uneven 2.5x); `shadows.png` keeps the shadows.
- **PLAYTESTING.md reorganised**, with what each play taught (the item type record's fields, a
  person's new gear reaching only creatures made after it, picture slots while exploring, the
  walkthrough and `setup_guide.sh`, the outstanding checks).
- **CI and tests:** nasm installed on Windows, so DSCLOG.EXE, GAMEEND.COM, UMBPLUS.COM and the
  least_scores patch are checked against their source (failing, not skipping, without nasm); the
  Release workflow's manual run limited to main. New tests: DSCLOG's tables against the Loader's,
  every module's game flags (none shared), every module's objects and pictures (made once each),
  and `prepare_patched_game`'s copies. Two tests that polled against real time (the stats thread's
  and the see-through tables') join the worker thread now (`ghost.Ghosts` keeps it).

## Pull request #88 ([merged 2026-11-08](https://github.com/daaki85/darksun-obsidian-edition/pull/88))

*A note on the DSCLOG sizes in #83 to #88:* up to #84 the figure called its "image" may be the
file's, DSCLOG.EXE (#83's 63,680 and #84's 64,320 are the files' sizes; the image is the file less
its 32-byte header), and the spare room beside it, up to #85, is counted from that figure. #85
names the file's size as such; from #86 on, both are given. The "image" in
[DEVELOPMENT-INTERNALS](obsidian-edition/DEVELOPMENT-INTERNALS.md#room-and-memory) is the file
less its header: from the tail (2026-11-09, after #88) that is DSCLOG's 64 KB segment's part
(`image_len`) and the tail together, and the spare room is the segment's.

Obsidian Edition 2.14.1 ([release notes](release-notes/v2.14.1.md)).

DSCLOG.EXE 63,824 bytes (image 63,792), 1,744 of its segment spare.

**Fixed: the Loader's window**
- **The new spells' switch said "New wizard spells"** and then listed the ten 6th-level priest spells
  it also covers. It is "New spells" now, with the six wizard spells and the priest spells named
  apart; FEATURES and the player guide call it that. (`viewer.py`; the setting is still
  `new_spells`.)

**Fixed: the Loader**
- **A bow the Loader gave couldn't shoot** until it was taken off and put on again: a new character's
  whose weapon spec is the bow (whatever its class), a Myrmidon's second spec's, fuller starting
  gear's for a Battle Dancer or Spellarcher, and any Spellarcher's once it made spell arrows in an
  empty quiver. Each gives the bow to the held list and its arrows to the worn one, as the
  inventory screen keeps them (since #85, 2.13.4), and then `bow_ahead`, which put a bow ahead of
  its arrows when both were in one list, swapped the two records across the lists: the bow in the
  worn list, where the game doesn't look for a missile weapon. It swaps only within one list now,
  and a weapon found in any party member's worn list (or arrows in the held one) is moved back as
  the dice log runs, out of a fight: "Yilballa's Bow is now held, ready to use (it had been counted
  as worn)". (`weaponchoice.bow_ahead`, `pickpocket.mend_lists`. Tests: `test_lists_apart`,
  `test_mend_bow_and_arrows`, both failing on the code before the fix.)
- **Changing the leader just after a fight rolled a thief's hiding:** the dice log took a change
  of whose turn within a minute of game time of the last round for a turn of the same fight, and
  game time barely moves out of fights, so the new leader's "turn" printed ("Alura's turn") and,
  with the stealth rule, rolled hide in shadows and move silently. A turn now also needs the
  game's own test that a fight is on (`game.fight_on`, as its rest and USE screen read it).
  (`DiceLog.turn_lines`. Test: `test_no_turn_out_of_a_fight`, which the code before the fix fails.)

**Fixed: DSCLOG**
- **A melee weapon's item box read "0.5x1D8-1",** whoever held it. With no creature the game's damage
  line takes the rate from the item type's +0Bh, a missile weapon's, which a melee weapon's type has
  at 1 (half an attack); the game hid any rate of one attack or less, until #76's `dam_half` let
  "0.5x" through for Slow. With no creature the rate is now at least one a round, so the box shows
  none, as before #76; the inventory's and View Character's lines are as they were. (`PROBE_MISSILE_LINE`.
  Seen in DOSBox: Gerakis's Bone Long Sword's box "1D8-1", his sling's "1D4". Test:
  `test_item_box_rate`, which the helper before the fix fails.)

**Changed: DSCLOG's room**
- **1.7 KB of the helper's 64 KB segment freed** (96 bytes were left): three buffers that start as
  zeros, the new spells' room (`seg_space`, 512 bytes), their areas' pictures' table (`area_space`,
  896) and the shadows' colours (`dark`, 256), no longer take bytes in the image: they lie over the
  install code, which is done with by the time they're used, and `KEEP` zeroes them before its first
  DOS call. DSCLOG.EXE 63,824 bytes (was 65,472), 1,744 of the segment spare; what stays resident
  one paragraph more (`KEEP`'s zeroing), upper memory 7.5 KB spare. (`AFTER_INSTALL`. Test:
  `KeepTests`, `keep` run with the install code's bytes where the buffers go. Seen in DOSBox: the
  helper in upper memory at C90Ah, 63,952 bytes, the game 97 KB free with the map open, as before;
  the three buffers filled in play, the new spells' room made, and the party's shadows drawn.)

**Fixed: the game**
- **The game's Great Axe +3 had no material:** its type (2) carried the 40h of things with none,
  a ring's, so its name showed none, and under the class restrictions no sphere's cleric could
  wield it. DSCLOG makes it metal as the game loads its types, as its icon (the game's metal axe's
  grey and teal head) and its weight (70, the metal great axe's) have it. (`PROBE_TYPES_FILL`:
  5 bytes, which fit the image's last paragraph's padding. Seen in
  DOSBox: type 2's +8 read 04h, and the game's inventory named it "METAL GREAT AXE".)
- **The creation screen's least scores weren't the manual's:** the die raised the class's prime
  requisite to 17 and every other score to the class's one least (9 to 14), so a fighter's STR was
  never below 17 and a thief's CHA never below 9, while a druid's CHA 15, a ranger's STR 13 and
  DEX 13 and a psionicist's CON 11 went unasked. The least for each score is now the manual's (cleric
  WIS 9; druid WIS 12, CHA 15; fighter STR 9; gladiator STR 13, DEX 12, CON 15; preserver INT 9;
  psionicist CON 11, INT 12, WIS 15; ranger STR 13, DEX 13, CON 14, WIS 14; thief DEX 9), the
  highest of a multiclass character's classes, and the dice log says "raised to 9 (the Thief's
  minimum)". (`gamepatch` `least_scores`: 67399h's 104 bytes replaced by `dos/least_scores.asm`,
  the overlay manager's two segment fixups kept in place; `game.CREATION_MINIMUMS`. Tests:
  `test_least_scores`, run in the emulator. Seen in DOSBox: each class's least for each score,
  read after a lowering click, the manual's, and three multiclass sets the highest of theirs; a
  fighter's STR clicked down 17 to 9.)
- **No XP bonus for high prime requisites:** the manual gives a class whose prime requisites are all
  16 or more 10% more XP (Fighter and Gladiator STR; Ranger STR, DEX and WIS; Preserver INT; Cleric
  WIS; Druid WIS and CHA; Thief DEX; Psionicist CON and WIS); the game's award routine (6B817h)
  has none. The dice log's tracker now adds it to each gain it sees, whatever it came from: 10% for
  each such class, divided by the classes, since a sheet has one XP for all of them (the game adds
  one class's share); a human counts only the class it follows now (slot 0). The character's own
  scores count (the sheet's), not an item's or a spell's. It writes the sheet, remembers the XP
  with the bonus so it isn't seen as a gain again, and shows it: "XP: Dag +137 (+12 for Fighter,
  STR 17)". A level the bonus alone reaches comes with the next award. The game's area change,
  which takes the XP away and gives it back, brings none. The tracker also stands aside while the
  creation screen is up (`game.creating`: DS:119Ch's sheet with DS:11A0h's record straight after
  it): there the party's first slot carries the character being made on a stand-in sheet whose XP
  moves with the class chosen, which the log had shown as "XP: SeanBoy +1500". (`tracker.prime_bonus`.
  Tests: `test_prime_requisite_bonus`, `test_prime_bonus_classes`, `test_no_xp_on_the_creation_screen`.
  Seen in DOSBox: an award of 600 gave Gerakis +660 "(+60 for Gladiator, STR 24)", K'ratchek +213
  (his druid's CHA 15 short), Cermak +660 and Cilla +220, written once, in a game loaded after
  the creation screen too.)

## Pull request #87 ([merged 2026-11-07](https://github.com/daaki85/darksun-obsidian-edition/pull/87))

Obsidian Edition 2.14.0 ([release notes](release-notes/v2.14.0.md)), with #86.

DSCLOG.EXE 65,472 bytes, unchanged (comments only).

**Fixed: the Loader** (a fifth review)
- **Writes through a table pointer gone null mid-pass could land in DOS's own memory:** the item
  gate (since #86) covered only where the tables are and were, and the low-memory guard reaches
  600h, where a null table's writes run to 20D0h (items) and 7400h (creatures). A null table is
  covered from 0 now, and the gate refuses while one is gone. (`itemgate.py`. Test:
  `test_tables_moved_mid_pass`.)
- **The Loader could take the game's last free lists and item records** (the game's people
  dressed in every area): 20 of each are left to the game now. (`ring.RESERVE`. Test:
  `ReserveTests`.)
- Smaller: the Loader's own list writes made the pass's later item steps wait a pass (and counted
  as refusals in the freeze report); a two-hander went in the right hand beside a shield already
  held; a finished see-through palette's thread cleared another's mark; a flag past the 808 a
  save keeps is refused (`game.FLAG_COUNT`, `test_flagrange`). `test_scriptchecks`' file times are whole seconds: at 1-3 ns they were all 0 on Windows (100 ns steps), and the test failed there.

**Fixed: the Loader's window**
- **All fields** widens its columns to the longest label and value shown; the **Memory tools**
  byte view scrolls sideways in a narrow pane; the window keeps a smallest size (1080x640) at which
  every tab and row of buttons fits.
- The Characters card says `Features:` for the game's own party's features (`Features: Wild
  Fighting`), `Kit:` when there is a kit; K'ratchek's `Chatkcha 2 a round` reads `One more
  chatkcha throw`. All fields' `Attacks/round` is `Attacks/round (base)`, the game's number
  before specialization. (Test: `test_kit_label`.)
- Options: the floating names' switch names the charges used (`Armor: 7 left`) as well; the
  shadows' says `(soft, on the floor)`, not see-through, which is the hidden and invisible.
- **The divider stops short of the Memory tools' buttons:** widened to fit the party's columns,
  it could hide Stride's Apply and cut Reload layout. It now leaves room for the widest row of
  buttons, the columns widening as the table fills no longer move it, and the byte view asks for
  less width (it scrolls sideways). (`Viewer._fit_party`.)
- Labels reworded: the saves are copied into Named saves only while the window is open; the
  Options note names the .bat files; the Look switch says what it shows (hit points, AC, THAC0
  and defences); Restore defaults says when a switch marked "from the next start" applies.

**Docs**
- The changelog's #86 heading, its fourth-review fixes and the releases list put right; the patch
  notes, README, FEATURES and the player guide given what #86 left out (Kalzith's face, the
  pickpocket sounds, the Kreenfang in a 2.13.4 save); DICE-LOG's picked pockets and the game's own
  party's opening lines; the developer pages given the gate's cover, the reserve, the people's
  gear's tries and the edge cases of names and shadows; #86's "Room for new code" filed under
  Changed; the playtesting guide's repeated notes merged and its save list completed.
- A docs review: the player pages (the saves list in one place, the release notes in a player's
  words, the patch notes refiled); the feature pages (FEATURES' always-on features apart from its
  switches, item places moved to ITEMS, one summary of the rule changes, DICE-LOG's missing lines,
  HOW-THE-GAME-WORKS kept to the game); the developer pages (Building and testing split into
  Build, Tests and Release steps, with the game-file variables and the project-wide tests; Room in
  the helper with one table of sizes; the kits' effects table cut to effect, kit and probe, each
  mechanism below it; the shadows' cache placed in the far block; the developer detail taken off
  the player pages placed here; every Loader flag in `test_flagrange`); the playtesting guide's
  repeats merged; three Loader screenshots retaken.

## Pull request #86 ([merged 2026-11-07](https://github.com/daaki85/darksun-obsidian-edition/pull/86))

DSCLOG.EXE 65,472 bytes (+880 since #85; its image 65,440, 96 bytes of its segment spare).

**New**
- **Kalzith's own portrait:** a face painted for him in the game's portrait style (an old man,
  white of brow and beard, in his figure's green-teal hood), chosen from three, in
  place of the game's portrait 61. (`kalzithface.py`, portrait 101. Seen in DOSBox in his talk
  and shop; `docs/kalzith.png` retaken.)
- **See-through figures:** a thief or ranger hidden in a fight, and anyone invisible (a party
  member always, a foe while no party member detects invisibility), is drawn half see-through.
  DSCLOG draws such a figure itself, blending its pixels with what is under it through tables the
  Loader makes from the palette. (Options: "drawn see-through", on. `ghost.py`, DSCLOG's
  `PROBE_GHOST` on `INT 80h`; DEVELOPMENT-CONTENT § See-through figures. Seen in DOSBox with a
  real hide and a real Invisibility. Tests: `test_ghost.py`, `test_ghost_draw_many_runs`.)
- **Sounds for hiding and picking pockets:** a soft breath as a thief or ranger hides in a fight,
  and a purse's jingle for a picked pocket (the three weapons worth XP keep the quest's sound). A
  Spellarcher making spell arrows hears the spell's own cast sound. (`sounds.py`,
  `spellarrows.cast_sound`; DEVELOPMENT-CONTENT § Sounds for hiding and picking pockets. Seen in
  DOSBox, DOSBox's output matched with the clips. Tests: `test_sounds.py`, `test_pick_sound`,
  `test_spellarrows.py`.)
- **The champions' bout:** once a party member has killed Scar in the arena, the next visit's
  first wave is six champions from a distant arena, after a speech of the Announcer's, once: a
  Tohr-kreen with Kreenfang, a half-giant, a mul, a halfling, an elf and a defiler, each armed and
  armoured (a defiler with a scroll). The Tohr-kreen leaves a body of its own, with Kreenfang in
  it. (New items. `champions.py`, `bodyart.py`; flags 759 and 807; DEVELOPMENT-CONTENT § The
  champions' bout. Seen in DOSBox: the speech and the bout after Scar's death in a real game,
  every champion's weapons in use, the body's picture. Tests: `test_champions.py`.)
- **Pehtucl's chest, locked and trapped:** the slave pens' head templar's chest, beside him, holds
  the Cloak of Protection +1. A thief checks it for traps (find/remove traps: a poisoned needle
  drawn out, or sprung) and picks the lock (open locks), as often as wanted; anyone else may bash
  it (the game's safe's odds: 5%, +5% for each of STR 18, 20, 22 and 24), which springs the needle
  if it is still there. The needle is 2d6 poison; the party's best at find/remove traps may still
  avoid it, as with every trap in the game. Worked on only from beside it. A new game only.
  (New items. `pehtuclchest.py`, script 223, flags 795 and 796; DEVELOPMENT-CONTENT § Pehtucl's
  chest. Seen in DOSBox: every branch, the disarm on 2026-11-07. Tests: `test_pehtuclchest.py`.)

**Changed**
- **Thornwall comes onto the slave pens' weapon rack once Semyon has told of it,** in a new
  question ("Seen anything useful?": a crate the guards fussed over); then "We found what was in
  that crate" once a party member carries it. It had been on the rack from the start. (New items.
  `semyon.ship`, flags 756-758. Seen in DOSBox, and after a save and load. Tests:
  `test_semyon.ShipmentTests`.)
- **The Cloak of Protection +1 is in Pehtucl's chest,** not on him: worn, it gave him nothing, as
  a cloak counts for nothing with a shield under AD&D's rule. He keeps his ring. (`npcitems.py`. A
  new game only.)
- **The game's people wear the cloaks, belts, boots, amulets and up to two rings they carry,**
  which the game never put on; each counts by the same rules as the party's. (`people.py`, with
  the fix below.)
- **Cilla's own feature is the "Elven Shadow-walker"** (her hiding never halved in daylight), not
  the "Elven Wanderer", which read like the druid kit Wanderer; SHADOW-WALKER on the Effects
  screen. (`kits.OWN_FEATURES`, DSCLOG's `own_lines`.)
- **The freeze report samples every 32nd strike of the timer,** not every 16th (`freeze.py`).
- **Room for new code:** the end shared by seven handlers that return through the overlay
  manager's frame is written once (`OVR_BACK`), and a sheet's classes read by one routine
  (`SHEET_CLASSES`): 112 bytes freed, 128 spare from 16 (96 after the fix to see-through figures in
  the enemies' turns). The build also fails now if the music pool or the see-through tables
  wouldn't fit upper memory (`UMB_KEPT`; they were left out quietly).

**Fixed: the game**
- **The game's people put on their weapons and armour only at their first action in a fight.**
  Until then each was AC 10 with its armour unworn and its Look box listed no weapon, so a first
  round's blow on one who hadn't acted, a backstab, or an opening blow from outside a fight (which
  is struck before the fight starts) met no armour. The Loader now puts each person's gear on as
  it comes on the map, as the game would. (`people.py`; DEVELOPMENT-CONTENT § The game's people's
  gear. Seen in DOSBox: every person with gear in the pens wearing and holding it. Tests:
  `test_people.py`.)
- **Psionic Blast knocks out instead of killing** while a party member's imagined wounds are
  still to come back; one knocked out wakes with them at the fight's end. This replaces #85's
  "only to a member still Okay". Disintegrate still kills. (From yuan-ti's v0.1.55;
  `gamepatch.blast_knockout`; DEVELOPMENT-CONTENT § Worn items. Seen in DOSBox. Tests:
  `WornTests.test_blast_knocks_out`, `test_psiblast.py`.)
- **Scare's save:** below 6th level an elf or half-elf priest got no save (the game tested for
  both races at once). (From yuan-ti's v0.1.55; `gamepatch.scare_elves`. Tests: `ScareTests`.)

**Fixed: the scripts**
- **Eleven of the Loader's changed scripts no longer decoded** (3, 5, 46, 137, 139, 146, 174, 212,
  213, 220, 221): a jump over a longer command left the rest of it in place. The dice log's
  explanations of the scripts' rolls couldn't read them, and the champions' bout never came with
  Semyon on. Each jump now fills what it leaves with a one-byte command. (`gpl.put_jumps`. Test:
  `AllScriptsTests`.)
- **Kurzak spoke of Legcrusher as gone while he lived:** his lines asked whether Legcrusher was on
  the map, and he is made only as Kurzak calls. They ask the Loader's flag 797 now, set once the
  dice log sees him dead. (`kurzak.py`. Test: `WatchTests`.)
- **A save's talk and use commands could point at another script once a switch changed:** the
  Loader's script entries were numbered only for the parts switched on, so with Kalzith off his
  talk's entry was Semyon's. The three entries (Kalzith's, Semyon's, the chest's) and their scripts
  are always there now, in that order. A save made with an earlier version and Kalzith off has
  Semyon's talk run Kalzith's script (the patch notes' saved games say so). (`kalzith.ENTRY_SCRIPTS`.
  Test: `test_scriptnumbers`.)

**Fixed: DSCLOG**
- **It hooked its interrupts before setting up its buffers,** so with no memory for them it
  exited with its vectors pointing into freed memory. The buffers come first now.
- **The floating names and the shadows shared the VGA's kept registers,** so a timer strike in a
  shadow, panel or see-through pass could put the game's registers back wrong (a likely cause of
  rare drawing gone wrong). (`VGA_BUSY`. Test: `test_vga_busy`.)
- **A pocket picked or spell arrows made after DSCLOG had stopped waiting** still happened, unseen.
  Such a request is marked answered now. (`USE_REPLY`. Test: `test_unanswered_marked`.)
- **It waited for the Loader with interrupts off for a Spellarcher's arrows,** so with the Loader
  slow the game's clock and music stopped for up to two seconds. (Seen in DOSBox: loads and runs.)
- **Its message when its interrupts are taken** names them right (60h-65h and 80h-FFh).
- **A floating name could be drawn above the page,** into other video memory, when the view was
  dragged so that its figure was off the top of the screen; it isn't drawn then. And a timer strike
  while a name was being erased could leave its old place on screen (the erase marked busy first).

**Fixed: the Loader** (an audit and four reviews)
- **One write the Loader stopped ended the dice log for the session** (slicing a deque raised every
  pass). It is told once now, and kept for a crash report, which had always shown none. (Test:
  `test_refused_write_said_once`.)
- **One failing step of the dice log's pass stopped all those after it,** every pass. Each step
  is on its own now, and an error is said once, by where it was raised (not its text, which could
  carry an address and was said every pass), in the window and `play` mode too. (`DiceLog._step`,
  `dicelog.error_key`. Tests: `test_each_step_on_its_own`, `test_error_key_by_where`.)
- **An item moved could be lost:** with the game's things all in use it was taken out of its list
  and put in none. The new list is found first now. (`pickpocket.place`. Test:
  `test_no_list_to_be_had`.)
- **A sold magical item could be lost** while the game was busy with its item lists: the gate is
  asked first, and covers the pointer's thing. (`Buyback.keep`, `THINGS_PAST`.)
- **A weapon's 200 XP for a picked pocket could be had again** by selling it and lifting it back.
  Paid once a game now. (Test: `test_sword_xp_once`.)
- **A pocket picked or a speaker's name learned was lost** if settings.json was held at that
  moment (an antivirus, a backup). It is saved at the next pass. (`DiceLog.save_learned`.)
- **A save of the same party loaded wasn't seen as a load,** and the game's own party wasn't made
  ready in a second new game without closing the Loader. (Tests: `LoadSeenTests`,
  `test_default_party_again_in_a_new_game`.)
- **A dressed figure could be written past its room** in the objects' copy after "Elves have pointed
  ears" changed; each picture's room is read from the copy itself. (Test: `test_rooms`.)
- **The dice log named the wrong script checks** after a switch changed and the game started again;
  **the scenes' pointer file** could stop the game from starting; **the combat log level** chosen on
  the Options tab was undone while the panel showed; **the window forgot the panel's size**.
- **The Look box's AC left out Helms give AC 1** until someone wearing such a helm had been
  attacked. (Test: `test_helm_before_dsclog_sets_it`.)
- **A speaker's name was learned wrongly from a script's speech** (Kurzak's call taught "Trustee"):
  a speech with no replies teaches a name only when its speaker stands near the party. (Test:
  `SpeakerTests`.)
- **Writes across an area's loading:** the item gate now also covers where the item and creature
  tables were as the pass began. (`itemgate.py`. Test: `test_tables_moved_mid_pass`.)
- **A failed copy of the objects or resources file left the last start's** for the game to open,
  made with other switches. It is taken away now.
- **Script checks dropped a roll's line** when the scripts' copy was damaged, and found none with no
  copy (the game's own scripts are read then). (Test: `LoadTests`.)
- **Wake of the Ravager's and the whirlwind's pictures could pulse:** a green was matched to a
  colour the game cycles. (`wotrart.stable_colours`, `whirlart.CYCLED`.)
- **The window kept a second copy of the objects' file** (5.4 MB; now 0.46 MB, what differs).
- Smaller: settings.json tried again before it counts as empty; the arena ring's search kept if
  giving the ring fails; a speaker's name, a saved log and the Named saves folder say when a file
  fails; the Memory tools' "... more" row can't be assigned; the Look texts searched for in the
  dialogue are the last 16.
- Smaller: the panel shortened only plain saves; Kalzith's scrolls weren't trimmed when the lists
  were busy, and his stock waits while the flags have no place in memory (it read as not given);
  a monster's or attacker's THAC0 below 0 showed as 255; WIS's save adjustment read past its
  table; Restore Youth's system shock on a creature with no CON; a party member named Kalzith or
  Semyon counted as his death; Cilla's armour, when the game's lists moved under a piece, is taken
  on the next pass; a palette from an earlier start isn't kept when the game's can't be read;
  crash reports show the new spells' old setting name, the ring and the panel's level as used; a
  failure counting effects' charges no longer loses the pass's lines; a script repair too short for
  its jump is left out rather than shifting the script (none is, today).

**Fixed** (before release, in the new work above)
- See-through figures' first vector, 62h, was `PROBE_AC`'s, so every attack's AC went to the
  see-through probe (it is 80h, and `test_vectors_distinct` checks each vector is used once).
- A hidden thief stayed see-through through the enemies' turns after its own (about 1.4 s): the
  whole view is drawn once as one stops hiding. (`GHOST_UNION`. Test: `test_solid_at_turn_end`.)
- Champions made again from a save came on unequipped. (Test: `test_again_after_a_load`.)
- Pehtucl's chest had taken script 220, Alagorn's copy telling of clothes, so his menu called past
  the end of the chest's. The chest is 223, and `test_scriptnumbers` checks no two scripts share
  a number, every call lands inside its script, and every script fits the game's buffer.
- The chest could be worked on from across the room (the game's safe tests the distance first).
- **A figure stayed see-through (or solid) through the enemies' turns** when an invisibility ended
  or began then, until a party member's turn: the view is drawn again from the map's main loop,
  which doesn't run in those turns. The Loader now marks the table changed (`GH_CHANGED`, the last
  byte of GHOST_TAB's room), and `GHOST_UNION` draws the whole view once at the next step of
  anyone's. (Test: `test_whole_view_when_the_table_changes`. Seen in DOSBox: the
  byte cleared 0.06 s into an enemy's 0.36 s turn; playtest/logs/2026-11-07-review-fixes.md.)
- **The sound of the mod's own lent the game's table entry back one byte too far,** over the next
  entry's "loaded" flag (latent: nothing changes it during a play).
- **A see-through figure with no picture yet** was drawn from the interrupt table as if it were
  one; it is left undrawn, as the game's own routine does. (Test: `test_ghost_draw_no_picture`.)
- **See-through figures were drawn solid for a moment every 30 s** where the game cycles colours,
  and their tables were kept all session. They are kept by the colours the game never cycles, the
  last eight. (Seen in DOSBox: GHOST_ON 1 in all 3,722 samples. Test:
  `test_cycling_colours_keep_the_tables`.)
- **See-through tables were kept by too few colours** (224-239 differ between areas) and could
  leave the figures solid after a quick change of palette and back. (Tests:
  `test_area_colours_count`, `test_back_before_made`.)
- **A two-handed weapon was given a shield or a second weapon** among the game's people, and a
  shield went beside one already held at a later visit. (Tests: `test_two_handed_alone`,
  `test_two_handed_already_held`, `test_two_hander_never_second`.)
- Smaller: the chest's watcher no longer scans the item table each pass; Semyon's crate counts a
  Thornwall in a bag.
- The item gate's rule for a null table (in this work) refused every write while the game rebuilt
  its tables, DSCLOG's replies and the see-through tables too, and a refused write could leave
  the tables never made; `ghost.py` marks them only after its write. Floating names near the top
  were hidden under row 40, not only above the page (row 0). A part-dressed person was tried every
  pass for good, each pausing DOSBox (`people.TRIES`: three). The refused writes' "... and N
  more" counts past 200; `GHOST_UNION` reads and clears `GH_CHANGED` in one `xchg`.

**Docs**
- The new work in the patch notes, README, FEATURES, ITEMS, the guide and the DEVELOPMENT pages:
  the champions, the chest and its cloak, the game's people's gear (FEATURES' bug table,
  HOW-THE-GAME-WORKS' Monsters' defences), see-through figures, the sounds.
- FEATURES: Kurzak striking with Shadowseeker in the combat log's detail
  (`docs/combat-log-detail.png`).
- DEVELOPMENT: the room in the helper measured in the running game (`UMB_NEED`, 6,186 at this
  build), the dice log's pass, the flags' ledger in one place (DEVELOPMENT § The Loader's game flags),
  the sounds, `VGA_BUSY` and the unanswered requests.
- From the reviews: `inventory-ranger.png` (it showed a gladiator), `effects-charges.png` and
  `dicelog.png` (Cilla's new name) retaken; the guide's multiclass
  combinations once, in its race table; and many smaller corrections across the pages.

## Pull request #85 ([merged 2026-11-02](https://github.com/daaki85/darksun-obsidian-edition/pull/85))

Obsidian Edition 2.13.4 ([release notes](release-notes/v2.13.4.md)).

DSCLOG.EXE 64,592 bytes (688 bytes of its segment spare).

**Changed**
- **The dice log's `--all` line for each AC gives its parts:** base, armour, DEX and other.
- **The dice log names a thri-kreen's claw or bite:** a party thri-kreen with nothing in hand
  attacks `with a claw (1d4)` (four a round) and `with its bite (1d4+1)`, and the bite's damage
  line shows `+1 bite`, not `+1 weapon`. The claw's dice are the ones it has now, with Erdlu Claw,
  Animal Affinity or Body Weaponry. With weapons in hand a thri-kreen attacks with them and then
  still bites. (`GameData.natural_attack`, `THRI_KREEN_ATTACKS`; DEVELOPMENT-CONTENT § The game's
  spells. Seen in DOSBox with K'ratchek unarmed, and a thri-kreen's attacks put on Gerakis. The
  guide's races table and DICE-LOG say so. Tests: `test_thri_kreen_claw_and_bite`.)
- **Erdlu Claw's talons are the claws alone:** a thri-kreen's four claws become 1d6+1, +1 to hit,
  as a +1 weapon, and its bite stays 1d4+1. Body Weaponry and Animal Affinity already change only
  the first set of natural attacks. (DSCLOG's `NS_CLAW`, `NS_FIST`; the dice log's THAC0 breakdown
  the same. The spell's text, FEATURES, the guide, HOW-THE-GAME-WORKS and the patch notes say so.
  Tests: `test_claw`, `test_fist`, `test_fist_claws_cut`, `test_thri_kreen_claw_and_bite`.)

**Fixed: the game** (from yuan-ti and OpenDS's list, yuan-ti's issue #129; each checked in
DSUN.EXE)
- **A character's most PSP comes from its own CON, INT and WIS.** The level-up check (run for every
  member, and at a game's start) took the WIS bonus from the creation screen's record, in play a
  stray byte, and its tables were 8 scores long (INT 22 gave 0). DSCLOG puts the member's own
  scores in, to 25. The most only rises, so a character's may go up once (Cilla 30 to 43, as the
  game's rules give her). The psionicist's WIS bonus a level is left as it is. (`PSP_SCORES` in
  `PROBE_MAX_PSP`; DEVELOPMENT-RULES. Seen in DOSBox. Tests: `test_max_psp_scores`.)
- **A fight's music level is each creature's own:** an attack starting a fight looked up its
  creature's music level with a word's index, so every creature but the first got another's.
  (`gamepatch`'s `fight_music`. Not heard in play.)
- **Ability items count only when worn:** the game applied every listed item's ability change
  wherever it was carried. (`PROBE_WORN` on `INT 81h`; DEVELOPMENT-CONTENT § Worn items, the
  gladiator's armour and Psionic Blast. Seen in DOSBox: a sling given DEX +2 raised DEX 15 to 17
  worn, not in the backpack. Tests: `WornTests.test_ability_byte_only_worn`.)
- **The gladiator's armour optimisation counts only in armour.** (The same interrupt, with
  `ARMOUR_WORN`; `THORNS_AC` and `counted_ac` follow. Seen in DOSBox: Gerakis at gladiator level 10
  AC 5 in armour, 9 in none (before, 7), and a 10th-level gladiator hit at AC 6 in armour in an
  arena fight; playtest/logs/2026-11-02-dsun-fixes.md. Tests:
  `WornTests.test_gladiator_bonus_needs_armour`, the Wall of Thorns damage's gladiator,
  `CountedAcTests.test_gladiator`.)
- **Psionic Blast's wounds are imagined:** the game took a target that failed its save down to a
  fifth of its most hit points for good. A party member's loss is now kept, and given back as the
  fight ends, up to the most and only to a member still Okay, with a dice log line. A loaded game
  clears it with nothing given. (`gamepatch`'s `psionic_blast`, `PROBE_WORN`, `BLAST_HP`,
  `psiblast.py`; DEVELOPMENT-CONTENT § Worn items. Tests: `WornTests.test_psionic_blast_kept`,
  `test_psiblast.py`.)
- **Checked and left alone:** scores over 25 (capped before the tables are read), the difficulty
  setting (applied as a monster comes, by design), a ghost slot or a vanishing item, and a save
  made mid-scene. Left for a test in the game: bodies after a region is left, and a wall of fire's
  damage twice in one move.

**Fixed: the scripts** (`scriptfixes.py`, always on)
- **yuan-ti's v0.1.49 repairs:** the ranger's tracking at the Wagon Train's bodies (script 210),
  the slave pens' sewer grate (137: "hack the lock off" never offered, his or her, a hack that
  works opens it) and the halfling's greeting and insult (31).
- **The Loader's own sweeps** of every script for a field read from a record that lacks it, every
  RAND comparison and every check on a class, race, sex, item, weapon, thief skill or ability:
  sex in script 42 ("wo"man, "her" purse), race in 80 (a thri-kreen hears the bell) and 203 ("your
  help"), script 44's always-true race test, script 142's class tests, and script 56's slime book
  (its class mask meant every cleric, druid, preserver and psionicist). Every object number and
  every thief skill and ability check was checked.
- **yuan-ti's v0.1.50 and v0.1.51 repairs:** an attack on the grate always broke the lock (it read
  a field no grate has); now it rolls `RAND(30) < STR`, as the rip, and can fail. The Rebel
  Mindhome's leader gave the spiders' 5000 XP at every talk; now once (flag 695). (Tests:
  `test_grate_attack_rolls_strength_and_award_once`.)
- **yuan-ti's v0.1.52 repairs** (OpenDS's triage): region 9's messenger comes when flag 245 is set
  during a stay, not only as the region loads, and the Draj serf comes along from region 38 to
  region 10 from farther away. Looked at and left: the Mindhome's "Have you killed the spiders
  yet?", the Hound Necklace killing prisoners, Alhena, the army count. (Tests:
  `test_messenger_trigger_as_mas_9_registers_it`.)
- **The grate's failed hack:** a weapon that can break "breaks against the grate" and is gone; a
  metal or magic one "rings off the grate, unharmed". The game said it broke and kept it. Which
  can break is the game's rule for a weapon breaking in a fight (`Game.item_breaks`).
- A repair longer than its bytes is a detour after the script's end, with a jump back. (Not seen
  in play. Tests: `test_scriptfixes`.)

**Fixed: DSCLOG**
- **A thri-kreen's bite got the claws' Erdlu Claw bonus:** the game sets a round's natural attacks'
  to-hit and magic once, so what the claws got went on to the bite. A natural attack now starts
  with neither. (`NS_FIST`. Seen in DOSBox: the bite at THAC0 15, the claws 14.)

**Fixed: the Loader**
- **The Loader's starting armour gave no AC:** it put worn things in the held weapons' list
  (`+0Ah`), and the game's AC counts only the worn list (`+08h`), so Fuller starting gear's
  leather armour (and a Stalker's cloak) showed as worn and gave nothing. Items are now filed as
  the inventory screen files them, and what an earlier version put in the wrong list is moved
  ("Gerakis's Leg Armor is now counted as worn"). `counted_ac` and DSCLOG's `THORNS_AC` count
  `+08h` only, as the game. (Fuller starting gear. `pickpocket.list_for`, `mend_lists`. Seen in
  DOSBox: an old save repaired to AC 6, Gerakis hit at AC 6 in a new game, not 8. Tests:
  `ListTests.test_mend_worn`, `test_list_for`, `test_add_to`,
  `CountedAcTests.test_held_armour_doesnt_count`, the Wall of Thorns damage's held armour.)
- **A Slowed thief's skills:** Slow rules out picking pockets alone, as the game's routine does;
  the Loader had it ruling out the other seven. (Tests: `test_now`.)

**Docs**
- **DEVELOPMENT in four pages:** its "How each part works" is three pages beside it, ordered as
  FEATURES: `DEVELOPMENT-SCREENS.md`, `DEVELOPMENT-RULES.md` and `DEVELOPMENT-CONTENT.md`.
  DEVELOPMENT keeps building and testing, the dice log, the helper's room, the reports and memory.
  The 66 "How it works" links in FEATURES, KITS, README and HOW-THE-GAME-WORKS name the page they
  open. (`test_readme_links_how_it_works` reads the three pages.)
- **In the game moves to FEATURES:** the Loader README's **In the game** is FEATURES' first section,
  and the README (58 KB to 38 KB) is installing, running, the window and the dice log.
- **The web pages carry their fonts:** `player-guide.html` and `patch-notes.html` load nothing from
  Google Fonts. (`pagefonts.py`, the fonts and their SIL Open Font Licences in `dsloader/fonts`;
  about 190 KB more a page. Checked in Chromium: no request made.)
- **The changelog's five longest entries shortened** (#55, #31, #51, #44, #61), each linking to
  the file as it was; 278 KB to 246 KB. This entry's groups put in the merged entries' order, and
  the older entries' **Added** and **Documentation** called **New** and **Docs**.
- **Level cap by XP is a rule change:** its switch is in Rule changes, Characters, and FEATURES,
  the README, the guide and `options.png` (retaken) follow. More character customization is
  weapon specs, kits, STORE and RECALL and the starting gear.
- **A review for redundancy:** one copy of each repeated table (thief skills, the highest levels
  under the XP cap, preservers' INT, in the player's guide); saved games in one place (the Loader
  README's **Updating, backups, saved games and the Loader's files**); the README's **The creation
  screen**; FEATURES' Spells on the Effects screen linking to the README; Ages and CON's
  regeneration under Classes and Kits in the patch notes; the root README's What's new the current
  release alone; the Options tab's Kits text and FEATURES' bug table; the weapon window's caption.
- **A second review** (with another chat's review of `main` at 2.13.3): the guide's psionics table
  gave Enhanced Strength, Domination and Mass Domination a cost of 0 (the game works it out when
  used); KITS' slot table shows — for "no spells yet"; the README's bugs-fixed line names the
  scripts' checks. Copied tables, Options texts, old names, links, anchors and images checked.
- **A review after the item-list and Psionic Blast fixes:** the psionic powers' cost table stays in
  the guide alone; DICE-LOG's new lines; the README's bug list and the guide's Psionics and
  Equipment; DEVELOPMENT's helper size and upper-memory figures; the game's own party's armour
  list corrected.
- **Erdlu Claw's and the spell arrows' texts fit their box:** they ran to eight lines and spilled
  over its bottom edge. Each is seven lines now. (`spelltexts.py`. Seen in DOSBox;
  `new-spells.png` retaken.)
- Smaller: ITEMS gives the ability items' amounts and a weapon's spell on every hit;
  HOW-THE-GAME-WORKS' **Resting** gives the priests' cures at a rest; a worn item's helpful spell is
  cast for good, a cursed item's attack spell too, as DEVELOPMENT had it (checked; item 2005's
  swapped lists don't matter, there being no item 2005); DICE-LOG gains the Look box's line, PSP,
  the system shock rolls and ages; the guide's spell slot table shows the priests' 6th-level slots
  and where each class stops; the guide's WIS bonus slot table put right at WIS 23 to 25, with a
  6th-level column (checked against `SLOT_RULES` in DOSBox); the patch notes file the thri-kreen's
  claws and bite under Bug Fixes; the known issues say since when; the release notes keep their
  Getting started.

## Pull request #84 ([merged 2026-10-31](https://github.com/daaki85/darksun-obsidian-edition/pull/84))

Obsidian Edition 2.13.3 ([release notes](release-notes/v2.13.3.md)).

DSCLOG's image 64,320 bytes (960 bytes of its segment spare).

**New**
- **The THAC0 on the creation screen:** `THAC0: M18 R19` right of the hit points, above the age: M
  the character's THAC0 less STR's to-hit adjustment, R less DEX's missile adjustment, drawn again as the scores
  change. (DSCLOG's `CR_THAC0_DRAW`; DEVELOPMENT-RULES. Seen in DOSBox. Tests: `test_thac0_line`.
  The README's inventory THAC0 now says all it counts.)

**Changed**
- **The Shinobi's spell slots go on to 13th level:** 3 2 1 at thief level 11, 3 2 2 at 12th and
  3 3 2 at 13th, as the Seeker table in *The Complete Ranger's Handbook* goes on. The table had
  stopped at 10th, so a Shinobi stayed at 2 2 1 to the XP cap. A Seeker still stops at 10th.
  (Kits. `kits.SEEKER_SLOTS`, DSCLOG's `SEEKER_LAST`. Tests: `test_slots`.)
- **The Shinobi gets 4th-level spells at 13th:** a 4th-level slot (3 3 2 1) and Improved
  Invisibility, Solid Fog and Confusion on its list. CHOOSE A SPELL offers one no sooner than its
  slot; a scroll of one can still be learnt sooner. (Kits. `kits.SHINOBI_SPELLS`,
  `kits.shinobi_pick_level`, DSCLOG's `SHINOBI_PICK_CAST`. Tests: `test_slots`, `test_pick_level`,
  `test_pick_any`.)
- **A Spellarcher adds to the same spell's arrows:** with Chill Arrows in its quiver, Chill Touch
  adds more, and the dice log says how many are there now. Another spell's arrows still stop it.
  (`SpellArrows.make`, `MOST_ARROWS`. Tests: `test_make_more_of_the_same`.)
- **The Wasteland Seer is a thri-kreen druid/fighter/psionicist's,** and a druid/fighter has no
  kit now. A multiclass kit may be three classes. One from an earlier version keeps its kit byte
  but has no kit. (Kits. `kitpages.MULTI`, DSCLOG's `MULTI_FIND`. Tests: `test_multiclass_kits`,
  `test_kit_at`, `test_sky_level`.)
- **The Wasteland Seer's psionics follow the sky too:** every power costs 2 PSP less under the open
  sky and 1 more under a roof, never below 1. K'ratchek, a Wasteland Seer by her own feature, has
  it too. (Kits. `kits.psp_cost`, DSCLOG's `PSI_KIT`. Tests: `test_psp_wasteland_seer`.)
- **An Elementalist has at least 1 slot at each spell level a cleric of its level casts,** its slots
  otherwise a level behind as before. (Kits. `kits.slots`, DSCLOG's `PROBE_SLOTS`; `KITS.md`
  follows. Tests: `test_slots`.)
- **The crash report's two buffers moved out of DSCLOG's 64 KB** into the far block in the HMA
  (6,566 bytes left there). GAMEMSG.BIN is the same. (`FAR_QM_STACK`, `FAR_MSG`; DEVELOPMENT § The
  crash report. Tests: `test_crash_report`.)

**Fixed**
- **EDIT on a party member** (to change a name, say) took its kit away, rolled a new age and asked
  for its weapon specs again. It now keeps the kit, the age and, while its classes and kit are
  unchanged, the weapon specs. (DSCLOG's `CR_OPEN`, `ED_SAME`, `ED_KEEP`. Seen in DOSBox. Tests:
  `test_edit_keeps_its_specs`.)

**Fixed** (before release: a review of the changes since 2.13.2)
- The creation screen's THAC0 left out a kit chosen on the panel; it applies it now, and a kit
  chosen or taken back draws the line again. After a Battle Mage's, Mind Warrior's or Arcanist's
  hit points were rolled again the age went missing. (`THAC0_GAME`, `CR_THAC0_BASE`,
  `KIT_REDRAW`. Seen in DOSBox.)
- EDIT gave a kit back whatever the race (a half-elf Shadowblade made a dwarf came back a Ghetto
  Fighter) and a Healer whatever the sphere. (`ED_RACE`, `HEALER_BARRED`.)
- An Elementalist got a 6th-level slot at 11th without AD&D's tables; only with them now.
- K'ratchek's Effects screen line reads "OPEN SKY SPELLS/PSI". (`OWN_LINES`. Seen in DOSBox.)
- Tidier: the Options tab's rule groups in each rule's own entry (`viewer.py`), and the creation
  THAC0 using `DEX_REACTION` and `CREATURE_SCORES`. (Tests: `test_thac0_line`,
  `test_edit_keeps_its_specs`, `test_slots`.)

**Docs**
- **The rule changes in three groups,** the same in the docs and on the Options tab: Characters,
  Weapons and armour, and Magic. FEATURES has a heading and summary table for each (anchors as
  they were). (`viewer.py`'s `rule_groups`; `options.png` retaken.)
- **Pages reordered:** the Loader README's **When something goes wrong** at the end;
  HOW-THE-GAME-WORKS by subject; the player's guide's **Experience and levels** after the kits,
  with **Hit points** and **THAC0 by level** under it, and **Ages** a heading of its own. Anchors
  as they were.
- **A review after the slot table's gap:** hit points past 10th (a preserver +1 a level, a thief
  +2); EDIT in KITS and Ages; the one three-class kit; the Swashbuckler's THAC0 to 13th; K'ratchek
  "is" a Wasteland Seer, her feature named "Open sky spells and psionics" (`kits.OWN_FEATURES`).
- `KITS.md`'s spell slot table goes on to each class's highest level under the XP cap, with a
  druid column, from the code's own tables; the Grove Warden's AC steps go on to 4 at 12th.
- Screenshots retaken: the dice log and Dialogue tab at the arena's opening show, and the creation
  screen with the THAC0.

## Pull request #83 ([merged 2026-10-30](https://github.com/daaki85/darksun-obsidian-edition/pull/83))

Obsidian Edition 2.13.2 ([release notes](release-notes/v2.13.2.md)).

DSCLOG's image 63,680 bytes.

**Changed**
- **The creation screen's age is rolled on Dark Sun's Table 7 dice,** with each roll of the die, a
  choice or the screen opening, not from the name and race. A click on CON, STORE and RECALL keep
  it, and DONE puts it on the sheet. The game's own party, and a character from before ages, get
  real rolls from the Loader. (Ages and magical aging. DSCLOG's `age_dice`, `age_rand`, `AGE_PUT`;
  `give_ages`; DEVELOPMENT-RULES § The age on the creation screen. Seen in DOSBox: four rolls,
  STORE and RECALL, CON down and up, DONE. Tests: `test_age_dice`, `test_age_put`,
  `test_give_ages_once`.)
- **The starting roll is kept on the sheet,** beside the weapon specs (a new layout, v2), so
  Restore Youth's floor is the character's own start and the magical years it can take back have
  no cap. 2.12 and 2.13 sheets still read; a character aged before keeps its age. A save made with
  this is not for 2.13.1 or earlier. (`SPEC_V2`, `aging.start_age`. Tests: `test_packing`,
  `test_rolls`, `test_older_layouts_read`, `test_spec_layouts`,
  `test_an_age_from_before_keeps_its_start`, `test_true_age_from_the_roll`.)

## Pull request #82 ([merged 2026-10-30](https://github.com/daaki85/darksun-obsidian-edition/pull/82))

Obsidian Edition 2.13.1 ([release notes](release-notes/v2.13.1.md)).

DSCLOG's image 63,360 bytes (1,920 bytes of its segment spare).

**New**
- **Grey hair on the party's map figures:** iron grey streaks when middle-aged, grey when old,
  white when venerable, in each figure's own shades. Dwarves and muls (hairless on Athas) and
  thri-kreen are unchanged. The hair is found apart from the gear, with corrections for each race,
  so helms and cloaks don't move. (Ages and magical aging, and What the party wears.
  `greyhair.py`; DEVELOPMENT-RULES § Grey hair on the map. Seen in DOSBox. Tests:
  `test_greyhair`.)
- **The age on the creation screen,** above RECALL (`AGE: 23`), the age the character will start
  at, redrawn as the name changes; the inventory's line is `AGE: 23` too. Characters already given
  an age keep it. (`aging.natural_start`, DSCLOG's `AGE_ROLL`. Seen in DOSBox: six figures and
  three names, each age the Loader's. Tests: `test_creation_age`, and the redraw as the name
  changes.)
- **Natural aging,** as flavour: a year each time the game's clock passes another 365 days, with
  its score changes, and the dice log says `A year has passed: Gerakis is 35.`. The years counted
  are kept in the game's flags (798-806), so a save keeps them, and none is counted twice or lost
  to a load, the arena or play without the Loader. Restore Youth's floor counts them. (Ages and
  magical aging. `aging.natural_tick`; DEVELOPMENT-RULES § Natural aging. Seen in DOSBox. Tests:
  `test_natural_years`, `test_restore_counts_the_games_years`,
  `test_the_log_counts_each_year_once`.)
- **The game's time on the combat log panel:** out of a fight its top line says how long the game
  has run, `Day 47, 14:20`. In the arena it gives the count of arena fights, once the game has
  shown it. (`combatlog.clock_line`. Seen in DOSBox. Tests: `test_clock_line`,
  `test_arena_count_only_once_known`.)

**Fixed: the scripts**
- **Kurzak notices Legcrusher is gone:** once the party has killed him (at the fountain, with no
  alarm), Kurzak's call, his greetings, his answer to "Who is the half-giant?" and Dinos's warning
  ask first whether Legcrusher is on the map. (Always on. `kurzak.py`. Not yet seen in play.
  Tests: `test_kurzak`.)

**Fixed: DSCLOG** (the second audit, with seven agents: code, memory, documents, pictures)
- **RECALL on the creation screen stopped DOSBox** ("DynrecCore: illegal option") from 2.8.0 on,
  when pressed before the die had been rolled on that visit: its redraw called another overlay's
  routine, whose loading could move the creation screen's, and RECALL then jumped to where it had
  been. Both calls are now made so the overlay manager fixes the way back. (`RS_FRAMED`;
  DEVELOPMENT-RULES § STORE and RECALL. Found by re-shooting the creation screen, narrowed down
  release by release. Seen in DOSBox: STORE, the die, RECALL twice.)
- Smaller: the creation screen's text buffer 12 bytes; no far call through an overlay operand not
  yet fixed up; a build guard for the helper's 64 KB segment; the creation age's handlers keep
  their way back apart from `RL_SUM`'s; a duplicate `EXPERT IN` and an unused word gone. (Tests:
  the creation age with 300 random names.)

**Fixed: the Loader**
- **The game folder search no longer holds the window up:** it looks in the folder given and the
  one saved first, then the drives one at a time, once a run, as does Wake of the Ravager's. An
  empty floppy or a sleeping network drive held it up each time the Options tab was built.
  (`launch.drives`, `find_game_dir`. Tests: `test_drives_searched_once_and_only_when_needed`,
  `test_kept_for_the_run`.)
- **The Loader's settings are saved through one helper** that says so on the status line when
  settings.json is held elsewhere, rather than losing the choice unseen.
- Smaller: the game window box shows Single for a window at its own size; a save cut short is
  reported as such; `find-text` and `checks` cope with any text and a lower-case GPLDATA.GFF; a
  missing DOSBox.exe is a launch error; a named save renamed only in case is no longer deleted on
  Windows; the stats thread is waited for before the memory is let go; defilers' scrolls and new
  items in crash reports; `age_by` kept in range, with no "grows younger 0 years" line; the
  mouse wheel's hook thread can't lose a quit; Windows' millisecond timer asked for once a run;
  refused writes kept to the newest 200; the game's art read once a run; confirmations only when
  saved; a settings.json that isn't an object kept aside; the party's figures tried again every
  30 seconds; no armour drawn on a thri-kreen; the Named saves and crash logs folders left out of
  the download mark's removal; dead code gone.

**Docs**
- **The dice log's reference has a page of its own,** `DICE-LOG.md`, linked from both READMEs and
  the guide. The README's Options sections are one list of links, the guide's Options at a glance
  being the one list of switches; the Kits page is the one description of who may take which kit.
- The new work in the guide, the README, the rule table and the patch notes; Dark Sun Recompiled
  in the patch notes; defilers' scrolls counted at once; Enlarge's rule and CON's poison saves in
  the guide; a spoiler note; DEVELOPMENT's memory figures as built and the Ages section in parts.
- Pictures retaken for the age: `inventory.png`, `inventory-ranger.png`,
  `default-party-gerakis.png`, `creation-store-recall.png`, `creation-weapons.png`, `dialogue.png`
  and `dicelog.png`.

## Pull request #81 ([merged 2026-10-30](https://github.com/daaki85/darksun-obsidian-edition/pull/81))

Obsidian Edition 2.13.0 ([release notes](release-notes/v2.13.0.md)).

**New**
- **Ages:** each party member has an age from Dark Sun's Table 7, rolled the first time the Loader
  sees it. Middle, old and venerable age (Table 8) change the scores once and for good, and the
  most a race lives (a secret roll) kills. Shown on the inventory panel (`AGE 23`) and the
  Characters tab. (Ages and magical aging, on. `aging.give_ages`, `aging.age_by`, DSCLOG's
  `AGE_TEXT`; DEVELOPMENT-RULES § Ages. Seen in DOSBox. Tests: `test_aging`,
  `test_effects_specs`.)
- **Haste ages:** each creature Haste speeds rolls system shock by its CON or dies, and a party
  member who survives is a year older. (The same rule. `aging.hasted`. Seen in DOSBox: a failure
  kills as the game kills, a success ages. Tests: `test_aging`'s HasteTests.)
- **Restore Youth, a 6th-level cosmos priest spell (211):** takes back a year of magical aging a
  caster level, never below the target's true age, after a system shock roll. Its icon is the
  mod's own, a fountain of youth, and it is cast with Cure Disease's sound. Negative Plane
  Protection's save record moves to 212. (`aging.restore`, `NPP_SAVE`, `wotrart.DRAWN`;
  DEVELOPMENT-RULES § Restore Youth. Seen in DOSBox: on a 12th-level druid's page, and cast on a
  character aged by Haste. Tests: `test_aging`'s RestoreYouthTests, `test_grace`, `test_dsclog`,
  `test_wotrart`.)

**Changed**
- **Enlarge multiplies the weapon's dice only:** the game's Enlarge multiplied the whole melee
  damage, STR's bonus included. Now only the dice, rounded up, the rest added once; a backstab then
  multiplies the enlarged dice. The dice log and the Effects screen follow. (Enlarge multiplies
  the weapon's dice only, on. `RULE_ENLARGE`, DSCLOG's `ENL_SITE`; DEVELOPMENT-RULES § Enlarge's
  dice. Seen in DOSBox: three hits by an Enlarged gladiator. Tests: `test_enlarge_dice`,
  `test_enlarge_dice_only`.)
- **CON as in AD&D:** the game gave a member with CON 20 or more a hit point every 300 seconds at
  any CON. Now the Player's Handbook's rate, (26 − CON) × 600 seconds a hit point, the remainder
  kept. A dwarf's or halfling's poison save gets no CON adjustment on top of its racial bonus. (CON
  as in AD&D, on. `RULE_CON`, `REGEN_SITE`, `CON_SAVE`; DEVELOPMENT-RULES § CON as in AD&D. Seen
  in DOSBox: Gerakis at CON 22. Tests: `test_regeneration`, `test_dwarves_poison_saves`,
  `test_modifiers_by_damage_kind_and_con`.)
- **The weapon specs are packed, making room for a character's age** in the sheet's last unused
  byte. A sheet keeps the old layout until its specs are written, and every reader takes both, so
  older saves and roster characters need no conversion. (`SPEC_PACKED`, `SHEET_AGE`,
  `game.spec_kinds`. Seen in DOSBox: both layouts read alike, through a save and load. Tests:
  `test_specslots`, `test_spec_layouts`, `test_specs_packed`.)

**Fixed** (from a code audit of this pull request and the Loader)
- **A new character could keep the last one's age:** DONE cleared the specs but not the age. (Test:
  `test_spec_layouts`.)
- **Haste rolled again after a reload:** the same party loaded again counts as a load now.
- Smaller: Enlarge's dice kept for a melee hit only; a score past 25 not cut by a +1, nor one under
  3 by a −1; a thri-kreen made young "no longer venerable"; no system shock for a creature with no
  scores; a CON past 25 reads no table; the game's Enlarge rounds toward 0 in the dice log; the
  patch notes' page no longer hangs on a "> " line; settings.json with a byte-order mark is read;
  the recompiled program's ordinary exit isn't "cut off"; more errors caught (a short GFF, the
  age, the named saves' folder, Restore Youth's icon). (Tests: `test_settings_with_a_bom`,
  `test_recompiled_exit_is_not_cut_off`, `test_a_plain_quote_is_text`,
  `test_scores_never_cut_the_wrong_way`, `test_every_rule_has_its_box`.)

**Docs**
- A review of every document for the new rules: the patch notes, FEATURES (the whole system shock
  table), the guide, the README and DEVELOPMENT's memory figures. Screenshots retaken: the ten
  priest spells, the inventory panels, the default party's inventory, the Options tab.

## Pull request #80 ([merged 2026-10-30](https://github.com/daaki85/darksun-obsidian-edition/pull/80))

Obsidian Edition 2.12.5 ([release notes](release-notes/v2.12.5.md)).

**New**
- **The Effects screen names Enlarge's damage:** ENLARGED (+90% DAMAGE), 10% a level of its
  caster. The inventory's DAM lines have no room for it. The game lets only one Enlarge on a
  creature. (`GameData.enlarge_level`, `STATS_ENLARGE`, DSCLOG's `EF_CHARGES`. Seen in DOSBox:
  Cermak's Enlarge on Gerakis. Test: `test_enlarge_level`.)
- **The Effects screen names the armour spells' AC:** BARKSKIN (AC 3), FLESH ARMOR (AC 8),
  MAGICAL VESTMENTS (AC 3), from the effect's level as the game has it (a psionic power's is the
  psionicist level). (`GameData.armour_spells_ac`, `GameData.effect_level`. Seen in DOSBox on
  K'ratchek and Cermak. Test: `test_armour_spells_ac`.)

**Fixed**
- **Whirlwind's swept creatures lose their next turn, and it strikes once a round:** a swept
  creature still took the turn that swept it, and a turn lost was a round of 2d8 spared. Now it
  strikes everyone in it at the start of each round, before anyone acts, and those who fail lose
  that round's turn. As it is cast, one swept that has yet to act loses that turn. (`WW_PASS`,
  `WW_GATE`, `SWEPT_NOW`; DEVELOPMENT-CONTENT § The game's spells. Found and seen in DOSBox:
  K'ratchek's Whirlwind on the arena's sligs.)

**Docs**
- A review for 2.12.5: Whirlwind's timing, and the Effects screen's Enlarge and armour lines.
  Links, anchors and pictures checked; `whirlwind.gif` still right.

**Dev**
- `test_to_hit_effects`: THAC0 with each effect the game's attack counts and none from another
  creature's.

## Pull request #79 ([merged 2026-10-29](https://github.com/daaki85/darksun-obsidian-edition/pull/79))

Obsidian Edition 2.12.4 ([release notes](release-notes/v2.12.4.md)): Dark Sun Recompiled, from pull
request #78, in a release.

## Pull request #78 ([merged 2026-10-29](https://github.com/daaki85/darksun-obsidian-edition/pull/78))

**New**
- **The Loader reads the game when it runs as Dark Sun Recompiled**
  ([its page](https://github.com/daaki85/darksun-recompiled); a `dsun` process; its memory found
  by the BIOS date, or by the mark `DARKSUN-RECOMPILED`).
- **The Loader can start that program instead of DOSBox:** `dsloader launch --recompiled <path to
  dsun.exe>` remembers it (`--dosbox` goes back), and `launch`, `play` and **Start the game** run
  it with the game's folder and the mod's `dos` folder. (README, "Other ways to start".)

**Fixed** (before release: a review after main, with 2.12.2, was merged in)
- The game's own DOS `DSUN.EXE` was taken for the program on Windows when the mod was unzipped in
  the game's folder. A program found or named must be a Windows PE or an ELF.
  (`launch.native_program`. Test: `test_the_games_dos_program_is_not_it`.)
- Which one runs is said as the game starts, in the dice log, and the closing line goes by what
  was started, not the settings. (`launch.started_line`, `launch.STARTED`. Test:
  `test_started_and_closed_lines`.)
- The memory search's chunks overlap by the longest mark, so the mark is found across two. (Test:
  `test_recompiled_mark_across_two_chunks`.)
- `--recompiled` and `--dosbox` save with `launch.update_settings`, so a settings file locked for a
  moment is never saved over with only that change. The test's stand-in programs are Windows
  programs.

## Pull request #76 ([merged 2026-10-29](https://github.com/daaki85/darksun-obsidian-edition/pull/76))

Obsidian Edition 2.12.3 ([release notes](release-notes/v2.12.3.md)). Pull request #77 added this heading.

**Fixed: DSCLOG** (from a code audit, and Haste and Slow)
- **Haste and Slow show in the attacks a round:** a fight doubles a hasted character's attacks and
  halves a slowed one's, but neither the DAM lines nor the Characters tab did. The inventory's line
  also showed one half-attack as one a round; a slowed character's reads `0.5x1D8+6` now.
  (Whatever the rules. `GameData.weapon_hits`, DSCLOG's `SPEED_HALVES`, `gamepatch` `dam_half`.
  Seen in DOSBox: Gerakis hasted 5 attacks a turn, K'ratchek 10. Tests: `test_hasted_and_slowed`,
  `test_dam_half`.)
- **View Character's damage matches the fight's:** it left out a non-magical weapon's penalty for a
  weaker material (2 less in wood, 1 in bone, stone or obsidian). The dice log's damage line names
  it (`-1 bone`). (`VIEW_MATERIAL`, `game.MATERIAL_DAMAGE`. Found in DOSBox with Cilla's bone long
  sword. Tests: `test_view_dam_weak_material`, `test_weapon_damage_weak_material`.)

**Fixed: the Loader**
- **The arena's Ring +1 shimmers as soon as it is found:** it got its own picture a pass later, and
  an inventory opened between kept the plain ring's. Every item the Loader makes now gets its own
  picture as it is made. (`icons.fit`, `icons.COPY_OPEN`. Test: `test_its_own_icon_at_once`.)
- **K'ratchek's second chatkcha throw a round shows with weapon specialization on** on the
  Characters tab. (Test: `test_kratcheks_chatkcha_with_specialization`.)
- **The no-window Play mode carries on after an error,** as the window has since 2.12.1, and DOSBox
  closing mid-read counts as a disconnect. Other errors go to `play.log` once each.
- **settings.json is never replaced by a single change:** a failed read (a Windows lock from an
  antivirus or a backup) gave empty settings, and a save then lost every option. Such reads now
  retry and then raise, and the Options tab says if a save can't be made. (Test:
  `test_a_locked_settings_file_is_never_saved_over`.)
- **A roll half seen no longer spoils the next:** dice collected when the rest was missed are
  dropped. (`_forget_partial_rolls`. Test: `test_half_seen_rolls_dropped_when_rolls_are_missed`.)
- **An error after a pass's rolls keeps those rolls,** with one line in the dice log once a kind,
  and the item lists' gate is released whatever happens. (`_after_rolls`. Test:
  `test_rolls_kept_when_a_later_step_fails`.)
- **The arena's Ring +1 never loses an item record:** the backpack's list is checked first. (Test:
  `test_no_list_keeps_the_record_free`.)
- Smaller: the dialogue pane stays at 3,000 lines and a portrait shown many times is one image;
  the game folder is kept as a full path.

**Docs**
- A review for 2.12.3: weaker materials' penalties in the guide, Haste and Slow in FEATURES, the
  backstab example's `-1 bone`, and `docs/dicelog.png` retaken (K'ratchek's chatkcha at 5/2).
  Links, anchors and pictures checked.
- **A thri-kreen Mind Warrior who presses EXIT on the weapon window gets the chatkcha;** KITS.md
  said the club. (Test: `test_mind_warrior_exit`.)

## Pull request #75 ([merged 2026-10-29](https://github.com/daaki85/darksun-obsidian-edition/pull/75))

Obsidian Edition 2.12.2 ([release notes](release-notes/v2.12.2.md)).

**Changed**
- **A thri-kreen Mind Warrior may take the chatkcha as its weapon spec,** as well as its class's
  melee ones: 3/2 throws a round, 2 from a warrior class's 7th level. (Weapon specialization.
  `restrict.allowed_kinds`, DSCLOG's `KINDS_ALLOWED`. Test: `KindsAllowedTests`.)

**Fixed: DSCLOG**
- **The in-game combat log no longer flickers in a fight:** many drawings go to the game's second
  screen and are then flipped, and the panel was only on the first. DSCLOG now puts it on the
  screen about to be shown. (`FLIP_PANEL`, `FLIP_SITE`, `gamepatch` `panel_flip`;
  DEVELOPMENT-SCREENS § The combat log in the game. Seen in DOSBox: 40 seconds of an arena fight
  at 43 frames a second, no frame without the panel but under a game window. Test:
  `test_panel_flip`.)
- **A fight runs as fast with the combat log up as without it:** a rectangle drawn over the panel
  was drawn in parts, each its own flip waiting for the monitor, so a monster's turn took a sixth
  longer (1.03 seconds against 0.89). It is drawn whole now. (Seen in DOSBox: 0.95 seconds with the
  panel against 0.83 without, within how much turns vary.)

**Fixed: the Loader**
- **Shillelagh and Spiritual Hammer shimmer on the party's figures,** as the Flame Blade does,
  drawn whole in the game's animated colours. (`spritegear.SPELL_WEAPONS`. Seen in DOSBox. Tests:
  `test_spell_weapons`, `test_named_weapons`.)
- **A new Poisoner with the short sword as its weapon spec starts with a short sword in each
  hand,** not two daggers. One made before, still New, has both made short swords. (Tests:
  `test_poisoner_daggers`, `test_poisoner_spec_changed`.)

**Docs**
- **Three animated pictures, recorded in DOSBox:** `docs/combat-log-live.gif` in the Loader README,
  `docs/whirlwind.gif` anew in FEATURES and `docs/magic-glint.gif` under What the party wears,
  grabbed at about 48 frames a second and scaled whole.
- A review for 2.12.2: the patch notes' line on magic gear's glow, and the guide's attacks-a-round
  table gains a thri-kreen Mind Warrior's chatkcha. Links, anchors and pictures checked.

## Pull request #74 ([merged 2026-10-27](https://github.com/daaki85/darksun-obsidian-edition/pull/74))

Obsidian Edition 2.12.1 ([release notes](release-notes/v2.12.1.md)).

**Fixed: the Loader** (from an outside audit of 2.12.0)
- **"In a fight" means a fight again.** The Loader read only the game's `IN_COMBAT`, which stays up
  while the party walks spread out, and since 2.12.0 spreads the party after every load and fight,
  it took much of ordinary walking for a fight. Stuck walkers weren't set going again, the Battle
  Dancer's dances and Wild Fighting weren't ended with the fight, defilers were rolled for scrolls
  outside fights, and the combat log's fight state, Tab targeting and an item report's "In a fight"
  went wrong. It now also asks the game's own fight test (the fight state's +19h, as stealth already
  did). (`GameData.in_combat`, `stuckwalk`. Test: `InCombatTests.test_spread_out_isnt_a_fight`.)
- **Settings never lost.** The settings are written to a temporary file and put in place (retried a
  moment on Windows), so a read never sees a half-written file. One that can't be read is set aside
  as `settings.json.bad`, not saved over with only the keys a caller had (the combat log panel's
  level could wipe every option and the game folder). The window and the thread reading the game no
  longer lose each other's changes: each read-modify-write is one step. (`save_settings`,
  `SETTINGS_LOCK`, `update_settings`. Test:
  `test_settings_saved_whole_and_never_over_an_unreadable_file`.)
- **The party table and the dice log keep going** after an error they didn't expect. Both refresh
  loops schedule the next pass whatever happens, and say the error once in the dice log (`Loader
  error in ...`, with the file and line) instead of stopping for the rest of the session. (`_tick`,
  `_dice_tick`.)
- **The combat log's header shows the arena count between fights again.** In the slave pens and the
  arena it had shown the round (the fight above), and where the game's numbers weren't in memory
  (most of the time outside a script's run) it showed nothing. The Loader keeps the count it last
  read, and says `Arena fights: ?` until it has read one. (`combatlog.Panel.update`. Seen in DOSBox:
  `Arena fights: 1` in the pens, the party spread out. Tests: `test_arena_count_in_the_header`,
  `test_arena_count_remembered_for_the_header`.)
- **Defilers' scrolls in every fight.** The rolls were kept for the session by area, slot and name,
  so a later fight's defiler in the same place under the same name (the arena's) got none until a
  game was loaded. They are forgotten as each fight ends. (Test: `test_again_in_the_next_fight`.)
- **No spell arrows in armour:** a Spellarcher in armour casts nothing, and now weaves no arrows
  either. (`restrict.no_spells`. Test: `test_make_in_armour`.)
- Smaller: DOSBox is never left paused (the item gate resumes it if the look after pausing fails);
  DOSBox's process handle is closed on a disconnect, a reconnect and a failed try, and the mouse
  wheel's hook comes off when its dice log closes, where each reconnect added another (`_located`,
  `_drop_guest`, `WheelHook.stop`); the combat log's short attack line for an attack that hits on
  anything but a 1, which showed the long line (test `test_attack_that_hits_on_anything_but_a_1`);
  Dispel Magic's caster level for the 6th-level priest spells (202-210), whose spheres it gave none
  (`effect_caster_level`, `PRIEST6_MASKS`).

**Docs**
- **Psionicists' and thieves' weapons and shields,** checked against the game's item lists and
  `restrict.allowed` for each mix of classes (a human's save holds only its present class, so the
  game's own check sees that one). A psionicist alone: daggers, bone and obsidian short swords,
  clubs, chatkchas and bows, and no shield (the rule takes away the axes, picks, gythka and long
  swords the lists allow). With another class, also the maces, metal short sword and slings that
  class's lists allow, and a leather shield with a fighter, gladiator, ranger or cleric class. A
  thief of any kind: leather shields only, and a multiclass one only with one of those classes. The
  guide's and FEATURES' tables and the guide's psionicist section say so (#71's review had taken
  maces and slings from every psionicist, and both tables gave a psionicist alone a leather shield).
- **Documentation review** (the audit's remaining documentation findings, each checked against the
  code): the front page and the Loader README say the patched game writes page 1's saves and every
  character too, and that a save with the new items wants the Loader; "nearly every" rule change has
  a switch (not the keys or the game's fixed bugs); the Loader README lists `dosbox_dicelog.conf`
  and the Memory tools' layout and search files; FEATURES says its bold switch names are short forms
  of the Options tab's sentences, lists all five thieving switches, gives the thief table's cap (95)
  beside its 99s (the guide too), says which items Alagorn has no story for and when a defiler is
  rolled for; the guide's Options table gains Wake of the Ravager and says kits and starting gear go
  to new characters; KITS: a Twin-blade can't use a bow or the staff sling; DEVELOPMENT:
  `--window-scale` 1 to 4, and a line on each module the sections don't come back to; the combat
  log's HANDOFF no longer points at a section that's gone; the README's level-cap range and Linux
  line made exact (Windows only for the `.bat` files and Start the game; no macOS). Reports now list
  the combat log's level with the other switches (`launch.SWITCH_DEFAULTS`).
- Smaller: the Loader README has three built files, not one, what a report holds, and to read one
  before posting it; FEATURES' Kalzith caption no longer claims a quarter off at CHA 20 (15%); KITS:
  no spell arrows in armour; DEVELOPMENT's party-in-view and camera notes say `IN_COMBAT` is also
  set while the party is spread out; the patch notes put the half-giant and thri-kreen lines under a
  Races heading; the 2.12.1 notes and the front page lead with the fight fix; the Loader README says
  the panel's round once. Screenshots checked: none out of date.

## Pull request #73 ([merged 2026-10-27](https://github.com/daaki85/darksun-obsidian-edition/pull/73))

**Release**
- **Obsidian Edition 2.12.0**: the version is 2.12.0, with its notes in `release-notes/v2.12.0.md`,
  for #70 to #72.

## Pull request #72 ([merged 2026-10-27](https://github.com/daaki85/darksun-obsidian-edition/pull/72))

**Docs**
- **ITEMS' Every mundane armour piece gives each piece's AC:** how many points it takes off AC 10,
  read from the game's item types (the byte that gives plate's 3, 2 and 2 and the shields' 1); helms
  0, or 1 with Helms give AC 1.
- Small pass after the review: the guide's "Making a party" points to KITS' Choosing a kit instead
  of repeating it; its Starting gear links KITS' for the kits' weapons; the Shinobi's Effects screen
  picture is in KITS only; each class's dual-class line links the kits that rule a change out. KITS:
  a shorter introduction, no quoted Loader strings in The kits in play and Changing class.

## Pull request #71 ([merged 2026-10-27](https://github.com/daaki85/darksun-obsidian-edition/pull/71))

DSCLOG's image 61,040 bytes (about 4.4 KB of the helper's room spare).

**New**
- **U and I close their screens again,** as M does the overhead map. U on the inventory or I on USE
  still switches screens (the game's), the other key then closing it. The game reads a key with a
  peek and then the read, so the key is kept only on the read: kept on the peek, I on USE switched
  and was then read as Escape. (DSCLOG's `MAP_KEY`, `OVERHEAD`, `MK_READ`. Seen in DOSBox: U, I and
  M each opening and closing their screens, U and I switching between USE and the inventory.)
- **The whole party in view** as a game starts or loads and after each fight, as the game's 5 does;
  6 still gathers it. DSCLOG calls the game's own spreading routine on the map, out of a fight,
  after a load or a fight's end (not after 6). A 5 put in the BIOS's keyboard buffer was tried first
  and never read, as the game reads keys only in its keyboard interrupt. (Options: "The whole party
  in view", on; `party_spread`. `gamepatch.PARTY_SPREAD`, DSCLOG's `SPREAD_LOAD`, `SPREAD_GATHER`,
  `SPREAD_TICK`. Seen in DOSBox: the "Kalzith test" save loading with the whole party in view, a new
  game's opening fight ending so, 6 gathering it and it staying gathered. Test:
  `test_party_spread`.)

**Fixed**
- **No "(15 CHARGES)" on a magic item's power on the Effects screen** (Shadowseeker's Detect
  Invisibility). The game adds an item's power as it does a permanent effect, leaving a stray value
  in its record's charges byte, and charges showed unless the spell's own time was permanent. They
  show now only for a spell lasting a number of uses or a timed effect, as Armor's. The same rule
  gives the dice log's and the Characters tab's effects. (DSCLOG's `EF_CHARGES`, `NS_CHARGES`;
  `game.effects_left`. Tests: `test_item_power_has_no_charges`, `test_time_and_charges`.)
- **Two Whirlwinds on the map both turn.** DSCLOG kept one funnel, so with two each one drawn
  replaced the other and only the last drawn turned. Each Whirlwind has its own entry now, up to
  four, emptied at each round's start and each cast. (`WT_TABLE`, `WHIRL_PICK`, `WHIRL_TICK`,
  `WHIRL_CLEAR`. Seen in DOSBox: two Whirlwinds in Scar's fight, both funnels changing in each of 9
  frames in a row.)
- **Restore defaults keeps the combat log on** (the Loader set it off).

**Docs**
- The new work in FEATURES (Controls: M, U and I; The whole party in view), the guide's Controls and
  Effects screen rows, PATCH-NOTES, the Loader README's summary and Effects screen, and DEVELOPMENT
  (M, U and I; the whole party in view; charges on the Effects screen; Whirlwind's funnels; the
  helper's room).
- **Full documentation review** (with reviewers per document group). PATCH-NOTES: a stray
  parenthesis, the two game-speed lines merged, the party-in-view line's switch, four more kit
  changes. Root README: name history dropped, a note on what is new since 2.11.0. Loader README:
  Fastest "nearly every frame", GOG's 7,000 cycles, the jerky-walking text, the Controls and Game
  speed summaries, the defaults sentence. FEATURES: M, U and I simpler, Whirlwind's two funnels,
  item powers' charges, the old Healer's cosmos spells (moved from KITS). DEVELOPMENT: stale names
  (`PP_EXTRA_DRAW`, no `WP_TWO`), history trimmed, two missing contents entries. The guide: the
  whole party in view in the Options table, psionicist weapons as the game's lists allow, Gythka +2
  and Kreenfang marked as the mod's, no place name in the Poisoner's text, multiclass kits in the
  Kits intro, Magic's "Effects" renamed "Status effects". KITS: the Loader's once-a-second check and
  version history out. No helm has Gaze Reflection, so the item-power example is Shadowseeker's
  alone. Screenshots checked: `options.png` opens only sections that have not changed.
- **Doc review, part 3.** The guide: Quality of life's running-the-game table and Loader-window list
  cut to two paragraphs linking the README; the New items weapon table loses its "who can wield it"
  column (each class's list says that); the Spellarcher's arrows added to Other magic items; casting
  when hit explained once, under Initiative, and linked from the preserver, Worth knowing and KITS.
  ITEMS: **Every mundane armour piece**, a new table of plain armour and shields with who sells and
  carries each (read from the game's data, as the weapon table).

## Pull request #70 ([merged 2026-10-27](https://github.com/daaki85/darksun-obsidian-edition/pull/70))

DSCLOG's image 60,528 bytes (4.9 KB of the helper's room spare).

**New**
- **The whole party walks at full speed on the map,** shadows and dust on, at the default 20,000
  cycles (in the slave pens 249 to 278 pixels a second, where it was 152 to 175; the leader alone
  about 220 to 260). When a frame would be drawn late the next one isn't drawn: the game's step for
  everything still runs, and the frame after draws what moved in both. DSCLOG keeps a schedule of 70
  frames a second on the game's clock, in place of the map frame's two far calls; fights draw every
  frame. An earlier try that caught up only figures' animation steps did nothing, as the "think"
  that starts a figure on its next square runs once a frame. (Options, under Game speed: "Walking at
  full speed on the map", on, from the next start; `steady_pace`. `gamepatch.STEADY_PACE`, DSCLOG's
  `PROBE_PACE_PASS`, `PROBE_PACE_DRAW`, `FAR_PACE`; DEVELOPMENT-SCREENS § Game speed. Seen in
  DOSBox: walking, two arena fights with no frame skipped, the view scrolling with frames skipped in
  the arena and in the pens at 6,700 cycles, and the arena-to-pens change, each followed by a full
  redraw that matched the screen but for braziers and figures mid-step. Tests: `SteadyPaceTests`,
  `test_steady_pace`.)

**Docs**
- Steady pace in FEATURES' and DEVELOPMENT's Game speed, the requirements table's Fastest, the
  guide's Game speed and Options rows, and the patch notes. FEATURES' Game speed has
  `steady-pace.gif`, the whole party walking in the slave pens with steady pace off and on side by
  side (recorded at 70 frames a second, shown at half speed).
- **FEATURES' pictures shown a second, measured** by counting the game's page flips while the whole
  party walks in the slave pens: about 37 with steady pace off, about 27 with it on (it said about
  40). DEVELOPMENT says how to count them.
- Doc review: the patch notes' two game speed lines made one (the old one gave the party's walking
  to the cycles setting), and four "fixes" of the mod's own bugs taken out of them (shadows lost in
  big fights, figures vanishing, the Weapon Merchant and Jark, the spell arrows' level: the
  Spellarcher's line says it); FEATURES' bug table gains "Out of memory in OEOpenGraph" and Slay
  Living's description; the guide's backstab (it said STR's bonus is multiplied, the game's own
  rule) and its hit-die kits (two, not three); the gladiator's AC line as the game's own;
  HOW-THE-GAME-WORKS gains "How fast the party walks", linked from FEATURES' Game speed;
  DEVELOPMENT's room in the helper and memory map brought up to date; ITEMS' acid table without
  Dunesong (bows are never at risk); the README's feature list and troubleshooting mention steady
  pace; Jark is in Kel's caravan (#64's entry said Tyr).

## Pull request #69 ([merged 2026-10-26](https://github.com/daaki85/darksun-obsidian-edition/pull/69))

**Release**
- **Obsidian Edition 2.11.0**: the version is 2.11.0, with its notes in `release-notes/v2.11.0.md`,
  for #68.

## Pull request #68 ([merged 2026-10-26](https://github.com/daaki85/darksun-obsidian-edition/pull/68))

**Changed** (kit balance)
- **Arcanist** keeps two preserver spells a turn but loses its spell slot more at each level; the
  **Scholar** has it now. (`kits.slots`, DSCLOG's `PROBE_SLOTS`.)
- **Mind Warrior:** the psionicist's d6 hit die, not a d8; its tenth fewer PSP stays.
  (`kits.hit_die`, `PROBE_HIT_DIE`, `PROBE_CR_DIE`.)
- **Rescuer:** its cures heal 1 more a die anywhere, not only under the open sky, and it has 2 more
  Move in a fight. It may no longer hold a shield (a new one's starting shield is left behind).
  (`KIT_MOVE`, `KIT_FORBIDS`, `kits.forbids`.)
- **Wilderness Avenger:** +1 to hit and damage against anything, not only undead. Its cost, a druid
  slot fewer at each level, became light armour only for a while, which cost a druid nothing; it is
  now **no healing spells**. Cure Light, Serious and Critical Wounds, Blood Flow, Heal and Water of
  Life are kept from it as it is made, in the routine giving a priest its spheres' spells and for
  the 6th-level two (a level up marks no priest spells), and one in an older save loses them when it
  is loaded. In return its Cause Light, Serious and Critical Wounds do 1 more a die. (`KIT_EXTRA`,
  `AV_HEAL`, `AV_KNOW`, `AV_GRANT`, `NS_PRIEST_KNOWS`, `kits.avenger_heals`, `AV_CAUSE`, the dice
  log's `_harm_bonus`; `LIGHT_KITS` and `KIT_LIGHT` dropped. Seen in DOSBox: a new Avenger with no
  cures known and the causes known, one through a level up given no cures, and its Cause Wounds'
  extra die.)
- **Assassin:** a backstab's multiplier one more, x3 to x6. (`STAB_TIMES`, `kits.backstab_times`.
  Seen in DOSBox: x5 at 9th level.)
- **Poisoner:** every melee weapon hit poisons, not a shot or a throw, the target's save as before;
  no −1 to hit; its weapon spec the dagger or the short sword only. The poison works only on damage
  with no spell or power behind it, as the poison's own damage comes back through the same routine
  and, once a fight no longer stopped it, poisoned again and again. (`KIT_SHOT`, `PROBE_ATTACKS`,
  `PROBE_POISON`, `KIT_POISON_KINDS`, `kits.POISONER_KINDS`. Seen in DOSBox: hits, one save each.)
- **Healer:** no ranger of air, earth or fire, either way of DUAL (the game already bars a cleric
  from becoming a cleric or druid, and a druid a cleric). After DUAL the sphere menu is WATER ONLY
  for a Healer, as the DUAL window keeps a ranger's row open while the water ranger is allowed.
  (`DUAL_BANS`, `DUAL_SPHERES`, `PROBE_SPHERE`. Seen in DOSBox: DUAL both ways, and which classes
  the game itself bars.)
- **Spellarcher:** spell arrows only into an empty quiver (else nothing is made and no slot used),
  and kept there as a Flame Blade is kept in the hand. The drop at the party's feet is gone.
  (`PROBE_TAKE`, `QUIVER_KEPT`; `ARROWS_DROP`, `Attempt.drop` removed. Seen in DOSBox: all four
  cases. Tests: `QuiverTests`, and the kits' slots, move, to-hit, poison and kinds tests and the
  Rescuer's shield for the rest.)

**Docs**
- Doc review: the dice log's hit-die line names the Battle Mage and Arcanist (the Mind Warrior has
  the psionicist's die now), and the guide's hit points list them; the item report's example names
  Inixhide as the log does; the guide's Spellarcher entry is flavour and a link, as the other kits'
  are; the patch notes' new spells by level, and Kalzith's scrolls said once; a repeated clause gone
  from the Military Scout's row; long lines wrapped. Screenshots checked: none out of date.

## Pull request #67 ([merged 2026-10-26](https://github.com/daaki85/darksun-obsidian-edition/pull/67))

**Release**
- **Obsidian Edition 2.10.0**: the version is 2.10.0, with its notes in `release-notes/v2.10.0.md`,
  for this pull request and #64 to #66.

## Pull request #66 ([merged 2026-10-26](https://github.com/daaki85/darksun-obsidian-edition/pull/66))

**Docs**
- The patch notes no longer say a save already in Teaquetzl stays without the Weapon Merchant (the
  user's save has him); the fix is under Bug Fixes instead.

## Pull request #65 ([merged 2026-10-26](https://github.com/daaki85/darksun-obsidian-edition/pull/65))

**Fixed**
- **Dunesong counts at the Bowyer's archery target.** Script 178 counted the bows in hand by their
  objects, the game's three. A jump to code at the script's end now counts Dunesong as Phrain's Bow
  is counted, and the rest of the jumped-over command is a filler command, so the script still reads
  command by command and nothing moves (the roll is still where the dice log looks).
  (`bowyer.with_dunesong`; DEVELOPMENT-SCREENS § The Bowyer's archery target. Seen in DOSBox: a
  centre shot with Dunesong from 15 squares, and the Bowyer's arrows.)

**Docs**
- Dunesong's line in the patch notes is its row in the Items table (no second bullet under World),
  and FEATURES' New items says it counts at the Bowyer's target, linking to the target's rules.
- From a review of the docs: the front page's first caption describes its picture (round 7,
  K'ratchek's turn, a Slig's hits on Cermak); DEVELOPMENT says "a few hundred" of the game's
  changes, not a count that goes stale; #64, #63 and #61 have their merge dates; the patch notes say
  they follow the repository (a change since the current version is in them before its release); the
  front page's "What's new" has the latest release only; and the tests workflow runs when only
  `CHANGELOG.md` or `release-notes/` change, as the link tests read them.
- `creation-store-recall.png` retaken: the creation screen as it is now, KITS where it showed the
  WEAPON SPEC label the mod no longer draws (the spec is picked after DONE).

## Pull request #64 ([merged 2026-10-26](https://github.com/daaki85/darksun-obsidian-edition/pull/64))

**New**
- **The scripts' own ability checks in the dice log.** 13 conditions compare the scripts' random
  command with an ability of the character acting instead of using the ability check command:
  Chahl's CHA (181), the chains' STR (76), secret doors' INT - 10 (69)... The Loader finds them in
  its GPLDATA.GFF and evaluates each with the roll and the score of whoever's turn it is: `Daaki CHA
  check: 0-19 = 15, always made (CHA 20) -> success`. (`scriptchecks.py`, `_script_check`;
  DEVELOPMENT-SCREENS § Ability checks in the scripts' conditions.)
- **Nineteen of the game's magic items shine** in their icons, as the Parting Staff's gem does: the
  Chameleon Gloves, the Hornblade, Cahulaks +1, Dag's Dagger, the Terror Blade, Blackmace, the
  Shimmer, Drake and Silk Armor, Tanelyv's and Grey's arms and legs, the Living Cloak, the Golden
  Torque, Light of Dawn, El's Ring and the Orb of Knowledge. Their metal, gems or leather take the
  water's or the fire's cycling colours, every other pixel (a leaf's greens for the silk and the
  cloak). Cahulaks +1, Light of Dawn and El's Ring shared their icon with plain items, so they get
  pictures of their own (BMP 2653-2655). (`icons.SHINE`.)
- **The Bowyer's archery target in the dice log** (script 178): each shot's roll, what it needed
  (DEX - distance / 2), the distances from the target and the Bowyer (the game's distance command
  ported) and the result: a miss, a ring, the centre, and whether it earns the arrows. (`bowyer.py`,
  `bowyer.distance`, `GameData.thing_square`, `things_of`; DEVELOPMENT-SCREENS § The Bowyer's
  archery target.)

**Fixed**
- **The Weapon Merchant was missing from Teaquetzl's market** (since 1.2.0), and Jark from Kel's
  caravan. The game's routine reading an object's records keeps them in a table of 80 and gives up
  on an object with more, and the person's map entry was then freed: the merchant had 89 records
  with the Loader's 11 weapons, Jark 95 (the game's largest has 74). The table has room for 120 now.
  A save already in the village has him too (checked in the user's save). (`gamepatch`'s
  `records_*`. Test: `test_records_fit` keeps every object the Loader adds under it.)

**Docs**
- **Documentation review.** FEATURES has a section on the magic items' icons (and its Graphics intro
  and contents say so), DEVELOPMENT how `icons.SHINE` works and its three own pictures,
  HOW-THE-GAME-WORKS the Bowyer's archery target (the three bows its script names: not the Loader's
  Dunesong, as ITEMS now says), the Loader README's summary the gear's glint and the icons' shine;
  the patch notes' long dice-log line is three.

## Pull request #63 ([merged 2026-10-26](https://github.com/daaki85/darksun-obsidian-edition/pull/63))

**Release**
- **Obsidian Edition 2.9.0**: the version is 2.9.0, with its notes in `release-notes/v2.9.0.md`, for
  this pull request and #62.

## Pull request #62 ([merged 2026-10-26](https://github.com/daaki85/darksun-obsidian-edition/pull/62))

DSCLOG's resident part 56,496 bytes (7.1 KB of its 64 KB segment spare).

**New**
- **Charges left, in the dice log and on the Effects screen.** Each charge used says how many are
  left (`Improved AC on Slig: one charge used, 7 left`, "none left: it ends" for the last). The
  charge routine's 2d4, a bare "Dice: 2d4" line, is told by its arguments. On the Effects screen the
  name under the pointer says them too, for any effect with charges: IMPROVED AC (10 CHARGES),
  MIRROR IMAGES (3 CHARGES), REFLECTED IMAGE (2 CHARGES); not for a permanent effect.
  (`count_charges`, `_overlay_charge`; DSCLOG's `EF_CHARGES`, `EF_TEXT`, `REFLECT_ENTRY`,
  `ns_reflect_entry`.)
- **A charge used floats over its creature,** as "Miss" does: "Armor: 7 left", "Reflected Image: 2
  left", "Armor ends", in light blue, from each charge line of the dice log. The image-lost line
  says what is left too. These stay 3 seconds, and a "Miss" or a spell's name doesn't take their
  slot. (`labels.CHARGE_INK`, `_charge_spells`, `CHARGE_FOR`, `priority`.)
- **Up to four floating labels at once** (were two). (`LBL_SLOTS`, `labels.SLOTS`.)
- **M opens the overhead map,** and M again closes it. (DSCLOG's `MAP_KEY`, `OVERHEAD`.)
- **A Shinobi's read languages on the Effects screen,** under its kit: `READ LANG. 40%`.
  (`RL_LINE_OF`, from the Loader's `READ_LANG`.)
- **Scar's henchmen carry bone axes,** dropped when they die. (`worldgear.GIFTS`, object 229.)
- **The Parting Staff shines** as the game's magic weapons do: its gem's blues in the water's
  cycling colours. (`icons.SHINE`, its own icon, picture 2157.)
- **A Battle Dancer can't use a shield,** as it already fought with long swords and bows only.
  (`KIT_FORBIDS`, `kits.forbids`.)
- **A scroll's answer on the inventory screen.** What the item box says (YOU LEARN THE SPELL, YOU
  ALREADY KNOW THIS SPELL, YOU CAN NOT READ THE SCROLL, THAT IS NOT A SHINOBI SPELL, CANNOT LEARN
  FROM THIS ITEM, the tome's) was never seen: the game writes it to the line under the paper doll
  while the box runs, and nothing written then reaches the screen. DSCLOG keeps the text and for 5
  seconds puts it on that line, and tells the game's mouse handler the pointer moved, so it shows
  with the mouse still; as the game's own messages there, it stays till the pointer is on something
  else. (`BOX_SAID`, `LINE_SAID`, `LINE_CLEARED`, `BOX_NUDGE`.)

**Changed**
- **A backstab's dice log line shows the sum:** `+2 backstab (the dice 1 x3 = 3)`, not `(the dice
  x3)`. The die's 1 is already in the line, so the backstab adds 2 more.
- **The helper's big buffers moved to the HMA:** the dice log's ring, the combat log panel's
  picture, the shadows' cache, the text buffer, the shadows' spans and the dust's last places
  (57,800 bytes), with A20 on, else a block of their own. Upper memory has about 57.8 KB free in one
  piece, from 0.5 KB. (DSCLOG's `FAR_INIT`, `FAR_SEG`; `textlog.TBUF_SEG`,
  `combatlog.TSR_PANEL_OFF`. Seen in DOSBox: the dice log, the text log, the panel, shadows, dust
  and the arena's fight, with and without `UMBPLUS.COM`.)

**Fixed**
- **A Shinobi couldn't learn from a scroll:** clicking the spell's picture in the scroll's box did
  nothing. The game makes the picture a button only for a class the item type allows, and the scroll
  type allows wizards only. (`SCROLL_USE` passes a scroll for a Shinobi.)
- **Spells cast by weapons were at caster level 6** whoever struck. A Spellarcher's spell arrows now
  go at the archer's preserver level (a 2nd-level archer's Shocking Grasp did 1d8+6); a weapon's own
  spell stays at 6. (`ARROW_LEVEL`.)
- **A backstab multiplied the round's second attack too** (an off-hand one after a miss): the game
  multiplies while fewer than two attacks are made. With the dice-only rule, only the first.
- **Immunity in the dice log.** The HP line matched hits to the HP lost from the first, so a hit the
  creature was immune to (a slime and a club) was counted and the next one dropped. The hits that
  sum to the loss are taken, and each passed-over hit gets "takes none of the N damage: <reason>".
  (`_hits_matching`.)
- Smaller: "Bracers/Defense+4" ran past the item box (now `Bracers/Defns`); a preserver's scroll
  line in the dice log showed the last Shinobi's read-languages roll, left in the header
  (`INT_LEARN` clears `LEARN_READ` now); the cooked vulture used on a party member no longer says it
  is tough and bland (`vulture.use` removed; eating it is the game's, with the meal's rest from the
  Loader as before).

**Docs**
- The Loader README's In the game has a section for the Effects screen (kits, a Shinobi's read
  languages, charges under the pointer, the click fix) with `effects-charges.png`, and Names over
  figures a picture of a charge label beside a "Miss" (`floating-charges.png`). FEATURES gives M its
  own Controls section; the guide's screens table gains the scroll's answer.

## Pull request #61 ([merged 2026-10-25](https://github.com/daaki85/darksun-obsidian-edition/pull/61))

**Release**
- **Obsidian Edition 2.8.0**: the version is 2.8.0, with its notes in `release-notes/v2.8.0.md`, for
  this pull request and #60.

**New**
- **The glow in each item's own colour.** The game's palette cycles four runs on the map (1-5 green,
  6-10 violet, 11-15 the water's blue, 240-248 fire), the same in every area's palette but for a
  step.
- **A cloak from the front no longer looks held.** The cloak is fitted from the human woman's, which
  swings out to one side as she walks; on the elves and the half-elf man that showed as a dark panel
  by one hand.
- **The glow on every magic item a figure shows:** armour (in place of picking its light shades,
  which the human and half-elf women's dark clothes hadn't), bracers, cloaks, helms, boots and
  belts. After a magic piece is drawn, every fifth pixel of those it changed, on a diagonal, is
  marked in `GLINT` (every ninth on a piece as large as a cloak; at least every other on a small
  one). (`spritegear.sparkle`.)
- **The pointer at the desktop's speed in a window.** Captured, DOSBox 0.74 moves the driver's
  pointer a game pixel for each desktop pixel the mouse moves, three screen pixels in the usual
  window: too fast and coarse for placing items.
- **Magic weapons, shields and armour glow on figures:** a weapon or shield with a plus or a power,
  and magic armour (Kreenfang and the Flame Blade keep their own colours). (`sprites.worn`,
  `spritegear.MAGIC`, `MAGIC_ARMOUR`.)
- **Shadows kept for figures whose pictures the game lets go of.** In the arena's fight every figure
  but one had its picture out of the game's cache as the floor was drawn, so no shadow was drawn
  (`SHADOW_OF` won't load one mid-drawing).
- **The game's music buffer in upper memory: 12 KB more of the 640 KB.** A research build of the
  helper logged the far heap's calls: 134 KB of it is taken before the main menu and kept, never
  freed or resized through a load, an area change and a fight (music 12,001 bytes, sound effects
  24,001, tables).
- **28 KB more upper memory.** DOSBox 0.74 starts its upper memory block at D000h, but C800h-CFFFh
  is RAM too, and DOSBox's own tables use only its start.

**Changed**
- **Removed, to free the helper's memory: scrolling by holding the right button.** The right button
  goes straight to the game again; the wheel's drag stays. (`MOUSE_EVENT`; `SCROLL_RIGHT`,
  `DRAG_START` gone; `scrolling.DRAG_MIDDLE` the only bit.)
- **Removed: rings under all the enemies.** Only the enemy chosen with Tab gets one (or none), and
  an older `"rings": "all"` reads as the chosen one's. (`rings.ring_table`.)
- **Removed: the combat log strip below the map.** The panel over the map (L) is as it was.
  (`PROBE_STRIP`, `PROBE_PALETTE`, `PROBE_COLOURS`, `STRIP_*`, gamepatch's eight `STRIP` patches and
  `combatlog.STRIP` gone.)

**Fixed**
- **A shorter pause after picking up or putting down an item.** The pointer stood still 56-103 ms
  (85 on average, in the user's save, at 20,000 cycles) while the game redrew the inventory: its
  mouse handler only queues the moves, and the pointer is drawn again once the redraw is done.
- **A shorter wait for the Loader after picking up or putting down an item.** Each time an item
  moves on the inventory screen the helper has the game stand still until the Loader brings the
  THAC0, saves and thief skills up to date, so an item just put on counts. (`STATS_SYNC`.)
- **The Loader's own magic items glowed blue on figures.** Each item's object and icon were looked
  up in the game's SEGOBJEX.GFF, which has none of the Loader's items (the Hayneedle, Kreenfang,
  Thornwall, Inixhide, the Ashen Robe...), so they fell back to blue whatever their icon.
  (`sprites.item_glow`.)
- **No thief skill above 95.** With **Thief skills from AD&D's table** a skill had no ceiling: a
  13th-level thief with DEX 24 showed move silently 121 and pick pockets 117.
- **The pointer put back where it was as screens changed,** not in the middle. A video mode set
  (each scene's start, the menus, loading a save) leaves the pointer at the right edge, and it was
  put in the middle; it goes now where it was last seen. (`MOUSE_SET`, `CINE_MOUSE`, `CINE_WHERE`,
  `MP_X`, `MP_Y`, `MOUSE_EVENT`.)
- **"Regains 1 HP from Fire attack."** A hit point regenerated (CON 20 or more) just after a spell
  or attack was put down to it, as the spell's healing was tested first; regeneration is tested
  first now.
- **"Script: a creature changes sides" in runs of a dozen** as a fight's scripts set up: request 18
  shows only with "Show unlabelled rolls". (`REQUESTS_SHOWN`.)
- **An archer's pointer with shots left.** The game marks a combatant's attacks as all made once
  they are, but the pointer's missile test refused any count but none, so after a shot that killed
  it showed "can't shoot", though a click still shot.
- **Cermak's Arcanist slot at the start of a new game.** The game fills the party's spell slots
  before the Loader makes Cermak an Arcanist, so the USE screen showed WIZ 1/2 until his first rest.

*Shortened: each change's full notes (addresses, measurements, how it was found) are in [this file
as it
was](https://github.com/daaki85/darksun-obsidian-edition/blob/7e18e937e583d95fc493d89cf157b7f8463ba85f/CHANGELOG.md),
and how each part works now in the [development notes](obsidian-edition/DEVELOPMENT.md).*

## Pull request #60 ([merged 2026-10-24](https://github.com/daaki85/darksun-obsidian-edition/pull/60))

**New**
- **A pointer in scenes, and a click skips one.** The intro, its logos and the game's other scenes
  had no pointer, and only a key skipped them. DSCLOG draws the game's own arrow there, as the
  scenes' unchained VGA mode is one the mouse driver's pointer can't draw in: ICON 6001 and its
  colours, read from the player's game by the Loader into `dos\POINTER.BIN` (without it a plain
  arrow of DSCLOG's own), each colour as the scene palette's nearest. A button pressed ends the
  scene as a key does. (Options: "A pointer in the intro and the game's other scenes", on;
  `scene_pointer`. `scenepointer.py`, DSCLOG's `CINE_STEP`, `CINE_END`; DEVELOPMENT-SCREENS § The
  pointer in scenes, and where it starts.)
- **The pointer starts in the middle and moves as far up and down as across.** The game's ranges
  left the pointer at the right edge after a video mode set, and it is put in the middle there; the
  driver's 16 mickeys a pixel up and down are made 8, as across, from the game's start. (Options:
  "The pointer starts in the middle of the screen", on; `mouse_start`. `MOUSE_SET`, `MOUSE_INIT`.)

**Changed**
- **The freeze report keeps 16 records, every 32nd timer strike** (were 32, every 16th; the same 4
  seconds), to make room in upper memory for the above.

**Docs**
- The guide's tables list the scenes' pointer and the pointer's start and speed; the README's
  troubleshooting says how to let go of the mouse (Ctrl+F10) and the freeze report's 4 samples a
  second; the patch notes' pointer line reads better; a picture of the pointer in scenes in
  FEATURES.
- **Organisation and trims.** The Loader README gathers Troubleshooting, Known issues, the reports
  and Reporting a problem under **When something goes wrong**; its How the game works and Item
  tables indexes become one **More pages** list; the character card's contents move into **The
  Characters tab**; the game window's command-line options and the practice program move to
  DEVELOPMENT.md; a shorter Requirements, game window and item-report text. FEATURES follows the
  Options tab's order, with the game's bugs fixed last. The guide's quality-of-life table is grouped
  (screens, controls, saves, running the game), and its intro points to the features page for the
  rules.
- **A line-by-line audit of every page.** Corrected: the guide's backstab multipliers (×4 at 9-12,
  ×5 at 13, as the game has them), DEVELOPMENT's room in upper memory (1 paragraph spare, not 54),
  its patch count (some 320), the helper's added item types (30), Negative Plane Protection's record
  (211) and the timer's rate (about 120 a second); the switch the 6th-level priest spells come with
  named everywhere (**New wizard spells**, with AD&D's class tables). Repeats removed (the README's
  save note, its window size in the start steps, the combat log's EMS aside, the guide's note on the
  game's own party's spells); "started from the Loader" and "pointer" used throughout; unclear
  sentences rewritten (preservers' starting spells, the pens' new people, the Items and Kits
  headers); DEVELOPMENT's contents list the pointer section; every page's prose wrapped at 80
  columns.

## Pull request #59 ([merged 2026-10-24](https://github.com/daaki85/darksun-obsidian-edition/pull/59))

**Release**
- **Obsidian Edition 2.7.2**: the version is 2.7.2, with its notes in `release-notes/v2.7.2.md`,
  listed on the front page with the others.

DSCLOG in upper memory: 54 paragraphs spare (none before).

**Fixed**
- **Sunstroke ends the caster's turn.** Its record kept Hold Person's aim (several targets: after
  the first the spell stayed armed and the turn went on); it has Slay Living's now (one creature),
  as meant. (Seen in DOSBox: Grog's Sunstroke on Scar, and the turn passed straight on.)
- **Wall of Thorns counts a monster's armour.** For anyone but a party member the game had seen
  attacked, it took the sheet's base AC, 10 for an armed man, as the game adds armour in an AC
  routine the damage's code can't call. It now counts as that routine does: each worn item's plus
  and its type's AC, a fifth of a gladiator's level and the DEX adjustment; spells' AC still not.
  The ring is 64 entries (65 before) to make room. (DSCLOG's `THORNS_AC`. Seen in DOSBox: Scar, in
  leather arm and chest armour with DEX 17, took 8 + AC 5 = 13, not 18; his henchmen 18 (AC 10); the
  party their own ACs.)
- **The Look box's AC counts a monster's armour.** Before anything had attacked a monster, the Look
  box (and its `Look:` line) gave its sheet's base AC, as Wall of Thorns did. It now counts as the
  game does. (`GameData.counted_ac`, the Loader's twin of `THORNS_AC`; `_worn`. Seen in DOSBox:
  Scar's Look box AC 5 at the fight's start, where it said 10; his henchmen 10.)
- **Room in upper memory.** DSCLOG's shadow table is a bit for each of the game's 520 things, not a
  byte, and its 46 extra names are kept in 16 bytes each (15 letters at most), padded to the game's
  25 as they are copied: 455 and 414 bytes saved. (`SHADOW_TAB`, `shadows.casting`, `EXTRA_NAMES`,
  `NAME_KEPT`, `PROBE_NAMES_FILL`. Seen in DOSBox: all 46 names in the game's table as before, and
  the figures' shadows drawn.)
- **Heartseeker's and Slay Living's descriptions.** A creature that saves still takes half of 4d8, 2
  to 16: Heartseeker's said only that it slays, and Slay Living's said 3 to 17 (the book's 2d8+1,
  not what the game rolls). (`spelltexts.py`, SPIN 209 and 137; the spellbook line, FEATURES, the
  guide and the patch notes say so.)

**Docs**
- **Documentation review.** The Loader README lists the Options tab's Wake of the Ravager section;
  DEVELOPMENT describes how `THORNS_AC` now counts a monster's AC; How the game works keeps the
  manual's column the manual's (Slay Living); two sentences in the patch notes untangled. Two
  screenshots retaken: `options.png` (with the Wake of the Ravager section) and Heartseeker's tile
  in `new-priest-spells.png` (its new description).

## Pull request #58 ([merged 2026-10-23](https://github.com/daaki85/darksun-obsidian-edition/pull/58))

**Release**
- **Obsidian Edition 2.7.1** (pull request #57): the version is 2.7.1, with its notes in
  `release-notes/v2.7.1.md`, listed on the front page with the others.

## Pull request #57 ([merged 2026-10-23](https://github.com/daaki85/darksun-obsidian-edition/pull/57))

**New**
- **Wake of the Ravager found in more places, or chosen:** any folder beside Shattered Lands (GOG
  Galaxy installs them as `Dark Sun` and `Dark Sun 2`, so a Galaxy install was never found), GOG's
  usual folders on any drive, and a folder inside each. The Options tab's new **Wake of the
  Ravager** section says where it was found, or that it wasn't, and **Choose its folder...** keeps
  one installed anywhere else. Before, the Loader looked beside Shattered Lands only and said
  nothing, so a player whose copy was elsewhere saw the Loader's own icons without knowing why. GOG
  Galaxy's `Dark Sun` is among the places the Loader looks for Shattered Lands too.
  (`wotrart.find_resources`, `wotr_dir`, `launch.GOG_SUBDIRS`.)

**Changed**
- **Monsters' powers named in the dice log** by what their records do: the effect a power puts on
  (`Paralysing attack`, `Disease attack`, `Entangling attack`, `Poison attack`), else its damage's
  kind (`Fire attack (6d6 fire)`), else its number as before. The dice rolled before the save
  against one that puts on an effect are its duration, and the log says so (`Paralysing attack:
  lasts 7 rounds unless saved against (2d4 = [4 + 3] = 7)`; the Red Slaad's 182 was `special attack
  182: 2d4 = [4 + 3] = 7`). (`game._power_name`, `POWER_EFFECT_NAMES`.)

**Docs**
- Wake of the Ravager described as what it is for nearly every player, the game GOG sells with
  Shattered Lands, rather than an optional extra (the Loader README's requirements, FEATURES, the
  patch notes); the patch notes list this pull request's changes as coming after 2.7.0.

## Pull request #56 ([merged 2026-10-23](https://github.com/daaki85/darksun-obsidian-edition/pull/56))

**Release**
- **Obsidian Edition 2.7.0** (pull requests #55 and #56): the version is 2.7.0, with its notes in
  `release-notes/v2.7.0.md`, listed on the front page with the others.

**Changed**
- **The 6th-level priest spells' descriptions in the game's own style:** the name, then a terse line
  with damage as ranges ("Inflicts 8 to 64 pts of damage"), and no level or sphere, which none of
  the game's own descriptions give. Harm's text no longer says the target is diseased: the Diseased
  effect here lowers nothing, it only keeps a STR lowered by something else from coming back (see
  Cause Disease in HOW-THE-GAME-WORKS); the docs say so too. The priest spells screenshot retaken.
  (`spelltexts.py`.)

**Docs**
- A fourth review. The root README says what the repository has beyond 2.6.0 (the patch notes
  already did). FEATURES moves Harm's Diseased note out of its table row into the spell's notes,
  linked to Cause Disease. DEVELOPMENT gives the 6th-level priest spells' description chunks (SPIN
  203-211), the game's description style and the box's size. The patch notes' memory figure matches
  the latest measure (85 KB). Links, anchors and every screenshot checked; none out of date.

## Pull request #55 ([merged 2026-10-23](https://github.com/daaki85/darksun-obsidian-edition/pull/55))

**New**
- **6th-level priest spells** (with **New wizard spells**, slots with AD&D's tables): Heal, Harm,
  Blade Barrier, Wall of Thorns and Sunstroke (cosmos: druids and Healer clerics), Fire Seeds
  (fire), Heartseeker (earth, water), Water of Life (water) and Whirlwind (air), spells 202-210.
  Each is built on a record the game already casts (Cure and Cause Critical Wounds, the priest's
  Wall of Fire, Hold Person, Flame Strike, Slay Living, Lend Health) with its own changes.
  (`NS_PATCH`.)
- **The 6th-level priest spells closer to the books and Wake of the Ravager.** Wall of Thorns does
  8 + the creature's AC (at least 1), not 1d10 + 8; a monster's AC is its sheet's, a party member's
  as the game last worked it out, and the dice log shows it. (`THORNS_AC`, `PROBE_AC`, `AC_SEEN`.)
- **The ground pictures checked live:** the blades and the thorns standing as walls, Fire Seeds'
  fireball, and Whirlwind's entry holding the dust (8403) after its cast, the other entries back to
  the game's.
- **Spheres:** Blade Barrier is air's, Wall of Thorns earth's and Sunstroke fire's, not the
  cosmos's; the cosmos keeps Heal and Harm. (`P6_MASKS`, `game.PRIEST6_MASKS`: `AIR_MASK`,
  `EARTH_MASK`, `FIRE_MASK`.)
- **Whirlwind lasts and sweeps:** built on Stinking Cloud (a lasting ground entry whose spell acts
  each round on those in it) with Sand Storm's picture: 1d4 rounds and 1 more from 7th level, 2d8
  crushing each round, a save vs spell for half. (`ns_templates`, `AREA_NEW 8`.)
- **Whirlwind's funnel, drawn once, blocking sight:** its own picture, a funnel of dust in ground
  ellipses, object 8433 in the Loader's SEGOBJEX copy. (`whirlart.py`, `NS_SETUP`.)
- **Sunstroke's heat:** 1d4 of fire at the start of each round on a creature Sunstroke holds.
- **Backstabs multiply the weapon's dice only:** a hit's dice are added again for each time past the
  first, in place of the game multiplying the whole damage by x2-x5. (Options: "A backstab
  multiplies the weapon's dice only", on; `backstab_dice`. `RULE_BACKSTAB`, DSCLOG's
  `RULE_HI_BACKSTAB`, `STAB_ROLL`, `STAB_TIMES`.)
- **Acid Arrow burns each round.** In the game its acid never burned after the hit: the routine
  spending an effect's charges was called for Acid only on chance events, and Acid Arrow's time was
  a timer on the game clock that only ended it, with no charges to spend.
- **Names over figures: no leftover sliver.** When a label went away the game's redraw of its
  rectangle drew only whole bytes of the VGA planes inside it, so a label starting mid-byte left its
  first columns on the map (a "[" left on the sand after Prayer's cloud). The rectangle is widened
  to whole 4-pixel columns. (`LABEL_ERASE`. Seen in DOSBox: Prayer cast in the Scar fight, and
  nothing left after it.)
- **Walls of their own.** Blade Barrier, Wall of Thorns, Fire Seeds and Whirlwind each have an entry
  of their own in the table of ground pictures, so walls no longer share Wall of Fire's (a Wall of
  Fire cast while a Blade Barrier stood made both burn as Wall of Fire).
- **Pictures on the ground for the 6th-level priest spells,** Wake of the Ravager's: Blade Barrier's
  circling blades and Wall of Thorns' thorns (its objects 8432 and 8425, added to the Loader's
  SEGOBJEX copy and recoloured; without it the fire wall tinted grey or dark brown), Fire Seeds'
  fireball (8405) and Whirlwind's Sand Storm dust (8403). (`wotrart.area_chunks`.)
- **Names over figures.** A spell's name floats over its caster for 1.5 seconds as it is cast (any
  cast: the party's, the monsters', a weapon's on a hit), and "Miss" over the target of an attack
  that missed, in the game's font with a dark edge; at most two at once.
- **Spellarcher spell arrows.** Outside a fight, a Spellarcher's USE screen has a button for each
  touch spell it knows (Burning, Chill, Shocking and Vampiric Arrows) in the row of class abilities,
  the first where a priest's Turn Undead is, the rest beside it.
- **Three new magic items** (with New items on), each with its own icon: the **Girdle of Back
  Defense** (no enemy gets the bonus for attacking its wearer from behind, nor a backstab; the Troop
  Leader carries it), the **Golden Girdle of Urnst** (AC 3 better against long and short swords;
  Wyrmias) and the **Amulet of Magic Resistance** (15% magic resistance; it never shatters; sold by
  Kel).
- **The Crusader and Mind Warrior have expertise in one melee weapon spec of their choice** (with
  weapon specialization), as the Battle Mage has: 3/2 attacks a round, 2 from 7th level, picked on
  the weapon window after DONE.
- **The dice log names a refused cast's reason** (`can't cast Fireball there: no line of sight`;
  DSCLOG's `AIM_SITE`) **and the scripts' requests** (`Script: random monsters come`; `REQ_SITE`,
  all 20 named, from the yuan-ti project's notes on the game).
- **The Wanderer halves fire and cold spells' damage,** as Resist Fire and Resist Cold do (it had
  their saves only), at the game's own test of what a creature is guarded from; the log says
  `(halved: Wanderer)`. (DSCLOG's `WANDER_DMG`.)
- **The Myrmidon's initiative is 2 worse,** a second drawback beside its −4 against charms; the
  log's initiative line names it. (`PROBE_INIT`.)
- **Cleric spells against the manual.** HOW-THE-GAME-WORKS has a table of every cleric spell: the
  manual's text, what the game's records and code do, and what the log shows.
- **The log names a protection that halves a spell's damage.** The game halves a spell that is all
  fire under Resist Fire or Protection from Fire, all cold under Resist Cold, all electricity under
  Protection from Lightning, fire or cold under Fire Shield: `takes 9 from Fireball (halved: Prot
  Fire)`.
- **A party member's ability scores changing** get a line once the change holds: `Cilla's STR 12 ->
  16` (Strength, Remove Curse, Raise Dead's CON, the Tome).
- **Psionic powers checked against the manual.** A table in How the game works, power by power: the
  manual's text, what the game's code does (Detonate hits only its target, no save; Cell Adjustment
  heals 2 and cures nothing; Biofeedback gives AC -1 and takes no damage off; Inertial Barrier makes
  missile attacks miss and does nothing else; Psionic Blast takes real HP down to a fifth; Control
  Body and the dominations are a charm; Mass Domination's record targets one creature) and what the
  log shows.
- **The psionic defence in the dice log.** An attack mode's target rolls 1 to its defence twice,
  each over the attacker's power check d20, to resist; the log skipped both rolls: `Gerakis's
  psionic defence: d6 = 5 and 6, both need over 4 (the attacker's power check d20) -> resisted`.
- **What more powers do, in the log's effect lines:** Inertial Barrier (missile attacks miss),
  Energy Containment (no damage from fire, cold, electricity or magic alone), Synaptic Static,
  Enhanced Strength (STR 24, read from the game's stats code), Adrenalin Control (STR + 1d6) and
  Share Strength's lender (STR - twice the amount); Detonate's 1d10 named "Detonate's blast".
- **Detonate's blast on an item in the dice log.** The power (a daggoran's too) destroys the
  target's worn item with the lowest item +10h (under 6) on a 1d20 under 15 less its plus (one of a
  stack), and nothing showed it. (DEVELOPMENT-SCREENS § Detonate's blast on an item.)
- **Find in the dice log and the dialogue.** A box above each (Ctrl+F): every match (any case)
  highlighted, the one shown in amber with `n of N`, Enter / **Next** and Shift+Enter / **Previous**
  round the end, Escape to clear; details hidden aren't searched, and the log stops following its
  newest line while a match is shown. (`viewer.Viewer._find_bar`, `palette.TEXT_PAIRS`. Tests:
  `tests/test_find.py`.)
- **The psionic power check in the dice log.** `Zulak uses Graft Weapon: power check d20 = 14, needs
  11 or less -> it fails`, with the score's parts (`16 CON - 5 Graft Weapon`), and the Synaptic
  Static contest when someone else keeps it up.

**Changed**
- **Axes and maces on figures look like the game's own:** the axe was a thin stick in its metal with
  a hollow hook for a head (it read as a fork), the mace the same with a thin diamond.
- **Level cap by XP.** The levels-up-to-10 rule is now an XP cap: a class goes up while its next
  level needs no more than 749,999 XP, the whole of it for a character of one class, an even share
  for each class of a multiclass character (as the game shares out XP), and for a human who changed
  class the cap less what its old classes' levels needed (the game starts the new class at 0).
- **Weapons spells make count for weapon specialization,** for its attacks, to-hit and damage alone.
  The Flame Blade counts as a long sword (AD&D's scimitar, which Athas hasn't), Shillelagh as a
  club, Spiritual Hammer as a mace (the war hammer's nearest). (DSCLOG's `SPEC_KIND`,
  `specialize.spec_kind_of`.)

**Fixed**
- **Whirlwind lasts a round a caster level,** as AD&D has it (11 rounds or more for a priest who can
  cast it), not Stinking Cloud's shape of 1d4 + 1 for each 7 levels. (`NS_PATCH`.)
- **Three of the game's script bugs mended,** always on, in the Loader's copy of GPLDATA.GFF: each
  re-points one trigger or call to the handler it was meant to have, applied only where the script
  holds the expected bytes. (`scriptfixes.py`; DEVELOPMENT-CONTENT § The game's script bugs.)
- **The Spells tab's 6th-level priest spells** were described from the records they are built on, so
  Harm read as 3d8+3 draining, Heartseeker as 4d8 halved by a save, Wall of Thorns as 1d10+8, Heal
  and Water of Life as next to nothing, Sunstroke without its heat and Whirlwind as "can't move".
- **The USE screen's spell slots line ran off its panel** with a 6th spell level: the panel shows
  the slots of the level and list on show only (`SPELLS LEFT`, then e.g. `PRI 2/1`: `WIZ` on MAGE,
  `PRI` on CLERIC, none on PSIONIC).
- **Spell arrows fade at the game's own rest.** They faded only at a script's rest request and the
  vulture meal; camping at a fire ring runs the game's rest routine without one.
- **Spell arrows (and Pick Pockets, and the vulture meal) work with the party spread out.** The
  Loader's fight check read a flag of the game's that stays up while the party walks uncollapsed
  with no one to fight, so it answered "can't be made in a fight".
- **The pointer on a spell arrow button lights that button.** Turn Undead's handler, which the
  buttons beside it share, lit and unlit the frame at Turn Undead's place, so the Vampiric Arrows
  button lit the Burning Arrows one; the button's own place lights now, as its press already did.
- **Every magic item of the Loader's shines.** The game shines a magic item by cycling palette
  colours (11-15, the water's, and 224-255, fire's among them), so icons tinted in colours it
  doesn't cycle stood still: the Chill, Shocking and Vampiric Arrows, Shadowseeker, the Cloak of
  Protection +1, Pehtucl's ring, the Girdle of Back Defense, the Amulet of Magic Resistance, the
  Veiled Robe, the Cloak and Boots of Elvenkind and the Golden Girdle of Urnst.
- **A Fireball no longer floods the dice log.** The filter for `random(low, high)`, kept for psionic
  ranges, also recorded the eleven picture-point calls a spell burst makes, so a Fireball filled the
  ring ("148 rolls came too fast to record").
- **More room in the helper's upper memory:** 3.8 KB of the upper memory block spare rather than 224
  bytes, for features to come. Its text buffer is 2 KB, not 4 (251 bytes came between two of the
  Loader's reads at most), and the descriptions of the new spells, Pick Pockets and the spell arrows
  are SPIN chunks in the Loader's copy of RESOURCE.GFF, not the helper's text. (`spelltexts.py`,
  `PROBE_CHUNK_ID`.)
- **An item the game destroys gets its crash-log report.** The game frees a destroyed item
  (Detonate's blast, acid, a script) by zeroing only the first word of its record and linking it
  into the free list: its type and name stay.
- **A party's thief skill roll goes to its best member.** Where the game asks the whole party (a
  trap's find/remove traps, all 50 trap triggers with the arena prisoner's among them, and hear
  noise by the wagon), its pick was to keep the highest chance but kept the lower of a best starting
  at 0, so the first party member always rolled.
- **Random monsters come in the right numbers and can't crash the game.** The scripts' request for
  random monsters (8; scripts 99 and 106) sends 2 x the party's strength / the monster's, 1 to 6,
  but took the strength of the slot after the one picked: from the next region's record after the
  tenth, and 0 after the last in regions 6, 13, 14, 27, 39, 40, 44 and 255, a division by 0 that
  ends the game ("Divide error").
- **A likely cause of figures vanishing and then a freeze.** A freeze report (2.6.0, 49 minutes into
  an arena trip) had the game's picture row decoder unpacking a figure's picture from garbage: never
  meeting the row's end, it copied on from its 5,408-byte buffer over the code after it, itself
  included, and the game's data segment was then overwritten by its own stack.
- **Magic items shine in a shop.** The palette's colour cycles turn only in the map's main loop,
  when the timer asks; a shop, opened from a conversation, runs its own event loop and waits in the
  game's wait for an event, and neither turned them, so its items stood still.
- **Freeze reports with the game's memory overwritten.** The report found DSCLOG only through the
  dice log, which had lost the game with its data segment. It now finds DSCLOG by its signature and
  the game's load segment from its DOS block, so where the game was still shows.
  (`freeze.find_header`, `load_from_block`.)

**Docs**
- **Reviews, pictures and the since-2.6.0 list:** the patch notes' list of what comes after 2.6.0
  brought up to date; the XP cap, the 6th-level spells and the new switches in the Loader README,
  the guide's Options summary and the dice log table; Wake of the Ravager as an optional install; a
  link and anchor check over every page (none broken, no picture unused).
- A review of every page.
- A second review: the patch notes say which of their changes come with the next release, not 2.6.0,
  and name the Battle Mage's, Crusader's and Mind Warrior's weapon expertise (the release steps now
  drop that line); the README's known issues add the vanishing figures and freeze, and lose a
  class-letter table that repeated its sentence; spell arrows left on the ground fade at the first
  rest after they're picked up (KITS, and the guide, whose paragraph is rewritten).

*Shortened: each change's full notes (addresses, measurements, how it was found) are in [this file
as it
was](https://github.com/daaki85/darksun-obsidian-edition/blob/7e18e937e583d95fc493d89cf157b7f8463ba85f/CHANGELOG.md),
and how each part works now in the [development notes](obsidian-edition/DEVELOPMENT.md).*

## Pull request #54 ([merged 2026-10-21](https://github.com/daaki85/darksun-obsidian-edition/pull/54))

**Release**
- **Obsidian Edition 2.6.0** (pull requests #52 and #53): the version is 2.6.0, with its notes in
  `release-notes/v2.6.0.md`, listed on the front page with the others.

## Pull request #53 ([merged 2026-10-21](https://github.com/daaki85/darksun-obsidian-edition/pull/53))

**New**
- **A warning when the game's memory runs low.** With the map open, below 24 KB spare the dice log
  says so and to save and restart soon (a new start has it all back); once, then again only after it
  has recovered. If upper memory had no room for the overlay buffer (another DOSBox, other settings)
  the dice log says that too, and crash reports say where the buffer is. The helper's build fails if
  what it puts in upper memory outgrows it, and its signature is now `DSCLOGva`. (`UMB_NEED`, also
  checked by a test.)
- **Enlarge shows in the damage line.** A melee hit by someone under Enlarge reads e.g. `(1d8 = [5]
  +12 STR 24) x140% Enlarge (level 4)`, as the game works it out: the dice, weapon and STR bonus
  together, times 100% + 10% a level, rounded down, before a backstab's multiplier. The level is the
  caster's level for the spell (as Dispel Magic weighs it), each Enlarge on the attacker added up.
  Missiles don't get it. (DEVELOPMENT-RULES § Enlarge's dice. Tests: `test_dicelog.py`.)
- **Crash reports tell the game's memory.** "Out of memory in OEOpenGraph" is the game failing to
  open the map's view again, which needs one block of 60,000 bytes from the game's heap each time.
  On the map with a long game's save there are about 53 KB of DOS memory to spare (the unmodded
  game: 57 KB). Making characters over and over uses none of it (35 made in a row). What used it up
  in a 97-minute game isn't known yet, so the Loader reads the heap every few seconds, and a crash
  report gives the last reading and the session's lowest. (`heapcheck.py`.)

**Changed**
- **The arena's count of fights shows by itself,** with no button: between fights in the slave pens
  and the arena (regions 29h and 2Ah) the combat log panel's header says `Arena fights: N` (docked
  or expanded); in a fight it says the round, and anywhere else (the party escaped) it's gone. The
  header's **A** is dropped, as the game's own A key turns animations on and off, so a button A read
  as a key it wasn't. This replaces #52's A button; `combat_log_arena` is no longer saved.
  (`combatlog.ARENA_REGIONS`.)

**Fixed**
- **The game ran out of memory in long sessions** ("Out of memory in OEOpenGraph"). Each time the
  map's view opens it needs 60,000 bytes in one piece from the game's heap, and with the map open
  only about 53 KB were left over. The game's largest block for good, the overlay manager's buffer
  (32,992 bytes), is now in upper memory, and DSCLOG lays out its own blocks so the room is in one
  piece. With the map open about 86 KB are now left over (the unmodded game: 57 KB). Without upper
  memory the game takes it from its heap as before. (DSCLOG's `PROBE_OVR_BUF`, the patch
  `overlay_umb`. Tests: `test_dsclog.py`.)
- **Dinos's talk lost its upper box after the vulture meal:** the XP's words go to the narration
  window, which takes the portrait and his words away, and his menu came back under an empty screen.
  After the XP his script sets his portrait again and he says a line before the menu.
  (`pensasks.AFTER_MEAL`. Tests: `test_pensasks.py`.)
- **The Characters tab showed noise for items before the game had its item tables** (at the main
  menu or creating characters: "Wooden GF╨╢...", "Attacks: 120 a round with item 2"). Items count
  only when every name reads as plain text; until then a card shows no equipment and the sheet's
  attacks, and an item's name is never noise. (`GameData.items_readable`, `game.plain_name`,
  `item_name`. Tests: `test_equipment.py`, `test_names.py`.)
- **An item couldn't be put down on another in a character's pack** (the swap was refused, for any
  items and anyone's pack; the original game swaps them). The cause was an object numbered 2563 in
  the Loader's copy of SEGOBJEX.GFF, the slave pens' weapon rack with Thornwall on it, numbered so
  since 1.2.0: with any object of that number in the file, the game refuses the swap. The rack is
  now 2599, and 2563 is never used. In a save that has already been to the pens, the game leaves the
  old rack off the map; renumbering it in the save doesn't bring it back, as something else in the
  save still names 2563. (`worldgear.PENS_RACK_OBJECT`, `NOT_AN_OBJECT`. Tests:
  `test_worldgear.py`.)
- **The Ashen Robe (and the Veiled Robe) gave no AC under the Armor spell.** Worn on the chest, the
  robe's plus went into the game's armour value, and the Armor spell puts its 6 in that value's
  place, so the robe added nothing. Its plus now counts with the AC's other bonuses, as a ring's,
  still only without armour on the arms, legs or head. (DSCLOG's `PROBE_RING_AC`;
  DEVELOPMENT-CONTENT § Robes. Seen in a save: AC 0 with the robe off, -1 with it on, the spell and
  a shield on. Tests: `RobeTests` in `test_dsclog.py`.)
- **The Trustee stood still for good after a load** (the game's own way too). His rounds are his "no
  orders" script, which runs only while he has no order, and a walk is an order that ends when he
  gets there. A save made while he walked keeps the order but not the way, so once loaded he stood
  with it forever, and after a talk he was busy for good. The Loader takes such an order back
  (anyone with a no-orders script, standing still with a walk order for 30 game seconds, out of
  fights), and his script sends him on; the dice log says "Trustee walks on". (`stuckwalk.py`. In
  the save it was found in, he walked his rounds again about 20 s after loading. Tests:
  `test_stuckwalk.py`.)

## Pull request #52 ([merged 2026-10-20](https://github.com/daaki85/darksun-obsidian-edition/pull/52))

**New**
- **The arena's count of fights, on the combat log panel's A.** A button left of the header's L puts
  "Arena fights: N" in the header instead of the round (lit while on, saved as `combat_log_arena`;
  not in the strip, which has no buttons). N is the game's own count, its global number 12, which
  script 3 adds one to each time the party leaves the arena after a call, however many waves came;
  the announcer's speech changes with it (for the first five fights, the 1000th and the 5000th).
  (`GameData.number`, `game.NUMBERS_PTR`, `ARENA_FIGHTS`, `combatlog.arena_rect`, `arena_line`.)

**Changed**
- **The Healer has the sphere of the cosmos, and is a water cleric's only** (with kits on). The
  cosmos's spells are those every druid casts and no cleric (the game gives Cure Serious and
  Critical Wounds, Raise Dead, Neutralize Poison and the other common 4th and 5th-level priest
  spells to druids alone, so a Healer's extra healing on the two cures never came into play). A
  Healer knows them from the start and casts them at its cleric level. On the KIT page its row is
  greyed unless WATER is the sphere marked, the sphere stays while the kit is taken, and taking
  WATER back takes the Healer back too, as choosing another class does. After DUAL the kit menu
  offers it to a water cleric only. A Healer from an earlier version keeps its sphere, and the
  Loader marks its element's cosmos spells known when the game is loaded (the game marks a priest's
  spells only when the character is made or changes class), with a line in the dice log. KITS.md,
  the guide and the patch notes say so. (DSCLOG's `HEALER_COSMOS`, `HEALER_BARRED`, `EL_CLICK`,
  `DK_BANNED`; `kits.spell_spheres`, `kits.dual_kit_banned`, `kits.cosmos_spells`. Tests: the water
  cleric's DUAL menu, `cosmos_spells`.)

**Fixed**
- **More of the game's own bugs,** whatever the Options (from yuan-ti's notes, each checked in the
  code): Negative Plane Protection saved as against Vampiric Touch, which allows no save, so it
  never worked (`NS_NPP`); Cloak of Bravery's +4 against fear asked for a mark no spell had (now on
  the fear spells, Spook's record too); Absorb Disease gave 1d6 STR too; Bless and Aid's check for
  an enemy beside an ally measured from (x, x); a berserk or confused member could end it on the
  monsters' side (`NS_SIDE`); the fire elementals' resistances were swapped; the computer cast its
  walls as a single point (`NS_WALL`). The dice log's saves show Cloak of Bravery's +4 and name
  Negative Plane Protection's.
- **The Loader's changes to the game's item lists could land mid-load.** The game gives every item a
  new number as an area loads, and a change made across that, from numbers read before it, could cut
  an item out of its list (a likely way for an item to vanish without a trace). Every write to the
  item lists now goes through one gate: it waits until the game's free lists, area and item table
  have stayed as they were for 60 ms, pauses DOSBox, looks again, and writes with the game held
  still; anything changed and the pass's item writes wait for the next. Kalzith's stock and loot,
  the arena ring, buyback and defilers' scrolls had no such check before, and the others' left a gap
  between the look and the writes. Rolls and queues taken before a refused write are kept for the
  next try. (`itemgate.py`, `GuestMemory.write`, `ProcessMemory.suspend`, `resume`, `itemgate.hold`;
  DEVELOPMENT § Changing the game's item lists. Tests: `test_itemgate.py`.)
- **Item reports through a change of area.** The game renumbers every item then, and this pull
  request's first way of telling a load (most items gone at once) took it for one and started
  afresh, so an item lost in the change passed unseen. A bulk change now waits until the new numbers
  hold still, matches old items with new by owner, slot and item, and reports one with no match;
  under half matched, or nothing settled in time, is a load. A number another item took over is no
  longer read as the old item still there. (`itemwatch._settle`, `renumbered`, `BULK_MATCH`,
  `BULK_WAIT`.)
- **Item reports, smaller:** a later save of the same party loaded no longer reports the items it
  doesn't have (the clock moving on more than `CLOCK_JUMP` with the party somewhere else is a load;
  a rest, with the party where it was, isn't, so an item gone as the party rests is still reported:
  `GameData.party_position`); money is taken for a sale only when it rose by what a shop pays for
  the item (its price, or 60%), so a purse picked or a reward no longer hides a vanish; an item
  handed over is remembered for 10 seconds (`ARRIVED_KEEP`), so a busy Loader doesn't report it.
- **A new character's gear fitted while the weapon window was still up:** the class restrictions,
  the kit's gear and the fuller starting gear now wait for it, as the starting weapon did, since a
  slow pick could leave a Titan Mind without its weapon, or a Ravager's two hands holding different
  weapons. (`_weapons_asked`.)
- **The arena's next wave** (a new fight by the fight flag, the clock not yet past `FIGHT_GAP`): the
  Poisoner's poison ready again, the rounds counted from 1, and the last wave's monsters' ACs
  forgotten, as the dances and Wild Fighting already were. (`_new_fight`.)
- Smaller: Pick Pockets could lose an item taken from someone when the thief's backpack list
  couldn't be made (the list is made first now); the freeze report after 2.3 hours of play listed
  only a few places once DSCLOG's count of them wrapped past 65535 (all 32 now); the combat log
  between fights kept a roll's detail lines arriving in a later batch than the line they belong to
  when that line was left out; `Play Dark Sun (in-game rolls).bat` said only "Something went wrong"
  when a crash report couldn't be written, and says why now, with how DOSBox closed.

**Docs**
- **Crash, freeze and item reports** are one section of the README, with a table of when each is
  written and what it holds (what all three share said once); closing DOSBox's window while the game
  runs is a crash report, as the code has it.
- **Draft release notes for 2.6.0** (`release-notes/v2.6.0.md`) and a "Coming in 2.6.0" line on the
  front page; How the game works notes that clerics never have the common 4th and 5th-level priest
  spells.
- How the game works has **the arena's count of fights:** what the announcer says at each count, the
  1000th trip's gifts and the 5000th's war won. DEVELOPMENT.md has the item gate, the item watch's
  area changes and the rings and cloaks of protection; the README's item reports say what an area
  change does.
- The damage numbers over creatures are off the README's known issues: seen in fights with the panel
  collapsed, docked and hidden since the panel's slowdown was fixed; the README says the expanded
  panel covers those under it. `tests/test_doclinks.py` checks the docs' links and the README's "How
  it works" links.
- **The original game's code, checked against yuan-ti's findings** (a new engine for the game,
  github.com/CalvinRodo/yuan-ti): How the game works has the psionic defence as the code has it
  (only defence modes already raised count, their cost paid again) and Enhanced Strength's and the
  Dominations' costs (worked out as used, not 0); armour with a magical power rolls against acid
  (always coming through). Hold Undead never held the living: every spell's targets are sifted
  before it lands, and the guard the mod added there stays; the claim is gone from the docs. A
  target turning to face its first attacker each round and the backstab multiplying only the first
  attack were confirmed in the code.
- **Features and rules, a page of their own** (`obsidian-edition/FEATURES.md`): the README's rule
  changes, character customization, expanded features, new content, graphics, controls, bug fixes,
  saves and game speed (about 1,800 lines) moved there, the README (about 1,000 lines) keeping
  installing, running, the Loader's window and the dice log, with a line pointing to the new page;
  every link to the moved sections points there now.

## Pull request #51 ([merged 2026-10-19](https://github.com/daaki85/darksun-obsidian-edition/pull/51))

**Release**
- **Obsidian Edition 2.5.0**: the version is 2.5.0, with its notes in `release-notes/v2.5.0.md`,
  listed on the front page with the others.

**New**
- **Item reports:** the Loader watches the party's items and, when one is gone from the whole party
  for two seconds, saves `crash-logs\item-<time>.txt` (the item, who had it and where, what its
  record says now, the game's time and region, the fight, the party's items before and after, the
  switches, and the dice log's and dialogue's last lines) and says so in the dice log, so a vanished
  item can be looked into as a crash is.
- **Four more magic weapons** for the kits that had too few (the dagger fighters, the archers, the
  thri-kreen), each with its icon, its name in DSCLOG's table (now 39 names) and a story from
  Alagorn. **Hayneedle,** a bone dagger +1 (a water cleric's too), early: hidden in Merzol's
  haystack in the slave pens with his sack of ceramic pieces.

**Changed**
- **Weapon specs picked after DONE** (with weapon specialization on): the creation screen's WEAPON
  SPEC pages are gone.
- **Claws cut:** the game makes every unarmed attack crushing, so a creature crushing weapons can't
  hurt (the mastyrials) took nothing from a thri-kreen's claws.
- **A Shinobi learns its own spells from scrolls too** (with kits on): it first reads the scroll, a
  d100 against its read languages, and then, with the rule for INT on, learns the spell at INT's
  chance.
- **A Pick Pockets button for thieves** in place of Thieves' Tools: on the USE screen, where a
  priest's Turn Undead is, a character with thief levels has a purse (outside fights; a cleric/thief
  has both, the purse beside Turn Undead, and Turn Undead alone in a fight).
- **Coins from a picked purse grow with the thief:** 2 to 5 ceramic pieces for each thief level (a
  4th-level thief takes 8 to 20) instead of 2 to 5 in all.

**Fixed**
- **Gerakis's Wild Fighting damage logged as the weapon's:** the game added his +3 (DSCLOG gives it
  to whoever's check passed), but the dice log credited Wild Fighting only to a Wild Fury's kit, so
  a passed check showed as "+2 weapon" (a bone sword's −1 and the +3), and a failed one's −3 to hit
  went unexplained.
- **A Battle Dancer's dance and Wild Fighting not rolled at a fight's start:** the Loader rolled
  them only for a fight's round 1, and it took a fight to be new only when the game's clock had run
  two minutes past the last one's last round.
- **Turn Undead's right click showed a new spell's description** (Fogbolt's, for an earth cleric;
  seen in 2.3.0 on): the game describes Turn Undead by numbers the new spells took.
- **Pick Pockets' right click showed nothing:** it now shows the purse and what it does.
- **A Shadowblade or Ghetto Fighter could start with a shield in the backpack:** the kit's gear left
  a shield behind only from a hand, so one already moved to the backpack stayed.
- **White ability labels on the inventory screen** (STR: to CHR:, among the yellow): the fix that
  drew the creation screen's labels in its white drew the inventory's in it too, as both screens
  draw them with one routine.
- **The Trustee stuck in the pens** (again): his rounds' two pauses took their corner from numbers
  any script in the pens could change, and once another had, he set off for a spot that doesn't
  exist and stood still for good, busy.
- **Figures hold the Loader's own weapons:** the bone and obsidian short swords and axes a new
  warrior starts with, the metal daggers, maces, great axes, picks and polearms, and the other new
  weapons were drawn as nothing, so a figure carrying one swung empty-handed (the game's own weapons
  were drawn).
- **Dinos's talk after the cooked vulture:** once he had given the meal's XP, his menu came back
  with only "Goodbye.", and a stray "Goodbye." followed in a window with no portrait.
- **Mirror Image works as it says** (seen in 2.4.0).
- **Armor lasts as long as it should:** it used a charge each time any spell or blow landed on its
  wearer, as well as for the damage, so each hit cost two and a friend's Bless one.
- **Share Strength's strength goes when the power ends:** the game looked for it under the
  psionicist rather than the one who got it, who kept it (and could end another of the psionicist's
  own effects instead).
- **The preserver's Dispel Magic no longer silences:** it laid "No spell use" on everyone it caught,
  the party too, which Dispel Magic can't remove.
- **Hold Undead holds only the undead:** it held living creatures too.
- **Cause Serious and Critical Wounds do 2d8+1 and 3d8+3,** as AD&D has them and the Cure spells
  heal; their records had 2d9 and 3d9.
- **A new game's arena could be left without its announcer, and new characters without their gear**
  (seen in 2.4.0): the Loader's starting gear, fitted just as START GAME rebuilt the game's item
  records, could use up the game's free records.
- **A Brute started with no weapon:** its long sword and club, which the game puts in the backpack,
  were left behind.
- **No crash report when DOSBox closed while the game still ran** (a freeze, DOSBox stopping with an
  error of its own, or its window closed): a report was saved only for an error code or the game's
  own error.
- **A crash after Continue on a monster's whole description** (the window that follows a Look box
  with more to say): the dialogue window can load other parts of the game's code over the routine
  that closed the Look box, and DSCLOG went back into it without a way back the game's overlay
  manager could mend.
- **The Loader's item-list changes made safer** (found in review): taking an item out of a list
  while the game's own free list moved could leave the item in no list at all; it now goes back
  where it was.
- **Defilers' scrolls on creatures that aren't defilers** (one of Scar's henchmen dropped one): the
  Loader knew a defiler by the class on its character sheet, which the game hands on from one
  creature to the next.

**Docs**
- **Kits, a page of their own** (`obsidian-edition/KITS.md`): the README's kit tables and rules
  moved out, as Items were, the README keeping a table of the kits' names with links; each kit fact
  repeated across the section (the Shinobi's spell list, the Seeker's and Justifier's casting
  levels, the Battle Mage's weapon pick, the Arcanist's two spells, Wild Fighting) is now said once.
- **A documentation review:** the Options tab's Weapon specialization switch no longer names the
  weapon pages; the mod's items are "the mod's", not "the Loader's"; the guide says weapon spec, as
  the game's screens do; the Effects-screen click among the bug fixes; item reports and thri-kreen
  claws in the guide and the README's bug fixes; the acid table in ITEMS.md ("Items against acid");
  the dice log's attack and save rows shortened, their detail under the tables; the front page's
  "What it does" a paragraph; install advice said once.
- **New:** "Where to start" and "Known issues" in the README, a glossary in the guide (THAC0, AC,
  PSP, the saves' letters and more), and in DEVELOPMENT.md the folders and how a release is made.
- **Items, a page of its own** (`obsidian-edition/ITEMS.md`): the README's item tables (every magic
  item, the magic weapons by weapon spec, every mundane weapon) moved out, as How the game works
  was; the README keeps a short section linking to it, and the front page, the guide and the
  docicons test name it.
- **Draft release notes for 2.5.0** (`release-notes/v2.5.0.md`), this pull request's changes for
  players, and a "Coming in 2.5.0" line on the front page.
- **The Warden's Legs' chest is the Wagon Train's,** not the Gemfields' (its chest, object 1065, is
  in region 8, with the magera and their prisoners; the Gemfields are region 6).
- **Patch notes:** the six new spells and the nineteen magic weapons as tables; the air cleric's
  dagger line says what the game had (none); acid on armour with the other Combat rules; the
  Loader's accessibility (larger text, the keyboard, contrast, logs as text).
- **The Loader's Options tab:** Picking pockets says a click on anyone in sight (it said "talk to
  someone"); the hiding switch reads more plainly; "...
- **Credits** on the front page: the code and documentation written by Claude, the direction and
  testing, the game and its makers, the rule books, and the tools.
- **The Loader's items in bold italics** in the item tables.
- **One item catalogue:** the README's New items tables merged into the item tables, which list the
  game's items and the Loader's together.
- **`patch-notes.html` made from `PATCH-NOTES.md`** by `python -m dsloader.patchnotes`, as the
  guide's page is (a test fails when it falls behind); its Copy as Markdown button gives the
  Markdown itself.
- **The front page tidied:** a list of the documents in place of the contents, the fan-project and
  license notes at the end, and the release notes listed once.
- **DEVELOPMENT.md opens with how to test, build and run** from a command prompt, then how it works;
  it says how the two web pages are made.
- **The README's "What it changes on your computer"** points to the files table instead of listing
  them twice; the patch notes' first line split in two.
- **GPL-3.0:** the project's code and documentation are licensed under the GNU General Public
  License v3.0 (`LICENSE`, in the release zip too), with a note that the game's own art in the pages
  isn't covered.
- **How the game works** moved out of the README into `obsidian-edition/HOW-THE-GAME-WORKS.md` (the
  original game's own rules, about 490 lines), the README keeping a list of its sections.
- **One source for the kits' numbers:** the README's kit tables.
- **[The game's bugs, fixed](obsidian-edition/FEATURES.md#the-games-bugs-fixed):** a README section
  with every bug of the game's own the Loader mends, the spells' among them, and a line for them
  under What it does on both front pages.
- **Rules the game got wrong** (the README's bug fixes, and a paragraph under the patch notes' Bug
  Fixes): the spell save, the doubled d20, two weapons, warriors' attacks, class restrictions,
  multiclass hit points, rangers' spells, acid, the class tables and thief skills, each with what
  the game did and the rule that puts it right; the thief skills' equipment penalty among the bugs
  always fixed.
- **The player's guide as a web page,** `obsidian-edition/player-guide.html`, in the patch notes'
  look with its sections as an index, made from PLAYER-GUIDE.md by `python -m dsloader.guidepage` (a
  test fails when it falls behind the guide).
- **Your saved games** (the patch notes, and the README's bug fixes): no new game needed for the
  fixes, which work from loading; what the old bugs already did to a save stays (Share Strength's
  kept strength, a Dispel Magic silence until it wears off, a 2.4.0 arena without its announcer); a
  new game still the way to see kits, fuller starting gear and the early new content.

*Shortened: each change's full notes (addresses, measurements, how it was found) are in [this file
as it
was](https://github.com/daaki85/darksun-obsidian-edition/blob/7e18e937e583d95fc493d89cf157b7f8463ba85f/CHANGELOG.md),
and how each part works now in the [development notes](obsidian-edition/DEVELOPMENT.md).*

## Pull request #50 ([merged 2026-10-16](https://github.com/daaki85/darksun-obsidian-edition/pull/50))

**Release**
- **Obsidian Edition 2.4.0** (pull requests #48 and #49): the version is
  2.4.0, with its notes in `release-notes/v2.4.0.md`, listed on the front
  page with the others.

## Pull request #49 ([merged 2026-10-16](https://github.com/daaki85/darksun-obsidian-edition/pull/49))

**New**
- **The game's own party have features of their own:** Gerakis fights wild (the Wild Fury's Wild
  Fighting). K'ratchek casts as a Wasteland Seer, and her chatkcha comes back as if she had
  several (one more throw a round). Cilla is an Elven Wanderer, her hiding never halved in
  daylight. No character made on the creation screen can have them. (Kits. The Effects screen
  lists them as WILD FIGHTING, OPEN SKY SPELLS and CHATKCHA 2/ROUND, and KIT: E-WANDERER; the
  Characters tab beside the kit; the dice log as a new game starts.)
- **Six new multiclass kits:** the **Spellarcher** (half-elf fighter/preserver: its arrows 1
  better and at least +1, magical; its weapon spec the bow only), **Titan Mind** (half-giant
  fighter/psionicist: psychometabolism 2 PSP less, telepathy 2 more), **Poisoner** (halfling
  fighter/thief: its first hit in each fight poisons, a save or 10 damage; −1 to hit), **Spirit
  Caller** (halfling cleric/psionicist), **Wasteland Seer** (thri-kreen druid/fighter: spells
  cast 2 levels higher under the open sky, 1 lower under a roof) and **Wild Fury** (mul
  druid/fighter). (Kits.)
- **Wild Fighting** (the AD&D proficiency), the Wild Fury's: as each fight starts, a d20 against
  CON − 4, a natural 20 always failing. Passed, 1 more attack a round in melee and +3 damage for
  the fight; failed, −3 to hit and AC 3 worse. (Kits. The dice log shows the check.)
- **Crash reports say why the game quit:** the game prints its own error while the screen is in
  graphics, then clears it switching back to text, so the message was lost (as after the opening
  arena fight, "return code 01h" and a blank screen). The helper now keeps what the game last
  wrote, with the calls that led there, for the Loader's crash report.
- **Monsters' powers told apart in the dice log:** the game has no name for them, so the log adds
  the power's damage dice and kinds, as in "special attack 195 (1d10 crushing)" (Daggoran's).
- **A freeze report:** when the game stops but DOSBox stays open, the Loader's **Freeze report**
  button saves a zip in `crash-logs`. It holds where the game was running for its last few
  seconds (noted by the helper from the game's timer), the helper's state, the switches, the end
  of the dice log and dialogue, and a copy of the game's memory. (DEVELOPMENT § The freeze
  report.)

**Changed**
- **The Battle Dancer's dance rolls at −4:** a d20 against DEX − 4, a natural 20 always failing,
  as a proficiency check and as Wild Fighting's. It lasts that less the roll in rounds. (Kits.)
- **More for three multiclass kits:** the Military Scout, under the open sky, has +2 initiative
  and +1 to hit with a bow, sling or staff sling, and its hiding isn't halved in daylight. The
  Shadowblade tries to hide in shadows even with an enemy right beside it. The Wayfinder gets
  **Path-finder**: while it's up, every party member has +1 initiative and +1 Move in a fight.
  (Kits; the first two with hiding to backstab.)
- **Stronger costs for six multiclass kits:** the Shadowblade can't use a shield. The Military
  Scout never backstabs (from behind is still +2 to hit). The Wilderness Avenger has 1 fewer
  druid spell slot at each spell level. The Rescuer gets +1 to hit from behind, not +2. The
  Ghetto Fighter is −1 to hit with anything but a dagger and can't use a shield. While a
  Wayfinder is down (and no other is up), the party has −1 initiative and −1 Move in a fight.
  (Kits.)
- **Thieves' Tools are Mirlon's** (in the slave pens), for a party that kills him, as well as
  Kel's to sell. No thief starts with a set any more, and none is put in a thief's backpack
  later.
- **The leather helm keeps its own name,** no more `Helm (AC 1)`: its box shows `AC BONUS:1`
  with the helms rule, which says the same.
- **Thieves wear light armour only** (leather, hide, silk). Before, a thief of one class could
  wear any armour. A multiclass thief, or a human thief who was a fighter, gladiator, ranger or
  cleric, may wear the heavier armour its other class allows, but has no thief skills (all 0, on
  the inventory screen too) and no backstab in it. A human who has been a preserver and a warrior
  (either order) may wear the warrior's armour too, and casts no spells in it. (Class
  restrictions.)
- **Light armour only for the Assassin, Shinobi, Shadowblade, Poisoner and Spellarcher,** even
  with the kit asleep after changing class. (Kits.)
- **Starting gear for the kits:** a Battle Dancer starts with two long swords (the second in the
  left hand, in place of the shield). A Myrmidon has its second weapon in the left hand when it's
  a one-handed melee weapon (a bow still in the missile slot, a two-handed weapon in the
  backpack). A Poisoner has a dagger in each hand (its long sword made one, its shield left
  behind), and a Ghetto Fighter a dagger in its hand, whatever its weapon spec. Weapon specs
  start as the chatkcha for a thri-kreen whose classes allow it, the dagger for a Ghetto Fighter
  or Poisoner and the long sword for a Battle Dancer, unless the player picks another on the
  weapon pages. (Kits.)
- **Smaller starting gear changes:** a multiclass preserver's armour is left out, not put in its
  backpack. Fuller starting gear no longer adds a dagger to every backpack (a character whose
  classes start with one keeps it).
- **A ranger's bow is listed** on the Effects screen and the Characters tab (`EXPERT IN / LONG
  SWORD / BOW` for a cleric/ranger). Every ranger is an expert with the bow, chosen or not, but
  only the chosen weapons were listed.

**Fixed**
- **A Battle Dancer whose cleric sphere bars long swords couldn't specialize in one** on the
  creation screen, and started with a bow and a shield. The weapon pages left out what the kit
  allows whatever the classes do. It now starts with a long sword in each hand.
- **The game slowed down with the combat log's panel shown** (2.3.0). The helper put the panel
  on screen again on almost every pass of the game's main loop, with a slow byte-at-a-time copy.
  It is now put again at most once a BIOS tick, and the Loader stores the picture so each plane's
  part of a row is copied whole. (Measured in a fight: the idle loop ran 1,100 to 1,500 times a
  second with the panel, against 3,600 without; now 3,500 to 3,600.)
- **A multiclass preserver could cast in armour** (class restrictions on, since 2.0.0). The USE
  screen said NO SPELLS IN ARMOUR, but the spells stayed in use: the helper read the character
  from a register the game's own test had changed. It now reads the character the game asked
  about.
- **Copies of the combat log's panel were left on the map** (2.3.0) when the view scrolled by the
  game's own scrolling, which copies the screen, the panel with it. When the view has moved, the
  helper now has it drawn again whole, round the panel.
- **A patch of map showed under the pointer on the combat log's panel** (2.3.0). In a fight the
  game moves its pointer on the screen not on show and copies the box round it to the one on
  show. The panel was only on the one on show, so the copy brought the map back. It is now put on
  both.
- **A new character's bow was listed as "Arrows 1D6",** with no THAC0, on the inventory screen.
  The mod gave the arrows after the bow, which put them first in the character's items, and the
  game lists whichever comes first. The bow now goes first, and an "Arrows" line the game still
  shows gets the bow's THAC0.
- **Yellow text on the character creation screen** (since 2.3.0): the scores, the lines below
  them and the labels STR: to CHR:. The creation screen never sets its own colour, so after a
  character screen it took that screen's yellow. Its white is now set as it rolls, and the labels
  are drawn in it.
- **The combat log's panel showed on the USE screen,** hiding its right side and taking its
  clicks (2.3.0). It now shows on the map only.
- **A new character's weapon specialization carried over** from the character made before it.
  The game keeps one sheet for every character it creates, and changing the classes cleared the
  kit but not the specs. The specs are now cleared with the kit.
- **The dice log's damage for a STR 18 character was 2 short:** it added +2 for STR 18, but the
  game's own table adds +4. The Loader now reads the game's table, as it does STR's to-hit.

## Pull request #48 ([merged 2026-10-15](https://github.com/daaki85/darksun-obsidian-edition/pull/48))

**New**
- **Multiclass kits:** seven kits for two classes taken at once, each for one race only, chosen
  on the creation panel's KIT page as a class's kit is. (Kits.)
  - Elf cleric/fighter: **Battle Dancer**, which dances as each fight starts (a d20 against DEX:
    +1 to hit, damage and AC for DEX less the roll in rounds, or −1 for 1d8 rounds). Long swords
    and bows only, but any of them, whatever its cleric's sphere allows.
  - Half-elf fighter/thief: **Shadowblade** (+10 hide, +5 move, −10 pick pockets) and **Military
    Scout** (+10 to traps, move, hide and climb under the open sky, −5 under a roof).
  - Half-elf druid/fighter: **Wilderness Avenger** (+1 to hit and damage against undead; hides
    and moves as a ranger).
  - Half-elf cleric/ranger: **Rescuer** (cures heal 1 more a die under the open sky).
  - Dwarf fighter/thief: **Ghetto Fighter** (+1 with a dagger; two weapons at 0 and −2; +5 pick
    pockets and hide, −5 traps) and **Wayfinder** (+10 hide and move, −10 pick pockets).
- **The combat log below the map:** the game's screen is 320 × 222 and the log a strip under the
  map, always shown, covering none of it; the game's speed and the map's shape are as ever. In a
  fight it shows the round and the newest line, between fights the two newest lines. The mouse
  wheel scrolls it, with a **Latest** chip while scrolled back. (In the game, off by default. It
  is kept up through the arena's opening show; in the panel's darker shade, blue-grey under a
  screen in other colours, black on the title, the main menu and in character creation.)
- **Rolls out of fights in the combat log:** a thief's skills, a scroll learned, a new level's hit
  points, in the panel and the strip alike.
- **An L in the panel's top line,** a button that hides it as the key does.

**Changed**
- **The combat log's panel is shown and hidden with L:** 2.3.0 opened it in each fight and closed
  it at the end. **L** on the map shows or hides it, in a fight or out of one, to read back over
  the last fight or the rolls since. It stays as it was left, from one game to the next too. (L
  used to collapse it to one line; **-** does.)
- **Fuller starting gear for the game's own party too,** in the first moments of a new game:
  Gerakis a sling, leather chest and leg armour and a dagger; Cermak and Cilla a dagger.
  K'ratchek, a thri-kreen, keeps the game's own chatkcha and gets nothing more.
- **Fuller starting gear gives no belt or boots, and a cloak only to a Stalker, an Assassin or a
  Shinobi** (2.3.0 gave everyone a belt and boots, and a cloak to every ranger).
- **The inventory screen's `HIDE` and `MOVE` count a worn cloak and boots,** for thieves, rangers
  and their kits, as the rolls do: 10 each, to no more than 95, or the Cloak or Boots of
  Elvenkind's 95. The Characters tab's skills too. A worn belt's 5 was already in `PICK` and
  `LOCK`. (Hiding to backstab, with the cloak, boots and belt switch.)
- **The view in a fight** no longer drifts after each figure that walks near the screen's edge. It
  moves only to bring back one that has walked off the screen. (A switch, on by default.)

**Fixed**
- **The backpack's dagger was fought with** (fuller starting gear, 2.3.0). The Loader put the
  backpack's items (the dagger, Thieves' Tools, the arena's Ring +1, what's lifted from pockets) in
  the list of what a character wears and holds, where the game counts every weapon as in hand. So
  Gerakis fought with the dagger, not his long sword, and Cermak struck with it as a second
  weapon. Backpack items now go in the backpack's list, what the Loader takes in hand or puts away
  moves between the lists, and games where it happened are put right next time out of a fight
  (the dice log says `... is put away in the backpack`).
- **The game quit ("Return code 01h") or froze in fights with the combat log on** (2.3.0): the
  redraw routine, drawn in parts round the panel, went on from a way back the parts' drawing had
  overwritten (a variable the other probes share). The game ran on from the wrong place, writing
  over its memory (garbled names, stripes) until it quit. The way back is now kept on the stack.
- **A new thri-kreen was given gear** it can't wear or use (fuller starting gear, 2.3.0): armour,
  a belt, boots, a cloak, and a weapon and a dagger where its claws serve better. It now gets
  nothing more than the game's own starting gear.
- **The pointer over the combat log's panel** was hidden by it, and moving across the panel could
  leave a patch of map or no pointer (2.3.0). The panel is now put on before the game draws its
  pointer, the pointer is drawn again after the panel, and the panel's refresh leaves the
  pointer's box alone. (Checked: held still for 48 frames and moved across, the pointer showed
  every time and no map came through.)

## Pull request #47 ([merged 2026-10-15](https://github.com/daaki85/darksun-obsidian-edition/pull/47))

**Release**
- **Obsidian Edition 2.3.0** (pull requests #44 to #46): the version is
  2.3.0, with its notes in `release-notes/v2.3.0.md`, listed on the front
  page with the others (tag `v2.3.0`).

## Pull request #46 ([merged 2026-10-15](https://github.com/daaki85/darksun-obsidian-edition/pull/46))

**New**
- **Fuller starting gear:** before a new character is first played, the Loader adds plain gear it
  can use and hasn't got. That is a weapon in an empty right hand (from the backpack, as a
  cleric's club, else a plain one of its weapon spec or a short sword, club, mace, dagger or
  quarterstaff), a sling if it has no missile weapon (an earth or fire cleric a chatkcha), leather
  chest, arm and leg armour in empty places, a belt, boots, a dagger, and a cloak for a ranger or
  Stalker. A thief/psionicist and an air or fire cleric had started with no melee weapon. (More
  character customization, on by default. With the class restrictions, a multiclass preserver's
  armour goes into the backpack, so it can cast.)

**Changed**
- **An air cleric of one class may use daggers,** as its sphere allows. None of the game's daggers
  had the air cleric in its class list, so only Galefang would do. DSCLOG now adds it to every
  dagger type, the game's and the Loader's.

**Fixed**
- **The combat log's panel flickered and lost pieces** as figures moved and fought: the game drew
  the map over it a rectangle at a time, and DSCLOG only put it back afterwards. The rectangles
  are now drawn round the panel, and before the screens flip the panel is put on the one about to
  show. (The old way, through the redraw routine's way back, could also go stale if the game moved
  that code.)
- **A fighter/druid kept the shield it can't use.** Starting gear its classes can't use is left
  behind, but the last item of a list was kept (as a container's must be), and with the druid's
  armour gone that was the shield. A character's list may now empty, for the kits' gear too (a
  Ravager's shield, a Brute's club).

**Docs**
- **The docs said a multiclass character gets each class's gear:** the game gives one class's, the
  first of fighter or ranger, cleric, thief, psionicist, preserver and druid. (Seen in play for
  each two-class combination a half-elf can take.)
- **The documentation reviewed for clarity and repetition:** DEVELOPMENT.md's kits chapter moved
  after weapon specialization, as in the README; the README's new-item prices in a table, a
  preserver's first spells under a heading of their own, the requirements naming the GOG release
  only, and repeated "ticked by default" notes cut.

## Pull request #45 ([merged 2026-10-14](https://github.com/daaki85/darksun-obsidian-edition/pull/45))

**Changed**
- **The combat log in the game is on by default** (it was off until ticked). In a fight its panel
  shows the rolls over the map's lower right; **L** or its **-** button folds it to one line, and
  the Options tab's switch turns it off. Settings saved by an earlier version have it turned on
  once; after that the player's choice stands. (`settings_version` 2 in `settings.json`.)

## Pull request #44 ([merged 2026-10-14](https://github.com/daaki85/darksun-obsidian-edition/pull/44))

**New**
- **A combat log in the game:** in a fight, a panel over the map's lower right shows the dice
  log's lines as they come, in the game's font and the Ledger's colours, with the round and who
  acts next above them. At the least, in short (the default) or in detail.
- **Saves under their names:** the Ledger keeps a second copy of every save in its **Named saves**
  folder, named as in the game (`Page 2 slot 05 - Before Scar's battle.SAV`). The Options tab's
  new **Saves** section opens the folder and puts a named save back in a slot of the game's list.
- **Two magic shields:** **Gutterward**, a wooden shield +1, on a skeleton in the Tari's warrens,
  and **Ironbulwark**, a metal shield +3 (a type of the Ledger's: the game has no metal shield),
  carried by the Guardian of Balkazar's fortress.
- **Three new wizard spells,** all 1st level. **Reflected Image** (on the caster): one image,
  struck instead of the caster half the time; it and Mirror Image replace each other. **Spook**:
  one creature flees for 3 rounds unless it saves, at -1 for every 2 caster levels, at most -6;
  undead aren't affected. **Friends** (on the caster): CHA + 2d4, at most 25, for 1d4 rounds and
  1 a level, for better prices. (New wizard spells.)
- **Defilers' scrolls:** each defiler in a fight has a 5% chance of carrying a scroll of a random
  preserver spell (the game's 69, and the new spells with them on), found on its body when it
  dies. Rolled once a fight, and kept out of the dice log so it isn't given away.
- **Buying back magical items:** a magical item sold to a merchant (a plus, or a power: rings,
  wands, scrolls) stays in the merchant's stock to buy back. The game destroys everything sold,
  and still does other items.

**Changed**
- **Templar's Ledger is now the Dark Sun Obsidian Edition Loader** (the Loader for short): the
  window's banner and title, the crash message in the game, and every page of the docs, which now
  call it what starts the game with the mod rather than a companion window.
- **The folder is `obsidian-edition` and the Python package `dsloader`** (they were
  `darksun-companion` and `dscompanion`). `python -m dsloader` runs the command line, and the
  tests workflow is `tests.yml`.
- **More kits that can't go together:** the Grove Warden can't dual to gladiator, nor a gladiator
  who duals to druid take it (its AC would add to the gladiator's own). The Swashbuckler,
  Crusader, Battle Mage and Mind Warrior, each giving a warrior's THAC0, can't go with one
  another. The Ravager and the Grove Warden can't go together: each has an AC of its own that
  betters with level, and they would stack. (Kits.)
- **The Stalker and the thief:** a human Stalker can't dual to thief, and a thief who duals to
  ranger isn't offered the Stalker kit, whose +15 to hiding would add to a thief's own skills.
  (Kits.)
- **EMS is off in the launcher's DOSBox settings:** GOG's settings turn it on, and its 64 KB page
  frame left the helper 1 KB of upper memory. The game uses XMS instead, and the helper gets a
  64 KB block more, with conventional memory unchanged (632 KB).
- **The leader's CHA at shops:** 5% off from CHA 18 and 5% more for each point after, to 40% at
  25 (it was 5% at 16 to 25% from 20). Shops pay 60% of an item's price when the party sells: the
  game paid all of it, which with the discount let anything bought be sold at a profit.
- **Fogbolt's icon is grey,** its cloud on Armor's grey tile rather than Charm Person's purple.
- **The Shinobi can learn Fogbolt,** a 1st-level spell on its list beside the game's five,
  offered at a level up and cast at the thief level less 5 as the others are. (Kits, with New
  wizard spells.)
- **The bone and obsidian axes weigh 30** (35 and 70 before), the most a weapon can weigh without
  being HEAVY. Either can now go in the off hand with another weapon, and both can backstab.
- **Removed: each turn's rolls in the game's dialogue window,** since the combat log shows them
  without stopping the game. (The "Show each turn's rolls" switch and `--popups` are gone.)

**Fixed**
- **The dice log stopped in a fight whose round order named someone it couldn't match** (the
  Defiler and a Slig in the arena's opening show). The turn's lines now pass over that entry.
- **The new spells' records shared memory with a stack:** the game kept a small stack where Cat's
  Grace, Erdlu Claw and Fogbolt's records are. The helper now moves it (and the monster kinds
  table) into its own memory as the game starts, which also makes room for the three new spells.
- **New preservers weren't offered their spells:** DONE on the creation screen gave the game's own
  starting spells instead of CHOOSE A SPELL. The check meant to leave START GAME's ready-made party
  alone read the character's status, which says Okay for a character being made too.
- **Stuck on the creation panel's KITS page:** a warrior given a second class on the last weapon
  page kept its KITS button, which opened a page with no kits whose KITS button opened it again.
- **A kit was lost on a new roll:** the die's new roll takes a kit away when the classes aren't
  the ones the panel last saw, which it learns from a click on a class.
- **The panel after a new race or sex:** the creation screen puts the default class back without a
  click, so a fighter was left with the game's VIEW SPHERES (which did nothing) where WEAPON SPEC
  belongs.
- **Starting gear the classes can't use:** a character of several classes started with each
  class's gear, what it couldn't wear in the backpack (a fighter/druid/thief's leather armour).
- **A missile weapon's line on the inventory screen** showed the weapon's own rate of fire and no
  specialization bonus (a staff sling specialist's `1D4`).
- **A helm's item box said AC BONUS:0** (beside its name's "(AC 1)") until it had been worn: the
  rule set the helms' AC only as the game added up a character's.
- **Doors with charges:** a door's box (or a mirror's, a crank's) could say `Charges: 10`, read
  from bytes that hold something else in scenery.
- **The Cloak of Protection was forbidden to druids:** its type counts for AC as armour does, so
  class restrictions took it for armour.
- **A polearm's item box ran out of the box:** the game's Polearm picture is 36 pixels tall where
  every other is 22 at most, so the damage line (Thornwall's, Linebreaker's, the bone polearm's)
  fell outside.
- **The Trustee stuck at "I have to get back to work":** the game makes him busy after a talk
  until his rounds bring him back to their first corner. When his rounds stalled, he stayed busy
  for good and never talked again.
- **Rows of the creation panel's weapon and kit pages took clicks only at their left:** each row
  is a copy of the game's AIR row, a button 33 pixels wide, so a click on the rest of a longer
  name (MYRMIDON, LNG SWORD) did nothing.

**Docs**
- **Kits in the docs, class by class:** the README's one table of kits is a table for each class,
  under its own heading, with the level each part of a kit comes at, its starting gear and what
  else a player should know (the classes and kits it rules out, where its choices are made). The
  player guide's class sections have the same rows.
- **The player's guide is now `PLAYER-GUIDE.md`** (it was `GUIDE.md`); the links follow.
- **A review of every page for this pull request's changes:** the Trustee's key in picking
  pockets, a cloak isn't armour, a new roll keeps the kit, the axes' weight, the Saves section,
  `cloud_saves` under More saves, and STORE and RECALL in the More character customization table.
- **A second review, after the combat log:** the overviews name the combat log, the six wizard
  spells, buying back and defilers' scrolls; the top README's overview is a short list linking to
  the full one; the turn pop-up's last mentions are gone; the kits' starting gear is said once, in
  each class's table; the Options tab's new spells box names all six, and its screenshot is
  retaken.
- **A third review, after the rename:** the full README puts **In the game** (the combat log
  first) before the Loader's window, its overview a list; the player's guide starts with the
  combat log; the patch notes put the game's changes before the Loader's; DEVELOPMENT.md has the
  combat log under How each part works and Room in the helper as its own section (they were in
  Kits), a split Shinobi table is whole again, and "viewer" is gone from the docs.
- **The polearms' icons** in the README's item tables (the bone and metal Polearm, Thornwall,
  Linebreaker) are redrawn at the 22 pixels the game now shows them at.

*Shortened: each change's full notes (addresses, measurements, how it was found) are in [this file as it was](https://github.com/daaki85/darksun-obsidian-edition/blob/7e18e937e583d95fc493d89cf157b7f8463ba85f/CHANGELOG.md), and how each part works now in the [development notes](obsidian-edition/DEVELOPMENT.md).*

## Pull request #43 ([merged 2026-10-14](https://github.com/daaki85/darksun-obsidian-edition/pull/43))

**Release**
- **Obsidian Edition 2.2.1:** the version is 2.2.1, with its notes in
  `release-notes/v2.2.1.md`, listed on the front page with the others.

**New**
- **A switch for the elves' and half-elves' looks:** "Elves have pointed ears, and half-elves
  figures of their own", in Graphics, on by default, from the next start. Off, elves are as the
  game draws them and half-elves the human figures in their own colours, as before 2.2.0.
- **A switch for Cilla's elf figure** in Graphics, on by default: off, she keeps the game's
  half-elf woman's figure, from the next start.
- **A switch for STORE and RECALL** under More character customization, on by default: off, the
  creation screen is the game's, from the next start.
- **Restore defaults** at the bottom of the Options tab sets every switch back, after asking.

**Changed**
- **The Options tab's headings are plain names** (In the game, Rule changes, More character
  customization, Expanded features, New content, Graphics, Controls, Game speed). One line above
  them says that everything applies in games started from the Ledger and that a switch marked
  "from the next start" waits for the game to be started again. The elves' and half-elves' looks
  come first in Graphics.

## Pull request #42 ([merged 2026-10-14](https://github.com/daaki85/darksun-obsidian-edition/pull/42))

**Release**
- **Obsidian Edition 2.2.0:** the version is 2.2.0, with its notes in
  `release-notes/v2.2.0.md` (pull requests #39 to #42), listed on the front
  page with the others; the patch notes say 2.2.0.

## Pull request #41 ([merged 2026-10-14](https://github.com/daaki85/darksun-obsidian-edition/pull/41))

**New**
- **STORE and RECALL on the creation screen,** as Baldur's Gate has them. STORE keeps the roll on
  screen (the six scores and the die's total, the hit points and PSP); RECALL brings it back
  however many times the die has been rolled since, AC and damage with it. Changing the race,
  sex, classes or kit forgets it. (The two buttons are carved like the game's own, under the hit
  points. The dice log's ring is 84 entries, was 88, to make room in upper memory.)
- **Half-elves have their own figures** on the map and in fights, where the game drew the human
  ones. The man is built on the elf's figure, a little broader, with short fair hair, a linen
  shirt under a leather jerkin, green trousers, brown boots and small pointed ears. The woman is a
  little slimmer than the human woman, her golden hair in a bun, with pointed ears, a purple
  cloak, purple wristbands and red boots. Worn gear is drawn over them as on the figures they were
  made from (armour on his clothes, a worn cloak in place of her purple one, a shield on the
  forearm in a fight).
- **Elves have pointed ears,** walking and fighting, beside any helm.

**Changed**
- **The Options tab in four groups:** **Rule changes** (the game's rules closer to AD&D), **More
  character customization** (weapon specialization, kits, levels up to 10), **Expanded features**
  (the leader's CHA at shops, and **Improved thieving**: AD&D's thief skills, hiding to backstab,
  the cloak, boots and belt, picking pockets) and **New content** (now with the new wizard
  spells). The Thieves section is gone, its switches under Improved thieving; each switch keeps
  its setting.
- **Removed: P in a conversation** for picking pockets: Thieves' Tools are the way to pick a
  pocket. The game is no longer patched where the conversation window passes on a key, and
  DSCLOG's handler for it is gone.

**Fixed**
- **Cilla looks like the elf she is:** the game's own party gave her the half-elf woman's figure.
  She has the elf woman's now, in a new game and (from the next area) in one already begun.

**Docs**
- **Graphics** is the README's section for what the Ledger draws on the map (was "On the
  screen"), with a part for elves and half-elves. The Options tab's section has the same name,
  and DEVELOPMENT.md a section on how elves and half-elves are drawn.
- **The patch notes have a table of contents,** as their web page does.
- **The README in the Options tab's groups,** STORE and RECALL under More character
  customization and the new wizard spells first in New content. The guide's Options table and both
  READMEs' overviews follow, and the Options tab's screenshot is new.
- **Smaller:** the game's own party is under More character customization (its weapon specs and
  Cermak's kit) and points to Cilla's elf figure; the bracers and robes are parts of New items;
  "hiding to backstab" where the README said "the stealth rule"; DEVELOPMENT.md's "How each part
  works" follows the README's order; the patch notes' Thieves section is **Improved Thieving**.
- **The patch notes' items, one by one,** in four groups: magic weapons (fifteen, each with what
  it is, and the Elven Leader's Gythka +2), magic armour and worn items (Inixhide among them,
  missing before; Arrowbane and the Sunking Crown said not to be armour), other magic items (the
  Tome and Kalzith's six scrolls, by name) and mundane items (Thieves' Tools among them).
- **"Weapon type" throughout,** where the pages said "kind of weapon" or "weapon kind"; the item
  tables' Kind column is Type.

## Pull request #40 ([merged 2026-10-12](https://github.com/daaki85/darksun-obsidian-edition/pull/40))

**Docs**
- **Semyon as the game tells him:** the README called him "of the Veiled Alliance". In the game he
  is a slave tied up for asking after it, "much more of a scout than a warrior", who takes the
  party for the Alliance and asks to join. His section now says so, in his own words from the
  arena, as does the description in the Ledger's code.

## Pull request #39 ([merged 2026-10-12](https://github.com/daaki85/darksun-obsidian-edition/pull/39))

**New**
- **Two new wizard spells, Erdlu Claw and Fogbolt, and Cat's Grace is a spell of its own.** Erdlu
  Claw (1st level): for 5 rounds a caster level, natural and unarmed attacks do 1d6+1 where that's
  better (or Body Weaponry's and Animal Affinity's dice +1), are +1 to hit and count as a +1
  magical weapon. Fogbolt (1st level): a dark grey bolt of its own that needs a clear line to its
  target; for 2d4 rounds unless saved against, -3 to the fogged creature's attacks and +2 to
  attacks on it. (New wizard spells, was Cat's Grace.)
- **The three spells are spells 196-198,** learnt, listed, cast and shown on the Effects screen
  like the game's own, each with its icon, description and sounds (Cat's Grace Haste's, Erdlu
  Claw Shocking Grasp's, Fogbolt Fog Cloud's). Cat's Grace no longer takes Flaming Sphere's
  place, and Magic Missile's bolt stays blue. Who knows them is kept in the character's sheet.
  (The dice log's ring is 88 entries, was 96, so the helper still fits in upper memory.)

**Changed**
- **Multiclass hit points follow Demihuman Deities (TSR 1998):** CON's bonus goes on every hit die
  (a warrior's +3, +4 if one of the classes is a fighter, gladiator or ranger, else at most +2),
  and the running total is divided by the classes. The rule had divided CON's bonus, which the
  game counts once a level of the highest class, by the classes again. (A fighter 9 / preserver
  10 / thief 10 with CON 18 got 12 hit points from CON, now 38.)
- **The level-up weapon window shows the weapons:** a bigger window with each weapon type's
  inventory picture, six to a row, in place of the names, those the character can't pick greyed.
  Pointing at one names it (SPECIALIZE IN / DAGGER, or EXPERT IN for a ranger or Battle Mage), as
  CHOOSE A SPELL names a spell. (Also on becoming a warrior by DUAL.)
- **View Character labels the saves and adds MOVE:** the five saves each have their label (PPD,
  RSW, PP, BW, SP, as on the inventory screen) in place of one SAVE line. THAC0 moves down beside
  PSI, and MOVE is new, beside HP.
- **Rangers and Twin-blades fight with two weapons at no penalty only in light armour:** every
  piece worn, a helm too, of leather or of no material. In other armour they take AD&D's -2 and
  -4, as anyone does; the dice log and the Characters tab say the same. A Justifier has no penalty
  in any armour, a bonus of its own. (The two-weapon rule.)
- **Cermak is an Arcanist** in the game's own party, his gear and hit points as the game gives
  them. Gerakis has no kit. (Kits.)
- **Removed: boots no longer give a move in a fight.** The rule was a leftover from trying out
  changes to items. Its switch is gone, boots are plain "Boots" again (games with "Boots
  (Speed+1)" get the game's names back), and the Characters tab's move shows only a kit's extra
  (the Stalker's).

**Fixed**
- **A save line read as if the save succeeded** ("Thrikreen saves vs Fogbolt ... -> failed"). It
  is now the creature's saving throw, then the result: `Wild Mul's saving throw vs Fogbolt from
  Daaki (spell): d20 = 16, needs 14 (35% to save) -> saved`. "Cannot save" and "saves
  automatically" read `none allowed (cannot save) -> failed` and `not needed (saves
  automatically) -> saved`.
- **The dice log showed XP for every kill,** from the creature's sheet, even where the party gains
  none (the arena's opening fight). A kill now reads "Rampager is killed"; XP shows only on the
  "XP: ..." line, when the party's XP really goes up.
- **EXIT on CHOOSE A SPELL did nothing** when a new preserver picked its starting spells (or a
  human its spells on becoming a preserver): the window only opened again. EXIT now ends the
  picking, and the spells left are the game's own starting spells, less any picked.
- **The game's own party had to pick spells:** starting with no party made, Cermak and Cilla were
  put on CHOOSE A SPELL. They keep the game's spells again; only a character made on the creation
  screen (still New) picks.

**Docs**
- **The new spells' screenshots:** their three descriptions, the Effects screen with Cat's Grace
  and Erdlu Claw, and Fogbolt's bolt replace the two Cat's Grace pictures. The Options tab and a
  spell's end-of-turn window (a Fogbolt, where it was a Cone of Cold save) are retaken.
- **A review of every page:** the README's main screenshot (the arena's opening show's dice log)
  is retaken without the kill XP, and the Options tab's with every rule switch. The README gains a
  Characters tab section, the missing "Scores and hit points as rolled" in its contents, a clearer
  list of what play writes to the game folder, and the kits' details in one list; notes on how
  things were tested and the old release names are gone. The guide has its first pictures (the
  dice log, the weapon window) and no longer says the game's own party has no weapon specs.
  DEVELOPMENT.md points to the README for the kits' table, says what the helper's memory is now,
  and drops the kits' build diary.
- **Screenshots retaken where they had fallen behind:** the inventory, the tome, the game's own
  party (the off hand at one attack a round, not 1.5), the creation screen's weapons page (the
  scores' total under CHR), the gear boxes (plain boots), the figures' gear (now with shadows),
  Kalzith's shop (the CHA discount) and the Options tab (no boots switch).

## Pull request #38 ([merged 2026-10-10](https://github.com/daaki85/darksun-obsidian-edition/pull/38))

**Release**
- **The release zip is `Dark-Sun-Shattered-Lands-Obsidian-Edition-<version>.zip`,** unzipping to
  a folder of that name, to match the releases' title (it was `Obsidian-Edition-<version>.zip`).

## Pull request #37 ([merged 2026-10-10](https://github.com/daaki85/darksun-obsidian-edition/pull/37))

**Release**
- **Obsidian Edition 2.1.1:** the version is 2.1.1, with its notes in
  `release-notes/v2.1.1.md`, listed on the front page with the others.
- **Releases are titled "Dark Sun: Shattered Lands - Obsidian Edition"** and the version, rather
  than "Obsidian Edition" alone.

**Fixed**
- **The dice log missed character creation rolls:** the die rolls a whole character many times
  while it tumbles, more than the log could read, so abilities often came as "its rolls came too
  fast to record". The helper now keeps each ability's last four 4d4, and the log reads them when
  the die stops; the rolls missed meanwhile are no longer mentioned.
- **Raising CON on the creation screen didn't raise the hit points** (lowering it could lower
  them): the game only kept them within the new range. A change of CON now adds or takes off its
  bonus for every level, as the game counts it. (Scores and hit points as rolled.)

## Pull request #36 ([merged 2026-10-09](https://github.com/daaki85/darksun-obsidian-edition/pull/36))

**Release**
- **Obsidian Edition 2.1.0:** the version is 2.1.0, with its notes in
  `release-notes/v2.1.0.md` (pull request #35), listed on the front page with
  the others.

## Pull request #35 ([merged 2026-10-09](https://github.com/daaki85/darksun-obsidian-edition/pull/35))

**New**
- **Scores and hit points as rolled:** on the creation screen a click raises a score only while
  the six add up to no more than the die gave, so lowering one frees points for another, and a
  click on the hit points does nothing. Under CHR the screen shows the six's total and the die's
  (`SUM:99/101`); a new class that raises a score to its minimum raises the die's total with it.
  The dice log adds each roll's total. (A new rule, on by default, with its own box on the Options
  tab. No interrupt vectors were left, so the new sites share the one for choosing a preserver's
  spells, with a site number after the `INT`.)

**Changed**
- **Removed: turning the mouse wheel no longer scrolls the map** (the Ledger's Windows mouse hook
  is gone); pressing the wheel and dragging still does.

**Fixed**
- **A click on a score on the creation screen stopped the game** (since 2.0.0): the Mind Warrior's
  PSP check at the end of the game's PSP routine returned with interrupts off, and nothing turned
  them on again. The flags are now put back.

**Docs**
- **Patch notes** (`PATCH-NOTES.md`, and `patch-notes.html` as a page with a copy-as-Markdown
  button): every change from the original game, laid out as patch notes to share online. Linked
  from the front page.

## Pull request #34 ([merged 2026-10-09](https://github.com/daaki85/darksun-obsidian-edition/pull/34))

- This changelog: pull request #33 marked as merged, with its date and link.

## Pull request #33 ([merged 2026-10-09](https://github.com/daaki85/darksun-obsidian-edition/pull/33))

**Release**
- **Obsidian Edition 2.0.0:** the version is 2.0.0, the first release under
  the new name, with its notes in `release-notes/v2.0.0.md` (pull requests #31
  and #32), listed on the front page with the others.

## Pull request #32 ([merged 2026-10-09](https://github.com/daaki85/darksun-obsidian-edition/pull/32))

**Docs**
- **All the documents reviewed:** the front page and the README name AD&D's class tables, the
  leader's CHA and the robes among the rules and items. The README's rule count (21), item and
  price tables and Kalzith's shop are up to date. The guide's gladiator AC (with or without
  armour) and the game's priest THAC0 are corrected, and its "What the Ledger shows you" (which
  the quality of life table covers) is gone. DEVELOPMENT.md's kits are no longer "being built",
  its parts follow the README's order, and the shop's NO DEAL! and the CHA rule's check are there.

## Pull request #31 ([merged 2026-10-09](https://github.com/daaki85/darksun-obsidian-edition/pull/31))

**New**
- **Kits:** a character of one class may take one of three kits for its class, or none, on the
  creation panel's new KIT page (KITS, at the end of the panel's pages), NO KIT first, the rows
  not chosen greyed as the spheres' are. (DEVELOPMENT.md has how they are built, each effect's
  hook among them; the probes are listed in `gamepatch.py`.)
- **What the kits do:** the Myrmidon, Sentinel and Ravager (fighter); the Arena Champion,
  Twin-blade and Brute (gladiator); the Stalker (ranger); the Assassin (thief); the Grove Warden
  and Wanderer (druid); the Lifebinder's weapons, and the Shinobi's weapons and armour.
- **Kits' THAC0:** the Swashbuckler, Crusader, Battle Mage and Mind Warrior get a warrior's THAC0,
  the Scholar's is 1 worse (a new probe at the end of the game's THAC0 routine). The
  Swashbuckler's −10 to every thief skill is named in the dice log's thief skill lines, as the
  Assassin's now is.
- **Kits' spell slots:** the Arcanist's wizard slots are 1 more at each spell level, the Battle
  Mage's and Crusader's 1 fewer, the Elementalist's a level behind, and the Seeker's and
  Justifier's priest slots their own tables. The Ledger's Spells tab counts them the same way.
- **Kits' PSP:** the Mind Bender's telepathy powers (the defence modes too) cost 2 PSP less to use
  and keep up and its psychokinesis 2 more; the Kineticist's the other way about.
- **Kits' healing:** the Healer's Cure Light, Serious and Critical Wounds heal 1 more a die, and
  the Lifebinder's cures heal a die more. The dice log shows each.
- **The Battle Mage** casts though hit earlier in the round (the game stops anyone else), and holds
  nothing in the off hand.
- **Kits' casting level:** the Seeker casts at its ranger level less 5 and the Justifier less 9 (a
  ranger's: less 7), which also lets a 6th-level Seeker choose 1st-level priest spells.
- **Rangers' casting level:** a ranger's spells last and do damage as cast at its level less 7, as
  the spell levels it may cast already count it. The game took the whole ranger level. (A rule, on
  by default.)
- **The Shinobi's spells:** preserver spells from 6th thief level on the Seeker's slots, cast at
  the thief level less 5, from its own list of 14. One is learnt at each level up from 6th, on
  CHOOSE A SPELL, which shows its spells only; none from scrolls.
- **The Scholar** learns a spell more at each level up: CHOOSE A SPELL comes up twice.
- **The Battle Mage's weapon and armour:** it wears light armour (leather, or none) and casts in
  it. With weapon specialization it chooses one weapon spec (long sword, club, dagger, short
  sword, mace, axe or pick) on the weapon pages, may use those weapons as well as a preserver's,
  and attacks with them at expertise's rate, 3/2 a round (2 from 7th level).
- **The Elementalist's second sphere,** chosen on the CLERICAL SPHERE list once the kit is taken:
  its spells known from the start, cast at its cleric level, and its weapons allowed as well as
  its own sphere's.
- **The Seeker's weapons** are its sphere's, as a cleric's of that sphere, but for the bow.
- **Kits' hit dice and PSP:** the Battle Mage rolls a d6 for hit points, the Mind Warrior a d8 with
  a tenth fewer PSP (rounded down), and the Arcanist a d3, at each level up and on the creation
  screen. Choosing or taking back one of these kits rolls the hit points and works out the PSP
  again, which the game did only on a click on a class.
- **A kit sleeps when a human dual-classes** (DUAL on a portrait's menu), as the class it came
  with does, and wakes, gifts and costs, once the new class's level passes the old one's.
- **Classes a kit bars on dual-classing are greyed on the DUAL window:** a Seeker or Justifier
  can't become a cleric or druid, nor a Shinobi a preserver (their slot tables would replace the
  new class's). The Swashbuckler, Crusader, Battle Mage and Mind Warrior take no warrior class
  (they have a warrior's THAC0). An Arena Champion or Sentinel takes no druid or preserver (no
  shield), and a Brute no psionicist or air cleric (no two-handed melee weapon).
- **Weapon specs are weapons learnt for good,** while the class or kit that gave them is awake: no
  kit forbids a weapon type the character specialized in (but for the off hand's rules).
- **A human who becomes a preserver picks its two spells** on CHOOSE A SPELL (1st level only), not
  Grease and Magic Missile.
- **Kits for a human's new class:** after DUAL, the game's three-choice menu asks for the new
  class's kit (**KIT: NONE**, then its kits, leaving off one barred by the other classes or kits),
  and a new Elementalist's second sphere. With weapon specialization, a new fighter, gladiator,
  ranger or Battle Mage then picks the weapon types it is due.
- **The Effects screen a page at a time:** its lower panel has room for five lines, too few for
  three kits and a gladiator's weapon specs.
- **A new preserver picks its starting spells** on CHOOSE A SPELL when DONE is clicked on the
  creation screen (two 1st-level at 1st level, four at 2nd, four and two of 2nd level at 3rd; a
  Scholar one more a level), in place of the ones the game handed out.
- **The Stalker hides in shadows indoors** with its full chance (the stealth rule halves a
  ranger's indoors).
- **Starting gear fitted to the kit,** changed while the character is new: a Shinobi's long sword
  becomes a bone short sword, a Brute's a bone great axe, a Seeker's one of its sphere's material.
  A Ravager's shield is taken away, an Arena Champion's off-hand club becomes a shield, and a
  Battle Mage's quarterstaff its weapon spec's weapon. A Myrmidon also gets a plain weapon of its
  second weapon spec (in the backpack; a bow in the missile slot, with arrows), a Ravager a second
  of its weapon for the hand its shield left (none for a two-handed one), and a Brute's club is
  left behind.
- **Two magic robes** for preservers, psionicists and druids, worn on the chest and not armour
  (they cast in them; their AC with no armour worn, as bracers'). The **Ashen Robe** (+1 AC, +1 on
  saves against spells) is Kalzith's, worn, sold and left when he is killed. The **Veiled Robe**
  (+2 AC, +1 on every save, a wizard slot more at spell levels 1-3) is sold by Kel.
- **Charges in an item's box:** a wand, the Storm Ring or a necklace shows the charges left
  (`Charges: 50`).
- **Preservers' INT:** AD&D's table gives a preserver a chance to learn a spell from a scroll (35%
  at INT 9 to 100% at 24; a failed try uses the scroll up) and caps the spells of each level it may
  know (6 at INT 9, all from 19), which also limits CHOOSE A SPELL at a level up. (A rule change,
  on by default.)
- **The leader's CHA at shops:** the party leader's CHA lowers what shops ask, as Baldur's Gate's
  table has it (5% at CHA 16 to 25% from 20), in the price shown, the price charged and the
  greying of what the party can't afford; selling unchanged. (A rule change, on by default.)
- **AD&D's class tables:** AD&D's XP tables (a gladiator's and ranger's 2nd level 2,250, a
  thief's 1,250; the game had a gladiator on the fighter's), priests' THAC0 (2 better every 3
  levels from 4th; the game's from 3rd) and spell slots (AD&D's priest table for clerics and
  druids, its wizard table for preservers). (A rule change, on by default.)

**Changed**
- **The mod is now Obsidian Edition.** Templar's Ledger stays the name of its companion window.
- **Kalzith wears his Ashen Robe, Cloak and Quarterstaff from the start** and sells them with his
  scrolls (the game's shops sell all a merchant carries, worn or not).
- **The helper loads into upper memory again,** leaving the game 62 KB more conventional memory
  (632 KB free, was 570). The dice log's ring buffer now follows the helper in a segment of its
  own, so the helper's image is 40 KB (was 63).
- **Two weapons:** the off hand attacks once a round, whoever holds it; the extra attacks (the
  game's 3/2 for warriors, specialization's, the kits') are the main hand's.
- **A kit for each class:** the kit byte keeps two bits for each of a human's classes, so a human
  who changes class can have up to three kits. Every kit rule asks for each kit the character has
  awake, and the Effects screen lists them all.
- **The Arcanist casts two preserver spells in a turn** in a fight: its first doesn't end the turn
  (a hit still keeps it from a second). Its drawback is a d3 hit die (a preserver's is a d4), in
  place of −2 CON.
- **The Crusader and Mind Warrior** have a warrior's extra attacks in melee, 3/2 a round from 7th
  level of the kit's class, with weapon specialization on or off (the DAM lines and the Ledger's
  party view show them too).
- **The Ravager's base AC** is described only up to 10th level, the highest the game goes.
- **Room in the helper:** the dice log's ring holds 96 entries (was 128) and the text buffer is 4
  KB (was 8), for the kits' code. The helper's interrupts are now 8Ch to FEh (and 60h to 65h); the
  message when they are in use says so.

**Fixed**
- **A kit or a second sphere could change a sound:** the game reads two sound numbers on the
  character sheet as words, and the kit and second sphere sit in their high bytes. They are read a
  byte each now.
- **Arena crash after a kill (hardened):** DOSBox could close as a creature died in a fight.

**Docs**
- **The player's guide** (`GUIDE.md`), new: the game's rules as its code works them and the mod's
  changes, laid out like the game's rule book, with the tables, and no spoilers. It was rewritten
  to tell how the mod plays, with its default options and a "Without the mod" note where a switch
  changes the game's own; the manual's comparisons, race and class list and unchecked hot keys
  are gone.
- **The player's guide, more:** the quality of life changes in a table; each kit's starting gear;
  the kits' spell slots and the Shinobi's spell list; the preservers' and priests' spells by
  level, sphere and class (from the game's spell records); things worth knowing in play; the
  races' ranges of scores and why a half-giant's penalties give the Dark Sun book's caps; a short
  description of who takes each kit on Athas; the Battle Mage's 3/2 attacks (2 from 7th level).
- **The player's guide by class:** for each class, how it plays, what the mod changes, its weapons
  and armour, its kits, starting gear and races, every multiclass combination (from the game's
  creation tables: gladiators never multiclass), how a human dual-classes into or out of it (from
  the game's DUAL check) and the magic weapons it can wield.
- **The README reorganised:** what the game does on its own under How the game works, every rule
  change under Rule changes, sub-headings for Kits, the item box charges under In the game,
  addresses left to DEVELOPMENT.md, and every section in the contents.
- **Kits that can't go together** lists only pairs that can meet: the Arena Champion and Sentinel
  clash only with the Shinobi (README, guide).
- **Smaller:** the Warden's Plate's AC explained (12 points better as a set, not "AC 11"); the
  Kits switch no longer says half the kits work; the front page names the kits and INT among the
  rules, and what has changed since 1.2.0; DEVELOPMENT.md has how kits are built (room in the
  helper, the sheet's kit byte, the creation page, each effect's hook) and a summary of the
  patched game's interrupts, with `gamepatch.py` as the list.

*Shortened: each change's full notes (addresses, measurements, how it was found) are in [this file as it was](https://github.com/daaki85/darksun-obsidian-edition/blob/7e18e937e583d95fc493d89cf157b7f8463ba85f/CHANGELOG.md), and how each part works now in the [development notes](obsidian-edition/DEVELOPMENT.md).*

## Pull request #30 ([merged 2026-10-08](https://github.com/daaki85/darksun-obsidian-edition/pull/30))

**Release**
- **Templar's Ledger 1.2.0:** the version is 1.2.0, with its notes in
  `release-notes/v1.2.0.md` (pull requests #19 to #29), listed on the front
  page with the others.

## Pull request #29 ([merged 2026-10-08](https://github.com/daaki85/darksun-obsidian-edition/pull/29))

**Changed**
- **A ranger's bow is its own:** a multiclass ranger may use bows whatever its cleric sphere allows
  (a fire cleric/ranger, whose sphere allows only obsidian). A human ranger turned cleric gets the
  bow back with its chosen weapon spec once the cleric level passes the ranger's. Before, its bow
  expertise was there but no bow could be readied. (Class restrictions.)

**Docs**
- **What it does,** on the front page and in the guide alike: what the Ledger shows of the game's
  hidden rolls, how it brings the rules closer to AD&D, what it adds to Athas and on the screen,
  and its quality of life changes.
- **Two weapons** is a section of its own, beside Thieves and Saving throws (the game's rule, then
  AD&D's penalties), rather than under The dice log.

## Pull request #28 ([merged 2026-10-08](https://github.com/daaki85/darksun-obsidian-edition/pull/28))

**Changed**
- **Warriors shoot faster from 7th level** with a missile weapon they haven't specialized in, as
  their melee goes from 1 to 3/2: a bow 3 a round (was 2), a sling, staff sling or chatkcha 3/2
  (was 1). Specialists keep their rates, a step ahead at every level.
- **The Options tab:** a **Thieves** section of its own, after Rule changes, with AD&D's thief
  skills, hiding to backstab (and the cloak, boots and belt) and picking pockets (and the P key);
  the weapon specialization box is shorter. The arena's ring goes with New items, magical and
  mundane, its own box gone. The red rings are under Controls, with Tab and Enter; scrolling with
  the right button is a line under the mouse wheel's.
- **The Ledger's window:** Show details and Show unlabelled rolls are on the Dice log tab, above
  the log. Save layout and Reload layout are on the Memory tools tab, leaving the top row to
  starting the game, its window, the text size and Reconnect. A byte's decoding has its own line.
- **Smaller:** "Not connected" says to start the game with Start the game, not a command-line
  option; a character's card leaves out empty lines (a non-warrior's weapon specs).

**Docs**
- **The guide reorganised:** Every magic item and Every mundane weapon under Item tables;
  Suggested system requirements under Requirements, linked from Game speed; Picking pockets moved
  to Thieves; weapon specialization tidied ("weapon spec" throughout, every ranger's bow expertise
  said first); the two Two weapons sections one; the Effects screen's click under Controls.
- **The guide read through:** the game's own saving throws explained once, under Saving throws;
  the crash sections one; Show Save with the practice program under Without the game; the
  Characters tab's card as a list; the backstab table with the new weapons (a bone axe and a pick
  can backstab); sixteen rule changes, not fifteen; technical notes moved to DEVELOPMENT; old-save
  notes gone.
- **Screenshots retaken with the game installed** (its title lettering, portraits and figures):
  the dice log, the Dialogue tab, the practice program and a thief's card. The backstab table is
  checked against the game's item data (named long swords weigh 10 to 40).

## Pull request #27 ([merged 2026-10-07](https://github.com/daaki85/darksun-obsidian-edition/pull/27))

**Changed**
- **No bow to choose for a ranger** at creation, nor in the catch-up pick at a level gained:
  every ranger has expertise with the bow already.

**Docs**
- Where a ranger's bow expertise and missile weapons' rates show, and the Options tab's weapon
  specialization box, mention them.

## Pull request #26 ([merged 2026-10-07](https://github.com/daaki85/darksun-obsidian-edition/pull/26))

**Changed**
- **Missile specialists shoot faster:** a fighter or gladiator with a chosen bow shoots 3 a round,
  then 4 from 7th level; a sling, staff sling or chatkcha 3/2, then 2 (AD&D's specialist's rate
  for the sling, a step above it for the others). A grand master shoots once more a round, as in
  melee. Before, missiles kept the game's rate. (Weapon specialization. The Characters tab shows
  each missile weapon's rate.)
- **Rangers and the bow:** every ranger has expertise with the bow on top of the weapon type it
  chooses, and a ranger's expertise with a missile weapon gives the same rate of fire, with no
  other bonus.

**Docs**
- **Attacks a round:** a table in the guide by skill (non-warriors, a weapon type not chosen,
  expertise, specialized, mastery, grand mastery) and level, for melee, bows and the other missile
  weapons.

## Pull request #25 ([merged 2026-10-07](https://github.com/daaki85/darksun-obsidian-edition/pull/25))

**New**
- **Bone and obsidian great axes and a bone dagger,** each with an icon. A warrior's starting
  great axe is now bone (obsidian for a fire or earth cleric), and a water cleric's starting
  dagger bone. Water and fire clerics' warriors can now choose the great axe, and water clerics'
  the dagger.
- **Replacements for what breaks:** the Weapon Merchant sells great axes in all three materials,
  the metal pick and the bone dagger. Jark sells bone and obsidian great axes and the bone dagger,
  and every Wild Mul carries a bone great axe. Kel sells two sets of Thieves' Tools.
- **Defilers leave a body:** each of the game's two kinds of defiler carries a dagger, one
  obsidian and one bone. The game leaves no body for someone who carried nothing.
- **Mindshard from Maris's pocket:** a thief can lift it, as Shadowseeker and Gutterknot, for 200
  XP.

**Changed**
- **One box for the new items:** the Options tab's four item boxes are one, **New items, magical
  and mundane**. The arena's ring keeps its own box, and the "Give thieving tools now" button is
  gone (Kel sells them).
- **Weapons off the allies:** Krikor's bone axe, Uskuye's metal great axe and Lt. Kwerin's metal
  pick are gone; the Weapon Merchant sells the metal ones.
- **The Sunking Crown** gives Protection from Evil, not the 10' Radius one.

**Fixed**
- **The game's Sling +1** (in a chest) showed a blank icon: its picture was missing from the
  game's data. It now has one, the Sling's with a glow.

**Docs**
- **Item icons** in every item table of the guide.
- **[Every magic item](obsidian-edition/ITEMS.md#every-magic-item)** and **[Every mundane
  weapon](obsidian-edition/ITEMS.md#every-mundane-weapon):** each item, the game's and the
  Ledger's, with its bonus or power and who sells or carries it; the magic weapons of each weapon
  type for weapon specialization.
- **Mundane items** in a table of their own in New items, and the Ledger's weapons in the acid
  saving throw table.

## Pull request #24 ([merged 2026-10-07](https://github.com/daaki85/darksun-obsidian-edition/pull/24))

**New**
- **Magic weapons for the classes that had too few,** each with an icon and a story from Alagorn:
  - **Galefang,** a metal dagger +2 an air cleric can wield (a new item type: none of the game's
    daggers are an air cleric's), on the Rogue Shaman;
  - **Mindshard,** an obsidian short sword +1, on Maris, and **Stillwater,** a bone short sword
    +1, in the chest Chaya gives as her apology: a psionicist's, alone or with a cleric's;
  - **Linebreaker,** a metal polearm +2, on the Troop Leader, and **Thornwall,** a bone polearm
    +1, on the slave pens' weapon rack in place of one of its two plain ones (the rack gets an
    object of its own: the Lower Castle's is the same object).
  - Alagorn's weapons menu now has more items than a script has locals: the last are kept in the
    Ledger's flags.

**Fixed**
- **Drakejaw** (pull request #23) was never on its Magera: the game read its own Gemfields region,
  not the Ledger's copy, which DSCLOG now opens instead.

## Pull request #23 ([merged 2026-10-07](https://github.com/daaki85/darksun-obsidian-edition/pull/23))

**New**
- **Three magic axes,** each with an icon and a story from Alagorn:
  - **Drakejaw,** a bone axe +1, on one of the Magera guarding the wagon's prisoners (he gets an
    object of his own);
  - **Glasshewer,** an obsidian axe +2, on the elven slavers' Templar;
  - **Headsman,** a metal great axe +2, in the arena Announcer's stash.
  - Alagorn's weapons are told by a copy of his script 213 (222), so no script overflows the
    game's script buffer.

**Changed**
- **The Elven Leader's Gythka is +2** (was +1). It also no longer takes Kreenfang's icon, which
  any Gythka +1 did.

## Pull request #22 ([merged 2026-10-07](https://github.com/daaki85/darksun-obsidian-edition/pull/22))

**Changed**
- **Cermak, of the game's own party, specializes in the long sword and the axe** (was the club),
  which count once his gladiator levels do again.

## Pull request #21 ([merged 2026-10-07](https://github.com/daaki85/darksun-obsidian-edition/pull/21))

**New**
- **The Tome of Understanding:** Father Garyn's gift when the party brings him the ranike pith.
  Read like a scroll (right-click it, click its icon), it gives the reader a point of WIS for good
  (at most 25) and is used up. It is the game's book, with a night-steel cover and an emblem in
  the fire colours of its magic items.
- **The game's own party is made ready for the rule changes,** for a new player who presses START
  GAME. Gerakis specializes in the long sword and the gythka and carries a bone gythka in place of
  his club; K'ratchek specializes in the chatkcha; Cermak in the long sword and the club. Cilla, a
  druid who can't wear armour, has her leather armour taken away and knows Armor instead.
- **The Warden's Plate,** plate mail +1 in four pieces: the Helm on Dagolar's body (Cloak of
  Bravery while worn), the Arms in the Lower Castle's treasure chest with Dark Flame, the Legs in
  the Gemfields' chest, the Chest on Balkazar's body (Resist Fire while worn). Plate is AC 3 chest,
  2 arms, 2 legs (DSCLOG's new item types), each +1; the helm is the game's metal helm +1. Each
  piece has an icon of its own and is drawn on the figures. (The magic weapons' switch.)
- **The Cloak and Boots of Elvenkind,** for thieves and rangers only (multiclasses too). The cloak
  is the Elven Leader's gift with his Gythka +1; the boots are in the buried chest of Kel's
  caravan. With the hiding rule, the cloak's wearer hides in shadows on 95 or less under the open
  sky and 90 under a roof (not halved by the light), and the boots' wearer moves silently on 95 or
  less. Their item boxes say so (`Hide 90-95%`, `Move 95%`). (The magic weapons' switch.)
- **The Flame Blade,** an obsidian long sword +1 in the pack of the Hot Springs' Templar. Its
  blade casts the fire clerics' Focus Heat on what it hits (2d6 fire, a save for half), as the
  game's Dark Flame does Burning Hands. Obsidian, so a fire cleric can wield it. (The magic
  weapons' switch.)
- **Alagorn knows every new magic item,** each in the menu the game would put it in: the Flame
  Blade, the Warden's Plate (a part of Haldren's story for each piece), the Cloak and Boots of
  Elvenkind, the Bracers of Defense, Arrowbane, the Sunking Crown, Inixhide, the Rings and Cloak of
  Protection and the Tome of Understanding. There is one story for each kind, as with the game's
  own items: the four pairs of bracers share one, and so do both rings. His clothes, rings and
  other items are told by copies of his script 212 (220 and 221), so no script overflows the
  game's script buffer.

**Changed**
- **The world's new items are in the game's own data,** not added while you play. The launcher
  writes them into their people's and chests' objects, so a new game makes them where they belong.
  The slave pens' items (Kurzak's Shadowseeker and helm, Legcrusher's armour, Pehtucl's cloak and
  ring) and Kreenfang (the arena's dead body's gythka) are in the data too. The Boots of Elvenkind
  are in the buried chest when it is dug up; the bone scale set's arm and leg pieces and helm are
  in the slave pens' chest with its chest piece; one Castle Guard and one Undermountain miner have
  objects of their own for their items. The Options tab's switches take effect from the next
  start, in regions not yet visited.
- **The Elven Leader gives the Cloak of Elvenkind himself,** after his Gythka +1, with a line of
  his own. When it can't be carried he leaves it on the ground beside him, as with the Gythka.
- **Grey's Scale's arm and leg armour are AC 3** (the game's are 2).
- **A new warrior with a staff sling keeps its shield,** as with a bow. Both go in the missile
  slot, and the game asks nothing of the hands for them; the shield went into the backpack before.
- **The magic weapons and Legcrusher's leather have names:** the Club +1 is Gutterknot, the Pick
  +1 Deepbiter, the Staff Sling +1 Windlash, the Short Sword +2 Greenbright and the Leather Chest
  Armor +1 Inixhide, each with a story from Alagorn. Greenbright is now on Arant, who holds the
  captured gladiators (the Elite Guards are only in the final fight). A thief can lift Gutterknot
  from Churrr's pocket for 200 XP, as Shadowseeker from Kurzak's.
- **A circlet and a crown, worn on the head and not armour:** Arrowbane, a silver circlet sold by
  Kel, keeps Protection from Normal Missiles on its wearer; the Sunking Crown, worn by Keldar,
  Protection from Evil, 10' Radius. Neither gives AC, nor stops bracers of defense or a
  preserver's spells. Each has an icon of its own and is drawn on the figures (a silver band with a
  stone; a gold band with points). (The magic weapons' switch.)
- **Bracers of defense give nothing with a helm on,** as with any armour. A shield and rings and
  cloaks of protection still go with them.

**Fixed**
- **Alagorn's clothes with none carried:** he said "no magic clothes", then "Ah, magic clothes",
  and showed an empty menu. The game's two nested tests for clothes are now kept.
- **Armor, spell 0, was missing from the Ledger:** the Spells tab left it out and the dice log
  would have named it "spell 0". The game numbers its spells from 0.
- **No manual check:** the dragon asking for a word from the manual when the party first leaves
  the sewers (the game's copy protection) no longer comes. The game goes on as if it had been
  answered.
- **The Ledger's window started with an error,** from an indentation slip in its Options code
  since pull request #20. A test now compiles every module.

**Docs**
- **The documents are shorter and better organised:** the front page gives an overview and only
  the latest pull request's news. The guide's dice log lines are grouped by topic, its internals
  moved to DEVELOPMENT.md (with the command-line use), and its new items described once. Released
  pull requests here are summarised.
- **The README's new items** are one item to a row, with the prices and the Options tab's boxes
  after the table. The ranger's row no longer names a fighter/ranger (the game has none).

## Pull request #20 ([merged 2026-10-07](https://github.com/daaki85/darksun-obsidian-edition/pull/20))

**New**
- **The new plain weapons in the world** (a new content switch, on by default). The Weapon
  Merchant and Jark sell the bone and obsidian short swords and axes and the obsidian mace, and the
  Weapon Merchant a plain metal short sword. Merzol, Krikor and Chaero carry one, and every Tari in
  the warrens, Renegade and Wild Mul has one as loot.
- **Bracers of defense** (a new content switch with the magic weapons, on by default): AC 6 on
  Mikquetzl, AC 5 on Wyrmias, AC 4 on Balkazar and AC 2 on Dagolar, 20,000 to 40,000. Worn on the
  arms, they give nothing while armour is worn on the arms, legs or chest, and are not armour to
  the class rules (a preserver casts in them).
- **Magic weapons of the weapon types the game has none of:** a Club +1 on Churrr in the warrens,
  a stone Pick +1 on one of the Undermountain folk, a Staff Sling +1 sold by the Bowyer and a metal
  Short Sword +2 on an Elite Guard. Each has an icon of its own and is priced as the game prices
  its own: the melee ones as its Obsidian Bloodwrath +1, 20,800 a plus; the staff sling as its
  Sling +1, 2,800.
- **Metal daggers, maces, great axes, picks and polearms,** which the game has none of plain: one
  each on Tobrian, a Templar of the slavers' camp, Uskuye, Kwerin and a Castle Guard. An earth
  cleric may now take the great axe and the polearm, and starts with a metal one.
- **Weapon specialization** (a new rule change, on by default). Fighters and gladiators specialize
  in weapon types (+1 to hit, +2 damage), fighters on to mastery at 5th level (+3, +3) and grand
  mastery at 9th (the damage die a size larger and an attack more); rangers take expertise. A
  warrior with a weapon of another type attacks at AD&D's plain rate.
  - Sixteen weapon types, chosen on the creation screen's new WEAPON SPEC pages, greyed as the
    game's disciplines are. A multiclass warrior's are limited to the weapon types it may use some
    weapon of, in any material (a fire cleric's obsidian long sword).
  - A new warrior starts with a plain weapon of its type in a material it may use. New bone short
    swords and axes, and obsidian ones for fire and earth clerics, since the game has only Kurzak's
    short sword and a metal axe; an obsidian mace pictured without Blackmace's glow; a plain great
    axe without the Great Axe +3's gem. A two-handed weapon puts the starting shield in the
    backpack.
  - A gladiator's 3rd and 4th (and any warrior's from before the rule) are picked at a level
    gained, in the game's own pop-up for a psionicist's new power.
  - The weapon types are listed on the Effects screen and counted on the DAM lines and in the dice
    log. The Characters tab lists each character's weapon types (`Weapons: long sword (grand
    mastery)`) and the attacks a round with each weapon held (`Attacks: 3/2 a round with Long
    Sword, 1 with Axe`).
- **Class restrictions** (a new rule change, on by default): psionicists, multiclass thieves,
  preservers, druids and clerics are held to their own limits on armour, shields and weapons
  whatever their other classes allow, the strictest winning. A multiclass preserver casts no
  spells in armour: its spell slots are headed NO SPELLS IN ARMOUR on the USE screen, and the
  Characters tab says "(no spells in armour)".
- **Multiclass hit points** (a new rule change, on by default): each level's die and CON's bonus
  are divided between a character's classes, as in AD&D, at creation and at every level. The dice
  log shows the share. Meant for a new game: ticked during one, a character's next level shares
  CON's bonus for all its levels.
- **Hit dice, the better of two** (a new rule change, on by default): every character's hit die is
  rolled twice, at creation and at each level, and the better roll kept. The dice log shows both.

**Changed**
- **The Ledger's magic items are priced as the game's own:** the Rings and the Cloak of Protection
  +1 15,000 (were 5,000), Leather Chest Armor +1 6,000 (was 3,000), Kreenfang 20,800 (was 18,000),
  as the game's Gythka +1. Ones already given are repriced.

**Fixed**
- **The Characters tab read the game as if every rule were off** in its THAC0, attacks and
  specialization lines. It now uses the rules ticked.
- **Character creation in the dice log logged every roll:** one click on the die rolls a whole
  character several times while it tumbles, and the log gave every one. When rolls came too fast
  to record, the hit point line took CON from an earlier one (37 logged where the game had 40).
  Now only the character the die stops on is logged, each ability and the hit points checked
  against the screen (`DEX 19 (its rolls came too fast to record)`).
- **"No hit point roll" on a level gained:** the dice log said the game rolls hit points only when
  a character's highest class level rises. It rolls for every new class level; a level that leaves
  the most hit points unchanged only added a fraction (the game divides the whole total by the
  classes).

**Docs**
- **The README is shorter** (2,974 lines to about 2,300). How each part works (the helper's
  interrupts, the game's offsets and flags), how the dice log works, what's known of the game's
  data and the development notes are in a new `obsidian-edition/DEVELOPMENT.md`, each README
  section linking to its part. "What it does" is a short overview. The thieves' skills and
  backstabs, and the saving throws, are each one section with their rule changes; the two-weapon
  rule sits with the dice log's two weapons. The new items are one section with a table, Kalzith
  and Semyon one of new people told as a player meets them, and the helms' and boots' rules one.

## Pull request #19 ([merged 2026-10-06](https://github.com/daaki85/darksun-obsidian-edition/pull/19))

**New**
- **View Character names the class that levels up next:** for a character of more than one class,
  the XP in brackets on the experience line names the class that reaches its next level there
  (`EXP:87230 (90000 Pr)`). A letter for each class, but Pr and Ps for preserver and psionicist;
  both are named when two level up at the same XP (`(20000 Pr/T)`), and a class already at the
  highest level never. One class is as before. (The patched game's `INT D2h`, where the game adds
  the bracket.)

**Changed**
- **Kalzith sells Shield and Burning Hands** in place of Magic Missile and Color Spray (3,000
  each), so none of his scrolls is one the game has (Color Spray's is in the sewers). Magic Missile
  and Color Spray scrolls he stocked before become Shield and Burning Hands, wherever they are.

**Fixed**
- **Kalzith's prices:** Blur 6,000 (was 3,000) and Haste 9,000 (was 12,000). They were taken from
  the game's scrolls with the spell numbers read one off (Wall of Fog's and Flame Arrow's). The
  game has no scroll of either, so they're its price for the spell's level, 3,000 a level. His
  stock is repriced when the Ledger next sees the game.

## Pull request #18 ([merged 2026-10-06](https://github.com/daaki85/darksun-obsidian-edition/pull/18))

**Release 1.1.0:** the version, its notes, and pull request #17 marked merged in the READMEs.

## Pull request #17 ([merged 2026-10-06](https://github.com/daaki85/darksun-obsidian-edition/pull/17))

**New**
- **Searching junk, hay and wardrobes in the dice log:** each search's roll, what it found, and
  how far the count of finds has got. A rat's bite or a falling pot shows its damage roll.
- **More saves:** 40 instead of the game's 10, on four pages of ten in the save and load window.
  PAGE 1 to PAGE 4 buttons sit under EXIT, and PgDn and PgUp go to the next page and the one
  before.
- **More characters:** 29 saved characters instead of the game's 19.
- **Rule change, items saving against acid:** a worn piece of armour or a held melee weapon the
  Rampager's acid or the Babau's corroding touch could destroy needs the easier of the game's
  number and AD&D's save against acid for its material, less its plus and 1 more for a magical
  power.
- **Rule change, rings and cloaks of protection as in AD&D:** of two rings only the better counts,
  and a ring gives no AC with magical armour. A cloak of protection does nothing with magical
  armour, metal armour or a shield in either hand; natural armour is fine.
- **A worn belt helps a thief:** +5 to picking pockets and opening locks, counted by the game's
  own lock picking and by the Ledger. Its item box says `Pick +5, Lock +5`.
- **Kreenfang and Shadowseeker:** the 2 handed Bone Gythka on the dead body by the stone arch in
  the arena is Kreenfang, a gythka +1. Kurzak's short sword is Shadowseeker, a short sword +1
  whose wielder sees the invisible.
- **Alagorn knows Kreenfang and Shadowseeker:** the Painted Badlands wizard who identifies magic
  items has each in his menus when the party carries it, with a story of its own.
- **200 XP for lifting Kurzak's sword:** the conversation says the thief lifts "a metal short
  sword" and receives 200 experience points, with the quest's sound, given by the game's own
  routine for a quest's XP.

**Changed**
- **Kalzith's scrolls at the game's prices,** 3,000 to 12,000 ceramic: the game's own price for a
  scroll of the same spell, else its price for the spell's level.
- **A monster's alignment in the Look box:** `THAC0 17 AL TN`, the alignment in two letters. The
  description in the dialogue window and the dice log's `Look:` line name it in words.
- **The Options tab's sections open and close:** each group of switches is under a heading to
  click, so the tab is short. Which are open is remembered.
- **The whole party walks as fast as the leader alone at the fastest game speed:** the Ledger's
  shadows and dust are drawn much more cheaply, and look the same.
- **Cloaks and boots say what they do:** with the cloak and boots bonuses on, their item box says
  `Hide +10` or `Move +10` under the name.
- **Boots are named "Boots (Speed+1)"** for the boots rule, so their extra move in a fight isn't
  mistaken for the item box's `Move +10`.
- **Plain cloaks, boots and belts cost 24** (the Leather Cloak was 20). Magic ones keep their
  prices.

**Fixed**
- **DELETE in the roster deleted the wrong character,** a bug of the game's own. It counted the
  row clicked from the top of the list, not of what was shown, so with the list scrolled down
  another character was deleted.
- **Kalzith's and Semyon's questions are asked once a talk:** a reply that doesn't end the talk
  leaves the list once chosen, as the game's own people's do, and is back the next time you talk
  to them.
- **The load window shows an empty page:** PAGE 2 to PAGE 4 did nothing in the load window when
  that page had no saves.
- **A shield on a figure walking side-on showed nowhere.** It is now held forward of the chest,
  its near half showing.
- Smaller: a character not yet played counted as not Okay, so a new thief's skills all showed 0
  on the inventory screen. The Look box showed an AC the Ledger worked out for another creature:
  the arena's first fight comes too soon after the opening one to tell them apart by the game's
  time, and a Slig showed the opening fight's Defiler's AC -9. The Ledger's new item pictures
  wiped an item's spell: changing an icon cleared four bytes of the item where the game's picture
  cache is two.

## Pull request #16 ([merged 2026-10-04](https://github.com/daaki85/darksun-obsidian-edition/pull/16))

**New**
- **Semyon breaks out with Scar:** recruit Semyon before the fight with Scar and take up Scar's
  offer to break out, and Semyon comes along to the slave pens with Scar's men. He fights the
  guards on the party's side and has a line of his own for the breakout.
- **Game speed on the Options tab:** the launcher gives DOSBox 20,000 cycles by default; GOG's own
  speed and 30,000 can be chosen. The companion's README suggests system requirements for each.
- **Faster walking with gear shown:** the party's figure pictures keep only the room their gear
  needs while walking.
- **New content switches:** Kalzith, Semyon, the cooked vulture, the slave pens' gear, a worn
  cloak's and boots' bonuses to hiding, and the Effects screen's click keeping a spell can each be
  switched off on the Options tab.
- **Crash reports:** when DOSBox crashes or the game stops with an error, the game's message stays
  on screen. The Ledger saves a report in `crash-logs` with how it closed, what was on screen, the
  switches, and the end of the dice log and dialogue.
- **The Trustee knows Semyon got away:** if Semyon broke out with the party and lived, the Trustee
  says so after the escape, instead of "Every single one" for all the pens.

**Changed**
- **Kalzith and the alarm:** while the escape's alarm sounds he has a line for the party and no
  talk, as the pens' other slaves do.
- **A vanished bone scale piece is written up:** the set is still given once a game and never
  again. Should the Bone Helm, or the arm or leg piece, vanish, the Ledger saves a report on what
  became of it in `crash-logs`, and the log says so.
- **Finding the Ring +1 is worth 50 XP** to whoever searches the Tied-up Prisoner's body, given as
  the game gives a quest's, once.
- **Picking pockets is with the Thieves' Tools only, by default:** the Options tab's switch is now
  about the tools, and P in a conversation is a choice under it, off unless ticked.

**Fixed**
- **A crash in the opening fight:** when the game couldn't make the first of two drawing areas of
  the map's view, it freed the second one anyway with a number it had never set.
- **The bone scale set in a second new game:** the Ledger remembered it as given across games, so
  a later new game never had it. It is now kept for each game.
- **Thieves' Tools clicked between turns** (as an area changes) stopped the dice log with an error.
- **The game's flags** were read and written through a null pointer at times. The Ledger's guard
  stopped the writes.
- **Crash messages readable:** a game that stopped in graphics mode left its error message
  invisible. The screen goes back to text before the message.
- From a review of the code:
  - **Clicks after Tab + Enter:** for a few seconds after Enter, anything the next character
    clicked could still count as the enemy chosen before.
  - **Kalzith and Semyon in fights:** people past the map's 256th thing were missing from the
    Ledger's list of who is in a fight, so they had no ring, no Tab, no HP lines and no "killed"
    line.
  - **A thief who went last and is next** after someone first who can't act lost their turn line
    and hiding roll.
  - **Two halved hits seen together** were put down to the first, and the second later logged as
    doing nothing.
  - **The mouse wheel's watch** (Windows) was started again on every reconnect without stopping
    the last one.
  - **Kalzith only with his object:** a copy of the game whose objects lack what he is made from
    no longer gets his scripts, and a clash over his scrolls' pictures no longer loses every icon.
  - **Speed:** the rings' and dust's colour tables are worked out once for a palette, not every 30
    seconds.

**Docs**
- **The READMEs reorganised,** each with a table of contents: the guide's sections grouped as the
  Options tab is, the window's guide beside how to start it, the memory-mapping steps under
  Development. This changelog moved out of the main README into its own file.

## Pull request #15 ([merged 2026-10-04](https://github.com/daaki85/darksun-obsidian-edition/pull/15))

**READMEs after pull request #14:** the changelog, the cooked vulture quest and its screenshot, and
the new log lines.

## Pull request #14 ([merged 2026-10-04](https://github.com/daaki85/darksun-obsidian-edition/pull/14))

**New**
- **What the party wears, on the map:** each character's figure shows their weapons and shields,
  bow and quiver on the back, armour, helms as circlets, cloaks, boots and belts, walking and
  fighting. It changes as soon as their gear does.
- **Kalzith, a defiler in the slave pens:** a slave the templars put in the arena now and then,
  kept in a pen of his own, with a face of his own.
- **Semyon in the slave pens,** once he has left the arena: in a pen of his own above Kalzith's,
  with his own conversation.
- **Dinos and the Trustee know about them:** their "who else is in here" questions also ask about
  Kalzith, and about Semyon once he is in the pens. If either is killed, they speak of him as of
  the game's dead.
- **Shadows under every figure on the map:** each living creature's outline, laid down toward the
  lower right, see-through and in the floor's own colours. They are drawn on the floor before the
  walls and figures, so everything in front stands on them.
- **Scrolling the map with the mouse:** pressing the wheel and moving drags the map with the
  pointer, in fights too, and in Windows turning the wheel scrolls it.
- **Dust behind walking feet:** puffs on sand and dirt behind anyone walking, spreading and fading
  in about a second, under the walls and figures.
- **Tab chooses an enemy, Enter attacks it:** on a party member's turn in a fight, Tab picks an
  enemy, marked by a red ring, with the view scrolled to it. Enter attacks it as a click on it
  would, even when someone stands in front of it.
- **Hits that do less than rolled** in the dice log: a weapon hit that took part of its damage, or
  none, with what the monster's defences say.
- **The quest sound for the vulture:** giving Dinos the cooked vulture plays the sound the game
  plays when a quest is done.
- **Cloaks and boots help thieves and rangers hide:** with the stealth rule, a worn cloak adds 10
  to hiding in shadows and worn boots 10 to moving silently, up to 95.
- **Regeneration in the dice log:** a hit point back by itself, which the game gives anyone with
  CON 20 or more, is logged as such.
- **A safety net against stray writes:** the Ledger never writes over the start of memory or the
  first bytes of the game's data. A write stopped there is named in the dice log.

**Changed**
- **The Effects screen no longer ends a spell's effect when its icon is clicked.**
- **Windows' security warning only once:** after the first `.bat` file is let through, the Ledger
  takes the download mark off the files in its own folder, so the others start without asking.
- **The vulture quest is part of Dinos's talk:** while the party carries the cooked vulture, his
  first menu has "We cooked the vulture from the arena." just before "Goodbye." His answer is in
  his own dialogue window, with his portrait, and the XP comes as the game's quests give it, in
  the game's own window. The vulture is no longer used on him from the inventory.
- **Cat's Grace's icon** is a cat's paw print instead of a cat's face.
- **Dinos's vulture lines** are his own words, without narration (the game's conversations are
  people speaking).

**Fixed**
- **DOSBox crashes, garbled figures, freezes and "Null pointer assignment":** the gear writer kept
  writing a party picture over memory the game had freed and given to something else.
- **Kalzith said he had nothing left to sell** after one purchase: while a save loaded, the Ledger
  could read the new game's flags with the last game's Kalzith and mark it sold out.
- **The vulture's reward came in the dice log when a game was loaded,** and its XP and rest were
  given then. The flag was read from memory still being loaded.
- **A thief first in a round didn't hide:** someone who had the last turn of one round and the
  first of the next got no new turn in the log, so no hide in shadows or move silently roll.
- **Tab + Enter froze the game:** after Enter, the walk to the chosen enemy stalled, sometimes
  until a mouse click.
- **The party's gear showed late after an area change:** the Ledger looked for the area's newly
  loaded pictures only every 10 seconds, and dressed the party with its slower checks. A party
  walking off as the area loaded stayed plain meanwhile.
- **Cat's Grace was missing from the Effects screen:** its effect had no icon in the game's table
  of effects, and the screen shows only effects with one.
- **Kalzith's scrolls cast their spell instead of teaching it:** the game teaches only from scroll
  objects numbered 1400 to 1499, and his were 1001 to 1006.
- **Figures' shadows fell the wrong way,** toward the lower left, while the walls', bones' and
  stones' shadows on the maps fall toward the lower right.
- **Kalzith's and Semyon's Look box** sometimes lacked the HP, AC and THAC0 lines: the Ledger only
  looked among the map's first 256 things, and the game numbers them anew, sometimes past that.
- **The slave pens broken by Kalzith:** Kurzak vanished after leading the party in, people were
  missing, Merzol didn't stop the party, the doors' "pick the lock" and "knock" and the main
  door's "Summon Kurzak!" were gone, and the water jug couldn't be filled.
- **Figures took extra steps after their turn in a fight:** to have figures drawn again with their
  shadows, the Ledger marked them "changed", which in a fight could set one walking again.
- **"Killed" lines for everyone in an area the party left:** walking from the slave pens into the
  arena logged most of the pens as "is killed".
- Smaller: Kalzith's scrolls taught the spell before their own; "Who are you?" hung the game when
  asked of Kalzith; picking pockets said "won't get another chance" to everyone in a new game with
  the same party, since the last game's tries were remembered.

## Pull request #13 ([merged 2026-10-02](https://github.com/daaki85/darksun-obsidian-edition/pull/13))

**The Release workflow can be run by hand,** making the version's tag.

## Pull request #12 ([merged 2026-10-02](https://github.com/daaki85/darksun-obsidian-edition/pull/12))

**Release 1.0.0:** the version, its release notes, and a workflow that builds the release zip.

## Pull request #11 ([merged 2026-10-02](https://github.com/daaki85/darksun-obsidian-edition/pull/11))

**New**
- **Cat's Grace looks like itself:** its own icon and its own description in the spell box,
  instead of Flaming Sphere's.

**Changed**
- **Getting started:** open the Ledger first, pick the options, then Start the game from it.

**Fixed**
- **The slave pens' gear was given twice** to a game loaded after it was given. None of it is
  given where it is already in the game.
- **The bone scale set was added twice** to a game loaded after it was added. It is now added only
  where none of its pieces is.
- **Prices:** Leather Chest Armor +1 is worth 3000, the Cloak of Protection +1 5000 and the Rings
  of Protection +1 5000, as magic items. Ones already in a game are repriced.
- **Dinos takes the vulture as soon as a fight is over:** the Ledger now reads the game's own
  combat flag.
- **Thieves' Tools can't be used in a fight,** only out of one.
- **The dice log and the Dialogue tab keep up with the newest lines;** scrolling up to read back
  still holds the place.
- **No more log lines for the Ledger's items** handed out: they're there to be found.
- **The Bone Helm** can only be worn by those who can wear bone scale armour (not thieves).

## Pull request #10 ([merged 2026-10-02](https://github.com/daaki85/darksun-obsidian-edition/pull/10))

**Fixed:** half-giants' two-handed weapons in one hand. The rule didn't take effect.

## Pull request #9 ([merged 2026-10-02](https://github.com/daaki85/darksun-obsidian-edition/pull/9))

**New**
- **Rule change, thief skills from AD&D's table:** a skill is AD&D's average for the thief level,
  plus the race's adjustment, plus Dark Sun's DEX adjustment.
- **The bone scale set:** where the Bone Scale Chest Armor is found, its arm and leg pieces and a
  new Bone Helm, coloured to match, are found with it.
- **Rule change, half-giants wield two-handed weapons in one hand,** with a shield or a light
  weapon in the other.
- **Names in colour in the dice log:** each party member's in a colour of their own, monsters' in
  red, bold, all at 4.5:1 contrast or more.

**Changed**
- **The Options tab scrolls** when the window is too small to show it all.
- **Options:** the Ring +1, picking pockets and the thieving tools button sit under Rule changes,
  with the other changes to play.

**Fixed**
- **A game that stops with an error** leaves its message on screen, and the dice log says how
  DOSBox closed, telling a crash of DOSBox's own apart.
- **Picking a pocket after loading a save:** a try made after the save is forgotten when it's
  loaded, so that person can be tried again.
- **XP taken away and given back between areas** is no longer logged as a loss and a gain. A loss
  that stays is logged after a minute.
- **A monster's AC in its Look box** could be an earlier fight's creature's: a slig in the first
  arena fight showed the opening fight's Defiler's AC −9.

## Pull request #8 ([merged 2026-10-02](https://github.com/daaki85/darksun-obsidian-edition/pull/8))

**New**
- **Rule change, levels up to 10:** every class can reach 10th level, at AD&D's XP.
- **Gear for the slave pens' bosses,** given once a game with the Ledger running. Kurzak has a
  metal Short Sword (1d6, a new item type; a thief can lift it) and a leather Helm; Legcrusher,
  Leather Chest Armor +1; Pehtucl, a Cloak of Protection +1 (a new item type: +1 AC and +1 on
  saves, as the ring) and a Ring of Protection +1 (a thief can lift it).
- **Rangers hide in shadows and move silently too,** with AD&D's ranger chances: the full chance
  outdoors and half indoors, the reverse of thieves.
- **Item icons of their own** for the Short Sword, Leather Chest Armor +1, the Cloak of Protection
  +1 and the two Rings of Protection +1, made from the game's plain ones.

**Changed**
- **Thief skills have no equipment penalty:** the game took 5 to 10 off some thief skills for
  anything in the legs slot, the quiver or either hand. It no longer does in games started with
  the dice log.
- **The inventory screen shows hide in shadows** in hear noise's place. The Ledger's own screens
  show both.
- **Pick pockets lifts a short sword** too, though it weighs more than other small things.

## Pull request #7 ([merged 2026-10-01](https://github.com/daaki85/darksun-obsidian-edition/pull/7))

**New**
- **Rule change, AD&D's two-weapon penalties:** a non-ranger with a melee weapon in each hand
  attacks at −2 with the main hand and −4 with the off hand, offset by the DEX reaction
  adjustment.
- **Rule change, the spell save:** spells are saved against with the spell save, not
  petrification/polymorph.
- **Rule change, DEX instead of a doubled d20:** on saves against fire, cold and electricity, the
  DEX defensive adjustment counts instead of a doubled d20.
- **Cat's Grace,** a new 2nd-level wizard spell in Flaming Sphere's place: +1d6 DEX, at most 24,
  working exactly as Strength does for STR. Untick the rule and Flaming Sphere is back.
- **REAC and DEF on the inventory screen:** REAC sits beside SP, DEF on the AC line.
- **Rule change, hiding in shadows to backstab:** a thief whose turn comes with no enemy beside
  them rolls hide in shadows, then move silently.
- **The cooked vulture quest:** take the cooked vulture to Dinos in the slave pens. He cooks it
  for the party, who eat with him.
- **32 new entries in the game's item name table,** for the Ledger's own items.

**Changed**
- **Turn pop-ups in the game are off by default,** and have three levels: at the least, in short,
  or in detail.
- **Spell slots** only show the spell levels the character can cast.

**Fixed**
- **Item names numbered past 255** were read wrongly by the Ledger (for example, Serpent Boots).

## Pull request #6 ([merged 2026-09-30](https://github.com/daaki85/darksun-obsidian-edition/pull/6))

**Fixed**
- **Boots gave no extra move:** the rule looked at the wrong equipment slot.

**Docs**
- README screenshots retaken (move silently, boots, Thieves' Tools, Options).

## Pull request #5 ([merged 2026-09-30](https://github.com/daaki85/darksun-obsidian-edition/pull/5))

**New**
- **A Give thieving tools now button** on the Options tab.
- **Thieves' Tools** get a name of their own and a leather satchel's picture instead of a key's.

**Fixed**
- Smaller: the arena ring, and the backpack cell the thieving tools went into; only one set of
  tools per thief; long lines on the Options tab wrap to the window.

## Pull request #4 ([merged 2026-09-30](https://github.com/daaki85/darksun-obsidian-edition/pull/4))

**New**
- **Picking pockets:** press P in a conversation, with a thief leading. Small things only; a move
  silently roll decides whether a fumble is noticed; a few coins when there's nothing else to take.
- **Thieving tools:** every thief starts a new game with a set.
- **Ring of Protection +1,** found on the Tied-up Prisoner in the arena.
- **Items named for the rule changes** ("Helm (AC 1)", "Boots (+1 Move)").
- **Thief skills as they stand:** equipment penalties and effects, in the game and in the Ledger.
- **Start the game from the Ledger's window,** and a triple-size game window.

**Fixed**
- Smaller: fights restarting or crashing after a pop-up's Continue; the arena's opening show; the
  Announcer's name being replaced by one learned mid-fight.

## Pull request #3 ([merged 2026-09-30](https://github.com/daaki85/darksun-obsidian-edition/pull/3))

**New**
- **In the game:** THAC0, saves and thief skills on the inventory and View Character screens;
  spell slots on the USE screen; each turn's rolls in the game's own window, with monsters' turns
  in a pop-up of their own; monsters' defences in the Look box.
- **Spells tab:** what every spell and psionic power does.
- **Launchers:** one for the game alone with the in-game additions, and one for the game and the
  Ledger together.
- **Script decoder:** every thief and ability check in the game's scripts.
- **The first rule changes:** helms give AC 1; boots give a move more in a fight.
- **Saving throws** with each modifier named.
- **THAC0** shown with each weapon, fresh on every redraw.
- **The Ring +1** (+1 AC and saves).

**Changed**
- **No packaged .exe:** the .bat files offer to install Python instead.

## Pull request #2 ([merged 2026-09-29](https://github.com/daaki85/darksun-obsidian-edition/pull/2))

**New**
- **The game's own portraits and font,** read from your install at run time.
- **A Characters tab** laid out like the game's View Character screen: each character's equipment
  by slot, effects with rounds or charges left, and spell slots.
- **Spell detail in the dice log:** damage formulas, durations and what a save does; rules for 20
  more effects; healing, Magic Missile and Slay Living dice labelled; Dispel Magic per effect.
- **Thief skill rolls,** with what each chance is made of.
- **Psionics:** powers named, PSP spent logged, magic resistance changes.
- **Saves:** the chance to save, and what the save left.
- **Dialogue:** the reply you picked, and named speakers.
- **The log at a glance:** round headers, hit chances, HP left, and a details switch.

## Pull request #1 ([merged 2026-09-28](https://github.com/daaki85/darksun-obsidian-edition/pull/1))

**New**
- **The party viewer,** reading Shattered Lands' character records live.
- **The dice log:** attack bonuses, weapons, saving throws, spells and buffs; kills and XP, weapon
  breaks, level-up HP and AC make-up; attacks from behind and backstabs (with the damage
  multiplier); each round's initiative order and how each score was made up; the two-weapon
  adjustment, and character creation rolls.
- **A dialogue tab.**
- **Accessibility** (AODA / WCAG 2.0 AA): contrast checked in tests, text size controls, full
  keyboard access, and logs you can save.
- **Double-click launchers** and a step-by-step Windows guide.
- **The name *Templar's Ledger*,** and a window in the game's colours.
