# Development: the rules

*Part of the [development notes](DEVELOPMENT.md). How each rule change is done: where the patched game calls DSCLOG, and what the Loader reads and writes. The character customization (weapon specs, the starting gear and the rest), the shops and the improved thieving are on [their own page](DEVELOPMENT-CHARACTERS.md), the kits on [theirs](DEVELOPMENT-KITS.md). Most headings name the section of a player's page they explain (the [features page](FEATURES.md), the [README](README.md), [items](ITEMS.md), [kits](KITS.md), [bugs fixed](GAME-BUGS.md), [how the game works](HOW-THE-GAME-WORKS.md), [the dice log](DICE-LOG.md)); the rest, a part of one or a note of their own, say which at their start.*

## Contents

- [The switches always on](#the-switches-always-on)
- [Class restrictions](#class-restrictions)
- [Multiclass hit points](#multiclass-hit-points)
- [Hit dice: the better of two](#hit-dice-the-better-of-two)
- [Scores and hit points as rolled](#scores-and-hit-points-as-rolled)
- [AD&D's class tables](#adds-class-tables)
- [CON as in AD&D](#con-as-in-add)
- [Dual-classing as the manual has it](#dual-classing-as-the-manual-has-it)
- [Ages and magical aging](#ages-and-magical-aging)
  - [Haste's aging](#hastes-aging)
  - [Restore Youth](#restore-youth)
  - [Natural aging](#natural-aging)
  - [The age on the creation screen](#the-age-on-the-creation-screen)
  - [Grey hair on the map](#grey-hair-on-the-map)
  - [Ages in Wake of the Ravager](#ages-in-wake-of-the-ravager)
- [Two weapons](#two-weapons)
- [Half-giants' two-handed weapons](#half-giants-two-handed-weapons)
- [Cahulaks](#cahulaks)
- [The gythka's piercing attack](#the-gythkas-piercing-attack)
- [Lotulis, double spear and trikal](#lotulis-double-spear-and-trikal)
- [Creature size](#creature-size)
  - [Wake of the Ravager's weapons](#wake-of-the-ravagers-weapons)
- [Held targets](#held-targets)
- [Bleeding and Raise Dead](#bleeding-and-raise-dead)
- [The Cloak of Displacement](#the-cloak-of-displacement)
- [The Cloak of Arachnida](#the-cloak-of-arachnida)
- [Attacks of opportunity](#attacks-of-opportunity)
- [Staff sling stinkpots](#staff-sling-stinkpots)
- [Polearm reach](#polearm-reach)
- [Rings and cloaks of protection](#rings-and-cloaks-of-protection)
- [Helms give AC 1](#helms-give-ac-1)
- [Items saving against acid](#items-saving-against-acid)
- [Rangers' casting level](#rangers-casting-level)
- [Preservers' INT](#preservers-int)
- [Spells saved against with the spell save](#spells-saved-against-with-the-spell-save)
- [Fire, cold and electricity: DEX instead of a doubled d20](#fire-cold-and-electricity-dex-instead-of-a-doubled-d20)
- [Enlarge multiplies the weapon's dice only](#enlarge-multiplies-the-weapons-dice-only)
- [Spells roll to hit](#spells-roll-to-hit)
- [The enemies' strongest spells](#the-enemies-strongest-spells)
- [Travel time and waiting](#travel-time-and-waiting)
- [Resting as in AD&D](#resting-as-in-add)
- [Spells and psionics as the manual describes them](#spells-and-psionics-as-the-manual-describes-them)
  - [The spell records, Stinking Cloud, Chaos and Free Action](#the-spell-records-stinking-cloud-chaos-and-free-action)
  - [Turn Undead, Minute Meteors and Flame Arrow](#turn-undead-minute-meteors-and-flame-arrow)
  - [The saves, and the other spells and psionics](#the-saves-and-the-other-spells-and-psionics)
  - [Nine psionic powers by the book](#nine-psionic-powers-by-the-book)
  - [The monsters](#the-monsters)
  - [The braxat's acid breath](#the-braxats-acid-breath)
  - [The attacks of the Isles' creatures](#the-attacks-of-the-isles-creatures)

## The switches always on

(A note of its own, for every section below.) Most of the Options tab's switches went after 2.18
(the owner's call: fewer switches), and what they switched is always on. `game.ALWAYS_ON` names their
settings keys: the rule changes' (`game.RULE_SETTINGS_GONE`: `class_restrictions`, `multiclass_hp`,
`rolled_scores`, `adnd_tables`, `con_adnd`, `aging`, `dual_class`, `level_10`, `cahulaks`,
`creature_size`, `held_hit`, `protection_rules`, `item_saves`, `ranger_casting_level`,
`int_learning`, `spell_save`, `enlarge_dice`, `rest_heal`, `weapon_specialization`, `cha_prices`,
`thief_table`, `stealth`), and `combat_log`, `spells_manual`, `spell_to_hit`, `roll_store`,
`stealth_gear`, `pickpockets`, `elf_looks`, `cilla_elf`, `show_gear`, `shadows`, `dust`,
`see_through`, `targeting`, `scroll_map`, `camera_still`, `scene_pointer`, `mouse_start`,
`party_spread`, `effects_kept`, `show_usable` and `squares`. The rule changes still switched are `game.RULE_SETTINGS`
(`best_hit_die`, `half_giant_hands`, `helm_ac`, `kits`, `new_spells`, `travel_time`).

- `launch.load_settings` and `save_settings` drop those keys (`game.drop_always_on`, with the
  old names `no_doubled_save`, `buyback`, `backstab_dice` and `two_weapons`), so an older
  settings.json's `false` never reaches a reader.
- Even unread, they count as on: `game.setting_on` answers True for them and `launch.content`
  gives them True.
- `game.RULES_ALWAYS` puts each gone rule's bit in the rules words (`RULES`, `RULES_HI`) whatever
  the settings, as it did `RULE_TWO_WEAPONS`; the words' layout is as it was (no bit renumbered),
  but DSCLOG no longer reads those bits (below).

**What the code no longer has.** DSCLOG has no test of a gone rule's bit and none of the game's way
behind it (about 1.1 KB freed): what is left of those probes is `PROBE_DOUBLE` and `RL_HP` as bare
IRETs, `PROBE_ITEM_SKIP` only clearing ZF, `PROBE_TWO` without its first half (the game's DEX
bonus alone), and `CR_WEAPONS` always showing the weapon window. In the Loader, `prepare_patched_game` leaves out only Steady pace's patches when
it is unticked (every other group always in); `icons.write_resources` and `write_objects` always
write STORE and RECALL, the manual's and the size rule's texts, the elves' looks, Cilla and the
manual's monsters (the half-elf recolour stays, for a file without the pictures); `DiceLog` has no
switch attributes for them; `DiceLog.rules` and `game.RULES_IN_FORCE` start at `RULES_ALWAYS`, and
`GameData`'s and the dice log's branches on a gone rule's bit are gone. The tests of an off path are
tests of its bit clear (`ProtectionRuleTests.test_rule_bit_clear`, `StealthTests.test_rule_bit_clear`,
`SpecializeTests.test_rule_bit_clear` ...): the bit clear changes nothing.

**What stays switchable**: the six rules of `game.RULE_SETTINGS` (`RULE_HELMS`, `RULE_HALF_GIANT`,
`RULE_HP_BEST`, `RULE_NEW_SPELLS`, `RULE_HI_KITS`, `RULE_HI_TRAVEL`), DSCLOG's tests of them kept, and Steady pace's
patches. **What stays in the code although unreached in play**: the kits' functions' `spec` and
`adnd` arguments (`kits.war_hit`, `warrior_attacks`, `allows`, `slots`: their tests drive both), the
header's `PICK_ON` and `SKILLS_ON` bits (always all set by the Loader now, but their zero also means
"no Loader yet"). Where a section below names the game's way, it is the game's, for comparison;
`tests/test_launch.py`'s `test_old_false_for_an_always_on_switch_is_passed_over` pins the rest.

## Class restrictions

([In the features page](FEATURES.md#class-restrictions).)

How: DSCLOG adds the classes' limits where the game checks an item against
the classes allowed to use it (`INT CDh`; `DUAL_WARRIOR` lets a human thief or
preserver who was a warrior, or a thief who was a cleric, wear that class's
armour), a multiclass one's (or a human's who changed class to or from preserver) armour where the game
checks for "No spell use" (`INT CCh`: 0 casts, 1 priest spells alone, 2 nothing;
the test at 89B4Dh knows no spell, so its five callers weigh the answer: `gamepatch.ARMOUR_CASTS`), and a thief's armour
that isn't light at the end of the thief skill routine (`PROBE_BELT`: every
skill 0) and where an attack's backstab is set (`PROBE_STEALTH`'s `THIEF_REAR`),
both through `THIEF_HEAVY`. (`dsloader/restrict.py` says the same in Python, for
the tests.) A cloak's type (worn in the cloak slot, `+09h` 8) counts for AC as
armour does but isn't armour to the limits: the Cloak of Protection is for every
class (`CLASS_FORBIDS`, `restrict.is_armour`). A weapon the character has made
its own is left as the game has it, past the classes' limits
(`SPECIALIZED_BACK`, `restrict.specialized_back`): a dual-classed human's chosen
weapon specs once its new class's level has passed the warrior class's, and a
ranger's bow (every ranger has expertise with it, but never chooses it): a
multiclass ranger's always, a human's while a ranger or once past. `KIT_FORBIDS`
likewise passes a weapon of a type in the sheet's `SPEC_SLOTS` (`KF_CHOSEN`)
while the specs count (`SPECS_AWAKE`, `restrict.specs_awake`: one class; a
human's warrior class now or passed; a Battle Mage's kit awake), but for the off
hand's rules and when a weapon spec is being chosen (`KF_SPEC`).

A New character's starting weapons, armour and shields its classes can't use
(`restrict.usable`) are taken out of its lists (`weaponchoice.class_gear`, with
the rule on, after `finish_new` has made the starting long sword its weapon
spec's weapon, so a fighter/psionicist's becomes its club rather than going;
`ring.unlink` with `empty`, as a list of a character's may be left empty): the
game gives a character of several classes one class's gear (the first of fighter
or ranger, cleric, thief, psionicist, preserver and druid: seen in play, every
two-class combination as a half-elf) and puts what it can't wear in the
backpack.

In Wake of the Ravager (the port, `dsloader/ravager.py`; `RULE_RESTRICT` in `RULES_PORTED`): DSCLOG2's
`CU_SITE` (site 19, `class_can_use`: 775FDh, `mov [bp-1],al`, the end of the sequel's equip test, its
answer a byte) runs `CLASS_FORBIDS` with the sequel's offsets (a type's flags +0, material +4, armour
+0Bh 80h, classes +0Ch; a sheet's class bits +10h, race +12h, classes +1Bh, levels +1Eh) and the sequel's
`KIND_OF_TYPE`; `BELT_SITE` (site 20, `thief_skill_armour`: 8C7C5h, `mov ax,si / pop di`, the thief
skill routine 8C647h's end; its jump to the "pop di", 8C6C3h, sent to the same epilogue at 87443h in
the image, `thief_skill_armour_out`) gives 0 for a thief in armour that isn't light (`THIEF_HEAVY`, its
`ARMOUR_WORN` reading the item lists as `MELEE_IN` does); `THIEF_REAR`, called from `MISSILE_REAR`
(5C99Fh), takes the backstab back (the byte `[bp-21h]`, THAC0 `[bp-1Eh]`). The mod's bracers, robes
and Cloak of Protection (the sequel's types 102-145, in OBJEX2.GFF) aren't armour to the limits
(`ARMOUR_TYPE`), as in SL. With the kits `CU_SITE` asks the kit's own gear and its limits as SL's
`PROBE_CAN_USE` does (`KIT_ALLOWS`, `KIT_FORBIDS`, the Spellarcher's `ARROWS_FORBID`: [Kits in Wake
of the Ravager](DEVELOPMENT-KITS.md#kits-in-wake-of-the-ravager)). SL's `SPECIALIZED_BACK` is
DSCLOG2's too: a ranger's bow, and a dual-classed human's weapon specs once the new class's level
passes the old (`tests/test_ravrestrict.py`'s `test_dual_classed_specs_back` against
`restrict.allowed`). `CAST_ARMOUR` (site 21, `cast_armour`: 84F6Eh, `mov
ax,1`, the "yes" of the casting case, 84EE7h, of the sequel's "can this creature do it", 84E94h, which
reads the effect bits through 608h:25h: Can't Cast 68 is `test byte [bp-8],10h` there, never asked by
number) is `PROBE_NO_CAST`: for a multiclass preserver in armour, a helm too, or a human who changed
class to or from preserver, it answers 1 (priest spells alone), else 2 (the routine's own no is 0). The five places that ask (the
quick spells' icons, 59EA3h and 5A570h, a click on one, 5A174h, the USE screen's CAST, 973ABh, and its lit
picture, 97A56h) add the spell's list to it (`ravager.ARMOUR_CASTS`; the icons' "is it a wizard's" is
an `NS_CMP`, so the mod's new spells count right). The dice log's `no_spells` follows it. A new character's gear its classes can't
use is left behind as SL's is (`weaponchoice.class_gear`, from `RavDiceLog._gear_pass` after the
kit's own step, `ravkitstart.kit_gear`). [Played](../playtest/logs/2026-11-22-ravager-class-restrictions.md):
the equip test, the thief skills, casting in armour and the backstab in a fight.

The sequel marked clubs, bows and slings as having no material. That caused
`SPHERE_ALLOWS` to reject them before the material test could match.
`ravager.RAV_MATERIALS` gives clubs and bows wood and slings leather, as in Shattered Lands.

## Multiclass hit points

([In the features page](FEATURES.md#multiclass-hit-points).)

The game's most hit points (874B0h): the sheet's total of rolled dice (`+0Ah`,
each new level's die added at 8735Eh), scaled by the levels now over the
levels before any were lost (`+24h`, `+3Fh`), divided by the number of
classes, plus CON's bonus (8757Ch: the warrior levels, capped at the last
that rolls a die, at the full bonus, the highest class's other capped levels
at up to +2). When CON changes it works back to the total (877BEh: the most
less CON's bonus, times the classes).

How: where the game adds CON's bonus (`INT CAh`, 87523h) and takes it off again
(`INT C9h`, 877DAh), DSCLOG (`CON_SHARE`) puts in Demihuman Deities' for a
character of more than one class: (total + bonus × dice) / classes less
total / classes, the dice each class's levels up to its group's last that
rolls one (the game's table, `+group × 4 + 1`), the bonus the table's
warrior bonus (`+52h` + CON) if a class is in the warrior group, else at most
+2. One class, or a human: the game's own.

In Wake of the Ravager the routines are SL's (the most 95193h, CON's 95261h, the reverse 954A5h), the
sheet 42h bytes (levels +1Eh, before any were lost +39h), CON the creature's +1Bh, the hit point table
SL's own bytes at the load + 45BEh. DSCLOG2's MC_CON (site 25 at 95208h) and MC_UNCON (site 26 at
954BDh) put in the same CON_SHARE, with the rule (RULE_MULTI_HP). The sequel works the most out only
at a level up (957E2h) and when a character is made from a script (6E8CEh, the reverse).
`ROLL_MAX_HP` (over 9506Ch) works it out as SL's does, right after each die. The sequel's level-up counts the
new level in +1Eh before the die and in +39h only after it (9577Dh), where SL raises both before, so the total
was scaled up by one level: the most hit points stood too high (82 for 80, a fighter 9/preserver 11) while
CHOOSE A SPELL and the weapon window were open. `ROLL_MAX_HP` now holds +39h at least at +1Eh for its
working out and puts it back, since the game picks the spells by the difference (2026-12-24).

## Hit dice: the better of two

([In the features page](FEATURES.md#hit-dice-the-better-of-two).)

How: where the game has rolled a level's die (`INT BAh`, in place of the
`mov cx,ax` after the roll, DSUN.EXE 87319h), DSCLOG keeps the first roll
and sends the game back to the start of its roll (872FDh), so both rolls are
the game's own and the dice log sees both; the second time it keeps the
better. Creation goes through the same routine, a die for each starting
level.

## Scores and hit points as rolled

([In the features page](FEATURES.md#scores-and-hit-points-as-rolled).)

The creation screen (overlay at 65480h; `DS:11A0h` the creature being made,
its scores from `+22h`; `DS:119Ch` the sheet, the hit points its `+8`):

* A click on a score (handler 637F8h) goes to 65480h, which takes the click's
  +1 or −1, keeps the result between the least (67399h, `DS:4994h`) and the
  race's most (`DS:4992h`), going round from one to the other, and writes it
  (`mov al,[bp-2]` then `mov es:[bx+22h],al`, 655C6h), then redraws the
  scores (65168h).
* A click on the hit points (63A24h) adds +1 or −1 (`add ax,[bp-2]`, 63A49h),
  kept between the least and most the classes could roll (`DS:4998h`,
  `DS:4996h`).
* The die, a race or sex chosen, or a class (657BBh, DI 1 to roll, 0 to keep
  the scores) sets the six in one of three loops by kind of class (65944h,
  65979h, 659AEh: `mov es:[bx+22h],al`), each through 6490Dh: the best of
  four 4d4 + 4 + the race's, or with DI 0 the score kept and raised to the
  class's least.
* 65168h puts back what was under the scores, from a copy taken when the
  screen opened (`0A0:30C3h`, the box at `DS:0F62h`: x1, y1, x2, y2, the first
  of ten), then draws each value with the game's text routine.

How (`RULE_HI_ROLLED`, the second rules word's 32: `game.RULE_ROLLED`): no
interrupt vectors were left, so the eight sites share `PROBE_CR_SPELLS`'s
(`INT 98h`), the byte after the `INT` saying which (`RL_SCORE` 1, `RL_HP` 2,
`RL_ROLL` 3, `RL_SUM` 4, `RL_CON` 5, `RL_TRY` 6) where `PROBE_CR_SPELLS`'s own
has its NOP; DSCLOG moves the return address past it.

* `RL_ROLL` (the three loops' write, `INT` + site + NOP) writes the score; at
  CHR it keeps the six's total as the most (`RL_POOL`): with DI 1 the total,
  with DI 0 the total if more.
* `RL_SCORE` (655C6h) lets a lowering through; a raise is kept to the score
  plus what's spare (the most less the six's total), the score as it was if
  none.
* `RL_HP` (63A49h) leaves out the `add`.
* `RL_CON` (5, in place of `les bx,[119Ch]` + NOP at 63946h, in the score
  click's CON case at 63915h, after it has had 655D6h work out the least and
  most hit points again without rolling): the game only keeps the hit points
  within the new range, so a CON raised added nothing. `RL_SCORE` keeps the
  most (`DS:4996h`) before every click; here the hit points move as far as it
  did, which is CON's bonus for every level as the game counts it, and the
  game's clamp follows.
* `RL_SUM` (in place of 65168h's `add sp,4` after the copy is put back) draws
  `SUM:` 23 pixels left of the scores and the totals, `99/101`, on the line
  under CHR, with the game's text routine as the Loader's other lines are.
  The scores' box is made a line taller and wider (`rl_sum_box`: x2 48 to 77,
  y2 178 to 185, in the game's data) so the copy put back clears them.

The dice log adds the six's total to the creation lines. The die rolls a whole
character many times while it tumbles, about 100 `rand()` calls each, more
than the ring holds between two reads, so the log would miss a character's
rolls. `RL_TRY` (6, whatever the rule, in place of `add ax,[499Ah]` + NOP at
6498Bh, in 6490Dh: AX a 4d4, `[BP+8]` the ability, DI the try) keeps each 4d4
in the header (`+282`, four for each ability) and counts them (`+280`); the
log reads them once the count has been still for 0.3 s, and doesn't report the
ring's missed rolls while it moves.

Verified in play (no log kept). DONE on a preserver still opened CHOOSE A
SPELL (`PROBE_CR_SPELLS`).

In Wake of the Ravager the creation screen is SL's code 7D89h on (the data 6C0h back: the least and
most score DS:42D4h, 42D2h, the most hit points DS:42D6h; the creature being made DS:142Dh, its scores
from +19h; the sheet DS:1429h). DSCLOG2's RL_SCORE, RL_HP, RL_ROLL, RL_CON and RL_SUM (sites 27-31
at 6D1DDh, 6B7D2h, the three loops' 6D55Ah, 6D593h, 6D5CCh, 6B6CFh and 6CD98h) do what DSCLOG's do;
the die's loops read the roll flag from `[BP+6]` (SL's DI). The scores' box (DS:11F4h) is made a line
taller and wider as SL's. `RL_TRY` (site 81 at 6C585h, SL's 6498Bh) keeps each try's 4d4 for the dice
log's creation lines, as SL's (`RavDiceLog._creation_pass`, the header's +280 and +282).

## AD&D's class tables

([In the features page](FEATURES.md#adds-class-tables); `tables.py`.)

The game's XP table is 8 rows of 20 words (classes 1-8: cleric, druid,
fighter, gladiator, preserver, psionicist, ranger, thief; the gladiator's row
the fighter's), at its segment + 27Ch + the row x 40 + the level x 2, in
hundreds. Its THAC0 routine (87666h) takes off 20 the most of each class
group's (level - 1) x factor / 12: priests 8, warriors 12, wizards 4, rogues
and psionicists 6 (the records at `LEVEL_HP_SEG`: hit die, last die level,
fixed gain, factor); only the priests' differs from AD&D's. Its slot routine
(5E0ACh) asks 5E4C2h for each class (the class, a near pointer to the pair
level, WIS, the spell level 1-5), which applies one rule word for each byte
of the pair (`GameData.max_spell_slots`).

How (`RULE_HI_TABLES`, the second rules word's 8: `game.RULE_ADND_TABLES`):
`PROBE_XP` (`INT 90h`) replaces `imul eax,eax,64h` where a level up (87BBBh)
and View Character (67D41h) read the table: `XP_NEED` gives the row and
level's from `ADND_XP` (`PROBE_XP_NEXT` uses it too). `PROBE_PRIEST_THAC0`
(`INT 8Fh`) replaces `mov [bp-2],ax` (876ABh) in the THAC0 routine's loop: for
the priest group (CX 0), 2 x (level - 1) / 3. `PROBE_ADND_SLOTS` (`INT 8Eh`)
replaces `nop / push cs / call 5E4C2h` (5E240h): for a cleric, druid or
preserver it calls the routine with the level byte 0 (WIS's part alone; the
routine keeps only SI, DI and BP, so the probe keeps the rest) and adds
`ADND_SLOTS`; anyone else, the routine as it was.

The saves: the game's save routine (877EBh, called only at a level up, 879B5h) finds each class
group's best level (876C3h: [BP-0Ah] + group x 2, the groups by the class at 420h:10h + class:
clerics and druids 0, fighters, gladiators and rangers 1, preservers 2, psionicists and thieves 3),
then for each group with a level and each of the five saves takes the group's 1st-level save less
(level - 1) x a rate / 100 (`[BP-2]`, plus a dwarf's or halfling's CON / 3.5 for group 1 or 4), but
no more than the table's third byte (420h:6Ch + group x 15 + save x 3: the 1st level's, the rate,
AD&D's last save), and keeps the lowest of the groups in the sheet's +37h..+3Bh. That third byte is
AD&D's best save, not the most a save improves, so a warrior's stop at 11/11/11/13/11 from 10th level.
And the game puts psionicists with thieves (group 3), at the best level of either.
`SAVE_BASE` (site `SAVE_BASE_SITE`, NS_IMAGE + 123, gamepatch `save_table`) replaces its `mov
al,es:[bx+6Ch]` (878F7h, 5 bytes) before `cbw / sub ax,[bp-2]`: with `RULE_HI_TABLES` AL is the
Player's Handbook's save (Table 60), 2 at least (`SAVE_LEAST`), plus the game's whole `[BP-2]`, so the
game's sum is the Handbook's save. Before 2026-12-15 only the improvement was added back, so a dwarf's or
halfling's CON / 3.5 still came off a warrior's five saves (once under 0, a byte of 254 no roll makes): a
bonus by class group where Dark Sun's is by kind of save, found by the Preserver Engine's team (their
`DwarfSaveBonusByGroup`); the racial bonus is now `RACE_SAVE`'s, at the roll ([CON as in
AD&D](#con-as-in-add)), and `savemend` puts an old party's saves right at load; for group 3 the sheet's classes (DI the creature: DS:1661h + DI
x 47h, classes +21h, levels +24h) give a thief level and a psionicist level, and AL is the better of the
thief's save at the one and the psionicist's (Dark Sun's Table 8) at the other; without the rule, the
game's byte. The code and the bands (`SAVE_BANDS`, 33 of a first level and five saves: the four
groups', then the psionicists', `tables.RAV_SAVE_BANDS`, `class_saves`) are `dos/save_bands.inc`'s
macros, `SAVE_BASE_CODE` and `SAVE_BANDS_DATA` (the bands in DSCLOG's tail), shared with Wake of the
Ravager's DSCLOG2, whose routine (954D2h) is the same (its site 116; the sheets at `SHEETS_PTR`, 48h
bytes, classes +1Bh, levels +1Eh). Levels past a set's last band (21st) use it. `test_slsaves`,
`test_ravlevelcap`; `test_tail_reads` holds both helpers' bands in the tail (SAVE_BASE reads them through
`TAIL_SEG`) and every table read through its own segment.

The games work the saves out only at a level up and on the creation screen, so a loaded party keeps what
its sheets had (the game's own old table, or Wake of the Ravager's nonsense of 2026-11-27 to 28, its bands
read from the wrong segment). The dice log (`savemend.py`, the pass's `mend_saves`, both games) puts each
member's saves as the routine would now, once each time a game is loaded (not on the creation screen or
in a fight), with a line for each member changed ("Kel's saving throws worked out again: PPD 81 to 10,
..."); `test_savemend` (the numbers plays saw the game put).

In Wake of the Ravager (`RULE_ADND_TABLES` in `RULES_PORTED`) the table is RESOURCE.GFF's DATA 1000,
read through 5C8:20 (the resource, the row 0-7, the index) at eight places (6C3E4h, 6C48Ah, 6C4CCh,
6FB8Bh, 958E3h, 95931h, 9597Ah, 95C84h): the creation screen, View Character and the level up, which
also caps the XP at the level 3 above's. It runs to 20 levels and is AD&D's but for the thief's,
gladiator's and ranger's 2nd levels, the druid's from 11th (the cleric's copied), the gladiator's 16th
and up (the fighter's) and the psionicist's 18th and 19th (1,400,000 and 1,700,000). DSCLOG2's
`XP_NEED` (site 32, `xp_need_*`) replaces `add sp,6 / imul eax,eax,64h` at each: the game's x 100 but
for those (`XP_FIXES`, tables.RAV_XP), the arguments taken off as the ADD did. The THAC0 routine
(9534Ch, run only at a level up, its answer the creature's +16h) and the slot routine (62A10h, asked
from 62893h at a rest) are SL's. `PRIEST_THAC0` (site 33 at 95391h) and `ADND_SLOTS` (site 34 at
62893h) do what DSCLOG's do, with the sequel's own tables to 30th (`tables.RAV_PRIEST_SLOTS`,
`RAV_WIZARD_SLOTS`, `RAV_DRUID_SLOTS`, `RAV_RANGER_SLOTS`, read by `tables.rav_slots`): the Player's
Handbook's to 20th, then the owner's to 30th. The class byte is the low byte of the pushed word. From 20th
the Dragon Kings' high levels are added: a wizard's 10th (`tables.DK_WIZARD_TENTH`, one slot at 20th to
four at 29th) and a cleric's 8th to 10th (`DK_PRIEST_HIGH`, one 8th at 20th to 4/3/3 at 30th). The
slot routine so answers spell levels 1-10 (`SPELL_LEVELS` 10 in `ravlog`; a druid's slots stop at 15th's
and get none of these). The rest's refill of each member's slots left (693A2h) stopped at the 9th
("cmp word [bp-2],9" at 693F3h). The `slots_tenth` patch makes it 0Ah, filling the wizard's +9 and the
priest's +14h bytes, which no other code reads. The USE screen's SPELLS LEFT then has a line for each
level ([USE screen](DEVELOPMENT-SCREENS.md#spell-slots-on-the-use-screen)); the player's table is
[MAGIC's spell slots](MAGIC.md#spell-slots). The dice log's slot counts follow
(`RavGameData.adnd_slots`). Shattered Lands' tables (`WIZARD_SLOTS`, `PRIEST_SLOTS`) end at 12th, its XP
cap (#1053).

## CON as in AD&D

([In the features page](FEATURES.md#con-as-in-add).)

Regeneration: the game's routine (227E5h, called often; it acts once more than
300 seconds of game time, the clock at 3781:35Bh, have passed since the last,
DS:1654h) gives each party member a psionic strength point for each 300
seconds and, with CON 20 or more, a hit point for each 300 too, at any CON,
dropping what is left over. DSCLOG's `REGEN_SITE` (228BFh, after its
`div ebx`) with `RULE_HI_CON` (`game.RULE_CON`) adds the seconds to the
member's own count (`REGEN_SECS`, the remainder kept) and gives a hit point
for each (26 − CON) × 600 seconds: AD&D's one an hour at 20 to one every 10
minutes at 25. The psionic points are left as they are.

Dwarves' and halflings' saves: the save modifiers (79D3Ch) add, to the
paralysis/poison/death save alone and whatever its cause, a dwarf's or
halfling's CON × 2 / 7 (79F3Dh) and then the saving throw's CON adjustment
(5EA91h, the table at DS:810h by CON); the level up takes the same CON × 2 / 7
off a warrior's five saves (above). Dark Sun's rule (*Dark Sun Campaign
Setting*, Tables 9 and 11) is a bonus by CON, +1 at 4-6, +2 at 7-10, +3 at
11-14, +4 at 15-18, +5 at 19-21 and a dwarf's +6 at 22 and up, for every
class, against rods, staves and wands, wizard spells and poison: found by the
Preserver Engine's team (`DwarfSaveBonusByGroup`). DSCLOG's `RACE_SAVE` (site
`RACE_SAVE_SITE`, gamepatch `race_save`, 79F3Dh, the 41 bytes up to the CON
adjustment's call) with the rule adds it to SI when the save is rod, staff and
wand (2), the spell's kinds word (`[BP-4]`) has poison (bit 0), or the spell
is a wizard's (0-68, the new 196-201), and marks it given (`race_given`);
then goes on at the CON adjustment's call (79F66h) for save 1, past it
(79F6Fh) for the rest, by the INT frame's return address. `CON_SAVE` (5EAA1h)
gives CON's adjustment as the table has it unless the bonus was given (then
0). Without the rule, the game's CON × 2 / 7 on save 1 alone. The Loader's
saves (`GameData.save_modifiers`, `saves_now`: `game.race_bonus`,
`race_save_counts`) do the same. Played 2026-12-15 (a Templar made a dwarf in
memory: +4 against a wizard's Hold Person, none against a priest's; a Guard
made a halfling +5 against a priest's Poison;
[log](../playtest/logs/2026-12-15-dwarf-halfling-saves.md)); the sites are
checked by the emulator (`test_dwarves_poison_saves`, `test_race_saves`).

In Wake of the Ravager (`RULE_CON` in `RULES_PORTED`) both routines are SL's: regeneration at 264BFh
(the last time DS:19B8h, the creatures' +1Bh CON, 31h bytes a creature) and CON's save adjustment at
1D35Bh (DS:880h by CON), added with a dwarf's or halfling's CON x 2 / 7 by the save modifiers (83606h,
the race's at 83A56h) and by the second saving-throw routine's modifiers (8DFC4h, at 8E067h: a save with
no spell). DSCLOG2's `REGEN_SITE` (site 35, `regen_rate`, 26599h), `RACE_SAVE` (site 177, `race_save`,
83A56h: the sheet's race +12h, the creature's CON +1Bh, DI the modifier; the sequel's wizard spells 0-72h
and 320-337 but its priests' 326 and 327), `RACE_POISON` (site 178, `race_poison`, 8E067h: no spell, so its
paralysis/poison/death save taken as against poison, as the game did, and its rod/staff/wand save) and
`CON_SAVE` (site 36, `con_save`, 1D36Bh) do what DSCLOG's do, each with the rule; `race_bonus` is
`shared_routines.inc`'s. Played 2026-12-15 in the Tyr ambush (the Draxans made dwarves: +5 against
Ar'Anda's Fireball, saves of 15 and 17 against 13 that the game halved; none against a priest's Hold
Person; +5 against a thri-kreen's paralysing bite).

## Dual-classing as the manual has it

([In the features page](FEATURES.md#dual-classing-as-the-manual-has-it).)

DUAL is on the two portrait menus (70CE4h and 70F03h) for a human (+18h 1) whose
sheet's first level (+24h) is 2 or more, and the DUAL window (866C7h) greys each
class 1-17 by 86E94h(member SI, class DI): human; the current class's (the
sheet's +21h) one prime requisite on the creature (+22h + the ability the
game's table gives: 338:0180h + row x 3, the row from 338:00CAh + class x 2) 15
or more (86EFCh); the new class's 17 or more (86F31h); the third class slot
(+23h) empty; the level 2 or more again (86F58h); no group the character
already has; a ranger good, a druid true neutral. The game's table has one
ability a class (a ranger's, druid's and psionicist's WIS).

`RULE_HI_DUAL` (`game.RULE_DUAL_CLASS`, always on) is DSCLOG's; the five compares are
sites in every game's copy: `DUAL_LEVEL` (`dual_level_menu`, `dual_level_view`, `dual_level_window`:
the game's `cmp byte [es:bx+24h],2`, 3 with the rule) and `DUAL_PRIMES` (`dual_old_prime`,
`dual_new_prime`: with the rule every prime requisite of the class,
`DUAL_PRIMES_OF`'s bits, the manual's as `tracker.PRIME_REQUISITES` has them,
the old class at 15 or more, the new at 17 or more, on the creature's scores
as the game reads them). Each sets the flags for the game's own jump after it.
The old class is the sheet's first, as the game's (a second change checks the
first class's level and primes, the game's way). Checked by the emulator
(`test_group4`'s `test_dual_level`, `test_dual_primes`). The classes a kit bars, and the sphere
menu after CLERIC, DRUID or RANGER, are the kits' ([Where each effect goes](DEVELOPMENT-KITS.md#where-each-effect-goes):
`PROBE_DUAL_BAN`, `DUAL_SPHERES`, `PROBE_SPHERE` and its `SPHERE_BARRED`).

**The old class rests** (`oldclass.py`, both games, always on). The games ask one routine for a member's level in a class (SL `5D504h`,
the sequel's `61CACh`): the thief skills, the psionic power check's level, a druid's +2 on saves, the best healer at a rest. It had no
test for a human's old class. Now places 1 and 2 of a human's sheet count only with a level below place 0's. Without the class it
returns 0, and 1 for a psionicist, so a resting one's powers work at level 1. `game.class_level` is the same rule, and
`game.class_asleep` tells it from having no such class. The helpers show the thief skills of anyone with the class, so `stats_head` sends
six zeros for a resting thief. Tests: `tests/test_oldclass_control.py`, which runs the patched routines in Unicorn.

In Wake of the Ravager (`RULE_DUAL_CLASS` in `RULES_PORTED`) the code is SL's with the sequel's records
and unsigned jumps: the two portrait menus' test (7926Ch, 7948Bh) and the DUAL window's (94BCCh) are
`cmp byte [es:bx+1Eh],2`, the primes `cmp byte [es:bx+19h],0Fh` and `...,11h` (94B70h, 94BA5h; the
creature's scores from +19h, the class map 360h:9Dh). DSCLOG2's `DUAL_LEVEL` (site 37) and
`DUAL_PRIMES` (sites 38 and 39) do what DSCLOG's do with the rule, the game's compare without;
`DUAL_PRIMES_OF` gives the sequel's classes 18 and 19 a wizard's INT and a priest's WIS. Of the kits'
parts DSCLOG2 has the KIT menu the change ends with (`DUAL_KIT`, site 76, a barred kit left off by
`DK_BANNED`: [Kits in Wake of the Ravager](DEVELOPMENT-KITS.md#kits-in-wake-of-the-ravager)), then
`DK_SECOND` (an Elementalist's second sphere) and `WP_ASK` (SL's `LV_CHECK`: a new warrior's weapon
picks). `DUAL_BAN` (site 89, "or al,al / je" at 943D5h after the class test, SL's `PROBE_DUAL_BAN`)
greys the classes a kit bars, its `DUAL_SPHERES` making the sphere menu's texts (DS:2B4Bh) WATER ONLY
for a Healer; `DUAL_SPHERE` (site 103, "cmp ax,1" at 94880h, SL's `PROBE_SPHERE`) makes a Healer's
answer water and a barred sphere's class no change (948AAh). Tests: `tests/test_ravkits.py`'s
`test_dual_ban` and `test_dual_sphere`.

## Ages and magical aging

([In the features page](FEATURES.md#ages-and-magical-aging).)

How: the Loader (`aging.py`, with `RULE_AGING`, RULES_HI's 256) keeps each
party member's age in the sheet's +17h (`SHEET_AGE`: the age less the race's
base starting age, plus 1; 0 none yet, a thri-kreen's 6 being its base), the
byte the packed weapon specs leave free ([weapon specialization](DEVELOPMENT-CHARACTERS.md#weapon-specialization)). A member
with none gets its starting age (`give_ages`, Table 7's dice rolled: the game's own party, one
from before ages; the dice seeded with its name, race and scores, `starting_rng`, so a save with
none loaded again gives the same age, as it didn't up to 2.21.5; no line in the log since 3.0.0, but for a made character's, `made_age`; in the dice log's item pass, not
while DSCLOG's weapon window is up: its trial puts the four bytes back as they
were). `age_by` moves an age (Haste, Restore Youth): the categories reached or
left change the sheet's scores and the creature's (`changes`, Table 8, the
scores kept within 3 to 25), and the maximum (`most_age`: the race's base and
dice, seeded with the character's name and race, so always the same) kills
(`kill`: no hit points, the game's dead status). The Loader puts the age, its
category, the next and its age in each member's STATS (+28h on: `STATS_AGE`),
and DSCLOG's `AGE_TEXT` writes the age, `AGE: 23`, in the inventory panel's
free row between the saves and STR (`PROBE_INV`, `AGE_INV_Y`; the THAC0 and
save rows 3 pixels higher than before to make room). The category and the
next are for the Characters tab; the game's screens show only the age (the
inventory panel and the creation screen, below).
Verified in play (no log kept).

### Haste's aging

The dice log's `effect_changes`, as a Hasted effect (22) starts
on a combatant (not one a game just loaded has), calls `aging.hasted`: a system
shock roll by the creature's CON (`SYSTEM_SHOCK`, the Player's Handbook's
table), death on a failure (`kill`: HP 0 and the dead status, which the game
takes as dead: no more turns, no part of a kill's XP, "Dead" under the portrait),
else a year (`age_by`) for a party member. The rolls are the Loader's, logged.
Verified in play (no log kept).

### A kill's experience and Aid's end

The user's choice of 2026-12-29, both games, as the *Player's Handbook* has them.

- **A kill's XP** (`SHARED_kill_share` in `shared_routines.inc`; program patches `kill_share`, `kill_paid`, `kill_rounds`,
  `kill_living`): the game's award (592B2h; the sequel's 5D9E7h) divided the foe's XP by the members there and paid each through
  6B817h (744A4h), which passed over a status above 2 or a side that isn't the party's. The helper now counts the members whose
  status is under 5 and gives AX, a part, and SI, 4 x the rounds - 1: a part is a signed word, so more than 32,767 is paid in
  several rounds. The mark `KILL_MARK` at [BP-2] of the kill's frame tells `kill_living` that a kill pays. The scripts' calls
  have no mark and keep the old test. In Shattered Lands a member on side 4, no side, gets nothing (issue 1970): the arena's script puts the
  party there for the opening's show (81094h) and back on side 1 after it (81100h). No script of the sequel changes a member's side.
- **Aid's end** (`SHARED_aid_ends`): as an Extra Hit Points record of Aid's (spell 80; 127 in the sequel) or Life Draining's (146; 243) ends, hit points above
  the most, plus what other such records gave, go. It runs before the record is taken off.
- No interrupt was free for them: both share the site of an effect's end (`NS_SIDE` in Shattered Lands, `BERSERK_END`, 246, in the
  sequel), and the way back tells the kill's call apart. `tests/test_aid_and_kills.py` runs them with the games' own code.

### Restore Youth

Restore Youth (211, a cosmos spell: `COSMOS_MASK` in DSCLOG's `P6_MASKS`) is
Cure Critical Wounds' record with its dice (+1Ch to +1Eh) made 0 and no
handler, so the game casts it as a touch spell that heals nothing. The dice
log's `KIND_CAST` line for it calls `aging.restore` with the target and the
caster's level (`effect_caster_level`): a system shock roll, then `age_by` back
by the level, never below the character's true age (`start_age`: the race's
base and the roll kept on the sheet, `game.sheet_roll`, with the game's years;
no cap on the years magic adds). Verified in play (no log kept).

### Natural aging

Each character ages on a birthday of the Merchants' Calendar (`tyrcalendar`: the year 375 days, `YEAR_DAYS`;
twelve months of 30 days and the festivals Dessalia, Assalia and Zenalia of 5; a king's age of 77 years named
from the boxed set's 11 endlean and 7 seofean; the months and festivals from the Ivory Triangle's calendar,
TSR 1993). The day comes from the name and race alone (`birthday`: a 16-bit sum, seed 5459h + race x 257, x 31
plus each of the name's first 15 bytes, then x 25173 + 13849, mod 375, plus 1), so no save holds it and an old
save has one too. The clock's 0 is 08:00 of the game's opening day (`game.CLOCK_START`; the year's day
`START_DAY`: 105, 15 Macro, in Shattered Lands, 230, 15 Octavus, in the sequel) and a day begins at midnight, so
day D's first birthday is `(D - START_DAY) x DAY - CLOCK_START` from the clock's 0, a year later when that is not
past 0 (`birthday_clock`: a day already gone, or the opening day itself, comes round a year on). Shattered Lands begins in the Year of Priest's Defiance (year 26 of king's age 190, the
year of Kalak's death: Free Year 1), Wake of the Ravager a year on (`START_YEAR`), and the year a character was
born is the present year less the age, less one more while this year's birthday is still to come
(`born_year`; `aging.born` for a party member, which `widesheet` sends to Recompiled's wide inventory and the
Characters tab shows).

The dice log's `_natural_aging`, after `give_ages`, looks only when the look is steady (the same party as the
last, the clock on by no more than 49 hours, `NATURAL_JUMP`, and the year count as the last look found it: a game
being loaded may have its flags before its clock, or its clock before its sheets, for a moment) and the flags
have a place in memory (`flags_ready`: their far pointer not null); then `aging.birthdays` gives each living
member a year for each of their birthdays the clock passed since the last look (`birthdays_passed`), the stored
age on, a line (`16 Fortuary is Gerakis's birthday: Gerakis is 35.`) and the categories reached (`_changed`, as
`age_by`), death at the most the race lives. A load or a jump of more than 2 days gives none: a birthday passed
there, or with the game run without the Loader, is not made up. The age is in the save, so a save never gives a
birthday twice. A creature or sheet read short (memory read in part) raises `aging.ShortRead`: the pass's writes are put
back and the last look's clock kept, so the next whole pass gives the birthday (Codex's review of #945).

Shattered Lands still keeps the count of the clock's years in its flags (`counted_years`, `set_counted`: flag
798 set once the count has begun, 799 to 806 the number; [The Loader's game
flags](DEVELOPMENT-INTERNALS.md#the-loaders-game-flags)), `natural_years_due` setting it up to the clock's years
and never lowering it, for Restore Youth alone: its floor, the true age, is `start_age` plus the more of
`natural_years` (the count where that is more, so a save counted on the 365-day year up to 2.21.5, `OLD_YEAR`,
never has an old year taken back as magic's: Codex's review of #922) and the birthdays the clock has passed.
Wake of the Ravager keeps no count (`keeps_year_count` False: flags 798-806 are the sequel's own), so there
`natural_years` adds the years an earlier Loader may have given on the old year before the log's watch began
(`old_year_clock`, the clock at its last load or jump). A save aged on the year's turn before birthdays came
(2.21.6): each character's first birthday after it may come up to a year early or late, once.
Verified in play (2026-12-16, both games on Recompiled: the clock moved across Gerakis's 16 Fortuary in Shattered
Lands and Thy'rokh's 8 Thaumast in the sequel, the dice log's line and the inventory's AGE one on, the birth year
the same). Tests: `test_birthdays`, `test_restore_counts_the_games_years`, `test_the_log_counts_each_year_once`,
`test_a_long_jump_is_not_a_birthday`, `test_a_short_read_loses_no_birthday` (and test_ravlog's), `test_a_save_is_as_old_as_its_count`, `test_a_load_caught_halfway_ages_no_one`,
`test_athas_year_is_375_days`, `test_old_years_stay_lived`, `test_ravager_keeps_old_years_lived`,
`test_a_birthday` and `test_watched_years_are_the_new_years` (test_ravlog), test_tyrcalendar.py (the calendar,
the birthday sum's fixed values, the wide sheet file's Born tail).

### The age on the creation screen

`CR_AGE`: the age the character will start at, Table 7's dice rolled for real
(`age_dice`: its race's dice from `AGE_RACES`, each die from `age_rand`, an LCG
`x * 25173 + 13849` xored with the BIOS tick count at 0040:006Ch, its high byte
mod the sides), kept as the roll less the dice count (`CR_ROLL`, 0 to 20) and
the race it was rolled for (`CR_RACE`; `cr_rolled` rolls again whenever the race
isn't that one), drawn above RECALL, in the PSP box's row: nothing of the
game's is drawn there, and the PSP box (the screen's 8th, `DS:0F62h` on) is
widened to x 200 (`cr_age_box`), so its saved background, put back each time
PSP is drawn, clears it. It is drawn after PSP: at 65A89h (the die, a choice,
the screen opening: a new roll, `CR_RACE` cleared, except while RECALL puts a
stored roll back, `CR_KEEP`) and at 63A13h (a click on CON: `CR_AGE_CON`, the
roll kept); and, as a name changes after those (the game's own, 66045h and
6349Fh, a figure clicked; one typed, 63AE8h, or the game's put back when none
is, 63B2Dh), again then: the PSP box put back (`0A0h:30C3h`, the operand read
from the overlay's code as loaded: its selectors fixed up there), PSP drawn
again as the game draws it (centred on its x, 6 pixels a character: its own
routine, 538h:43h, is an overlay stub, not for calling from an interrupt) and
the age (`CR_NAME`). STORE and RECALL keep `CR_ROLL` and `CR_RACE` with the rest
(`rs_xfer`). DONE puts the roll and the age in the new member's sheet
(`AGE_PUT`, in `CR_WEAPONS`: the v2 layout of the [weapon specs](DEVELOPMENT-CHARACTERS.md#weapon-specialization); no race
known, `ROLL_UNKNOWN` and no age), so the Loader's `give_ages` leaves it be.
EDIT on a party member (the portrait's menu) opens the same screen on a copy of
its sheet, which the game tells from a new member by DS:0E9Ch (-1 new, else the
member: 65C6Dh). `CR_OPEN` (a site at 65C68h, `mov byte [1A58h],0FFh`, just
before that test) keeps the member's race, classes (as the sheet numbers them, and as
the screen does, `KIT_CLASS_OF`), kit, `+14h` dword and six scores (`ED_*`), puts
its kit on the copy (which the game's copy leaves out) and its classes in
`wp_classes_seen` (else `KIT_STALE` takes the kit off both sheets), and its
roll in `CR_ROLL`: the age shown is its own (`ED_AGE`) until the scores change
(`ED_ROLLED`: the die; the hit point die's probe runs at the opening too). The
panel's opening gives the kit back while the race and classes are the member's
(a multiclass kit's number is its race's group's) and, for a Healer, water is
marked (`HEALER_BARRED`, as the kit page has it). At DONE,
`CR_WEAPONS` asks for no weapon specs while the classes and kit are the
member's (`ED_SAME`), keeping its specs with the screen's roll and age
(`ED_KEEP`; an older sheet's dword as it was), where the game's EDIT would take the kit
away, roll a new age and ask for the weapon specs again. Verified in play (no log kept).
Tests: `test_edit_keeps_its_specs`.

The THAC0 line drawn beside the hit points, on the same redraws: [The creation
screen](DEVELOPMENT-SCREENS.md#the-creation-screen).

Before 2.13.2 the age was rolled from the name and race (`natural_start`, a
16-bit hash, DSCLOG's `AGE_ROLL` then); a character given one keeps it, and
`give_ages` puts that roll on its sheet, silently. `CR_AGE` and `CR_NAME` keep
their way back in their own words (`cr_ip`, `cr_cs`, `cr_fl`), apart from
`RL_SUM`'s, as they call the game's code before going back. Verified in play (no log kept). Tests: `test_age_dice`
(each race's rolls in range, a human's all 0 to 7), `test_age_put`,
`test_name_redraws_psp_and_age` (the operands read from the overlay's code, PSP
centred, the age; none called for an operand not fixed up).

### Grey hair on the map

`greyhair.py`: as the Loader dresses a member's
pictures (`sprites.Pictures.build`), after their gear, the hair is recoloured
by their age category (`stage_of`; the redraw keys on it, so a category reached
redraws them), only on pixels still in the hair's own colours, by `MAPS` (each
look's colours to the stable greys 208-217 and white 46; `SPECKLE` streaks a
category). The hair to grey is found apart from the gear's (`greyhair.hair`, so
helms and cloaks don't move): spriteparts' way, with each race's corrections
found frame by frame for each race (`COLOURS`, the hair's missing shades;
`STRICT`, the search kept in the hair's zone where the face has its colours;
`HEADS`, the bow frames, whose bow tip was taken for the crown; the
half-giants' face masks and the halfling man's `FACE_FROM` and short hair; the
elves' skin-brown shading, `BROWNS`; a half-elf's own figure's hair grown to
its golden pixels, `own_hair`). Dwarves, muls and thri-kreen have none (a
thri-kreen's antennae greyed were tried and left out). Verified in play (no log kept).

### Ages in Wake of the Ravager

In Wake of the Ravager (`RULE_AGING` in `RULES_PORTED`) the Loader's `RavDiceLog._aging_pass` does it
all, four times a second on a steady look (the same party, the clock on by no more than
`NATURAL_JUMP`, or by the caravan's days, `_steady_clock`): `give_ages`, each member's birthdays the clock passes from the last look
(`aging.birthdays`, [Natural aging](#natural-aging)), and Haste's aging for each Hasted effect (42) not there at the last look (`hasted`).
The age is kept alone in the sheet's +41h (`SHEET_AGE` there, `AGE_PLAIN`: no roll and no weapon specs
beside it), a byte no instruction of the sequel's touches; the only other such bytes, +3Dh and +3Fh,
hold CHARTRAN's kit and second sphere. The sequel's flags have no place for SL's count of the years,
so only the birthdays the clock passes while the Loader watches count (as in SL now): one crossed with the
Loader not running, or inside one jump of the clock of more than `NATURAL_JUMP` (49 hours) that isn't the caravan's ten days, is lost.
None is counted twice: the age is saved with the sheet (seen: saved and loaded again, the four ages
came back the same, and the dice log gave none again), and a load's first look only records. Dead is the sequel's status 7 (`RAV_DEAD_STATUS`, bound to `kalzith.DEAD_STATUS`
by `apply_layout`). DSCLOG2's `PROBE_CHAR` writes `AGE: 23` between SP and STR (`AGE_Y` 2Bh, SL's `AGE_INV_Y`: the sequel draws
STR..CHR at SL's rows) from the
sheet and the races' bases (`age_bases`), with RULE_HI_AGING. Restore Youth, the mod's spell in the sequel
(`ravspells.RESTORE_YOUTH`), takes its years back as in SL (the dice log's `aging.restore`;
`tests/test_ravlog.py`). DSCLOG2 keeps no `STATS_AGE`: the Characters tab reads the age, its category and the
next from the sheet (`aging.describe`). The creation screen's age (2026-11-28):
DSCLOG2's sites 235 and 236 (`CR_AGE_NEW`, `CR_AGE_CON`, in place of PROBE_CR_HP's INTs after PSP is drawn, 6D6AEh
and 6B79Ch, which they go on to) draw `AGE: 23` at x 146 on PSP's line, the PSP box (the 8th, `DS:122Ch`) widened to
x 200 (`cr_age_box`). The sheet being made (`DS:1429h`) is the game's 42h bytes with the creature straight after it,
so the age goes in its +41h alone (the byte: the dice's count, their roll less it, and 1) and DONE brings it over
with the sheet; `aging.screen_roll` works the roll out from it when `give_ages` first sees the new member, and
puts it beside the weapon specs as for anyone else. A new roll at the die, a choice and the screen's opening; a
click on CON, a RECALL (`CR_AGE_HOLD`; the byte is one of STORE's fields) and EDIT's member keep the sheet's age.
Seen in the sequel: ages of 19 to 23 for a human, CON and RECALL keeping it, DONE's member with the same byte. A character brought over by CHARTRAN gets a new age (its SL age was
beside the weapon specs, which the transfer leaves behind).

## Two weapons

([In the features page](FEATURES.md#two-weapons).) Always on: `game.RULES_ALWAYS`
puts `RULE_TWO_WEAPONS` in the rules word whatever the settings (its switch is gone); DSCLOG
doesn't test the bit (its two weapons are always AD&D's).

The main hand first: the attack set-up (58019h) asks the weapon picker (5900Ah; the sequel's
5D73Bh) for one weapon a call, the next after the last one taken. The game's picker took the
creature's item list in its order, the order the items were got, so a left hand's weapon got first
swung first (Ar'Anda's Obsidian Dagger before Shadowseeker, her backstab the dagger's: 2026-12-06).
`gamepatch.main_hand_first` writes the picker again in its own bytes (both games, always on, the
party and its foes): the same weapons and count, in two passes, the right hand's (slot 3) first, then
the rest in the list's order. `hitchance.predict` gives the swings in that order. Tests:
`test_main_hand_first` (each game's picker, the game's and the new, in the emulator).

How: the game reads the attacker's DEX adjustment when it works out the
two-weapon adjustment; DSCLOG takes over from there (`INT FEh`) and gives
AD&D's for the hand the attack's weapon is in.

The off hand's one attack: the game gives every weapon the character's rate
(the attack routine's `[BP-8]`, from the sheet's `+2Ah`, worked on by
`PROBE_ATTACKS`), so each hand of a 3/2 fighter attacks 1, then 2. With the
rule, `OFF_HAND_HALVES` makes a melee weapon in the off hand (the item's
`+11h`, slot 10; in the attack routine `[BP+12h]`, the DAM line's DI, View
Character's `[BP-0Ah]`) no more than 2 halves, after every other change to
the rate (specialization, the kits), so the extra attacks stay with the main
hand. `GameData.weapon_hits` gives the party view the same.

Haste and Slow come last, in the game itself: after `[BP-8]` is set (and
`PROBE_ATTACKS` has worked on it), the attack routine (5883Ah) asks a routine
for the attacker's speed, which reads its effects: 4 for Hasted (effect 22)
doubles the halves, 1 for Slowed (47) halves them, rounded down; then the
round's attacks are the halves plus the round's parity, over 2. Checked in
DOSBox by turning a Hasted effect into Bless (the attacks went back) and one
into Slowed. The game's DAM lines never did it: `SPEED_HALVES` (`NS_HAS` on
the two effects) does, last, in `PROBE_DAM_LINE` and `PROBE_MISSILE_LINE`
(`FRAME_SPEED`: the creature from the routine's `[BP-6]`, its record, over
3Ah from the creatures' `[1665h]`) and `PROBE_VIEW_DAM` (the character on
show), whatever the rules; `weapon_hits` does it for the Characters tab. The
inventory's formatter (72AB1h) wrote no count for 2 halves or fewer, so a
slowed character's 1 read as one a round: `dam_half` makes its `jng` a `je`
(72AC3h), and 1 half is `0.5x`. View Character's always has its count.

A weak material's damage: the attack (and the inventory's line, through the
same overlay routine, 508:52h) takes 2 off for wood and 1 for bone, stone and
obsidian, from a weapon with no plus (a power alone doesn't spare it) whose
type isn't marked 80h (the clubs and staves), as Dark Sun's rules have it
(`game.MATERIAL_DAMAGE`, beside `MATERIAL_TO_HIT`); found in DOSBox by giving
Cilla's long sword each type and reading the line. View Character's line
(64E33h) adds only the type's bonus and the plus, so it read one or two more:
`VIEW_MATERIAL` takes it off in `PROBE_VIEW_DAM`, whatever the rules. The dice
log's damage line names it (`-1 bone`) where it said `-1 weapon`.

Rangers and Twin-blades in light armour: the game asks whether the attacker
is a ranger (the sheet's `+12h`, 200h) before it calls for the DEX
adjustment, and gives a ranger none (DSUN.EXE 5961Fh). With the rule that
test is `RG_TWO` (a site of `INT 98h`): a ranger wearing armour that isn't
light (`HEAVY_WORN`: `ARMOUR_WORN` with each piece's material weighed, as
`KIT_ALLOWS` does: leather, or of no material) reads as anyone else, and
`PROBE_TWO` gives AD&D's; a Justifier (`KIT_IS_B` on the sheet) is let
through in any armour. A Twin-blade is passed over in `PROBE_TWO` only in
light armour. `GameData.two_weapons` (`heavy_armour_worn`) says the same in
the log and the party view.

## Half-giants' two-handed weapons

([In the features page](FEATURES.md#half-giants-two-handed-weapons).)

How: the inventory screen checks a weapon type's two-handed bit (+0Fh, 40h)
twice when something goes into a hand: the other hand's ("Two handed weapon in
use") and the one going in ("Need two free hands"). DSCLOG (`INT E3h`)
answers both for the character on show, "not two-handed" for a half-giant.

## Cahulaks

([In the features page](FEATURES.md#cahulaks).)

How: one item, the right hand's, two heads. The game's attack set (58019h) makes
one call of the attack routine (5883Ah) a weapon; that call swings until a hit,
[BP-8] the round's swings, [BP-14h] the swing (the combat record's +181h the
swings made this round), [BP+0Ah] - [BP+0Ch] the d20 needed. With the rule
(`RULE_HI_CAHULAKS`):

- `CAH_MORE`, first in `OFF_HAND_HALVES` (the attack's `PROBE_ATTACKS`, the
  inventory's DAM line, View Character's): 2 more halves for an item of type 21,
  one attack more a round.
- `CAH_TWO` (59627h, the two-weapon adjustment's "cmp word [bp+6],1 / jle"):
  595ECh asks for its adjustment only with two weapons ready (5900Ah's count);
  for the cahulaks it goes on, and `PROBE_TWO` gives AD&D's numbers whatever
  `RULE_TWO_WEAPONS`, with nothing needed in the other hand (`CAH_ADJUST`): the
  main head's (-2, the kits' changes, DEX's adjustment, no better than 0) for
  every swing, and `CAH_EXTRA`, how much worse the off head's is, for that
  attacker (`CAH_WHO`).
- `CAH_SWING` (589B6h, the swing's start, before its d20): the round's last swing
  of two or more, the off head's, adds `CAH_EXTRA` to [BP+0Ah], once. The dice log
  reads the attack's arguments at the d20, so its "needs" counts it, and its
  breakdown names each head (`GameData.two_weapons(..., head)`).
- `CAH_HIT` (58B54h, a weapon's hit that did damage): the target ([494Ah]) not
  felled (the creature's +0 HP), not large by `IS_LARGE` (a half-giant by the sheet's
  race, the size rule's `LARGE_BITS`, or Enlarged: as the size rule has it), not marked in
  `BIG` (the far block, its offset the header's +1840: the Loader's,
  `cahulaks.py`: a bit a combatant whose creature's name is on its list, written
  when it changes), saves against petrification with a d20 (`GAME_DIE`) against
  its sheet's +39h, a 20 always saving; recorded (`KIND_MANUAL`, `MN_TANGLE`). A
  failure marks it as Whirlwind's sweep does (`SWEPT_NOW`: yet to act this round,
  its turn taken at once; else `FAR_SWEPT`, `PROBE_MOVE` takes the next).

## The gythka's piercing attack

([In the features page](FEATURES.md#gythka).)

Where it comes from: *Thri-Kreen of Athas*' gythka, its **Piercing Attack** a called shot at −4 to hit
(and +1 to initiative, left out) whose hit opens a hole in the foe's chitin, its AC 1 worse a hit, to
a base of AC 10 at worst, healing in 1d4 weeks. The user's choices (2026-11-30): the first gythka
swing of every round is that attack, for anyone and against any foe, at −4 to hit, and its wounds last
to the end of the fight. Both helpers have it with the Weapon traits rule (`RULE_HI_CAHULAKS`), on the
cahulaks' sites:

- `PIERCE_SWING`, last in `CAH_SWING` (SL 589B6h; the sequel's 5D052h, its frame two bytes lower:
  [BP-16h] the swing, [BP-0Ch] the call's first), at every swing of every attack: the target's
  (`TARGET`) wounds go into the attack's AC ([BP+0Ch]), which the game sets once a call (a call swings
  until a hit), so `PC_ADDED` keeps what it has put in this call and the AC is the game's plus the
  wounds whichever swing it is; never past AC 10 (`PIERCE_AC_MOST`; the AC the attack's own, spells and
  DEX in it, the book's "base" not being kept apart by either game). At the round's first swing
  ([BP-14h] 0) with an item ([BP+12h]) of the gythka's kind (`KIND_OF_TYPE`'s 11, any material) in melee
  ([BP+16h] 1 or less), 4 is added to [BP+0Ah] (the d20 needed is [BP+0Ah] − [BP+0Ch]), `PC_PEN` set; the
  call's next swing takes it off. A second foe's swing (`SF_TARGET` set, its AC fresh from `SF_SWING`)
  counts that foe's wounds alone.
- `PIERCE_HIT`, from `CAH_HIT` (a melee hit that did damage) after the piercing swing (`PC_PEN` 1): a
  target still standing gets a wound (`PC_WHO`, `PC_WOUNDS`: 16 targets a fight, 20 wounds each at
  most), recorded (`MN_PIERCE`, 18: the target, the attacker, its wounds, the AC it now has). The table
  is emptied at a fight's first round (SL: `ACID_ROUND`'s first-round block; the sequel's `TANGLE_CLEAR`).
- In SL `PIERCE_SWING` and the table search (`PIERCE_FIND`) are in the tail (`TAIL_GO`); the variables
  and `PIERCE_HIT` in the segment (SL's far block has no room for a byte a combatant).

The dice log's breakdown names the piercing swing's −4 (`Piercing Strike`, `dicelog.PIERCE_TO_HIT`) when the
THAC0 is 4 over the set-up's. Tests: `test_piercing_attack` (`test_cahulaks`, `test_ravtraits`),
`test_no_piercing`, `test_piercing_line`.

## Lotulis, double spear and trikal

([In the features page](FEATURES.md#lotulis-and-double-spear).)

Where the traits come from: [the Dark Sun weapons guide](https://www.geocities.ws/danach.geo/guide_1.html)'s
entries for Wake of the Ravager's weapons, for a specialist (`SPEC_OF` at `SPEC_SPECIAL` or above:
its weapon spec chosen, specialized or a master). The types (148-153, in `npcitems.TYPES`, in the Loader's copy of GPLDATA, `game.RAVAGER_TYPES`) and their kinds (16-21, `KIND_OF_TYPE`) are the Loader's; the sequel's
net isn't brought over (it does no damage, so it is no weapon spec in either game: the user's call, 2026-11-23). Both traits ride the cahulaks' sites, with the same rule:

- **The trikal** (type 151): `CAH_HIT` takes it as the cahulaks, a man-sized or smaller target not
  felled and not in `BIG`, with `TG_HOW` its save (the sheet's +37h, paralysis: `TRIP_SAVE`) and
  its record (`MN_TRIP`) in place of the tangle's (+39h, `MN_TANGLE`).
- **The lotulis and double spear** (149, 150): `SF_SWING`, from `CAH_SWING`, at the round's last
  swing of two or more ([BP-14h] = [BP-8] - 1) looks for a second foe: the first combatant in the
  things' order on the first target's side (the creature's +1Dh, low 3 bits), standing and Okay
  (+1Ch 1), at distance 1 from the attacker (the game's distance routine, 1A0A:2BA5h). It keeps
  `TARGET` (494Ah) and the AC ([BP+0Ch]) in `SF_TARGET` and `SF_AC`, makes them the foe's (its AC
  `THORNS_AC`'s: the sheet and the armour worn, not spells'), and records `MN_SECOND`. `SF_BACK`,
  first at `AMMO_TURN`'s site (58C38h, which every swing that ends the round passes), puts them
  back. `SF_LESS`, first at `STAB_ROLL`, takes 1 off the double spear's damage ([BP-4], at least 1)
  while `SF_TARGET` is set.

The window that picks a weapon spec has 22 slots in four rows (`PICK_FIRST` 8C0h on, past the kit
pages' rows at 870h); the game's title lines are left empty (its `push` of the title's line is a
signed byte, and row four's is at 146) and `PK_HOVER` draws the title under the rows. The
weapon specs are stored as v3 ([weapon specialization](DEVELOPMENT-CHARACTERS.md#weapon-specialization)). Tests: `test_trip`,
`test_second_foe` (`test_cahulaks`), `test_specslots`, `test_ravager_weapon_lines`. Verified in
play, with a control run:
[2026-11-23](../playtest/logs/2026-11-23-ravager-weapons.md).

## Creature size

([In the features page](FEATURES.md#creature-size).)

Where the dice come from: AD&D 2nd Edition's *Player's Handbook* weapons table, each weapon by the
entry whose small and man-sized dice are the game's; the pick the footman's pick and the axe the
battle axe of *Player's Option: Skills & Powers* (1d6+1/2d4 and 1d8/1d10: the game's pick was the
horseman's, 1d4+1/1d4, and its 1d6+1 is the mod's, with no switch); the great axe the *Complete
Book of Dwarves*' two-handed battle axe (1d10/2d8); the chatkcha, the gythka and the cahulaks from
[a Dark Sun weapons guide](https://www.geocities.ws/danach.geo/guide_1.html), which also gives a
thri-kreen's chatkcha its 2/1.

How: the game keeps no size. The Loader's `sizes.py` gives each creature one
(people by the sheet's race, the rest by name: `CREATURES.md`), and `sizes.Large`
writes `LARGE_BITS`, a bit a combatant large or bigger, into DSCLOG's tail (its
offset the header's +1842), when it changes. With the rule (`RULE_HI_SIZE`, the
Loader's `RULE_SIZE`), `IS_LARGE` counts a combatant large when it is Enlarged
(effect 16, `NS_HAS`), marked in `LARGE_BITS`, or a half-giant (the sheet's race 5):

- `SIZE_DICE`, from `CAH_SWING` (589B6h): at the attack routine's (5883Ah) first
  swing of a call ([BP-14h] = [BP-0Ah]) with an item ([BP+12h] not negative),
  the dice it rolls at its hits ([BP-0Eh] count, [BP-10h] sides, [BP-12h] bonus)
  become AD&D's against a large target ([494Ah]): `LARGE_DICE` by the type's weapon
  kind (`KIND_OF_TYPE`; count, sides and a change to the bonus; zeros where the
  large dice are the small), the Spiritual Hammer (type 30) 1 off its bonus;
  against a smaller one, Shillelagh (type 28) 1d6+1 for its 2d4. The dice log
  reads the dice from its roll and notes the change (`sizes.dice_change`).
- `SPELL_BLADES`, from `CAH_SWING` too, at the same first swing, in both helpers: the *Player's Handbook*'s
  spells' weapons. The Flame Blade (type 29, the sequel's 47) does 2 more to an undead target. The
  Spiritual Hammer (30, the sequel's 95), +1 in the game, is 1 better to hit and damage from its wielder's
  7th level and 2 from 13th. The level is the best class's, a human's its class now. `sizes.blade_bonus`
  is the Loader's twin, for the dice log, the chance to hit and the THAC0 shown.
- `SIZE_SPARED`, from `SAVE_SUM` (79B97h, the save routine 79A71h: [BP+6] the
  target, [BP+0Ah] the spell): Charm Person (2), Hold Person (30, 86) and Charm
  Person or Mammal (82, only on a person: race 1-8) on a large target give the sum
  `SAVE_MOST` (110), a save made whatever the roll; the dice log says "too big for"
  the spell (`sizes.spared`).
- `SIZE_PRE` (72A8Ah, the "push word [bp+12h]" in 7286Fh, the routine writing a
  weapon's lines for the item box, the inventory and the Look box, its damage line
  made at SS:[BP-2Eh] and about to be drawn; the push made in the handler, the
  interrupt's frame moved down a word) makes Shillelagh's line, the game's 2D4, 1D6+1,
  everywhere; and for the item box ([BP-6], its creature, 0) adds the large dice,
  worked out from the line as `SIZE_DICE` does (`SL_CHANGE`): `1D8-1/1D12-1` (the
  box's spare row is the "Hit -1" or charges one). `BOX_FIT` then makes it fit before
  the box's INFO button: the box's text starts at 28 (or under a picture taller than
  16 at its height + 12), a row 7 down, and the fourth row (y 46 on) shares its row
  with the button (x 73: ten characters of 6 from the text's 13), so a line too long
  there is cut to the game's own line, its first dice (`2D4+1`: a shorter form of both,
  `2D4/1D10+1`, would misstate the small dice) (a Bone +1 Gythka's ran into INFO in the sequel). The line is made before the
  game's draw so that it can be shortened (`SIZE_LINE`'s old site, 72AA7h, keeps its number free). The inventory and View
  Character keep the game's lines: their rows are full, and a click to switch them
  (tried 2026-11-10) found no way to have the game redraw the panel cleanly
  (playtest/logs/2026-11-10-creature-size.md).

### Wake of the Ravager's weapons

The sequel's helper, DSCLOG2, uses the same `LARGE_DICE` by weapon kind (`KIND_OF_TYPE`, the sequel's
item types from OBJEX.GFF's names). Twelve of the sequel's weapons don't fit that, either because SL
has no such weapon or because the game gives them other small dice than SL's weapon of the kind. They
are in DSCLOG2's `RAV_LARGE` instead (checked first). Each is the AD&D 2nd Edition *Player's Handbook*
weapon whose small and man-sized dice are the game's (the dice below are the game's, read from its
item types in play, 2026-11-21):

| Weapon (type) | The game's dice | Against a large target | Why |
|---|---|---|---|
| Twohand Sword (101) | 1d10, two-handed | 3d6 | The two-handed sword's 1d10/3d6 |
| Crystal sword (35) | 1d10, two-handed | 3d6 | Two-handed with the two-handed sword's small die, not a long sword's |
| Trikal (100) | 1d10 | 2d6 | A bladed polearm. The halberd is the PHB weapon with a 1d10 small die (1d10/2d6) |
| Promere hammer (81) | 1d10, two-handed | 2d6 | A heavy two-handed weapon with a 1d10 small die: the halberd's large die too |
| Lotulis (61) | 2d4, two-handed | 2d6 | The bardiche's 2d4/2d6. Dark Sun's own lotulis also does more to the large than to the small |
| Double Spear (39) | 1d6, two-handed | 1d8 | The spear's 1d6/1d8 |
| Toothed Club (89) | 1d8+2 | 1d6+3 | A spiked club: the morning star's large 1d6+1, the game's +2 kept. SL's club kind would have made it 1d3+2 |
| Axe (48) | 1d6 | 1d4 | The hand axe's 1d6/1d4. The other Axe (8) is 1d8, the battle axe, and keeps the axe kind's 1d10 |
| Pick (79) | 1d4+1, two-handed | 1d4 | The horseman's pick's 1d4+1/1d4. SL's pick kind assumes the mod's 1d6+1 footman's pick |
| Darts (43) | 1d4 | 1d3 | One die down, as the dart's 1d3/1d2. The 1d2 Darts (38) keep 1d2 |
| Javelin (59) | 1d4 | the same | The javelin's dice are the same on any size (1d6/1d6) |
| Flameblade (47) | 1d4+4 | the same | Flame Blade's damage is the spell's, 1d4+4, whatever the size |

The Net (71) has no damage. In play (logs/2026-11-21-ravager-size.md): Terrannus's Twohand Sword hit a
large Draxan for "3d6 = [2 + 6 + 1] +1 weapon (3d6 for 1d10: a large target)", and Gerakis's Polearm
for "2d6 ... (2d6 for 1d10: a large target)".

The sequel's item box shows both dice as Shattered Lands' does (`SIZE_PRE`, [above](#creature-size)):
DSCLOG2's `SIZE_PRE` (site 250 at 7B1B2h, the "push word [bp+14h]" in the line routine 7AF9Eh; `ravager`
"size_pre") makes Shillelagh's line 1D6+1 everywhere and adds an item box's dice against a large target
(`SZ_CHANGE`: `RAV_LARGE` first, then `LARGE_DICE` by kind), and the same `BOX_FIT`
(`dos/shared_routines.inc`; the sequel's helper runs it from its tail) cuts a line that would reach the
box's INFO button to its first dice. Tests:
`tests/test_ravsizeline.py` (emulated); played with the box's pictures
([log](../playtest/logs/2026-11-29-item-box-dice.md)).

## Held targets

([In the features page](FEATURES.md#held-targets).)

The game's way: the weapon attack routine (5883Ah) rolls the d20 on every swing (589B6h on), hits
on a 20 (589E9h, "cmp word [bp-6],14h / je 58A00h"), misses on a 1, else compares THAC0 less AC with
the roll. On a hit it hands the damage call (5B8:20h, 78BA8h) the damage and, at 58B0Dh ("mov
ax,[bp-4] / shl ax,1 / push ax"), twice the damage: what a helpless target takes. The damage routine
(79BF9h) takes that second number when the target's effects' bitset (598:25h = 76944h, a bit an
effect) has bit 34, Paralyzed, at its +4's bit 2, or its creature's +1Ch is 3, Out Cold; the save
routine (79A71h) fails such a target before rolling (79B0Ch, the same test).

The mod's rule (`RULE_HELD`, DSCLOG's `RULE_HI_HELD` 8000h, always on), two sites (`gamepatch`
"held_hit" and "held_damage"):
- `HELD_HIT` (589E9h; 4 bytes): the game's compare made in the handler and its ZF put in the INT's
  frame for the JE after it, set too when `HELD_NOW` finds the attack's target (DS:494Ah) Paralyzed
  (`NS_HAS`, effect 34) or Out Cold (its creature's +1Ch): the hit, whatever the d20.
- `HELD_DAMAGE` (58B0Dh; 5 bytes): AX the damage, not doubled (the game's doubles it).

`HELD_NOW` and the dice log share one test (`HELPLESS_OF`): each ring entry keeps the attack's
target's state at the roll at +188 (8000h, plus 1 Paralyzed or 2 Out Cold), read by
`Entry.helpless` through `DiceLog._helpless`, so a blow that kills or a Hold that ends before the
line is written still reads right (an older DSCLOG's entries fall back to `GameData.helpless`).
The attack's line says HIT, with `Paralyzed: hit
automatically, for normal damage (AD&D's held target)` under it, and the damage line has no x2.

## Bleeding and Raise Dead

`deathrules.py`, the switch `death_rules`, both games, party members only. All of it is the Loader's: with no Loader attached
the games' own rules hold. From the Dungeon Master's Guide's "Hovering on Death's Door" (pp. 74-75) and the Player's
Handbook's Raise Dead (p. 224) and table 3 (p. 15).

**Bleeding.** Both games set a fallen creature's hit points to 0 (SL 5859Ah, Wake 5CBE4h), so how far below 0 a member is
lives in the Loader (`Bleeding.below`), and only while the fight lasts. The helpers' `OVER_COUNT` adds what each blow took past the last hit point
to a word for each party member (`OVER`, header +1914 in DSCLOG, +2166 in DSCLOG2), and the Loader reads what it has grown by, so a 6 on
somebody with 2 left starts them at -4. `Bleeding.tick`, on every pass in a fight, sees who is
newly Out Cold; `Bleeding.round`, called with the round's initiative lines, takes a point from each, or binds the wounds when a
companion had a turn beside them since the last round and neither attacked nor cast (`acted`). At -10 the status becomes the
game's own Dead, so the raising, the defeat and the sharing of XP are the games' own. A cure or the fight's end wakes the
fallen as ever, and `tick` forgets them. A game loaded with somebody Out Cold in a fight starts them from 0. Hit points that
Psionic Blast took are imagined: a member it alone put down doesn't bleed.

**Raise Dead.** A raising is known by its signs: a member Dead at the last pass, now able to act, with a point of CON less, the
same name and the same race (Reincarnation changes the race). So the scripts' raisings are covered as well. In Shattered Lands
the d100 is the Loader's; Wake rolls its own at 667C1h, whose chance, (CON - 9) x 5 + 70, is higher than the book's from CON 14
to 17, so a roll the book fails is made a failure here. The d100 and the raising can come through a few passes apart, and wait
for each other (`ROLL_PASSES`). A failure is status 8, Gone, in both games. The lost CON's hit points come off the sheet's most
at once (`_lose_hp`); the games' next level works the total out from CON again. Shattered Lands' raised one gets
four effects of its own (`WEAK`: No Attack, No spell use, Stuck, Mind Bar) with no timer, for Wake's 41h to 44h; a rest or
Free Action takes them off. They are the game's records, so a save keeps them.

The games' code at a fight's end takes effects off everybody: 41h to 44h in Wake (85DE0h), Stuck in Shattered Lands (789D4h). `Weakness`
notes the raised members' records on each pass of a fight and writes back those that are gone after it. A record gone for 2 seconds while the
fight still goes on was cured, and so was one gone after the member was the target of Heal or Free Action: it stays off, and the log says
that the member can act again.

Verified in play in both games, 2026-12-27 ([log](../playtest/logs/2026-12-27-death-rules.md)).

**The dead out of sight** (with the switch off too). After a fight the games mark each dead member's entry in the draw list as not
drawn (+5, bit 10h: SL 59DF4h, Wake 5E6CDh), and Raise Dead takes the mark off (797E5h; 66876h, 66969h). Two places forgot it:
- The search for the thing under the pointer (25B52h; 29DBDh) didn't ask, so the unseen dead took clicks. The patch `fallen_no_click`
  passes them by, but not under the spell pointer (3), which finds them as before.
- A change of area makes the party's entries anew without the mark (698D6h; 713A2h). `Unseen.tick`, every pass out of a fight, puts it back,
  and takes it off again if a script raised somebody it had marked.

Verified in play in both games, 2026-12-29 ([log](../playtest/logs/2026-12-29-dead-companion-out-of-sight.md)).

## The Cloak of Displacement

([Among the items](ITEMS.md#the-mods-new-items).) The *Dungeon Master's Guide*'s cloak: the first attack
on its wearer in a fight misses, then AC 2 better, and +2 on saves. The AC is the game's own effect of
Displacement (58, the sequel's 29), which the cloak puts on as the Serpent Boots do; those get the AC alone.
Both helpers do the rest, always on:
- `CLOAK_DISPLACES`: a creature wears it when its cloak slot's item has the power (153 at the item's +2,
  the sequel's 250 at +10h) and the effect is on.
- `HELD_HIT` first asks `DISPLACED_FIRST` (`shared_routines.inc`). For the first attack of the fight on the
  wearer it sets the wearer's bit in `displaced_used` and makes the d20 a 1, so the game's own compare misses,
  a natural 20 too. A fight's first round clears the bits, except after an attack made before the fight (the
  blow that opens it): that one clears them itself and sets `displaced_open`, so the first round keeps them once.
- The ring entry keeps state 3 at +188 for that attack (8003h in the sequel), read by `Entry.displaced`,
  and the log writes "Cloak of Displacement: the first attack on its wearer in a fight misses".
- `CLOAK_SAVE` adds 2 to a saving throw's modifiers.

Tests: `tests/test_displacement.py`. Verified: [log](../playtest/logs/2026-12-22-cloak-of-displacement.md),
[the opening blow](../playtest/logs/2026-12-24-cloak-opening-blow.md).

## The Cloak of Arachnida

Spider silk, for the Cloak Seller of Draj: worn, the game's own Free Action (power 118, the sequel's 176), and 4
better on the first kind of save alone, Paralyzation, Poison or Death Magic (Daaki, 2026-12-22). The effect is
the game's; the save is both helpers': `cloak_save` in DSCLOG, `p_spider` in DSCLOG2's `PROT_SAVE`, and in the
sequel's race and poison save too (`RACE_POISON`). `GameData.arachnida` gives the log and the sheets the same 4.

A Grey Isles item's power is a spell on its wearer, and on a weapon a spell on whoever it hits: `wornpower.worn`
leaves a weapon's out, or a shopkeeper with a Smoking Mirror in stock stands Afraid of it.

Tests: `tests/test_vendor_magic.py`. Verified: [log](../playtest/logs/2026-12-22-vendor-magic.md).

## Attacks of opportunity

([In the features page](FEATURES.md#attacks-of-opportunity).) Player's Option: Combat & Tactics' threatened
squares (approved by Daaki 2026-11-29: no switch; a character's blow one swing, a monster's its set; shots and
unarmed attacks provoke, casting not; rangers as warriors; reach one square). Both helpers' code is under their
`ATTACKS OF OPPORTUNITY` comment, which gives every site's address and bytes.

The game's way: the walk routine (SL 1ABAFh, the sequel 1E5C3h) has a free attack for each slot whose may-react
byte (SL `(load + 3931h) * 16 + 231h + creature`, the sequel 3E71h:0B1Ah) is set, when the walker **arrives**
beside it. The byte is set by a turn ended on **Guard** (SL 591FEh in a routine taking the creature and 1 Guard
or 2 Wait: the END MOVE menu's GUARD, 1DC15h, and the computer's turn end with its attack kept, 57F28h; the
sequel 5D933h), cleared as the creature's turn starts and after the blow: the game's Guard, one strike with the
striker's whole set.

The mod's rule:
- **The byte** is filled as each creature's turn starts (`AOO_ROUND`): `AOO_ALLOW`'s blows until its next turn
  (3 for a warrior or a creature with no class, else 1, + 1 per 5 levels or hit dice, the best class), and the
  pairs it struck (`AOO_PAIRS`: striker's creature, mover's) forgotten.
- **A step** (`AOO_TEST`, at the free attack's distance test): the blow when the mover's last square (its
  square less the step just made, the walk's +11h) was beside the slot and its square now isn't, and the slot
  may strike (`AOO_MAY`: a blow left, other sides, not helpless, Afraid or, in the sequel, Petrified (`AOO_BARRED`), the pair not struck yet; with all 16 of `AOO_PAIRS`' places taken the blow is still struck, the pair not kept). The
  striker's turn flags, attacks made and used and facing are kept (`AOO_KEEP`) and put back after
  (`AOO_POST`), so the blow is free; `AOO_ONE` makes a character's blow one swing (SL `AOO_SWING` at the swing
  loop's test, the sequel the loop's `SF_SITE`).
- **A shot or an unarmed attack** (`AOO_SHOT`, the attack routine's last test before the attack: SL 18C3Ah,
  the sequel 1BD3Eh): for a distance above 1, each enemy beside the attacker but its target strikes first
  (`AOO_NEAR`, through the game's own free attack's calls), except one beside it when the round began
  (`AOO_MARK` keeps each creature's square at each round's start in `AOO_START`, from `ACID_ROUND`; all -1 in
  a fight's first round; `AOO_OLD` tests the pair). For a blow beside the target, `AOO_UNARMED`: the attacker
  a character (a class), not a thri-kreen, with no melee weapon (type class 1) in either hand (`AOO_BARE`),
  and the target not the same: each enemy beside it strikes. Never for a blow of opportunity itself
  (`AOO_ONE`). The attacker felled, its attack is lost (ZF for the game's JNZ).
- **The threatened squares** (`aoo.py`): the Loader works out the same rule for each square in reach (the
  game's route, diagonal steps first) and writes `SQ_AOO`, a bit a square in `SQ_MAP`'s layout, which the
  squares' drawing (SL `TINT_FAR`, the sequel `SQUARES_T`) marks red; `aoo.Count` puts the count over the
  member in the hover label's slot, reading the threats again for each new mover. The dice log's line is `MN_AOO` (+0Ch: 0 a walk, 1 a shot, 2 bare hands, 3 a Guard).
- **Guard** (Daaki's report 2026-12-09: the rule had taken the byte, so GUARD did nothing): the turn's end on
  Guard sets the byte's top bit (`AOO_GUARD`, the patches `aoo_guard_mark`; the blows are its low bits,
  `AOO_BLOWS`), and `AOO_TEST` strikes for it when the mover's square after a step is beside the slot (arriving,
  or still beside): `AOO_MAY` with CX 3 (a blow spent, the pair kept), the bit cleared, `AOO_ONE` 0 so a
  character swings its whole set as in the game. The dice log's line: `MN_AOO` +0Ch 3. A mover that begins
  its move beside the slot is struck before its first step: the Guard path leaves out the walk's "no step
  yet" check in both helpers, which is the original game's "beside" rule, and it stays so (the owner's word,
  2026-12-13); the dice log's line reads "as it steps into reach" for it too.
- **The computer's creatures** were measured, not taught (Daaki's choice): in two fights none walked out of a
  party member's reach; the game's own targeting already goes for a foe in reach when its target is out of it.

## Staff sling stinkpots

([In the features page](FEATURES.md#staff-sling-stinkpots).)

The rule is **Weapon traits**, the cahulaks' switch (`RULE_CAHULAKS`, `RULE_HI_CAHULAKS`, the Loader's
`cahulaks`; `game.RULE_STINKPOTS` names it too); DSCLOG's `STINKPOTS`; no new patch in the game:

- **The dice.** The staff sling is item type 0 (IT1R's first record, `020008001400fa00...`: missile
  only, crushing, 1d4 at +0Ch/+0Dh). `STINK_SIDES` writes its sides, 3 (the game's 4), in
  the table the game read (`TYPES_FILL`, which notes it in `types_ptr`) and again at each pass of the
  main loop (`PROBE_SCROLL`), so a switch takes at once; only over a 3 or a 4, only while DS:1669h
  still points there. The game's attack, the item box, the inventory and View Character all read that
  record, and grand mastery's `NEXT_DIE` steps the 3 to a 4.
- **The hit.** `CAH_HIT` (58B54h, the cahulaks' site: a weapon hit that did damage, `[BP+14h]` the
  type, `[BP+18h]` the thrower, DS:494Ah the target) goes on to `STINK_HIT` for type 0. A target
  still standing (its creature's HP above 0) is spared if undead (5B8:A2h, 7BE20h, the game's own
  test) or if it takes none of the poison damage kind (5B8:66h, 7B492h: the share of damage kind 1 by
  its kind's resistance rules; its effects' bits, which only fire, cold and electricity read, given
  as zeros, `stink_none`). Otherwise the game's saving throw (5B8:2Fh, 79A71h: target, thrower,
  power 176, level 0) as against a monster's poisoned hit: record 176's +1Fh is 21h,
  paralysis/poison/death, and its damage kinds (100h) don't double the d20; every modifier the game
  gives that save counts, and a held or Out Cold target fails before rolling. A failure adds
  Nauseated (75) through 598:3Eh (76442h: target, thrower, spell 22, effect 75, (1d3 + 1) x 60
  seconds, 0). The spell is Stinking Cloud's: an effect filed under a spell of 8Ah or more with a
  party member as its caster clears a bit in the psionic powers' table as it ends (76883h), and no
  compare of an effect's spell with 22 turns up in the game's code. The calls are made in a frame the overlay
  manager can fix up (`OVR_BACK`), as `SHADOW_DRAIN`'s.
- **Nauseated (75).** The effects' bits (598:25h, 76944h) are 10 bytes, effects 0-79. `NS_HIT`
  (7C430h) takes 2 off a nauseated attacker's to-hit sum whatever the rules (only the rule puts the
  effect on). The game's table of effects' names and icons (selector 3E0h, 1BCh bytes) ends at 74,
  so `NS_ENTRY` gives 75 an entry of its own, `STINK_ENTRY`, after Reflected Image's past the spell
  rows (segment 4010h at 1FEh, zeros in the game): NAUSEATED and Stinking Cloud's icon (21022). Those
  five sites are the game's only readers of the table.
- **The dice log.** `KIND_MANUAL` entries: `MN_STINK` (11) before the save (target, thrower; 0 a save
  follows, 1 undead, 2 immune), `MN_NAUSEA` (12) after it (target, thrower, the d3 and the rounds; 0 and
  0 saved). Between them the game's save line is named for the stinkpot (`DiceLog._stink_save`, and no
  spell's damage window opened), `-> failed: nauseated`. The to-hit breakdown names `Nauseated -2`
  (`game.HIT_EFFECTS`).

Nauseated is fumes, not magic: Dispel Magic doesn't end it, as the game's Dispel Magic weighs only
effects 0 to 73.

Tests: tests/test_stinkpots.py (`StinkHitTests` runs the site in Unicorn with the game's routines
stubbed, `StinkSidesTests`, `StinkEffectTests`, the dice log's lines).

## Polearm reach

([In the features page](FEATURES.md#polearm-reach).)

The rule is **Weapon traits** again (`RULE_CAHULAKS`, `RULE_HI_CAHULAKS`, the Loader's `cahulaks`);
DSCLOG's `REACH`, one site (`gamepatch` "polearm_reach").

The game's way: every melee decision asks the combatant distance routine (1A0A:2BA5h, 22045h:
`[BP+6]` the attacker, `[BP+8]` the target, both combatants) for the least distance between the two
footprints, in squares by 898:000Ch (0DD8Ch: the smallest s with s x s + s at least dx x dx + dy x dy:
one square across or diagonally 1, two across 2, two across and one down 2, two across and two down
3), and compares it with 1. The item type's range byte (+0Ah) is 1 for every melee weapon and plays no
part in it (playtest/logs/2026-11-10-polearm-reach.md: a polearm whose type's +0Ah was 2 still
couldn't strike two squares away). It can't be made 2 either: the weapon picker (5900Ah) and the
attack routines (58019h, 5883Ah) take a weapon of range above 1 for a missile weapon (ammunition,
the projectile, the missile flag), and so do DSCLOG and the dice log.

`REACH_SITE` (2211Fh, the routine's end, "mov ax,[bp-16h]"; 3 bytes: the INT and the site's number)
does the MOV, then, with the rule, makes a result of 2 a 1 when all three hold:

- **The caller is a melee test**, told by the way back (`REACH_CALLER`): resident ones by segment
  (the CS less the game's DS, so wherever the game is loaded) and IP, `reach_rets`: the pointer's
  shape (1587:2B7Ah, after 1D7E5h: the sword at 1 or less, else the missile test); the attack
  pointer's click (1587:0AC5h, after 1B730h: the distance into DS:496Ch, then 1DFF2h with it); the
  walk arrow's click on a foe (1587:04B8h, after 1B123h: 1 or less attacks at once, else a path and
  action 13h); the walk to attack arriving (1587:1C36h, after 1C8A1h, and 1A0A:3071h, after 2250Eh);
  the step switch's case 19 (1A0A:14A2h, after 2093Eh). The computer's attack choice is in overlay
  612Eh (56CC0h on, its CS wherever the overlay manager loads it): its target's distance against its
  weapon's range (0DA7h, after 57A62h; at 57C54h a range at least the distance attacks, through
  58019h with that distance) and the target 57F44h found in range (1229h, after 57EE4h). Those two are
  told by the IP and the code around it, read through the way back: `9A A5 2B` (a far call to 2BA5h)
  before and `83 C4 04 89 46 F6` ("add sp,4 / mov [bp-0Ah],ax") after. The other callers keep 2:
  2013Ch (an ambush), 20924h, 209AFh, 209C5h, 209E3h in the step switch, 56E1Fh and 59FBEh in the
  overlay, 7AEC6h (a spell).
- **The attacker's hands hold a polearm and no other weapon** (`REACH_HANDS`): its creature
  (`COMBATANT_CREATURE`), its three item lists (+08h, +0Ah, +0Ch), each item's slot (+11h): in the
  right hand (3) or the left (10), a type `kind_of_type` makes a polearm (10, the kind + 1: the
  game's 19 and 111 and the Loader's metal polearm, `game.METAL_POLEARM_TYPE`) or a trikal (`TRIKAL_KIND`,
  20: `game.TRIKAL_TYPE`, Wake of the Ravager's, a polearm with three blades) counts one, any other
  type with a weapon flag (its +00h's 1 melee or 2 missile, `restrict.is_weapon`) one other weapon.
  Reach is one polearm and no other: a shield (flag 4) or nothing beside it. The missile slot (2) and
  the backpack aren't hands.
- **No wall is on the line between them** (`REACH_LINE`): the game's own line test (898:00A4h,
  0DE24h; the two things' squares, from DS:669Dh and 669Fh + 20h a thing in sixteenths, a height of
  0 each; -1 when a cell on the line has its bit 80h), which the attack pointer's click (1B700h) and
  the computer's attack (57C99h) make before the distance; the walk arrow's click and the walk to
  attack make none, as an adjacent foe needs none, so `REACH_LINE` asks it for every caller.

The game then takes the target as adjacent: the pointer's sword, the click's attack (the attack
routine is given the 1, so the polearm swings as a melee weapon; with a bow in the missile slot the
click at two squares swings rather than shoots), the walk arrow's attack from where the wielder
stands, and the computer's attack on a foe two squares away.

Limits, kept: two across and two down count 3 (no reach); a creature between doesn't stop the reach;
the computer's approach still walks to an adjacent square (its path finder, 1A0A:2E99h, isn't
asked), so a computer-controlled polearm uses the reach only on a foe already two away.

Tests: tests/test_reach.py (the site in Unicorn: a polearm alone or with a shield, a bow in the missile
slot; another weapon, a second polearm, a non-melee caller, an overlay IP without the AI's code, a
wall on the line (the line test stubbed), the rule off, distances 1 and 3; and, with DSUN.EXE beside GPLDATA.GFF, every call of the routine in the
game: the melee callers' code and the ones left alone).

## Rings and cloaks of protection

([In the features page](FEATURES.md#rings-and-cloaks-of-protection).)

How: the game's AC routine counts a worn item's plus only if its type's +0Fh
has bit 80h, which the Ring type lacks; DSCLOG (`INT F8h`, at 58EBDh)
sets it for rings, and the saving throw routine's sum of modifiers starts at
the worn rings' plus (`INT F9h`, its `xor si,si` at 79D47h) rather than 0.
With the rule, both look first at what the creature wears (`PROT_SCAN`: a
worn armour piece with a plus, one of metal, a shield in a hand, and each
hand's ring): the AC routine drops a ring with magical armour and the worse
of two rings, and both drop the cloak with any of the three. The Loader's
saves and AC rows weigh it the same way (`GameData.protection`).

## Helms give AC 1

([In the features page](FEATURES.md#helms-give-ac-1).)

How: DSCLOG sets the helm types' AC as the game's AC routine reads it
(`INT F8h`, the Ring +1's place), and as the item box reads it for its "AC
BONUS:" (`INT 88h`, at 8C15Ah), so a helm not worn yet shows its 1 too. (An
earlier rule gave boots a move in a fight; it is gone, and the boots' names it
changed go back to the game's.)

In Wake of the Ravager DSCLOG2's `helm_named` gives the 1 to every item of the leather helm's type (55)
but a hat, which shares it (`HAT_NAME`), and to the mod's Bone Helm (`BONE_HELM_TYPE`, 104).

## Items saving against acid

([In the features page](FEATURES.md#items-saving-against-acid).)

The game's own check for armour reads the byte that holds the item's power, not its plus: a piece
with a power rolls a d20 against 10 less the power's number (which for every such armour in the
game means it always comes through), and any other is destroyed without a roll, Tanelyv's Armor +2
as surely as plain leather. A weapon is destroyed on a d20 under 8 less its plus.

How: where the game works out the number a weapon's d20 must reach
(`INT D6h`), where it skips the roll for armour with no magical power
(`INT D5h`) and where it works out armour's number (`INT D4h`), DSCLOG
gives the easier of the two and records the check for the dice log.

In Wake of the Ravager the same two checks are the same code (its 7CEC0h and 7D02Ah), an item's
power a word at +10h and its plus at +16h. Its power handler sends three powers there: Crystal
Brittle (103, the weapon, then the armour if the weapon came through), and monster powers 275 and
283 (the armour) and 284 (the weapon). DSCLOG2's ITEM_WEAPON, ITEM_SKIP and ITEM_ARMOUR (sites 22, 23
and 24 at 7CF22h, 7D0AAh and 7D0BEh) do what DSCLOG's do. So Crystal Brittle, which the sequel runs
through the acid check, now gives each item the acid save for its material too.

## Rangers' casting level

([In the features page](FEATURES.md#rangers-casting-level).)

The game works out a caster's level in two places, both with the combatant
and the spell as arguments. The caster level routine (81B16h) takes the best
level of the caster's classes that cast the spell, a ranger's 7 less (its
"sub dx,7" at 81B6Ah); it sets the spell levels a caster may cast (half it
rounded up, 81664h) and weighs a spell against Dispel Magic. The level a
spell's duration and damage take is another routine's (5E25Ch), the same best
of the classes but a ranger's whole; the cast passes it down to the duration
(76CB3h) and the damage dice (76DA2h).

How: `PROBE_RANGER_LEVEL` (`INT A6h`, in place of `mov al,es:[bx+24h]`,
5E3B8h, where 5E25Ch takes a class's level, ES:BX the sheet plus the class's
place) counts a ranger's (classes 13 to 16) 7 less with the rule
(`RULE_HI_RANGER`, the second rules word's 2: `game.RULE_RANGER_CAST`), before
the best is chosen, so a cleric/ranger's cleric level can still win. A
Seeker's 5 and a Justifier's 9 come off there whatever the rule
(`kits.spell_class_level`).

Verified in play (no log kept).

In Wake of the Ravager the two routines are the same: the caster level routine counts a ranger 7 less
("sub dx,7" at 97E00h), the duration and damage level routine (628AFh) takes it whole. DSCLOG2's
`RANGER_LEVEL` (`INT EAh` in place of "mov al,es:[bx+1Eh] / mov ah,0", 629F0h: the sheet's class at
+1Bh, its level at +1Eh) takes the 7 off with `RULE_HI_RANGER` (`ravager.RULES_PORTED` has
`RULE_RANGER_CAST`). With the kits (`RULE_HI_KITS`) a Seeker's 5 and a Justifier's 9 come off in place of
the 7 (`RANGER_DROP`). From 16th, which only the sequel's levels reach, the level is no more than AD&D's 9
(a Seeker's 11, a Justifier's 7: `RANGER_MOST`, `kits.ranger_cast_most`). A Shinobi's thief class gets its
casting level at the same site (`SH_PLACE_LEVEL`). Played:
[the test log](../playtest/logs/2026-11-21-ravager-ranger.md).

## Preservers' INT

([In the features page](FEATURES.md#preservers-int).)

When a scroll's icon is clicked in its box, the game's routine (DSUN.EXE
8B690h) asks whether the character on show may learn the scroll's spell
(500:39h: only whether it already knows it; then 8B6D3h's `or ax,ax`), and if
so teaches it (500:43h sets the low four bits of its byte in the known spells'
table), uses the scroll up and says YOU LEARN THE SPELL
(`push ds / push 33F1h`, 8B712h); if not, YOU ALREADY KNOW THIS SPELL
(`push ds / push 3405h`, 8B719h) and the scroll is kept. Each spell's level is
a byte of the game's table of spells at the load segment + 3FB9h, 19Ch + 7 a
spell (`SPELL_LEVELS`; `GameData.spell_level`).

How (`RULE_HI_INT`, the second rules word's 4: `game.RULE_INT_LEARN`):
`PROBE_SCROLL_LEARN` (`INT A9h`) goes on to `INT_LEARN` for a preserver (the
class among its sheet's) and a wizard spell. Its INT is the creature record's
(`+25h`), its row of `INT_CHANCE` and `INT_MOST` (`intlearn.py`); `LEVEL_FULL`
counts the wizard spells of the scroll's level it knows. Full: AX 0 (the game
refuses, the scroll kept), and `PROBE_LEARN_REFUSED` (`INT 91h`, new, 8B719h)
pushes TOO MANY SPELLS OF THAT LEVEL in place of the game's message. Else a
d100 of DSCLOG's own (`D100`: a generator stirred by the BIOS's timer
ticks); over the chance, the game teaches the spell and uses the scroll up,
and `PROBE_LEARN_SAID` (`INT 92h`, new, 8B712h) takes it back (the four bits
cleared) and pushes YOU FAIL TO LEARN THE SPELL. Each try is told to the
Loader in DSCLOG's header (`+272`: a count, then the member, spell, INT,
chance, d100 or spells known, result; `DiceLog._learn_lines`). At a level up
(and a new preserver's picks), `PROBE_PICK_LIST` drops the game's list's
spells of a full level, and `PROBE_PICK_ANY` (`PICK_INT_ANY`) doesn't open
CHOOSE A SPELL when no unknown wizard spell is left at a level on offer that
isn't full (never above 5th: the new priest spells are of 6th).

No page of it is empty while another has a spell (both games; Daaki,
2026-12-28). `PICK_PAGE_HAS` says whether a level has a spell to offer: for a
preserver one unknown at a level that isn't full, for a Shinobi one of its own.
The window opens on the highest such level (`PROBE_PICK_LEVEL`), and its LEVEL
button (`PICK_NEXT`, a `VEC_CR_SPELLS` site at 85BEDh, `sar dx,1 / mov
[4AECh],al`) goes to the next one up, round from the highest to the lowest. If
only one page has any, LEVEL stays on it.

A Shinobi (kits): the same check whether the character on show may learn its
spell (8B6D3h, `or ax,ax` before the jump to CANNOT LEARN FROM THIS ITEM) goes
to `SHINOBI_READ` (from `PROBE_SCROLL_LEARN`): not one of its spells, no (`THAT IS
NOT A SHINOBI SPELL`, the scroll kept); else a d100 against its
read languages, which the Loader keeps for each party member in the header
(`+362`, with STATS: `game.thief_skills_now`'s skill 7, armour and effects
counted), and above it the game teaches the spell and uses the scroll up, and
`PROBE_LEARN_SAID` takes it back (`YOU CAN NOT READ THE SCROLL`); read,
`INT_LEARN`'s d100 against INT's chance with the rule for INT (no most a
level). The try goes to the Loader as a preserver's (`+272`), with the read
roll and chance at `+366` (`intlearn.line`).

The box's spell icon is a button only for a character whose class the item type
allows: as the inventory opens the box, the game tests the type's class mask
(`+10h`) against the sheet's (`+12h`, 6D3B9h) and passes the answer on to
`DS:9CF6h`, and with it 0 the icon (button 3BC9h, 8B1A7h) is made inactive. The
scroll type (60h) allows wizards only, so a Shinobi, a thief to the game, could
never click it. `SCROLL_USE` (`INT 98h` and its site number, in place of `test
[es:bx+10h],ax`) makes the test and passes the scroll type for a Shinobi too.
The Tome of Understanding and the Manual of Quickness in Action are scrolls to the
game, so it passes those two (their spell byte, in the item's record) for anyone:
before 2026-12-22 no one but a wizard could read the tome.

What the box's handler says (4D0:2Ah, 8B810h: YOU LEARN THE SPELL, a Shinobi's
answers, the tome's) is written, on the inventory screen, to its line under
the paper doll, but nothing written there while the handler runs reaches the
screen: the game's own messages were never seen. `BOX_SAID` (`INT 98h` and its site number in
place of the `add sp,4` after it, 8B815h) keeps the text, and for 5 seconds
`LINE_SAID` (after the inventory's writes to its line, 580h:5Ch: 6E125h,
891A4h, 89222h, 89552h, 8968Bh, 8A940h) and `LINE_CLEARED` (after its clears,
528h:2Ah: 6C9BFh, 701C2h, 89595h) write it there again (580h:5Ch on the window
at `DS:11A4h`, through its stub segment 4272h, in a frame the overlay manager
can fix up). Those run as the pointer moves, so 2 ticks after the message
`BOX_NUDGE` (from the timer's `PROBE_TICK`) tells the game's mouse handler
(`MOUSE_EVENT`, as the driver would) that the pointer moved, with the driver's
buttons and place (INT 33h, 03h): the line shows the message with the mouse
still. As the game's own messages there, it stays till the pointer is on
something else. Not redrawing the window (118h:618h) afterwards matters: that
draws it blank.

In Wake of the Ravager the scroll's routine is rewritten (around 999C0h): a scroll is an item whose
entity (+0) is 7918h-79DFh (wizard) or 7AA8h-7B0Bh, its spell the power (+10h) less 1; the reader's
known wizard spells are a bitset, 15 bytes a member at selector 320h:39Ch (bit n spell n), the reader
at 370h:0B44h; known, YOU ALREADY KNOW THIS SPELL (99A86h); else the bit set, the scroll used up
(5F8h:43h) and YOU LEARN THE SPELL (99A7Fh). A spell's level: the game's table at DS:0656h, the first
spell of each level, a row of 11 for wizard spells then priest (`ravlog.SPELL_STARTS`; SL's 7-byte
table isn't there). DSCLOG2's `SCROLL_LEARN` (`INT EDh` for the "or ax,ax" at 99A2Fh), `LEARN_SAID`
(`INT EEh`, 99A7Fh) and `LEARN_REFUSED` (`INT EFh`, 99A86h) do SL's for a wizard (class 11 or the
sequel's 18) with `RULE_HI_INT`, the d100 from the game's seed, the try told at +272 as DSCLOG's.

At a level up the sequel's preserver (class 11 alone: 957ABh calls 688h:66h, 93160h, only for a level
never reached before, the sheet's +39h) asks its list routine (94C7Ch: the unknown spells of one level,
at 370h:7) at each level from its class level down, and opens CHOOSE A SPELL (93378h), which shows one
spell level a page (DS:43ECh, LEVEL pages through them) from the highest it casts (698h:39h). DSCLOG2's
`PICK_ANY` (`INT F0h`, "mov [bp-2],ax / or ax,ax" at 9317Fh, SL's 85580h) gives the highest level it
casts with room (a spell not known and fewer known than INT's most), or 0 and no window; `PICK_PAGE`
(`INT F2h`, "mov [43ECh],al" at 93487h, the sequel's own need) opens the window on that level;
`PICK_LIST` (`INT F1h`, "mov di,ax" at 93246h, SL's 8563Fh) empties a page whose level is full. The LEVEL
button's site (`PICK_TOP`) goes to the next level with a spell left, as SL's `PICK_NEXT`, for a thief's and a
Shinobi's pages too; Rift, on no page, doesn't count. (The
game's own count from the class level past spell level 10 reads the priest rows: with the rule it
stops at the highest spell level.) Played: [scrolls](../playtest/logs/2026-11-21-ravager-int.md), [the
level up](../playtest/logs/2026-11-21-ravager-int-levelup.md).

## Spells saved against with the spell save

([In the features page](FEATURES.md#spells-saved-against-with-the-spell-save).)

Part of Saving throws against spells (`spell_save`, always on: [above](#the-switches-always-on); `RULE_SPELL_SAVE` is `RULE_NO_DOUBLE`).

How: the Loader writes the game's own table that turns a spell's kind of save
into one of the five (a table of words at DS:1E75h, read afresh for every
save): the spell kind's entry the spell save (`set_rules`, `game.kind_to_save`).

## Fire, cold and electricity: DEX instead of a doubled d20

([In the features
page](FEATURES.md#fire-cold-and-electricity).)

Part of Saving throws against spells (`spell_save`, always on: [above](#the-switches-always-on); `RULE_SPELL_SAVE` is `RULE_NO_DOUBLE`).

How: DSCLOG does the save's doubling (`INT F0h`) only while this rule is
off, and the Loader marks the fire, cold and electricity spells with the game's
own "can be dodged" flag (bit 40h of the spell's category word), which no spell
has, so the game's save routine adds the DEX defensive adjustment from its own
table.

In Wake of the Ravager (always on too): the Loader's patch `no_double` makes the save's `shl al,1`
(66E63h) two NOPs, and its copy of RESOURCE.GFF (`ravager.spell_fixed`, the fix `dodge`) sets the
same bit in every spell record whose flags word (+1Ah) has 86h (32 records, the monsters' fire and
cold powers among them); the sequel's modifiers routine (83606h) has SL's DEX test as it is. Its
spell save needs nothing: the sequel takes a spell's kind as the save itself, kind 5 the spell save.

## Enlarge multiplies the weapon's dice only

([In the features page](FEATURES.md#enlarge-multiplies-the-weapons-dice-only).)

The game's Enlarge is 7C211h, called by the attack (58A33h) for a melee hit:
it adds STR's bonus (508:5Ch), then, with the Enlarged flag, multiplies the
lot by 100 + 10 × the levels of the Enlarges on the attacker (598:52h), 32-bit,
rounded down. DSCLOG's `ENL_SITE` replaces that multiplying (7C246h, 32
bytes): with `RULE_HI_ENLARGE` (`game.RULE_ENLARGE`) it takes the hit's dice
from `STAB_ROLL` (58A29h: the roll less what the weapon added, kept for the
backstab rule; `ENL_KNOWN` so they are used once, never a stale hit's),
multiplies only those, rounded up, adds the difference, and makes the kept
dice the enlarged ones, so a backstab with its rule multiplies those. Without
the rule, or with no dice kept, it does the game's sum. The dice log's hit
line does the same (`RULE_ENLARGE`), and the Effects screen's line says DICE
rather than DAMAGE (`EF_CHARGES`, `ef_enlarge_dice`). Verified in play (no log kept).

In Wake of the Ravager Enlarge is the same routine (863B2h, 628h:57h; its effect 32, its levels
608h:52h) and works the same: the stock game made Gerakis's 24 a 38 (x160%, Ar'anda's 6th level).
DSCLOG2's `ENL_ROLL` (`INT EBh` at the attack's "cmp word [bp+16h],1" after the damage roll, 5D0C8h:
the dice's sum, the roll less `[BP-14h]`, the sequel's bonus local) and `ENL_SITE` (`INT ECh`, 863E7h,
the 32 bytes as SL's) do SL's with `RULE_HI_ENLARGE`, the enlarged dice kept for a backstab (DSCLOG2's
`STAB_TIMES`: [A backstab multiplies the weapon's dice only](DEVELOPMENT-CHARACTERS.md#a-backstab-multiplies-the-weapons-dice-only)). The dice log's Enlarge levels come from `RavGameData.effect_caster_level` (the sequel's
caster level routine, 97DC5h). Played: [the test log](../playtest/logs/2026-11-21-ravager-enlarge.md).

## Spells roll to hit

([In the features page](FEATURES.md#spells-roll-to-hit).) Always on (`spell_to_hit`,
[above](#the-switches-always-on)): `gamepatch.SPELL_TO_HIT`'s two patches.

The routine applying a spell to one target (7A085h, called from the spell's
damage and effect routine 78C19h at 78D38h) makes its immunity checks, then
keeps the spell in `[bp-6]` (7A15Ah) and looks it up in a table of six (7A1A7h:
8, 12h, 35h, 4Bh, 6Fh, B4h): Magic Missile goes to Shield's test, the other
five call a stub at the spell overlay's start (78BA0h, `mov ax,1`), and a 0
there would make the spell do nothing (7A0BEh: the routine answers 1, 78D42h
skips the damage and the effect). The stub is the game's unfinished to-hit test.

- `spell_hit` (7A15Ah, `mov [bp-6],si`): DSCLOG's `SPELL_HIT_SITE` (`th_hit`).
  `CAST_SITE` (772AAh, every cast, 598:89h) arms one roll for its spell and
  target (`th_cast`), unless `ARROW_LEVEL` (58BE6h, a weapon's spell on a hit:
  spell arrows and magical weapons) came just before. The armed cast's spell at
  its target rolls once, unless an Acid burn is under way (`acid_burning`: the
  burn passes Acid Arrow's 12h through the same routine each round). Missile
  spells (`th_missiles`: 18, 53, 75, 111, 180, 33, and Ballistic Attack, 141) roll as missiles (to-hit kind 2,
  DEX), touch spells (`th_touches`: 3, 10, 39, 72, 97, 113, 119, 128) as melee
  (kind 1, STR) and only at a creature of another side (creature +1Dh's low 3 bits,
  the side as 809A2h passes it to the cast). THAC0:
  the caster's creature +1Fh (Acid Arrow: 21 less the cast's level, 772A5h's
  `[bp+0Ch]`, 1 more for a Scholar, `KIT_SCHOLAR`, as its +1Fh has it); less 5B8:EDh (7C3E9h: target, attacker, no weapon, kind; effects,
  STR or DEX) and, for a combatant of 4 or more, `[11AEh]` - 1 (as 5837Ch); the
  AC is 4E0:7Fh (58DD3h: target, attacker, 0), the weapon attack's. The d20 is
  the game's rand() (`blow_rand`); 20 hits, 1 misses. The calls are in a frame
  the overlay manager can fix up (as `NS_BLOW`'s), and the way back never
  changes: a miss sets `th_miss` and writes Acid Arrow's 12h into the game's
  `[bp-6]`, so the dispatch reaches the stub (for the table's missiles the
  same handler; touch spells and Minute Meteors aren't in the table). Minute
  Meteors (33, `TH_METEORS`) adds its own +2 to the adjustments (the frame's
  +0Eh; the dice log names it apart).
- `spell_hit_stub` (78BA3h, the stub's `mov ax,1`): `SPELL_STUB_SITE`
  (`th_stub`): 0 once after a miss, else 1. The stub keeps its `push bp / mov
  bp,sp`, so its own way back stays in the BP chain.
- Each roll is recorded as `KIND_TOHIT` (12): the d20, and a frame of the
  caster, target, spell, THAC0, adjustments, their STR/DEX part, difficulty,
  AC, kind and hit (dicelog's `_spell_to_hit`, which drops the damage rolled
  just before from its recent rolls on a miss and floats "Miss" over the
  target). The rand() call itself matches no filter and isn't recorded.

Tests: test_dsclog's `NewSpellTests.test_spell_to_hit` (the handlers in
Unicorn, the game's routines as stand-ins), test_gamepatch's
`test_spell_to_hit` (the switch off leaves DSUN.EXE's bytes), test_dicelog's
`test_spell_to_hit`.
Verified: [log](../playtest/logs/2026-11-08-spell-to-hit.md).

## The enemies' strongest spells

([In the features page](FEATURES.md#the-enemies-strongest-spells).) `enemyspells.py`, the setting `strong_spells`, on
unless unticked (the owner's choice, 2026-12-23). Both games pick a creature's spell by a weight from a list in the program ([a creature's own
spells](DEVELOPMENT-AREAS.md#a-creatures-own-spells) has the choice). Two faults kept the strongest out:

- **Shattered Lands** looks up a spell's place in its list by a signed byte (`cbw` at 5DCDFh), so 131 (Flame Strike) and 136
  (Slay Living) were never found. `strong_spell_find` makes it a `nop`, always in: the high byte is 0 there already.
  With the box unticked the log takes the two off lists 4 and 2 in memory (3FB9h:0110h, seven words a list), so the enemies
  cast what they did. No creature with list 2 has a cast of 136's level, so it changes nothing yet.
- **Wake of the Ravager** gives its wizard spells 66 to 114 and its priest spells 205 to 234, all but Wall of Fire, the weight 0 (3C78h:0000h, a
  byte a spell). The log gives six of them `areacasts.WEIGHTS`' numbers, unless the box is unticked. Harm stays at 0: a stock caster steps back before it
  casts, so a touch hardly ever lands.
  Prismatic Spray is cast with [its seven rays](DEVELOPMENT-CONTENT.md#prismatic-sprays-seven-rays).

`enemyspells.Switch` writes the words or bytes in the running game when the box changes, and only over the other value it knows. The
casts are counted at a creature's first turn in a fight, so in Shattered Lands one that has had its turn takes the change in
its next fight. Dark Sun Recompiled reads both tables from memory and needs no build for the switch.

Tests: `tests/test_enemyspells.py`. [Played in both games](../playtest/logs/2026-12-23-enemy-strong-spells.md).

## Travel time and waiting

([In the features page](FEATURES.md#travel-time-and-waiting).)

- **The clock** is a dword of game seconds from 08:00 of the first day times the byte at DS:9B70h (Wake of the Ravager
  9C0Ah), at the far pointer DS:9B72h (9C0Ch). The game's rest only adds to it, and the main loop's look at the event
  queue (0D0h:348h) ends what has run out, so a trip or a wait adds to it and does nothing else (`clock_on`). The
  regeneration (227E5h) then catches up too: 1 PSP for each 300 seconds gone by, and CON 20's hit points.
- **The way between areas**: every move of the party to another area (a script's 5Eh, a door, the wilderness's edge)
  goes through 69487h (70F62h; region, column, row); a loaded save doesn't. Patch `trip` takes its "the region is now"
  (69588h, 71043h): `trip_taken` looks the two up in the tail's `roads`, either way round, and leaves out arrivals on
  `trip_magic`'s squares. The skimmer's ride is an area of its own (49): boarding costs nothing, `boarded_at` keeps from
  where, and a save made aboard goes by the ride's own rows. Loading runs no helper code, so the Loader forgets an earlier
  ride's `boarded_at` (`camp.Ride`: on any map but 49, and on 49 when the clock jumps or its map is read in again). A new area on the map needs a row there, or its way takes no
  time. The switch is `RULE_TRAVEL` (game.py), `RULE_HI_TRAVEL` in the helpers.
- **A fire ring** (SL 1310, Wake 1317) was rested at by the program itself, with no script: 62C2Ch (69514h), "push dword
  80000h / call the rest". Patch `fire_ring` makes it "run GPL script 262 (3880) from its first byte": `camp.py`'s menu,
  whose first byte is no 19h, as a script run from there ends at one. The ring's own look script, where it has one (the
  sequel's areas 50, 52 and 67), runs after it, as before. The paid inn room takes a night off then, so there `camp.py`
  rests at once. The sequel's volcano ring (object 3119) is a script's (GPL 218), and rests for no hours.
- **A wait** is the scripts' own rest (22h, action 4) with 1 (so many hours) or 2 (until that hour of the day) in the
  high byte of its hours: REST_PRE goes to `wait_taken` before the rest has touched anything and leaves by its way out.
  From eight hours on (`REST_LEAST`) it puts only the hours past eight on the clock, gives the rest its 8 and goes back to the
  site's INT, so the game's own rest follows once and ends the wait on the hour. The way back from a site is the byte past its
  INT and number, not past its NOPs: counted from there first, the wait came out two bytes early in the rest's end.
- **The log**: `KIND_REST` with `RS_TIME`: a trip or a wait, its seconds, the two areas, the wait asked for. A rest's own
  hours are read off the clock once its members' lines are told (`DiceLog._rest_pass`).
- **Not done**: the drugged wine at the elven caravan (GPL 29) passes no hours, and ten days with Tyr's caravan are no
  rest.

## Resting as in AD&D

([In the features page](FEATURES.md#resting-as-in-add).)

The game's rest, 8066Dh(mode [BP+6], hours [BP+8]) (overlay 5E8h; its one caller 62C2Ch, a fire
ring, mode 0; mode 1, a full restore, is the scripts' request 1 elsewhere): "NO RESTING DURING
COMBAT" (the fight's word, 2B8h:19h); pass 1 (806BCh) refills each member's slots (530:93h) and
keeps the best Okay cleric's and druid's levels (5B8:B1h, 5B8:B6h); pass 2 (80758h) takes the
effects' bitset (76944h), casts the free cures (809A2h -> 5B8:20h, 78BA8h, the game's cast: Cure
Disease, Remove Curse, Remove Paralysis from 5th level, Neutralize Poison a druid's from 7th; now
before the bitset: `rest_cures_first`, [the fix](DEVELOPMENT-CONTENT.md#the-games-spells)), takes
Acid off, then for an Okay member HP = the sheet's most (808AFh), PSP = the most (808F3h), STR from
the sheet unless Diseased, and kills the Poisoned (1000 damage, 80963h); then 8 x 3600 seconds on
the clock (5A8:57h).

`RULE_HI_REST` (`game.RULE_REST`, always on) is DSCLOG's; both sites are in every game's copy,
each the game's own instruction in mode 1:

- `REST_PRE` (`rest_spells`, 80675h, `mov word [bp-10h],0`: the rest's first move, before any slot
  fills; not 806A0h's far call, whose segment word the overlay manager writes): with the rule, mode 0
  and no fight (`PP_FIGHTING`; the rest's own test comes after), `RP_PASS` in a frame the overlay
  manager can fix up (as `TURN_SITE`'s: the casts load the spells' overlay over the rest's): each
  member's priest level, the better of 5B8:B1h and B6h, or its casting level as a ranger where that is
  more (`RP_RANGER`: the ranger class's level, 13-16, less 7, a Seeker's 5, a Justifier's 9, as
  `PROBE_RANGER_CAST`; not a human's earlier class while it sleeps; a ranger never raises `rp_best`,
  the free cures' test), for those who can cast (`RP_ABLE`: status Okay
  or New, none of Feeblemind, No spell use, Paralyzed, Charmed); then Neutralize Poison (118) on the
  Poisoned (35), Cure Blindness (94) on the Blind (8), Cure Disease (96) on the Diseased (13) only
  with no cleric or druid of `FREE_CURES` (5th) or more, Cell Adjustment (151) on the Diseased, then
  `RP_WOUNDS`: the member (Okay to Out Cold) with the most hit points missing after the night's
  natural healing (`RP_WORST`), the biggest cure of `RP_CURES` (Cure Light 71, Serious 112,
  Critical 127, Heal 202: for 4, 10, 16 and 30 or more missing) of no more than that someone can cast
  (`RP_CHOOSE`), else the smallest, else Cell Adjustment; at most `RP_MOST_CASTS` (24). A priest
  casts what it knows (the game's known byte, 3800h:0168h + 8Ah a member; Heal by `NS_PRIEST_KNOWS`
  with the new spells on) with a slot of the spell's level left (DS:4B11h + 1Eh a member + the level,
  taken: pass 1 fills them again); a psionicist Cell Adjustment if its power byte (37F0h:0077h + 22h
  a member + 13) has bits 3-7 and it has 5 PSP (taken off: pass 2 fills them again). Each cast is the
  game's 5B8:20h with 809A2h's arguments (target, caster, spell, 0, far &[BP-2], 0, 0, 0, 8, 63h, the
  level, the caster's side), as the free cures: the spells' own dice and kits, the dice log's spell
  lines.
- `REST_HP` (`rest_hp`, 808AFh, `mov [es:bx],ax`: ES:BX the creature, AX the sheet's most): with the
  rule and mode 0, HP + `REST_NATURAL` (3) + CON's hit point bonus (`REST_CON`: the game's table,
  40B1h:0052h + CON, at most 25, as `CON_SHARE` reads it; a warrior's if one of the classes' groups,
  40B1h:0010h + class, is the warriors', else at most +2), at least 1 of healing, no more than the
  most (Vampiric Touch's hit points stay after its end; Aid's go with it, `AID_ENDS`), at least 1. CON 20 and up regenerates the 8 hours as the
  clock jumps (`REGEN_SITE`, the game's 227E5h, once 300 seconds have passed: after the rest).
- Recorded: `KIND_REST` (`RS_REC`): `RS_CAST` (caster, target, spell, slot level or 0, left: slots or
  PSP; the sixth word 0), `RS_HEAL` (member, before, CON's part, after, most, CON).

Kept: slots and PSP refilled, STR, the free cures, Acid, the poison kill (for one no cure reached),
the 8 hours, mode 1. A ranger's priest spells are cast in its turn in party order (5B8:B1h and B6h
count only clerics and druids, so `RP_RANGER` adds it: the user's ask, 2026-11-30,
[played](../playtest/logs/2026-11-30-ranger-rest-cures.md)); a Dying member isn't healed (pass 2
leaves it). Tests: tests/test_group4.py (`test_rest_spells`, `test_rest_hp`, `test_rest_ranger`), test_dicelog's `test_group4_lines`.

## Spells and psionics as the manual describes them

([In the features page](FEATURES.md#spells-and-psionics-as-the-manual-describes-them).)
Always on (`spells_manual`, [above](#the-switches-always-on)): the patches
in `gamepatch.SPELLS_MANUAL`. The points come from reports/spells-against-the-manual.md, which
says what was done with each.

### The spell records, Stinking Cloud, Chaos and Free Action

The spell records (spell s at file 41F70h + 20h x s: +4 the duration's dice,
count low and sides high, +5 that a caster level, +7 the unit, 60 a round, -1
charges or -9999 until removed; +12h's 80h a save negating the damage;
+1Ch..+1Eh the damage's dice; +1Fh the save, bit 0 one allowed), changed in the
Loader's copy of DSUN.EXE: Bestow Curse and Blood Flow allow a save, Bestow
Curse lasts until removed (+7 -9999), a save
negates Flaming Sphere, Grease holds for the round (0d0 of unit 0 before: the hold ended at the clock's next step), Solid Fog's and Minor Spell Turning's times, Cause
Fear's, Quicksand no save, Ironskin a blow a caster level (its level divisor,
shared with the damage formula, made 1), Turn Pebble to Boulder 3d6+8 (each
patch named for it in `gamepatch.py`). Remove Curse's handler (79545h) ends
Cursed: its STR test made shorter, then a jump into the end of Dispel Magic's
loop over the effects (793C0h), which ends effect AL and leaves for the
handler's end (`remove_curse_ends_curse`; the sequel's the same at 66311h into
6615Dh). Dispel Magic leaves Cursed alone: its loop's table of the ten effects
it skips (CS:0D6Eh, file 7990Eh) sent each through ten words to one skip, so the
dispatch is made a plain jump there and the first of those words an eleventh
key, 12 (`dispel_skips_curse_*`; the sequel's at 660A5h, 660BAh, 66B75h, Cursed
22). Bless leaves it too: the clashes' switch (78480h, CS:0647h) sent Blessed to
"Cursed ended, Blessed not added"; its word is the switch's no-clash 7864Ch
(`bless_keeps_curse`; the sequel's word at 8274Ah). Then three sites:

- **Stinking Cloud**: the record's dice made 1d4 and DSCLOG's `STINK_SITE`
  (76D73h, in the time's routine, which rolls the dice with no bonus) adds the
  round.
- **Chaos**: `CHAOS_SITE` over the save modifiers' "sub si,100" (79F80h), the
  -100 for anyone not a warrior, skipped for a creature of INT 21 or more, or 4
  or less.
- **Free Action**: its handler (79406h), shared with Remove Paralysis and
  Protection from Paralysis (the spells' table at 79936h, their words at
  +4Ch), removes Slowed, then Paralyzed unless the creature is Poisoned; it is
  made a loop over the effects to remove pushed on the stack, through its own
  two far calls (their segment words, which the overlay manager fixes up, kept
  where they were), and Free Action's word points at a start that takes Stuck
  off first (`free_action_stuck`, `free_action_loop` and the three words).

Hold Undead's level, Color Spray's and a classless creature's level for its
saves (`HOLD_HD_SITE`, `SPRAY_SITE`, `HD_SAVE_SITE`) are with the game's own
fixes to those spells: [The game's
spells](DEVELOPMENT-CONTENT.md#the-games-spells). Tests: test_manual_spells
(`test_records`, `test_stinking_cloud_round_more`, `test_free_action`,
`test_remove_paralysis`, `test_level_sites`). Verified: [log](../playtest/logs/2026-11-08-manual-spells.md), [log](../playtest/logs/2026-11-08-hd-spells.md).

### Turn Undead, Minute Meteors and Flame Arrow

**Turn Undead** (`turn_undead_manual`, 7AE01h, `mov al,[es:bx+24h]`, 4 bytes:
DSCLOG's `TURN_SITE`, `tu_site`). The game's turning of one undead (7ADB7h:
`[bp+6]` the target, `[bp+8]` the priest, `[bp+0Ch]` the priest level, `[bp-4]`
the undead's sheet number, ES:BX its sheet) works out its number from 7AE01h,
rolls a d20 at 7AE4Dh, destroys at 7AE60h (79A01h, 1000 damage) and calls an
empty routine on a failure (7AE75h). The site never comes back: it sets the
interrupt's way back to one of those three places, or the routine's end
(7AE7Eh), before any far call, then:
- `tu_cell` gives AD&D's cell from the hit dice and level (one run, `tu_cells`
  20 19 16 13 10 7 4 T T D D then D\*, a row starting a column later each:
  dicelog's `turn_cell` is the same);
- a number: a d20 from the game's rand() (`rand_die`, as `th_hit`'s), at or
  over it turned; turned (a number made, or T): 3d4 rounds, and Afraid (17)
  added through 598:3Eh (76442h, the add below 598:39h's immunity check
  5A8:43h, which refuses fear to race 9: 7BE20h), arguments (target, priest,
  190, 17, dword rounds x 60, 0), in a frame the overlay manager can fix up (as
  `NS_BLOW`'s), out through `ovr_back`;
- under the number: the failure's way, and the priest's bit (combatants 0-7) set
  in TU_FAILED (the far block's `FAR_TU`: a byte a target, every combatant up
  to `MAP_COUNT`, 520, since people the Loader adds are numbered past 256), which a later try by the same priest finds first: the
  routine's end, no roll. `FAR_TU` lies before SWEPT and DJ_DONE (`FAR_SWEPT`,
  `FAR_DJ`, a bit a combatant) and is cleared with them at a fight's first round
  (`acid_round`, DS:55Ah set), and alone by a turning out of a fight (`pp_fighting`);
- D: the destroy; D\*: the destroy, `tu_more` = 2d4 and `tu_kind` the sheet: the
  next undead of that sheet this cast (`th_cast` clears `tu_more`) is destroyed
  with no roll, counting down; "---": the end, no roll.
- Recorded as `KIND_TURN` (13): the d20 (0 none), and a frame of the priest,
  target, cell (0 when not looked up), level, hit dice, outcome (0 not turned,
  1 turned, 2 destroyed, 3 D\*, 4 one of a D\*'s more, 5 refused, 6 no chance),
  rounds and the D\*'s count left (dicelog's `_turn_manual`; `rec_frame`, which
  `th_hit` uses too, pushes such a frame and records it).

The game's d20 at 7AE4Dh is never reached (the manual's spells are always in
the copy), so the old dice log line (`TURN_ROLL_RETURN`, `_overlay_turn`) is
never written.

**Minute Meteors** (33): `meteors_count` makes its record's +0 06h 16h (bits
2-7 the casts a cast makes, as Magical Stone's 0Eh is three: five), and
`meteors_damage` its damage +1Ch..1Eh 20 01 04 (1d4 a level) 00 09 04 (1d4).
Each globe is then its own cast (CAST_SITE, so each rolls to hit with Spells roll
to hit) and landing.

**Flame Arrow** (28): `flame_arrow_damage` makes its damage a0 05 06 (5d6 a 5
levels) 00 29 06 (5d6), and `flame_arrow_count` puts DSCLOG's `FLAME_SITE`
(`flame_site`) over `mov dl,[es:bx]` (7567Fh, 3 bytes) in the cast's tail
(7566Eh-756A2h, in 7511Bh: `[bp+0Ah]` the spell, `[bp+0Ch]` the cast's level,
`[bp-10h]` the record, `[bp+16h]` the caller's counter), which compares the
counter with the count less 1 and answers 1 for one more: for spell 28 the byte
is made (level / 5, at least 1) << 2. No attack roll (neither the manual nor
AD&D gives one), no save (the manual's None).

**Who casts again.** Only the party's cast from the USE screen (84621h,
counter DS:942Ch) looks at the answer (another aim, 8463Fh). The other callers
of 598:89h pass a counter of their own and ignore it: a monster's (5A3BAh,
5AA39h, and its wizard spells go through 500:4Dh, not this tail at all), an
item's (6C901h, 6F8A7h), a scroll's (8B954h), a weapon's spell on a hit
(58BF2h), 55CA5h, 88677h and 893E2h. So a monster's Magical Stone, Minute
Meteors or Flame Arrow lands once.

Tests: test_dsclog's `test_turn_undead_manual` (the cells, each outcome and
way, the refusal, D\*'s count, the Afraid call's arguments), `test_flame_arrow_count`,
`test_spell_to_hit` (Minute Meteors' +2); test_dicelog's `test_turn_undead_manual`,
`test_turn_cells`, `test_meteors_to_hit`; test_manual_spells' `test_records`;
test_spellbook's `test_casts_a_cast`.

### The saves, and the other spells and psionics

DSCLOG's sites are
`BLUR_SITE` ... `CELL_SITE` (`NS_IMAGE` + 78 to 87, in `SITE_TAB`'s order);
code that runs either way once told the switch by `MANUAL_ON` (Stinking
Cloud's record's dice made 41h, as the Loader's `GameData.spells_manual`), gone
with the switch: the sites are always in the copy. The dice
log's lines are `KIND_MANUAL` (14) entries (`MN_REC`: what, then a frame of the
creature and three words; dicelog's `_manual`).

- `save_signed` (79BBDh, `jae` made `jge`): the saving throw (79A71h) compared
  its byte total with the number needed unsigned, so the save modifiers' −100
  (79F80h Chaos, 79FA1h Cloudkill, 7A018h Scare, `SPRAY_SITE`) came out as a
  save (verified in play). Signed, −100 fails; +100 (Scare from 6th level: 7A01Fh)
  still saves (a d20 + 100 stays under 128; the doubled d20 is only for fire,
  cold and electricity, which get no +100). The one patch here in no switch:
  always applied (a fix of the game's, the user's decision 2026-11-09), so the
  dice log reads −100 as `none allowed (cannot save) -> failed` either way.
- `blur_save` (79DC0h, 11 bytes: Barkskin's test, `blur_save`): Barkskin's +1
  and Blur's (55: the effects' bits at `[bp+0Ah]`, byte 6 bit 7).
- `fire_shield_save` (79E03h, 20 bytes: Protection from Cold's test,
  `fshield_save`): its +3 and Fire Shield's (20) +2 when the spell's damage kinds
  (`[bp-4]`, the record's +1Ah) have fire (2) or cold (4).
  In Wake of the Ravager the save modifiers are 83606h (DI the modifier; the effects
  numbered otherwise: Barkskin 6, Blurry 13, Fire Shielded 38, Protected vs Cold 73):
  DSCLOG2's `BLUR_SAVE` (`INT F3h` at Barkskin's test, 8373Ah, 10 bytes) and
  `FSHIELD_SAVE` (`INT F4h` at Protection from Cold's, 837F7h, 20 bytes) do the same
  ([played](../playtest/logs/2026-11-21-ravager-blur-fire-shield.md)).
  The rest of the tail is SL's with DI for SI, so DSCLOG2's SITE (`INT F5h` and the site's
  number, its `SITE_TABLE`) does `stinking_cloud_round` (80249h), `classless_save_level`
  (83656h; the sheet's first level byte, +1Eh, the hit dice), `chaos_int` (83E83h; INT the
  creature's +1Ch), `color_spray_level` (83E86h), `cloudkill_save` (83E98h) and
  `cloudkill_kills` (651C5h); the sequel's Cloudkill record allows no save, as its manual
  ([played](../playtest/logs/2026-11-21-ravager-manual-saves.md)).
  Sites 6 and 7 do `flame_arrow_count` (the cast's tail, 7E8E0h, `[bp+0Ah]` the spell,
  `[bp+0Ch]` the level) and `biofeedback_least` (8348Bh; the sequel's Biofeedback is effect 8)
  ([played](../playtest/logs/2026-11-21-ravager-flame-biofeedback.md)).
  Sites 8 and 9 do Lower Resistance: `cast_level_kept` (7E338h, the cast's tail's start) keeps
  the cast's level for `ACID_ROUNDS` to put into Low Magic Res.'s (61) amount, and
  `lower_resistance_manual` (84B2Eh, the same 33 bytes as SL's) takes the 30 + the level off
  ([played](../playtest/logs/2026-11-21-ravager-lower-resistance.md)).
  Site 10 does `strength_dice` (6624Eh; the sheet's classes at +1Bh, the sequel's 18 a wizard's
  and 19 a priest's) ([played](../playtest/logs/2026-11-21-ravager-strength.md)).
  Site 11 does `cell_adjustment_heal` (664C5h, back to Neutralize Poison's "push ax" at 66545h)
  ([played](../playtest/logs/2026-11-21-ravager-cell-adjustment.md)).
  Site 12 does `feeblemind_psionics` (61D47h; the sequel's Feebleminded is effect 37)
  ([played](../playtest/logs/2026-11-21-ravager-feeblemind.md)).
  Site 13 does `rainbow_pattern_damage` (5CBECh; the hold ended through 608h:48h, 7FB63h, the
  entry's +7 its handle) ([played](../playtest/logs/2026-11-21-ravager-rainbow.md)).
  SL's `free_action_*` and the paralysis words have nothing to do in the sequel: its handler for
  spells with rules of their own (the cases at 66BA3h, their addresses at 66C43h) sends Protection
  from Paralysis (20), Remove Paralysis (159) and Free Action (175) to one start (661A0h) that takes
  off Slowed, Paralyzed (unless Poisoned), Petrified, No Attacks, Cannot Move (Web's), Cannot Use
  Psionics and Can't Cast.
  Site 14 does `hold_undead_level` at the sequel's own immunity routine's common way out (84A65h;
  the undead the sheet's race 9) ([played](../playtest/logs/2026-11-21-ravager-hold-undead.md)).
  Site 15 does `turn_undead_manual` (97C9Ch, `mov al,[es:bx+1Eh]`, the sequel's turning of one
  undead at 97C50h, SL's 7ADB7h with the same frame; called from the case 306, Turn Undead's, of the
  handler for spells with rules of their own): DSCLOG2's `TU_SITE`, SL's `tu_site` with the
  sequel's places (the destroy 97CFCh, the failure 97D12h, the end 97D1Bh), Afraid its 35 through
  608h:3Eh (7F9E6h) for spell 306, the d20 and the 3d4 from `GAME_DIE`, the failures a byte a target
  in the helper (`TU_FAILED`, cleared with the tangles at a fight's first round and by a turning out
  of a fight), a D\*'s more cleared by `CAST_START`
  ([played](../playtest/logs/2026-11-21-ravager-turn-undead.md); the destroy's way read, not played).
  Spells roll to hit in the sequel through site 16, `spell_hit` (84AAFh, `xor ax,ax / pop di`, the
  immunity routine 8451Ah's only "not immune" answer; its "immune" exit's jump, 84565h, which landed on
  the site's number and quit the game with "Illegal Op (gpl=49)", is sent to the same epilogue at
  7F2FEh in the image, `spell_hit_immune`,
  [played](../playtest/logs/2026-11-25-ravager-illegal-op.md)): the sequel has no always-hit stub or missile
  table (SL's 78BA0h, 7A1A7h), so DSCLOG2's `TH_SITE` answers 1 ("immune") on a miss, and the damage
  and effect routine (651A0h) skips both, as SL's. `PROBE_CAST` (80585h) arms it (`TH_CAST`) unless
  `WEAPON_CAST` (site 46, 5D2C2h, SL's `ARROW_LEVEL`) has just marked the cast a weapon's spell on a hit. The spells by the sequel's
  numbers (Magic Stone 121, Condense 169, Vampiric Touch 38, the Cause spells 118, 149, 171, 195,
  Poison 179; no record for SL's spines); THAC0 creature +16h, side +15h; the adjustments 628h:66h,
  STR's and DEX's part 98h:2C0h and 2D9h, the AC 4671h:7Ah (5D520h), the difficulty DS:143Ah; the
  computer's look-ahead calls (`[bp-4]` 1, 5F2D2h's) never roll
  ([played](../playtest/logs/2026-11-22-ravager-spell-to-hit.md)).
  Resting heals by nature in the sequel through site 17, `rest_hp` (8CF79h, `mov [es:bx],ax` in the
  rest 8CA7Ah's pass 2, SL's 808AFh): DSCLOG2's `REST_HP` with `RULE_HI_REST` (in `RULES_PORTED`), the
  creature's CON at +1Bh, the level hit point table at load + 45BEh (selector 4D0h; the same bytes as
  SL's, classes 18 and 19 added: groups 2 and 0) ([played](../playtest/logs/2026-11-22-ravager-rest.md)).
  Site 18, `rest_spells` (8CA82h, the rest's first move), is `REST_PRE`: the priests (classes 1-8 and
  19, the sheet's own levels, and a ranger at its casting level, `RP_PRIEST`'s AH: `RANGER_DROP`'s 7, a
  Seeker's 5, a Justifier's 9, no more than `RANGER_MOST`; tests/test_ravrest.py) spend their slots left (DS:4474h + 22h a member + the level) through the
  rest's own free-cure cast (4787h:25h, 8D074h: spell, target, caster, level); the sequel's numbers
  (Neutralize Poison 178 on Poisoned 71, Cure Blindness 146 on Blind 10, Cure Disease 148 on Diseased
  27; Cure Light 117, Serious 170, Critical 194, Heal 210), the levels from its table at DS:0656h + 11.
  `RP_FIND` asks for a priest level, a slot of the spell's level and the spell its own, as SL's: its
  `RP_KNOWS` asks the game's 62C00h (spell, member: does a class of it cast the spell; 588h:25h), as the
  USE screen's list does, the kits' changes in it (`EL_SPHERE`, site 90: an Elementalist's second sphere,
  a Healer's cosmos, `KIT_BARS`; [Kits in Wake of the Ravager](DEVELOPMENT-KITS.md#kits-in-wake-of-the-ravager)).
  So an earth cleric no longer casts the druids' cures at a rest (Neutralize Poison, Cure Serious and
  Critical Wounds, Heal: the sphere byte's 20h), which the first play had Terrannus do. A psionicist's Cell Adjustment (248) as
  SL's (`RP_PSI_CAST`: on the Diseased, then on the most wounded when no cure is left): known if its
  byte at 370h:9CDh + 22h a member + the power's place from 235 has bits 1-7 (the game's own test,
  5C340h), its cost the powers' table's (3D0h:7E0h, 3 bytes a power, +1: 5), taken from the creature's
  +2, cast at level 1 through the same free cast ([played](../playtest/logs/2026-11-22-ravager-rest.md)).
- `cloudkill_save` (79F95h, 15 bytes, `cloud_save`): Cloudkill's −100 for a target
  level (`[bp-6]`, `HD_SAVE`'s) under 4, not 6 or less. `cloudkill_kills`
  (78DB6h, `mov [bp-1],al`, the save's answer in 78C19h, `cloud_kill`): unsaved
  by a creature of 5 levels or fewer (`SHEET_LEVEL`), the damage's percent
  (`[bp-6]`, a dword: 100, 50 saved...) made 100000, so the game's own damage
  (78E5Bh, then 79A01h) kills. Not 4E0:61h called from the handlers' tail (79830h,
  1000 as Slay Living's): a kill made that way at a round's start by the lasting
  cloud hangs the game.
- `lower_resistance_manual` (7A507h-7A527h, 33 bytes, `lowres_site`): the
  resistance (`[bp-0Ch]`) less 30 + the Low Resistance effect's amount (`NS_AMOUNT`,
  its +9) when on (`[bp-7]` 80h), or less 30 + the cast's level (`[bp+0Ah]`) for
  Lower Resistance (64) itself, the bigger; the game's next test makes it 0 at
  least. `ACID_ROUNDS` (always on) puts the cast's level (`TH_LEVEL`,
  `CAST_SITE`'s) into Low Resistance's amount (the game's 0) as the effect is
  added.
- `strength_dice` (79483h, `push dword 60001h`, `strength_dice`): the dice pushed
  under the INT's frame, `STR_SIDES` by class (a byte a class 1-17: Strength's
  sides low, Cat's Grace's high), the best of the sheet's three; 1d6 for
  Adrenalin Control (148), a classless creature or a combatant that isn't one.
  Friends never gets there (`PROBE_GRACE_EFFECT` jumps past it). Not adding up:
  `PROBE_GRACE_ABILITY` (7B7D7h, each of a creature's effects as its abilities
  are worked out) calls `GR_SHADOWED`, which finds a bigger one
  of the same group on that creature (66 and 67; 54 alone; as big, the earlier
  entry wins) and puts 0 in `[bp-0Ah]`, which the game's table of cases hasn't.
  A second Strength already replaces the first in the game's add.
- `rainbow_pattern_time` (425B4h, its record's +4/+5: 1d3 made 1 a level) and
  `rainbow_pattern_damage` (585A2h, the start of 4E0:61h, the routine taking hit
  points off for every blow and spell, `rainbow_hurt`): damage over 0 to a
  creature with a Paralyzed (34) entry whose spell (+4) is 50 ends that entry
  through 598:48h (765E2h, the creature and the entry's handle +7: the game's own
  end of an effect, its abilities worked out again), in a frame the overlay
  manager can fix up (`ovr_back`).
- `feeblemind_psionics` (5D5B4h, `or ax,ax / jnz / mov al,0`, `psi_feeble`): in
  the power check (5D59Dh), a user with Feeblemind (19) gets 0 (the check fails:
  the game's message and half the PSP). The INT and WIS of 3 are the game's
  (7B848h, `[bp-4]` set by effect 19, 7B9D8h). Heal's cure: `PROBE_CURE` for
  Heal (202) takes the target's Feeblemind entries out
  (`DROP_EFFECT`, `HEAL_SIGHT`'s loop made a routine: Feeblemind has no timer)
  and sets the handler's `[bp-15h]` bit 1, so 79896h works the abilities out
  again.
- `chill_touch_time` (41FD4h, the record's +4..+8: 1 x 3600 seconds): the game's
  own Weakened 1 (79855h, the handler's tail on a failed save) had the spell's
  time, 0. `HOLD_HD` (7A345h, already the switch's) sends Chill Touch (3) on an
  undead to `CHILL_UNDEAD`: immune (7A1F0h: no damage, no STR), Afraid (17) for
  1d4 x 60 through 598:3Eh (as `TURN_SITE`'s), the caster `CAST_WHO`.
- `cell_adjustment_heal` (795A2h, `push 2 / jmp 79618h`, `cell_heal`): AX 1d4
  (`GAME_DIE`) and back at 79617h's `push ax`. The record's effect −13 (F3h) already
  removes Diseased (78E26h, 763E1h's negative effect); `ACID_ONCE` notes whether
  the target had it (`CELL_CURED`) for the line.
- `biofeedback_least` (79C83h, `sub si,2` in the damage adjustments 79BF9h,
  `bio_site`): 2 off, at least 1 of a blow that did any. The game's own −2 (for
  damage of crushing, edged or pointed kinds, `[bp+12h]` & 38h) was there all
  along; a first BIO_SITE in the hit (58AB7h) took 2 more (seen: 4 off).
- Descriptions: `spelltexts.MANUAL_TEXTS` (Fire Shield 45, Cat's Grace 197) go
  into the Loader's copy of RESOURCE.GFF with the switch (`icons.write_resources`'
  `spells_manual`). The Loader's spell info: `spellbook.MANUAL_LINES` and
  `game.MANUAL_EFFECT_RULES` (`game.effect_rule`); the dice log's: `game.manual_die`,
  the save modifiers (`+2 Fire Shield`, `+1 Blur`), Lower Resistance's figure, the
  hit line's `-2 Biofeedback` (the game's, either way).

Tests: tests/test_manual_group3.py (each site in Unicorn at the game's bytes,
the patches, `ACID_ROUNDS`, `ACID_ONCE`, `GR_SHADOWED`, Heal's cure,
`CHILL_UNDEAD`), test_dicelog's `ManualGroup3Tests`. Verified: [log](../playtest/logs/2026-11-09-group-3.md).

### Nine psionic powers by the book

Always on, both games (`psionicbook.py`, Daaki's choice 2026-12-30; the pages are *The Complete Psionics Handbook*'s).
The code sits in the programs' own bytes: routines of the game's written shorter, and bytes other patches left as NOPs.
`psionicbook.laid_over` makes one patch of two that share bytes, under the older one's name. The sources:
`dos/psionic_static.asm` and `dos/psionic_powers.asm`, for the sequel `dos/rav_psionic_static.asm`,
`rav_psionic_cast.asm` and `rav_psionic_powers.asm`. `test_psionic_book.py` builds them again and compares.

- **Synaptic Static** (p. 91): the user's own score is added to the ability again. The reach is 90 yards, at 12 map units
  to the yard, with -2 past 20 yards and -5 past 50 on the static's score.
- **Energy Containment** (p. 52): the save's d20 is doubled against fire, cold and electricity, for whoever has the power
  alone (all others: [DEX](#fire-cold-and-electricity-dex-instead-of-a-doubled-d20)). Made, no damage; failed, half. Ten rounds, by the
  spell's record (`energy_containment_time`; the book gives no length for its price, the ten are ours).
- **Mind Bar** (p. 88): its 75% also meets Domination and Mass Domination, which the test for powers skipped.
- **Magic resistance** (Player's Handbook, premium, p. 136: "equal to or less than"): the games resisted on a d100 under the
  number, so 75% was 74 in 100. `resist_equal` makes the compare after the roll "jg" (79BEEh, the sequel's 66EF0h), the one place
  each game rolls it.
- **Control Body** (p. 43): -6 to hit for a creature under effect 10 (the sequel's 20) from this power, not from a charm.
- **Life Draining** (p. 52): the user's wounds first, then extra hit points for an hour, 10 at most. The new effect takes the old
  one's place, so its amount holds what was over already. The game's own way gives the amounts of all the target's Extra Hit Points
  after a drain, new ones or not: `drain_adds` asks for it only when this drain gave some. `SHARED_aid_ends` takes them off after the
  hour, as Aid's. Vampiric Touch shares the routine and stays as it was.
- **Graft Weapon** (p. 60): +1 damage after Enlarge.
- **Project Force** (p. 41): the record's save (`project_force_save` and `breath_save_kind`: no kind of Shattered Lands' gave the breath save; the sequel's `project_force_breath`), breath weapon for half.
  The game adds the AC after the save and before the halving. It asked for the AC as from behind, without DEX and shield; `project_force_front`
  asks for it as from the front (79D0Dh, the sequel's 83502h). The dice log holds the save's line back for that AC (`_hold_force`), which
  comes as the next record, so its number is the damage that lands.
- **Ballistic Attack** (p. 42): rolls to hit by the helpers' `th_missiles`, with the
  [spells that do](#spells-roll-to-hit).
- **Inertial Barrier** (p. 46): rolls the attacker's own dice, without pluses, and takes them off missiles, Ballistic
  Attack, fire, acid, gas and some breath, for anyone within 3 yards of its user. The game's effect is Protection from
  Normal Missiles' (28, the sequel's 47), so the effect's spell tells the two apart. `BARRIER_SHOT_RETURN` and
  `BARRIER_BACK` are how the dice log knows its rolls.

Superior Invisibility (15 charges, one a blow) and Detonate stay the game's (Daaki's choice).

### The monsters

(The research: playtest/logs/2026-11-09-group-4-research.md.)

The monster kinds' table (load segment 3E45h, file 43850h, `gamepatch.KINDS_FILE`: a dword of
properties a kind, its resistance class at +A8h, a class's four masks at +D2h and percents at +DAh,
12 bytes a class; `monsters.MonsterTables` reads the running game's). A creature's kind is its
record's +16h (0 people: no hit powers, 7A6BAh, and no special actions, 5A954h/57BACh).

- The Babau (kind 3: bit 24, the corroding touch 186/187) and the Blue Slaad (17: bit 25, disease 184, 1 in 10) are
  the game's. Up to 3.0.1 the mod gave both the manual's "deadly poison" (bit 15: the last natural attack set casts 119,
  the priests' Poison), and one failed save killed at once (Daaki's choice, 2026-12-27; the *Monstrous Manual*'s Blue
  Slaad has the disease too).
- Data: `styr_kind` (38, unused: bit 31, 185 one turn in four, and bit 10; class 11 already), `djinn_kind`
  (39: nothing), `tari_kind` (40: bit 25); `shadow_cold` (class 4's first mask 0139h to 013Dh: cold
  0%) and `greater_shadow_class` (kind 13 class 11, whose 100% rule held the spells' MAGIC bit, to 4).
- `SHADOW_DRAIN` (`shadow_drain`, 7A9ABh in 7A9A7h(target, attacker, bit dword, power), `mov
  si,[bp+8] / mov al,[bp+0Ah]`): for power 172 of kind 15 or 173 of kind 13, 598:3Eh (76442h:
  owner, caster, spell, effect, time dword, amount) adds Weakened (68) of -1 (the ability routine
  adds a Weakened's amount, 7B80Eh: Chill Touch's is -1, 79855h; a 1 raised STR, verified in play) for
  2d4 x 600 seconds
  with the power as its spell, and 5B8:7Fh (7B758h) works the target's abilities out again; AL made
  8 (no kind's bit) so 5C0:20h says no. 76442h always adds an entry (sorted by owner, a new handle),
  so hits add up; the ability routine takes each Weakened's amount off STR, at least 3. An effect of
  a spell 138 or more is a psionic power's upkeep only for a party caster (76883h), so the power as
  the spell is safe on a monster's.
- `TARI_BITE` (`tari_bite`, 7A747h, `cmp ax,1` after the d10 of 538:89h): a Tari's (`[bp-0Eh]` the
  attacker's creature, kind 40) 1 needs a d2 of 1 too (`GAME_DIE`): 1 in 20.
- `DJINN_TURN`: `PROBE_MOVE`'s end (57566h, the turn's movement: DI the combatant, SI its creature),
  a kind 39's first turn in a fight (`DJ_DONE`, the far block's `FAR_DJ`: a bit a
  combatant, every one up to `MAP_COUNT` (`MAP_BIT`), cleared with
  `SWEPT` and `TU_FAILED` at a fight's first round, `ACID_ROUND`) adds Invisible (23, spell 46, 14
  rounds: 4 + its 10 levels) and Mirror Images (25, spell 19, 1d4 + 3 charges: 76442h's negative
  time) to itself.
- The objects (`monsters.MANUAL_MONSTERS`, by name and race, each field only from the game's value):
  the Styr (99) kind 38, THAC0 11 to 7, level 10 to 14; the Djinn (122) kind 39; the Tari (60, 65,
  243) kind 40, THAC0 18 to 17, level 2 to 3, AC 10 to 6, bite sides (sheet +31h) 2 to 3. An RDFF
  record holds the creature at +0Ah and the sheet at +4Eh (`RDFF_CREATURE`, `RDFF_SHEET`).
  `monsters.object_chunks` for the Loader's copy of SEGOBJEX (`icons.write_objects`, with the switch),
  `monsters.mend` for a running game (the dice log's watches, the switch as `spells_manual` reads it:
  each such creature on the map made one way or the other).
- **The wyvern** (160 on the maps, 260 brought in by scripts) is in the same table with `always`: its movement (creature +1Bh) and base
  movement (sheet +28h) 6 to 24, its speed in the air (Monstrous Manual, PDF p. 369), whatever the switch. The Curse Ruins' wyverns are
  copies of 160, made from the Loader's copy (`areaart.modded`), so they have it too. `mend` leaves the party's four places alone: a druid
  in a wyvern's shape has its own number.
- The Look box (`monsters.defences`' `kind` and `manual`): `MANUAL_SPECIAL` for the drain and the
  Tari's disease, `DJINN_NOTE`, and the breath (bit 31, the Animated Statue's too).
- The dice log: `KIND_MANUAL`'s `MN_DRAIN`, `MN_TARI`, `MN_DJINN`.

Not changed: the shadows' "light damage" (the shadow's own 1d4+1), the greater shadow's numbers (the
manual's already), the Djinn's magic resistance (the manual promises none). Tests:
tests/test_group4.py.

### The braxat's acid breath

No creature of the game's has it: it is for one that the mod adds, whose object is given **monster kind 18**
(its record's +16h; "monster kind" in a layout's sheet). `dsloader/acidbreath.py` has the numbers; all of it
is data, always on, and DSCLOG has no part in it.

- Special actions (5A90Fh): on a creature's turn, 1 time in 4, the code goes through 11 bits of its kind's
  properties (file 48F30h: 26, 20, 31, 30, 6, 12, 18, 19, 21, 22, 29) and casts the power of the first it has
  (the 11 bytes after them: 27, 181, 185, 30, 138, 175, 179, 180, 182, 183, 43). Bit 26 (Fireball, power 27)
  is on kind 18 alone, and no object has that kind.
- `braxat_kind`: kind 18's properties 3C000400h made 04000400h: bit 10, which the kinds of its class have, and bit 26.
  Its class stays 11: only +1 weapons hurt it.
- `special_action_acid` (48F3Bh): bit 26's power 193, not 27. Nothing else names power 193: no script, no item's
  record, no psionic list and no compare in the code (39BC2h's 0C1h is in the DOS extender's stubs).
- `acid_breath` (43790h, the record of power 193): the Styr's breath (185) byte for byte, so the cone, the choice
  of a target and the save are the game's, but for acid (+1Ah 40h), 2d10 (+1Dh, +1Eh), the flash on the
  breather (+0Dh, object 8010), the sound (+0Fh 50h, Melf's Acid Arrow's), the splash (+14h, object 8200) and the
  ground picture (+17h 2Bh).
- `acid_breath_picture` (41F16h, entry 2Bh of the 45 at load segment 3C81h, 18 bytes each: spell word, byte,
  object word...): the fire breath's entry (28h) for power 193 and object 8435, which only that record names.
  `acidbreath.chunks` makes 8435 and its picture from the player's own fire burst (object 8208, picture 2179),
  its fire colours (the cycling 240-248 too) made greens that no region changes.
- The target (5A499h-5A72Ch): squares within 2 of the breather's foe, a clear line and range/16 squares (20 / 16 =
  1, so it must stand beside its foe), scored by the hit points of enemies in the area less those of its own
  side; at 0 or less it doesn't breathe, and the turn goes on as if the 1 in 4 had failed.
- The save is petrification/polymorph, as for every breath in the game (kind 4 of the save bits, +1Fh's top
  three). No kind reaches the breath weapon save: 6, its place in the table at DS:1E75h, is "no save" (79AE2h).
  It halves the damage. Acid has no "can be dodged" flag, so no DEX bonus.
- The words: `monsters.PROPERTY_TEXT` bit 26 (the Look box, the editor's list of protections),
  `GameData.spell_name` ("Acid Breath", the dice log and the words over the fight).

Tests: tests/test_acidbreath.py (with `DSUN_SL`, on the game's files).

### The attacks of the Isles' creatures
`dsloader/bookpowers.py`: what the 2nd edition books give the floater, the wall-walker, the desert giant, the silt horrors and the
obsidian golem, each by a monster kind that no creature of the game's has.

| Kind | Who | Properties | What it does |
| --- | --- | --- | --- |
| 28 | wall-walker | the old kind 27's and bit 2 | its first claw paralyses for 1d6 rounds, save against paralysis |
| 29 | floater | bit 3; class 12, 250% from fire | its first tentacle paralyses for 2d6 rounds, the same save |
| 34 | giant | bit 30 | throws a rock for 2d10 one turn in four |
| 36 | red and black silt horror | bit 3 | its bite paralyses for 2d6 rounds, the same save |
| 35 | obsidian golem | kind 23's and bit 8 | smashes its fists one turn in four: 4d8 in a cone, a save against poison halves |

- **One save a round.** A hit's powers come with the first set of natural attacks (7A6BAh), so all of them have a first set of a
  single blow (`islesrules.FLOATER`, `WALL_WALKER`, `RED_HORROR`, `BLACK_HORROR`). At most four floaters stand in one place (Daaki, 2026-12-31).
- **Special actions** (5A90Fh): the routine is written shorter, with both tables inside it, to make room for a twelfth.
  Bit 26 gives the braxat's acid there, bit 30 the rock (it was Hold Person, on no creature) and bit 8 the smash.
- Powers 172 and 173 were the shadows' cold and paralysis, which `SHADOW_DRAIN` replaces. It only reads their numbers.
- The arena's floaters, wall-walkers and giants (`arenafoes.py`) keep their old kinds: they come in numbers there, for young parties.
- `body_of_far` leaves a dead golem of kind 35 as rubble, as it does kind 23.
- **More hit dice than the page**: with the book's numbers a party of level 8 killed the horrors, the mastyrial and the silt
  runners in a round or two and lost next to nothing. As with the braxat, more hit points come from more hit dice and a
  higher CON, with the THAC0, saves and XP of the dice (`islesrules.py`, and the `sheet` and `stats` of the layouts): a
  tentacle of the white horror 4 dice, the red horror 12, the black one 7, a razorwing 6, the mastyrial and the wood golem 14, the dune reaper 8, the runners 4, 5 and 6.
- **Not kept**: the smash's round at -4, fire at four times the damage (the byte holds 255%), and the doppelgangers'
  bite that drains Constitution (no effect of the game's lowers it, and hit points don't follow it in play).

Tests: tests/test_bookpowers.py runs the new routine beside the game's (unicorn, with `DSUN_SL`).
