# Changelog

What changed in Obsidian Edition (called Templar's Ledger up to 1.2.0), pull
request by pull request, newest first: the record for developers and testers.
For what a release brings, read its notes, in [`release-notes`](release-notes);
for every change from the original game in one page, [the patch
notes](PATCH-NOTES.md). Pull request #94 (2.17.1) and older are in [the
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

Releases, newest first (2.17.1 and older in the archive):
[2.20.4](#pull-request-560-merged-2026-12-02) (#560), [2.20.3](#pull-request-554-merged-2026-12-02) (#554), [2.20.2](#pull-request-543-merged-2026-12-02) (#543), [2.20.1](#pull-request-515-merged-2026-12-01) (#515), [2.20.0](#pull-request-487-merged-2026-11-30) (#487), [2.19.2](#pull-request-127-merged-2026-11-20) (#127), [2.19.1](#pull-request-124-merged-2026-11-20) (#124), [2.19.0](#pull-request-119-merged-2026-11-19) (#119), [2.18.0](#pull-request-95-merged-2026-11-16) (#95), [2.17.1](CHANGELOG-archive.md#pull-request-94-merged-2026-11-11)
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

**Changed: the Loader's Options tab, both games** (branch `claude/recompiled-options-section`, #648): a section of
its own, **Dark Sun Recompiled (from the next start)**, holds the switches only Dark Sun Recompiled reads: Wide view
(`DS_WIDE`), Smooth scrolling (`DS_WIDE_GLIDE`), Map zoom at the start (`DS_WIDE_ZOOM`), Wake of the Ravager's map
edge (`DS_RAV_RIM_HZ`), MT-32 ROMs (`DS_MT32_ROMS`), GUS patches (moved from Picture and music) and Full log
(`DS_LOG=full`) (`launch.recompiled_switches_env`). A switch left at its default passes nothing, so the program's
`dsun.ini` decides. The sequel's start on Recompiled gets the same switches as Shattered Lands' (it had only the
window's size); with the wide view off the Game window list offers the 4:3 sizes again. The freeze report lists the
new switches. README's Options table, FEATURES' new Dark Sun Recompiled section and `docs/options.png` updated.

**Dev** (#646, #647): `playtest/regionmap.py` draws any region of either game, ground, walls and objects, from the
game's files with no game running; ported from John Glassmyer's dsun_music region-tool (MIT, credited in the README).
Its pictures may go in `playtest/maps/`.

**Dev** (#634, #637, reverted by #644): Wake of the Ravager's party waited in a fight standing in place of Shattered
Lands' ready crouch; taken back, so fights are drawn as Shattered Lands draws them. Nothing changed in a release.

**Fixed: the purse's sound after S's TAKE IT** (branch `claude/sell-sound-now`, Daaki's find of 2026-12-07, both
games): the sound of a sale waited for the map's main loop, so it played only once the shop was left. The Loader now
asks for it before it says the sale is done, and the helpers play it as they draw the shop again (DSCLOG's SHOP_LOOP,
DSCLOG2's SELL_ASK). Played in DOSBox, both games: the sound played on the shop's screen 4 ms (Shattered Lands) and
18 ms (Wake of the Ravager) after the Loader asked; before, not until the shop closed.

**Fixed: dust behind a fast walk, both games** (branch `claude/dust-fast-walk`, Daaki's recording of Wake of the Ravager on Dark Sun Recompiled's wide view): with the game walking fast, all 24 puffs of dust were taken and each new one took over the oldest in the first half of its second, before it spread and faded, so the party left rows of small solid pale dashes behind it. Now no puff is raised while the oldest is still in its life, and every walker's step lengthens a pixel each time (back down to 6 pixels as puffs are raised): fewer puffs on a fast game, from every walker alike, each spreading and fading as it should (`PUFF_RAISE`, `d_step`). The helpers' sizes are unchanged (the walk's bookkeeping made shorter).

**Fixed: the pause after T (loot) and S's TAKE IT (sell)** (branch `claude/auto-loot-pause`, Daaki's videos of
2026-12-07 on Recompiled, both games: the code is shared): the Loader holds the game still while it moves items, and a
sale held it through 2,554 separate memory reads (a walk of every item list, a record at a time, for each thing sold),
with the 1 ms stats thread reading beside it: on Windows the game stood still most of a second and its sound cut out.
While the game is held, `ring.Items` now reads the item table in one go (again after any write of the Loader's), the
gate's writes look up no pointers, and the stats thread waits: a sale of nine things 194 reads, a body of six 110
(measured on Recompiled under Linux, where the sale's answer took 0.09 s before and after).

**Changed: both games, every item on the wide parchment says something** (branch `claude/item-blurbs-everything`, Daaki's ask, 2026-12-07): Shattered Lands' story things get blurbs (the alchemist's wings, tongues, eyes and sting, the pith and terror extracts, the terror bloom, meteor metal, the smith's rod, sword blank and bellows, the books of Focuses and Guidance, the diaries, Elder's Bowl, the water pots, broken pots, grain, heavy bones, the hero's body, holy relics, the horn, seedpods, the Orb of Knowledge), Silk Armor gets a silk blurb, the sequel's coins, stick, hoe and jar theirs, any armour with no kind a plain armour line, and any other named item a general one (the map's scenery, never in the pack, has none).

**Fixed: the Loader, both games, every engine** (branch `claude/freeze-empty-item-lists`, Daaki's freeze report of
2026-12-06): the game stopped for good a few steps out of a slave pens room (its map loop still, its timer and sounds
going on). When the Loader took the last item out of a character's list (S at a shop, a druid's armour, kit gear,
a burnt-out torch...), it left the empty list in the character's record, which the game never does; a script's look
through the party's items then read the empty list's "item 9999" from the middle of the item table and went round
for good. An emptied list is now given back as the game gives one back (`ring.release_list`), and once a game is
loaded the empty lists earlier Loaders left in saves are given back too (`ring.mend_empty_lists`), so a save that
froze plays on. Played from Daaki's save in DOSBox: froze before, walks on with the fix.

**Fixed: the Loader, both games** (branch `claude/ravager-combat-log-shown`, Daaki's find, 2026-12-07): the combat
log still started hidden for a player who had hidden it with L before #620, since that choice was kept: Wake of the
Ravager started with it hidden in the 2.21.0 test. Settings version 3 forgets a `combat_log_open` saved before it,
once, so the panel shows after the upgrade; hidden again with L, it stays hidden.

**Fixed: the dice log and the combat log, both games** (branch `claude/spell-kill-damage-name`, #636): a spell's
killing blow was put down to the wrong spell. A kill's loss is only what the creature had left, so it matched no roll,
and an earlier round's unmatched roll of the same amount named it (`Rampager takes 21 from Ice Storm` after a
Fireball's 38). The spell being cast's rolls are tried first, a kill matches any roll at least as big, and the line
says what was rolled (`(all it had: 38 rolled)`) (`dicelog._damage_source`).

**Changed: the creation screen, both games** (branch `claude/creation-nothing-selected`, #626): it starts with
nothing chosen. No class, discipline, sphere or kit is marked when the screen opens or the race changes; the die
rolls all six scores before a class is picked (it changed only the age); **DONE** waits for a class, a discipline
and a priest's sphere. The sequel's kit stays open through the dice; the dice log names no sphere before one is
chosen.

**New: nine 8th and 9th-level wizard spells, Wake of the Ravager** (branch `claude/ravager-high-wizard-spells`,
#619, with the New spells switch): Lightning Storm, Sunstrike, Laeral's Invisible Blade, Mystic Shield, Sunburst,
Iron Body (8th), Tempest, Volcanic Circle and Immunity to Undeath (9th), learnt only at a level up's CHOOSE A SPELL,
each with an icon drawn in the game's style and its own description (right-click on the USE screen) (`ravhigh.py`).
Played: a preserver's level up offers them, Iron Body and Immunity to Undeath work
(playtest/logs/2026-12-06-ravager-high-spells.md). **Fixed** (same branch): DSCLOG2's RP_KNOWS_T wrote its far
call's pointer into the tail's own code on a rest's free cure (in the build before, 4 bytes of KIT_NAMES); `TH_FAR_GS` uses
the segment's word, and `test_dsclog2_room` refuses a tail line that would do it again.

**Fixed: Bestow Curse lasts until Remove Curse ends it** (branch `claude/bestow-curse-until-removed`, Daaki's choice of
2026-12-06, both games, with the spells as the manual describes them; played in Shattered Lands): a bug of the original
games. Bestow Curse's record gave it 0 rounds (`bestow_curse_until_removed`: the unit -9999, no timer; the sequel's
`bestow_curse_lasting`, which had copied the 0 rounds), and Remove Curse ended no curse: its handler now ends Cursed
as well as putting a lowered STR back (`remove_curse_ends_curse`, `remove_curse_ends_curse_rav`: the same test made
shorter, then a jump into the end of Dispel Magic's loop over the effects). Dispel Magic and Bless no longer end a curse,
as AD&D's can't be dispelled: Dispel Magic's table of effects it leaves alone gets Cursed as an eleventh key
(`dispel_skips_curse_*`: its dispatch, ten words all to the same skip, made a plain jump), and Bless's clash with Cursed
is the switch's "no clash" (`bless_keeps_curse`): a Bless beside a curse cancels its -1 out while both last. The 1st-level
Curse and the sequel's Heat Exhaustion put on the same Cursed, so they go the same way (Daaki: fine). No helper code and
no memory. Bestow Curse's spell box says so; HOW-THE-GAME-WORKS, GAME-BUGS, RAVAGER, the patch notes and the two spell
reports too.

**Changed: the Loader, both games, every engine** (branch `claude/freeze-report-bundle`, Daaki's ask, 2026-12-07):
a freeze report (the **Freeze report** button, and the one the Loader writes by itself when Dark Sun Recompiled stops)
now carries what it takes to play the freeze again, so a tester sends one zip: the game's `DARKRUN.GFF`,
`DARKSAVE.GFF` and `CHARSAVE.GFF`, the five newest saves (autosaves and quick saves too), the Loader's settings, and
the logs (`dsun.log` and `dsun-previous.log` on Recompiled, DOSBox-X's, `play.log`). The game can't be saved while
it is stopped, so these are the newest files there are. The player's user name is taken out of paths in its text.

**Changed: both games, the Eternal Light Coin** (branch `claude/light-coin-value`, Daaki's choice, 2026-12-06): the coin is worth 500 base coins (it was 0, so shops paid nothing and its box had no Value row), and sold to a merchant it stays in the merchant's stock to buy back like a magical item, though it has no plus or power: DSCLOG's and DSCLOG2's `SELL_KEEP` keep it by its name entry (SL 17Eh, the sequel's 417). The wide parchment's flute and Cup of Life blurbs say what they are (a wind instrument, a drinking cup; Daaki's Encyclopedia Magica pages); the sequel's plain Shirt and Arrow stack get the clothing and arrows blurbs. Scrolls of message, books, poisons, rocks, mirrors, glass spheres and powder, plants and herbs, goop, a mind flayer's ichor, the cosmic scepter, maps, notes, cloth, bottles, the sword shard, crackers, the bird and the bust get blurbs too, in our own words from Daaki's Encyclopedia Magica and DMG pages. A coin already in a save keeps its old value.

**Changed: DSCLOG and DSCLOG2, both games** (branch `claude/fire-sun-new-priest-spells`, Daaki's answer, 2026-12-06):
a fire priest in the sun casts the mod's new priest spells a level higher too (Shattered Lands' Heal to Restore
Youth, 202-211; Ravager's Whirlwind and Restore Youth), as the game's own; in Shattered Lands the sky kits count
them as priest spells as well. Four of DSCLOG's tail stubs folded into their routines to pay for it.

**Fixed: DSCLOG, Shattered Lands** (branch `claude/scroll-nudge-walk`, Daaki's find on Recompiled, 2026-12-06): after
a scroll's spell was learnt, the party would no longer walk on Dark Sun Recompiled (clicks reached the game and did
nothing). The helper's nudge, which has the inventory show the scroll's message without the pointer moving, called
its mouse routine as `push cs / call`; Recompiled's lift of that routine's RETF lost the way back, so the timer's code
ran on with the nudge's registers and stack and left the game unable to move the party. The nudge now calls the
routine's near part, which calls the game's handler, as before. DOSBox was not affected. Played on both: the message
shows, and the party walks after learning (playtest/logs/2026-12-06-scroll-nudge-walk.md).

**Fixed: the Loader's Options tab** (branch `claude/options-picture`, the docs review of 2026-12-06): the GUS patches
row's name has a line of its own; beside the three buttons it pushed **No patches** off the pane's edge at the
window's own width. `docs/options.png` retaken (Day and night, GUS patches).

**Fixed: Bestow Curse's description, and the docs** (branch `claude/bestow-curse-check`, played in DOSBox, 2026-12-06):
Bestow Curse's spell box said -4 to attacks and saves, reversed by Dispel Magic or Remove Curse. In the game its curse is
-1 to hit, its record's time is 0 rounds so it wears off by the target's next turn, and Remove Curse leaves a curse in
place while Dispel Magic ends it: the box now says so. HOW-THE-GAME-WORKS had the curse lasting until dispelled, and
RAVAGER.md (with `bestow_curse_lasting`'s comment and the two spell reports) had the sequel's curse made to last
"as in Shattered Lands": both put right. No rule changed.

**Fixed: the Loader** (branch `claude/audit-2026-12-06`, the code audit of 2026-12-06): Wake of the Ravager's night
tint, ghosts and Dresser are made again when the game restarts in the same Loader window, as Shattered Lands' are (the
tint had kept the old helper's address). A fire priest's sun line no longer stops the rest of the cast's lines. The
sequel's read languages on the Effects page can't raise an error under the stats lock. The freeze report is written by
one routine (`freeze.loader_report`) from the window and the headless Loader alike. The sequel's own spell slips
(#613) are in GAME-BUGS' sequel table.

**Changed: both games** (branch `claude/shop-s-sell-offer`, Daaki's ask, 2026-12-06): **S** on a shop's screen no
longer shuts the shop. It shows the game's own sell box with the total for the member's plain gear (`I'll give you
95$`, TAKE IT, LEAVE IT); TAKE IT sells and the screen shows SOLD!, the money and the backpack anew; with nothing to
sell, NOTHING TO SELL. DSCLOG's and DSCLOG2's `SELL_ASK` (the tail's) show it from the shop's loop, the Loader writing
the offer in `SELL_BOX` after `SAVE_TEXT` (`sell.offer`, `write_offer`); DSCLOG2's hold of the shut shop is gone.
Quest items such as the cooked vulture are no gear, so S never sells them. Played in Kalzith's and Notaku's shops.

**Fixed: DSCLOG and DSCLOG2, both games** (branch `claude/save-name-l-key`, Daaki's find on Recompiled, 2026-12-06):
L could not be typed in a save's name. The only L the helpers take is the combat log panel's, and with the panel up it
was taken whenever the map was the screen on show, with no check that the map's own loop was reading the keys. L is
now the panel's only while the map's main loop runs (as it already was for opening the panel): `l_on_map` checks that
first, then hides or opens the panel. Played in DOSBox and on Recompiled (wide view), both games: L types in the name,
and L on the map still hides and shows the panel. (The report wasn't seen here with the old helper either.)

**Changed: the Loader, both games** (branch `claude/freeze-report-recompiled`, Daaki's ask, 2026-12-06): the freeze
report works with Dark Sun Recompiled. There the helper's notes of where the timer struck hold the game's last call,
not the code running, so the report reads the program's own status record instead (recompiled #119): whether its
window and the game's code still run, the last functions entered, the wide map's passes and who held the map, and the
end of `dsun.log`. The Loader also writes one by itself when Recompiled's window stops answering for 8 s or the
game's code for 15, before Windows closes it (`freeze.Watch`, in the Loader's window and `dsloader play`).

**Changed: the Loader, both games** (branch `claude/combat-log-open-default`, Daaki's ask, 2026-12-06): the combat
log's panel is shown on the map from the first start, where it waited for L. L still hides it, and the choice is
remembered as before (`combat_log_open`: missing now means shown).

**Fixed: the game, Shattered Lands** (branch `claude/arena-prisoner-name-loop`, Daaki's find, 2026-12-06): the
arena's tied-up prisoner, asked "who are you?", took the party's name and only mumbled again at random (that question
too), and the name stayed in his menu, so the talk went round in circles. A script repair (`scriptfixes`, script 5 at
701h) takes the name's flag off and gives his own plea for water. The game's bug: the GOG release's script has it.

**Fixed: Wake of the Ravager's spells** (branch `claude/ravager-spells-manual`, Daaki's choice, 2026-12-06): where the
sequel's spell records slipped from its own manual, they follow it: Lower Resistance 1 turn + 1 round a level, Sand
Spray 1d10 and blind 1d6 rounds (a save stops both), the priests' Confusion in rounds with a save at -2, Sandstorm
with no protection from lightning or +5 on the save, Heat Exhaustion with no save, Thorns of Binding 1 turn + 1 turn a
level, Sunray 1d3 rounds, Symbol of Persuasion 2d10 turns. Ironskin stops a blow a caster level and Bestow Curse
has Shattered Lands' time (none: the curse wears off by the target's next turn) (`ravager.RAV_SPELL_FIXES`). What is left, and why:
[the report](reports/ravager-spells-against-the-manual.md).

**Fixed: the game, both games** (branch `claude/main-hand-first`, Daaki's ask): with a weapon in each hand the
main hand (the right) swings first, so a hidden thief's backstab is the main hand's. The game swung them in the order
the items were got: Ar'Anda's Obsidian Dagger, in her left hand, before Shadowseeker, her backstab the dagger's. The
weapon picker (SL 5900Ah, the sequel's 5D73Bh) is written again in its own bytes (`gamepatch.main_hand_first`), and
the chance to hit shown before the swing follows the new order. Played in the sequel's street thieves' fight.

**Changed: the Loader, both games** (branch `claude/wide-ravager-sweep`, Daaki's play, 2026-12-06): every item of Wake of the Ravager's object file opened on the wide parchment on Recompiled, and the blurbs fixed: a thing marked for the hands says "gloves" only when it is gloves (the Cosmic Scepter and the Broken Weapon said so), a gem is a gem in any slot, the sequel's Hat, Robes and Vest are clothing (the Hat said helm), its Scarab of Protection and Fire Ruby (marked as armour) are read as neck things, "Psionic powerstone" and plain "Armor" (leather) found in any letter case, Heartseeker is arrows; new blurbs for the potion, the Eternal Light Coin as a coin on a cord worn at the neck, the Air Lens and Bramblestaff spells' items, the old Thieves' Tools, and 45 of the sequel's story things (drake hides, feyr teeth, vouchers, ore, the giant skulls, the skimmer's parts, the tapestry's fan, dye and ember, the alchemist's seven ingredients, the four relics' Cup of Life and Fire Ruby and more), each a short hint from its walkthroughs that gives nothing away (`widesheet.RAV_PACK_NAMES`).

**Changed: the Loader, both games** (branch `claude/wide-trait-texts`, Daaki's ask, 2026-12-06): on Recompiled's wide
item parchment a weapon's trait says its whole effect (when it happens, the numbers, any save and what it does; INFO
gives the exceptions), the armour blurbs fit any piece (leather was "shaped to the body" on a leg piece), and more
items have a short blurb: the vulture (with the cooked vulture switch on, what it is for), the shovel, rope, junk, the
slave pens' key, books and journals (Nagi's Journal showed the gloves' text), Shimmer Armor and the story things. The
cahulaks need both hands on the board for a half-giant too, as the game's rule has it. The item rows file is DSI4,
the trait 224 letters (was 96); Recompiled reads DSI2 to DSI4.

**Changed: the Loader, both games** (branch `claude/wide-item-full-names`, Daaki's ask, 2026-12-06): the wide item parchment on Recompiled names items in full where the game cuts the name short (Ring of Protection +1 for Ring/Protection +1, Bracers of Defense, Boots of Elvenkind and 13 more): the item rows file is DSI3, with a 40-letter full name a row (`widesheet.FULL_NAMES`); Recompiled reads DSI2 or DSI3.

**New: Wake of the Ravager, the thief's sounds** (branch `claude/ravager-thief-sounds`): the sequel now has Shattered
Lands' two sounds of the mod's own, the breath as a thief or ranger hides in shadows in a fight and the purse's jingle
for a picked pocket, a body looted with T and gear sold with S. They are BVOC 239 and 240 in the Loader's RESOURC2.GFF
(the last two of the sequel's 241-entry sound table; 140 and 141 are its own sounds), and DSCLOG2 plays them as DSCLOG
does (`SOUND_REQ` +1822, `PICK_SOUND` +1824, `SOUND_TICK`, `PLAY_SOUND`). Played in DOSBox, recorded and matched to
the clips (r 0.994 to 0.996): on request, from a real pick and from a real hide in the Tyr ambush.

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

**Changed: the Loader, both games** (branch `claude/crash-report-freeze`, Daaki's freeze on Dark Sun Recompiled): a game closed by Windows after it stopped responding (exit code 3489660927, CFFFFFFFh) is named a freeze in the log and the crash report, not a bare code; and a crash report for Dark Sun Recompiled carries the last 150 lines of its `dsun.log` (without the lines it writes by the thousand), which the next two starts would otherwise rename and lose. Recompiled's side of the freeze: darksun-recompiled #108.

**Fixed: the helper, Wake of the Ravager** (branch `claude/poisoner-spell-weapons`, the user's choice): a Poisoner's first melee hit with a weapon that has a spell of its own (the Terror Blade's Poison) now gives the dose too, as in Shattered Lands: two saves, the dose's 10 damage and the weapon's spell. Before, the weapon's spell was cast alone and that hand's dose went unused. DSCLOG2's `POISON_HIT` starts the game's own second spell pass (the one a quiver's spell uses).

**New: the Loader and the helpers, Dark Sun Recompiled's wide view** (branches `codex/wide-size-export`,
`claude/wide-creation-info` and `claude/wide-item-weapon-rows`): the Loader hands the program what its wide screens
show beside the game's. For the creation board's panel, each race's, class's, kit's, sphere's and discipline's text,
read from the player's guide and the Kits page (`creationinfo`); for the inventory, the party's classes, kit, a
thief's read languages and bare-handed THAC0; for the item box, each weapon's kind, the hands it takes and its trait, and a line on what each item is (`widesheet`).
DSCLOG and DSCLOG2 give the inventory's damage against a large target. The guide and the Kits page gained the
multiclass combinations and the creation text written for the panel.

**Changed: the Loader, both games** (branch `claude/haystack-stealth-night`, the user's ask): a thief's hiding in shadows is halved only by day (06:00 to 18:00) under the open sky; at night it is whole, and under a roof at any hour as before. It follows the game's clock with Day and night on (off, every hour is day). The roofless slave pens, Gemfields and serfs' field count as open to the sun (the night tint's open sky). Rangers, the Cloak of Elvenkind and the outdoor kits still go by the sky alone (`stealth.sunlit`).

**New: Shattered Lands** (same branch, the user's ask): Merzol, the named gladiator who warns the party off his haystack in the slave pens, can be slipped past. The party's best thief or ranger rolls hide in shadows and move silently with the fight rule's chances; with both, the hay is searched unseen, with no warning and no fight. The dice log tells both rolls (`haysneak.py`: the hay script's distance test jumps to the rolls, against needs the Loader writes in the game's numbers 190 and 191).

**Changed: the Loader, both games** (same branch, the user's picks): at night a lit torch, lantern or Eternal Light coin halves its bearer's hiding (`stealth.carried_light`), and people are drowsy: +10 to picking a pocket and to slipping away (`pickpocket._drowsy`), and to moving silently past Merzol to his hay.

**New: the helpers and the Loader, both games** (branch `claude/day-night-rules`, the user's picks 2, 4 and 5): with Day and night on, undead hit 1 better at night and count a hit die more against Turn Undead (DSCLOG's and DSCLOG2's `NIGHT_HIT`, `NIGHT_HD`); at night under the open sky a shot by a race without infravision (humans, half-giants, halflings, muls, thri-kreen: only dwarves, elves and half-elves have it, by the Dark Sun rules' races) is 2 worse to hit; by day under the open sky (or in the slave pens) a Cleric (fire) casts priest spells a level higher (`FIRE_SUN`). The Loader writes the hour's bits in KIT_OUTDOORS' high bits once a second, whatever the rules (`daynight.py`); in the sequel Fire Sun no longer waits on the kits rule's test. The dice log names each.

**Changed: the helper, Shattered Lands** (branch `claude/day-night-room`, Recompiled's Curse memory check): DSCLOG gave back 64 of the 160 bytes the night rules took, so Dark Sun Recompiled keeps its 2 KB at Curse: the Loader works out a fire cleric in the sun (`daynight.fire_bits`, the header's new `FIRE_SUNS` at +1903), `NIGHT_HIT` is shorter and Turn Undead's night test is inline. The rules are unchanged.

**Changed: the Loader and the sequel's helper, both games** (branch `claude/fire-priests-sun`, Daaki's choice): the sun's extra casting level goes to every fire priest, Druid (fire) and Ranger (fire) as well as Cleric (fire) (`daynight.FIRE_PRIESTS`; DSCLOG2's `FIRE_SUN` tests a class mask). The creation screen's race notes (Recompiled's wide view) now say which races see in the dark (dwarf, elf, half-elf: no −2 to shoot at night), and the Sphere of Fire's paragraph says its priests draw on the sun.

**Fixed: the Loader, Shattered Lands** (branch `claude/two-handed-no-shield`, Daaki's playtest): the arena's gladiators (Merzol's) carried their shield beside the double spear or trikal the Loader gives them in place of the club, and the pens' Templar his beside the lotulis: each weapon takes both hands, so the shield is gone (`worldgear.Gift.drop`). Scar's three henchmen all carry the bone great axe now (the user's choice; one had the Great Sword). A test checks no one given a two-handed weapon keeps a shield. People already met in a save keep what they had. The sequel's people have no such pair.

**New: the Loader, both games** (branch `claude/loader-wide-window-sizes`): with Dark Sun Recompiled as the engine
(and its wide view on), **Game window** offers 16:9 sizes, 960x540 to 2560x1440 (those that fit the screen; 1280x720
at first), and Full screen, remembered apart from DOSBox's choice. The Loader passes it as `DS_WINDOW` and
`DS_FULLSCREEN`; the sequel's start on Recompiled had no window choice before.

**Fixed: the game, both games** (branch `claude/floor-last-row`, from the user's recording of Dark Sun Recompiled's wide view): the routine drawing the floor of a rectangle of the view (SL 27162h, the sequel's 2B97Fh) stopped one row short when the rectangle's bottom was a tile's first row, so that row kept its old picture and the night colours and shadows went on it twice: thin dark lines along the tiles' edges as the party walked. Its two row tests take the bottom row in (`floor_rect_last_row`, `_loop`).

**Fixed: the Loader, both games** (branch `claude/lantern-off-creation`, Daaki's playtest): the lantern square no
longer shows beside a new character's scores on the creation screen. The Loader painted it into the stone picture
(BMP 13001) that the inventory and the creation screen share; the inventory draws the square itself (`lightslot`'s
frame 23), so the painting is gone. Checked on Dark Sun Recompiled: both games' inventories still show the empty square.

**Fixed: DSCLOG** (branch `claude/lantern-site-clash`, Daaki's crash report): opening the inventory ran the
psionic defence in place of clearing the inventory's squares, since the psionic defence took the site number the
lantern square's clearing had (199). It wrote a word over the game's null-pointer guard (DS:0004), so the game ended
with "Null pointer assignment", and on Dark Sun Recompiled it lost its stack and closed (code 65) right after a fight's
loot; the squares were left as they were (an old item drawn on the girdle square). The lantern square's sites are now
244-255 (`gamepatch.LIGHT_SITE`), and DSCLOG's build fails if its site table ever reaches them. The sequel's sites
were never shared. Played in DOSBox in both games; `playtest/nullguard.py` checks the guard.

**Fixed: the rules, both games** (branch `claude/psionic-defence-modes`, the user's ask): the psionic defence modes
work as both manuals say. Against a psionic attack the game picks a party member's best defence mode it knows and has
the PSP for, at the manual's power score (Tower of Iron Will and Mental Barrier WIS − 2, Intellect Fortress and
Thought Shield WIS − 3, plus the rank above 1), paying its PSP; Intellect Fortress also guards the members a square
away, its owner paying; Mind Blank is the WIS − 7 everyone has. The game used a mode only once raised from the USE
screen, at 1 plus half its PSP, so Mind Blank and Thought Shield never helped. DSCLOG's and DSCLOG2's `PSI_DEFEND`;
the dice log names the mode. The sequel's dice log never had a power check's or a defence's rolls (DSCLOG2 lacked
DSCLOG's random(low, high) filter): it has both now, the power check's score read from the sequel's own tables
(`RavGameData.power_score_parts`). Played in DOSBox in both games. Dark Sun Recompiled needs its helpers' rebuild.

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
game's clock; roofed rooms and caves take a dim warm light from 18:00 to 06:00; the leader's square sets the light for
the whole view (`nighttint`). A torch in hand lights 20 pixels around its bearer, a Hooded Lantern 29 and the Eternal
Light Coin at the neck 40, the lantern in a new square below the waist so the girdle stays free (`lightslot`); new
items, sold or found. A held torch burns 60 game minutes and a finished rest relights the party's torches
(`torchfuel`). Flames, hot coals, candles, fire elementals and 48 of the games' people light the map; a fallen foe's
torch or lantern can be taken (`worldlights`, `npclights`).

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

## Pull request #531

Codex's follow-up audit of upgrades, save recovery and the manual (ten findings, all taken).

**Fixed: backups written whole before anything is changed.** The sequel's conversion writes each `.42H`/`.48H`
copy whole or not at all before the file is converted, so a full disk no longer leaves an older copy cut short; the
first party transfer's `CHARSAVE.GFF.BAK` likewise, and a transfer stops, changing nothing, if an existing one
can't be read; a restore's `Replaced -` copy is never left part-written under a backup's name.

**Fixed: the party transfer.** An unreadable `RAVITEMS.GFF` (the items of earlier transfers) stops the transfer
instead of being written over with this party's items alone; the report's names are read before the roster is
written, so an error always means nothing was taken across; a roster character of a member's name is named, with
its place, and replaced only if the player says so (else the party takes free places).

**Fixed: the Journal's quests without the game** are read with the quests of the game they were read from (the
reading now says which), so the sequel's open quests show after the Loader is opened again.

**Docs:** 128 patch-note links went to manual pages at the site's top, where nothing is: they go to
`obsidian-edition/manual/`, a test holds every link to the online manual to the published layout, and the site
gets pages at its top that send the older releases' links on. Updating names `dos/RAVITEMS.GFF` and the numbered
`settings.json.bad` copies; the sequel guide says six quests can appear while still in progress.

## Pull request #507

**Fixed: Wake of the Ravager's Chitinward arm piece counts as armour** for a thri-kreen gladiator's armour bonus,
as all three pieces do in Shattered Lands; DSCLOG2's armour check took it for bracers (#528). The Loader's
sequel figures now match (its override dropped).

**Dev: DSCLOG2's attacks of opportunity share one pair test** (`AOO_PAIR`): the step-away and the shot or
bare-hands paths each had their own copy, so #492's fix was made three times. Behaviour unchanged; a new
emulator test drives it. Played in the sequel: a step out of a thief's reach drew its blow.

## Pull request #529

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

## Pull request #522

**Fixed: a damaged settings.json kept for mending** (closes #521; Codex's regression tests), both games: when the
Loader couldn't rename an unreadable `settings.json` aside, the next option change wrote just that change over it;
now that change stops with the file left as it was (`SettingsUnreadable`, as for a file held a moment). And with
backups up to `settings.json.bad-100` already there, the next was renamed over the hundredth; now it takes the first
free number.

## Pull request #520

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
section](obsidian-edition/PLAYER-GUIDE.md#spell-slots) had a ranger's slots in two sentences; both tables have a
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
the owner's ask, 2026-11-30). [The items page](obsidian-edition/ITEMS.md#body-armour-in-the-sequel) had one table,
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
[items page](obsidian-edition/ITEMS.md#plain-weapons-and-armour-in-the-sequel) no longer sends a reader to "a body"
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
