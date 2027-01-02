# Development: spells, items, people and the game's bugs

*Part of the [development notes](DEVELOPMENT.md). How the games' script and spell bugs are mended, and how the new spells,
items and people are done. The graphics are on [their own page](DEVELOPMENT-GRAPHICS.md). Most sections link to the part of a
player's page that they explain.*

## Contents

- **The game's bugs** (in the order of [GAME-BUGS.md](GAME-BUGS.md)):
  - [Mirror Image](#mirror-image)
  - [The game's spells](#the-games-spells)
  - [Other bugs in the game's program](#other-bugs-in-the-games-program)
  - [Worn items, the gladiator's armour and Psionic Blast](#worn-items-the-gladiators-armour-and-psionic-blast)
  - [An archer's last arrow and a dry quiver](#an-archers-last-arrow-and-a-dry-quiver)
  - [Three limits in the game's code](#three-limits-in-the-games-code)
  - [A fight against a charmed companion alone](#a-fight-against-a-charmed-companion-alone)
  - [A fight with the last foe in a cloud](#a-fight-with-the-last-foe-in-a-cloud)
  - [Graphics disappearing in a busy area](#graphics-disappearing-in-a-busy-area)
  - [The game's script bugs](#the-games-script-bugs)
  - [Restored people and answers](#restored-people-and-answers)
- **Spells, items and people:**
  - [New spells (wizard and 6th-level priest)](#new-spells-wizard-and-6th-level-priest)
  - [The sequel's own high spells](#the-sequels-own-high-spells)
  - [Prismatic Spray's seven rays](#prismatic-sprays-seven-rays)
  - [New items](#new-items)
  - [The Chitinward](#the-chitinward)
  - [Bracers of defense](#bracers-of-defense)
  - [Robes](#robes)
  - [Girdles and the amulet](#girdles-and-the-amulet)
  - [The pens' defiler](#the-pens-defiler)
  - [Celgor in the arena's opening show](#celgor-in-the-arenas-opening-show)
  - [Semyon](#semyon)
  - [What Dinos and the Trustee say about them](#what-dinos-and-the-trustee-say-about-them)
  - [The game's people's gear](#the-games-peoples-gear)
  - [Pehtucl's chest](#pehtucls-chest)
  - [The champions' bout](#the-champions-bout)
  - [Our creatures in the arena](#our-creatures-in-the-arena)
  - [The cooked vulture](#the-cooked-vulture)
  - [Defilers' scrolls](#defilers-scrolls)
  - [Gifts](#gifts)
  - [Harm to the whole party](#harm-to-the-whole-party)
  - [Festivals](#festivals)
  - [The four messengers](#the-four-messengers)
  - [What a party brings into the sequel](#what-a-party-brings-into-the-sequel)

## Mirror Image

([In the bugs fixed](GAME-BUGS.md#spells-and-psionics).)

The game's only use of the images is a d100 in the routine that lands a spell
on its target (7A539h, from 78C19h; 7A5BFh, `cmp ax,4Bh` at 7A5CDh), for a
spell for one creature (618:20h's 8 or less: the spell record's target kinds 3,
4, 5, 7 and 8, not an area's, a cone's or a wall's). An image taking it uses a
charge (598:57h, 76803h) and shows it vanishing (7AD8Ah: "spell" 0BFh, cast by
the creature on itself). The game made no exception for the caster's own
spells, so Armor cast on oneself under Mirror Image was lost three times in
four, an image with it, and weapon blows come to that routine with no spell
(-1) and skip the roll, so the images stopped none.

- **Spells** (`NS_IMAGE`, at 7A5CDh): the chance is 0 unless caster (DI) and
  target (SI) are on opposite sides (party members below 4); else 75, or 50
  for Reflected Image's (`IMAGE_CHANCE`). The dice log knows the roll by the
  code after the dice call (`IMAGE_SPELL_RETURN`), or, with the overlay
  manager's INT 3Fh stub there, by the routine's arguments (target, caster,
  spell at +12h) and Mirror Images on the target; the vanishing's roll
  (spell 0BFh) goes unmentioned.
- **Blows** (`NS_BLOW`, replacing the attack routine's `cmp word [bp+1Ah],0`
  at 58A00h, 5883Ah's, just after a hit is decided): with Mirror Images on the
  target (`[494Ah]`), DSCLOG rolls the d100 with the game's own rand()
  (load segment:0822h), from a frame of (target, attacker, chance) and with
  `jmp short +5 / "IMAGE"` after the call, which the Loader's filters and
  `IMAGE_BLOW_SITE` know. On the chance or less it has the game use a charge
  (598:57h, as for a spell) and sends the attack on as a miss (58A46h, the
  miss sound). The way back, the miss's address already, goes in a frame with
  BP that the overlay manager can fix up: 598:57h is overlay code and may load
  others over the attack's, and adding to the way back after the call would
  add to the manager's INT 3Fh stub.

## The game's spells

([In the bugs fixed](GAME-BUGS.md#spells-and-psionics).) More bugs mended
whatever the rules, besides [Mirror Image](#mirror-image)'s (`gamepatch.py`,
after the `ns_list_` patches):

- **Armor** (effect 2): the spell-landing routine (7A539h) used a charge when
  any spell or blow landed on a target with Armor (7A557h, `je` past it
  unless effect 2 is on), and the damage routine (79A3Eh) used another for the
  damage. `armor_charge` makes the first jump always taken, leaving one charge
  for each damaging hit: a weapon's damage, a shot's as a blow's, goes through
  the damage routine too (the attack routine's one damage call, 5B8:20h at
  58B1Fh, with spell FFFFh), so DSCLOG needs no site for blows. Seen in the
  arena: a hit takes Armor from 9 charges to 8.
- **One charge a blow** (both games, #848; [in the bugs fixed](GAME-BUGS.md#effects-that-did-the-wrong-thing)): the game spends a
  charge of Stoneskin, Ironskin or Armor on each damage a creature takes (74DC0h, 74601h), so a power
  riding a blow (the Rampager's acid on its claw) spent a second charge for the same attack.
  `NS_BLOW` (DSCLOG2's `IMAGE_BLOW`) notes the creature a blow hit and the turn (`SKIN_WHO`,
  `SKIN_TURN`, from `WHOSE_TURN`), and `ACID_USE` (76808h, the sequel's 7FD99h, at the start of the charge spender)
  returns at once for an effect's second charge on that creature in that turn (`SKIN_USED`, up to
  `SKIN_MOST` 4 effects). `ACID_ROUND` forgets the blow at each round's start, so a later attack or
  spell by the same attacker is its own. Mirror Image likewise: a power riding a blow that got past
  the images (`SKIN_WHO`, the same turn) gets past them too (`NS_IMAGE`'s `.ride`), rather than
  striking an image of its own. The dice log says a blow Stoneskin stopped ("the blow stopped, one
  charge used": `DiceLog._stoneskin_stopped`, `game.EFFECT_STONESKIN`, the sequel's 96), and takes
  its roll off the hits still to be seen. Played: [log](../playtest/logs/2026-12-14-celgor-show-spells.md).
- **Charges on the Effects screen**: `EF_CHARGES` (in `NS_ENTRY`, for the line
  under the pointer, 7ED37h, the way back's third byte on "mov bx,ax") points
  the effect's entry at `REFLECT_ENTRY` with its name and the charges left (+8
  of the record, `NS_CHARGES`): IMPROVED AC (10 CHARGES).
  - Only a spell lasting a number of uses has them (its record's time, +7, from -1 down to -9998), or
    a timed effect (an entry of kind 7 in the event queue, DS:2FBEh, with its
    owner and handle, as Armor's). A permanent effect (time `PERMANENT_TIME`,
    Charmed) and an item's power (Shadowseeker's Detect Invisibility: the game casts it for -9999 while
    it is readied, with no timer) hold a meaningless 15 at +8, 9999's low byte.
  - Mirror Images from Reflected Image take its name and icon. 580:5Ch keeps the name's address, not
    the entry's, so Reflected Image, whose entry that is, writes it again before its own use
    (`ns_reflect_entry`).
  - Enlarge (effect 16) on a party member is named with its damage instead,
    ENLARGED (+90% DICE). The level is the Loader's (`STATS_ENLARGE`, the 25th
    byte of the member's STATS, from `GameData.enlarge_level`, the caster's level
    as Dispel Magic weighs it), printed with a 0 after it. Working it out in
    DSCLOG would mean calling 598:52h, the game's sum of a creature's Enlarge
    levels, from the Effects screen's overlay. The game lets only one Enlarge on
    a creature: a second cast uses up the spell and adds nothing (seen in play).
  - Barkskin (57), Flesh Armor (59) and Magical Vestments (60) are named with the
    armour AC they give, BARKSKIN (AC 3) (`STATS_ARMOUR`, bytes 25-27, -128 for
    none, from `GameData.armour_spells_ac`), as the AC routine (7C557h) works it out: at most 6 - L/4, at
    most 10 - L (Flesh Armor's: by the power check's roll, below), and 5 less
    (L - 5)/3 above 5th. L is the effect's level as 7678Ch sums it (`GameData.effect_level`), each
    at its caster's level by 81B16h: a spell's as Dispel Magic weighs it, a psionic
    power's (138-171) the psionicist level, spell 190's the best of classes 1-4,
    anything else's the best of the sheet's three.
- **Flesh Armor by the power check** (Daaki's choices: 2026-12-30, and 2027-01-01 for psionicists too). The game makes the AC 10
  less the psionicist level, so somebody without any paid 8 PSP for AC 10. Now the power check's d20 picks it for everyone by the book's
  table (The Complete Psionics Handbook, p. 60). Both helpers share the code (`SHARED_flesh_armor`), at three sites: the check
  that worked (5D6F1h, the sequel's 61E84h) keeps the strength in `flesh_next`, the routine adding an effect
  (`ACID_ROUNDS`) puts it in the record's last byte (+9, unused by the effect), and the AC routine (7C650h, 85CA6h) takes it
  in place of the level, which counts only where the record holds nothing (put on before the mod kept it). A kept-up power is put on anew each round without a check, so its upkeep (5CE2Dh, 619C0h) hands
  the old record's strength on. No other power's strength reads the psionicist level.
- **Share Strength's end** (5CEECh-5CF34h): the loop over the effects records
  removed each record of the power cast by DI with 598:48h (owner, handle), but
  passed DI as the owner, so a receiver's record stayed (and a record of the
  psionicist's own with that handle went instead); and after a removal
  the records move down, so the next was skipped. `power_end_*` push each
  record's own owner (+0) and handle (+7), step SI back after a removal, and
  count to the live count (DS:1E24h) rather than 192; the `mov ax,390h` and
  the far call are left where they were (their segments are fixed up).
- **Dispel Magic** (spell 26, the preserver's): its record's effect (+19h) was
  50, "No spell use", which Dispel Magic itself doesn't end; the cleric's
  record has none. `dispel_effect` makes it 0.
- **Hold Undead** (spell 31): the landing routine asks whether the target is
  undead (7BE20h, AL) and, if not, goes on to 7A359h for any spell, which
  looked like Hold Undead holding anything. It doesn't: every spell's targets,
  one creature's too, are gathered by the area code (8BEB:0000h, 846D0h) and
  sifted by 80F5:1CF7h (7A897h, its table at 80F5:1DCFh: spell 31's case asks
  7BE20h too), which drops a living target first. `hold_undead` puts DSCLOG's
  `NS_HOLD` site over the landing routine's `or al,al / je +22h` (7A333h) all
  the same, a second guard: a living target of spell 31 goes to the
  immunity's way out (7A1F0h).
  The manual's limit, undead of no more hit dice than the caster's level, is
  `hold_undead_level` (with "Spells and psionics as the manual describes them"): DSCLOG's
  `HOLD_HD_SITE` over the undead's `test word [bp+0Eh],100h` (7A345h), which
  makes that test and its jump itself, and for spell 31 sends an undead whose
  level (its sheet's, as 5E85Fh has it: a human's +24h, else its classes'
  highest; a classless one's +24h) is above the frame's [BP+14h], the cast's
  level, to 7A1F0h too.
- **The save modifiers** (79D3Ch: [BP+6] the target, [BP+14h] the spell,
  [BP+16h] the caster's level, [BP-6] the target's level, SI the modifier):
  the target's level comes from 508h:2Ah (5E85Fh), 0 for a creature with no
  class (+21h..23h all 0), though its hit dice are at its sheet's +24h. With
  "Spells and psionics as the manual describes them", `classless_save_level` puts DSCLOG's
  `HD_SAVE_SITE` over its `mov [bp-6],ax` (79D8Ch): such a creature's 0 made
  its hit dice (Dismissal, Cloudkill, Scare and Color Spray read it), and
  `color_spray_level` DSCLOG's `SPRAY_SITE` over Dismissal's
  `cmp word [bp+14h],3Ch / jnz` (79F83h): Color Spray (spell 4) on a target of
  the caster's level or lower -100 (no save, even on a natural 20: `save_natural`), then
  Dismissal's test made in the handler (on to 79F89h, or past to 79F95h).
- **Cause Serious and Critical Wounds** (spells 113 and 128): their records'
  damage dice were 2d9 and 3d9, where the Cure spells (rolled by their own
  code) heal 2d8+1 and 3d8+3. The damage routine (76DA2h) rolls the base dice
  (+1Dh >> 3) plus the steps' dice (+1Ch >> 5) of the sides (+1Eh & 0Fh), and
  adds the steps' flat bonus (+1Ch & 1Fh), the steps being (the caster level,
  at most 10, + the adjustment, +1Eh >> 4) / the levels a step (+1Dh & 7), at
  least 1. `cause_serious` and `cause_critical` make them 2d8 and 3d8 with a
  step of +1 and +3 a 7 levels: one step at any level. `SpellDamage.flat` lets
  the dice log shows it as 2d8+1, not "+1 for each 7 caster
  levels".
- **Absorb Disease** (power 147): its case in the effect handlers (80F5:089Eh,
  7943Eh) ran on into Strength's (79470h: 1d6 STR, effect 43h, the psionicist
  its target), and jumped there too when the target had no disease.
  `absorb_no_strength` and `absorb_end` send both ways to the end of
  Strength's case (794ACh: the flags it sets, then the handlers' end).
- **A missed magic arrow's power** (Wake alone): the shot's word 308h:7 holds the ammunition's spell + 1, which the hit casts and clears. The
  ammunition routine (5D3BAh) cleared only the plus (308h:9) as it began, so after a miss the next hit cast it: anyone's in the game,
  a thrown weapon's or a sling's with `plain_arrow`. `ammo_power` clears both there.
- **Bless and Aid's filter** (7B03Dh, 80F5:249Dh): whether one of the caster's
  side has an enemy within 28 sixteenths, measured from a point given by the
  creature's place (DS:669Dh + 20h a thing: x, then y at +669Fh), but the
  routine pushed the x twice. `bless_from_cell` makes the first push the y.
- **The fire elementals** (kinds 32 and 33): their resistance classes, in the
  monster kinds' table (3E45h:00A8h + the kind, 43918h), were 14 (+1 weapons,
  nothing from fire) and 13 (+2 weapons, fire hurting), the wrong way round
  (the clue book: lesser elementals +1, the others +2). `fire_elemental` makes
  them 15, a class the game has and no kind used (+2, nothing from fire), and
  14. DSCLOG's SEG_MOVE copies the table, so the change goes with it.
- **Cloak of Bravery** (Brave, effect 9): the saving throw's modifiers
  (79EBDh) give it +4 and use a charge only against a spell whose record has
  100h in its +11h word (80F5:25A0h), which none had. `brave_fear_*` set it on
  the spells that make one Afraid (effect 17): Scare (21), Fear (43), Cause
  Fear (78; a Cloak of Fear's too) and Insect Plague (132); Spook (200) has it
  from DSCLOG's `NS_PATCHES`. The Loader's saves show the +4 (`FEAR_CATEGORY`).
- **Scare's save** (spell 21, in the save modifiers' routine, 80F5:119Ch): a target of 6th
  level or more always saves (+100); below, the usual save only for a priest (7C01Dh) whose race
  (the sheet's +18h) is 3 and is 4: "cmp 3 / jne fail" (79FEAh), then "cmp 4 / je save"
  (7A011h), so everyone below 6th failed (-100). `scare_elves` makes the first "je" to the save
  (7A01Dh): an elf or half-elf priest saves as usual, as AD&D's elves, half-elves and priests
  resist fear (found by yuan-ti). None of this ran before `scare_save`: Scare's record's save byte
  (+1Fh, 4222Fh) was A0h, bit 0 ("a save allowed") clear, and the saving throw (79A71h) answers
  "not saved" at its first test (79A89h) without it, before the modifiers. `scare_save` sets it
  (A1h, as Charm and Hold Person's). Seen before it: Scare on a 7th-level fighter, no save rolled
  ([log](../playtest/logs/2026-11-08-scare-no-save.md)).
- **Negative Plane Protection** (effect 42): an undead's negative-energy touch
  (element 100h) on a creature under it (7A7C5h) uses a charge, then the
  target saves (79A71h) as against Vampiric Touch (27h), whose record allows
  no save (+1Fh bit 0), so it never stopped anything. DSCLOG's `NS_NPP`
  (replacing "add sp,4 / push 6 / push 27h" at 7A7E9h) makes the save itself,
  through its stub (5B8:2Fh) with the game's arguments, Vampiric Touch's own
  record's save byte made 21h (a save against paralysis, poison and death) for
  that call only and put back as it returns, and goes on at 7A7F9h with the
  charge's two arguments taken off and AX the save's. Saved, the game stops the
  touch and gives the undead 2d6. The dice log names a save against 27h made
  from DSCLOG's code the protection's (`game.NPP_SAVE_RECORD`).
- **Acid** (effect 1, Acid Arrow's): the game burns its owner 2d4 as each of
  its turns starts (577CEh calls 781ABh, the roll at 781D3h; Wake's 81841h,
  81D38h), until the effect's time is up: seconds on DS:[9B72h]'s clock (60 at
  each round's start in a fight), 20 a caster level and 1. So it burned once
  too often when the target's turn was still to come in the cast's round, and
  never while the target got no turn (Paralyzed). The book has one burn in each
  later round, a round for every three levels. `acid_turn` (781D1h, Wake's
  81D38h) jumps over that burn, and DSCLOG burns at each round's start.
  `ACID_ROUNDS` (76525h, in the routine adding an effect) makes an Acid's
  seconds its full minutes as charges (at most 127); `ACID_ROUND` (5741Dh, the
  start of the routine starting each round, before its initiative) spends one
  for each creature with Acid: 76803h, which spends an effect's charges (the
  entry's +8) and calls its handler (Acid's 7897Bh: 2d4 acid, the damage named
  Acid Arrow), through its stub (DS-0C7h:57h), the way back in a frame the
  overlay manager can fix up; `ACID_USE` (76808h) has any other call spending
  Acid's (the game's on chance events) return at once. The burn's damage is
  Acid Arrow's, whose record would put Acid on again at the caster's level (a
  new entry, burnt in turn): `ACID_BURN` (78982h) notes a burn and `ACID_ONCE`
  (78DEFh, where a spell's damage puts its record's effect on) answers "none"
  once. The dice log shows the rounds (`Acid Arrow burns 3 rounds more, 2d4
  at the start of each`) and each burn. Up to 3.0.9 both burns counted, two a
  round ([play log](../playtest/logs/2027-01-02-acid-arrow-burns.md)).
- **Berserk and Confused** (effects 3 and 11): on a computer-run turn the
  game rolls the creature's side (its creature's +1Dh) anew (8053:000Eh), and
  when the effect ends (7872Fh) only a charm (10) had its side put back, from
  the sheet's +3Ch. DSCLOG's `NS_SIDE` (over the end routine's "jmp 788BBh",
  78785h, where an effect has no case of its own) sends Berserk and Confused
  to the charm's case (787E9h).
- **`charm_end_foe`** (787E9h, Shattered Lands): that sheet calls the guards of the pens' fountain, and
  others whom a script sets on the party, bystanders (4). One whose charm or Domination ended took no
  more part in the fight. A 4 now becomes 2 (a foe) while the fight word (377Eh:19h) is up. Wake of the
  Ravager keeps the side in the effect's own record (+256h) and needs nothing. `test_charm_end_foe.py`.
- **The computer's walls**: the AI's cast (6466:0000h) gives a spell's two
  points the chosen cell's middle (5A38Ch, four pushes), and a wall (a record
  whose target, +0Ch, is 2) is as long as its points are apart: one point.
  DSCLOG's `NS_WALL` puts the points 32 sixteenths either side of the cell,
  across the line from the caster (along an axis, or the diagonal, whichever
  the line is nearest), so a wall four cells long; other spells as before.
## Other bugs in the game's program

([In the bugs fixed](GAME-BUGS.md).) Bugs of the program that no spell is in, mended whatever the rules, each by a patch of
`gamepatch.py` (the sequel's in `ravager.py`):

- **The creation screen's minimums** (67399h, far, `[bp+6]` the class count and `[bp+8]` the
  ability; its answer goes to `DS:4994h`): the game's own looked each creation class (the sheet's
  +21h, 1-8) up in the table at `338:180h` (a word, the prime requisite, then a byte) and gave 17
  for the prime requisite, the byte (9 to 14) for any other score. `least_scores` replaces its 104
  bytes with `dos/least_scores.asm`: a nibble a score for each class
  (`dos/least_scores_table.inc`, the manual's minimums, 0 none), the highest of the classes', 3 if
  none. It keeps the two `mov dx,338h` at +1Eh and +42h where they were: the overlay manager fixes
  up their segment. The table at `338:180h` is left as it was, as the dual-class check (86E94h)
  reads its prime requisite. `game.CREATION_MINIMUMS` is the same table for the dice log;
  tests/test_least_scores.py runs the routine and checks both.
- **A thief skill for the whole party** (who 7FFEh; 801BDh, from REQUEST 3
  and the trap's REQUEST 7 at 80A9Dh): each standing member's chance
  (8023Bh, the same routine the roll uses, so with the Loader's skill rules)
  is weighed against the best so far, which starts at 0 with the member 0, but
  "cmp [bp-2],dx / jna" keeps the lower, unsigned: nothing is, so member 0
  always rolled. `party_best` makes it "jge" (80201h): the highest chance above
  0, else member 0 as before. A named character skips the pick altogether.
  Found from CalvinRodo/yuan-ti's notes.
- **An archer's pointer** (1D66Ah, the pointer's form in a fight: 6003 the
  sword, 6004 can't attack, 6005 the missile, 6006 can't shoot; the missile
  test 1D5AEh): a missile weapon ready (41BE:89h), arrows for it (41BE:75h)
  and the range, then, in a fight, none of the round's melee swings (+1ABh of
  the round's tables at 37BDh, a byte a combatant) or shots (+181h) made. The
  weapon attack routine (5883Ah) counts the shots at +181h, makes it 63h once
  all are made (58C45h) and lets another go while it is under 63h, so after a
  shot that killed the pointer said "can't" while a click still shot.
  `shots_left` makes the shots' test "cmp ...,63h / jnl" (1D657h); the melee
  swings' stays (no shooting after a swing).
- **Random monsters** (REQUEST 8, 80BE4h; scripts 99 and 106): `MONR` 1 of
  `RESOURCE.GFF`, 42-byte records {region, 10 x {OJFF, strength}}. With a ≠ 0
  the count is 2 x the party's strength / the monster's, 1 to 6, but the slot
  search leaves SI one past the match and "idiv word es:[bx+4]" (80CD8h) reads
  the next slot's strength: the next record's first OJFF after the tenth, and an
  empty slot's after the last in the records with nine or seven (regions 6, 13,
  14, 27, 39, 40, 44 and 255). No zero divisor: in the shipped data every
  strength is at least 1 and the empty slots are (0, 1), so the count is only
  wrong. `monster_count` makes it [bx+0], the match's own.
- **Resting kills the Poisoned after the cure** (the rest, 8066Dh, overlay 5E8h; its one caller
  62C2Ch, a fire ring, mode 0). Pass 2 takes each member's effects as a bitset (598:25h = 76944h,
  at 8075Dh, into [BP-0Ah]), then casts the free cures (809A2h -> 5B8:20h: Cure Disease, Remove
  Curse and Remove Paralysis for the best Okay cleric and druid of 5th level or more, Neutralize
  Poison for a druid of 7th or more), then kills the Poisoned (bit 35, `test byte [bp-6],8`,
  80963h: 1000 damage) from the bitset read before the cure, so the druid's cure saved no one
  (verified: [log](../playtest/logs/2026-11-09-rest-poison.md)). `rest_cures_first` (80765h, 136
  bytes) and `rest_cures_loop` (80984h) move the seven casts (near calls, no overlay fixups in
  them) ahead of the read, their `nop`s paying for two jumps: the loop's jump goes to the casts
  (80768h), which end with `jmp 80758h` (the read), which goes on past them (`jmp 807EDh`). The
  STR test (80929h, Diseased) reads the same bitset, so a disease cured at a rest gives STR back
  that rest. Mode 1 (the scripts' rest; never called in DSUN.EXE) still kills the Poisoned
  (its removal, 80808h, comes after the read).
- **A talk menu of 14 lines or more, and one with no line on** (`menu_command`, both games: 0CB8Bh to 0CC23h in the menu command 0CB5Bh,
  the sequel's 0F1DDh to 0F275h in 0F1B8h). Each line's place in the script goes in a table of 12 words (27Dh in the scripts' data segment), and
  the words after it (295h on) are the places the running scripts go back to, one a depth. The 13th line's goes over
  depth 0's, which nothing reads, and the 14th's over the outermost script's. The window takes ten lines at most and
  answers only those, so a place past the 12th is no longer written. Found by ElWardoLoco (Preserver Engine)
  ([log](../playtest/logs/2026-12-24-long-talk-menus.md)). A menu with no line on asked its window for an answer for ever. Now it
  prints the strings END (what was said waits for its click) and CLOSE, then sets 326h as command 31h does, which ends every running
  script ([log](../playtest/logs/2026-12-30-stuck-talks.md)). The words DOS relocates stay in their places, so the block jumps over two of them.
  Test: `tests/test_menu_paging.py`.
- **A last foe killed by a weapon that casts a spell** (the Obsidian Chatkcha +1's Produce Fire, both games). The
  spell ended with the game's clearing of the dead, before the attack's own end ran their scripts, so the death counted
  for no quest, and the fire's damage gave the kill's experience again. Once a weapon has cast, `dead_held` is set
  (`SHARED_dead_held` in `dos/shared_routines.inc`) and three patches keep the list of the dead for the attack:
  `dead_leave` (587A1h, the sequel's 5CDE7h) takes nobody off the map before the attack's end, `dead_listed` (586E4h,
  5CD2Ch) gives no second kill for one already on the list, and `attack_over_*` (57CD6h, 1E069h, 20175h and 2099Eh;
  5C0E9h, 20F9Ch, 239DEh and 24266h) ends the wait. A foe the fire kills on a later turn still counts for nothing, as
  with any cloud or wall. [Log](../playtest/logs/2026-12-24-fire-weapon-deaths.md). Test: `tests/test_dead_held.py`.
- **Nine more of the program's bugs**, found from Shattered Lands Enhanced's list of the bugs it keeps and
  read again in DSUN.EXE. [The report](../reports/enhanced-kept-bugs-2026-11-29.md) has each one's place,
  both games' patches and how it was checked. The comments in `gamepatch.PATCHES` and `ravager.PATCHES` say
  what each changes. Tests: `tests/test_enhanced_fixes.py`, `tests/test_menu_paging.py`.

  | The bug | Patches | Games |
  |---|---|---|
  | A free attack's two questions were asked of the combat records' indices, not the handles | `free_attack_striker`, `free_attack_mover` | both |
  | A creature sent to another measured to the square (Y, Y) | `order_target_x` | both |
  | The recent spells' panel dimmed a psionic power by the power plus its icon's offset | `recent_psionic` | Shattered Lands |
  | A talk menu's paging was never set back | `menu_page`; the sequel's `menu_page_up`, `menu_page_down` | both |
  | A halfling's +1 came for a sling or a staff sling alone. It now goes by the item type of the attack's weapon (`game.halfling_shot` for the dice logs and the THAC0 shown) | `halfling_range`, `halfling_sling`, `halfling_sling_types` | both |
  | Extra Hit Points' renewal took off a neighbouring record: the record's +9 it counts by is the hit points given, and each renewal goes in front of the owner's records. The renewal is left out. The sequel's case for it now does Return to the Earth's end | `extra_hp_ends`; the sequel's `dust_case`, `dust_ends` | both |
  | The thri-kreen bite's race was read only for a person | `kreen_bite_race`, `kreen_bite_test` | Shattered Lands |
  | A spell's area, laid out piece by piece, left out each square where a creature stood: its test of the walk map's figure bit asked for 1 where the bit is 20h | `area_over_figures` | both |
  | A number's label ended a byte early, so View Character's `EXP: ` lost its space | `label_end` | both |

  The bugs of that list still left alone, with what a change would have to do to reach
  each, are [DEVELOPMENT-INTERNALS' list](DEVELOPMENT-INTERNALS.md#the-games-bugs-left-alone). **A patch may move a DS offset
  but never an overlay's segment word**, which is fixed up as the overlay loads: the sequel's first menu patch
  froze its talk ([the research note](../playtest/RESEARCH-CODE.md)).

## Worn items, the gladiator's armour and Psionic Blast

([In the bugs fixed](GAME-BUGS.md); found by OpenDS, checked in
DSUN.EXE with yuan-ti's notes; Psionic Blast from yuan-ti's issue #129.) One DSCLOG interrupt
(`INT 81h`, `PROBE_WORN`), told where it was called from by its return address:

- **Ability items.** The ability routine (7B758h, `80F5:2BB8`) goes through every item the
  creature has (the list `A0:1A2D` makes) and applies the ability byte (+0Fh, FAh-FFh) of each,
  with no look at its slot, so a ring or gauntlets in the backpack counted. Its read of that byte
  (`mov al,es:[bx+0Fh]`, 7B8ABh) is the interrupt: the byte only for an item in a worn slot
  (+11h below 14), else 0, which the routine's switch passes over.
- **The gladiator.** The AC routine (58DD3h, `612E:2113`) takes a fifth of the gladiator level
  off after its items, for the sheet's gladiator flag (+12h 40h) alone. Its test (`test word
  es:[bx+12h],40h`, 58F86h) is the interrupt: ZF clear only when the creature also wears armour
  (`ARMOUR_WORN`: an armour piece on the arms, legs, head or chest, not a shield, bracers or a
  robe), so the game's `jbe` passes the bonus by otherwise. `THORNS_AC` and the Loader's
  `GameData.counted_ac` (`armour_worn`) count it the same way.
- **Psionic Blast.** The effect routine's case 169 (796CBh, `80F5:0B2B`), for a target that
  failed its save, takes its hit points down to a fifth of its most (the loss in `[BP-18h]`, the
  damage routine 79A01h dealing it), then `or byte [si],1` (79707h). That OR is the interrupt
  (with a NOP): it does it, and for target DI 0-3 (the party's combatants) adds the loss to the
  header's `BLAST_HP` (+1814, a word each). `psiblast.BlastWatch`, in the dice log's pass, gives
  each loss back once the fight flag has been down `FIGHT_OVER` (2 s), up to the member's most
  and only to one still Okay (one Out Cold or dead was put there by something real), writes a line
  ("Cilla shakes off Psionic Blast's imagined wounds as the fight ends: +23 HP, now 30/38"), and
  clears the field; a game loaded (the clock gone back) clears it with nothing given.
  **Knocked out, not killed:** the damage routine kills a creature when the
  damage reaches its hit points + 10 (status 5; 8 for 10000 and up, Disintegrate's), else knocks
  it out when the damage reaches its hit points (status 3, 0 HP). Its death test, `cmp ax,dx`
  (5860Bh, 612E:194Bh, before a `jg` to the Out Cold case), is the interrupt too (`blast_knockout`): for a
  party member with hit points still in `BLAST_HP` and damage under 10000, the flags of
  "greater", so the blow knocks it out. At the fight's end one Out Cold gets the hit points back
  too and is woken (status 1, as the game wakes a creature at 7C1F9h); one Dying or dead gets
  none. Verified in play (no log kept).
- **The champion's body** ([the champions' bout](#the-champions-bout)): where the game makes a
  Dead Body for a creature dying with things on it, the object number is asked of the interrupt.

The five places are told apart by the return address (`WORN_AC_RET` 22C8h, `BLAST_RET` 0B69h,
`KO_RET` 194Dh, `BODY_RET` 2754h, else the ability routine's), so the one vector serves them
all.

## An archer's last arrow and a dry quiver

([In the bugs fixed](GAME-BUGS.md#sides-and-blows).)

**What the game does.** The weapon attack routine (5883Ah) cuts a shot's attacks ([BP-8]) to the arrows left (5899Ah; "Out
of ammo" with none) and, once that many are made, writes 63h to the attacker's +181h (58C45h),
which ends the turn (5844Eh). A kill with attacks left lets anyone go on (the caller's loop), so an
archer that killed with its last arrow lost a turn any other kill keeps. And the loop counts on from the
shots already made this round ([BP-0Ah]; the sequel's [BP-0Ch]), but the cut was to the arrows left alone:
with one of two shots made on a foe that fell and an arrow left, the second was never shot (#1686).

**The mend:**

- `AMMO_CAP` (5899Ah) cuts to the shots made and the arrows left together, for everyone, and keeps
  the round's attacks before the cut.
- `AMMO_TURN` (58C38h) compares a party member's attacks made
  with them, so the turn goes on after a kill with the last arrow. Monsters are as the game has them.
- The `AMMO_OKAY` sites (5843Fh, 584A4h, 5850Eh) make the attack command's "target still Okay" tests answer "fallen"
  for a party member whose volley its quiver cut short, so it keeps its turn against a target still standing.
  `NEW_AS_OKAY`'s jbe/ja are kept in the same patches.

**Not under Computer Control** (the creature's flags, bit 20h of +21h; the sequel's +18h). When nobody is in reach the computer
(57E67h) shoots the first missile weapon it finds (5AE08h, its arrows not looked at). With the turn
kept it did so for ever, with the quiver empty ([log](../playtest/logs/2026-12-23-fight-freezes.md)) and with
an arrow left and as many shots made already ([log](../playtest/logs/2026-12-26-charmed-last-foe.md)). There the turn ends as in
the game. The computer already draws a melee weapon and walks up when it can reach a foe.

The count over the archer: [the quiver's
count](DEVELOPMENT-SCREENS.md#names-over-figures). Verified: [log](../playtest/logs/2026-11-14-quiver-turn.md). Tests: `test_quiver.py`, `test_gamepatch`'s
`test_new_counts_as_okay`.

## Three limits in the game's code

(In the bugs fixed: [effects](GAME-BUGS.md#effects-that-did-the-wrong-thing), [fights](GAME-BUGS.md#sides-and-blows),
[the spell sign](GAME-BUGS.md#numbers-and-pointers-on-screen).) Found by ElWardoLoco in matching the games' routines for the
Preserver Decomp, read again in both games' code here. Byte patches in the program itself, no helper code (`gamepatch.py`, `ravager.py`):

- **`timed_events_full`** (3267:020Dh, 27C7Dh; the sequel's 2C5C9h). The timed events are a list sorted by time, 17 bytes each (time,
  kind, owner, handle; far pointer DS:2FBEh, count DS:2FC6h, most 100), and an effect's end is one of kind 7. A full list dropped
  the new event. Now the first event of kind 7 ends at once by the game's own routine for ending one early (27A7Ch; 2C3D2h), and the
  new one takes its room. An event with the new one's own time is passed over, or Bless on a party would knock itself off the
  members it had just reached. With no event of kind 7 due at another time (none at all, or all 100
  tied with the new one), the new event is still dropped, as before. The list can't grow: it is a fixed block with the next
  segment right behind it, and other code (77422h) reads it directly.
- **`spell_queue_full`** (790D2h; 65591h). Spells set off by a hit wait in a list of six (the last one's number DS:1E74h, FFh with none; the
  sequel's DS:0915h) until 78FFAh casts them. A seventh called the routine again with a stand-in spell, which found the list full too,
  and so on until the stack ran over the game's data. It is now left out. The items' twin (7911Eh; 655E4h) comes through here for its own seventh.
- **`use_sign_own_plus`** (8B13Ah; 9943Fh). The box's spell sign (button 3BC9h) is off for some powers on an item with a plus below 0. The test
  took the plus from the item whose number is this one's *type*. It now reads the item's own, as the game's second copy of the test does
  (8B4CDh; 997D2h, for the box put back after INFO). No item in either game's own records has a plus below 0, so it was only seen with one made in memory.

Verified in both games: [log](../playtest/logs/2026-12-23-three-original-faults.md). Tests: `test_original_faults.py`.

## A fight against a charmed companion alone

([In the bugs fixed](GAME-BUGS.md#sides-and-blows).)

Whether a fight goes on is asked at each turn's end and each round's start (594DFh; the sequel's 5DC24h). It goes through the
combatants and lists the living creatures of a hostile side near each and in sight (56CC0h; 5A920h: 24 squares, each entry
the distance and the thing). A member under Domination or a charm (Controlled in the sequel) stands on the foes' side, so it was
enough to keep the fight going when nobody else was left. Domination lasts 5 rounds in the game, its caster dead or not, and nothing
in the game ends a charm early except the end of a fight. Byte patches in the program itself, no helper code:

- **`fight_over_charmed`** (59537h; 5DCD5h). One of those listed must be a thing past the party's four, or the fight is over. The
  fight's end (57291h on) takes the charm off and gives the member its side back, as it always did. In the sequel both sides look, so there
  a member on another side than the party's looks for nobody, nor does a dead foe or ally, and a foe that sees a member of the party's
  side still keeps the fight going. The middle of each loop is written again, shorter, to make room; the rest is as it was.
  Since 3.0.1 a member with status 3 or more (Out Cold, Dying, Dead) looks for nobody either: with three of the party down among the
  guards, the fourth, far off, was given turn after turn (rounds 13 to 16 in the play).
- **`end_move_waits`** (1C84Eh; 1FED9h). The window that opens by itself when the one whose turn it is can't walk any more now asks the
  list of enemies at 1 square first, and stays shut if there is one and a strike is left (the turn flags' bit 1). The second call
  into the list's overlay is kept where it was: DOS relocates its segment word.

- **`charmed_defeat`**, with **`charm_kept`**, **`charm_asked`** and **`charm_noted`** (59D89h, 78A04h, 59D44h, 59D4Fh; 5E662h,
  85FAFh, 5E61Dh, 5E628h). A fight's end cleans everybody first (789D4h; 85DE0h), then gets the members up and asks whether one of
  them stood, Okay or Stunned with a hit point left (59D20h; 5E5FAh). If none did, the party has lost (DS:116Ah; 13FBh). The
  cleaning took the charm off, so a member who had just fought for the foes counted. The charm is now left to the second routine,
  which notes it and doesn't count its owner while a foe on the area has hit points. The Loader's autosave waits for the map, which
  a defeat never brings back. Source: `dos/charmed_defeat.asm`. Test: `test_charmed_defeat.py`.
- **`power_on_self`** (5A7F4h; 5F4B2h, with `power_on_self_far` at 5F502h). The computer draws one of its psionic list's powers and
  aims it at the foe it was given (5A773h; 5F404h), whatever it is. A power outside `ATTACKS` now gets its user for a target, for
  the clear line, the distance and the casting. The room came from the game's pushes of the four coordinates, made shorter. Source:
  `dos/power_on_self.asm`, `dos/rav_power_on_self.asm`. Test: `test_power_on_self.py`.
- **`web_time`**, **`web_time_entry`** (764BCh, 7652Dh; 7FA3Dh, 7FAAEh). Where a creature is given an effect, a Web's (spell 24)
  gets a time by the creature's STR of the moment: 180 seconds for 18 and more, 300 for 13 to 17, none below. Source:
  `dos/web_time.asm`. **`area_holds_*`** (760C4h to 76166h; 7F5DBh to 7F6C9h): the four areas that hold (Grease, Web, Solid Fog,
  Entangle) do nothing while no fight is on. Test: `test_web_time.py`.

What a fight's end takes off the party (59D20h, 789D4h; 5E5FAh, 85DE0h): Paralyzed, Stuck and Charmed, and in Wake the
limits after Raise Dead (41h to 44h). The Loader puts Raise Dead's back ([Weakness](DEVELOPMENT-RULES.md#bleeding-and-raise-dead)). Whoever
is Out Cold gets up with 1 hit point and summoned creatures leave. Every other effect, Bless among them, keeps its time and runs down on the
map.

A web's squares, like a cloud's, block sight for spells, slings and bows (80h), so two sides on either side of one can't shoot.

Verified in both games: [log](../playtest/logs/2026-12-26-charmed-last-foe.md); the fallen and the window in Shattered Lands
([log](../playtest/logs/2026-12-27-sl-faults-third.md)). Tests: `test_fight_over_charmed.py`, `test_end_move_waits.py`.

## A fight with the last foe in a cloud

([In the bugs fixed](GAME-BUGS.md#sides-and-blows).)

The same list of living foes in sight (above) is what a cloud emptied: Produce Fire, Wall of Fog and the like mark their squares as
blocking sight (80h in the area's square map; a wall is C0h), so a foe inside was seen by nobody and the fight ended round it. Byte
patches in both programs, no helper code:

- **`fight_in_cloud_from`, `fight_in_cloud_to`** (56D4Ch, 56D6Eh; the sequel's 5AA20h, 5AA45h). The list hands its caller's mode on to the
  trace of sight. `fight_over_charmed` asks with 2, everybody else as before with 1.
- **`fight_in_cloud_trace`** (1A4FFh; 1C993h). Asked with 2, only a square both blocking and taken for good (80h and 40h, a wall or a closed
  door) stops the trace. A body in a cloud has those bits as well, but is marked as a creature's (20h), and passes.

What a creature or a player sees, and may aim at, is unchanged.

Verified in both games: [log](../playtest/logs/2026-12-27-wake-playtest-faults.md). Tests: `test_fight_in_cloud.py`.

## Graphics disappearing in a busy area

The bug as a player sees it: [the game's bugs, fixed](GAME-BUGS.md#pictures-and-memory).

How: the game's picture cache (`DSUN.EXE` 25FA6h, the slot for a WALL or BMP chunk) has 300
slots, each 16 bytes: a picture's number, length, place in the store, memory and flags. The count
is at DS:1F84h, and no slot is given back until a region loads, so at 300 a new picture got no
slot and wasn't drawn. DSCLOG's `PIC_REUSE` changes nothing below 300 slots, and is always on (a
fix). With all 300 taken, four sites (`gamepatch` "pic_full", "pic_place", "pic_count" and
"pic_fail") do this:
- `PIC_FULL` (26009h) picks a slot to reuse. It must be out of memory (flag 2 clear) and named by
  no wall (the walls' slots at DS:574Eh) and no map thing (+0Fh). A slot the Loader let go
  (`CACHE_STALE`, FFFEh) is taken first; else the first free one, the search going round from the
  slot after the last reused, so the oldest reuse goes first. With none free, no slot, as the game.
- `PIC_PLACE` (260CCh) puts the reused slot's picture in the first gap in the store it fits (the
  other slots' places and lengths, the STALE ones left out), else past the furthest end.
- `PIC_COUNT` (2612Bh) gives the reused slot's number and leaves the count at 300.
- `PIC_FAIL` (25FD0h, the loader's "no picture") lets a reused slot go again (STALE, not in memory)
  when its picture's read failed: it holds the new number but the old place, and would otherwise be
  read from the wrong place later.

`pf_count` counts the slots reused, for the tests
(`test_dsclog`'s `PictureSlotTests`) and playtests (`playtest/slotcount.py`; the log is
`playtest/logs/2026-11-09-picture-slot-reuse.md`).

**After RESTART** the slots weren't given back either: the map opened from the title (1CC55h, a new game or a save)
isn't an area load. From the slave pens 209 slots stayed taken, and the arena's pictures came to lie past the store's
end: one can't be read back once it is let go, and each try keeps the memory it took, so the 60,000 bytes for pictures
ran out and figures, walls and ground went from the map until a load or another area. `pic_restart` has 1CD61h call
the area load's own flush (2368Eh) first (`tests/test_restart_pictures.py`). The sequel's map gives them back as it closes.

The picture store the
[party's outfits](DEVELOPMENT-GRAPHICS.md#what-the-party-wears) fill is a different limit.

## The game's script bugs

([In the bugs fixed](GAME-BUGS.md#people-and-quests).)

`dsloader/scriptfixes.py` changes the Loader's copy of the game's scripts (GPLDATA.GFF). A repair is made only
where its script holds the expected bytes. Most are a few bytes in place. Tests: `test_scriptfixes`.

A repair longer than the bytes it replaces runs from after the script's end:
an exit first (a script that ran off its end still stops), then the new bytes
and a jump back; the old bytes become a jump there, padded with exits. The jump
is 64h, as the Loader's other script changes jump (yuan-ti uses 12h, which the
game's scripts never do). A lengthened test takes its IF along, so the branch
follows it as in the game's. Addresses in the new bytes written from their own
start (`relocate`: the grate's his-or-her) are moved by where they land.

**The repairs from OpenDS** (its darkfix, as yuan-ti lists them in `GplRepairs.cs`, each checked against the GOG
file). Each re-points one trigger or call:

- Darkhold: the triggers that story events re-register to script 200 at 909h (a lone exit) go back to their
  handlers (scripts 41 and 203: look text; 195: the portcullis guard's attack).
- The Lava Rifts: the ranger's re-armed sight trigger goes to his handler (script 100 at 445h, not the hermit's at 56h).
- Linara's talk after the extract calls her menu (script 68 at 209h).
- Script 46's first menu (the leader's "Who are you?", called from 313h) had Goodbye jump to the arrest at 898h
  while its other replies return to the caller (the templar's accusation at 31Fh, then the second menu). It now
  jumps to 583h, the routine's return (a same-length edit of the reply's jump word at 57Eh).

All are past the slave pens, so [unverified](DEVELOPMENT.md#unverified). Left as the game has them: starting the
final battle's stages without their pause (yuan-ti keeps that off too: with the game's clock running the stage
gate waits its window out), Alhena (flag 123 is the wagon train's alarm), Keldar (script 48 puts Dagolar where the
disguised creature stood, not on the party's square) and the Hound Necklaces (script 55's "life force drains
away" is deliberate). [The OpenDS cross-read](../reports/opends-cross-read-2026-11-16.md#6-the-changelogs-account-2026-11-17)
has the evidence, and what else is left undone.

**The arena's bound prisoners** are two, both with portrait 118 and script 5. Object 318, the "Tied-up Prisoner", is Semyon
(freed: 280, or the "Delirious Man", 319, without water). Object 1202, by the vulture's post, has no name: he dies when
watered or untied, and his body (1258) has the ring (`ring.py`). Before Semyon has had water,
his mumble (65Eh, one of four lines at random) can be "I... I... who are you?", which offers the party's name
(the talk's flag 6). That reply (701h) only mumbled again and never took the flag off, as his other one-off
replies do theirs, so the talk could go round in circles. The repair (`PRISONER_NAME_NOW`) takes flag 6 off
and gives his plea for water, the game's line (6D8h). Seen in DOSBox:
[log](../playtest/logs/2026-12-06-arena-prisoner-name.md).

**Race, sex and class read from the wrong record.** Some checks read a character's field (race 20, sex 21, the flags word 17)
straight from the active member's object (8025h, or the actor's, 8026h). Its combat record holds none of them, so they read 0. The game's
scripts elsewhere read them through field 71, the combat record's pointer to the character's (`8025 02 47 15`, some thirty times), so
the repair adds the `.71`. yuan-ti found script 31's, and a sweep of every script found the other four:

- Script 31 at 3Bh and 254h: the halfling's greeting and insult.
- Script 42 at 121Eh and 154Ch: sex, for "wo"man and "her" purse.
- Script 80 at 8D7h: a thri-kreen hears the bell.
- Script 203 at 101Bh: a thri-kreen gets "your help".

**The ranger's tracking** (script 210, region 8's bodies; yuan-ti's). The score is WIS, plus 1 above ranger levels 2, 5 and 8,
plus 2 for a flag, plus half the level. Success gives the party 75 XP a point of it.

- 5FDh tested the ranger bit (200h) of the flags word, read directly as above.
- 60Ch, 622h and 638h tested `class & 200h` for each class, where a ranger's class code is 13 to 16: now `> 12 and < 17`.
- 6CCh succeeded on `score < RAND(20)`: now `RAND(20) < score`.

**The slave pens' sewer grate** (script 137; yuan-ti's but for the last two).

- A65h ended the search for a weapon in hand on `lflag[3] == 1`, which was just set to 0, so "hack the lock
  off" never came up: now `== 0`.
- 9E0h's hack says his or her as the pick does. A14h's
  successful hack sets flag 505 and prints "The grate opens." as the pick's does.
- Its attack trigger (B49h, registered by MAS 41 on the grate, object 1234) "breaks the lock" when the target's field
  43 is below 220. No record the grate can have has that field (the character record's +8, most hit points, and the
  item type's +6), so it read 0, and always broke. The repair at B5Ch rolls `RAND(30) < STR` instead, the rip's roll (AA6h), so "fails to
  damage the lock" can come.
- The weapon search (A79h) looked in the right hand only. It now takes the first item in either hand (slot
  3 or 10) that is a melee weapon. The scripts can't read an item's type: no item field leads to it (fields 0-99 and
  the kind's 72,0-99 tried in play; field 72 is the item's kind, +0, and 85 its slot, +11h). So the test leaves out each kind held
  in a hand whose type has no melee bit (+00h & 1): bows, slings, chatkchas, shields and the Storm Ring, the game's
  and the Loader's (`scriptfixes.NOT_MELEE`, which a test checks against SEGOBJEX and IT1R). With no weapon to hack with, there is no "Hack the lock off."
- The search runs as the reply menu is made (command 49h, DSUN 5DF:140Ah, copies each item in turn into one
  scratch object, 2Bh, its number at 3923:35Fh). On a find the game named it (41h stores into 3923:361h,
  2Ch) and went round again, and that step copied the next item over it: the
  axe in hand was hacked with "his Bow". The repair leaves the loop at once on a find, to its RETURN (A96h).
- A failed hack said the weapon "breaks against the grate" and left
  it. The repair at A31h tests the weapon (2Ch) by the game's rule for a weapon breaking in a fight (`Game.item_breaks`):
  a plus or a spell (item fields 15 and 0), its type's 80h or a material above 3
  (field 4 leads to the item's type, whose field 8 is the material byte, signed),
  and it " rings off the grate, unharmed." Else come the game's words, and TAKE (5Ch) of one of that weapon from its
  holder (local big number 37) to 9999, as the game's scripts take items away. TAKE goes by the item's number, which
  items of a kind share, so it may take a spare from the pack rather than the one in hand.

**Quests that stuck, or paid twice** (yuan-ti's).

- The Rebel Mindhome's leader (script 204, Undermountain) gave the spiders' 5000 XP (gnum 16 and GPL 74, at 5C9h) at every
  talk once they were dead. The award sets flag 695 (5D6h), which nothing read: the repair runs it
  only while that flag is 0. Their "Have you killed the spiders yet?" while the spiders live is meant: told the
  spiders are possessed, or offered peace, the Mindhome still wants them gone.
- Region 9's messenger: MAS 9 at 63h registers his sight trigger (1Bh: entry 1 of GPL 133 on
  -1297, range 15, while flag 339 is 0) only if flag 245, the elves gone, is set
  as the region loads. GPL 58 sets it at 1Ah, 99h and CCh during a stay, so a party
  that never left and came back never saw him. Each of those sets now registers the
  trigger too. GPL 133 starts by clearing -1297's sight triggers (1Dh), so a second one can't run it twice.
- The Draj serf (GPL 60 at CD8h): region 38's way to region 10 takes the following serf along within 14. Left further
  behind he stayed, without his orders, and talking to him again ran the deal and gave a second
  obelisk gem (-1352). Now within 127.

**Pehtucl's ambush at the slave pens' fountain** (GPL 145, the Loader's own find).

- Having led the party to 60,94 (AFCh), he makes his guards at his square (E7Dh: command 25h,
  4 of object 90, the Arena Guard; E8Bh: 1 of 293, the Guard). Then he gives hunt orders
  (08h at E99h, E9Dh, EA1h), a no-orders handler (6Fh: GPL 74 at 100) and a sight trigger
  (1Bh: GPL 74 at 89, range 5) to -90, -293 and -37.
- A negative number is a kind, every creature of it in the region. So the pens' eight Arena Guards and two Guards
  from the region file, those still alive, came from across the map too.
- 25h makes a number by calling one routine (4251:0043h) for each in turn, with the same values. The game's
  other scripts give a creature just made its orders as local big number 40 (`89 28`:
  GPL 10 at 10Ch, 52 at F0Bh, 57 at A9Dh). So the repair (E7Dh to EDBh, a detour) makes
  each of the five alone and gives that one the hunt, the handler and the trigger. Pehtucl
  keeps his by his kind (-37: the pens' region file holds one, him).
- His one other kind-wide hunt, at 169h (the party back after escaping, flag 503), is left as it is:
  there the whole pens are meant to be roused. His refusals (898h, D43h) make guards
  and leave the rest to the alarm.
- **The alarm** (GPL 137, called at the ambush and by every guard's attack trigger in the pens). FB5h lets a yell go unheard ("the roar of
  the fountain masks his voice", flag 511 once) when the one yelling (local 44, located)
  is in the fountain's room, x 54-80 and y over 73. The party, a step behind Pehtucl,
  stands in the passage west of the room's wall (x 53-55, y 92-95), so a guard drawn
  there raised the alarm. The test is now `room or (x 42-80 and y over 90)`, that
  passage up to the wall at x 40-41. The room west of the fountain's, with the sewer
  grate, is shut off from it at y 89-90 and stays out. Its IF, to the alarm at 1081h, goes along.
- In play: [unverified](DEVELOPMENT.md#unverified) (the save `fountain-user` loads with the ambush about to fire).

**What the sweeps found.** One went through every RAND comparison and every bit test of a class or
level, and only the tracking's were wrong. A second went through every check on a
class or its bits, race, sex, item, weapon, thief skill or ability:

- Script 44 at 2F9h ("why don't you go bother someone your own size / else") asked
  `race != 2 or race != 6`, always true, where it meant `and` (the operator byte, D6h to D5h).
- Script 142 at 14B0h and 14C3h (the haystack: the scrying and mind-reading answers' flags, lflags 17 and 18) tested the
  class bits word `== 80h` and `== 100h`, which a multi-class preserver or psionicist fails. Now
  `(word & bit) > 0`, the game's form (script 67 at 1563h).
- Script 56 at 125h, Dagolar's slime book's "with magical training", masked the class bits
  with 417 (1A1h: psionicist, preserver, fighter and the air cleric, not the other
  clerics or druids), most likely a slip for 415 (19Fh: every cleric, druid,
  preserver and psionicist), which it now is. The book (object 2021) is in region
  27h with four Jars of Slime and a glyph circle (1366). A jar used on the circle
  is used up and puts a Tyrian Slime in it (56 at 96h, unless one is already within
  20). The book, read (56 at C0h), turns a Tyrian Slime within 20 into a Dagolar
  Slime that hunts the party, when the reader has the training, or drains the
  reader into it (10 damage) when not. With no slime near, "Nothing happens."
- Left as they are: two object numbers compared that no object file holds (script 10 at 352h, -261; script 195 at 35h,
  -144, which 195 also asks for by name, so likely made in play), and Hototo's "Where is Dagger, bug / woman?" (script
  132 at 198h), which tests race alone, but only after a sex test at B0h: a man is taken for Dagger.
- The other 67 object numbers are real objects (an item's +0 is its object's number negated: the grate's
  Bloodwrath, -1576, always hacks the lock). The thief skill checks (DO_ACTION 3)
  and ability checks (59h) each test the skill or ability their text names.

**The thief skill routine's effect tests** (DSUN.EXE 80425h, `-1000` to the situation). Slowed (effect 47, the list's byte 5
bit 80h) rules out picking pockets alone, as `game.THIEF_BLOCKED` has it. Item 2005 on the legs
would make moving silently certain and hearing noise impossible (80530h), but
the routine passes its item and slot lists swapped, so it never applies, and no
item 2005 exists in the game's data.

**Kurzak and Legcrusher** (`dsloader/kurzak.py`, always): Kurzak's call to the
arena (script 136 at 130h, "Legcrusher! Get gladiators!") and his talk's cases 2
and 3 as the party comes (script 141 at 6B4h and 70Bh: "I thought I was going to
have to send out Legcrusher", "I had to send Legcrusher after you"), case 4 (766h,
"I'm glad you listened to Legcrusher": he found them, then died) and his answer to
"Who is the half-giant?" (F29h), and Dinos's warning (script 139 at 218h, "before he
sends out Legcrusher") ask first
whether saved flag 797 is set: the Loader sets it once it sees Legcrusher (object 326)
dead. Not set, the game's lines; set, Kurzak's own for the missing trainer. Legcrusher
being off the map alone (before Kurzak sends him out, or after he fetches the party)
changes nothing. The fountain scene's own check of where he is still applies. The
first line of each becomes a jump (64h, the rest 67h filler never reached) to
code after the script's end that says one or the other and jumps back past the
game's lines, as `pensasks.py` does; the scripts do the rest as the game has
them. Dinos's script is `pensasks.py`'s copy by then, whose own jumps leave bytes that don't
read on: the places come from the game's script, and a line is changed only where the copy
still has the game's bytes. Tests: `test_kurzak`. Played with Legcrusher alive ([log](../playtest/logs/2026-11-05-champions-run.md)), not with him dead
(he must be killed at the fountain, and the party late for a fight).

**Legcrusher at the fountain** (the user's design, 2026-11-11): his fetching speech (136 at 31Dh,
"Kurzak told me to bring you to the arena. If ya don't go, ") becomes a jump to code after the
script's end (`kurzak.with_fountain`): LOCATE (09h) on his kind (-326) gives his square (locals
33, 34), and in `scriptfixes`' fountain zone (the room, x 54-80, y over 73, or the passage, x
42-80, y over 90) he says his lines, three windows (54h portrait 100, his; 0, the emblem, for the
narration in the game's words for a guard's masked yell, GPL 137 at FF2h; 100 again), each clicked, his
fields 74 and 75 are set to 2 (40h, as the guards' sight trigger does, GPL 74 at 2Bh), he gets the
ambush guards' orders (08h hunt, 6Fh GPL 74 at 100, 1Bh GPL 74 at 89, range 5) and the script
ends (31h); elsewhere the game's two lines, then back to 374h. Verified: [log](../playtest/logs/2026-11-11-legcrusher-fountain.md). Tests: `FountainTests`.

**Legcrusher's way home** (`kurzak.with_way_home`): as Kurzak sends him he gets a script to run whenever he has
no order (136 at 4D2h), by how far the call is (global number 136): 3, sent, he walks to the party and warns
them; 4, warned, he walks home (3Ch to 112, 16). Kurzak meeting the party himself sets 10 (script 141 at 7E7h and
908h), then 11 and 12 count down to his alarm, and the script had no case for those: he stood where he was, in the
gateway (99, 33) in one play. The case for 4 becomes a jump to code after the script's end that walks him home for any
number over 3. Verified: [log](../playtest/logs/2026-12-29-legcrusher-in-gate.md). Tests: `WayHomeTests`.

**Kurzak's time after Legcrusher** (`kurzak.with_patience`, `with_blow`; the user's choice, 2026-12-30): his speech sets the call to 4
and notes the clock (saved long number 4). At 4, script 136 at 17Dh sounds the alarm (GPL 137 at FA5h) once more than 60 game seconds have
passed, 120 with the Loader, whether he lives or not. It asks only while flag 497 is clear: the tiles west of Dinos's doorway set it, those
east of it clear it, so time that ran out by the fountain brings the alarm at the doorway. A full round of a fight takes 60 seconds. The pens'
script for somebody attacked (137 at 14A7h) sets the one attacked on the party at 14C4h: that command becomes a jump to code after the script's
end that first does what the speech does, if he is Legcrusher and the call is still at 3. Verified:
[log](../playtest/logs/2026-12-30-kurzak-alarm-after-legcrusher.md). Tests: `PatienceTests`.

**Kurzak's weapons** (`dsloader/kurzakweapons.py`, always; the user's design, 2026-12-22): his menu (script 141 at
A98h, copied after the script's end by `pensasks.with_asks`) has one more reply while flag 535 (he has been bribed)
is set and the party carries a broken weapon. The sale follows the flask's (1765h): the price, a haggle on a d20 under
CHA, "Give him the money?". A lost haggle sets a local of the talk (`REFUSED`, 13), so he doesn't offer again until the
party speaks to him anew. Verified: [log](../playtest/logs/2026-12-22-kurzak-weapons.md). Tests: `test_kurzakweapons`.

- **The party names a kind.** A break (DSUN.EXE 59E96h) makes the record type 6Bh, object 1210 (the game's Broken Weapon)
  and no value, keeping nothing of the weapon. The kinds are those `Game.item_breaks` lets break.
- **The stone pick's object** is 2746 (`icons.STONE_PICK`), with the picture of the Hot Springs' picks. Up to 2.21.7 the Loader's
  plain pick, a new character's, had 1210 too. TAKE (5Ch) and the transfer to Wake of the Ravager go by the object alone,
  so the two were mixed up. `icons.repaint` gives a saved game's pick the new number as the game runs, and
  `ravtransfer.own_picks` one in a save sent to the sequel, where it is the sequel's stone pick (628). While the game
  hasn't the Loader's objects open a pick has 1210, so the script still looks for one by its value of 8 (the query, 33h, can)
  and then leaves the broken weapon. The Hot Springs' picks (1381, 1382) are what the game's scripts dig with (MAS 6 and 35), so the Loader's isn't one of them.
- Local 13 (the game uses 0 to 12) ends the offer for that talk after a lost haggle.
- The missing-item watch takes a broken weapon's going as ordinary (`itemwatch.ordinary_loss`).
- **A talk's menu shows ten replies at most**: the eleventh on can't be reached, so his kinds are two lists.
- **A query answers yes or no, not a count**, and its last value runs on to the next bracket (`value == 0 > 0`), so close the
  bracket right after it.

**Mirlon after Pehtucl** (`dsloader/mirlon.py`, always; Daaki's report, 2026-12-30). Script 143 is his; everything goes after its end
with jumps, as above. What to know before a change there:

- **Is Pehtucl dead?** The distance command (80h) to object 37 gives 999 when he is nowhere on the map. Its first argument must be a
  variable that holds someone (`137, 37` the party's talker, `137, 38` whose trigger it is). With an object's number there the answer is always 999.
- His walk's script (1525h) runs whenever he has no order. Its last case (1591h) clears it with 62h, but went on to a walk to (0, 0), whose end
  ran it again. A 62h must be the last order given.
- Flag 498, that he leads the party, stays set: the guards raise the alarm at a party that isn't following him (script 137, F1Eh).
- Bits of long number 19 are kept. Word 239: 13, he knows; 14, he has given the gem back (or never had it); and for the party's reply 4, his directions
  heard; 5, the check rolled; 6, the party knows where they lead; 7, Kurzak let them in on Mirlon's word. Word 238: 13, his way led to Pehtucl's offer.
  Word 239's bit 15 and word 238's 14 and 15 are free.
- **The party's reply** (`TELL`) asks bit 6 (Daaki's card, 2027-01-01: one Intelligence check by whoever is talking). `_works_out` sets it, at the end of the
  directions (1488h) and as a talk opens (4A8h), if Pehtucl is dead and his offer was heard (551, where he gives his name): at once with bit 7, else by the ability check command
  (59h, INT, modifier 1, which is 0), rolled only with bit 5 clear. Bit 7 is set in script 141 at 829h, unless Mirlon leads; 238's 13 in script 145 at 302h.
- He learns of the death only in the room or from the party (`TELL`, in his two menus and, while he leads, after his one line). The others in the
  pens can't know and keep the game's words (Daaki, 2026-12-30: "can the NPC know what they say?").
- The gem back: a new one goes to the first member with room, the talker first, and only then his is taken away. With every pack full nothing is
  touched, bit 30 stays clear and the party can ask again (#1951).
- **A script's local of kind 14 (`_Script.set`) keeps one bit**: a 2 or an object's number put there reads as 1 (seen in play).
- A 14h (a routine of another script) inside a talk loses the talk's locals: its menu came back with only the goodbye.

**Leftover items** (`dsloader/leftovers.py`, always; the user's picks, 2026-12-23): items no script of the game asks for. The
Tari's Guardian (GPL 121, menu at 444h) and Elliam (GPL 101, menu at CCCh) get replies through `pensasks.with_asks`; the well
(GPL 38 at 2F1h, called by MAS 31's box at 79-84, 82-85) and the villagers (GPL 42: the greeting's call at 28h, the bad water's line at
42Fh with the local that opens the question about it) have those commands moved after the script's end. What is done once is
in long number 19, word 239, bits 8 (skull given), 9 (well clean), 10 (thanked) and 11 (the sword forged), above [the
letters' bits](#the-four-messengers) (12 is [Semyon's reward](#semyon)). **Shadowseeker isn't taken and given back**: TAKE (5Ch) reads an item's +2 as its count, and a
magic item keeps there the spell its box shows, so taking 1 left the sword in Cenna's hand with a 13 there; taking 14 freed it, but she kept
Detect Invisibility for good. The script takes the blank and sets bit 11, and the dice log's `forge` pass makes the party's
Shadowseeker +2 (42,800 ceramic) where it is, under the item gate. The transfer copies an item's plus and price
(`ravtransfer.ITEM_RUNS`). The Dreaming Eye's lines are the Old Watcher's in `areas/sl/collapsed-tunnel.json` (nodes 23 to 28, `Saw the sledge`). Verified: [log](../playtest/logs/2026-12-23-leftover-items.md). Tests: `test_leftovers`.

**The Trustee** (`pensasks.py`): his key, his rounds and a thief he catches.

*The rounds that stalled.* A thief with no room for the Trustee's key has it dropped at his feet (script 146). His rounds
(script 8, from 3767) test after each step whether the key is stolen
(flag 55) and lies within 9 of him, and make for it ("There it is!") without
picking it up, so the rounds stall. After a talk he is busy (flag 51, "I'd love
to talk more...") until the rounds' first step clears it, so a stall left him
busy for good. In the Loader's copy the test
asks for flag 55 to be 2, which it never is (`no_key_chase`). The busy line
jumps to code after the script's end that clears flag 51, says it and jumps
back (`busy_once`). It also starts his rounds again (a call to 8 at 3767, as
the game's door script 147 does), so rounds that stopped walk on.

*The rounds' steps* are in word variable 20. Steps 0, 2, 3 and 4 have a case each (27h). Steps 1 and 5 have none and get
the switch's "else" (29h at 1020h), the corner 111, 87. So he walks 111,42 - 111,87 - 91,87 - 91,42 - 91,87 - 111,87 and round
again. With flag 52 set (the way to Dinos asked) the steps go on to 6 (111, 87 again), 7 (he stands there until the party is
within 4 squares: 1Bh to script 147) and 8 (the door opened, 200 XP). **Leave steps 1 and 5 without a case.** From 2.5.0 to 3.0.7 the
Loader gave them those of 6 and 7: he left a corner out and opened Dinos's door with the party at the other end of the pens
([log](../playtest/logs/2026-12-31-trustee-rounds.md)). Tests: `RoundsStepsTests`.

*A lost way* can still leave him standing: his direction FFh (the walk record's +11h) with the walk order and the walk
record's goal still there, which the game never plans anew. What loses the way isn't known. The save
`legcrusher-fountain-user` holds him so. `stuckwalk.py` takes the order back, and his busy line gives him a new one.

The key picked in his talk (script 146: the roll, "You find a key!", flag 55 and the talk's local 14
set) changes hands only after the talk's menus return (the call at 94h): the window's two lines, then
at A2h, with local 14 set, a give to the one talking (39h), the key dropped at their feet if that
fails (25h, 5Ch), and 250 XP (GPL 74 at 171). A yes to "Would you like to meet Dinos?" (his
"How can I get to Dinos?") sets flag 52, calls his rounds from 3767 to open Dinos's door and ends the
talk there (31h), so a key picked earlier in the same talk stayed in his pocket, with flag 55 set:
no pick offered again, no XP. In the Loader's copy (`key_kept`) the line before that call jumps to
code after the script's end that says it, sets flag 52, gives the key and the XP as the talk's end
does (a copy of A2h-E7h), then calls his rounds and ends; and the call to the menus jumps to code
that first clears flag 55 when it is set while he still carries the key (33h on the one talked to,
`kalzith.SPEAKER`), so a game the bug already caught can pick him again. Verified in play:
[log](../playtest/logs/2026-12-19-trustee-key-dinos.md). Tests: `KeyKeptTests`.

A failed pick in his talk (the line at B65h) only sent the thief back to his menu to try again. In the Loader's copy
(`pick_caught`) that line jumps to code after the script's end that says it, then "He grabs your hand!", waits for a
click, turns him on the party (22h 18 and 08h, as his own attacked part), starts the fight (35h) and ends the talk (31h).
**The click is needed**: with 35h run behind an open menu, the fight waited for good and the menu stayed up. Verified in
play: [log](../playtest/logs/2026-12-23-caught-thief.md). Tests: `PickCaughtTests`.

First the thief may slip away unnoticed, then talk the way out ([picking pockets](DEVELOPMENT-CHARACTERS.md#picking-pockets)). The script
had 21 bytes of room left, so it rolls neither: the Loader (`TrusteeTalk`, each pass in the pens) throws both dice ahead and keeps what the
leader's next failed pick comes to in long number 18 (`TALK`: 1 unnoticed, 2 talked away, 3 a fight). The script goes by it and
puts 100 (`USED`) there; the Loader then tells the dice in the dice log and throws the next. Unnoticed, "He doesn't notice." is said and his menu
goes on with the pick in it. Talked away, the excuse and his answer are said and his menu goes on without it. The
Loader then remembers the thief and writes 50 (`WARY`): the command that offers the pick (local 13, at 8ABh) jumps to a test of it, so he isn't
tried again at that thief level. With no Loader running, it is a new game's 0 and every failure is a fight. Tests: `TrusteeTalkTests`.

### Restored people and answers

ElWardoLoco (Preserver Engine) found these missing people and answers. The Loader changes
its own copies. The talk choices use SSI's original lines. Danya's advice and Gilad's reply
on her return are new.

| Scene | Connection |
|---|---|
| Alhena | Give visitor 212 Katura's unarmed record and figure. GPL 28 still requires victory and a peaceful caravan. GPL 21 checks for her, MAS 26 registers GPL 36 again on entry. |
| Temple memories | A'poss on betrayal sets 287. Zeefram on Tynan sets 660. Tynan names the gate guard correctly. Tristram’s capture sets 596 and 661 together. The original 596 also works in old saves. Tynan's explanation of the crystal sets 662. |
| Ssovan | GPL 160 creates three peaceful 241s as the vision state changes from 2 to 3. His next greeting skips that step. |
| Uniting the villages | After water, Semyon's escape question in the arena opens two answers and their follow-ups. The Trustee discusses the danger in the pens and the Alliance after his rescue. |
| Life in the pens | Dinos discusses escape and Merzol. Ask Gilal about the pain when it occurs, shout from the handle side of the door and ask the Trustee where to rest. Ask about the other slaves after freeing him. |
| Temple conversations | Zeefram can describe all three people. A'poss accepts an introduction and a question about the princess. Ask Tristram to follow and she explains why she needs carrying. |
| Danya | MAS 65 checks 301 on entry. Give 216 Helmine's figure and use GPL 118 for both spouses. The hunter points out the narrow tunnel and climb. The exits stay the same. |
| El | MAS 54 places 455 near the landing while a relic remains unclaimed. GPL 235 uses portrait 83 and speech 116–137. The party's items 681 and 801 enable the demand. Flags 522 and 523 describe prior handovers. GPL 235 moves no items. |
| The genie | Tell the palace psurlon who sent you. Cragg distinguishes wanting to lift the curse yourself from giving the genie to the psurlons. His coffin bargain and his refusal both have return visits. |
| Village conversations | Ask the Wind Druid about the hook, give Tidzio your name, challenge Mehtar and Uskuye, make peace with Chaya and ask Egrus why he is there. |
| Travellers and leaders | Decline the Tari's grain offer, ask the templar's name and question Ssovan about the dust devil. Dominy explains his concern for the well. Ask Demothi about the wagon train and answer Kalinin about the missing women. |
| The First Folk and the Outcast | Tell the First Folk of Darkhold's new ruler after the queen dies. Ask the Outcast about the spider killings. |
| Balkazar's guards and slave | The Blind One's advice opens the return bluff and a second challenge. After the slave's whip gesture, ask where to find the leader. |
| El's Temple | If Surrakina falls while the yuan-ti still fight, the surviving hires can break ranks. Their fleeing figures carry no equipment or kill award. |

[Reply offsets, conditions and tests](../reports/2026-12-18-cut-content-round-2.md)

**The price of Gedron's defenders.** The cluebook's Gedron route (pp. 69–78, especially p. 74)
takes the party from Arant to the ssurrans for Wyrmias's second statue piece. They sell it for
25,000 ceramic, or 18,000 after bargaining. The party can also fight for it. A third way survives
in the offers, Karas's refusal and Gedron's ending. ElWardoLoco (Preserver Engine) traced the gap
between them. Completing that trade is an interpretation of the unfinished route.

Buy the gladiators, agree to the exchange, insist when Karas refuses, then leave. GPL 80 and 95
keep the purchase and departure bits in number 51, set 8 and let the next instruction clear 1024.
The agreed sale also sets 2048, a payment due. Fighting Karas alone earns nothing. GPL 88 checks
the debt before flag 357, pays 5,000 ceramic and drops the piece only if still owed. The two short
payment lines are new. The ssurrans leave and the debt clears. When Wyrmias is gone, MAS 3 can
spend bit 8 and leave Red Slaads in the dead village even if the party has yet to collect.
That ending now preserves the other bits of number 52.

**The Gem Fields' false domes.** Region 6 has two (kind -2028, at (17, 52) and (65, 72)): a cord, and 500 XP to whoever
disarms it. In the game as sold a dome kept its trap after that, or after the cord went. Every touch of one starts at 1271
in GPL 164. The disarmed or sprung one is marked there (8192 for the west one, 16384 for the east one, in number 51) and its
kind becomes -2025, the ordinary dome's, at the next touch. It can't be changed as the ambush is made: command 25h loads
the area's things again once the script ends, and the dome comes back as it was.

## New spells (wizard and 6th-level priest)

([In the features page](FEATURES.md#new-wizard-spells), and
[the 6th-level priest spells](FEATURES.md#6th-level-priest-spells).)

**Numbers.** The game's spells are 0-68 wizard, 69-137 priest, 138-171 psionic
powers and 172-195 monsters' powers. Its table of 32-byte records (from the load
segment + 3CB4h, at 30h) ends with 195's at 3E3Fh, where 96 bytes follow (room
for 196-198), then the monster kinds table (3E45h). Cat's Grace is 196, Erdlu Claw 197, Fogbolt 198, Reflected
Image 199, Spook 200, Friends 201, and the 6th-level priest spells 202-211.
The game names none of the monsters' powers:
the log names one by its record's effect (+19h, `game.POWER_EFFECT_NAMES`), else
its damage's kind, else its number; a roll before a save against one that puts
on an effect is its duration (`_power_lasts`).

**Room for 199-211 (`SEG_MOVE`).** The 96 bytes after 195 aren't free. The
game's segment table (load + 4137h, 8 bytes a selector: segment, length) has
selector 3B8h, a small stack of 60h bytes, there, and selector 3C0h, the
monster kinds table (192h bytes), right after. The overlay loader fixes up its
code's selectors from that table each time it loads an overlay (3BD7Ch), and
the table's entries are the only relocations to the two segments, so DSCLOG moves them:

- At the first file open (`INT 21h AH=3Dh`) while DSUNLOG runs, DSCLOG (its PSP
  from `AH=62h`, the load segment 10h past it) checks both entries, copies the
  200h bytes from 3E3Fh to `seg_space` in its tail (`tail_seg`) and points the
  two selectors there (`seg_moved`, the header's +306). `monsters.py` reads the kinds table's segment from the selector.
- The room is then the 200h bytes from 3E3F0h to 3E5F0h, exactly records 196-211. Restore Youth's
  fills its end, and the game's segment 3E5Fh and its pictures' table (3E60h)
  follow. **Another new spell needs room made elsewhere first.** The build fails
  if the records outgrow the room, or the spell rows theirs (below), or the stack
  and the kinds table `seg_space`.
- Spells 199-211 are set up, listed and counted (`NS_NEW`, `NS_STATE`'s `NS_MOVED`) only once the move is done.
- The spell rows for 196 on run past the game's table (3FB9h:19Ch, 7 bytes each) into
  segment 4010h from 188h, short of its data at 357h.

**Setting them up.** When the rule switches on, DSCLOG (`NS_SETUP`):

- copies in each one's record from a game spell it works like, Strength (23), Enlarge (5) and Charm Person (2), with its
  effect number and, for Fogbolt, its duration (2d4 rounds) and save, and each one's sounds and Fogbolt's bolt (below);
- writes their rows in the spell rows (level, mask, name);
- gives the effects' table (6 bytes each, from 3F8Dh) their names and icons.

It runs before each of DSCLOG's answers about a new spell (`NS_CMP`, `NS_KNOWN`, `NS_ENTRY`, a pick's
`PICK_INT_ANY`), and empties the rows and records again when the rule goes off. So
the Options tab's box works at once, ticked or unticked in play: the
records are made in the game's memory, and the copy of RESOURCE.GFF holds the
icons and descriptions whatever the box says (played:
[log](../playtest/logs/2026-12-14-new-spells-mid-game.md); `tests/test_dsclog.py`'s
`test_rule_set_in_play`, `tests/test_audit_prepare.py`'s
`test_the_new_spells_box_changes_no_copy`). The sequel's records are in its
files, and its rule waits for a copy that has them (In Wake of the Ravager,
below).

**Known.** The game keeps a party member's known spells in a table of its own
(8Ah bytes each), with no room for more. A new spell's is a bit in the sheet's
`+45h` (bits 4-6 for 196-198, bit 3 Reflected Image, bit 7 Spook; bits 0-2 are
the Elementalist's second sphere), or Friends' bit 7 of the kit byte `+43h`
(whose FFh, no kit yet, counts as not known; `NS_SHEET_KNOWS`,
`NS_SHEET_LEARN`, `NS_SHEET_FORGET`): the routine that finds a spell's known
byte (500:48h, `NS_KNOWN` at 5DD04h) and the one that teaches it (500:43h,
`NS_LEARN` at 5E3F7h) go to DSCLOG for them, and the three lists that end
at 8Ah end at 0C7h (5DDEFh, 5DE72h, 5DF06h). Creation and DUAL clear the bits
with the rest of the spells; the level-up pick, the starting picks and the INT
limits count them.

**A wizard's spell.** About 35 places tell spells apart by comparing the number
with 45h, 8Ah, 0ACh or 0C4h (the USE screen, the cast, the caster's level, a
scroll used...). Each such compare is `INT 98h` and a site number
(`NS_CMP_SITES` in `gamepatch.py`, the same order as DSCLOG's `ns_cmp_sites`);
DSCLOG makes a new spell compare as a wizard's spell does, and hands back
the flags. The name routine (500:61h, `NS_NAME` at 5E560h) gives their names;
their descriptions (SPIN 197-202, and 203-212 for the 6th-level priest spells:
the spell + 1 as the game's own) and icons (21196-21201) are chunks of the
Loader's copy of RESOURCE.GFF (`spelltexts.py`, `icons.py`), so they take no
room in DSCLOG. A description follows the game's own: the name in capitals,
two spaces, then a terse line with damage as a range ("Inflicts 8 to 64 pts of
damage"), and no level or sphere. Its box shows 7 lines of 128 pixels of the
game's font, the first less the icon, and cuts off the rest:
`tests/test_spelltexts_fit.py` wraps every text the Loader writes that way, so a
new or changed text is checked there first. `spelltexts`' tables are keyed by the
SPIN chunk, the spell + 1 (its 24 is Strength; spell 24 is Web).

**Wake of the Ravager's spell icons** (`wotrart.py`, for the 6th-level priest
spells) are read from the player's copy of that game, and never kept in the
repository.

- **Where it is looked for** (`find_resources`): the folder chosen on the Options tab (`wotr_dir` in the settings),
  else any folder beside Shattered Lands' (those named Ravager, Wake or Dark Sun
  first: GOG Galaxy's are `Dark Sun` and `Dark Sun 2`; Steam's is two folders over), else GOG's and Steam's usual
  folders on any drive. Each, or a folder inside it, must hold a RESOURCE.GFF whose Heal
  description is Wake of the Ravager's.
- **How often**: the chosen folder is looked at each time, as a drive can come back (#811). The search's answer is kept for the
  run, as an empty floppy drive or a sleeping network drive is slow to answer. `launch.drives` and
  `find_game_dir` do the same for Shattered Lands' folder.
- **The picture's form**: the frame header as usual, then `0FFh "PLNR"`,
  the bits a pixel (4 or 5), a colour map of that many bits' worth of palette
  numbers, and codes of those bits, the highest first, where 0 0 is colour 0 and 0
  k the last pixel k + 2 more times (worked out on the 101 spells both games have;
  38 match Shattered Lands' pixel for pixel).
- **The colours**: each becomes the nearest Shattered Lands colour that no region changes.

Restore Youth's icon, a fountain, is drawn in `wotrart.DRAWN` (a letter a
colour, `DRAWN_COLOURS`, each made the nearest stable colour), with or without
Wake of the Ravager.

**Pictures on the ground.** A spell's record names the picture it leaves on the
ground by its +17h (FFh none): an entry of a table of 45 just before the flights
and records (the records' segment less 330h, 18 bytes each: the spell it was
made for, a byte, the object, then how it behaves). Wake of the
Ravager has the same table, longer and looked up there by spell.

- **The pictures.** Its entries for the 6th-level priest spells name Blade Barrier's circling blades (object 8432) and Wall of
  Thorns' thorns (8425), which Shattered Lands hasn't, and Fire Seed's fireball
  (8405), which it has. Whirlwind has Sand Storm's dust (8403), which the mod
  replaces with a funnel of its own (object 8433, drawn by `whirlart.py`, put in
  its entry by `NS_SETUP`). The two new walls go in the Loader's copy of
  SEGOBJEX.GFF (`wotrart.area_chunks`, from `icons.write_objects`): the fire
  wall's object (8419) naming pictures 2650 and 2651, its anchor (+2, +4) Wake's,
  the frames read from its OBJEX.GFF and each colour made the
  nearest stable one. Without Wake they are the fire wall's frames in grey and in dark brown.
- **The entries.** `SEG_MOVE` moves the table into
  DSCLOG's memory (`AREA_SPACE`, selector 3A8h's segment and length in the segment
  table, as for the records' room) with four entries after the game's 45
  (`AREA_NEW`): copies of the fire walls' (22) for Blade Barrier and Wall of
  Thorns, of Flame Strike's (37) for Fire Seeds and of Stinking Cloud's (8) for
  Whirlwind, keyed to the spell, with its object. The records' +17h name them
  (`NS_PATCH`). `NS_SETUP` puts the blades and the thorns in their entries while
  the objects' copy is open (else the fire wall's).
- **An entry's key** is the spell
  whose damage a wall deals each round (7607Dh passes it to the one-target roll,
  76175h, as DI), so each wall rolls its record's dice and saving throw.
- **Who finds the table.** The overlays find it through the segment table as they are read in. Six
  places in the game's code (23D32h, 23D65h, 23EBDh, 23EF0h, 28092h, 280C6h)
  load its segment as a constant DOS fixes up, "mov ax,3C81h / mov es,ax / mov
  al,es:[bx+2]". The Loader makes each "cmp ax,3C81h" (the fixed-up word kept) and
  `AREA_SITE`, which returns the moved segment.

**Whirlwind drawn once.** An entry whose low 4 bits of +2 are 3 lasts and acts
each round, and the game draws it as 18 to 46 copies of its picture scattered
over the area: entries of the draw list (DS:6690h, 8 bytes each: x, y, height,
flags, thing) with flag 20h, all of one map thing (DS:6694h + its number * 32:
its picture's cache slot at +0Fh and frame at +11h, shared by every copy). The
copies are the area: a creature takes the damage where they are (moved off the
map, none do), and an entry with 10h at +2 marks the tile under each copy as
blocking sight (bit 80h of the tile map at DS:556h, cleared again by 23D32h's
routine as the area goes; the missile and spell path traces stop at it, 84300h's
through 0058:0114). So they stay as they are, and `DRAW_SITE` changes only the
drawing: in the routine that draws the walls and things standing on the map
(1DBD:0002), just before it draws an entry (232D4h, the call at 23308h), a copy
of Whirlwind's funnel is passed over (its way back moved past the call,
`WD_SKIP`) unless it is the one nearest the copies' middle, which is drawn at
the middle (`WHIRL_PICK`: each Whirlwind's thing, its middle and nearest copy kept
in `WT_TABLE`, up to four at once, emptied by `WHIRL_CLEAR` at each round's
start and each cast, when a thing's number may be used again). Whirlwind's entry
gets 10h (`AREA_SIGHT`), so it blocks sight as Wall of Fog's does. The funnel
turns: `WHIRL_TICK`, from the main loop's scroll probe after `DUST_TICK`, steps
each kept thing's frame (+11h) through its 4 frames every 3 timer ticks (about
6 a second) and puts each funnel's rectangle into the dust's redraw rectangle
(`d_x0`..`d_y1`), so the game redraws just that part of the map (`DUST_NUDGE`
when the view is still). A thing whose object is no longer Whirlwind's (the area
gone) is let go.

**Whirlwind once a round.** A lasting area deals its spell's damage through the
one-target spell damage (76175h, the overlay at 750E0h, its stub DS-0C7h's
entry F2h: creature, spell, the level and a 3-bit number from its map thing's
+14h) whenever the game applies the areas on a creature: as it is cast, at the
start of each creature's turn and as it walks in. So a creature swept by
Whirlwind still took the turn that hit it, lost the next round's, and took no
damage that round. With NEW SPELLS, `WW_GATE` (7617Dh, the routine's start)
sends Whirlwind's back at once (its way back moved to the routine's end,
761FCh) except from the cast, during its caster's turn (`WW_CAST`, set at
`CAST_SITE`, cleared at the round's start), and from `WW_PASS`: at each round's
start (`ACID_ROUND`, after the burns, before the initiative), it calls 76175h
through the stub for each creature the game lists in a lasting area whose entry
is Whirlwind's (the active effects' segment +0Ah, 3 bytes each: the combatant
and its area's entry, DS:1E26h of them; the game keeps the list as it applies
the areas, so the creatures stay listed while the hits are sent back), at the
first Whirlwind thing's level. A save failed there marks the creature
(`SWEPT_MARK`: SWEPT, the far block's `FAR_SWEPT`, a bit a combatant up to
`MAP_COUNT`, 520), and `PROBE_MOVE` takes that
round's turn. A save failed as it is
cast takes the creature's turn at once if it has yet to act (`SWEPT_NOW`: not
the one whose turn it is, its initiative not the -1 the game gives one that has
acted; its initiative -1 and movement 0, as `PROBE_MOVE` does), else marks it
for the next round. Verified in play (no log kept).

**Closer to the books.**

- **Wall of Thorns' damage** (`THORNS_DAMAGE`, in the one-target damage roll, 761A9h, DI its spell) is 8 + the creature's AC, at least
  1 (`THORNS_AC`), with no save (+1Fh A0h). The game keeps no AC: its AC routine
  (58DD3h) works one out from items and effects for each attack. It is in
  another overlay (41BEh) than the damage roll (428Fh), so calling it there could
  have the overlay manager move the code it returns to.
  - So `PROBE_AC`, at the AC routine's end, keeps each party member's last AC (`AC_SEEN`, its `[BP+6]` the
    combatant; 7Fh none yet).
  - For anyone else, or a member not yet attacked, `THORNS_AC` counts as the routine does: the sheet's base (+27h, 10 for an armed
    man), less each worn item's plus and its type's AC
    (+12h, types with +0Fh 80h, a shield too) in the creature's worn item list,
    +8, a fifth of a gladiator's level (508:25h's) and the DEX adjustment (DS:7F6h by the record's +23h). The routine doesn't look at
    the slot byte, and counts nothing in the held list, +0Ah, or the backpack's, +0Ch ([the party's three item
    lists](DEVELOPMENT-INTERNALS.md#whats-known-of-the-save-and-records)). The effects'
    part (5B8:F2h: Armor, Barkskin and the rest) is left out.
  - The dice log shows it: the entry's extra carries the AC + 80h in its high byte.
- **Blade Barrier's record** has 8d8, edged (+1Ah 210h), and the game's saving throw against spells
  (+1Fh A1h) for none (+11h's 8000h; Wake of the Ravager's left half, 40h, till `blade_barrier_negates`).
  - **The save is for those in it as it appears** (*Player's Handbook*, premium edition, p. 288; Daaki, 2027-01-02): who makes
    it gets out unhurt, and passing through the blades has no save. `BLADE_GATE` (`shared_routines.inc`, for both helpers), at the start of the
    lasting areas' damage (`WW_GATE`'s site), reads in its caller's frame why the game does it: the blades made or a creature walking
    (7607Dh's, Wake's 7F598h: +0Eh 0 new in the area or 1 still in it, +10h 0), or a turn's start (+10h 1).
  - New in them in the round they were cast (`BLADE_BY`, the caster, from `CAST_SITE`, Wake's `PROBE_CAST`) and not by a step in its
    own turn, a creature saves (`BLADE_RISING`); in every other case `CLOUD_SAVE` takes 100 off the save.
  - `CLOUD_KILL`, where the save's answer is kept, sets `BLADE_SAVED` (80h) in the saver's byte of Turn Undead's failures
    (`FAR_TU`, Wake's `tu_failed`). The next turn's start makes it `BLADE_LEAVES` (40h), and either stops the damage.
  - **The next round's start ends it**: `PROBE_MOVE` (Wake's `CAH_MOVE`) runs there, in a loop over every creature (57414h), not at each
    turn's start. `WHOSE_TURN` is written after the areas' damage of a turn's start, so at that moment it still names the one before.
- **Sunstroke's record** takes Slay Living's aim (+00h 4, one creature) in place of Hold Person's (10h,
  several: the caster's turn waits, the spell still armed, for more targets; only
  Hold Person and Hold Monster have it).
- **Heal's record** takes one effect away (Diseased, as Cure Disease's -13). `HEAL_SIGHT` (from `CAST_SITE`) takes the
  target's Blind entries (8) out of the game's table of active effects (DS -
  760h:0106h, 10 bytes each: the thing, the caster, the spell, the effect; the
  count DS:1E24h), moving the rest down.

**The effects.**
- Cat's Grace: Strength's code rolls the 1d6 (`INT EDh`), into an effect of
  its own (`INT EEh`: 54, a number the game leaves unused); the routine that
  works out a creature's abilities from its scores and effects adds it to DEX
  as Strength's adds to STR (`INT EFh`). With the spells as the manual has them
  the dice are by class (`STRENGTH_SITE` at 79483h, Strength's too), and a
  smaller Cat's Grace beside a bigger one adds nothing (`GR_SHADOWED`): see
  [DEVELOPMENT-RULES.md](DEVELOPMENT-RULES.md#the-saves-and-the-other-spells-and-psionics).
  Heal's (`PROBE_CURE`) also takes Feeblemind off there.
- Erdlu Claw puts effect 6 (unused) on its target. In the routine giving a
  natural attack's dice (7B66Ch, `NS_CLAW` at 7B70Ah; DX the set of natural
  attacks, 0-2, as the sheet holds them from +2Bh: `game.SHEET_NATURAL_*`), the
  first set's (fists; a thri-kreen's claws, not its bite, set 2) becomes 1d6+1
  where that's better on average than its own. In the melee attack
  routine (58019h, `NS_FIST` at 58226h), where a hit gets its weapon's magic
  (`[BP-0Ch]`, which becomes damage kinds 1000h/2000h/8000h, PLUS1-PLUS3 in
  `monsters.py`), an unarmed attack (`[BP-2]` −1) of the first set (`[BP-22h]`
  0, the set the routine is on) is +1 to hit (`[BP-8]`, taken off the THAC0)
  and at least a +1 weapon. The same hook makes the hit's
  damage kinds (`[BP-14h]`, set at 581DFh to crushing, 8, for any natural
  attack) slashing (10h) for Erdlu Claw's talons, and for a thri-kreen of the
  party's (combatant below 4, its sheet's race 8), claws and bite, whatever the spell: the game
  has no other notion of claws, and the mastyrials' class takes nothing from
  crushing. Monsters keep the game's. The natural-attack routine
  applies Body Weaponry (2d4) and Animal Affinity (at least 1d10) to the first
  attack after `NS_CLAW`, changing the dice but not the bonus: with the claw,
  2d4+1 and 1d10+1, as the description says.
- Body Weaponry's arm is the broadsword its description names (the *Arms and
  Equipment Guide*: 2d4, 1d6+1 against large, slashing). `NS_FIST` makes the
  first set's natural attack slashing when the attacker has its effect (62; the
  sequel's 14, in DSCLOG2's `KREEN_CLAWS`), and `SIZE_DICE` (the creature size
  rule's swing hook) turns that set's 2d4 ([BP+1Ah] 0 in 5883Ah; the sequel's
  set from the melee routine's [BP-20h]) into 1d6, the bonus 1 up, against a
  target `IS_LARGE` counts large. The description (SPIN 151, the sequel's 248)
  is `spelltexts.MANUAL_TEXTS`', shared by `ravtexts.SHARED`.
- Fogbolt puts effect 27 (unused) on a creature that fails its save. In the
  routine adding up an attack's to-hit adjustments from effects (7C3E9h,
  `NS_HIT` at 7C430h, beside the target's Blur), it takes 3 off for a fogged
  attacker and gives 2 against a fogged target.
- Reflected Image is Mirror Image's record (19) with one image (`+4` 11h,
  1d1), so it is Mirror Image's effect 25 and replaces it, and either recast
  replaces the last, as the game does for Mirror Image; Dispel Magic ends it
  as it ends Mirror Image. Where the images roll (see
  [Mirror Image](#mirror-image)), the chance is 50 when the target's effect 25
  comes from spell 199.
  Where the game finds an effect's entry in the effects' table (its number
  times 6: the Effects screen's icons and names, 7ED37h, 7EEC9h, 7EF34h; the
  Look box's, 5FD1Ch; the status under a portrait, 71DF5h; `NS_ENTRY`), DSCLOG gives an entry of its own for effect 25 from spell 199: name
  REFLECTED IMAGE and icon 21199, kept past the spell rows (segment 4010h at
  1F8h, after row 211's room), which the table's segment reaches.
- Spook is Charm Person's record (flags 4204h: mind-affecting, undead immune,
  magic resistance; 4304h with fear's 100h for Cloak of Bravery) with Afraid's
  effect 17 for 3 rounds (`+4` 13h, 3d1; `+5` 0; `+7` 60) and, as Charm Person,
  nothing flying. In the save routine (79A71h, `PROBE_SAVE` at 79BB7h) DSCLOG takes 1 for every 2 of the caster's levels (preserver, or the Shinobi's
  casting level), at most 6, off the target's d20 total; the log names it.
- Friends goes through Strength's handler (79470h) as Cat's Grace does, with
  effect 74 (unused). The handler rolls its amount with `push dword 60001h`
  (1d6) at 79483h, after the effect choice's INT and its 17 NOPs; for
  Friends `PROBE_GRACE_EFFECT` pushes 2d4 (40002h) on the caller's stack
  itself and returns past that push (`FRIENDS_DICE`, `FRIENDS_PUSH`). The
  ability routine adds the amount to CHA (`[BP-338h]`), to at most 25, and
  leaves a higher CHA as it is. Shop prices read the effective CHA (creature
  +27h). Its record is the caster only (`+0Ch` 7) for 1d4 rounds and 1 a
  level (`+4` 41h; `+5` 1; `+1Dh` 1, `+7` 60); a new casting replaces the
  effect as Strength's does.

**Fogbolt's bolt.** A record's `+10h` names what flies from caster to target
(FFh: nothing): a place in a table of 16 flights just before the records (3
bytes each: the object flying, then a byte, Magic Missile's 8), which the cast
reads at 7530Ch (`imul ax,ax,3`, the object made at 0B8:55Ah and sent off by
600:2Ah); nothing else reads the table. Magic Missile's is place 4, object
8109, whose OJFF names BMP 2227 (36 frames, a direction each). The Loader's
SEGOBJEX.GFF copy adds object 8118 (8109's record naming BMP 2584) and BMP
2584, 2227's frames with its white, cyan and blue (46, 220, 161) in the greys
214, 211 and 209 (`icons.bolt_chunks`; the 208-217 ramp is the same in every
region's palette). No record names place 15, so `NS_SETUP` points it at object
8118 (at Magic Missile's speed byte) and gives Fogbolt's record `+10h` 15,
only when the game has opened the copy (`objects_on`, part of `NS_STATE`);
else, and with the rule off, place 15 is the game's (8116) and Fogbolt flies
nothing, as Charm Person.

**Its sounds.** A record names three sounds (RESOURCE.GFF's BVOC chunks, the
game's Creative Voice files), all played by 90:A6Fh: `+0Fh` with the glow on
the caster (only when `+0Dh`, the glow's object, isn't −1), `+13h` while
something flies (only when `+10h` isn't FFh), `+16h` as the spell lands.
Fogbolt has Fog Cloud's 82 and 98 for the first and last, and keeps Charm
Person's 75 for the flight (`FOG_CAST_SOUND`, `FOG_HIT_SOUND`). Cat's Grace and
Erdlu Claw are cast only on a party member's portrait on the USE screen, where
the game shows its own star over the portrait whatever the spell and, by its
code (90:A6Fh with `+16h` alone on that path, 751C9h), plays the landing
sound: Haste's 96 for Cat's Grace, Shocking Grasp's 77 for Erdlu Claw
(`NS_LANDING`). Restore Youth has Cure Disease's 78 with its cast glow
(`RESTORE_CAST_SOUND`), not the 81 of Cure Critical Wounds, its template, which
Heal and Water of Life keep; nearly every healing spell lands with 98.

The sites share one interrupt with the creation panel's (`INT 98h`, then the
site's number, `RL_*` 1-6, `PK_HOVER` 7, `RG_TWO` 8, the new spells' 9 on).
A site's handler must leave the game's registers as they were: an early
version took the site number in AL before saving them, which handed the name
routine spell 0 and showed ARMOR as every spell's name on the USE screen.

**In Wake of the Ravager** (`dsloader/ravspells.py`, DSCLOG2's NEW SPELLS; `RULE_NEW_SPELLS` in
`ravager.RULES_PORTED`). The sequel has no six free wizard numbers, so the six take the numbers past
its 320 records, 320-325, and Whirlwind and Restore Youth 326 and 327. Their records, icons (ICON
21000 + the spell) and descriptions (SPIN, the spell + 1) are the Loader's, in RESOURC2.GFF
(`ravager.resources_fixed`): each record the sequel's own of SL's template spell with SL's changes
(`ravspells.PATCHES`, `PRIEST_TEMPLATES`), each icon SL's brought into the sequel's palette (the
template's own without a Shattered Lands folder). Who knows a wizard one is in the sheet's bits the
party transfer carries (`NS_KNOWN_AT`, `NS_KNOWN_BIT`: +3Fh's bits 3-7, the kit byte's top bit for
Friends), not in the game's known bitset. The game's code never asks for a spell past 319, so DSCLOG2
answers: `NS_CMP` (site 140) makes each compare of a spell's number with the ranges' ends take a new
one as a wizard spell (`NS_CMP_TABLE`, written by `ravspells.cmp_table_asm`); `NS_KNOW`, `NS_LEVEL`
and `NS_LIST` (141-143) are the known test, the level and the USE screen's lists; `NS_CAST`,
`NS_EFFECT`, `NS_ABILITY` and `NS_CLAW` (144-147) the casting and the effects; `NS_SCROLL` and
`NS_LEARN` (148, 149) a scroll read and CHOOSE A SPELL's pick. The two priest spells pass the game's
compares as priest spells (`NS_PRIEST_AS`) and its sphere test at `PRIEST_SPHERE` (site 222:
Whirlwind the air's, Restore Youth the druids' and, by `COSMOS_MORE`, a Healer's). Tests:
`tests/test_ravspells.py`.

**The sequel's rule waits for a copy with the records.** The records are the copy's, made at the
game's start and only with the New spells box ticked, and DSCLOG2 lists a new spell for whoever knows
it whenever its rule is on. The game's record reader answers a null pointer for a record its file
lacks. So with the box ticked in a game started with it unticked, the USE screen listed slots
with no icon, a stray character for a name and scrolls saying UNKNOWN
([log](../playtest/logs/2026-12-14-new-spells-mid-game.md)).

- The sequel's dice log asks the file the game runs on before it tells DSCLOG2 the rule (`RavDiceLog.set_rules`:
  `ravlog.rules_over_copy`, `new_spells_in_copy`, `ravspells.in_copy`, which wants DATA 320-337 in the index of the Loader's
  RESOURC2.GFF, or of the game's file with no copy), and holds the bit back while they are missing.
- So a box ticked in play takes effect from the next start, whose copy is made with them. Unticked in play, the
  rule goes off at once. A copy the records could not be made for never lists them.
- The file is asked at each `set_rules` (the attach, each change of the
  Options tab: its index alone, a few milliseconds), not remembered. `RavDiceLog.rules` keeps what was
  asked for, and `rules_held` is the bit held back, which the window's records of the game leave out too
  (`viewer._game_data`). With no file to ask, the rule is as asked. Tests: `tests/test_new_spells_copy.py`.

**Sunstroke goes in whatever the box says.** The sequel's Sunstroke (spell 213) held its target for
good (a bug of the game's: [GAME-BUGS](GAME-BUGS.md#the-sequels-own-bugs)). Its fix is a record of 2 rounds a
level with its text (`ravspells.sunstroke`, the `SUNSTROKE_SKIP` part of the RESOURCE.GFF copy) and two
program patches that hold the target for the record's time (`sunstroke_saved` at 65B69h, `sunstroke_held` at
82321h, `ravspells.SUNSTROKE_PATCHES`). The three go in together or not at all: the patches alone hold the target for the
game's -9999. So a copy that can't take the record (a RESOURCE.GFF not as GOG's) leaves the
patches out too (`ravager.prepare`). Tests: `tests/test_ravager.py`.

**The nine 8th and 9th-level wizard spells** (`dsloader/ravhigh.py`, DSCLOG2's HIGH SPELLS: the sequel
alone, Shattered Lands' wizards stopping below 8th) are 328-336, NEW SPELLS' tables grown to 18 with Mislead
(`NS_COUNT`): known bits the sheet's +47h top four, then the known list's free 115-119 (`NS_IN_LIST`,
cleared by `CR_PICKS`). Each record is a template spell's with numbers changed (`ravhigh.TEMPLATES`,
`PATCHES`). Three things the game's own code needs:

- **The spell limit.** The program takes a spell of 148h (328) or more for none: the cast routine (80593h),
  the caster-level call (96E93h) and the cast's name (754D6h) compare with it. The last two are made
  152h (`ravhigh.LIMIT_SITES`); the cast's is site 175 `HS_LIMIT`, which also makes a wizard spell cast
  with Iron Body on do nothing. An item's power of 148h up is another kind of power (9A9D4h, 5D24Eh,
  77D01h), so none of these goes on a scroll or book (the defiler scrolls take the six only).
- **The area's key.** An area entry (selector 3D0h, 18 bytes, +0 the key spell) acts as its key spell,
  not the caster's: an area spell copying another's area casts the template. `WW_SETUP` copies each
  template entry (`HS_AREAS`) into an unused slot (4Ch-4Fh, 57h) with its key the new spell (and Volcanic
  Circle's size 2 by 2), as for Whirlwind; the record's +17h names the slot (`ravhigh.AREAS`). The same rows mend the game's own broken areas in their own places, whatever the new spells' switch: Prismatic Sphere's (3Dh), Disjunction's (3Bh), Magical Plague's (40h) and Wall of Ash's (42h).
  Wall of Ash uses Wall of Fire's placement with object 8434, a charcoal ridge with eight frames of drifting
  ash from `ashart.py`. `WW_DRAW` selects a frame per tile. While the wall is visible, `WA_TICK` requests
  a map refresh every four BIOS ticks.
- **Own rules.** Iron Body (effect 117, `HS_IRON_*`): `DV_HIT` (in the tail, so by `SEG_CALL`) takes a
  blow below +3 or lightning to 0 and fire to half; `NS_ABILITY` STR 20. Immunity to Undeath (effect 118,
  Prayer's area, so a foe in it gets the effect too): `PROT_SAVE`'s `HS_WARD_SAVE` +20 for one not a foe
  (creature +15h not 7). Mystic Shield is Minor Globe's case from 8th (`NS_SHIELD_FROM`). Laeral's blade
  is Mordenkainen's Sword's summons (site 168 `HS_SUMMON`) at the whole level, not half (169 `HS_BLADE`,
  which also names the summons' creature, slot 4, Laeral's Blade).
  Effects 117 and 118 are named Iron Body and Undead Ward ("ns_effects", in `FX_SETUP`'s copy of the table; a portrait's line holds about 12
  letters). Their icons are drawn (`ravhigh.ART`, in the sequel's icon colours). `NS_INFO`'s "no text" for a
  new spell's number on an item now asks `NS_HELD` first whether the item has that power: the USE screen's right
  click reaches the same INFO, and read UNKNOWN for every new spell. Tests: `tests/test_ravhigh.py`.

**The four high priest spells** (`dsloader/ravpriest.py`, 338-341; DSCLOG2's THE HIGH PRIEST SPELLS, in the tail; the sequel
alone, Daaki's picks of 2026-12-28) fill the 9th and 10th levels, which the game gave to the air's clerics only. A priest knows every
spell of its elements, so there is no known bit: `NP_TABLE` gives each its sphere byte and level, and `NS_LIST` puts it on its page.

- **Shooting Stars** (fire 9th, Tome of Magic p. 119). Flame Strike's record with 6d10 and Meteor Swarm's area, 5 squares every
  way (what a round area strikes is its record's +9, in map pixels: `ravpriest.REACH`; the area's own size only shapes the picture). The save's −4 is `NS_SPOOK_SAVE`'s. A star is Prismatic Spray's engine (`PR_NEXT`, `STAR_NEXT`): the creature is struck a second
  time with row 9 of `PR_ROWS`, 48 points and no save. The rain falls on everybody in the area, but only the first four of the caster's
  foes in it (`STARS_MOST`, `np_foe`) are struck by a star. The game rolls the record's dice again for it, unused.
- **Storm of Vengeance** (water 9th, p. 121). Stinking Cloud's record and area, 3 squares every way, 10 rounds. The cast itself does nothing.
  `STORM_PASS`, after Whirlwind's pass at a round's start, puts the stage's row (`ST_ROWS`, `ravpriest.STAGES`) in the record as the game reads
  it and goes through who stands in the area. Lightning takes the caster's foes only (`NP_FOE`), six of them. The winds give Can't Cast for **two**
  rounds, since the game's clock takes one off right after the pass; `HELD_HIT_STORM` makes a missile's d20 a 1. Two storms at once share one
  round count. The book's deafness and the caster's concentration are left out.
- **Mountainous Barrier** (earth 9th, Dragon Kings p. 130). Wall of Stone's record; its area's copy has the acting bit too, and `NP_RISING` lets
  it act only as it rises, once a creature (`WW_GATE`): 10d6, or nothing with a save against paralysis. It stands for a day
  (`NP_BARRIER_TIME`), where Wall of Stone stands for good.
- **Elemental Swarm** (every element 10th, p. 113). The game's summoning with its own greater elementals (objects 426-429, `SWARM_OBJECT` by the
  caster's cleric class). `SWARM_BODY` rolls 20d8, each die at least 5, and sets level 20 and THAC0 5. The elemental
  stays six turns. `HS_BLADE` goes past the game's own level and THAC0 for the Sword: its table has none for an elemental's class and gave 20.

Their icons and pictures are Codex's drawings (`dsloader/priest-graphics.zip`, built by `dsloader/priestart.py`; Daaki's icon picks). An area's
picture is drawn as many copies scattered over it, so `WW_DRAW` picks each copy's frame by its place:

- the storm's four stages have four frames of rain and four with the cloud. Only the copies at the area's back (`NP_CLOUD_BACK`) carry the
  cloud, or the clouds would hide everyone. Under a cloud falls a third of the drops (`priestart.CLOUD_RAIN`), since that rain is far behind the
  fighters; the copies in front rain in full. Each cloud's bolt
  falls at one time in 16, told by the cloud's place alone: one or two at once, seldom side by side.
- the barrier's crags break out of the ground in three frames (`NP_RISING`), then each keeps its own.
- the rain of stars is an instant spell's picture, which the game (803CAh) draws, thins out six times and removes within a tenth of a second. `NP_HOLD` (site 227
  at 8052Eh, known by its way back) waits `NP_HOLD_TICKS` at each of the six and turns its frame; "np_frame" makes the game draw the thing's frame
  instead of always the first. Other spells' things keep frame 0, so nothing changes for them. Each pass keeps the copies
  nearest the middle (seen in play), so the rain draws in as it thins. A wide picture of many drawings covered so much of the page that Dark Sun
  Recompiled's wide view took it for another place and left it out.

An area's size is its record's +7 and +8 (squares each way), which `HS_AREAS`' last word sets; the low four bits of +6 crowd its copies to the
middle. Until 2026-12-28 the word went to +6 and +7, so Volcanic Circle's fire crowded to the
middle with a height of 3 in place of 2: a small difference in play.

How long a lasting area stays is its row's too, not its spell record's (7EA16h): the word at +0Ah (levels in bits 12-15, dice in bits 2-7, their
sides in bits 8-11) times the seconds at +0Ch, and under a minute more from its place (+0Eh, +10h).
The cloud acts once more at the start of the round that ends it, so `WW_SETUP` gives the storm 9 rounds and it acts 10 times, where Stinking
Cloud's row gave it one a level (30 at 30th), Reverse Winds' 10 turns a
level (*Dragon Kings* p. 128), where Insect Host's gave it 36 turns, and Mountainous Barrier's day (p. 130), where Wall of Stone's stands for good.
Shattered Lands' rows work the same: Blade Barrier's 3 rounds and Wall of Thorns' turn a level (*Player's Handbook* pp. 288, 291) are set as
the table is copied (`SEG_MOVE_FAR`), for Wall of Fire's row gave both a round a level. Wall of Ash keeps that round a level: its book gives no number.

The game draws no picture over 37,600 bytes. The brief's star strike and the swarm's four bursts aren't used: those moments have no picture in the
game.

The combat log's lines come by Prismatic Spray's entry (`MN_RAY`): row 9 is a star, 10 to 13 the storm's stages. Tests: `tests/test_ravpriest.py`.

**Mislead** (337, 6th level; preservers, Shinobi and thieves past 20th, the sequel) is one more of `ravhigh`'s: Improved
Invisibility's record on the caster, with the summons' bit (+11h bit 0) so the game calls its summoning routine too. Its known
bit is the sheet's +36h bit 7 (`NS_MISLEAD_AT`; the game never touches that byte, `CR_PICKS` clears the bit). `NS_PAGE_ADD` puts it on
CHOOSE A SPELL's page, which `SH_PAGE_CUT` cuts to a thief's own spells. DSCLOG2's part, all in the tail:

- **The call.** A spell on the caster alone goes past the summoning call (7E48Eh, `jmp 7E70Bh`). Site 168 is there too
  (`SELF_CAST`; every site number is taken, so `HS_SUMMON` knows the place by its way back) and goes to the call's own test.
- **The double.** `HS_SUMMON` gives the caster's own figure's object (300 + the creature's +10h); `MISLEAD_DOUBLE` gives
  creature and sheet 4 the caster's name and hit points, no weapon and no attack.
- **Nothing hurts it.** `MISLEAD_HURT`, in the routine every loss of hit points goes through (`RAINBOW_HURT`, 5CBECh).
- **No effect takes hold of it.** The effects' own check whether a thing may have one (0618h:0AF9h) asks `BERSERK_ADD` at its
  start (site 245's second place, `mislead_no_effect`): the double is sent to the check's own "no". Without that a mind flayer's
  Control Body turned it to the foes' side, and `MISLEAD_IS` then took it for a creature like any other: hurt, killed for XP,
  and still there after its caster's death (playtest 2026-12-28).
- **It strikes no one**, an attack of opportunity too (`AOO_MAY`).
- **Foes fall for it.** A creature the computer plays picks at random among those in reach (5C3EDh); one that picks the
  caster takes the double, if it could have picked it (`FOES_PICK`, 5C5B5h: site 168's third place, `MISLEAD_LURE`).
- **The end.** `MISLEAD_END`, where Improved Invisibility (53) ends on its caster (`BERSERK_END`'s site), sends the double off
  the map as Abjure does (568h:5Ch, 10,000 points).
- **Cast again** by the same caster with the double out, the spell goes past the summons' test (`MISLEAD_CAST`), and the old
  Improved Invisibility's end leaves the double (`MISLEAD_AGAIN`). Without that the game refused a second summons and the old
  spell's end took the first double away.

The combat log names it "NAME's double" (`ravlog.mislead_caster`: a summons with a member's own name). Tests:
`tests/test_mislead.py`.

## The sequel's own high spells

*Wake of the Ravager only. The player's side is [MAGIC's spell lists](MAGIC.md#wizard-spells-of-level-6); the whole
review, spell by spell, is [the spells review](../reports/spells-all-levels-review.md) (#1022).*

**Summons.** The sequel's summoning routine (86715h) starts with the Magma Golem (SI 19Eh). It picks each
spell's creature by a switch of 15 spells (CS:3568h) that has no Monster Summoning VI (96), VII (106) or
Bigby's Clenched Fist (92), so all three summoned a Magma Golem. DSCLOG2's `HS_SUMMON` (site 168,
`SUMMONS FIXED`, always on) takes those three past the switch. VI and VII roll a d12 on their own tables
(`SM_SIX`, `SM_SEVEN`: the sequel's creatures with a record and a picture, VI's about 10th to 18th level,
VII's the drakes and Feyr, 16th to 25th). The Fist takes object 4000 (`SM_FIST_OBJECT`,
`ravager.FIST_OBJECT`) on Mordenkainen's Sword's level path (DI 58h at 8690Bh, the caster's whole level,
`HS_BLADE_NOW` 2). With a summons already out (the game's guard, 0388h:0C3Fh) all three go back to the
game, which refuses the cast as for any summons.

**Bigby's Fist** is built by `ravager.fist_chunks` from the corrected Sword (`sword_fixed`: its sheet's
two attacks halved, as the Magma Golem's). The Sword's OJFF, RDFF and its 432-byte SCMD 3238, checked
before use, become object, picture and animation 4000 named "Bigby's Fist". It wears `ravfist.figure`'s
picture (original pixels in the sequel's palette, one character a pixel: `FRONT`, `SIDE`, `BACK`) on the
Sword's frame order, timing and flips, with one foot point (`ravfist.ANCHOR`) for the OJFF and every SCMD
command. A copy whose Sword isn't the game's gets no Fist (`clenched_fist` not in the applied list).

**Descriptions** are in `ravtexts.py` (SPIN the spell + 1 in the Loader's RESOURC2.GFF, by
`ravager.resources_fixed`; `ravtexts.SKIP` leaves them out). `SHARED` gives 27 spells Shattered Lands'
mended texts where the rules were ported (the spell fixes, the creature size rule, Cat's Grace's and
Strength's dice by class, Water of Life, Bestow Curse). `OWN` writes 22 texts, as each plays (Prismatic
Spray's and 21 of the 8th and 9th levels), that were the bare name or another spell's (Mass Charm had Charm
Person's, Mind Blank the psionic mode's). `FIXED` mends 10 of the sequel's own slips. Each is in the game's form: the name in capitals,
two spaces, at most about 186 letters (the USE box's seven lines).

## Prismatic Spray's seven rays

*Wake of the Ravager only (Shattered Lands has no such spell). The player's side is [MAGIC's list of the
sequel's high spells](MAGIC.md#wizard-spells-of-level-8).*

The game's Prismatic Spray (wizard 7th, spell 90) did 1d4 points and gave Petrified for a time of 0. The seven rays
are in its Prismatic Wall's routine (7F409h), which only a lasting area's spells reach, and the spell switch
(65653h) has no case for 90. The Player's Handbook's rays are always on (the owner's choice, 2026-12-23).

**How a ray is cast.** The game does a spell to its targets one at a time (the loop 7E763h-7E847h, the routine
598h:6Bh), from one spell record in memory (DS:4277h). For spell 90 DSCLOG2 puts the ray's row in that record's fields
(+04h-08h, +11h, +12h, +19h-1Bh, +1Fh) before each target and the spell's own back after it. The saves, the protections, the
damage and the effects are then the game's own code. No spell number or record is added.

| Site | Where | What |
|---|---|---|
| 207 `PR_NEXT` (`AVENGER_AREA`'s stub) | before a target | `PR_PICK` rolls the 1d8 (an 8: two rays, neither an 8), adds the blindness for one under 8 hit dice (`PR_HD`), and `PR_SET` puts the first in |
| 130 `PR_DONE` (`prismatic_spray_next`, 7E7D6h) | after a target | `PR_BACK` puts the record back; with a ray left and the creature still standing the loop's index goes back one, so the loop comes to it again |
| 131 `PR_LOAD` (`prismatic_spray_record`, 21834h) | where the game reads a record | a record read while a ray is at work is the spell's own, not kept as changed |

The loop hands the routine the damage's kinds from a copy of the record on its own stack ([BP-12h]), so `PR_SET`
writes them there as well: without that the green ray did 40 points and never slew. `prismatic.RAYS` is the same table for the dice log,
whose raw entry `MN_RAY` (19) names each ray as it strikes; `tests/test_prismatic.py` runs the built helper's code
and holds the two together.

| Ray | In the game's terms |
|---|---|
| Red, orange, yellow | 20, 40, 80 points, half on a save against spells |
| Green | 40 points of poison with "death on a failed save", half on one: 20 |
| Blue | effect 70, Petrified, until cured (save against petrification) |
| Indigo | effect 21, Confused, until cured (save against wands) |
| Violet | 10000 points: Gone, as Disintegrate leaves a creature |
| Under 8 hit dice | effect 10, Blinded, 2d4 rounds, no save |

"Until cured" ends with the fight for the party (85DE0h takes Petrified and Confused off).

**Petrified held no one.** The game gives the effect, names it on the portrait and takes it off as a fight ends, but no code
asked for it, so a creature turned to stone went on fighting. `petrified_acts`, `petrified_turn` and `petrified_speed` (84EAFh,
85211h, 858AEh) make three of the game's tests of Paralyzed (`test byte [bp-N],20h`) take Petrified as well (60h): a creature of
stone does nothing and its turn is passed over. The helper keeps it from [attacks of opportunity](DEVELOPMENT-RULES.md#attacks-of-opportunity)
(`AOO_BARRED`, `aoo.threats`). Its saves and the blows on it are as before.

**Flesh to Stone's stone lasts.** Its record (79) gave Petrified for 0d1 + 0 minutes, so the effect went as it came. Prismatic
Wall's and Prismatic Sphere's last layer is a cast of 79 too (7F525h). `flesh_to_stone_lasts` makes the time's unit -9999, "until
cured", as the Spray's blue ray. Stone to Flesh (78) gives Petrified for no time as well and is right so: the game takes an
effect off a creature before it gives the same one again (7F95Fh), so the old stone goes and the new one ends at once
(`RavGameData.effect_records` leaves it out, so the dice log says only that the stone ended).

The wall's layers (7F409h) are casts of the wall's own record (100) with 20, 40 and 80 points and a poison of 20 that slays, then
the 79, for a foe only. Each round the area does its own record to whoever stands in it, the party too: 1 point for the wall's 1d0, 10d8
with no save for the sphere's (109). Both records gave Petrified a turn a level, so every failed layer, and a round in the sphere,
turned to stone once stone held: `prismatic_wall_layers` and `prismatic_sphere_layers` take it out. Its poison slew every creature it took a point from, saved or not (`test al,1` at 7F4F8h asks
for damage done, and a save only halves the 20), so none came to the stone: `prismatic_wall_poison` gives the damage the game's
"death on a failed save" (800h) and `prismatic_wall_saved` passes over the slaying.

## New items

([In the features page](FEATURES.md#new-items).)

The slave pens' and the world's new items, the bone scale set, Kreenfang and the Chitinward are in the Loader's copies of the
game's data. The modules are `dataitems.py`, `worldgear.py`, `npcitems.py` and `arms.py`.

### Who has them, and how

In the Loader's copy of `SEGOBJEX.GFF` each person's or chest's object (its RDFF: the object's record, then its items, each a child
or the next of the one before, with its type and name as attributes) has the new items after the game's, so the game makes them
where it makes the object. People of a kind share an object, so every Tari, Renegade and Wild Mul carries theirs.

- **Kreenfang** (`arms.magic`: a gythka made +1 and renamed, its name attribute with it) is the
  champions' Tohr-kreen's ([the champions' bout](#the-champions-bout)). Without the champions' objects it is the gythka of
  the arena's dead body (object 1204). [The Chitinward's chest](#the-chitinward) is the champions' Tohr-kreen's too.
- **The Elven Leader's Gythka +2** is his Gythka +1 (in his pack, object 124, and the item object 2534 his script gives) made +2.
- **The caravan's buried chest** is an object that the dig's script makes, and has the Boots of Elvenkind in it.
- **The Lava Rift's Hermit** (object 81) has Nightsliver in place of his stone dagger.
- **The magic cahulaks** are of DSCLOG's metal and obsidian cahulaks types, 146 and 147 (names 0x171 and 0x172, icons
  2676-2679), on objects of one entity each. Emberlash (an obsidian cahulaks +1) is on Uzoma (196, entity 433 of `RGNFF.GFF`: the
  Drajian patrol near the Hot Springs, made once its templar is gone), in his pack with his metal axe. The
  Loader's people readying puts the cahulaks, the better weapon, in his hands (`people.py`). Ironwhirl (a metal cahulaks +2) is on
  the Subterranean Temple's weapon rack (2252, entity 62 of `RGN2D.GFF`), with the game's Mace +2 and metal axe.
- **The Searing Blade** (an obsidian short sword +2, name 0x156, its picture object 2550) is in the Hot Springs' Templar's pack
  (object 34). Up to 2.18.0 it was the Flame Blade, an obsidian long sword +1 (type 45) of the same name entry and picture. A
  saved game's keeps its new name and icon, and the dice log makes it the Searing Blade wherever it lies in the region it
  is in (its type, plus and price: `worldgear.mend_items`, each pass, as the pens' defiler's scrolls are mended).

**An object of one person alone.** Where only one of a kind carries the gift, the Loader makes a copy of the kind's object, its
record renumbered, and the person's entity in the copy of the region's file points to it:

| Object | Copy of | Who | What | Entity, file |
|---|---|---|---|---|
| 2560 | 55 | a Castle Guard | nothing now; kept for saved games | 121, `RGN1C.GFF` |
| 2561 | 51 | an Undermountain miner | Deepbiter | 169, `RGN1E.GFF` |
| 2562 | 71 | a Magera | Drakejaw | 122, `RGN08.GFF` |
| 2585 | 2266 | a skeleton of the warrens | Gutterward | 85, `RGN28.GFF` |
| 2598 | 215 | a thri-kreen of the Gem Fields | Skycutter, the Chitinward's legs | 22, `RGN06.GFF` |
| 2599 | 1647 | the slave pens' weapon rack (the Lower Castle's is 1647 too) | a javelin; Spellthorn later ([Semyon](#semyon)) | 131, `RGN29.GFF` |
| 2610 | 181 | a gladiator of the pens | a trikal | 175, `RGN29.GFF` |
| 2622 | 59 | a guard | Double Spear +1 | 84, `RGN26.GFF` |
| 2623 | 123 | a slaver guard | Trikal +1 | 283, `RGN14.GFF` |
| 2624 | 98 | a guard | Lotulis +1 | 168, `RGN23.GFF` |
| 2625 | 84 | a ssurran | Javelin +1 | 431, `RGN05.GFF` |
| 2626 | 108 | a guard | Lotulis +2 | 17, `RGN1D.GFF` |
| 2627 | 71 | a Magera | Trikal +2 | 49, `RGN0F.GFF` |
| 2628 | 82 | Arant's guard | Double Spear +2 | 349, `RGN04.GFF` |
| 2629 | 1063 | a treasure chest | Great Sword +3 | 337, `RGN0D.GFF` |

**Never give an object the number 2563** (`worldgear.NOT_AN_OBJECT`): with one of that number in SEGOBJEX the game won't let an
item be put down on another in anybody's pack.

(A thing's record has its number first, a person's at +6.) Such a person is no longer one of their kind to the game's scripts, which name people by object: scripts 3 and 137
move "object 229", every one of Scar's henchmen, to the arena for his bout. And the game matches the map thing's number and the
creature's (its +6, negated, which a move to another region looks for and a save keeps). So the dice log, each
pass, gives each such person their kind's number back in both (`worldgear.mend_kin`, its table `KIN`:
every clone of a person, not the rack, the skeleton or the chest). Their items, made from the clone's object, stay with them.

- Scar's third henchman has the same gear as the others, so no object for him alone: a clone left out of his kind would be missing
  from Scar's bout. Object 2611, his once, is kept for a saved game's, which `mend_kin` makes 229.
- A clone whose number the game's SEGOBJEX already holds (an `OJFF` or `RDFF` of that number, in a changed copy of the game) is
  left out with a warning, and the object there is kept (`worldgear.object_chunks`; `tests/test_worldgear.py`).

**Given by scripts**, with the command the game's scripts give items by (39h, a new item of the object; 25h on the
ground when it can't be carried):

- The Elven Leader's (46: `elvenleader.py`) gives the Cloak of Elvenkind (object 2546) after the Gythka.
- Father Garyn's (174: `garyn.py`) gives the Tome of Understanding the first time the pith is delivered (flag 625).
- Merzol's haystack (script 137: `haystash.py`) leaves Hayneedle (object 2590) beside his sack of ceramic pieces (25h at
  the searcher's place, as the sack's), the first search only (flag 502).

**How many things an object can have.** The routine that reads an object's records (DSUN.EXE 68000h) keeps a 6-byte entry for
each in a table on its stack, 80 of them, and gives up on an object with 80 or more. The code that makes a region's people (244D3h) then
frees the person's map entry, and the person is never made. The game's largest has 74 (Jark's), and an
item adds 3 (the item, its type and its name). The Weapon Merchant with the Loader's weapons has 92 and Jark 98. So `records_*` in
`dsloader/gamepatch.py` make the table room for 120 (the routine's stack frame 0F0h bytes larger: the
game's stack has some 20 KB it never reaches), and `test_records_fit` keeps the Loader's gifts under it.

### The Tome of Understanding

`dsloader/tome.py`. It is a scroll of the game's kind: object 1446, among the game's scrolls' numbers
(1400-1499), its object record the first scroll's, as only a scroll's kind of
object has its box's icon clicked. The picture that number had, the icon of two objects, moved to 2552. Its spell byte is one past 176.

Clicked, the icon has the game's routine (DSUN.EXE 8B690h) teach a scroll of those numbers its spell, or a
psionic power from 138 to 171. From 172 to 195 it would show "CANNOT LEARN FROM
THIS ITEM" and keep the scroll, and from 196 on the icon can't be clicked. There
DSCLOG (`INT B9h`) raises the reader's WIS, in the sheet and the creature
record, writes its message in the game's buffer, and goes on as for a power
taught: the game uses the tome up and shows it.

### Item types, names and icons

**Types.** DSCLOG adds the mod's item types (50, `len(npcitems.TYPES)`: [the
limits](DEVELOPMENT-INTERNALS.md#the-limits)) after the game's 115 each time the game reads its table in (`TYPES_EXTRA`; its
weapon types by item type, `kind_of_type`, cover them too). Among them are the short sword, the cloak whose
plus counts, the bone helm, the bone and obsidian great axes, a bone dagger (the only dagger a
water cleric may use), Galefang's metal dagger, Ironbulwark's (the game's leather shield's type in metal, for the classes of its
wooden one), the robes', the girdles' and the amulet's. As it copies them in (`PROBE_TYPES_FILL`) it also changes two things of the game's:

- It sets the air cleric's class bit (+10h, 1) on the game's dagger types (17, 33, 84, 94), so an air cleric of one class may
  use any dagger, as its sphere allows.
- It makes the Great Axe +3's type (2) metal (+8, from the 40h of no material, a ring's) and lets an earth cleric wield it. The
  icon's head is the metal axe's grey and teal, and the weight 70 the metal great axe's.

**Names** (`dsloader/names.py`) are entries added after the game's 322. The game puts
the item type's material before the name when it shows one.

**Icons** are objects in the Loader's copy of `SEGOBJEX.GFF` (`dsloader/icons.py`), which DSCLOG has the game open instead
of its own (its `INT 21h` hook). An item on the ground is drawn with its object's icon (the thing's map record,
+0Fh), so the Loader's items lie there as their icons too, dropped or left by the dead.

- The items' pictures are only given while the game has the copy open (`icons.ready`, DSCLOG's `objects_on`; the dice log's
  `icons.COPY_OPEN`, reset on attach): `icons.repaint` sets them each 3-second pass.
- An item the Loader makes (`npcitems.add_to`, `pickpocket._link`: the arena's Ring +1, a new character's Short Sword) gets
  its picture at once (`icons.fit`). An inventory opened before the pass would draw the plain
  picture, cache it in the item's `+0Ch`, and keep it until the item was clicked.

**Without the dice log** the rings are plain rings without a name, and the game doesn't have the sword, cloak and helm types: don't
load a save that has them in the original game. Where the game adds up AC and saving throws, DSCLOG
counts the rings and the cloak (`INT F8h` and the save probes). Shadowseeker's sight is the game's way with a magic item's
spell: readied, it puts Detect Invisibility on its wielder.

### Tall pictures in the item box

The box draws a picture of 16 or less in a frame with its text from 28 down, and a bigger one
bare with its text from its height + 12 down (8BBE4h). So at the Polearm's 36
its lines ran out of the box, and at the gythka's 22 its last row (`Hit -1`, a
wand's charges) sat at the edge. The copy of `SEGOBJEX.GFF` has, for the box alone, a copy of each carried item's picture taller than 16, drawn
16 at most (`icons.BOX_TALL`, `BOX_SMALL` on, 2900-2962; `icons.fit_box`; every carried
thing's: a type not in `icons.SCENERY_TYPES`). DSCLOG's `BOX_PICS` (gamepatch `box_picture_item`,
`box_picture_object`, always applied) has the box's picture routine (8C2F1h, the
box's alone) load the copy (8C344h: an item's picture number, +0Ch; 8C384h: its
object's icon, which it then keeps in the item as it is).

Wake of the Ravager's box is the same (99F3Ah), and its gythkas (23), two-handed weapons and the like put a weapon's
damage line on the row its INFO button shares. DSCLOG2's `BOX_PICS` (site 255, both places: 9A6A4h and 9A6E6h) loads the copies the
Loader adds to its OBJEX.GFF (`ravager.BOX_TALL`, every carried item's picture taller than 16,
a type whose flags have no 20h; `BOX_SMALL` on, 4100-4200: `ravager.box_copies`, from the sequel's PLNR pictures too).
The inventory and the ground draw the game's pictures, and the weapon specs' picker draws the Polearm 22 pixels (`weaponpages.POLEARM_FIT`).

### Icons that shine

The game cycles four runs of colours in the inventory: 1-5 green, 6-10 violet, 11-15 water and 240-248 fire. Its magic items'
icons have pixels in them.

- **The game's magic items** (`icons.SHINE`, 33 rows). Twenty stood still (the Parting Staff, the
  Chameleon Gloves, the Hornblade and others): every other pixel of their
  metal, gems or leather is now in a run. The Silk Armor's and the Living Cloak's greens are in a leaf's
  shades and the cycled green. Twelve more had a glint too small to see, and are brighter. The Gythka +2, which had the +1's picture, is drawn.
- **The Loader's items** glow in the run their stories call for (`icons.GREEN`, `MIND`, `WATER`, `SKY`: the water's with white; fire for any
  other magic weapon), and a wielder's figure glints in the same (`spritegear.glow_for`).
- **Pictures shared with a plain item.** Cahulaks +1 share the cahulaks', and Light of Dawn and El's Ring the
  plain ring's. Theirs is a new picture (BMP 2653-2655, their OJFF's +0Ch pointed to it), and the plain ones keep the still one.
- **Tanelyv's chest piece** is object 2004 (its item names picture −2004; the Wyrm Temple's script 161 makes it with the arm and leg
  pieces, 1362 and 1363), with an icon to itself, 2248, so it shines in place as they do.

### Alagorn knows them

Alagorn's new menu lines are in the Loader's copy of his scripts
(`dsloader/alagorn.py`); he knows an item by its picture.
- Scripts 212 and 213 with every story would overflow the script buffer, as
  the [Trustee's](#what-dinos-and-the-trustee-say-about-them) once did, so
  212's clothes are told by a copy of it (script 220), its rings and other
  items by another (221), and 213's weapons by a copy of 213 (222). His talk
  (script 211) calls each part by its offset in its script, so only the
  called script's number changes.
- Each story's lines must stand in the script that shows its menu. The game clears a script's 16 locals when it
  returns from another script (0D0BEh), and the locals say which items the party carries: told from a script of
  its own, a story takes the party's other weapons off his menu.
- The arena's weapons and the missiles are whole parts of a script of the Loader's (224, `alagorn.OWN_SCRIPT`,
  `own_parts`), each with its own test, loop, menu and stories; `with_own` puts their two replies into his menu of
  weapons and armour (211). With every switch on: 222 is 10,974 bytes, 220 11,052, 221 10,042, 224 3,398, all under the
  limit (`pensasks.LONGEST`, 11,376). A kind whose copy is too long (or not as expected) is left out with its reason in
  `alagorn.LEFT_OUT` and the log, not silently.
- The added "none carried" check replays the game's own tests with their own
  jump targets: skipping one leaves the game's if/else nesting one level
  short.
- The two Rings of Protection have different pictures, so their one menu line
  joins two queries with "or", as the game's own tests do.
- Each item a menu shows needs a value saying it's carried, and a script has 16
  locals: the weapons menu's six game items, its loop's own and ten new ones
  are one too many, so items past the locals use the Loader's flags from 784
  on (set afresh as the part starts, as the locals are). The new stories'
  "none left" test is one subroutine they all call.

### The sequel's weapon icons

Wake of the Ravager's weapons, and the great axes, take the sequel's inventory icons when the player has it
(`dsloader/sequelicons.py`, found as for its spell icons, `wotrart.find_resources`, and never kept in the repository; the
user's choice, 2026-11-25). Without the sequel the Loader's drawings stay (`icons.double_spear_icon`, `trikal_icon` and
`darts_icon`: 36 by 36, 33 by 33 and 17 by 16; the sequel's are 38 by 39, 31 by 29 and 15 by 11).

- **Which.** Its Twohand Sword's, Lotulis', Double Spear's, Trikal's, fast Darts' and Great Axe's pictures (OBJEX.GFF's BMP 3531,
  2390, 3898, 3899, 2165 and 2321; its plain darts, objects 703 and 732, have none). Its magic Great Axe's (2239, a gem in
  its head) is for the game's Great Axe +3 (object 1018), as a picture to itself (2727, the object pointed at it: the
  game's 2084 is Soulcrusher's too, a hand axe). Not the javelin's: the sequel's is a black stick in the game's colours.
- **Their form.** Most are `0FFh "PLNR"`. Some are `0FFh "PLAN"`: the same header and
  colour map, the pixels plain codes of that many bits, code 0 none. The trikal's (3899) is the
  game's ordinary run-length frame (`art.decode_frame`).
- **Their colours.** Each colour of the sequel's palette (RESOURCE.GFF's PAL 1000) is sorted by kind
  (`sequelicons.kind_of`), each kind in its brightness order: wood goes to the Quarterstaff's red-browns, steel to the
  item's material (the obsidian, metal, stone or bone blade's greys of the
  game's icons), a gem to the cycled green, and the rest (a dart's gold point, an
  outline's black) to the nearest stable colour.
- **Their shine.** A magic one shines in no more than `icons.glint` keeps of every other pixel of its steel and gold (of all of them for the
  stronger of a kind), and in every pixel the sequel's picture has cycling (the darts' four flight pixels; a plain one's
  lie still). The colour is the one the sequel's item has (`icons.RAVAGER_SHINE`: Lotulis +1 green, Lotulis +2
  blue, Double Spear +1 green and +3 fire, Trikal +2 blue, Twohand Sword +3 blue, magic Darts
  green, Javelin +2 green), and for one it hasn't, its kind's. The sequel's cycled runs are 1-5 blue, 6-10 violet, 11-15 green and 16-23
  fire. The clerics' Obsidian Lotulis +1 and Bone Great Sword +1 are in their sphere's fire and water. The fallback drawings shine the same way.
- **Their size.** The great sword is three steps longer than the sequel's, which draws it its long sword's size. The tall ones (the double spear,
  trikal, great axes, darts and the Great Axe +3's 2727) have their item-box
  copies in `BOX_TALL`, and DSCLOG's `box_tall` lists the same.

### The item tables' pictures

The icons in the item tables of `ITEMS.md` and `ITEMS-RAVAGER.md` (`docs/items/*.png`) are drawn by
`python -m dsloader.docicons`: each picture twice its size, the rest transparent. No test
compares the committed pictures with a fresh run, so after a change to an icon the mod draws (`icons.py`,
`namedicons.py`, `ravicons.py`) run both commands again.

- **Shattered Lands'**: `python -m dsloader.docicons GAME_FOLDER`, from the Loader's copy of `SEGOBJEX.GFF` in `dos/` (start the
  game from the Loader once first) and the game's palette. `docicons.ICONS` names each image's object. A new item needs its
  line there, and `tests/test_docicons.py` checks that every icon the guide shows is there.
- **The sequel's** (`wotr-*.png`, `docicons.RAV_ICONS`): the same with `--ravager WOTR_FOLDER`, from an `OBJEX.GFF` and the sequel's palette (RESOURCE.GFF's
  PAL 1000). WOTR_FOLDER must hold the **Loader's copy** of the objects under the name `OBJEX.GFF` (`dos/OBJEX2.GFF`, made at
  a start of the sequel with Shattered Lands' folder set; a link will do) beside the sequel's `RESOURCE.GFF`. Given the sequel's own file
  by mistake, the swapped and redrawn pictures come out as the sequel's, and ten names are missing (109 of 119 pictures made).
- The sequel's pictures are PLNR (`wotrart.decode_plnr`), PLAN (`docicons.decode_plan`) or, for one taken from Shattered
  Lands, its form (`icons.decode`).

**Dunesong at the Bowyer's target.** Shooting at the target in Teaquetzl runs script 178, which
counts the bows in hand (objects 1017, 1039 and 30007: the bow, the Bow +2 and Phrain's Bow) into
variables 1 to 3, added up at 40Dh. The Loader's copy (`bowyer.with_dunesong`) jumps from there to
code added at the script's end, which counts Dunesong (2594) into variable 5, adds the four and
jumps back to 41Ah, so nothing in the script moves. The target itself: [the Bowyer's archery
target](DEVELOPMENT-INTERNALS.md#the-bowyers-archery-target).

## The Chitinward

([In the items page](ITEMS.md#the-chitinward).)

How: three item types of the mod's (`game.KREEN_TYPES`, 159-161: the chest, the arms and the legs), worn in
the leather chest, arm and leg armour's slots (`npcitems.TYPES`), of no material, AC 1 each as
leather's (`worldgear.CHITINWARD`: no plus since 3.0.0, the user's, +1 before; priced as plain metal armour, 1,500, 3,000 and 3,000). The game's equip test (DS 6EE5Ch)
lets a thri-kreen (race 8) use only what is held or worn in a hand or at the neck (an item type whose worn
slot is 0, 5, 7, 0Bh or 0Ch), the rest "THRIKREEN CAN'T USE". DSCLOG's `KREEN_RACE` (the race test at
6EEAEh, patch `kreen_race`) sends a thri-kreen with one of the three (`KREEN_DX`) on to the class lists'
test instead, where `PROBE_CAN_USE` refuses them to anyone not a thri-kreen; to the class rules
(`restrict.py`) they are not armour, as Bracers of Defense aren't, so a druid kreen wears them. A
thri-kreen's own AC 5 is the base the pieces count off, as for anyone. The champions' Tohr-kreen wears
the chest (`champions.SLOTS`), so it is in a game only where the champions' bout happens; the arms are the
Guardian's (object 216, the Wyrm School's thri-kreen, with Ironbulwark) and the legs Skycutter's Gemfields
thri-kreen's (2598), both `worldgear.MAGIC` gifts (the user's, 2026-12-08).

In Wake of the Ravager the types are the sequel's 148-150 (`ravager.KREEN_OWN`, after `GLOVES_OWN`, so
the sequel's numbers before them stay), DSCLOG2's site 126 the same test (77569h, its equip test at
77514h). The greater set (`ravgear.GREATER_CHITINWARD`: +1 since 3.0.0, +2 before; priced 8,000, 6,000 and 6,000, its chest
with Free Action, power 176) is Gamemaster Yiss's (object 531). A party carried across keeps its lesser
pieces (`ravdress.py`, `ravitems.py`). A saved game's pieces take today's plus as it plays
(`worldgear.mend_items`; the sequel's `ravgear.mended_shell`), and so do an older save's on the way across
(`ravtransfer.item`). Both sets use the same drawn shell plates
(`namedicons.CHITINWARD_CHEST`, `CHITINWARD_ARMS` and `CHITINWARD_LEGS`), with green shine on the ridges. The greater set uses an amber-bronze shell and its own sequel picture objects. Tests: `tests/test_ravrestrict.py`,
`tests/test_ravgear.py`, `tests/test_champions.py`.

## Bracers of defense

([In the items page](ITEMS.md#bracers-of-defense).)

How: where the game's AC routine asks DSCLOG about each worn item
(`INT F8h`) and where it starts a saving throw's modifiers (`INT F9h`), DSCLOG looks at what else the character wears.

The pairs are one item type (`game.BRACERS_TYPE`), their AC 10 less their plus, priced
by `worldgear.bracers_price` (the DMG's 3,000 a point). The pens' defiler wears the AC 8 pair
(`kalzith.gear`). In Wake of the Ravager they are the mod's type there
(`ravager.mod_type`, which DSCLOG2's `ARMOUR_TYPE` and `PROT_AC` know): the sequel's
magic bracers (its type 20, objects 30007 and 30008, and the people who carry them)
are made so by `ravager.bracers_objects` (the +1 AC 4, the +3 AC 2), and the
people's plain Bracer (object 825) too, as AC 9; the shops' plain one (sellers 152
and 154) by `ravgear.REPLACED` (AC 8, a picture object of its own; with the new items' switch and
Shattered Lands' folder, as the rest of `ravgear`; without them `bracers_objects` makes the two shops' pair
the AC 9 one too, so no copy of the sequel has its leather pair left). Their pictures:
`ravicons.SWAPS` (each tier's; the plain one the Loader's **Bracers of Defense AC 9**). The sequel makes its
people as a new game starts, so a game saved before keeps the bracers it has (in the new pictures, which are
changed in place); its two sellers get the AC 8 pair beside their plain one (`shopstock.SELLERS`). Played:
[log](../playtest/logs/2026-11-29-leather-bracers.md)
(the pens' defiler's pair bought; the AC 8 pair worn in the sequel, from a record made by hand: its shops are far from
any save); tests: `tests/test_ravager.py` (`test_bracers_objects`), `tests/test_ravgear.py`,
`tests/test_kalzith.py`, `tests/test_worldgear.py`.

## Robes

([In the items page](ITEMS.md#robes); `robes.py`.)

The robes are one new item type (`ROBE`, the 26th of DSCLOG's types,
`game.ROBE_TYPE`): the cloak of protection's record worn on the chest (+9: 1),
its plus counting for AC (+0Fh, 80h), of no material, for preservers,
psionicists and druids (+10h: 190h). `BRACERS_AX` answers for it as for the
bracers, so it is no armour to the class restrictions, the casting test or the
protection rules, and its plus counts only without armour (`PROBE_RING_AC`'s
bracers branch). The Ashen Robe is +1, the Veiled Robe +2, and the plus tells
them apart: `ROBE_PLUS` finds the one worn on the chest (`WORN_SCAN`).
`KIT_SAVE` adds 1 to every save for +2, and for +1 to a save against a wizard's
or priest's spell (0-137); `PROBE_SLOTS` adds a wizard slot at spell levels 1-3
for +2 where there are any, unless the robe has a power of its own (+0Fh, the sequel's word at +10h): the Wyrm Silk
Robe, which gives a druid a change of shape a day more instead (`robes.changes`, `Shape.left`). The Loader: `restrict.is_robe`, `robes.save`,
`robes.slots`, `GameData.protection` (not armour). The icons are drawn
(`icons.robe_icon`, objects 2580 and 2582); Kel's object (107) carries the
Veiled Robe in the data (`worldgear.MAGIC`), and the pens' defiler's Ashen Robe is put
on him with his cloak, Bracers of Defense AC 8 and scrolls (`kalzith.stock`).

## Girdles and the amulet

([In the item tables](ITEMS.md).) Three more of DSCLOG's types follow the robe:
`GIRDLE_BACK` and `GIRDLE_URNST` (the 28th and 29th), a belt's record each (+8:
40h, +9: 2, the waist), and `MR_AMULET` (the 30th), a necklace's (+9: 7, the
neck), every class (+10h: 1FFFh); `game.BACK_GIRDLE_TYPE`, `URNST_GIRDLE_TYPE`,
`MR_AMULET_TYPE`. `EXTRA_WORN` asks `WORN_SCAN` whether a creature wears one in
its slot (`WORN_SCAN` now keeps the item it found in `ws_item`).

- **Girdle of Back Defense:** `ITEM_REAR`, called first from `PROBE_STEALTH`,
  clears the from-behind and backstab flags ([BP-1Ah], [BP-24h]) when the
  target wears it and takes their 2 each back off the lowered THAC0 ([BP-20h]).
- **Golden Girdle of Urnst:** `ITEM_REAR` also adds `URNST_AC` (3) for a melee
  attack ([BP+0Eh] 1) whose weapon type ([BP-4]) is a long or short sword in
  the spec kinds table.
- **Amulet of Magic Resistance:** `AMULET_SITE` (`NS_IMAGE+27`) replaces the
  `cmp word [bp-0Ch],0` after Mind Bar's +75 at 7A4FDh in the routine that
  works out a target's magic resistance (7A4A1h): `AMULET_MR` adds
  `AMULET_PERCENT` (15) when the neck holds it, then makes the game's compare.
  The game's spells stop at 5th level, so it never shatters (AD&D's does on a
  6th-level spell or higher, which is left out on purpose).

The Loader's dice log names each (`_thac0_breakdown`'s Urnst part,
`_magic_resistance`); `GameData.wears_type` reads the slot. The
icons are drawn (`icons.ICONS`, objects 2606 to 2609, 2612 and 2613); placement
is `worldgear.GIFTS` (Kel, Wyrmias, the Troop Leader).

## The pens' defiler

([In the features page](FEATURES.md#celgor).)

The pens' defiler is [Celgor](#celgor-in-the-arenas-opening-show), once he has won the arena's opening
show. The code still calls him Kalzith (`kalzith.py`, the creature's name in the copies' records until
the dice log renames him, the Options key `kalzith` that settings.json keeps): Kalzith was the pens'
defiler before Celgor replaced him, and since 2026-12-15 (Daaki's: no Kalzith anywhere a player looks)
nothing shows that name; his talk, Dinos's and the Trustee's questions and the dice log all say Celgor.

How: he is the game's own kind of person, in the Loader's copies of three of
its files, which DSCLOG has the game open instead of the
originals:

- `SEGOBJEX.GFF`: object 1000 (a person's object with the Defiler's picture,
  and a slave's record, Dinos's, with his name and a defiler's class), and his
  scrolls' objects 1440 to 1445 (copies of the game's scroll object, with a
  scroll's picture). The game teaches a scroll's spell only from an object
  numbered 1400 to 1499 (any other it casts); its own end at 1432, and the
  numbers after are pictures, most of them other objects' icons, which the copy
  moves to pictures of their own (2440 to 2445). None of these objects is the
  game's. Scrolls bought with earlier builds (objects 1001 to 1006, which cast
  their spell) are renumbered wherever they are.
- `RGN29.GFF`, the slave pens: an entry setting him in his pen.
- `GPLDATA.GFF`: his conversation (script 218, after the game's 217), its entry
  in the game's table of script entry points (which saves go by: the Loader's three
  entries, his, Semyon's and Pehtucl's chest's, are always there in that order,
  whatever the switches, so a save's numbers never point at another script;
  `kalzith.ENTRY_SCRIPTS`; the Loader's script numbers are in
  `kalzith.LOADER_SCRIPTS`, checked by `test_scriptnumbers`), the command
  in the pens' script that runs it when he's talked to, and his portrait
  (portrait 101, a number the game leaves free): his own face, painted for the
  mod (`kalzithface.py`: 32 rows of 32 indexes of the portraits' palette, PAL 1,
  only colours the game's own portraits use and none it animates).

His state is in the game's own flags (760 to 763: met, friendly, cold, his
scrolls given; the game uses flags up to 755), so a save keeps it. The first
time the party is in the pens, the Loader puts his six scrolls among his
things (from the game's free list, as for
[the arena's ring](FEATURES.md#new-items)), once a game. All of it waits until the free lists have room for
everything past the game's reserve (`ring.RESERVE`), so that he is never left with part of it (Codex's #849). If he is killed, the
Loader marks it (flag 772) and the others speak of him as dead (see
[Dinos and the Trustee](PEOPLE.md#what-dinos-and-the-trustee-say-about-them));
after the party's escape he is gone from the pens with everyone else.

With his scrolls the Loader gives him his gear, worn (`kalzith.gear`, flag
776): a Quarterstaff in the right hand, a Cloak (the game's own), his Ashen
Robe on the chest and Bracers of Defense AC 8 on the arms (`worldgear.bracers(8)`; with the rest, so in a
game where he was stocked before he keeps what he had: flag 763, `STOCKED`). His shop sells these too. The shop's list (built at
`8347Ah`) takes every entry of the merchant's item lists whose kind is an item
(`+2` = 1) and whose record is below 9999, worn or not, and buying (`8382Dh`)
checks only the price against the party's money; nothing in the game marks an
item a merchant won't sell. Once he carries nothing, his shop isn't offered any
more ("Anything left to sell?" "Nothing. You've bought every scrap of hide I
had, and the robe off my back. More takes time I don't have.", flag 778): set
while talking with him (the last thing just bought) or while the map is
running. (DSCLOG counts the game's map loop; it doesn't run
while a talk, menu or shop is open.)

Killed, he leaves one of the scrolls he still had, chosen at random, and
whatever of his gear he still had, in his body where he fell, and the Loader
logs the scroll ("Celgor leaves: Scroll of Blur"). The game puts everything a
dead person carried in the body; the Loader takes the other scrolls out of it
(flag 777, once).

He is a slave of the pens like the game's own (his record is Dinos's): attacked,
he turns on the party as they do, and only the guards near him join the fight.

## Celgor in the arena's opening show

([In the features page](FEATURES.md#celgor).) Daaki's, 2026-12-14; `celgor.py`.
With the switch *Celgor* (settings key `kalzith`), Shattered Lands only (the sequel has no such show).

**The game's show.** As a new game starts, the party watches from the arena's gate while Celgor (the
arena's Defiler, object 296: a 9th-level defiler with 18 hit points, THAC0 18 and a Bone Dagger)
fights a Rampager (72 hit points, AC -4, 25% magic resistance, a flat 20 acid on a hit). The first
claw that lands kills him, and he won 1 show in 13 played. Nothing in the game's scripts asks who
won: the arena's script 2 at 2524h, run again and again while flag 16 is clear, says its lines and
starts the bout (22h, action 14) the first time, and once the fight is over (var 137,32 at 0)
"Gladiators: Step forward" and flag 16, either way. A living Celgor is taken off the map as the
fight ends.

**The stronger Celgor** (the dice log's `Show` watch, only in the arena with the party's leader on
no side, rings.SIDE_NEUTRAL: the show's spectators; object 296 is also the Defilers of the arena's
waves and of the war). The game makes the show's fighters afresh as the fight begins, so the change
is made as he is first seen in it:

- his sheet: a 7th-level fighter dual-classed to a 10th-level defiler (classes 18, 9; levels 10,
  7: a 9th-level defiler casting as an Arcanist's 10th, the kit's level being the helpers' for
  party members only), STR 18, 3 attacks in 2 rounds, 45 hit points, saves 10/9/11/12/10 (each the
  better of a 7th-level fighter's and a 10th-level wizard's, the Player's Handbook's for a human
  dual-classed past his old class's level: `tables.class_saves`, the defiler counted a wizard), an
  XP value of 2,000 (the game's own people's ladder: 120 for 3rd-5th level, 650 for 7th-level
  fighters, 1,400 for the 8th-level templar); given back as it was once the fight is over (the
  game hands a sheet on to the next creature of the object);
- his creature: 45 hit points, STR 18, THAC0 14 (the creature's own byte, +1Fh, is what the game
  uses);
- his Bone Dagger taken (back to the game's free items) and the Ashen Robe put on (in his first
  item list, as `npcitems.add_to` puts anything worn by someone not of the party: the list the
  game's AC routine reads; +1 AC);
- base AC 10, a human's (Daaki's, 2026-12-14; the record's is -3, which with DEX 25 and the robe made
  -10): AC 3 with DEX 25's -6 and the robe;
- Erdlu Claw (effect 6, spell 197) in the table of active effects, as foeset.py adds it, every pass;
  once a fight what he cast before it (`SHOW_SPELLS`, Daaki's): Spirit Armor (effect 56, spell 38:
  armour 4 from every side, AC -3, and +3 on saves but PPD), Stoneskin (effect 48, spell 52, 1d4+5
  blows stopped whole) and Mirror Image (Mirror Images, effect 25, spell 19, 1d4+3 images: each blow
  that lands strikes an image on a d100 of 75 or less, DSCLOG's `NS_BLOW`) and Blur (effect 55, spell
  12: -2 to hit him, and with the spells as the manual has them +1 on every save, the Fear's and the
  acid's among them, DSCLOG's `BLUR_SITE`), the charges a 10th-level
  caster's at +8 of the entry, as the game's spell records count them; one ended is not put on again.
  Each charge used floats over him ("Stoneskin: 5 left", *Names over figures*).

Played: the game's Celgor won 1 of 13 new games' shows (untouched), this one 16 of 20 (base AC 10 with
Spirit Armor, Stoneskin, Mirror Image and Blur; without Blur 9 of 20; with Shield and Mirror Image alone 10 of 20; before them,
base -3 and Cloak of Bravery, a memory prototype won 10 of 20).

**The outcome** goes in the game's number 138 (`RESULT`): 1 once the Rampager lies dead with Celgor
standing, 2 once he is down (told by his creature's number: a dead creature's object is 0 at
once), or by his record as the fight ends if a pass missed it. An outcome is written only while 138 is still 0,
and only at the numbers' table found (read, the pointer looked at again, then written); with no table, or one
that moved, `Show` keeps the outcome and tries again next pass (`Show.outcome`, Codex's #892,
`test_celgor`'s `OutcomeKeptTests`). The arena's script waits for it: its
test at 25F0h becomes a jump to a part of the Loader's (`with_show`), which counts its runs in number
139 and goes on to the game's lines once 138 is told (or after 2,000 runs, a few seconds, for a game
without the dice log). Won: the Announcer says "The rampager falls! The defiler Celgor lives to burn
another day. Guards, take him back to his pen!", Celgor is put back on the map (25h, in view below
the gate at 27, 18: a thing far from the party doesn't walk), made neutral (field 74) and walking
(field 75 at 8, as script 2 sets Semyon's before his walk out: without it 3Ch does nothing), walks
to the party at the gate (3Ch to 30, 12) and, as he gets there (6Fh, to the Loader's part), has a
word for them with his own portrait (121, `celgor.FACE`) and goes through the gate to the pens: taken
off the map there (5Eh to region 255), as the game's own Semyon is (the party fills the gate: a walk
on ends where it starts). 138 is then 5. One held up on his way is taken off after 30,000 runs.
Then the party's turn, as in the game.

**His sheet.** The game gives a new creature the sheet already in memory whose own word (+10h) is its record's, and
fills a free one of its twelve only when there is none (21A0Fh); it frees a sheet once nobody has it (211DFh). The pens'
defiler was made from Dinos's record with its word, -78, which the Trustee, Gilal, Mirlon and Scar's henchmen have
too, so all eight had his classes and, after a win, his strength. His record has a word of his own now (-1000);
`ownsheet.give` moves him in a save from before, and `celgor.mend_slaves` puts the others' sheet and hit points right.
The pens use eight of the twelve. The Tari's word (-7) is the Low Warrens' thugs' too: -1060 now (`monsters.Manual.own`).

**The pens.** The pens' entity table puts the defiler (object 1000, named Kalzith in the record) in his pen
in every game the Loader made. What he is there goes by number 138:

| 138 | What it means in the pens |
|---|---|
| 5 | he won, and is there as Celgor, stocked with his scrolls (`kalzith.stock`) |
| 2, then 6 | he died: no defiler, no scroll shop |
| 0, then 7 | a game from before, its show the game's: he goes the same way (`celgor.OLD_GONE`; Daaki's, 2026-12-15: no Kalzith anywhere) |

- At 2 and 0 the pens' master script (MAS 41) takes him off their map as the party first comes and sets the second number.
- At 5 the dice log names the creature Celgor (`rename`) and gives him the arena's strength: his sheet made the stronger one,
  45 hit points once, STR 18, DEX 25, THAC0 14, base AC 10 (AC 1 with the robe and Bracers of Defense AC 8 he wears there), and
  none of the show's spells. His talk (script 218) tells Celgor's story and has "How did you beat a rampager?" (a trained gladiator and an
  Arcanist; Daaki's words). Dinos's and the Trustee's questions name him
  (`pensasks.CELGOR_*`, each question with a flag, 766, 768 and 773: gone once answered in that talk, #950).
- A load runs no master script, so a game saved in the pens with 138 at 0 or 2 had him in his pen until the party
  next came in. The dice log names his thing to DSCLOG (`THING_GONE`, the header's +196), which takes it off
  the map from the main loop by the game's routine (`THING_OFF`: the one 5Eh to region 255 calls, DSUN.EXE
  1DF3h:0909h). Once he is gone it sets 138 as the script would (`celgor.Show.gone_on_load`; Daaki's, 2026-12-20).
- The code finds him by either name (`kalzith.NAMES`).

**His figure and face** (Codex's pictures, `art/celgor/`, in `celgorart.py`): pictures 3150
(walking, 15 frames in the order of the arena Defiler's 2123) and 3151 (fighting, 12 frames as 2124),
put in the Loader's SEGOBJEX copy (`celgor.figure_chunks`, none where a copy of the game has either
number), and portrait 121 in its GPLDATA (`celgor.face_chunk`; `speakers.py` names it). Object 296 is
also the waves' and the war's Defilers, and object 1000 the pens' defiler, so the objects keep 2123 and the dice
log changes Celgor's map thing instead (`celgor.own_figure`, run from the `Show` watch once the copy holds
3150): a thing of object 296 drawn as 2123 in the arena while the leader is on no side or 138 is 1 or 3
(his walk to the gate, when the party may be on its side again), or of object 1000 in the pens with 138
at 5, gets +18h = 3150 and +0Fh (its picture cache slot) = FFFFh; the view is drawn again (DSCLOG's
redraw word) and the game loads 3150, and 3151 in a fight, as for any picture. Whether the copy holds his pair
(`celgor.figure_in`) is asked once a game; on Dark Sun Recompiled 3150 has the frames of a figure that moves while it
stands after its own 15 (`idle.grown_from`), and the steps are the Defiler's, whose picture has the same number of frames
of the same sizes. The show's line at the
gate and the pens' talk (`kalzith.conversation`: 121 with 138 at 5, the old face 101 else, which nobody sees now) show portrait 121.

## Semyon

([In the features page](FEATURES.md#semyon).)

If he walks out of the arena alive, he is in a pen of the slave pens with a talk of his own, and when the slaves break out
he fights at the party's side.

**Into the pens.** In the Loader's copy of `GPLDATA.GFF`, the command that takes him off the
map when he walks out after the fight (script 5 at 2400, run only from there)
first sets the Loader's flag 770. The game's other exits don't reach it. The
Loader sets flag 771 if it ever sees him dead (his record's hit points or
status). The pens' script ends with two commands after everything of the game's, which keeps its place:

- If flag 770 is set, 771 isn't, and he isn't in his pen yet, make him there. It is the command the arena's script uses
  when he is untied (25h, his object 280).
- Run his conversation (script 219) when he's talked to. It has an entry in the game's table of entry points.

Flags 764 and 765 (placed, met) keep the rest, so a save keeps him.

**The breakout.** The arena's script 3 moves Scar and his henchman to the pens (5Eh to region
41) when the party reaches the west exit after Scar's plan is agreed. In the
Loader's copy, the henchman's move (at 1828) becomes a jump past the script's
end, where that move is made, then Semyon's, to a square beside them (74, 68).
He goes if he is recruited (the game's flag 6), not seen dead (771), in the arena and
not against the party (his field 74, the side, not 2). Then the Loader's flag
782 is set and the script goes on where it was. With 782 set, the pens' script
leaves him on the party's side, and his conversation has the breakout's line
instead of his menu, until the escape (the game's flag 503).

**His side.** His object is the arena's, made for a man who fights beside the party: on the
party's side, and with 0 in a byte where every slave of the pens has 12. In his
pen the pens' script makes him as they are, once (flag 779), with the command the game's scripts
use to change someone (40h: his fields 74, the side, to 4, theirs, and 70 to
12). Attacked, he then turns on the party like any of them, and only guards near him join the fight. In a fight in the pens he isn't
on the party's side.

**His gem.** "Where was that gem again?" is in his menu until the game's flag 32, set by script 8 as a grain pot gives the gem up. The arena's
script 5 hides his talk of it there by the same flag.

**The weapon shipment** is a small quest (the Loader's flags 756 to 758; the game's run to 755):

1. His answer to "Seen anything useful?" sets flag 756.
2. Each pass in the pens with it set and flag 757 not, `semyon.ship` puts Spellthorn on the
   pens' weapon rack, then sets 757. The rack is found by its object (2599) among the map objects. The game makes a region's objects
   as the party comes near them, so nothing happens until it has made the rack. Its item type, 6Ch, is a coffin's too. The sword is an
   item record from the game's free list, first in the rack's contents
   list (the object its +8 names), and from then on kept and saved as any item. It is a double spear +1 (`worldgear.SPELLTHORN_1`, object 2762). Up to 3.0.8 it was a bone polearm +1
   (object 2572) called Thornwall. Both have the same name number (`worldgear.SPELLTHORN`), which is what the Loader looks for, so an older save's reads Spellthorn too. So a polearm in a saved game stays as it
   is, no second Spellthorn is made, and Semyon's talk and Alagorn's story count either. A Spellthorn somewhere already
   (the rack's data had it from 1.2.0 to 2.13.4, so a save from then that has been
   to the pens) sets 757 with none made.
3. Once a party member carries it (any of its three item lists, or a bag in one), `semyon.found` sets flag 758. "Seen anything
   useful?" goes from his menu for good, and it has "We found what was in that crate."
4. That reply pays each member 250 XP (`FOUND_XP`, as much as the game gives for letting him into the Alliance), in the
   narration's box (2Ah: the stone sun for a portrait, `pensasks.reward`), with the reward's sound (53) just before
   it. Bit 12 of word 239 (`semyon.PAID`, beside the [leftover items](#the-games-script-bugs)' bits, since all
   808 flags are taken) is set first, so it pays once, and the reply is gone after.

The journal's quest is open until he is told, and over once he is dead or the party has left the pens, with the weapon or without it.
Verified: [log](../playtest/logs/2026-12-30-semyon-thornwall-reward.md), and [the question gone after it](../playtest/logs/2026-12-31-semyon-shipment-talk.md). Tests: `test_semyon`, `test_quests`.

## What Dinos and the Trustee say about them

([In the features page](PEOPLE.md#what-dinos-and-the-trustee-say-about-them).)

How: in the Loader's copy of `GPLDATA.GFF`, their scripts (139 and 146) keep
every byte where it was, since the game's jumps go to fixed places. Two
commands become jumps to code after the script's end: the one starting the
menu's part goes to the same command followed by the new questions' flags
(766-769, 773, 774), and the menu goes to a copy of it (the game's own bytes)
with the new questions after its last about someone. Each then jumps back to
where the game's script carries on.

Celgor's questions show with 138 at 5 (found in the pens, alive or dead) or at 6, `LOST_GONE`: dead in the
opening show, where the Announcer names him to the party ("This day the mage Celgor will battle a fearsome
rampager.", script 2 at 2536h). An `Ask`'s `instead` lists the answers that take the usual one's place, each
with its test. At 7 (`OLD_GONE`, a show no Loader watched) there is no question: he may have won it.

The Trustee's script is nearly full, so his answers go where the game's own menu was (`with_asks`' `reuse`,
`_in_old_menu`): the jump put over that menu leaves some 390 bytes of it that nothing runs. An answer that
doesn't fit there goes after the script's end like the rest.

That (with [his busy line](DEVELOPMENT-CHARACTERS.md#picking-pockets)) makes the Trustee's script
11,237 bytes of the 11,376 it may have (`pensasks.LONGEST`), and the game reads every script into one buffer of 10,000 bytes
(a script that calls into another reads it in over its own). One of 9,800
bytes ran; one of 10,000 ended with "BAD GPL EXIT" (the game's own largest is
9,792). So the Loader's copy of the game makes the buffer 11,776 bytes where
it is allocated (`push dword 10000` at 6A692h becomes 2E00h), about 1.7 KB
more of the game's memory. The Loader's copy of Wake of the Ravager has the same
change (`script_buffer` at 73318h; the sequel's longest script is 9,985 bytes).

## The game's people's gear

([In the bugs fixed](GAME-BUGS.md#who-turns-up-and-how); `people.py`.)

The game makes a person's items in its backpack list (+0Ch) and puts them on only at its first
action in a fight. Verified: [log](../playtest/logs/2026-11-06-npcs-equip.md). Kurzak with two weapons fought
"main hand" with Shadowseeker +1 and "off hand" with his obsidian sword. A blow from outside a
fight is struck before the game starts it: Gerakis's sling shot at Legcrusher hit AC 9 with the
game's fight still off, which came on only after his alarm call was read.

**Kraxis (Shattered Lands).** The Loader prepares the pack and the ending together.
If either copy fails or the scripts differ at the patch sites, the game keeps its
usual reward. Otherwise `worldgear` copies item 2605 into object 271. Only the
Army Commander with object word −271 and both weapons gets Dragonsbane in slot 3
and the Great Axe in his other hand. The party's half-giant rule is unchanged.

GPL 62 still sets flag 272 at 048Dh in the first wave. Only the patched spawn
at 1229h sets flag 396, unused by the game's GPL and MAS scripts. At 16E5h
that flag sends the party to loot the sword from the body and skips to 174Bh.
An older save with Kraxis already present keeps his old pack and the give at
1720h, with the ground fallback at 173Ch. A save before his arrival gets the
new pack when he appears. Arena win 5,000 (GPL 2 at 0ACCh) reaches GPL 62 at
0FAAh and sets word 49 to 3 without spawning him, so it keeps the give too.

**Weapons on the figures.** After the gifts and any change to Kraxis' pack,
`npcgear.py` makes separate pictures for the people in `npcloadouts.py`.
For Wake it works only after `ravfigures` supplies the redraws. Each object
uses the first entry whose item types are in its pack, counting duplicates.
An empty tuple is the usual outfit. The choice is made when the Loader builds
the object file. It does not follow later changes to a backpack or change a
picture already stored on a saved map. Party equipment still uses the game's
own drawing routine.

The [studies](https://github.com/daaki85/darksun-obsidian-edition/pull/1117)
supply 78 Shattered Lands and 95 Wake variants, and more were drawn later. `npcgear.zip` holds the changed
pixels in frame order, and its index identifies each source by picture, script and SHA-256 digests. A different source or an
occupied destination leaves that figure alone. Numbers start at 7400 in each game. Shattered Lands uses
the next BMP for combat where needed, Wake the CBMP of the same number.
The studies' few numbers that an area's palette changes are moved to fixed
colours (`SL_STEADY`, `WAKE_STEADY`). A private SCMD keeps the original steps and times. Only the drawing offsets
change to allow for a weapon reaching outside the old frame. See the
[DOSBox checks](https://github.com/daaki85/darksun-obsidian-edition/blob/obsidian-edition/playtest/logs/2026-12-19-npc-gear.md).

Rules for drawing another:

- **A two-handed weapon** is held the way the games' staff carriers (picture 1179) hold theirs: in one hand, upright while
  standing, behind the whole arm from shoulder to fingers, the other arm as the figure has it. Take no arm away to draw a grip of two hands:
  at this size the figure seems to lose it. In the low swing what lies behind the hand goes behind the legs
  (`test_two_handed_weapons_leave_the_arms`).
- **A one-handed weapon** is the party's drawing (`partyweapons`), fitted to the body, so
  people [carry them alike in every step](DEVELOPMENT-GRAPHICS.md#what-the-party-wears). It is at the picture's right from the front and from
  behind, as the games' people have it (pictures 246, 563, 980, 1179 and Wake's 1754).
- **A staff** is one width along its length, since the game's thick-ended staff reads as a club.
- **A wooden or leather shield** is brighter than the party's plain brown one: a round face with
  a rim, studs and a boss from the front, its boards from behind (at the picture's left). From the side it is a narrow one held out before the
  chest till a good half of it shows, as Wake's skeleton (1753), the only shield bearer among the games' pictures, holds its
  (`test_shields_have_a_face_and_an_inside`). In Wake a shield's browns are the nearest colours that no area changes.
- **A weapon already in the picture** is taken out of every frame first, or dots of it stay beside the new one.
- **A swing** leaves the fist the arm throws: in the front swing's second and third frames that is the arm on the
  screen's right, as the Tari's club shows.

**Empty hands.** `npcunarmed.zip`, in the same form, takes the blade out of three Shattered Lands bodies: 980 (the templar, Pehtucl's),
1484 (the guard, Kurzak's) and 1563 (the robed man). `areastory.py` gives the copy to a new area's person with `"gear": {}` and nothing to fight with in
the `loot`, so a prisoner or a dyer isn't drawn with a sword he doesn't have. Any other armed body stays as it is drawn, so look
at the figure before giving somebody an empty `gear`. A figure of our own needs a second folder (`art/grey-isles/sl/kalkin-unarmed`).

**Putting it on.** `People.watch` (from the dice log's item watches, each pass) puts each person's gear on as it comes
on the map, once each (by creature, name and object; forgotten with a new area or a game loaded). The
champions are left to `champions.Gear`, the party to the player. `plan` sorts the backpack by its
type's kind (+00h: melee, missile, shield, thrown) and where it is worn (+09h: 1 chest, 2 waist, 3
arm, 4 feet, 5 a hand, 6 head, 7 neck, 8 cloak, 9 a finger, 10 legs, 11 ammunition, 12 a missile
weapon: the game's item types, read in the running game), into slots nothing fills yet:

- The best melee weapon (its plus) goes to the right hand, but not one that takes both hands when the left holds something already.
- A shield goes to the left hand, or else a second melee weapon. Neither goes beside a two-hander, but a half-giant takes a shield there (Legcrusher).
- Rings go to the two fingers in turn. Keys, food and scrolls stay packed.

The game itself wasn't seen to put on rings, cloaks, belts, boots or amulets. Worn here, they count as the party's do:
Pehtucl's Templar wears his Ring of Protection +1, for AC 4 to the other Templar's 5 and +1 on saves (with the Isles on, Dirssa has the
ring). His Cloak of Protection +1 is in his chest, as it gives nothing under AD&D's rule with his leather shield.

Each move is `pickpocket.place`, after `itemgate.hold`. It finds the list for the slot, or makes one from the game's
allocator. With none to be had, or fewer than the 20 the Loader leaves the game (`ring.RESERVE`),
nothing moves, and the person is tried again on the next passes, up to `TRIES` (3), then left as the
game has it. Each person with gear holds two or three lists of the game's 200 things (`playtest/thingsfree.py`, 2026-11-07): about 21 more
in the pens (143 free after loading, 131 in the alarm fight). The game frees an area's lists as the party leaves it, so nothing builds
up. Test: `test_people.py`.

## Pehtucl's chest

([In the items page](ITEMS.md#pehtucls-chest); `pehtuclchest.py`, whose docstring has the detail.)

A USE command in the pens' master script (MAS 41: 6Dh, (place, script, object), as each cell door
has one running script 138) runs script 223 when the chest (object 1568) is used, from beside it
(the safe's distance test, op 80h: "You must be next to the chest"). Its parts are the
game's own: the thief test the safe in GPL 71 makes (the class flags' 400h), the scripts' skill
check (22h action 3: who, skill, bonus), the safe's bash odds, and the trap action (22h action 7:
object, square, the square from command 09h on the character). A trap object's item +0Fh is read
by the trap routine (DSUN.EXE 80A11h) as dice, reach and damage kind, not as a spell; the needle
(object 2667) is 02h, 2d6 poison on its square. The game opens a container as its USE script ends
(the script can't stop it), so the chest is made with the safe's item type (67h), which it doesn't
open, and `pehtuclchest.watch` makes it a chest (31h) once flag 796 is set, while the script waits
for a click. Flags 795 and 796; script 223 has its entry in GPLI (saves keep commands by entry).

## The champions' bout

([In the features page](FEATURES.md#the-champions-bout).)

`champions.py`, `bodyart.py`. The seven champions are objects 2660-2665 and 2659, copies of the game's people with their records
renumbered, named "Champion". Their items are left out and their gear put in (as [the new items](#new-items), after the person).
Their pictures are their kinds', and so are their sheets, the armour counting on top of their AC, but for some scores
(`champions.DEX`, `champions.STR`):

| Champion | Copy of | Changed |
|---|---|---|
| Tohr-kreen | the Tohr-kreen, 292 | DEX 18 |
| half-giant | the Guard, 293 | DEX 15 |
| mul | the Wild Mul, 290 | none: it has DEX 18 |
| halfling | the Renegade, 289 | DEX 22 |
| elf | an elven caravan guard, 103 | DEX 22 |
| defiler | the Defiler, 296 | DEX 18 |
| dwarf (2659) | Krikor, 16, the game's dwarf, in his picture | DEX 18, STR 19 (his is 12), and a 7th-level fighter as the elf is, not a 4th-level one of 20 HP (`champions.LIKE`: the elf's kind's HP, THAC0, hit dice, XP value, level, attacks and saves) |

The game's DEX tables (DS 7DCh missiles and initiative, 7F6h AC, a byte for each score 0-25; the Loader's and
DSCLOG's reads go to 25 too) give 22 +4 and -5, AD&D's. The game adds a dwarf's CON bonus to his saves as it rolls them.

- **The elf's bow** is the Spellarcher's Fine Bow (`champions.fine_bow`: a plain bow
  with the name entry `game.FINE_BOW_NAME`, as `spellarrows.starting_gear` makes it). DSCLOG's
  `FINE_HIT` goes by the item's name alone, so its +1 to hit is the champion's too, and the bow is on
  the elf's body afterwards.
- **Its arrows** are 24 Chill Arrows (`champions.chill_arrows`, `spellarrows.arrows_item`). DSCLOG's `PROBE_ARROW` marks a
  shot one whose spell arrows cast (`AMMO_ARCHER`) for anyone not in the party (combatant's creature above 3) and, in the party, for a
  Spellarcher. `ARROW_HIT` casts the arrows' spell then, so the elf's cast Chill Touch on a hit
  (the spell's save; a failed one takes 1 STR, Weakened), at its highest level, which also gives the
  arrows their plus (`ARCHER_LEVEL`, `spellarrows.archer_level`: +1 from 5th, +2 from 9th).
- **The halfling's missile weapon** is the game's staff sling (type 0, `game.STAFF_SLING_TYPE`), in the missile slot, which the
  game never weighs against the hands, so its bone short sword and shield stay. The game's slings
  shoot with nothing in the ammunition slot.
- **The Tohr-kreen's chatkcha** (`champions.CHATKCHA_TYPE`, the game's first plain one) sits in the missile slot the same way,
  Kreenfang held: thrown, two a round by DSCLOG's `OWN_THROWS` (any thri-kreen's, foes too).
- **The defiler** wears Bracers of Defense AC 6 (`worldgear.bracers(6)`; a save that has been to Mikquetzl's
  region keeps his pair, as the game made him there with it). It wears no
  armour or helm, so they count (`PROBE_RING_AC`, `INT F8h`, asks of any creature's worn items).

The scripts: the arena's deaths (script 3) say "This makes ... king of the
pens!" and set flag 19 only when a party member kills Scar (flag 19 is set at
the end of Scar's visit too, whatever happened, and by the pens' script 144
when he is killed there, so it doesn't tell); that handler (script 3 at 176h)
is hooked on Scar only in the arena (MAS 42 and script 2, and script 154 calls
it for region 2Ah alone), so a kill in the pens gives no bout. The command
setting 19 there (3A7h) becomes a jump past the script's end, to the same
command, then one setting flag 759 (KING), then a jump back. The arena's visits (script 2) count in the game's number 12; a visit past
the fifth (12 at 5 or more) opens with the default speech ("Once again,
expectant spectators...", 0AD4h), and its waves come from the random wave maker
(called at 1581h, since the count is over 4). Both are jumps to parts of ours
that, while the bout is due (12 at 5 or more, 759 set, 807 clear), say the
speech, and put the seven in (each a group of one: the wave's own subroutine at
9301 with its locals 12 and 13, as the game's waves do) and set 807 (FOUGHT);
else they do what the game did. What a jump leaves of a longer command is
filled with one-byte commands (`gpl.put_jumps`, with `gpl.FILL`, 61h, as every module's jumps
are), so the script still
decodes (the Loader's other
changes read it); and the longer script must still fit the game's script buffer
(`pensasks.LONGEST`), as the Loader's other script changes must.

The game's own count of visits ([the arena's count of fights](HOW-THE-GAME-WORKS.md#the-arenas-count-of-fights)):
script 2 marks the 5000th visit (number 12 at 5000, A58h) the war won, with
flag 10 set and a call to script 62 (at FAAh), which sets the final battle's state,
global number 49, to 3. Verified in play (no log kept). The 1000th trip is as its script reads
([unverified](DEVELOPMENT.md#unverified)).

Worn and wielded: the game's [item lists](DEVELOPMENT-INTERNALS.md#whats-known-of-the-save-and-records) work
for anyone, not only the party (and see [The game's people's
gear](#the-games-peoples-gear)): seen, a Tohr-kreen given Headsman in its held
list attacked "with Headsman +2 (1d10+2)" in place of its first two natural
attacks, its third kept; and two Tohr-kreen given scale chest armour in the
worn list went from AC 3 to -2 against the party's attacks.
`champions.Gear` (each pass of the dice log, in the arena) moves each living
champion's items, by type, to its slot (`pickpocket.place`, as the inventory
screen would), once; the defiler gets its scroll first (into its backpack, while
it still has one), a random one of `SCROLL_SPELLS` (Fogbolt, Spook and
Reflected Image) with the new spells on, else one of the game's wizard spells
(`defilerscrolls.spells`).

The body: the game makes a Dead Body (object 1101, a container) where a
creature carrying something dies, and puts its things in it (DSUN.EXE 59412h,
"push 0FFFF044Dh" before the call that makes an object at the dying one's
place). The map's records hold a picture number too (+18h) but the game
doesn't draw from it (changed in memory, nothing changed on screen), so the
object itself is swapped: `gamepatch`'s `champion_body` makes the push INT
81h (`PROBE_WORN`, told apart by its return address 2754h), "push 0FFFFh",
"push ax", and DSCLOG answers 2666 (`champions.BODY`) when the dying map
object ([BP+6]) is a thri-kreen (its sheet's race, +18h, 8), any of them, and
the game has the Loader's objects (`OBJECTS_ON`), else 1101. The body is in the Loader's
SEGOBJEX copy whatever the switches (`champions.body_chunks`, from
`worldgear.data_chunks`). Verified in play (no log kept). Object 2666 is a copy of 1101 (its record renumbered) with a picture
of its own, 2666 (`bodyart.py`: the Tohr-kreen's frame 8 turned on its side,
squashed to 0.75 of its height, darkened to 0.7, its gythka's pale pixels left
out, over the red of the Dead Body's blood). Verified: [log](../playtest/logs/2026-11-05-champions.md).

The game clears every Dead Body (object 1101) off the map as the party leaves an area, before the
area is kept (DSUN.EXE 69DA2h, called from the area change at 694B2h): it deletes each thing of
object -1101 among the first 320 whose +0 & 7 is below 6. A thri-kreen's body (2666) is not a 1101, so
it was kept for good: the arena's from one visit lay there at the next (the user's find, 2026-12-04).
`gamepatch`'s `bodies_cleared`, `bodies_search` and `bodies_round` rewrite that routine in its own
bytes to go round four times, -1101, -2666, -4231 and -5796 (the object a local, [BP-4], 1565 less each round, the high byte E9h
the end; the far calls' bytes left where they are), so a kreen body goes with the others. Tested in an emulator
(`tests/test_bodies_cleared.py`) and in play ([log](../playtest/logs/2026-12-04-kreen-bodies-cleared.md)).

Draj's obsidian golem leaves a heap of black stone, object 4231 (`champions.RUBBLE`), the same copy of 1101 with a picture drawn
in the golem's colours (`bodyart.RUBBLE_ROWS`) and the game's name Rock. DSCLOG names it (`body_of_far`, in the tail) for a dying creature whose record's
monster kind (+16h) is 23 and whose sheet's base INT (+1Eh) is 3: the game's four psurlons are of kind 23 too, and leave a body. The
number is 2666 + 1565, so the clearing routine reaches it by going round once more
([log](../playtest/logs/2026-12-24-playthrough-draj.md)).

A braxat leaves a braxat's body, object 5796 (`champions.BRAXAT_BODY`, 4231 + 1565: the routine's fourth round). `body_of_far`
tells it by the record's monster kind, 18 (`acidbreath.KIND`, which no creature of the game's has), and INT 14, so it holds for the arena's two
and any other. The picture (`bodyart.braxat_picture`) is our own fallen figure, the last frame of `art/grey-isles/sl/braxat/combat.chunk`, each colour
a duller one of its ramp (`BRAXAT_DULL`), over blood drawn row by row (`BRAXAT_POOL`), its club left out as it is in the body to be taken.
It is twice the Dead Body's size, so its OJFF has a place of its own (+2 and +4), the fallen step's from `anchors.json`: the body lies where
the figure fell. Its name stays the game's Dead Body. A new kind of body takes the next number, 1565 on (7361, if free), and the next end byte
(E3h) in `bodies_cleared`, a kind and INT that no one else has in `body_of_far`, its picture in `champions.body_chunks` and its number in
`usable.BODIES`.

**Bodies the party put something in stay** (both games, Daaki's choice of 2026-12-27). A body and what it holds go when the party leaves
the area, which is the games' own way; what the player had put in one went too. The routine that puts what is held into the open
container marks the container's map thing (DS:05E6h) with 40h in the first byte of its map record, a bit neither game reads or sets and a save
keeps, and the clearing passes over a thing so marked. Tested in `tests/test_bodies_cleared.py` and in play
([log](../playtest/logs/2026-12-27-keys-windows-words.md)).

## Our creatures in the arena

([In the features page](FEATURES.md#new-creatures-in-the-arena).)

`arenafoes.py`: eight objects of the Loader's own, 2770-2777, with the Isles' figures (pictures 3160-3175, two
each) and the stats the Isles' maps give them (`test_arenafoes` compares the two). In the arena's script 2:

- **The second visit's fight** (number 12 at 1: two Renegades, two Wild Muls): the call at 1638h that puts the
  muls in goes to a part of ours that also puts in a Silt Runner and a spearman of theirs (a bone polearm and an
  obsidian javelin, put in hand by `people.py`).
- **The random waves.** The script has two wave makers: 18B0h (visits past the fifth, and a day's extra fights
  from the fifth on: 30 picks) and 219Eh (visits past the fifteenth,
  and once after the Announcer's "Release the big monsters!", flag 14: 9 picks). Each loops once a foe, and lets
  seven kinds into a wave (local 11). Ours chooses one creature as the wave starts (local 15: the first maker any
  but the giant, the second the Wall-Walker or the giant) and takes one pick in five for it, while fewer than
  seven kinds are in. It counts as one kind (local flag 28), so a wave's size and picture memory stay the game's.

The script is 11,349 bytes with every change of ours, of the 11,376 it may have (`pensasks.LONGEST`): 27 left. The
objects' copy is made again when `art/grey-isles` changes (`prepcache.key`). Wake of the Ravager has no such arena.
Verified: [log](../playtest/logs/2026-12-22-arena-new-creatures.md).

## The cooked vulture

([In the features page](FEATURES.md#the-cooked-vulture); `vulture.py`.)

How: in the Loader's copy of `GPLDATA.GFF`, Dinos's talk (script 139) has the
question in its first menu (a copy of the game's with the question added, as
for the questions about Celgor and Semyon, see
[Dinos and the Trustee](PEOPLE.md#what-dinos-and-the-trustee-say-about-them)),
shown while the game's own test says someone in the party carries the cooked
vulture (33h, as the campfire's script asks about the plucked one; the game's
object A4Ch), the test being the question's own condition in the menu. Chosen,
the script takes it (5Ch, as the campfire takes the plucked one) and sets the
Loader's flag 780, then gives the XP as the game's quests do in the middle of a
talk (the Tari's, script 125: the words, the quest's sound, then 21h). Not
through the game's routine for it (script 74 at 135, which Dinos's script calls
when he heals Gilal and the talk ends): it opens a narration window and ends
there, and the menu came back after it with only "Goodbye." The
Loader then refills the party, once (flag 781), only while the party is
talking with him (never from a game being loaded).

## Defilers' scrolls

([In the features page](FEATURES.md#defilers-scrolls).)

When a creature's hit points reach 0 the game empties its item lists and puts
what it carried in a container on the ground (an item whose `+08h` names a
list), in the same step: in the arena's opening fight the Defiler's lists were
empty, and its things in the container (object 306's item), before the Loader
looked again, a quarter of a second later. A scroll can't be put on the body at
the death itself, so `defilerscrolls.py` gives it earlier: in a fight
(`game.in_combat`: `IN_COMBAT`, and the fight state's +19h, as `IN_COMBAT` alone
stays up while the party walks spread out), each living creature after the party of one of
the game's defiler objects (`DEFILER_OBJECTS`: those whose SEGOBJEX record has
class 18, the defilers', at `+6Fh`; a creature record's `+06h` is its object,
negated) is rolled for once in the fight (d100, 5 or less; the pens' defiler left out; the rolls
forgotten as it ends, so a later fight's defiler in the same place under the
same name, as the arena's, is rolled for too), and a scroll
put in its pack (`npcitems.add_to`, a list of its own if it has none), which the
game then drops with the rest. Verified in play (no log kept).

The object, not the class on the creature's character sheet (`+21h`): the game
shares and reuses its few monster sheets (the arena's three Sligs have one), so a henchman of
Scar's under a defiler's sheet would be given a scroll.

The rolls are kept for the session by area, creature and name, and forgotten
when the game's clock goes back or the party changes (a game loaded); a
defiler already carrying one (a game saved mid-fight) gets no second. The
scroll is `kalzith.scroll`'s, of the game's object 1400: a scroll teaches
when right-clicked only for objects 1400-1499 (`SCROLL_LEARNED`), and its
spell is the item's own (`+02h`, one past the spell's number), so one object
serves every spell; priced at 3000 a level, as the game's scrolls. Checked in
the game: one given to Cermak, right-clicked, showed SCROLL, 3000 and Shield's
icon, and taught Shield (`YOU LEARN THE SPELL`). The roll gives the dice log
no line: it would tell the player what the body holds before the fight is won.

**In Wake of the Ravager** the same code runs in the sequel's dice log (its `item_watches` step,
`RavDiceLog._item_watches_pass`: the item table, the free lists and every creature's item lists' heads made
writable while it runs), on names `ravlog.rav_items` rebinds: `DEFILER_OBJECTS` the sequel's objects whose
OBJEX.GFF record has the class 18 on its character sheet (`+1Bh`: 3, 6, 160, 369, 434, 436 and 496), the
spells its wizard spells (0-72h) of levels 1 to 9 and the new ones (320-325), `DEAD_STATUS` its (4, 7), and
the scroll `ravlog.rav_book`: a spellbook of the sequel's object 31002 (its 1st-level book, which no defiler
carries, so `is_ours` still knows it), the spell + 1 at `+02h` and in its power (`+10h`), 3000 a level. The
sequel teaches from a 310xx object by its power (a 313xx one is cast instead), the new spells through
DSCLOG2's `NS_SCROLL`. Checked in play (`playtest/logs/2026-11-27-ravager-defiler-scrolls.md`): a Draxan in
Tyr's ambush made a defiler by its object (a test edit) was given a Spellbook of Blink (9,000), which lay in its
body's container after it died, and Ar'Anda read it: `YOU LEARN THE SPELL`.

## Gifts

([In the bugs page](GAME-BUGS.md#scripts-that-stuck-or-ran-twice).) `gifts.py`, both games, over every script as the
Loader's copy has it by then.

- The scripts give with command 39h (how many, minus the object, to whom, from whom; 9999 for a new item). It returns 0 when
  that pack is full or the giver hasn't the item, and the script then leaves a new one on the ground (25h).
- Each such place tries things 0 to 3 of the map, the party's members, after the one talking. An object number of 0 or more
  is a thing's index to the routine (DSUN.EXE file 6B121h).
- `FULL` is said only where the script says nothing itself. `MADE` lists what was only ever dropped, `NOT_HIS` the gifts from
  things the giver doesn't have (the Sage's wand and gem). The zombie's scroll (GPL 51) had no drop at all.
- **How many of a magic item.** The word at +02h is a pile's number, but a magic item's spell. TAKE (5Ch) and LAY DOWN (2Fh) of 1 count it off that
  word: the item stays, showing another spell's icon, and 2Fh lays a copy on the floor. Ask for as many as the spell's number and the
  item itself goes (`ravscripts.abelard_fruit`, `helmine_net`, `scriptfixes.py` for GPL 37 and 125). GIVE (39h) of 1 moves it whole, of
  more it doesn't (Pehtucl's guavas). [Played](../playtest/logs/2026-12-30-gifts-leave-the-pack.md).
- **Part of a pile** laid down by 2Fh (file 6A894h, Wake's 7350Eh): both calls that set the two counts had the item's field and the number
  the wrong way round, so the number's field was set to the count field's own number (52h; Wake's 1). `pile_laid` and `pile_left`, both
  games. `scriptfixes._guavas_left` gives the guavas left over to the other packs (39h returns how many went in) and lays down new ones
  (25h), not a pile's part. [Played](../playtest/logs/2026-12-31-ward-wake-leads.md).
- `UNSEEN` lists the gifts that vanished with every pack full, `MIS_LAID` those that fell as another item. The narrator's line opens a
  box of its own (2Ah): text printed after the scripts' CLEAR and before a new box is never drawn.
- A place that finds no room in its script (GPL 146, one of two in the Loader's copy) stays as it was.
- Tests: `test_gifts.py`.

## Harm to the whole party

([In the bugs page](GAME-BUGS.md#scripts-that-stuck-or-ran-twice).) The scripts' command 2Dh with 7FFEh harms each member in turn
(Shattered Lands' DSUN.EXE file A45Ah, Wake's D01Eh). It read how much again for each from the cell where every command puts its
numbers (3781h:B8h, 3C13h:B8h), and a member's death runs scripts that write there. `script_harm_kept` and its two companions keep both
numbers in the routine's own two words. No helper is in it. Test: `test_script_harm.py`.

## Festivals

([In the features page](FEATURES.md#festivals).) `festivals.py`; the days themselves are
`tyrcalendar.festival` (the three five-day festivals, highest and lowest sun).

- **The day, both games.** The dice log tells each festival day (`tyrcalendar.festival_line`) and keeps
  the game's number `festivals.NUMBER` (140 in Shattered Lands, 165 in the sequel) at the day's `KINDS`
  value: 1-5 in the game's first year from its opening day, 11-15 after it (`LATER`), 0 on an everyday
  day (`festivals.mark`; the sequel's guest takes the write through `RavDiceLog._writable`). A save keeps
  it, and the next look puts it right. The numbers' list: [INTERNALS: the Loader's game
  flags](DEVELOPMENT-INTERNALS.md#the-loaders-game-flags).
- **The shops, both games.** 10% more off, 40% the most: [the leader's CHA at
  shops](DEVELOPMENT-CHARACTERS.md#the-leaders-cha-at-shops).
- **The merchants' greetings, both games** (`GREETINGS`, three merchants in each game): a jump at each
  welcome to code after the script's end (`greeting_chunks`; the sequel's through `ravscripts`).
- **The arena, Shattered Lands only** (script 2, `arena_script`, made in `kalzith`'s script pass): on a
  festival day the Announcer opens the visit with the festival (`OPENING`), a won wave's crowd throws
  twice the purses (`CROWD_AT`, and `AWED_AT` for the crowd awed by a win over a second wave, flag 13), and the
  1,000th visit promises King Tectuktitlay's gifts that the next festival visit gives (`KING_GIFTS`, number 146). The
  words are in the Loader's own script 225 (`WORDS_SCRIPT`, called from script 2; `kalzith.LOADER_SCRIPTS`). The
  purses are counted after that call, in a part of ours ("count"): a call to another script (14h) clears the caller's
  locals, the count too, so from 2.21.6 to 3.0.0 "The crowd throws money down to you." threw none
  ([the log](../playtest/logs/2026-12-27-arena-coins.md)).
- **The prizes, Shattered Lands only** (the sequel has none): the first arena visit on each festival of
  the game's first year gives two items (`PRIZES`, `PRIZE_WORDS`; numbers 141-145, `GIVEN`); in Teaquetzl
  (script 184, `village_script`) Chahl names a festival day, and prizes no visit gave are left in the
  party's hut. Each prize is its own object (`object_chunks`, from `icons`: a record in the Loader's
  SEGOBJEX for one that had none, and the Leather Helm +1 object 2756 with the game's leather helm's
  object and picture, 1021).
- Tests: `test_festivals.py`.

## The four messengers

`messengers.py`, Shattered Lands (2026-12-23). The game has one messenger (object 194, area 9) and one scroll (30058), and
GPL 58 at 3CBh picks the scroll's words at every reading by number 35, how the war stands (GPL 86: villages settled, 0 to
2, and 3 once flag 138, the battle won, is set). The copy holds that switch to the first text, and gives the other three a
messenger and a scroll each, with the game's own words and pictures.

| Letter | From, to | Messenger, scroll | Where | While |
| --- | --- | --- | --- | --- |
| 1 | Pehtucl to Kalkin | 194, 30058 | area 9, the game's place and way | number 35 is 0 |
| 2 | Kalkin to Pehtucl | 7016, 30060 | area 9, (86,45) east to (124,70) | 1 |
| 3 | Kalkin to Pehtucl | 7017, 30061 | area 10, (44,15) south to (32,94) | 2, and flag 278 (the council's word on the army) is 0 |
| 4 | Pehtucl to Kalkin | 7018, 30062 | area 38, (103,69) by the drain; else area 40, (122,39) by the pool | 3 |

- **A fifth paper** (30063, `UNSENT`): the letter Count Kalkin writes in Draj and doesn't dare to send. Its words are the mod's
  own (`UNSENT_TEXT`), read by script 261 from the pack on any map. Its name is entry 395 of the NAME chunk (`NAMES`),
  past the Loader's own and below the area builder's. A part that adds a name must find the Loader's names in the chunk
  already, so `kalzith.script_chunks` starts with them (it put them in last once, and the letter had no name: played, 2026-12-23).
- **Scripts** 233 to 260, seven a place (`PARTS`), entries from 19000. Each area's master script calls `ARRIVE`, which puts
  the messenger there in his time and takes a living one away after it.
- **What the save keeps**: long number 19 (words 238 and 239 in a layout's terms). Word 238 has four bits a messenger
  (gone, sphere thrown, wounded, letter read) and bit 12, the fourth's scroll left lying. Word 239 bits 0 to 3 are letters 1
  to 4 intercepted (4 to 7, 13 and 14, and word 238's 13, are Mirlon's; 8 to 11 are [the leftover items'](#the-games-script-bugs)): the messenger killed, the scroll in the pack, or the letter read. A layout asks them with
  `{"letter": n}`, as Draj's Count Kalkin does. A clear bit there means that the letter arrived.
- **The fourth can't be missed.** Draj is reached only by the pool in the sewers (area 40). All three holes of the fields
  run GPL 60 at 9BBh: before its question the copy calls `STOP`, which brings him to that hole if his scroll was never had. A
  box trigger across the pool's room does the same for a party already below. His scroll goes into the pack as the meeting
  starts, killed or not. With full packs it falls at the party's feet, and a party that leaves it there reads it before going down.
- **Fights**: one blue slaad comes with the first sphere and three with the wound (letter 2), two and three later. Seven in
  all beat a party raised to the last battle's level with weapons alone.
- **The Use button** of an item's box is only for objects 30029 to 30999 and 31017 to 31040 (8B039h, 8B06Fh), so the scrolls
  have such numbers.
- **MAS 99** runs only as a new game starts, and the save keeps what it registered: a use added there never reaches an
  older save. The four letters' uses are registered by every area's own master script (`readable`, new maps' too), so an
  older save has them from its next change of map.
- **Older saves**: a scroll already taken is letter 1, intercepted if it is in the pack or was read (flag 247). Whether 2 and
  3 were met can't be known, so they count as delivered if their time is past.
- **The sequel**: `ITEMS.BIN` has no entry for the scrolls, so SSI's CHARTRAN turns one into money. The Loader's transfer makes
  them papers that can be read there ([below](#what-a-party-brings-into-the-sequel)).

**Other papers, left as they are.** Shattered Lands: the heavy book in area 13 (30040) and the old diary in area 45 (30047)
are read only on their own maps, and Llod's scroll on the psurlons (2045, area 43) too, with a number that gets no Use
button. Wake of the Ravager: the letter to Tantris (30048, area 55), the book on the assassins (30052, area 59) and the ore
cars' directions (30028, area 57) are read only on their own maps. Of all the papers in both
games one more changes in the pack: the journal of names of area 39 (30046, GPL 52 at 1149h) shows the party's own names
crossed out, and "Keld....", only while flag 241 is set (Keld's part only while 227 is 0). It reads as meant. The old
diary's sections can be lost for good, as the game means.

Tests: `tests/test_messengers.py`. Played: [log](../playtest/logs/2026-12-23-messengers.md).

## What a party brings into the sequel

`carried.py`, Wake of the Ravager (2026-12-24). SSI's transfer keeps an item by its object number alone and nothing of the
story. The Loader's (`ravtransfer.py`, `ravitems.py`) keeps more:

- **Letters.** Wake shows the USE button only for the objects 30000 to 30999 (file 996ABh, 99760h, 998B3h, 9A819h), so the five
  papers (`ravitems.PAPERS`) are 30073 to 30077: clear of the game's objects and of `ravdress.SMALL_BASE`'s pictures, from 30080. Scripts
  3900 to 3904 (entries 19900 to 19904) say their words, copied from the player's own Shattered Lands GPL 58, and every map's master script
  registers their use (6Dh), so an older save has it from its next change of map. Up to 2.21.7 they were objects 14058 to 14063, which
  `ravgear.mended` turns into the new ones in a loaded game (`ravitems.papers_moved` makes those objects).
- **Changed items** (`carried.changed`). A stock item that a map's layout changed (`edit`) keeps the game's object in Shattered Lands. The
  save's copy gives it the object that a new item of its slot would have (4600 + the slot), so Wake's maps find it as `60/blade`, whatever
  was transferred before. One whose record has another name or power for another reason (another mod) gets a private
  number, 9900 to 9999 and then 9500 to 9799 in the save's copy, and 19100 to 19499 in Wake. `RAVITEMS.GFF`'s TEXT 2
  keeps which is which, so another transfer gives the same item the same number. A saved game may hold any of them, so
  none is used again. With all 400 used, the item crosses as the plain one and the transfer's report tells it.
- **Names.** `ITEM_NAMES` has rows of 16 bytes. A name over 15 letters takes two rows (`ravitems.kept_name`), and the row
  after is `SECOND_ROW` in the list. There are 85 rows for all transfers. With none left, a new name takes the last long name's second
  row, whose first 15 letters stay, and the rows' numbers with them. Past that an item has the plain name of its type (`ravitems.type_name`), and
  the transfer's report tells it. The item box is 92 pixels wide for a name: a wider one goes on at the screen's left edge, so
  `Names.fitting` cuts it, measured in the game's font.
- **The story.** The roster keeps the save's flags, numbers and long numbers (`SAVE` 29 to 31, 581 bytes) as a chunk `TALE` beside the
  money's `CERA`. When a new game starts, the dice log sets the deeds that hold (`carried.FACTS`) in the saved words 188 to 195:
  bit 0 of 188 says that a story came (only from a member whose
  money comes in the same pass, so a game begun with an older transfer never gets a later one's), and fact n is bit n % 16 of word 188 + n // 16. All of Shattered Lands' story doesn't fit
  (Wake had 688 flags free). **Add a fact only at the end**: a saved game holds the bits.

Tests: `tests/test_carried.py`. Played: [log](../playtest/logs/2026-12-24-wake-crossing.md).
