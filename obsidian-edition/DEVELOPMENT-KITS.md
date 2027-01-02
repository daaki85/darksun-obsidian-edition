# Development: the kits

*Part of the [development notes](DEVELOPMENT.md). How each kit is done: where the patched game calls
DSCLOG and what the Loader reads and writes. The player's page is [Kits](KITS.md).*

## Contents

- [The kits](#the-kits)
- [The kit's byte](#the-kits-byte)
- [Choosing one](#choosing-one)
- [Multiclass kits](#multiclass-kits)
- [Where each effect goes](#where-each-effect-goes)
- [Shapeshift and the druid kits](#shapeshift-and-the-druid-kits)
- [Spell arrows](#spell-arrows)
- [Kits in Wake of the Ravager](#kits-in-wake-of-the-ravager)
- [The people's kits](#the-peoples-kits)
- [How they're checked](#how-theyre-checked)

## The kits

What each kit gives and costs is in [the Kits page](KITS.md). There are three kits for each class, or none (the class as it
is), and a character has one. It is chosen as the character is made, or by a human with none when they change class. The
**Kits** switch on the Options tab (`game.RULE_KITS`, bit 0 of DSCLOG's second rules word, `RULES_HI` at the header's +270)
switches them all off.

No kit is the kit page's first row. A new character has none chosen (`KIT_OPEN`, no row marked) until its kit page is used.
DONE with the kit still open makes it no kit (0) in the party's sheet.

**Spell tables of their own.** The Seeker's and the Justifier's are AD&D's (*The Complete Ranger's Handbook*) to 13th level, and
the mod's own from 14th, for the sequel's higher levels (`kits.SEEKER_SLOTS`, `JUSTIFIER_SLOTS`, the helpers' `seeker_slots`
and `justifier_slots`). Both are in [the Kits page's spell slots](KITS.md#kits-spell-slots). Their spells are cast at the
table's casting level, not the ranger's.

**The Shinobi's spells** are the game's and four new ones: Fogbolt, Reflected Image, Spook and Friends ([new
spells](DEVELOPMENT-CONTENT.md#new-spells-wizard-and-6th-level-priest)). The new ones are known by their bit in the sheet
(`NS_KNOWS`), not the game's byte.

- `SHINOBI_KNOWS` reads either for the level up's offer (`SHINOBI_UNKNOWN`, `PROBE_PICK_LIST`). It counts the new ones as known
  (not offered) while the new spells are off, or, for 199-201, before `SEG_MOVE`.
- `SHINOBI_WIZARD` gives the Shinobi's casting level for the new spells (196-201) as for the game's wizard spells (0-68).

## The kit's byte

A character's kits are in one byte of the sheet, `+43h`, which the games never use (zero in every sheet of 176 looked at; nothing
in DSUN.EXE reads or writes `es:[bx+43h]`). So saves and the roster keep it, as they keep the weapon specs' `+14h` to `+17h`.

| Bits | What they hold |
|---|---|
| 0-5 | Two bits a class place: 0 no kit, 1 to 3 the class's kits |
| 6 (40h, `OWN_BIT`) | A feature of its own of a member of [the ready-made party](DEVELOPMENT-CHARACTERS.md#the-ready-made-party) |
| 7 (80h) | Friends known |
| FFh (`KIT_OPEN`) | None chosen yet, on the creation panel |

`+45h` is the Elementalist's second sphere (`SPHERE2`, [below](#where-each-effect-goes)). The [records'
table](DEVELOPMENT-INTERNALS.md#whats-known-of-the-save-and-records) has both.

## Choosing one

The creation panel's lower window shows the psionic disciplines or the
clerical spheres, each with a button that swaps them (VIEW SPHERES is there,
out of use, for a class with no sphere). The **KIT** page is at the end of that
chain, opened with a **KITS** button where the last window's button was:

| The class (one only) | Where KITS is |
|---|---|
| fighter, gladiator, preserver, psionicist, thief | the disciplines' window (3022, a copy of 3012) |
| cleric, druid, ranger | the spheres' window (3023, a copy of 3013) |

`WP_IDS` (`kitpages.panel_windows`) picks the windows for the classes being made, for the probes that open them
(`PROBE_WP_DISC_WIN`, `PROBE_WP_SPHERE_WIN`, and `PROBE_WP_CLASS` when the classes change).

**The kit page** is a window for each class (3026 to 3033, by the creation screen's class numbers). Its rows are NO KIT (button
`888h`) and the class's three kits (`870h` + 3 × (class − 1) + kit − 1). Its button VIEW PSIONICS (`851h`, `kitpages.KIT_BACK`)
goes back to the disciplines. It is kept at `DS:EA6h`, with the spheres' own routine answering its buttons. So
`PROBE_WP_SPHERE_CLICK` gets its clicks, and `PROBE_WP_SHOWN` lets the game close it when another class is clicked.

**A click on a row.** `KIT_ROW` puts the kit in the creation sheet's `+43h`, and `KIT_MARKS` marks the rows. As with the game's
spheres, the other rows are out of use (greyed) while a kit is chosen. The one chosen, clicked again, is taken back (`KIT_OPEN`),
and all the rows are in use again. NO KIT marked keeps none of them out of use: one click takes a kit in its place.

**Kept with the character.** The game keeps the whole sheet when DONE is pressed, so `+43h` is in the roster's CHAR record (the
sheet at its `+4Eh`). It also keeps the creation sheet from one character to the next, so two things clear the kit:

- the disciplines' window opened other than on the way back to it (`KIT_KEEP`, set by VIEW PSIONICS): a new character, or
  another class;
- the die's new roll, when the classes aren't the ones the panel last saw: `kit_stale` against `wp_classes_seen`, which
  `PROBE_WP_CLASS` sets on a class click and `KIT_ROW` to the classes the kit is chosen for.

**The rows' letters** are carved from the game's own labels, as the weapon pages' are (`kitpages.py`, with a J and a hyphen
drawn).

- The panel's frame comes in to about 95 pixels past the rows' left at the second kit's row, so a row is held to 88
  (`ROW_WIDTH`, its mark's room in). Names too long for that are shortened (`kitpages.SHORT`: CHAMPION, M-BENDER, as the
  game's P-KINESIS).
- Each row's button is a copy of the game's AIR row's, made as wide as its label (`weaponpages.row_button`). At the AIR row's
  33 pixels, a click on the right of a longer name does nothing.

**On the Effects screen** the lower panel (`PROBE_EF_ROWS`) has the kit's line first, `KIT: RAVAGER`, before the weapon specs. The
Characters tab has `Kit: Ravager` (`GameData.kit`). The panel has room for five lines (`EF_LINES`), and there may be more (an
older save's human with three kits and a gladiator's four weapon specs has eight), so it has pages:

- `EF_DRAW` goes over the lines twice (`EF_LINES_OF`, each through `EF_LINE`): first counting them (`EF_COUNT`), then putting
  those of the page on the panel (`EF_PUT`).
- With more than five, a page has four and `MORE: CLICK HERE` in the fifth row. A page that starts with a weapon type has its
  skill's heading again over it (`EF_HEAD`), and a heading that would be a page's last row goes to the next.
- A Shinobi's kit line is followed by its read languages (`RL_LINE_OF`: `READ LANG. 40%` from `READ_LANG`, the Loader's, for the
  member `EF_DRAW` keeps in `EF_MEMBER`). There is none while `EF_WIDE` is set (the header's +307, DSCLOG2's +2079), as it is for
  Dark Sun Recompiled's wide view (`widesheet.py`), whose inventory shows the chance as READ.
- **The next page**: `PROBE_EF_CLICK` (`INT 97h` over `mov si,[bp+8]`, 3 bytes at 7EC9Eh) is in the screen's handler for its
  cells (7EC97h, buttons from 2BCDh; the lower panel's from the 21st). The events are 2 the pointer onto a cell, 40h a button
  down and 20h up again. On 20h over the lower panel with more than a page it asks for the next page (`EF_NEXT`), has the window
  drawn again, and leaves the handler (7EDF5h). Any other drawing shows the first page.
- **The redraw** is done as the handler does it after a cell's label: 118:618h, its far address read from that call in the
  handler, with the window DS:[11A4h]. It draws the background, then the contents (7E620h: the cells and `PROBE_EF_ROWS`).
  7E620h alone leaves the pages' text on top of each other. It is overlay code reached from DSCLOG, so the INT's way back is in
  a frame the overlay manager can patch, as for `PROBE_LV_PICK`.

**When the classes change**, the panel follows. A class click runs `PROBE_WP_CLASS`, which opens the disciplines' window again if it
isn't the one for the class now. KITS pressed for a character with no kit class goes back as VIEW PSIONICS does. A new race or
sex empties the classes, has the panel opened for no class, then puts the default class in without a click: `PROBE_RACE_PANEL`
(`INT 89h` at 63403h, after that call) opens the disciplines' window again for the class put in.

## Multiclass kits

Ten pairs of classes taken at once by one race, and one set of three, have kits of their own, one or two each
(`kitpages.MULTI`). Their groups are numbered on from the classes:

| Group | Race and classes | Group | Race and classes |
|---|---|---|---|
| 9 | Elf cleric/fighter | 15 | Half-giant fighter/psionicist |
| 10 | Half-elf fighter/thief | 16 | Halfling fighter/thief |
| 11 | Half-elf druid/fighter | 17 | Halfling cleric/psionicist |
| 12 | Half-elf cleric/ranger | 18 | Thri-kreen druid/fighter/psionicist (all three) |
| 13 | Dwarf fighter/thief | 19 | Mul druid/fighter |
| 14 | Half-elf fighter/preserver | | |

- **In the sheet**: `MULTI_GROUP` finds the group from the race and classes (`multi_table`, a word of class bits a group;
  `MULTI_FIND` takes in the third class when there is one). `KIT_PLACE` gives such a sheet place 0, so its kit is the kit byte's
  low two bits, and its number is group × 4 + kit, as a class's.
- **On the KIT page**: a window for each group (`KIT_WINDOW` + group − 1: 3034-3044), its rows `MULTI_ROW` (`88Ah`) + 3 ×
  (group − 9) + kit − 1, past KITS's own `889h`. So `WP_CLICK` passes button numbers up to the last group's (`8A8h`) to
  `wp_page_button`. STORE and RECALL are `8B0h` and `8B1h`, past them.

**What the Loader writes to the header** for the kits that go by the sky or by a check:

| Header | What |
|---|---|
| +350 `KIT_OUTDOORS` | A bit for each party member under the open sky (`stealth.daylight`), once a second. Its high bits are [the night's](DEVELOPMENT-CHARACTERS.md#day-and-night-rules) |
| +351 to +354 `KIT_DANCE` | Each member's Battle Dancer's dance, +1, −1 or 0. `dance.py` rolls it (a d20 against DEX − 4, a natural 20 failing: `kits.DANCE_CHECK`) and counts it down |
| +355 `KIT_WILD` | Each Wild Fury's (and Gerakis's) Wild Fighting, rolled by `wild.py` (a d20 against CON − 4, a natural 20 failing: `kits.WILD_CHECK`). Bit N: member N fights wild, with its penalties. Bit N + 4 as well: the check is made, with its gains |

The dance and Wild Fighting are rolled as a fight's first round begins, and end with the fight (`dicelog._kit_tick`). A fight is
over when any of these is so:

- the game's fight flag, seen up since the roll, has been down for `FIGHT_OVER` (2 seconds). The game clears it as a fight ends and
  between the arena's waves. It is also clear as round 1's initiative is rolled, before it was ever up, which doesn't count;
- the game's clock is `FIGHT_GAP` past the last round;
- the clock has gone back (a game loaded).

The next round then rolls again (`_kits_due`), and the log counts the rounds from 1 again and forgets the last fight's monsters'
ACs (`_new_fight`), for the arena's next wave too.

## Where each effect goes

A kit has one number: the creation class × 4 + the kit (`kitpages.KIT_IDS`). A human in an older save may have a kit for each of
its classes, so every rule asks whether the sheet has a given kit awake:

- `KIT_IS` (the kit in AL; `KIT_HAS` counts one asleep too);
- inline, `call kit_is_b` / `db KIT_X` for a sheet at ES:BX, `cr_is` for a creature (AX), `cb_is` for a combatant (`[BP+6]`).

Each leaves the kit's class's place in `KIT_WHERE` for `KIT_LEVEL` and `KIT_CLASS_OF_SHEET`. Rules that several kits touch (AC,
THAC0, slots, saves, to hit and damage, cures) take each kit's part in turn.

Each effect has its twin in `kits.py`, which the Loader and the dice log use (once for each kit in `kitpages.kit_ids`), and
emulated tests hold DSCLOG to it. Below, each effect has the kits that have it, and after "Where:" its place in the game and its
twin:

- **An elf's +1 to hit** with a bow, a long sword or a short sword (a race's, not a kit's, beside the
  Fine Bow's `FINE_HIT`). Where: `ELF_HIT` (`PROBE_ATTACKS`).
- **Damage with a weapon.** Ravager, Brute, Ghetto Fighter (melee: `KIT_MELEE`, by the item type;
  the Ghetto Fighter's a dagger's kind), Battle Dancer and Wilderness Avenger (melee or missile:
  `KIT_EXTRA`, the dance's `KIT_DANCE` byte, or the Avenger's 1 against anything), Arena Champion
  (melee, a shield in a hand: `KIT_CHAMPION`, by `PROT_SCAN` of the attacker's thing, `[BP+18h]`),
  Wild Fury (Wild Fighting passed: +3, melee or missile, `WILD_PASSED`). Where: `PROBE_SPEC_DAMAGE`
  (`KIT_ATTACK_DAMAGE`), and the DAM lines (`PROBE_DAM_LINE`, `PROBE_MISSILE_LINE`, `PROBE_VIEW_DAM`), where
  `LINE_KITS` adds the same parts and `LINE_HALVES` the extra attack, for the character on show.
- **To hit.** Ravager, Brute, Ghetto Fighter (and 1 worse with anything but a dagger), Arena
  Champion, Sentinel (melee without a shield in a hand: −1, `KIT_CHAMPION`), Battle Dancer, Wilderness Avenger, Wild Fury (fighting wild, passed or failed: −3, `WILD_TO_HIT` by
  `KIT_WILD`'s bit N). Where: `PROBE_ATTACKS` (`KIT_TO_HIT`: `KIT_CHAMPION`, `KIT_EXTRA`, and `KIT_MELEE` in
  melee).
- **To hit and damage with no weapon** (claws, a bite, fists). A Ravager, an Arena Champion, a Sentinel, a Battle Dancer, a
  Wilderness Avenger, a Ghetto Fighter and Wild Fighting. The attack routine sends these attacks past the two places above, so
  they need one of their own. Where: `KITS_NATURAL` (from `NIGHT_NATURAL`, at the routine's first attack; in DSCLOG2 a part of
  `NIGHT_NATURAL`), which calls the same routines with `NO_TYPE` in place of the item type left in the frame. A druid's beast
  has its bonuses already (`shapekits.blows`). Wild Fighting's 1 more attack a round isn't given there, since the routine has
  counted the attacks by then.
- **AC.** Ravager (`RAVAGER_AC` by level against the sheet's base AC, `+27h`), Sentinel
  and Arena Champion (a shield in a hand: `PROT_SCAN`), Grove Warden, Battle Dancer (its dance:
  `KIT_DANCE`), Wild Fury (fighting wild, passed or failed: 3 worse, no worse than 10, `KIT_WILD`'s bit N). Where:
  `PROBE_AC` (`INT 62h`, the end of the AC routine: `KIT_AC`).
- **Movement.** Stalker, Rescuer (2 more). Where: `PROBE_MOVE` (`KIT_MOVE`).
- **Spells learnt.** Scholar: one more at each level up (`PROBE_LV_PICK`'s `LV_SCHOLAR`: the game's
  CHOOSE A SPELL once before its own), one more for each level at creation (`KIT_MADE` in
  `PROBE_CR_SPELLS`' count) and on changing class to preserver (`PROBE_DUAL_SPELLS`).
- **Spell slots.** Battle Mage (−1 wizard), Crusader (−1 priest), Seeker and
  Justifier (their priest tables, `SEEKER_SLOTS`, by ranger level, in place of the game's),
  Elementalist (a level behind, `PROBE_SLOT_LEVEL`; but at least 1 at a spell level its own cleric
  level reaches, 2 × the spell level − 1, `PROBE_SLOTS`). Where: `PROBE_SLOTS` (`INT B6h`: the
  end of the game's slot routine, `mov ax,[bp-2]` at DSUN.EXE 5E255h) and `PROBE_SLOT_LEVEL` (`INT
  B5h`: where it takes a class's level, `mov al,es:[bx+24h]` at 5E1F6h);
  `GameData.max_spell_slots` with `kits.slots` and `kits.slot_level`.
- **A power's PSP**, never below 1, but a cost of 0 stays 0 (`kits.psp_cost`). Monsters' powers (5A773h) are left alone.
  - Who: Mind Bender (telepathy 2 less, psychokinesis 2 more), Kineticist (the other way about), Titan Mind (psychometabolism 2 less, telepathy 2
    more), and Wasteland Seer (every power 2 less under the open sky, 1
    more under a roof: a party member's `KIT_OUTDOORS` bit; `PSI_KIT` gives `KIT_SEER_ROOF` for the roof).
  - The disciplines: powers 0-5 are psychokinesis, 6-19 psychometabolism, and 20-33 telepathy, the defence modes among them.
  - The powers' table has 8 bytes a power, at the load segment + 3FB9h: `+1` the cost to use, `+2` to keep up (63h for none), `+5` FEh for a defence
    mode.
  - `PROBE_PSP_USE` (`INT B4h`, 5CBE7h): the routine using a power has its cost in DI, its table's, or worked out for Enhanced Strength and Domination.
  - `PROBE_PSP_TABLE` (`INT B3h`): the table's cost, read in the check whether a power can be used (5CAA3h) and for the half a failed power costs (5CCA2h).
  - `PSP_HOVER` (site `PSP_HOVER_SITE`, 890A1h): the USE screen's line under the pointer, the kit's cost for the character on show.
  - `PROBE_PSP_DEFENCE` (`INT B2h`, 5D820h): a defence mode's cost taken off.
- **A cure's healing.**
  - Healer and Rescuer: +1 a die of Cure Light, Serious and Critical Wounds (spells 71, 112, 127), and 1 more from Cell
    Adjustment (`CELL_PLUS`).
  - Lifebinder: a die more. It is a d8, a d6 for Blood Flow (108), and a d4 for Cell Adjustment (`CELL_SITE`,
    `kits.CELL_MORE`), rolled from the game's rand() seed by `GAME_DIE`.
  - Where: `PROBE_CURE` (`INT B1h` over "nop / push cs" at DSUN.EXE 79619h, in the handler for spells with rules of their own,
    where the healing, pushed with the target, goes to the routine that heals). The caster is its `[BP+8]`, the spell
    `[BP+0Eh]`; the probe pushes CS itself. The Cell Adjustment's jump into 79618h is clear of it.
  - For the dice log, the helper records the die in `KIND_CURE`'s raw word just after adding it to the healing (Cure Wounds and
    Blood Flow, both games). The Loader looks for that entry right after the spell's last die, with the same spell frame, caster
    and spell; without it the line names the extra die alone. The change in hit points can be smaller than the roll when the
    target reaches full health. Cell Adjustment's extra is in the high byte of `MN_CELL`'s last word.
- **A spell's damage.** Wilderness Avenger (+1 a die of Cause Light, Serious, Critical Wounds:
  spells 72, 113, 128). Where: `AV_CAUSE`, from `AREA_DMG` (754ECh, "mov [bp-12h],ax" where the
  routine dealing a spell's damage to the creatures it reaches, 7511Bh, the Cause spells' way too,
  has rolled it, DI the spell; a helpless target's at `[BP-14h]`) and `WALL_DMG` (761A9h, a
  lasting area's, `[BP-8]`): when `CAST_SITE` last saw that spell cast by an Avenger
  (`CAST_WHO`, `CAST_SPELL`), the bonus on the damage and on a helpless target's; the dice log's
  `_harm_bonus`, by the last `KIND_CAST`.
- **Healing spells never known.** Wilderness Avenger (Cure Light, Serious, Critical Wounds, Blood
  Flow; Heal and Water of Life). Where: `AV_HEAL`'s list in `PROBE_EL_KNOW` (`AV_KNOW`: as a
  character is made, the spell its place in the table / 7; a level up marks none) and `AV_GRANT`
  (5E499h, "test es:[bx+19Dh],edx" in the routine giving a priest its spheres' spells, 5E401h, no
  caller found: guarded as `PROBE_EL_GRANT` guards it; a site of `INT 98h`: ZF set for them, so they
  aren't learnt); the 6th-level two in `NS_PRIEST_KNOWS` (no mask for an Avenger). One made with
  2.10.0 or earlier, with them known: `kits.avenger_heals` marks them not known when the save is
  loaded.
- **Harming spells never known.** Healer, Lifebinder (Cause Light, Serious and Critical Wounds, 72,
  113, 128; Cause Disease, 97; Poison, 119; Slay Living, 136: `AV_HARM`, `kits.NO_HARM`; and Harm,
  `NS_PRIEST_KNOWS`). Where: as the Wilderness Avenger's healing spells (`AV_KNOW`, `AV_GRANT`); one
  made with 2.17 or earlier has them taken away by the Loader (`kits.avenger_heals`).
- **Casting level.** Seeker (the ranger level less 5), Justifier (less 9), Shinobi (for its wizard spells, the thief level less
  5). The game works a level out in two places, both with the combatant and the spell as arguments:
  - *The caster level* (81B16h) sets the spell levels a caster may cast, half the caster level rounded up (81664h, which asks for
    spell 0: the USE screen's lists and slots), and weighs a spell against Dispel Magic. It counts a ranger's level 7 less.
    `PROBE_RANGER_CAST` (`INT AFh` over that "sub dx,7", 81B6Ah) makes it the kits' 5 and 9. `PROBE_CAST_LEVEL` (`INT ACh` at its
    end, `mov ax,[bp-2]`, 81C06h) gives a Shinobi its level for a wizard spell.
  - *The effect level* (5E25Ch) is what a spell's duration (76CB3h) and damage dice (76DA2h) take: the best level of the caster's
    classes that cast it, a ranger's whole. `PROBE_SPELL_LEVEL` (`INT A8h` at its end, `mov ax,di`, 5E3D1h) gives the Shinobi its
    own. `PROBE_RANGER_LEVEL` (`INT A6h` over `mov al,es:[bx+24h]`, 5E3B8h, where it takes each class's level) takes the Seeker's
    5 and the Justifier's 9 off its ranger level, and a plain ranger's 7 with the [rangers' casting
    level](DEVELOPMENT-RULES.md#rangers-casting-level) rule.
  - The Loader's: `kits.ranger_cast_drop`, `kits.cast_level`, `kits.spell_class_level`, and `GameData.effect_caster_level`.
- **Wizard spells for a thief.** Shinobi.
  - *Slots*: `PROBE_SLOTS` gives the Seeker's table by its thief level (`kits.slots`).
  - *Spells known* are in the party's table of them (at the load segment + 3800h, from 168h: 8Ah bytes a member, a byte a spell,
    not 0 if known), and the USE screen lists and casts them as any preserver's.
  - *Learning*: a level up as a thief from 6th goes on as a preserver's would (`PROBE_LV_PICK`'s `LV_SHINOBI`) to the routine that
    offers a preserver its spell (620:5Ch, 85560h). That routine goes on only for a preserver, and only if the game's list
    (500:2Ah) has a spell to learn. `PROBE_PICK_ANY` (`INT A7h` over `mov [bp-2],ax / or ax,ax`, 85580h) opens CHOOSE A SPELL
    (85771h) for a Shinobi with one of its spells unknown up to the level it casts.
  - *The page's level*: `PROBE_PICK_LEVEL` (`INT ABh` over `inc al`, 85861h, the preserver level that the highest spell level on
    offer is half of) gives it the highest level it casts with a spell left ([no page is
    empty](DEVELOPMENT-RULES.md#preservers-int)).
  - *The page's list*: `PROBE_PICK_LIST` (`INT AAh` over `mov di,ax`, 8563Fh, after the game fills the list) puts its own unknown
    spells of that level in (`kits.pick_list`). The list is at the segment of the `mov ax,348h` before it, `+7`, a word a spell;
    the character at its `+25Bh`; the page's spell level `DS:[4AECh]`.
  - *A scroll*: see [Preservers' INT](DEVELOPMENT-RULES.md#preservers-int). *Armour*: the game has no armour rule for a single
    class's spells (the multiclass preserver's is the class restrictions'), so it casts in the light armour it may wear.
- **A power's PSP to keep it up.** Mind Bender, Kineticist, Titan Mind, Wasteland Seer (as the cost
  to use it; 63h, none, left alone). Where: `PROBE_PSP_KEEP` (`INT B0h`: the table's `+2` read
  where the round's cost is taken, 5CE49h, the combatant in SI) and `PROBE_PSP_KEEP_DX` (`INT AEh`,
  new: the check whether a power can be kept up, 5CB02h, the combatant in DX). The monsters' cost
  lookups (5D4DAh, 5D4EFh) are left alone.
- **The off hand.** Healer (no weapon), Battle Mage (nothing). Where: `PROBE_CAN_USE`'s
  `KIT_FORBIDS` with `KF_OFF_HAND`: the can-use routine's only caller is the equip routine (6EF52h),
  whose `[BP+8]` is the slot (the item's slot + 4: 7 the right hand, 14 the left, the off hand; 18
  on the backpack), read through the can-use routine's saved BP.
- **Casting though hit.** Battle Mage. Where: a hit's damage marks its creature hit this round (`mov
  byte es:[si+0AFh],1`, 58733h, in the routine taking damage off; cleared at a round's start,
  57621h), and a marked character can't choose a spell on the USE screen (892F3h, 55898h) and has a
  queued one dropped (8991Bh): `PROBE_HIT_ROUND` (`INT ADh`) doesn't mark a Battle Mage.
- **A wizard spell cast a level higher.** Arcanist (its preserver spells' duration and damage, the
  new wizard spells too; not the spell levels it may cast; anybody's sheet, a defiler's too). Where: `PROBE_SPELL_LEVEL`'s `ARC_LEVEL`
  (`kits.arc_level`), as the Spirit Caller's `SKY_LEVEL`.
- **THAC0.** Scholar (1 worse). Swashbuckler, Crusader, Battle Mage, Mind Warrior: a warrior's (21
  less the kit's level, where better) with the kit's chosen weapon spec alone (without weapon
  specialization, its kinds), on the attack: `WAR_HIT` in `PROBE_ATTACKS`, from the creature's
  `+1Fh`. Where (the Scholar's): `PROBE_THAC0` (`INT B7h`: the end of the game's
  THAC0 routine, `mov ax,14h / sub ax,si` at DSUN.EXE 876BBh, which every write of a creature's
  THAC0, `+1Fh`, uses: on making a character, 66CE0h, and at a level up, 86D7Eh and 87A91h).
- **Initiative.** Military Scout (its `KIT_OUTDOORS` bit); Myrmidon (2 less). Where:
  `PROBE_INIT` (`INT B8h`: the round's 20 added at DSUN.EXE 5750Eh). And the Wayfinder (Path-finder: each party member 1 more while a Wayfinder of
  the party is New or Okay, `PATH_UP`, and the Wayfinder's own 2 more, `WAYFINDER_INIT`,
  `kits.WAYFINDER_INITIATIVE`). Where: `PROBE_INIT`; `GameData.path_finder`.
- **To hit with a missile.** Military Scout (a bow, sling or staff sling, its `KIT_OUTDOORS` bit: `kind_of_type`
  14 to 16, not the javelin's or the darts' past them).
  Where: `KIT_TO_HIT` in `PROBE_ATTACKS` (`kits.missile_to_hit`).
- **A hit's poison.** Poisoner (each hand's melee weapon's first hit in a fight).
  - *Which hits*: `POISON_USED` (the header's +1860) has bit N for party member N's main hand and N + 4 for its off hand, cleared by
    the Loader as a fight starts. `NOTE_SHOT`, in `PROBE_ATTACKS`, keeps two more: `KIT_OFF` (+1861), bit N set for a melee attack
    with the weapon in the left hand (its item's +11h 10), and `KIT_SHOT` (+360), bit N set when the last weapon attack was a shot
    or a throw (the attack routine's `[BP+16h]` above 1).
  - *Where*: `PROBE_POISON` (`INT 86h` over the `jmp 7A7C5h` at DSUN.EXE 7A6DDh), in the routine giving a hit's special effects
    (7A539h), where a person who isn't a thri-kreen has none. DI is the attacker, SI the target, `[BP-6]` the attacker's creature,
    `[BP+12h]` the spell or power behind the damage, −1 for a weapon's.
  - *What it does*: for a melee weapon hit only (`KIT_SHOT`'s bit clear) it queues power 176, the monsters' "poison (10 damage)",
    through the routine a monster's poisoned hit uses (790D2h: target, attacker, power, level; the level from 508:2Ah, whose far
    call is at 7A7ACh), then jumps on. The game rolls the save (paralysis/poison/death) and deals the damage.
  - The poison's own damage comes back through this routine with the Poisoner as its attacker, and would poison again, hit after
    hit, without the `[BP+12h]` test.
- **An arrow's plus.** Spellarcher (its spell arrows from a bow: +1 from 5th preserver level, +2 from 9th, `ARROW_PLUS_NOW`; other arrows as they are). Where: `PROBE_ARROW` (`INT
  85h`: `mov es:[0006h],al`, DSUN.EXE 58D27h, in the routine finding a missile weapon's
  ammunition, 58C8Fh, `[BP+0Ch]` the weapon's type): `ES:[6]` is the plus the shot's damage adds
  (58992h) and its +1/+2/+3 damage kinds take where better than the bow's (581C4h). The shooter is
  `WHOSE_TURN`'s combatant; `kits.arrow_plus`. The weapon spec: `KINDS_ALLOWED` gives a Spellarcher
  the bow only, the one weapon spec the window after DONE offers it.
- **The Fine Bow.** Spellarcher (its starting bow, *The Complete Fighter's Handbook*'s fine quality: +1 to hit, not magic).
  - *Given* by `spellarrows.starting_gear` (from `weaponchoice.kit_gear`), once: its bow is renamed Fine Bow (name 173h,
    `game.FINE_BOW_NAME`, DSCLOG's 50th extra name). Arrows go in by the touch spells it knows (`spellarrows.knows`): 24 Chill
    Arrows for Chill Touch, 24 Shocking Arrows for Shocking Grasp, both stacks for both (the first in the quiver), the plain
    arrows taken away. With neither, it has 24 plain ones. The arrows themselves: [Spell arrows](#spell-arrows).
  - *The +1*: `FINE_HIT`, in `PROBE_ATTACKS` after `WAR_HIT`, takes 1 off the attack's THAC0 when the item at `[BP+12h]` is named
    Fine Bow, whatever the rules. `IB_MATERIAL` shows its item box "Hit +1" (both look the name up through `FINE_ITEM`). The
    Loader's THAC0 for each weapon (`game.weapon_hits`) and the dice log's THAC0 line have it as "+1 fine".
  - Bows never break and take no material penalty (their type's flag 80h), so nothing else is needed.
- **A priest spell's level.** Spirit Caller, Wasteland Seer (2 more under the open sky, 1 less under
  a roof, no less than 1). Where: `PROBE_SPELL_LEVEL`'s `SKY_LEVEL` (`kits.sky_level`): the level a
  spell's duration and damage take, not the levels it may cast.
- **Saves.** Myrmidon (charms), Sentinel (spells: 0-137 and the new ones,
  196-211; Wake's 0-234 and 320-341: `SAVE_SPELL`, `kits.cast_spell`). Where:
  `PROBE_RING_SAVE` (the modifier routine's start: `KIT_SAVE`).
- **Thief skills.** Assassin (pick pockets, open locks), Shadowblade, Ghetto Fighter, Wayfinder
  (`KIT_SKILLS`, a signed byte a skill), Military Scout (+10 or −5 by its `KIT_OUTDOORS` bit),
  Swashbuckler (its bad luck: a d26 less 1, 0 to `BAD_LUCK` 25, off each roll, from the game's
  rand() seed, kept in the header's `BAD_LUCK` (+1862) and `BAD_LUCK_WHO` (+1863) for the dice log;
  `kits.bad_luck` for the Loader's own rolls, pickpocket.py and stealth.py; the skills shown,
  `thief_skills_now`, without it). Where: `PROBE_BELT` (the
  thief skill routine's end, the chance a roll is held against: `KIT_SKILL`, no lower than 0).
- **From behind, backstab.** Military Scout (a backstab taken back: `[BP-24h]` cleared, its 2 to hit
  with it), Rescuer (from behind +1, not +2); Assassin (a backstab's multiplier one more, x3 to x6:
  `STAB_TIMES`, `kits.backstab_times`). Where: `PROBE_STEALTH`'s `KIT_REAR` (`kits.backstabs`,
  `kits.rear_to_hit`), after the game's own setting of `[BP-1Ah]` and `[BP-24h]` and the stealth
  rule's; the backstab flag is pushed for the attack after it (DSUN.EXE 5838Ah).
- **Shields.** Shadowblade, Ghetto Fighter, Rescuer. Where: `KIT_FORBIDS` (`kits.forbids`).
- **Light armour only.** Assassin, Shinobi, Shadowblade, Poisoner (awake only: asleep after a change
  of class the limit sleeps with the kit, `KIT_FORBIDS` testing `KIT_AWAKE` first); the Spellarcher no armour, helm or shield at all (`BARE`: bracers, robes and a cloak of protection aren't armour; `kits.BARE_KITS`), and its class's armour left behind at creation (`weaponchoice.kit_gear`). Where:
  `KIT_LIGHT` (`kits.LIGHT_KITS`).
- **Hiding, moving silently.** Stalker, Assassin and Military Scout (not halved in daylight:
  `kits.not_halved_by_sun`), Wilderness Avenger (a ranger's, 5 a level of its best class),
  Shadowblade (hides with an enemy beside it). Where: the stealth rule's rolls (`stealth.py`,
  `GameData.ranger_skill_parts`).
- **The two-weapon penalty.** Twin-blade, Battle Dancer (in light armour: `HEAVY_WORN`); Justifier
  (in any armour); Ghetto Fighter (2 less in each hand). Where: `PROBE_TWO`; `RG_TWO`.
- **A half-giant Brute's two greatweapons.** A great axe or a two-handed sword in each hand, the left one not metal
  (`kits.brute_pair`).
  - *Why that pair*: the second weapon is the lighter (*Player's Handbook* p. 127), and a weapon of your size fits one hand (*Combat &
    Tactics* pp. 49-50). Bone ones weigh less than metal, obsidian ones the same, so the rule goes by the material.
  - *Allowed*: the inventory refuses two melee weapons over 3 lb each. Its last weight compare (`heavy_other`: SL 6F3A1h, Wake
    779E0h) goes to `VEC_TWO_HANDED` too, which knows it by the jump after it and answers "not heavy" for `BRUTE_PAIR`. Wake's first
    great axe and two-handed swords (types 51, 101, 35) weigh 2 lb or less and pass the weight test, so there the new weapon's
    two-handed test refuses a pair `BRUTE_PAIR` doesn't allow.
  - *Its numbers*: the kit keeps a Brute to two-handed weapons, so a melee weapon in each hand is always this pair. `KIT_MELEE` then
    gives no +2 (`BOTH_ARMED`), and `PROBE_TWO` takes 3 more after DEX (`BRUTE_TWO`).
  - EDIT needs nothing: both games offer it only for a new character and give a whole new starting set at DONE.
- **Gear forbidden or allowed**, whatever the class restrictions.
  - *Forbidden* (`KIT_FORBIDS` in `PROBE_CAN_USE` and `KINDS_ALLOWED`; `restrict.kit_forbids`, `kits.forbids`):

    | Kit | What it may not use |
    |---|---|
    | Ravager | A shield, a missile or thrown weapon, armour that isn't light |
    | Twin-blade | A shield; a two-handed weapon, but for the cahulaks (`game.CAHULAKS_TYPES`) and a half-giant's |
    | Brute | A one-handed melee weapon, the cahulaks, and a shield unless a half-giant's |
    | Stalker | Armour that isn't light |
    | Lifebinder | A weapon that isn't blunt (`kits.BLUNT`) |
    | Shinobi | A shield, armour that isn't light, a weapon not of `SHINOBI_KINDS` |
    | Battle Dancer | A shield, a weapon not of `DANCER_KINDS` (the long sword and the bow; `kit_dancer`) |
    | Shadowblade, Ghetto Fighter, Rescuer | A shield |
    | Seeker, Grove Warden | A weapon their sphere doesn't allow a cleric, the bow too |

  - *The sphere's weapons*: `SPHERE_ALLOWS` with `CU_*` set from the item type, `KF_SPHERE` the kit's class less 1, mod 4. A Seeker may
    use any bow from 9th level (`proficiencies.SEEKER_BOW`), but never has the ranger's bow expertise: `SPEC_OF_SHEET`'s `.rbow` path
    passes it over (`specialize._skill`).
  - *At creation*, a missile weapon the kit forbids goes into the backpack (`weaponchoice.kit_gear`: a fire Seeker's bow). For an EXIT
    on the weapon window, `weaponchoice.kinds_for` makes a Ghetto Fighter's or Poisoner's spec the dagger and a Battle Dancer's the
    long sword, if allowed (`kits.default_kind`). `weaponchoice._ghetto_dagger` puts a dagger in a Ghetto Fighter's hand.
  - *Allowed past the class* (`KIT_ALLOWS` in `PROBE_CAN_USE` and `KINDS_ALLOWED`; `kits.allows`, `restrict.kit_allows`): a Battle
    Mage its chosen weapon type's weapons and light armour, a Battle Dancer long swords and bows, whatever its cleric's sphere. An item
    the game's class mask refuses is let through (AX 1), and the class restrictions pass it. `KIT_FORBIDS` still holds (nothing in a
    Battle Mage's off hand). The game has no armour rule for a single class's spells, so a Battle Mage casts in that armour.
- **Weapon specs and skill.** Where: `SPEC_OF_SHEET` (`specialize.skill`), `KIT_FORBIDS`, `KINDS_ALLOWED`
  (`restrict.allowed_kinds`) and `LV_DUE`.

  | Kit | Its weapon specs |
  |---|---|
  | Justifier | Expertise with its chosen weapon type becomes specialization (`SPEC_EXPERT` made `SPEC_SPECIAL`). The bow, not chosen, stays every ranger's expertise (`.rbow` jumps past it) |
  | Myrmidon | Two, both to grand mastery. The first is any but the polearm, the second the polearm (`MYRM_POLEARM` at DONE, after the weapon window, as the game writes the roster's copy then; `weaponchoice.kinds_for`, `kits.POLEARM`) |
  | Battle Mage | One of its own types, whatever its class (`KIT_BM_KINDS`): expertise. So DONE's weapon window asks it as it asks a warrior |
  | Crusader, Mind Warrior | One of its class's melee kinds (`KIT_MELEE_KINDS`). A thri-kreen Mind Warrior may take the chatkcha too (`KIT_KREEN_KINDS`, the race byte +18h, `kits.KREEN_WARRIOR_KINDS`) |
  | Spellarcher | The bow only |
  | Poisoner | The dagger or the short sword (`KIT_POISON_KINDS`) |
  | Brute | No missile spec |

- **Attacks a round.** Wild Fury (its check made: 1 more in melee, `WILD_HALVES`, in `PROBE_ATTACKS` before the off hand's cap; not
  on the DAM lines); Battle Mage (its chosen weapon type: expertise, 3/2, and 2 from 7th preserver level); Crusader and Mind Warrior
  (the chosen weapon spec's expertise). Where: `EXPERT_HALVES`, where `PROBE_ATTACKS`, `PROBE_DAM_LINE` and `PROBE_VIEW_DAM` leave a
  non-warrior's (2 halves or fewer) alone; `specialize.expert_attacks`. Verified:
  [log](../playtest/logs/2026-11-15-kit-rebalance-checks.md).
- **Hit die.** Battle Mage (d6), Arcanist (d3). Where: a level's die: `PROBE_HIT_DIE` (`INT A5h`,
  new: `mov al,es:[bx+0]`, 87308h, the die read from the class's hit point group in the routine
  rolling a level's hit points, 87250h, which both a level up and the creation screen call; `[BP-4]`
  the sheet). The creation screen's range (the least and most hit points it allows, `DS:[4998h]` and
  `[4996h]`, worked out with the rolls by 655D6h): `PROBE_CR_DIE` (`INT A3h`: `mov
  al,es:[bx+14Ah]`, 65677h, the die from its table by creation class). `kits.hit_die`.
- **Power picks.** Mind Warrior: 1 at every level up, where the game gives a psionicist 1, and 1 more at 4th and at each odd level
  (`kits.power_picks`), and fewer at creation, by 1 for each level up to the starting one that gives others 2 (`kits.mind_fewer`:
  1 at 3rd, 4 at 7th). The kit counts asleep too (`MIND_WARRIOR`, shared by both helpers).
  - *At a level up, and after DUAL*: the psionicists' pop-up (85EECh; 93B62h in the sequel) counts the picks from the level.
    `PROBE_PK_COUNT` hands it level 2, one pick. The sequel's `PSI_COUNT` (site 95) comes after the count and writes 1 over it.
  - *At creation*: `PSI_ASK` takes `MIND_FEWER` (1; 4 in the sequel) off `PSI_DUE`. EXIT gives the first of the game's own list. Dark Sun
    Recompiled's wide board counts the same itself (`power_due` in `runtime/wide_creation.c`).
- **Max PSP.** No kit changes it. Up to 3.0.8 a Mind Warrior had a fifth fewer. The level-up check raises the sheet's most
  when the sum is higher, so an older save's Mind Warrior gets the fifth back once, at the party's next XP or level.
  - *At a level up*: `PROBE_MAX_PSP` (`INT A4h` over `les bx,[bp-8]`, 8748Fh, the sum in SI before it goes in the sheet), in the routine
    at 873B2h, which the level-up check runs for every party member, and a game's start too.
  - `PSP_SCORES` puts the game's CON, INT and WIS bonuses right, for everyone. The game reads WIS through `DS:11A0h`, the
    creation screen's record, so it takes whatever byte that memory holds, as a signed number. And its tables, 8 scores long in the
    overlay's segment (which its `mov dx,seg` at 873F8h holds), are read past their ends.

**The rolls made again when a kit is chosen.** The creation screen rolls the hit points and works out the PSP when a class is clicked,
before a kit can be chosen. So choosing or taking back a Battle Mage or Arcanist on the KIT page (`KIT_ROW`) has
`KIT_REROLL` do it again:

1. It calls the game's own routines: 655D6h with its roll flag, then 65B39h, through the creation overlay's stub 422Eh, entries 66h
   and 6Bh. 655D6h copies the sheet being made to the party's sheet (66AC4h) before its rolls, so the kit byte goes with it. A kit
   left from the classes before a click on a class is cleared first (`KIT_STALE`), so that the class's own die is rolled.
   (`PROBE_WP_CLASS` clears it only after the click's rolls.)
2. It keeps the hit points in the range and puts both numbers on the creature.
3. It shows them again (64C6Bh and 64CEDh, through the panel's own stub), after A0:30C3h puts the numbers' backdrop back. That
   routine's far address and the backdrop words' segment are read from the panel overlay's code (`WP_HARVEST`). The backdrop takes the
   THAC0 and the age beside them too, so both are drawn again after it (SL's `KIT_REDRAW`; in the sequel `KIT_ROW` through
   `CR_THAC0_DRAW`).

It runs at the end of the sphere click probe, once its way back is set, so that the overlay manager can fix up the frame if loading the
other overlay moves the panel's.

### Spheres, changing class and starting gear

| Effect | Kits | Probe |
|---|---|---|
| Priest spells known | Elementalist, Healer | `PROBE_EL_KNOW`, `PROBE_EL_GRANT` |
| A kit asleep after dual-classing | every kit | `KIT_PLACE`, `KIT_AT`, `KIT_AWAKE` |
| Classes barred to a dual-classing human | the 13 of `kits.DUAL_BANS` | `PROBE_DUAL_BAN`, `DUAL_SPHERES`, `PROBE_SPHERE` |
| A kit for a dual-classing human's new class | every kit | `PROBE_DUAL_KIT` |
| Sound numbers on the sheet | every character | `PROBE_SOUND_42`, `PROBE_SOUND_44` |
| Starting gear fitted to the kit | those below | `weaponchoice.kit_gear`, `spellarrows.starting_gear` |
| Caster level, a spell's level | Elementalist, Healer | `PROBE_EL_CAST`, `PROBE_EL_LEVEL` |
| Weapons | Elementalist | `CLASS_FORBIDS`, `KINDS_ALLOWED` |
| Choosing it | Elementalist, Healer | `EL_CLICK`, `PROBE_WP_CLASS`, `KIT_ROW` |

A new preserver's spells, on changing class and at creation, are in [Preservers' first
spells](DEVELOPMENT-CHARACTERS.md#preservers-first-spells).

**Masks.** The Elementalist's second sphere is the sheet's `+45h` (`SPHERE2`: 0 none, else the sphere + 1). The game gives each class a
mask (load + 3800h, `+118h`, a dword a class: 1 wizard, 2 priest, then a bit a class, 4 the air cleric to 20h the water cleric) and
each spell one (load + 3FB9h, `+19Dh`, 7 bytes a spell). A class casts the spells whose masks meet its.

How each of these is done:

- **Priest spells known.** Elementalist (its second sphere's too), Healer (the cosmos's: the spells every druid has, by its element's
  druid's bit, `HEALER_COSMOS`). A Healer from 2.5.0 or earlier has them marked by the Loader (`kits.cosmos_spells`: the low four bits
  of its byte in the known table at `DS:132Ah` set to 1, as the game's loop does).
  - *Where*: the loops that mark each priest spell (45h-89h) known or not for a party member by the class's bit, on making a character
    (66F89h) and when a human changes class (86E1Eh, in the DUAL routine at 86C80h). A level up marks none, as a priest knows its
    spheres' spells of every level from the start.
  - `PROBE_EL_KNOW` (`INT 9Eh` over `test dword es:[bx+19Dh],eax`, 66FC9h and 86E56h; its flags back to the JZ with `RETF 2`) adds the
    second sphere's cleric bit. For a Healer whose cleric's bit it is, it adds its element's druid's (2 << (class + 4)): a water druid's
    spells are a water cleric's and the cosmos's.
  - `PROBE_EL_GRANT` (`INT A1h` over `xor si,si`, 5E489h) adds them to the mask of the routine giving a priest its spheres' spells
    (5E401h, no caller found).
- **A kit asleep after dual-classing.** Every kit. The routine that changes a human's class (86C80h; DUAL on a portrait's menu opens its
  window, 70EF1h and 86B3Fh, for a human of 2nd level or more, 3rd with `RULE_HI_DUAL`) moves the classes down and puts the new one first.
  - *The places*: the kit byte's lowest two bits are the first class's, and each class taken after it has the next two. So a kit stays
    with its class however the classes move. `KIT_PLACE` gives the oldest class's place (0 for one class; 1 or 2 for a human; 0 for a
    multiclass group's, none for another multiclass), and `KIT_AT` the kit of the class at a place.
  - *Asleep*: `KIT_AWAKE` holds a kit asleep until the level at `+24h` passes its class's, as the game counts earlier classes. The class
    the character has now is always awake. `KIT_IS` finds a kit only while awake, `KIT_HAS` either way.
  - *`KIT_OPEN`* (0FFh, on the creation panel) is no kit. But on a human with three classes, such as one of the sequel's ready-made
    party, it is a legal byte: kits 3/3/3 with `OWN_BIT` and Friends. So `KIT_OPEN_AT` (`game.kit_open`) reads 0FFh as open only on any
    other sheet. No sheet of one class or two could hold 0FFh as kits.
  - *The kit's level and class*: `KIT_LEVEL` gives the level its effects go by (Ravager and Grove Warden AC, the warrior THAC0, the
    Seeker's and Justifier's slots, the Shinobi's casting and spell picks, the Battle Mage's 7th-level expertise), and
    `KIT_CLASS_OF_SHEET` its class (a Seeker's sphere, an Elementalist's cleric).
  - *Special cases*: `PROBE_SLOT_LEVEL` puts an Elementalist's slots behind for its own class's place only. `PROBE_HIT_DIE` gives a kit's
    die only for one class (a human who changed class rolls for its new one). `SPEC_OF_SHEET` treats a dual-classed Battle Mage's weapon spec as the
    kit's (none asleep, expertise awake), not a new warrior class's.
  - *On the Effects screen*, a `KIT:` line for each kit, the oldest class's first, ` (ASLEEP)` after one asleep (`KIT_OF_SHEET` with
    `KIT_SHORT`'s shorter names, `KIT_LINE_ASLEEP`). Its pages: [Choosing one](#choosing-one).
  - *The Loader's*: `kitpages.kit_place`, `kit_at`, `kit_awake`, `kits_of`, `kit_ids`, `kit_level`, `kit_class_of`.
- **Classes barred to a dual-classing human.** `DUAL_BANS` has a kit's number, then a dword of class bits (`kits.DUAL_BANS`):

  | Kit | Barred | Why |
  |---|---|---|
  | Seeker, Justifier | Cleric | Their own slot tables replace the whole count for priest spells |
  | Shinobi | Preserver | The same, for wizard spells |
  | Swashbuckler, Crusader, Battle Mage, Mind Warrior | Fighter, gladiator, ranger | The warrior class has a warrior's THAC0 already |
  | Arena Champion, Sentinel | Druid, preserver | The kit needs a shield, and the class can hold none |
  | Brute | Psionicist, air cleric | No two-handed melee weapon it may use, the cahulaks not one for it |
  | Stalker | Thief | Its hiding would be on a thief's own |
  | Grove Warden | Gladiator | Its AC would be on a gladiator's own |
  | Healer | Rangers of air, earth and fire | Water's sphere only |

  The game already keeps a priest from the other priest class, and a ranger, who must be good, from the druid, who must be neutral.
  - *Where*: the DUAL window (866C7h) asks of each class (SI, 1-17) whether member `[BP+6]` may change to it (86E94h: AX 1 if so; human,
    prime requisites) and greys the rows answered no. `PROBE_DUAL_BAN` (`INT 9Dh` over the `or ax,ax` after the call, 866FFh; its flags
    back to the JZ with `RETF 2`) answers no for a class one of its kits bars (each `KIT_AT`, asleep too; `KIT_BANS`).
  - *A row with elements* (cleric, druid or ranger) stays open while any of its four classes is allowed. The element is then picked on
    the game's three-choice menu (86BBBh): its title the air row, DS:30A5h, then earth, fire and water, AX 0 to 3 added to the row's
    first class. The game makes any answer but 1-3 (the title, or the menu closed) the air class, and changes the member at once.
  - *For a Healer* `DUAL_SPHERES`, called by `PROBE_DUAL_BAN`, makes that menu WATER ONLY, no other row. `PROBE_SPHERE` (`INT FFh` over the
    `cmp ax,1` after it, 86BC3h) makes its answer water.
  - *For a class a kit bars there* (a Brute's air cleric, its cleric row open for earth, fire and water), `PROBE_SPHERE`'s
    `SPHERE_BARRED` sends it to the window's close after a change (86B68h) with no change made. So closing the menu cancels. (The member is
    read from 348h:25Bh, the segment from the code after the return.)
  - Checked in the game: a water-cleric Healer to ranger became a water ranger; a fire ranger to water cleric had no Healer on the KIT menu.
- **Sound numbers on the sheet.** Every character. Where: the game reads a word at sheet `+42h`
  (78FDAh, `mov dx,[es:bx+42h]`: a sound to play, 4 if 0) and at `+44h` (81DE3h, `mov
  ax,[es:bx+44h]`: played if not 0), and the kit byte (`+43h`) and second sphere (`+45h`) are their
  high bytes, 0 in every one of the game's sheets: `PROBE_SOUND_42` and `PROBE_SOUND_44` (`INT 9Bh`,
  `INT 9Ah`, 4 bytes each) read the low byte alone (`movzx`).
- **A kit for a dual-classing human's new class.** For a human with none yet: `DK_ASK` asks none of one whose kit byte has a place's bits
  (`KIT_PLACES_BITS`) and isn't `KIT_OPEN`. `OWN_BIT` alone isn't a kit.
  - *Where*: `PROBE_DUAL_KIT` (`INT 99h` over `cmp word [bp+8],0Ch`, 4 bytes at 86D90h, the compare done after, its flags back with
    `RETF 2`), in the routine that changes a human's class (86C80h), once the classes have moved down and the new one (`[BP+8]`) is first.
  - *The menu* is the game's three-choice one, which the DUAL window asks a cleric's sphere on (4D0:25h, overlay 54D90h: its stub 41B4h,
    `DK_STUB` from DS; arguments x, y, a far title, 1, three far rows). It returns the row clicked, 1-3, else 0, and leaves an empty row
    out. Its title is `KIT: NONE`, its rows the new class's kits (`KIT_NAME_PTR` into `KIT_NAMES`).
  - *A kit barred* has an empty row (`DK_BANNED`, `kits.dual_kit_banned`): its `DUAL_BANS` hold one of the other classes, or it and one
    of their kits are a `KIT_PAIRS` pair.
  - *The kit taken* goes in the kit byte's bits for place 0 (`KIT_PLACE` × 2 up). An Elementalist's second sphere is asked on the menu
    again (`DK_SECOND`: the three spheres not the cleric's), before the routine marks the spheres' spells known.
  - *Then*, with weapon specialization, `LV_CHECK` asks the weapon specs, through the psionicists' pop-up (620:57h: `PICK_STUB`'s entry 57h).
  - The menu is another overlay, so the INT's way back is put in a stack frame the overlay manager walks and patches (`push cs / push ip /
    push bp / mov bp,sp`, as `PROBE_LV_PICK`), and read back from it after.
- **Starting gear fitted to the kit.** The game gives a new character its class's gear when DONE is clicked ([Kits](KITS.md) has each
  class's). Then the dice log's `weaponchoice.kit_gear` (after `finish_new`, New characters only) changes it:

  | Kit | The change |
  |---|---|
  | Ravager, Brute, Shinobi, Seeker | A forbidden item in a hand replaced |
  | Shadowblade, Rescuer | The shield left behind |
  | Ghetto Fighter | The shield left behind, a dagger in hand (`_ghetto_dagger`) |
  | Arena Champion | A shield (the game's starting one, `SHIELD`: type 4, name 05h, picture FC04h, price 10) |
  | Poisoner | One of its weapon spec in each hand, the dagger or the short sword (`_poisoner_daggers`) |
  | Battle Mage, Crusader, Mind Warrior | Their weapon spec's weapon (`_spec_in_hand`; a Battle Mage's quarterstaff made one, `start_weapon`) |
  | Battle Dancer | A second long sword in the left hand in place of the shield (`_kit_second_weapon`), and a bow and arrows with fuller starting gear (`startgear.py`) |
  | Myrmidon | Its second weapon spec's weapon, the polearm, in the backpack |
  | Spellarcher | Armour, helm and shield left behind; a Fine Bow and arrows by its picks ([the Fine Bow](#where-each-effect-goes)) |

  *A hand's item that `restrict.kit_forbids` forbids* (the off hand as such): a weapon in the right hand becomes a plain one
  (`plain_weapon`) of the first kind it may use and the kit allows. The character's chosen kinds are tried first, then `REPLACE_ORDER`
  (the long sword, short sword, axe, mace, great axe, gythka, polearm), then any. A two-handed one sends the off hand's item to the backpack
  (`_shield_off`). A shield is taken away (`ring.unlink`: out of its list, its record back on the game's free list), or goes to the
  backpack if it can't be, as anything else does. Each change leaves nothing to change again.
- **Caster level, a spell's level.** Elementalist, Healer. Where: the caster level routine (81B16h:
  the spell levels it casts, Dispel Magic) and the effect level routine (5E25Ch: durations and
  damage) count a class whose mask meets the spell's: `PROBE_EL_CAST` (`INT A0h`: `mov
  edx,es:[si+19Dh]`, 81B42h) and `PROBE_EL_LEVEL` (`INT 9Fh`: `mov ebx,es:[bx+19Dh]`, 5E375h)
  give a spell of its second sphere its own cleric's bit too, and a Healer a spell of its element's
  druid (`HEALER_COSMOS`); `kits.spell_spheres`, `GameData.effect_caster_level`.
- **Weapons.** Elementalist (its second sphere's as well as its own). Where: `CLASS_FORBIDS`'s
  cleric spheres (`EL_SECOND`), and `KINDS_ALLOWED` through it; `restrict.elementalist_sphere`.
- **Choosing it.** Elementalist, Healer, on the creation panel's spheres (the game's, drawn from a mask by 63FEEh, `DS:4982h` its own
  sphere's row).
  - *Elementalist*: `WP_CLICK` sends a click on a sphere's row to `EL_CLICK`, which takes or takes back the second (the game's mask left
    alone) and has `EL_MARKS` draw both marked and every row in use. `PROBE_WP_CLASS` (after every click) draws them so again over the
    game's own drawing (`EL_REMARK`).
  - *Healer*: its row on the KIT page is greyed and does nothing unless the sphere marked is water (`HEALER_BARRED`: `WP_SPHERE_MASK` 10h,
    as the page is opened from the spheres; `KIT_MARKS`, `KIT_ROW`). While one is taken, a click on a sphere's row takes it back
    (`EL_CLICK`: the sheet's kit byte `KIT_OPEN`, the click the game's). After DUAL, `DK_BANNED` leaves it off the menu for a cleric not of
    water (`kits.dual_kit_banned`).

The pairs `KIT_PAIRS` bars matter only to older saves' characters, as a character has one kit now (up to 2.17 a human could take one for
each class):

| Kit | Can't go with | Why |
|---|---|---|
| Arena Champion, Sentinel | Shinobi, Twin-blade, Ravager | one needs a shield, the other forbids it (the Ravager's AC too) |
| Twin-blade | Healer | two weapons, and an off hand free of them |
| Brute | Shinobi, Lifebinder | a two-handed weapon, and weapons that can't be one |
| Ravager | Grove Warden | each has an AC of its own that betters with level: one on top of the other would stack |
| Swashbuckler, Crusader, Battle Mage, Mind Warrior | each other | each gives a warrior's THAC0: two would be one wasted |

A new kit also needs its Python side: the Characters tab and the in-game THAC0 and saves (`game.py`), the dice log's lines, and tests that
hold DSCLOG's code (emulated) to the Python.

## Shapeshift and the druid kits

`shapekits.py` has what is Shapeshift's own, as functions of a sheet's kits that count (`kitpages.kit_ids`), with
`tests/test_shapekits.py`: the form by druid level (`form`, `druid_level`), the day's changes (`changes_a_day`, asked
as a change is made, by the sky over it, so a Wasteland Seer with two made under a roof has two more outside), the
Grove Warden's roof (`may_change`), the Shapeshifter's free change and its save from the 4th (`free_change`, `sticks`),
the healing (`heal_percent`, `healed`: a share of the hit points lost, rounded down) and the Lifebinder's -1 damage
(`LIFEBINDER_DAMAGE`). A Grove Warden's AC, a Wilderness Avenger's +1 and a Wild Fury's Wild Fighting are the kits' own
code, as for the druid itself.

The Shapeshifter has the number of an older kit, the Wanderer (`KIT_SHAPESHIFTER`, 11: a druid's kit byte 3), since a class's two bits have
no fourth kit. So a Wanderer in an older save, the roster or a party taken to the sequel becomes a Shapeshifter, with nothing in its
sheet to tell it from one made new.

### How a druid becomes a beast

`shapeshift.py`, with the helpers' `SHAPESHIFT` section (`shared_routines.inc`) and `tests/test_shapeshift.py`. The
player's rules are in [the player's guide](CHARACTERS.md#shapeshift).

**The change.** The Loader writes the beast's numbers over the druid's in the game's own records (`Shape._written`):
the map thing's picture, animation script and stance, the hands' and worn items' lists, STR and DEX, AC and movement,
the three natural attacks, and the monster kind that carries the poison (Wake of the Ravager: the power a natural attack casts,
`shape_poison`). What stood there goes first into the druid's row of `SHAPE_ROWS`, in the helper's tail, as pieces: an address, a length, the bytes.
The game is held still meanwhile (`itemgate.hold`).

**The way back** is the helper's (`SHAPE_UNDO`), so the druid is itself again even if the Loader is gone:

| When | Where |
|---|---|
| the druid falls | `SHAPE_FALL`, from `DEAD_LISTED`, before its body is drawn |
| the fight ends | `SHAPE_OVER` (572ADh; Wake 5B0ADh), before effects end and anything is saved |
| the party leaves the area by a script in the fight | `shape_leave` (6948Fh; Wake 70F6Ah), the same site, before the game numbers its items anew |
| a saved game is loaded in the fight | `SHAPE_TICK`: the thing's picture is no longer the beast's, so the row is dropped and nothing put back |

**The button** is `PP_PUT`'s kinds 6 and 7, icons 3053 and 3054 (`druidicons.py`), its name the row's first bytes: the Loader writes
the changes left there. A click goes to the Loader as a spell arrow's does (`SHAPE_BY`), and it answers
`REFUSED`, `MADE`, `TURN_OVER` or `AGAIN`.

**Spell weapons.** Shillelagh and its like put an item in the hand and remember what was there, and only the game's own
routine puts that back. The Loader answers `AGAIN`, the helper ends those effects through the game (`SHAPE_DISARM`,
`SHAPE_BLADES`) and asks again.

**What a beast can't do** is stopped where the game asks whether a member was hit this round, or is awake
(`shape_hit_use`, `shape_hit_bar`, `shape_item`, `shape_put`), with the words `BEASTS CAN'T`. Computer Control asks none of these:
its choice of a spell is passed by at `own_spells_near` (57AD5h, `CT_NEAR_NONE`; Wake 5BE32h). It uses no powers of a party member's
(5A78Bh; Wake 5F418h), and a beast has no items on. A thri-kreen's paralysing
bite is left out by `shape_kreen`, and Turn Undead by `PP_SHOW`.

**STR and DEX.** The beast's are 12, so they neither help nor hurt. The game works the scores out again from the sheet as
any effect starts or ends, so the sheet has the 12 too. As the druid turns back its scores are its own sheet's and what the beast has above 12 then
(`SHAPE_UNDO`), so a spell cast on the beast stays and one that ended meanwhile is gone.

What the druid wears gives STR or DEX to the druid alone: `SHAPE_TICK` has the game work the member's scores out again after each change (`SHAPE_SEEN`).

**The turn.** The game's handler of the Turn Undead button ends the turn itself as a fight is on. `PP_TURN` (895D8h; Wake 97661h) answers that
none is for a button of ours, so only a change that takes the turn ends it (`TURN_OVER`).
No turn ends with an aim up: one left from a power chosen first (Escape doesn't drop it) goes with the change, as the game drops it for a power
without a target (893F2h, both the pointer's mode and the one the screen puts back; Wake 9748Eh).

**The gear.** The worn and held lists are empty, so nothing is found there to destroy. The pack's stays, and Detonate looks there too: `SHAPE_BLAST` (7AB0Bh; Wake 7CF70h) has it find nothing.

**The kits.** What a kit adds to hit, damage and attacks the Loader writes into the beast's THAC0 and attacks (the helpers leave a beast
out: `KITS_NATURAL`) (`shapekits.blows`), and the dice log takes it out again to name it.

**The kinds.** Shattered Lands' monster kinds bring more than poison, so the druid gets two that no creature has, made for it: kind 2, the
wyvern's deadly sting without what lets spells on the ground pass a flier by (`wyvern_shape`), and kind 10, the mastyrial's sting and its class, which takes nothing from
crushing weapons (`mastyrial_shape`). The game's mastyrials heal 3 HP twice a round; the druid's heals once, in both games (`Shape._mend`). In Wake
resistance class 8, which no creature has, is made the crushing one (`mastyrial_class`), which no weapon's magic beats (`resist_class_magic`). The game counts claws, bites and fists as crushing too: `NS_FIST` (Wake `KREEN_CLAWS`) has them cut
where a druid's beast strikes or is struck.

**The turn waits.** Changing and changing back end the druid's turn only once they have been seen (`SHAPE_PLAY`): the helper draws the game's
frames (its own "so many frames", Shattered Lands' 8256Bh, Wake 8F39Eh) while the druid's figure has a picture of the change (`SHAPE_ANIMATIONS`, 80
numbers from 8610) or its new one isn't loaded, 4 seconds at most. The game runs only the figures in its own 4:3 part of a wide view, so with the
turn over at once the druid stood undrawn until the view came back to it.

**The change seen** (`shapeanim.py`, `shape-change.zip`). Twelve frames there and twelve back, about 0.1 seconds each, one picture for each druid's
figure and beast (from 8610, `shapeanim.picture`), drawn by `playtest/shapechange/`. The Loader puts the pictures into its copies of both games.
As it writes a change it gives the figure that picture and script (`Shape._show`), and the beast's or the druid's own as the script
ends (`_settle`), 6 seconds at most after the start (`ANIMATION_MOST`). With no picture for the pair, or no room for it in the
game's store of pictures (`_animation`), the figure changes at once, as before. If the helper turns the druid back meanwhile, the
helper's word stands. A picture still loaded from the last change always plays.

- **The weapon in hand**: the first frames show the druid as it stands, so the Loader's outfits (`sprites.Dresser`, `ravdress.RavDresser`)
  write those frames with the outfit's colours and the weapon held (`shapeanim.dress`). They leave a druid in a beast's shape alone.
- **The beast stands right at once**: the game runs the figure's new script up to 2.4 seconds later and until then draws the new picture with
  the old frame number and place, so `_stand` writes the frame, foot point and size the beast's script begins with (`beastforms.Form.stood`).
  It does so once the change's last picture is drawn (`shapeanim.last_frame`): the game clears what a figure covered as its record says, so a
  smaller one written earlier left the top of the picture before it on the screen.
- **The wyvern hovers on**: in a copy whose figures move while they stand, its change ends on the last beat of its hover, not on it standing
  (`shapeanim.onward`), and its script begins there (`beastforms.standing`). The change's pictures before that are the hover's other beats.
- **The fire drake** is the mod's redrawn one (`ravfigures`), and the game turns its picture round without its foot point: it stands 24 pixels
  further right than its picture says, and the change ends there (`beasts.DRAKE_STANDS`).

**The save against a sting.** `SHAPE_SAVES` (DSCLOG +1910, DSCLOG2 +2162, a signed byte a party member) is what a foe adds to its save
against that druid's sting, filled as the druid changes from `shapekits.STING_SAVES` (by beast and druid level). It is empty: the game's
own save, as against a wild wyvern's. The helpers add it where the game adds up a save's modifiers (`PROBE_RING_SAVE`; Wake `PROT_SAVE`), only for
the stings' own powers (119 and 177; Wake 179 and 274) from a member who is a beast, and the dice log names it (`GameData.sting_save`).

**The figure.** The game skips the script of a figure at rest, so its flags' bit 0 is set with each change, or the new picture is not loaded and nothing is drawn (`_run_figure`, `SHAPE_UNDO`).
Two more things matter once the druid has walked in the same turn. Its script still stands at the walk's last step, which moves the figure 4 pixels when it
runs again, so the step saved with the druid's own numbers is the one it stands at, facing the same way (`_stance`, `STANCES`). And in Wake the walk's order
stays up for the turn and stops any script the figure runs on that square, so `_run_figure` takes the order back (`WAKE_ORDERS`).

**What is kept.** The changes used today and the failed saves are packed in the saved number `LONG`
(`areastory.LOADER_LONGS`), with the day. Whether a Shapeshifter is stuck, and when it last changed, stand in its row.

**The pictures** (`beastforms.py`). Shattered Lands has the wyvern and the mastyrial; the Loader's copy of Wake's objects gets
them from the player's Shattered Lands, in colours Wake keeps. Without it (`beastforms.shown`) the jaguar takes their place. The fire drake is Wake's own.

## Spell arrows

([In the kits page](KITS.md#spellarcher): the Spellarcher; `spellarrows.py`.)

**The buttons.** Outside a fight, `PP_SHOW` gives a Spellarcher (`KIT_SPELLARCHER` awake) a button in the USE screen's ability row for each touch
spell it knows, as it gives a thief Pick Pockets.

- **Which spells**: `ARROW_KNOWS` reads the game's known table for `ARROW_SPELLS`: Chill Touch, Shocking Grasp, Vampiric Touch. The list's first place,
  Burning Hands, is a cone and not a touch, so it is never offered. It stays so that the others keep their places (`spellarrows.RETIRED`).
- **Where**: the first is where a priest's Turn Undead is (APFM 2BEFh), unless a thief's purse or a priest's element has it. The rest are in the row's
  spare places to its right (2BE7h-2BEAh, `PP_EXTRAS`), each drawn with Turn Undead's frame and handler. The game's routines load each icon, and
  `PP_CLOSE` lets go of them all as the screen closes.
- **What they show**: kind 2-5 (`PP_ARROWS`+N), icons ICON 3049-3052 (`icons.arrow_spell_icon`: the touch spell's tile, the hand taken off, an arrow
  in its lines), names CHILL ARROWS and so on (`PP_TEXT`), and descriptions by `PP_INFO`, each under the description box's 195 bytes.
- **The click**: as the button is let go of, the screen closes as for the thief's, and `PP_ARM` goes to `ARROWS_ARM`. Nothing is readied. `ARROWS_ASK`, in a frame the
  overlay manager can fix up, hands the click to the Loader as an item used on the map is (`USE_ITEM` `ARROWS_BY` FE00h and the member, `USE_WHO`
  the spell's place).
- **The answer**: with the arrow made, the Loader answers with no text and nothing is shown. Refused (not known, no slot), its words are
  (`PICK_TEXT`).

**Making one** (`SpellArrows.make`). The Loader takes a slot of the touch spell's level from the wizard slots left (`SLOTS_LEFT`) for one arrow
(`ARROWS_A_SLOT`, as the Spellarcher of *Dragon* #214's "The Complete Half-Elf" casts a spell onto an arrow). With none left, it tells the
player.

- The Spellarcher keeps one stack of each spell, `STACK_MOST` (24) at most. The arrow joins that spell's stack wherever it is. A full stack takes
  none and uses no slot.
- With no stack, a new one of the game's Arrows (type 62) goes in the quiver when it is empty (`npcitems.add_to` with the
  ammunition slot; `weaponchoice.bow_ahead` then puts the bow ahead of it in the list), else in a backpack cell.
- The stack is named Chill, Shocking or Vampiric Arrows (names 16Dh-16Fh; 16Ch, Burning, kept unused). Its pictures are objects 2614-2621 (the
  Arrows' icon, its heads in the spell's colours), and its value 0.
- They last until shot, as a rest takes nothing away. They are readied and put away as any arrows.

**The hit.** The weapon attack routine (5883Ah) casts only the weapon's own spell on a hit: its item's +0Fh, the spell + 1, at 58B63h, cast
by 598:89h with the attacker as the caster and level 6 for every weapon's spell. The arrows hold no spell themselves, so nothing else in
the game (the USE screen's items, breaking, acid) sees one. Three sites give a shot its spell:

- `PROBE_ARROW` (58D27h, where the ammunition routine keeps the arrows' plus) also keeps their name (`AMMO_NAME`) and who shot them
  (`AMMO_ARCHER`).
- `ARROW_HIT` (`NS_IMAGE+28`, over "cmp byte es:[bx+0Fh],0") gives a shot from a bow (`[BP+16h]` above 1, a bow's type at `[BP+14h]`) with
  spell arrows their spell instead. The archer must be a Spellarcher or anyone not in the party (its creature above 3); a party member of
  another kit shoots them as plain arrows. `ARROW_SPELL` (`NS_IMAGE+29`, over "mov cl,es:[bx+0Fh]") hands it on.
- `ARROW_LEVEL` (`NS_IMAGE+47`, over `push 6 / mov al,cl / mov ah,0 / push ax`, 58BE6h) keeps 6 for a weapon's own spell and gives a spell
  arrow's the archer's level, moving the INT's frame down 4 bytes to put the two words under it. `ARCHER_LEVEL`
  (`spellarrows.archer_level`) is a party Spellarcher's preserver level (class 11 among the sheet's +21h-23h, its level from +24h-26h),
  anyone else's highest level of the three, and at least 1.

The target saves as against the spell (its record's save byte): Chill Touch has a save, Shocking Grasp and Vampiric Touch none. So the
arena's elf champion's Chill Arrows cast Chill Touch on a party member they hit, its save and its STR loss as the spell's ([the
log](../playtest/logs/2026-11-18-champion-chill-arrows.md)).

**Only a Spellarcher carries them.** `ARROWS_FORBID`, in `PROBE_CAN_USE` (whatever the rules), refuses spell arrows (the equip routine's
item, its `[BP+6]`) to anyone else. The game asks nothing of an item put in a backpack. So the Loader (`spellarrows.return_strays`, out of
fights with the inventory shut: `INVENTORY_SLOTS`) takes those another member carries back to the party's Spellarcher. With no Spellarcher
in the party, or no room in its pack, they come out of the member's quiver into a backpack cell of its own (`pickpocket.place`). Refused in
DOSBox (CANNOT USE THIS ITEM): a stack dragged to a non-Spellarcher's quiver, to another member's through its portrait, and part of one after
SPLIT. The T loot (`loot.py`) puts what it takes in backpack cells only.

**The item box's INFO** (8C1B8h: its heading, USEABLE BY:, then each member the game's can-use routine allows, else NO ONE) has a heading of
its own for them. `INFO_HEAD` (`NS_IMAGE+121`, over "push ds / push 3493h", 8C1E0h, the heading's far pointer) pushes DSCLOG's SPELLARCHERS:
instead for the four names (the INT's frame moved 4 bytes down), so the list reads "SPELLARCHERS: / Cermak" or "SPELLARCHERS: / NO ONE".
Tests: `tests/test_arrowinfo.py`. Seen in DOSBox: [log](../playtest/logs/2026-11-18-spell-arrows-info.md).

A new Spellarcher's Fine Bow and starting arrows, and the arrows' plus, are in [where each effect goes](#where-each-effect-goes). Arrows put in
the ammunition slot by memory writes during a fight are not shot, as the game keeps a list of what each combatant has readied. So the
Loader makes them outside fights only. Verified: [log](../playtest/logs/2026-11-16-spellarcher-fine-bow.md).

## Kits in Wake of the Ravager

The party transfer keeps the kit byte (SL's `+43h`) at the sequel's `+3Dh` (`KIT_BYTE` in ravlog's
layout; the sequel's sound words below it read as bytes, `sound_3c`, `sound_3e`). DSCLOG2's KITS
section has DSCLOG's `KIT_IS`, `KIT_HAS`, `KIT_AT`, `KIT_PLACE`, `KIT_AWAKE`, `KIT_LEVEL` and
`MULTI_GROUP` on the sequel's sheet (race `+12h`, classes `+1Bh`, levels `+1Eh`, base AC `+21h`), and
`RULE_KITS` is in `ravager.RULES_PORTED` (its bit in DSCLOG2's `rules_hi`, so `RAV_RULES_OFF=0x10000`
makes a control run). Each effect at the sequel's site (its attack routine's frame is SL's with the
locals two bytes lower: the damage bonus `[BP-14h]`):

| Effect | Kits | DSCLOG2 | The sequel's site (SL's) |
|---|---|---|---|
| AC | Ravager, Sentinel, Arena Champion, Grove Warden, Battle Dancer, Wild Fury | `KIT_AC` in `PROBE_AC` | the AC function's end, 5D6E6h (58F8Dh) |
| to hit | Ravager, Brute, Ghetto Fighter, Arena Champion, Sentinel, Military Scout, Battle Dancer, Wilderness Avenger, Wild Fury; the warrior THAC0 kits' (`WAR_HIT`) | `KIT_ATTACKS` from `OFF_HAND` | the attacks' store, 5CEE8h (58892h) |
| damage | Ravager, Brute, Ghetto Fighter, Arena Champion, Battle Dancer, Wilderness Avenger, Wild Fury | `KIT_DAMAGE` from `SPEC_DAMAGE` (site 51) | 5CF6Dh (588F2h) |
| attacks a round | Battle Mage, Crusader, Mind Warrior (`EXPERT_HALVES`), Wild Fury (`KIT_WILD_MORE`) | `SPEC_ATTACKS`, `OFF_HAND` | 5CEE8h |
| weapon skill | Battle Mage, Crusader, Mind Warrior, Justifier, Myrmidon, Seeker | `SPEC_OF_SHEET` | |
| gear forbidden or allowed | every kit with limits or gear of its own (`kits.forbids`, `kits.allows`); a Spellarcher's spell arrows readied by a Spellarcher alone | `KIT_ALLOWS`, `KIT_FORBIDS` (`KF_OFF_HAND`: the equip routine's slot 14) and `ARROWS_FORBID` from `CU_SITE` (site 19); `WP_KINDS` asks the first two for the weapon window's kinds (`KF_SPEC`) | the equip test's end, 775FDh (SL's `PROBE_CAN_USE`) |
| saves | Sentinel, Myrmidon (the sequel's charms, `KIT_CHARMS`: `ravlog.RAV_CHARMS`) | `KIT_SAVE` from `PROT_SAVE` (site 44) | 8360Eh (79D47h) |
| thief skills | Assassin, Shadowblade, Ghetto Fighter, Wayfinder, Military Scout, Swashbuckler (its bad luck, `BAD_LUCK` at the header's +1862) | `KIT_SKILL` from `BELT_SITE` (site 20) | 8C7C5h (803B2h) |
| from behind, backstab | Military Scout, Rescuer | `KIT_REAR` from `MISSILE_REAR` | 5C99Fh |
| the backstab's multiplier | Assassin (one more, x3 to x6) | `STAB_TIMES` (site 53, Thieves as in AD&D's) | 5D11Bh (58A80h) |
| movement | Stalker, Rescuer | `KIT_MOVE` from `CAH_MOVE` | 5B838h (57566h) |
| the two-weapon penalty | Ghetto Fighter, Twin-blade, Battle Dancer | `KIT_TWO` from `PROBE_TWO` | 5DE7Ch (59634h) |
| initiative | Myrmidon, Wayfinder, Military Scout | `KIT_INIT` (site 60) | `add dx,14h` at 5B7E9h (5750Eh), SI the creature |
| casting level | Seeker (the ranger level less 5), Justifier (less 9) | `KIT_RANGER_CAST` (site 61); `RANGER_DROP` in `RANGER_LEVEL` | the caster level routine's `sub dx,7`, 97E00h (81B6Ah); the spell's level, 629F0h (5E3B8h) |
| the READ LANG. line on the Effects screen | Shinobi | `RL_LINE_OF` in `EF_LINES_OF` (its chance `SH_READ_LANG`'s, at its thief level) | |
| a second sphere's spells | Elementalist (the sheet's `+3Fh`, low three bits) | `EL_SPHERE` (sites 90-92) | `add sp,4` after each call to 62B45h (spell, class) that has the member: 62CAEh in 62C00h (the USE screen's spells known; DI the member), 629BEh in 628AFh (the cast's level) and 97DE1h in 97DC5h (the caster level; both `[BP+6]`) |
| PSP costs | Mind Bender, Kineticist, Titan Mind, Wasteland Seer (and a thri-kreen psionicist of a ready-made party) | `PSP_USE`, `PSP_TABLE`, `PSP_DEFENCE`, `PSP_KEEP`, `PSP_KEEP_DX` (sites 191-195; `KIT_PSP`, `PSI_KIT`, `KIT_PSP_OF` as DSCLOG's, `FIGHTER_CR` the combatant's creature) | the power routines' cost in DI, 6178Eh (5CBE7h); the powers' table (3D0h:7E0h, 3 bytes a power: SL's 8) read at 6162Dh (5CAA3h), 6183Dh (5CCA2h), 619DCh (5CE49h), 616A8h (5CB02h); a defence paid, 61FA1h (5D820h) |
| power picks | Mind Warrior (1 a level, 4 fewer at creation) | `PSI_COUNT` (site 95), `PSI_ASK`; `MIND_WARRIOR` | the picks left DS:43ECh, counted from the level before 93B95h (85F01h) |
| PSP at a level up | none | `KIT_MAX_PSP` (site 198) | `les bx,[bp-8]` 95172h (8748Fh); `PSP_SCORES` first, as SL's, for every member: the sequel keeps SL's slip of WIS read from the creation screen's record (95110h: DS:142Dh) and its 8-long tables |
| hit dice at a level up | Battle Mage (d6, 2 past 10th), Arcanist (d3, 1 past 10th) | `KIT_HIT_DIE`, `KIT_HIT_GAIN` (sites 196, 197; `HIT_KIT` for the kit's own class, `[BP+8]`) | the group's die `mov al,es:[bx+0]` 95014h (87308h) and its gain past the dice `mov al,es:[bx+2]` 95000h |
| hit dice at creation | Battle Mage (d6), Arcanist (d3) | `CR_DIE` (site 200; `CR_KIT_STALE` a kit left from other classes taken away); `KIT_REROLL` from `KIT_ROW` (site 65), `KIT_MADE`, `KIT_ROLLS_DUE` | the creation hit points' routine 6D1EDh (5C0h:66h; 655D6h), its die for the most `mov al,es:[bx+11Dh]` 6D28Fh (65677h), its rolls by the level up's routine (`KIT_HIT_DIE`); the reroll calls it and the creation PSP routine 6D75Dh (5C0h:6Bh; 65B39h) through the far addresses of the panel's calls 6BBDFh and 6B749h, the backdrop's 6BC38h (`WP_CALLS`) |
| casting after a hit | Battle Mage | `HIT_ROUND` (site 199) | the hit's mark `mov byte es:[si+0B2h],1` 5CD76h (58733h), SI the creature |
| casting level for duration and damage | Arcanist (wizard spells +1), Spirit Caller, Wasteland Seer and a thri-kreen psionicist of a ready-made party (priest spells +2 under the open sky, -1 under a roof, at least 1) | `KIT_CAST_LEVEL` (site 205) | `inc byte [bp-1]` at the end of 628AFh's class loop (629FEh; SL's PROBE_SPELL_LEVEL at 5E3D1h): DI the level, `[BP+6]` the caster, `[BP+8]` the spell |
| cures | Healer, Rescuer (+1 a die), Lifebinder (a die more; Blood Flow too); Cell Adjustment (+1, +1d4) | `KIT_CURE` (site 206); `CELL_MORE` in `CELL_HEAL` (site 11) | `push ax / jmp 65811h` at 66545h (SL's PROBE_CURE at 79619h), the healing pushed under the INT's frame; `[BP+0Eh]` the spell, `[BP+8]` the caster |
| Cause Wounds | Wilderness Avenger (+1 a die) | `AVENGER_AREA`, `AVENGER_ONE` (sites 207, 208), `AV_CAUSE` | the damage stored after 80278h: `mov [bp-14h],ax` at 7E7A6h (SL's AREA_DMG at 754ECh), `mov [bp-6],ax` at 7F727h (WALL_DMG at 761A9h); DI the spell, `CAST_WHO`/`CAST_SPELL` TH_CAST's |
| spells known | Healer (the cosmos: a spell's sphere byte 20h, or `COSMOS_MORE` at +2060), Healer and Lifebinder (no harming spells: SL's, and the sequel's own Heartseeker, Energy Drain and Symbol of Pain, `ravager.RAV_SEQUEL_HARMS`), Wilderness Avenger (no healing ones) | `HEALER_COSMOS`, `KIT_BARS` in `EL_SPHERE` (sites 90-92) | as the Elementalist's: the game's answer of 62B45h made yes or no |
| a hit's poison | Poisoner (each hand's first melee hit a fight, `POISON_USED` at the header's +2088, cleared at the first round by `ACID_ROUND`; a weapon with a spell of its own casts that too, after the dose, as SL's does) | `POISON_HIT` (site 214), then `PLAIN_ARROW` (site 49) makes the hit's spell the monsters' poison, 273 (SL's 176 by its record), cast as a weapon's (`WEAPON_CAST`: level 6, no roll); for a weapon with its own spell, `POISON_HIT` puts 1 in an empty 308h:[7] (the attack's ammunition's spell), so the game's own second pass (5D2DCh, back to 5D202h) casts the weapon's spell after the dose | the hit's "does the weapon cast" test, `cmp word [es:bx+10h],0` at 5D20Dh (SL's 7A6DDh in the hit's special effects, which the sequel's weapon hits don't pass through) |
| an arrow's plus | Spellarcher (its spell arrows from a bow, by name: +1 from 5th preserver level, +2 from 9th, +3 from 13th; anyone outside the party by its highest level) | `ARROW_PLUS` (site 215) | the ammunition routine's `mov es:[0009h],al`, 5D456h (SL's 58D27h): `308h:[9]` the plus the shot's damage adds (5D021h) and its magic takes where better than the bow's (5C7B5h) |
| to hit with the Fine Bow | Spellarcher (its starting bow, `ravkitstart.fine_bow`; the party transfer keeps the name, `ravager.FINE_BOW_NAME`), whatever the rules | `FINE_HIT` from `OFF_HAND` | 5CEE8h |
| to hit with a bow, a long sword or a short sword (Bloodletter too) | an elf, anyone of the race (a race's, not a kit's), whatever the rules | `ELF_HIT` from `OFF_HAND`, after `FINE_HIT` | 5CEE8h |
| spell arrows made | Spellarcher (a button on the USE screen out of a fight for each touch spell it knows; a press uses a slot for one arrow, `ravarrows.make` on the Loader's side: `RavDiceLog._answer_arrows`, `ARROWS_ON` at the header's +2098 to `extras_drawn` at +2112; the arrows' objects 22616-22620 and the buttons' ICON 3050-3052 in the Loader's copies, `ravarrows.chunks` and `resource_chunks`) | `SPELL ARROWS` on PICK POCKETS' sites 180-185 (`PP_SHOW`, `PP_PUT`, `PP_CLICK`, `PP_ARM`, `PP_TEXT`, `PP_INFO`; SL's `PP_EXTRAS`, `ARROWS_ARM`, `ARROWS_ASK`, `ARROW_KNOWS`) and `PP_CLOSE` (site 240) | the USE window's spare places 2BE7h-2BEAh beside Turn Undead's 2BEFh; the handler 9756Eh and draw 97743h through the USE overlay's stub (47C1h, entries 66h, 6Bh); the screen's close, `cmp word [2B9Ah],0` at 9659Eh |
| spell slots | Elementalist (a level behind), Crusader and Battle Mage (1 fewer), Seeker, Justifier, Shinobi (their own tables, WIS left out: `seeker_slots`, `justifier_slots`) | `SLOT_BEHIND`, `BEHIND_LEAST`, `KIT_TABLE` in `ADND_SLOTS` (site 34); `SHINOBI_MAGE` (site 190); `VEILED_SLOT` | the slot routine 626B7h, per class: its call to 62A10h at 62893h (5E240h), and the "add sp,4" after its "casts wizard spells" call to 62B45h (spell 8) at 627D6h, so a Shinobi's thief class is asked (SI the member) |
| a thief's wizard spells | Shinobi (its own 27, `SH_SPELLS`: `kits.RAV_SHINOBI_SPELLS`; cast at its thief level less 5, no most from 21st, `SH_CAST`; past 20th its `SHINOBI_HIGH` slots, `KIT_TABLE`); any thief past 20th with AD&D's tables and no preserver or wizard class (`SH_ROGUE_IS`: Dragon Kings' illusions, `SH_WHO`'s `SR` marks, `kits.RAV_ROGUE_SPELLS`; `ROGUE_SLOTS`, cast at its thief level less 14) | `SH_YES` before `EL_SPHERE` (sites 90-92); `SHINOBI_CAST_LEVEL` (site 209); `SH_PLACE_LEVEL` in `RANGER_LEVEL`; `SHINOBI_LEVEL_UP` (site 210) and the Shinobi parts of `PICK_ANY`, `PICK_PAGE`, `PICK_LIST`, `PICK_TOP`, `CR_PICKS` (`SH_FIRST_SPELLS`), `SCROLL_LEARN` and `NS_SCROLL` (`SH_ROLLS`: read languages then INT), `BOOK_USE` (site 48 at 75BE6h: the spellbook's icon takes their click), `NS_SPOOK_SAVE` | the caster level's `add sp,4` after its class level call (98h:0C1h), 97DF1h (81B16h's loop); the level up's `cmp word [bp+8],0Bh`, 957ABh (SL's PROBE_LV_PICK place); header +2076 the read roll and chance, +2078 the spell's high byte, +2080 on the counts |

**The header's bytes** the Loader writes are in DSCLOG's places: `KIT_OUTDOORS` +350, `KIT_DANCE` +351, `KIT_WILD` +355.
`RavDiceLog._kit_tick` makes them writable while the kits are on and keeps them as Shattered Lands' dice log does.

**What works differently from Shattered Lands:**

- **Spells known.** SL's loops mark priest spells known by class masks (66F89h, 86E1Eh). The sequel asks 62B45h (spell, class) at each use, by
  a byte a spell (selector 3D0h:7D3h) met by the class's mask from a jump table. 62B45h has no character, but its three callers that ask for
  a member's class do, so `EL_SPHERE` answers after them. A Healer's cosmos goes the same way: `HEALER_COSMOS` adds the sequel's druid-only
  spells (the byte's 20h) and `COSMOS_MORE`'s Restore Youth, for its own cleric class.
- **The mod's six new wizard spells** are numbered past the game's records (320-325), while a wizard's spells known are bits a member (selector
  320h:39Ch) that 6260Ah reads for spells below 73h. So their bits are at `+3Fh` (3-7; the kit byte's top bit for Friends: `NS_KNOWN_AT`,
  `NS_KNOWN_BIT`), and DSCLOG2's NEW SPELLS answers for them ([the new spells in the
  sequel](DEVELOPMENT-CONTENT.md#new-spells-wizard-and-6th-level-priest)).
- **The Scholar** has its THAC0 at the THAC0 routine's end (`SCHOLAR_THAC0`, site 248, 953A1h, SL's `PROBE_THAC0`), a spell more at a preserver
  level up (`SCHOLAR_LEVEL_UP`, site 210's way in: CHOOSE A SPELL, 688h:66h, called once more as `CR_ONE` does), and a new one's one more
  1st-level pick for each preserver level (`CR_SCHOLAR` in `CR_SPELLS`). The creation screen's THAC0 has a new Scholar's (`CR_KIT_THAC0` in
  `PROBE_CR_HP`): the game works the THAC0 out again at a roll through `SCHOLAR_THAC0`, which notes in `CR_THAC0_SCHOLAR` whether the kit is in
  it for the member on show, so the line puts the kit in or takes it out between rolls. A human dual-classing into preserver with the kit
  was not tried.
- **The DAM lines' part** (SL's `PROBE_DAM_LINE`, `PROBE_VIEW_DAM`) is `DAM_KIT_MELEE` (`KIT_MELEE`'s damage) and `DAM_EXPERT` (a kit's expertise,
  `EXPERT_HALVES`) in `DAM_LINE` and `VIEW_DAM`.
- **The USE screen's line** under the pointer gives the kit's PSP cost (`PSP_HOVER`, site 109, 97135h).

**Choosing a kit** is DSCLOG2's KIT PAGE: the creation panel's KIT pages (sites 62-69), and `DUAL_KIT` (site 76) with `DUAL_BAN` and `DUAL_SPHERE`
(sites 89 and 103) for the DUAL window ([Dual-classing](DEVELOPMENT-RULES.md#dual-classing-as-the-manual-has-it)). EDIT gives a kit back after the
classes are changed and changed back, as SL's `PROBE_WP_DISC_WIN` does (`KP_DISC_WIN`'s `ED_*`, `tests/test_ravkits.py`'s
`test_edit_gives_the_kit_back`). The Effects screen's kit lines are DSCLOG2's EF_ROWS (site 73), on `KIT_PLACE` and `KIT_AT`.

**Starting gear** is fitted to the kit and classes by the Loader, as SL's is: `ravkitstart.kit_gear`, then `weaponchoice.class_gear`, from
`RavDiceLog._gear_pass` on DSCLOG2's `GEAR_DONE`. The rules are in `ravkitstart.py`'s header.

**Counters**, for a look in play:

| Counters | Shown by |
|---|---|
| `kit_acs`, `kit_hits`, `kit_damages`, `kit_rates`, `kit_saves`, `kit_skills_n`, `kit_rears`, `kit_moves`, `kit_twos`, `kit_inits`, `kit_stabs`, `el_spheres`; `kc_levels`, `kc_cures`, `kc_causes`, `kc_cosmos`, `kc_barred`, `kc_cells` (the header's +2064 on) | `playtest/ravkits.py count` |
| `sb_count`, `kt_count`, `sh_mages`, `kit_psps`, `kit_hds`, `bm_hits` | `playtest/ravlevel.py counts` |
| `kit_rerolls`, `cr_stales` (at creation) | `playtest/ravkits.py page` |

**Tests**, in `tests/`, each running DSCLOG2's code against the Python:

| File | What it runs |
|---|---|
| `test_ravkits.py` | `KIT_IS`, `KIT_LEVEL`, `MULTI_GROUP`, `SPEC_OF_SHEET`, `EXPERT_HALVES`, `KIT_MELEE`, `SLOT_BEHIND`, `BEHIND_LEAST`, `KIT_TABLE`, the PSP sites, `KIT_MAX_PSP`, `KIT_HIT_DIE`, `KIT_HIT_GAIN` and `HIT_ROUND` on transferred sheets; `CR_DIE` and `KIT_ROLLS_DUE` on the creation screen's |
| `test_ravsphere.py` | `EL_SPHERE` against `ravager.casts`, the sequel's own 62B45h against `ravager.class_spheres`, and `SHINOBI_MAGE` |
| `test_ravkitcast.py` | Sites 205-208, `CELL_MORE` and `EL_SPHERE`'s kit parts, in the sequel's spell numbers (`ravager.RAV_*`, which `ravlog.apply_layout` puts into `kits` for the dice log) |
| `test_ravpoison.py` | `POISON_HIT`, `PLAIN_ARROW`'s poison, `ARROW_PLUS` and `FINE_HIT`; that record 273 is the 10-damage poison, and that the transfer keeps the Fine Bow |
| `test_ravkitgear.py` | `KIT_FORBIDS`, `KIT_ALLOWS` and `CU_SITE` against `restrict`, on the transferred party's sheets and the sequel's item types |
| `test_mind_warrior.py` | The Mind Warrior's power picks at a level up and at creation, both helpers |
| `test_ravkitstart.py` | The starting gear |
| `test_ravarrows.py` | The spell arrows' buttons, names, clicks, close and ask; `ravarrows.make` on a fake game; the copies' objects and icons. Its `LeftoverTests`: the starting arrows, the strays, the dice log's names past 255 (`RavGameData.item_name`), and the two patches that light the button under the pointer (`arrows_lit_on`, `arrows_lit_off`) |

## The people's kits

([In the manual](KITS.md#the-people-you-meet).) `npckits.py` gives the people of both games their classes, weapon specs, kits, scores and hit points
in the Loader's copies of SEGOBJEX.GFF (`icons.new_chunks`) and OBJEX.GFF (`ravager.objects_fixed`), after all else that
changes a person's record. The helpers read a kit and a spec from the sheet of whoever attacks or is attacked, so the bytes are enough for most.

- **Bytes alone:** Myrmidon, Sentinel, Ravager, Arena Champion, Twin-blade, Brute, Swashbuckler, Crusader, and mastery.
- **Opened to anybody's sheet in the helpers:** Assassin (`STAB_TIMES`), Arcanist (`ARC_LEVEL`, `KIT_CAST_LEVEL`) and the sequel's Poisoner
  (`POISON_HIT`: a person's bits in `POISON_USED` are 8 + the creature's number's low two bits, + 4 for the off hand).
- **Classes 18 and 19**, the foes' defiler and templar, take a preserver's and a cleric's kits: `KIT_CLASS_OF`, `kitpages.KIT_CLASS`.
- **The party's alone still:** the priest kits' casting levels, Battle Dancer, Wild Fighting, the proficiencies.
- **Sheets are few**: a map has twelve for everybody outside the party ([Celgor](DEVELOPMENT-CONTENT.md#celgor-in-the-arenas-opening-show)), so people share
  one in groups. `test_npckits.py` counts them on every map.
  Whoever comes first gives them all its sheet, so `npckits._apart` compares the finished ones and gives a word to those who no longer match.
- **Wake's lists**: a person there wears what is in the list with header flags 16 (`ravgear.WORN`), a shield last; `people.py` takes nothing out of the pack in Wake.
- **The mod's maps** start from the game's people without all this (`npckits.without`), and their layouts name it in an actor's `sheet`: `"kit"`, a number, and
  `"specs"`, a list of weapon kinds (`areasheet.with_specs`), never with mastery.

## How they're checked

Each kit's DSCLOG code is held to its Python by emulated tests (unicorn), the Python by its own:

- `tests/test_dsclog.py`: `KitTests` (the kit page's windows, the Effects screen's kit lines, two
  kits' AC, the Ravager's AC, the Avenger's spells), and the kits' cases in
  `SpecializeTests` (to hit, damage, attacks, `KIT_SHOT`, Wild Fury), `CanUseTests` (gear, spell
  arrows), `BeltTests` (thief skills, the Swashbuckler), `StealthTests`, `LevelPickTests` (the
  Shinobi's spells), `NewSpellTests` (the Lifebinder's Cell Adjustment) and `WornTests` (the Arena
  Champion).
- `tests/test_kits.py`: `KitEffectTests`, `CosmosSpellTests`, `AvengerHealTests`, `BruteBanTests`,
  `DualBansInHelperTests` (`DUAL_BANS` against `kits.DUAL_BANS`) and `SpellarcherBareTests`.
- `tests/test_kitpages.py`: `KitPageTests` and `DormantKitTests` (a kit asleep after DUAL).
- `tests/test_dance.py` (`DanceTests`), `tests/test_wild.py` (`WildTests`),
  `tests/test_spellarrows.py` (`SpellArrowsTests`, `StrayTests`, `StartingGearTests`,
  `CastSoundTests`), `tests/test_restrict.py`'s `ForbiddingKitTests` and
  `tests/test_specialize.py`'s `KitGearTests` (starting gear fitted to the kit).

Each was also played in the game: the creation screen's KIT page and hit dice, the level ups
(Shinobi spells, Seeker slots), the KIT menu after DUAL with its bans, and the Effects screen's
pages. Verified: [log](../playtest/logs/2026-11-15-kit-rebalance-checks.md).
