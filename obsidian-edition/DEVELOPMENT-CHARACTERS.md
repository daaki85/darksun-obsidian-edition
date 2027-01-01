# Development: characters, gear and thieving

*Part of the [development notes](DEVELOPMENT.md). For developers working on three things: making and growing a character,
its gear and the shops, and the thief's work. Each section says where the patched game calls DSCLOG, and what the Loader
reads and writes. The kits are on [their own page](DEVELOPMENT-KITS.md), the other rule changes on [the rules
page](DEVELOPMENT-RULES.md).*

Most headings name the section of a player's page they explain, and link to it. The rest say at their start what they
belong to.

## Contents

- [Weapon specialization](#weapon-specialization)
  - [Weapon specialization in Wake of the Ravager](#weapon-specialization-in-wake-of-the-ravager)
- [Species enemies](#species-enemies)
- [Proficiencies](#proficiencies)
- [Kits](#kits)
- [Preservers' first spells](#preservers-first-spells)
- [Psionic powers at creation](#psionic-powers-at-creation)
- [Psionic defence modes](#psionic-defence-modes)
- [Level cap by XP](#level-cap-by-xp)
- [STORE and RECALL on the creation screen](#store-and-recall-on-the-creation-screen)
- [New characters and the roster write](#new-characters-and-the-roster-write)
- [Fuller starting gear](#fuller-starting-gear)
- [The ready-made party](#the-ready-made-party)
- [The leader's CHA at shops](#the-leaders-cha-at-shops)
- [Buying back magical items](#buying-back-magical-items)
- [Thief skills from AD&D's table](#thief-skills-from-adds-table)
  - [A lock or a pocket failed: another try a level later](#a-lock-or-a-pocket-failed-another-try-a-level-later)
- [Hiding in shadows to backstab](#hiding-in-shadows-to-backstab)
  - [Day and night rules](#day-and-night-rules)
  - [Hunters after dark](#hunters-after-dark)
  - [Arant's camp by night](#arants-camp-by-night)
  - [House Gazit's second half](#house-gazits-second-half)
  - [Feyrs in Tyr's streets](#feyrs-in-tyrs-streets)
  - [Elven evenings](#elven-evenings)
  - [A backstab multiplies the weapon's dice only](#a-backstab-multiplies-the-weapons-dice-only)
- [Picking pockets](#picking-pockets)
- [Item weights in Wake of the Ravager](#item-weights-in-wake-of-the-ravager)
- [Sounds for hiding and picking pockets](#sounds-for-hiding-and-picking-pockets)

## Weapon specialization

([In the features page](FEATURES.md#weapon-specialization); in full on [the weapon specs
page](WEAPON-SPECS.md).)

A warrior's chosen weapon types are kept in four bytes of the character's own sheet that the game never uses, +14h to
+17h. So saves and the saved-characters roster keep them. There are 22 kinds of weapon (`specialize.KINDS`).

**The sheet's layouts.** A sheet keeps its layout until something writes to it, and everything reads all of them:

| Layout | Told by | What the bytes hold |
|---|---|---|
| The first | Neither mark below | A byte for each spec: the kind + 1, 0 for none |
| Packed | +16h's top bit (`SPEC_PACKED`) | Four specs of 5 bits each in +14h to +16h |
| v2, now | `SPEC_PACKED` and +16h's bit 6 (`SPEC_V2`) | The specs in the dword's bits 0-16, the starting roll in bits 17-21, the age in +17h |

In v2, the 17 bits of `SPEC_KINDS_MASK` hold the specs in one of two ways:

- **Below `V3_BASE`** (17⁴): a base-17 number of four digits, each the kind + 1, 0 for none. It has room for the first 16
  kinds.
- **From `V3_BASE` on** (v3, for the 22 kinds): `V3_BASE` + the first kind × `REST_SETS` + the rank of the set of the
  others. `REST_SETS` is 1,794, the sets of up to three of 22. The rank is `REST_OFFSETS` for the set's size plus the
  combinatorial number system's sum (`game.spec_rank`, DSCLOG's `SPEC_REPACK`). The first kind stays first, as the starting
  weapon and a Battle Mage's weapon go by it; the others are read back in order of kind.

The other two values in v2:

- The **starting roll** is Table 7's dice less their count, 0 to 20; 31 (`ROLL_UNKNOWN`) means none was kept
  (`game.sheet_roll`).
- The **age** (`SHEET_AGE`) is years past the race's base starting age, plus 1 ([ages](DEVELOPMENT-RULES.md#ages-and-magical-aging)).

**Who reads and writes them.**

- DSCLOG reads through `SPEC_GET`, `SPEC_FIND` and `SPEC_ANY`, and writes through `SPEC_SET`. `SPEC_SET` makes an older
  sheet v2 first (`SPEC_PACK`): the first layout's +17h, an old fourth spec, becomes 0 (no age yet), a packed sheet's age is
  kept, and the roll is unknown.
- The Loader goes through `game.spec_kinds`, `packed_specs` and `with_specs` (`respecced`), which keep the age and the roll.
- Tests: `test_packing`, `test_rolls`, `test_older_layouts_read`, `test_with_specs_keeps_the_age`, `test_spec_layouts`.

**Where DSCLOG acts.**

| What | Where |
|---|---|
| The bonuses and the extra attacks of a weapon attack | `INT D1h`, `INT D0h` |
| The DAM lines | `INT CFh`, `INT CEh` |
| The window after the creation screen's DONE | `CR_WEAPONS`, below |
| The window at a level gained | `INT C2h`, then `INT C1h` to `INT BCh` in the pop-up (window 3021) |
| The Effects screen's lines | `INT BBh` |

**At creation.** `CR_WEAPONS` (a site of `INT 98h` over `pop cx / push si / nop`, 3 bytes at 666DFh in DONE) asks the new
member SI for the weapon specs it is due, after clearing whatever the kit page put in. `LV_CHECK` does the asking, with the
pop-up's far address from the stub DUAL's kit menu uses (`DK_PSI`).

- **It runs after DONE has closed the screen's windows** (6659Eh to 66611h) and let go of their pictures. Before that the
  weapon window, bigger than the psionicists', fails to open: "Failed to open window", the game's fatal error with exit code
  1, from its window opening at 62182h.
- **The window's pictures are packed with repeats** (`icons._pack`, as the game packs its own). Its marble and sixteen
  slots take 41 KB so, not 93 KB, and it also opens for a fourth character made after CHOOSE A SPELL.
- **The way back** is a frame the overlay manager can patch, as for `PROBE_CR_SPELLS`, whose CHOOSE A SPELL comes first.
- **`LV_CREATING`** (the header's +361) is 1 while the window is up, and the Loader then leaves the New character alone
  (`DiceLog._weapons_asked`). Otherwise it would put in the defaults before the picks.
- **Picks left unmade** (EXIT) are the Loader's to fill: `weaponchoice.kinds_for` gives the kit's weapon
  (`kits.default_kind`), a thri-kreen's chatkcha, else the long sword. A gladiator's second is the club, a Myrmidon's the
  polearm.

**On Dark Sun Recompiled's wide creation board** the WEAPONS button asks the same before DONE:

- `BOARD_WEAPONS` is a far routine, its offset the header's +174 (`BOARD_OFF`), called with the game's DS and the member
  pushed. It asks as `CR_WEAPONS` would, on a sheet whose specs it clears for the while. DSCLOG2 leaves the specs as they
  are, as its DONE does, and asks through `WP_ASK` with `WP_FILLS` 0: EXIT leaves the rest unpicked.
- It keeps the kinds picked in `BOARD_SPECS` (after `BOARD_WHO`, the member + 1, two bytes into the routine, over which it
  jumps) and puts the specs back.
- `CR_WEAPONS` puts the picks in with `BOARD_PUT`, each in the first empty slot, and clears `BOARD_WHO`. (`BOARD_PUT` runs
  after `AGE_PUT` in DSCLOG, before `WP_ASK` in DSCLOG2.) The window then opens only for picks left.
- Before DONE the member's sheet has its classes, but its kit, its sphere and its class flags are still the last
  character's, or a fighter's. `BOARD_DRESS_FAR` (DSCLOG2's `BOARD_DRESS_T`) gives it the three for the while, from the
  creation screen, and `BOARD_UNDRESS_FAR` puts them back. Without them a Spellarcher is offered every weapon and a
  Crusader none.
- The Loader puts a Spellarcher's weapon spec right after this (`weaponchoice.archers_bow`): the bow alone.
- The window opens here with the creation screen still up, as Recompiled's far heap has room above 1 MB.

Tests: `tests/test_boardweapons.py`.

**The window.** Window 3021 uses the psionicists' window 17501 as a template. Its own BMP 3022 shows crossed swords on
obsidian. Each game has two 214 × 182 layers in `dsloader/weapon-panel.zip`, one palette index a pixel in row order.

- **The 22 buttons** start at 8C0h, six to a row. `PK_PACK` lists the kinds available in number order from `LV_AVAIL`, on
  opening and after each pick; the icon, hover and click handlers read the same list.
- **The pictures**: `PK_INIT` uses the game's button lookup to record the original ICON pointers. `PK_ICON` (2FB74h;
  34389h in the sequel) gives the pointer for the kind shown without changing the button's own resource.
- **The frames**: frame 3 of the physical button draws the tile's face, 14.5% of the background and 85.5% blue-grey in the
  game's palette. Frames 0 and 1 draw only the weapon and its normal or lit border. As the face goes with the place, the
  crossed swords stay still as the choices move. Places past the list use frame 2, which restores the bare panel.
- **Its place**: the game centres the psionicists' window (`push 2B0050h` before `PROBE_PK_WIN`), so `PROBE_PK_WIN` gives
  the place that centres 214 by 182. `PROBE_PK_TITLE` puts the two lines under the slots, centred in the wider window.
- **The name under the pointer**: a button in use takes the pointer itself (its lit frame), so no cell handler of the
  window hears of it, as the powers' cells' does (530:43h). `PK_HOVER` (a site over `or ax,ax / jnz 85F5Dh`, 4 bytes at
  85F44h in the pop-up's event loop) reads the pointer each time round with `INT 33h` function 3. It finds the slot from
  the window's place and the slots' (`PK_SLOTS_X`, `PK_PITCH`; `test_picker_matches_dsclog` keeps them as
  `weaponpages.py`'s).
- **Its words**: when the slot changes, `PK_HOVER` draws **SPECIALIZE IN** or **EXPERT IN** and the type's name, or the
  title again off the slots. `PK_WORD` picks the word as `weaponchoice.pick_word` does: it puts the type in the sheet's
  first empty slot for a moment, asks `SPEC_OF_SHEET`, and puts the four bytes back. The routine that draws the name (85CC9h)
  rubs out its last lines by drawing them again from the addresses it was given. So it gets a kind's name where it stands in
  the tail (`EF_KIND_AT`), never a buffer that the next name goes into.

**Missile weapons.** A missile weapon's attacks a round are its item type's (+0Bh, in halves: 4 for a bow and darts, 2 for
the rest), not the character's (sheet +2Ah) as in melee. `INT D1h` raises them to a specialist's with `MISSILE_RATE`:

- It goes by the fighter, gladiator or ranger level and by kind: the chatkcha, bow, sling, staff sling, javelin and darts.
- The rates are *Combat & Tactics*' specialist table, and *Thri-Kreen of Athas*' for the chatkcha, where a thri-kreen has a
  row of its own (`KREEN_AT`, with `OWN_THROWS`' one more). A grand master has one more.
- A weapon type not chosen keeps its own rate, as in AD&D.
- Every missile goes at least once a round (`MISSILE_LEAST`, in Wake of the Ravager `MISSILE_FLOOR`; the user's choice, 2026-11-30).
  The games' shots are the halves, plus 1 in an odd round, divided by 2, so a type of half a shot a round threw nothing in an even
  round, and the turn was lost.
- The Loader's Characters tab works it out the same way (`specialize.missile_attacks`, `KREEN_RATES`).

Every ranger's expertise with the bow is in `SPEC_OF_SHEET` (`specialize.skill`), not among the chosen types. So
`KINDS_ALLOWED` (`restrict.allowed_kinds`) leaves the bow out of a ranger's choices, and `EF_LINES_OF`
(`GameData.specializations`) lists it after the chosen types.

The inventory screen's line for a missile weapon (`1D4`) comes from a branch of the same routine as the DAM line.
`PROBE_MISSILE_LINE` (`INT FCh` at 729FFh) gives it `PROBE_ATTACKS`' rate (`MISSILE_RATE`) and `PROBE_SPEC_DAMAGE`'s bonus
and sides, for the creature the routine has.

### Weapon specialization in Wake of the Ravager

**Where they are kept.** The party transfer keeps each character's specs (SL's +14h..+16h) at the Loader's sheet
+42h..+44h (`SPEC_SLOTS` in ravlog's layout), and DSCLOG2 reads them with DSCLOG's `SPEC_GET` and `SPEC_ANY`, all layouts.
The four more that the sequel's higher levels bring ([past 13th level](WEAPON-SPECS.md#past-13th-level)) go in the sheet's
last three bytes, +45h..+47h, five bits each (the kind + 1: `SPEC_MORE`, DSCLOG2's `SPEC_GET_MORE`, `game.spec_more`).

**Where DSCLOG2 acts.** The sequel's weapon attack routine (5CE80h) is SL's 5883Ah with its locals two bytes lower:

| | SL | The sequel |
|---|---|---|
| The attacks a round | `[BP-8]` | `[BP-0Ah]` |
| The dice, the sides, the bonus | `[BP-0Eh]`, `[BP-10h]`, `[BP-12h]` | `[BP-10h]`, `[BP-12h]`, `[BP-14h]` |
| The THAC0, the sheet, the type | `[BP+0Ah]`, `[BP+10h]`, `[BP+14h]` | The same |
| Above 1, a missile | `[BP+16h]` | The same |

- `SPEC_ATTACKS`, called from `OFF_HAND` at the attacks' store (5CEE8h), does what `PROBE_ATTACKS` does.
- `SPEC_DAMAGE` (site 51, at the strength bonus's `add [bp-14h],ax`, 5CF6Dh) does what `PROBE_SPEC_DAMAGE` does.
- `SIZE_DICE` calls `SPEC_GRAND_DIE` after AD&D's large dice.
- `SPEC_OF_SHEET` and `MISSILE_RATE` are DSCLOG's on the sequel's sheet (race +12h, classes +1Bh, levels +1Eh), the kits'
  parts with the kits' rules ([Kits in Wake of the Ravager](DEVELOPMENT-KITS.md#kits-in-wake-of-the-ravager)).
  `tests/test_ravspecialize.py` runs them against `specialize.skill` and `missile_attacks`.
- The rule's bit is tested (`RULE_SPECIALIZE` in `ravager.RULES_PORTED`), so `RAV_RULES_OFF=0x1000` makes a control run.

**The kinds** are SL's 22: DSCLOG2's `KIND_OF_TYPE` (`ravager.rav_kinds`, which ravlog's layout makes
`specialize.KIND_OF_TYPE` while the sequel is attached). Six kinds came to SL from the sequel, and its own weapons are of
those kinds by name, dice and the two-handed bit (its item types' +0Bh 40h):

| Kind | The sequel's types |
|---|---|
| Two-handed sword | Twohand Sword (101) and Crystal sword (35), both two-handed 1d10 |
| Lotulis, double spear, trikal | 61, 39, 100 |
| Javelin, darts | 59; 38 and 43 |

**The mod's item types in the sequel** follow the game's 102 (`ravager.RAV_TYPE_COUNT` counts them all):

| Types | What they are |
|---|---|
| 102-145 | The mod's (`ravager.MOD_TYPES`, 44), SL's 115-158 in order |
| 146 | SL's bone long sword (`ravager.SL_EXTRA_TYPES`) |
| 147 | SL's Chameleon Gloves |
| 148-150 | The Chitinward's three |
| 151, 152 | The torch, the lantern |
| 153, 154 | Grey's Scale's arm piece, Moonlight |
| 155 | The Drake Shield: no weapon, so `KIND_OF_TYPE` (`KIND_TYPES`, 155 rows) stops before it |

Of SL's 115-158, types 148-152 go across as the sequel's own (`ravager.sequel_weapon_type`), and their places, 135-139, stay
unused. SL's darts (153, wood) are 140, and the metal, obsidian and bone ones (154-158) are 141-145, their material kept.

What else goes by the kinds: `MISSILE_RATE` has DSCLOG's `MISSILE_RAV` (the javelin's and darts' rates of fire),
`LARGE_DICE` SL's 22 rows (the sequel's own weapons go by `RAV_LARGE` first, the Darts 38's 1d2 kept there), the Effects
screen's `EF_KINDS` the six names, and `PSI_KINDS` DSCLOG's darts bit, so a psionicist may use the Darts. The sequel keeps a type's
rate at +7. SSI's Darts (38) had half a throw a round there, and the Loader's copy gives them two, as Shattered Lands' have
(`ravager.RAV_RATES`, `RAV_SKIP` name `dart_rate`). A Military Scout's
missile bonus outdoors (`KIT_TO_HIT`) takes the bow, sling and staff sling alone.

The sequel's weapons with no kind of SL's count as the nearest for specialization alone (DSCLOG2's `SPEC_KINDS_OWN`,
`ravager.rav_spec_kinds`, made `specialize.CONJURED_KINDS`), as SL's spell-made weapons do. So no transferred warrior is
left with the plain rate for want of a kind. Their restrictions and large dice stay as they were:

| The sequel's weapon (type) | Counts as | Why |
|---|---|---|
| Bloodletter (13) | long sword | A 1d8 blade |
| Promere hammer (81), Jasmine (68), Spirit hammer (95) | mace | A hammer, as SL's Spiritual Hammer; a mace's 1d6+1 |
| Shillelagh (90) | club | The spell's, as SL's |
| Rainbow (87) | bow | The Rainbow spell's bow |

The Net (71) and the Rock (94) have none.

**The picks.** DSCLOG2's WEAPON PICKS is DSCLOG's `CR_WEAPONS`, `LV_CHECK` and `PROBE_PK_*` on the sequel's routines.

- **When**: after DONE (`CR_WEAPONS`, site 120 at 6E2ECh, before the game's starting gear), at a level up (`LV_WEAPONS`,
  site 150 at 957BEh), and after DUAL (`DUAL_KIT`, site 76, which calls `WP_ASK`). A character with fewer weapon specs than
  it is due (`LV_DUE`) picks them.
- **The window** is the level up's psionicists' pop-up (93B62h) in weapon mode (`LV_MODE`). `PK_WIN`, `PK_TITLE`,
  `PK_FILL`, `PK_CLICK` and `PK_HOVER` (sites 121-125) show the Loader's weapon window in place of the powers'
  (RESOURC2.GFF's 3021, `weaponpages.rav_chunks`) and take its clicks.
- **The kinds offered** are `WP_KINDS`' (DSCLOG's `KINDS_ALLOWED`): the classes' limits, and the kits' `KIT_ALLOWS` and
  `KIT_FORBIDS` with `KF_SPEC`. A pick goes in `SPEC_SLOTS` (`SPEC_SET`).
- **EXIT on the creation screen** leaves the rest to `WP_FILL`, in `weaponchoice.kinds_for`'s order. It fills only while
  `WP_FILLS` is set, so a level up and DUAL leave picks unmade, as SL's do.
- **EDIT** asks only for picks still due. With another race, other classes or another kit it clears the old ones first
  (`ED_FRESH_T`, as `ED_SAME` does in SL).
- **The starting weapon**: the Loader then makes a new warrior's weapon the +1 of its first pick (`ravfirstweapon.py`). Two
  heavy weapons in hand after that, such as a gladiator's two long swords, become one and a short sword +1
  (`lighter_second`).

Tests: `tests/test_ravweaponpicks.py`, `tests/test_ravfirstweapon.py`, `tests/test_ravkits.py` (`test_wp_fill_as_kinds_for`).

## Species enemies

([On the Characters page](CHARACTERS.md#species-enemies).) A ranger has +4 to hit against one kind of creature, from the
*Player's Handbook* p. 40 and *The Complete Ranger's Handbook* pp. 18-20 (a Seeker's evil enemy is its p. 72). The nine kinds
are wider than the books', so that each turns up in both games. A Seeker chooses among four of them. Ordinary soldiers are in
none, since Wake has about 200 Draxans, and neither are slimes and golems.

- **Which creature is of which kind**: `speciesenemy.NAMES`, by the creature's name, then `RACES`, by its race. A member of the
  party counts by race alone. A new creature that belongs to a kind needs its name there.
- **Where the choice is kept**: the four bytes at +4 of the ranger's sheet. Bits 22-26 hold the kind; bit 30 set and bit 31 clear
  mark the value as ours. Bits 16-21 count a psionicist's [skipped picks](#psionic-picks-skipped-at-a-level-up). Bits 0-15 are kept free
  for weapon proficiencies, and 27-29 for later (a psionicist's Meditative Focus has 27).
- **What keeps the choice safe**: the games use those bytes for what a monster is worth, and copy a member's experience there
  when that is the bigger number, which it never is with bit 30 set. The game's class change cleared them, so the patch
  `enemy_kept_in_dual` keeps them. When a member falls charmed to the foes' side, the game pays the party the low 16 bits as
  experience: `SHARED_kill_share` pays nothing for it, which will matter once bits 0-15 are used.
- **The to hit**: `SHARED_enemy_hit`, called from the night's (`NIGHT_HIT`), so every attack gets it. It reads `ENEMY_BITS`, half a byte a
  combatant with a bit for each member, which the Loader keeps (`Enemies`). `hitchance.predict` counts the same 4 for the chance shown.
- **The window**: `SHARED_enemy_pick`, the weapon window's code in a mode of its own (`LV_ENEMY`), with window 3090, buttons from 0x8E0
  and background 10989 (`specieswindow.py`). The button ids are its own because the weapon window can open right after it.
  It opens before the weapon window, which is bigger and hides it. It is 176 × 148 with twelve places, nine of them filled.
- **A new member's sheet** still has what the last one made in the creation screen had there, so DONE clears it first (Wake: `ED_FRESH_T`).
- **When it opens**: at creation's DONE (`ENEMY_NEW`), at a level gained as a ranger (`ENEMY_LEVEL`, so at the 2nd after a change of class),
  and on the map when the Loader asks (`Asking`), once a load for each ranger with no choice. EXIT leaves the choice unmade.
- **The art**: `species-window.zip` in `dsloader`, one palette index a pixel, 255 clear: `sl-panel`, `sl-face` and `sl-1` to `sl-9`, and the same
  with `rav-`. The
  drawings they were made from are in `species-enemy-art/` on the `pr-assets` branch. Their colours are those that every palette of the game shares, since the window opens on any map.
- On Dark Sun Recompiled's wide screen the window is cut out whole, as the weapon window is (`pick_window` in `runtime/wide_creation.c`).

Tests: `tests/test_speciesenemy.py`.

### Psionic picks skipped at a level up

Both games lost the picks left on EXIT at a level up. They now come back at the next load (Daaki, 2027-01-01).

- **Counting them**: the level up's own call of the pop-up is passed over (`PROBE_LV_PICK`'s way on, `LV_WEAPONS`' flags), and
  `SHARED_enemy_pick`'s `PSI_LEVEL` opens it instead. What is left in its count goes to bits 16-21 of the sheet's +4 (`PSI_LATER`).
- **Asking again**: `speciesenemy.Asking` notes who has some at the first look at the map after a load, and asks each once, by
  `ENEMY_REQ` with the number of picks in bits 3-7 (31 at most, the rest at the load after). `ASK_ON_MAP` takes them off the sheet and opens
  the pop-up with that many (`PSI_SEED`; the sequel's `PSI_MORE`, read by `PSI_COUNT`). Picks left again go back on the sheet.
- The Options tab's switch for species enemies doesn't touch it. A human whose psionicist class sleeps isn't asked until it wakes.
- Picks skipped before this change aren't known: no save has them.

Tests: `tests/test_skipped_picks.py`.

## Proficiencies

([On the Characters page](CHARACTERS.md#proficiencies).) Gladiators, rangers, thieves, fighters and psionicists learn skills at
set levels. `proficiencies.py` has the levels, the checks, and the book and page each comes from. `learned` works out what a
character knows from class, level and kits, so a save holds nothing of it but Meditative Focus.

**The checks are rolled ahead.** A fight's first initiative comes before the Loader could answer, so:

1. The Loader rolls the next fight's checks early and writes what they do to `PROF_NEXT`, 16 bytes a member.
2. At the fight's first round, `prof_round_t` copies them to `PROF_ROWS` and counts the fight in `PROF_FIGHTS`.
3. The Loader writes the log's lines and rolls again.

An arena wave is a fight too: the one before it ends with its Tend Wounds and Rejuvenation, however short the pause.

**Those with rolls of their own:**

- **Taunting** and its save are rolled when the log reads the gladiator's first attack, so they count from the next attack
  on. `PROF_TAUNT` holds each gladiator's foe. Both THAC0s of a pair of attacks are worked out before the first of them, so
  the log uses `_rage_counted` to stay with the game's number.
- **Tumbling** has eight rolls ready, one a round, as bits of the row. A roll two rounds old is made anew for the round eight
  after it. `prof_swing_t` lowers the attacker's chance for one attack and puts it back at the call's next, so the later
  attacks of the same call aren't tumbled from.
- **Strong Draw** is checked for every arrow. The Loader keeps eight rolls ready for each member and writes which are made to
  `PROF_DRAWS`, a bit each. `prof_swing_t`, before each arrow's d20, takes the next bit by its count `PROF_ARROWS`, which
  goes on from fight to fight, and changes that arrow's THAC0 and damage. The bonuses are read from `PROF_NEXT`, so they
  count for the shot that begins a fight in the sequel too. The Loader sees the count move, keeps those rolls for the log's
  lines (`arrow`) and rolls new ones. The chance shown before a shot leaves the bonus out and names it beside.
- **Juggling** works the same way (`Ahead` does both): `PROF_CATCH` has the checks made and `PROF_TOSSES` counts the tries.
  `prof_catch_t` runs in `HELD_HIT`, after the d20: a throw that would hit becomes a 1, so nothing that comes with a hit
  happens. `PROF_CAUGHT` keeps it to one a round. A helpless thief, or one in heavy armour, doesn't try.

**How some of them meet the other rules:**

- **Relentless Attack** comes before the off hand's limit of one attack a round and before Haste, as every other extra attack
  does.
- **Identify Weakness's −4** counts only in the rounds of double damage, so a failed check costs nothing. The doubling
  (`HELD_DAMAGE`) is of the whole hit after its bonuses.
- **Close-quarter Fighting** counts by the weapon's kind (`CLOSE_KINDS`, `CLOSE_WEAPONS`): those the books give no slashing
  damage, and no weapon at all. Roof or sky is as `outdoors` has it when the fight begins. A druid's beast shape has none of it.
- **Blind-fighting** halves toward 0: −1 to 0, −3 to −1, magical darkness's −4 to −2.
- **The Stalker's backstab** uses the thief's code.
- **A Seeker's bow** is allowed by `PROF_BOWS` (the switch) and the level, in `kit_forbids_one` and `kits.forbids`.

**In the helpers** the code is `SHARED_prof_table`, `SHARED_prof_far` and `SHARED_prof_rear`, all in the tail. It is called
where the kits' code is: to hit (after the dark's), damage, attacks, AC, initiative and the rear's bonus.

**When something happens to the Loader in a fight**, the fight goes on. `sync` takes up a new fight before its attacks are
told. A saved game read in ends the fight and clears the helper's rows; somebody who joins or leaves doesn't. A Loader that
attaches in a fight takes the rows over (`_adopt`).

The log and `hitchance.predict` add the same numbers from `Proficiencies.to_hit` and `damage`, and
`tests/test_proficiencies.py` runs the helpers' against them.

### The psionicist's proficiencies

`mindskills.py` has them (*The Complete Psionics Handbook* pp. 18-19, *The Will and the Way* pp. 30-31).

- **After a rest** both checks are rolled, once for each member the helper's rest record names (not the dead, nor the stunned, whose focus ends). The games
  set that member's PSP to the most a few instructions after the record (SL 808AFh, the sequel's 8CF79h), so the rolls wait `REST_QUIET`. Quick saves and the
  autosave wait for them too. A load in between drops them.
- **Meditative Focus** lasts through a save as bit 27 of the sheet's +4, beside the ranger's [species enemy](#species-enemies), and counts only with
  that field's mark. The Loader writes what it adds for each discipline to the row's `PR_FOCUS`; `prof_focus_t` adds it in the power check and `prof_shield_t`
  in the defence modes.
- **Harness Subconscious** changes the creature's PSP alone, never the most in the sheet, so nothing lasts past a rest. The games cut the PSP to the most each
  hour that passes; the patch `psp_over_most` rewrites that code to leave what is over. Rejuvenation stops at the most.
- **With the switch off** `Mind.off` ends the focus and cuts the PSP to the most, also in a save loaded with it off.
- **Power Manipulation** is rolled ahead into `PR_MANIP`: the dice, with bit 7 for a failed check. `prof_manip_t` takes it when a power of `DAMAGES` works and
  the caster has 5 PSP more than its cost. `prof_more_t` then adds the dice where that spell's are rolled. Detonate's blast is a spell of its own and rolls once a
  target, so its dice stay until the next power check. Life Draining rolls in its handler (`prof_drain`).

Tests: `tests/test_mindskills.py`.

## Kits

([On the Kits page](KITS.md).) The kits and their switch have a page of their own, [DEVELOPMENT-KITS.md](DEVELOPMENT-KITS.md). The
sequel's are in [Kits in Wake of the Ravager](DEVELOPMENT-KITS.md#kits-in-wake-of-the-ravager).

## Preservers' first spells

([In the features page](FEATURES.md#preservers-first-spells).) Always on, with or without kits. A preserver picks its first
spells on the game's own CHOOSE A SPELL (620:5Ch, 85560h: the level up's) in place of the ones the game gives.

**On changing class** (every human, not a kit's). The routine that changes a human's class takes away a preserver's wizard
spells (86DB5h) and marks Grease (8) and Magic Missile (7) known. `PROBE_DUAL_SPELLS` (`INT 9Ch`, over those two calls of
500:43h, 22 bytes from 86DE4h) calls CHOOSE A SPELL twice in their place, through its stub (`PICK_STUB`: DS less 4Ch, as
`WP_STUB`).

- The spell levels on offer go up to 1st (`PICK_CAP`, which `PROBE_PICK_LEVEL` heeds).
- The patch jumps past the game's two calls and leaves their bytes, as the overlay manager fixes up a word in each.
- This routine is in CHOOSE A SPELL's own overlay (85560h to 87250h), so the call can't unload the code it returns to.

**At creation** (every preserver). The creation screen's DONE (overlay 65480h) marks spells known by preserver level
(`[BP-2]`, 66F2Dh on):

| Preserver level | The game's spells | The picks (`PICK_SPELLS`) |
|---|---|---|
| 1st | 7, 8 | 2 |
| 2nd | 9 and 0Bh too | 4 |
| 3rd | 0Fh and 16h too | 4, and 2 of 2nd level |

- **The site**: `PROBE_CR_SPELLS` (`INT 98h` over `mov ax,[bp-2]`, 3 bytes) asks for the picks, then goes on past the game's
  grants (66F83h, `CR_SPELLS_PAST`).
- **Only for a character made on the creation screen**: the grants called from DONE (66556h). START GAME with no party made
  calls them too, for the ready-made party, which keeps the game's spells. The creature's status is Okay in both, so the
  probe goes by the grants' way back (`[BP+2]`, `[BP+4]`): for DONE it is in the INT's segment, `CR_FROM_DONE` before the
  INT's own.
- **Picks left**: CHOOSE A SPELL returns nothing, and EXIT leaves it with no spell learnt. `PICK_SPELLS` counts the member's
  known preserver spells before and after to tell (`PICK_KNOWN`, the low four bits of each byte from `KNOWN_OFF`; the
  party's four only). Then `PICK_FILL` marks the game's own spells known for the picks left, in its order, less any known
  (`fill_first`, `fill_second`).
- **No way back to the creation screen** from here: DONE's routine (6649Ch) has saved the character to its slot and opened
  its files (550:57h) before the grants.
- **The way back to the code**: CHOOSE A SPELL is another overlay, whose loading may put the creation code out. So the INT's
  way back is pushed as a stack frame (`push cs / push ip / push bp / mov bp,sp`), as `PROBE_LV_PICK` and `PROBE_DUAL_KIT`
  do. The overlay manager walks it and patches it to reload the code first, and it is read back after.

## Psionic powers at creation

([In the features page](FEATURES.md#psionic-powers-at-creation).) Always on. A new member picks its psionic powers in the game's
own pop-up in place of the ones the game gives.

**What the game does.** A routine called by the creation screen's DONE (66CF1h, overlay 65480h, called at 6654Ch, DI the
member) gives a new member its disciplines and powers:

1. It sets the disciplines' words from the panel's choice (DS:4980h) at selector 2F0h, a word each, 7 bytes a member.
2. It clears all 34 powers (4F8:43h).
3. It gives a row of the game's table (selector 338h) through 4F8:3Eh(member, power), in a loop on SI (0-10) with DX the power
   or -1. A psionicist (`[BP-6]` 1) gets its level's row (`+1Ch` + 11 x `[BP-2]`: 5 powers at 1st, 6 at 2nd, 11 at 3rd).
   Anyone else gets its discipline's (`+6` + 11 x `[BP-4]`, 0-2: four of it and Mind Blank).

A power's record (selector 408h, 8 bytes) has its discipline at `+3` (bits 0-5; 40h a science, 80h a defence mode).

**What the patch gives.** `PSI_GRANT` (a site of `INT 98h` over `cmp dx,-1`, 3 bytes at 66DDEh, its `jz` kept) lets only Mind
Blank (30) be given. Each other power is a pick due (`PSI_DUE`) and a default (`PSI_DEFAULTS`).

- It does so only for DONE's call, told by the routine's way back (`PSI_FROM_DONE`), not for START GAME's with the ready-made
  party.
- It keeps the grant's far address (`PSI_GRANT_CALL`, as the loader fixed it up).
- EDIT on a member with its own classes, race and kit (`ED_SAME`) and disciplines gives none and asks for none (`PSI_KEEP`).
  `PSI_SNAP` keeps the disciplines with the powers at `CR_OPEN`.

**The picks.** `CR_WEAPONS` calls `PSI_ASK` before a warrior's weapon specs, in its frame the overlay manager can fix up. (The
bigger weapon window opens in the same place, so it comes last.)

- For `PSI_KEEP` it puts the member's powers back. Otherwise it opens the psionicists' pop-up (620:57h, the level up's) for
  `PSI_DUE` picks.
- The discipline shown (DS:9CE2h + the member) is the first for a psionicist, the member's own for anyone else.
- `PROBE_PK_COUNT` lets the pop-up open (`PSI_MODE`), and `PROBE_PK_LEFT` puts the picks in its count (DS:4AECh) as it is first
  drawn. The game's own picking does the rest: a power clicked is given, the count one less, the window closed at none.
- `PSI_LIST` (over `or ax,ax / jz`, 4 bytes at 86143h, in the list of the discipline shown, 86107h) leaves out a power known.
  The game lists it again, to raise its own number.
- `PSI_CYCLE` (over `inc byte [bx-631Eh]`, 4 bytes at 8631Ah, the discipline button) does nothing for anyone but a
  psionicist.
- After EXIT ("YOU HAVE MORE", EXIT), `PSI_ASK` gives as many of `PSI_DEFAULTS` as were left, in the game's order, less any
  known.

A character dropped and added back from the roster keeps the powers it picked.

**On Dark Sun Recompiled's wide creation board** the PSIONICS button opens the same pop-up before DONE
(`runtime/wide_creation.c`, `power_tick`). Around each call, one pick a window, it sets two header bytes: +172 `BOARD_PSI` to 1,
and +173 `BOARD_DISC` to 0FFh for a psionicist, else the member's discipline. `PSI_ON` (shared by both helpers) answers
`PSI_MODE` or `BOARD_PSI`, so the count, `PSI_LIST`, `PSI_CYCLE` and the sequel's click act as for `PSI_ASK`'s picks.

**One window at a time.** The game's windows leave their picture on the screen when they close, so the powers' pop-up would be
drawn over what is left of the weapon window. `SCR_KEEP` copies the screen shown, and `SCR_BACK` copies it back once each
window has closed.

- `SCR_KEEP` is called from `PROBE_CR_SPELLS` before CHOOSE A SPELL and from `CR_WEAPONS` before the powers.
- The screen is mode X: the page the CRTC starts at (A000h or A400h), 16,000 bytes in each of four planes. The read map and
  then the map mask are set a plane at a time, between `VGA_SAVE` and `VGA_RESTORE`.
- The copy goes to a 63 KB block of XMS, taken at the first keep (XMS 09h) and kept for good, with XMS's move (0Bh). Dark Sun
  Recompiled's XMS move reads and writes video memory through its VGA (`runtime/bios.c`, `xms_vga`).
- The work is the tail's (`SCR_FAR`, through `TAIL_CALL`); the segment holds only the two stubs.
- With no XMS, or none to give, nothing is kept, and the windows are as the game leaves them.
- In Wake of the Ravager (DSCLOG2's `SCR_MOVE`, in the tail) `CR_PICKS` keeps the screen before CHOOSE A SPELL. `CR_WEAPONS`
  keeps it only when `CR_PICKS` hasn't (`SCR_ONCE`, cleared by `SCR_LAST` at its end). A second keep there, after DONE has
  closed the screen's windows, kept CHOOSE A SPELL's rollers at its sides (seen in play; why isn't known).

## Psionic defence modes

([In the features page](FEATURES.md#psionic-defence-modes).) Always on. A party member uses the best defence mode they know and can
pay for, and a neighbour may lend an Intellect Fortress.

**What the game does.** Its psionic defence (DSUN.EXE 5D718h: `[BP+6]` the target, a combatant; `[BP-6]` its creature; the
attack's elements 400h) works out a score in DI: WIS (the creature's +26h) − 7, or a monster's level where that's better. A
party member's defence mode counted only if raised: its power byte's bit 1 (selector 2F0h, `+77h + member * 22h + power`), set
by a use that works (5CC6Bh). A defence's upkeep costs 0, so the round's upkeep never drops it, and 221EEh, which clears the
kept-up powers, skips it. The mode then scored its rank (bits 3-7) + half its PSP, paid at 5D811h: 4 at most at rank 1.

**The rule.** `PSI_DEFEND` (site `PSI_DEF_SITE` over `cmp word [bp+6],4 / jl`, 6 bytes at 5D761h, after DI is worked out)
sends a monster on to the game's own (5D826h). For a party member (`PD_TRY`, `PD_SCORE`):

1. Each mode the member knows (rank not 0) scores WIS + the power's adjustment + its rank − 1. The adjustment is in the
   powers' table (3FB9h:0000h + 8 a power, bits 3-7, signed). The mode's PSP is the table's (+1) as the kit has it
   (`PSI_KIT`, `KIT_PSP_OF`, telepathy), and the creature's PSP (+2) must hold it.
2. Each other member a square away (the game's distance routine, 1A0A:2BA5h) whose creature is Okay or New (+1Ch at most 1)
   lends its Intellect Fortress the same way, at its own WIS and PSP.
3. A score over the best so far is taken. An equal one is taken only if it is cheaper and the best isn't WIS − 7's own.

| Number | Defence mode (the record's +5 is FEh) | Adjustment |
|---|---|---|
| 24 | Tower of Iron Will | −2 |
| 27 | Intellect Fortress | −3 |
| 28 | Mental Barrier | −2 |
| 30 | Mind Blank | −7 |
| 33 | Thought Shield | −3 |

Mind Blank scores WIS − 7 at rank 1, what everyone has, so it is never taken there.

The mode taken is paid from its payer's PSP, and DI is its score. For the dice log, `[BP-2]` is the mode with the payer in the
high byte (FFFFh for none) and `[BP-4]` its PSP (`DEFENCE_MODE_LOCAL`). The routine goes on at its rolls (5D864h), past the
game's payment. `pd_taken` counts for a look in play.

**In Wake of the Ravager** DSCLOG2's `PSI_DEFEND` (site 129, 6 bytes at 61EE0h; monsters at 61FA7h, the rolls at 61FE8h) does the
same with the sequel's places:

- The creature records are 31h bytes (DS:19C9h): WIS +1Dh, Okay +14h 1, and its hit points above 0.
- The power byte is at selector 370h `+9CDh` (bits 1-7 the rank, bit 0 raised).
- The powers' table is at 3D0h:7E0h, 3 bytes a power (+0 the ability and adjustment, +1 the PSP).
- The distance routine is 1D40:35EFh.
- The dice log reads the sequel's defence rolls too (`DEFENCE_FIRST_RETURN`, `DEFENCE_SECOND_RETURN`: its jumps are shorter).

`tests/test_psionic_defence.py` runs both routines in the emulator against the rule.

## Level cap by XP

([In the features page](FEATURES.md#level-cap-by-xp).)

Shattered Lands stops a class at 9th level, Wake of the Ravager at 15th. With the mod a class goes on until the character's XP
reaches its share of a cap: 749,999 in Shattered Lands (`XP_CAP`), 5,625,000 in the sequel (`RAV_XP_CAP`).

**In Shattered Lands** the game holds a class level against 9 in two places. One is where a character goes up a level
(87BE6h: the class's slot in DI, then `JL`), the other where View Character shows the XP for the next one (67D08h: its copy of
the sheet, the slot in DX, then `JZ`). `PROBE_LEVEL` (`INT E7h`) answers both from `LEVEL_ROOM`: the next level's XP (`XP_NEED`,
the game's table, or AD&D's with the class tables rule) against the class's share of `XP_CAP`. Its flags are as "cmp 0,1" below
the share and "cmp 9,9" at it.

- **Telling the two apart**: by the byte 3 past its return (7Ch is the level up's `JL`).
- **The game's tables**: it finds the XP table, and at the level up the map from the sheet's classes (1-17) to the table's rows
  (1-8, at +0CAh), from the code's own `mov ax,seg` immediates. View Character's copy numbers its classes by row already.
- **The share** of a single class is the whole cap. A character of several classes (not human) divides the cap between them,
  as the game divides its XP. A human has the cap less what its old classes' levels needed: the game's change of class (86C80h)
  moves the old classes down, puts the new one first at 1st level and sets the sheet's XP to 0.
- **The line in brackets**: `PROBE_XP_NEXT` names a class in View Character's brackets by the same test.
- **How far the tables go**: XP to 14th (`ADND_XP`), the slots to 12th (`ADND_SLOTS`), the thief skills to 13th
  (`THIEF_TABLE`). `PROBE_PICK_LEVEL` keeps CHOOSE A SPELL at 5th and below (`WIZ_LEVEL_MOST`), on a level with a spell left.

Checked in the game: a gladiator at 700,000 XP went to 10th and no further; a thri-kreen fighter/druid/psionicist at 300,000 to
8/11/9; a human preserver who had been a 3rd-level gladiator, at 760,000, to 11th; an elf preserver/druid/thief at 300,000 to
9/11/11.

**In Wake of the Ravager** (DSCLOG2, `ravager.py`'s `level_cap_*` patches) the game stops a class at 15th in the same two
places: the level up's `cmp byte es:[bx+1Eh],0Fh` (959A5h, then `JB`) and View Character's (6FB51h, then `JE`). Each is a site
of its own (110, 111), so nothing needs to tell them apart.

- **`LEVEL_ROOM`** is SL's with `RAV_XP_CAP`, the sheet's classes mapped to rows by its own `class_rows` (the game's 360h:9Dh),
  and the XP from `RAV_XP_AT`: `tables.RAV_XP` as dwords, levels 1-30 (`RAV_LEVELS`). The game reads its table through a
  resource load each time (5C8:20), so there is none in memory to read.
- **Past the game's 20 entries** its reads run on into the next row. So `XP_NEED` (site 32, at all eight reads) answers
  `RAV_XP_AT`'s for an index of 20-29 with `RULE_LEVEL_10` on, and the most from 30 (`xp_pasts` counts them).
- **The level up's hold**: the game holds the sheet's XP to its table's entry 3 levels on (958C0h-95940h), so one award raises
  a class four levels at most. From 27th that entry is past `RAV_XP`'s 30, so `LV_CLAMP` (site 112, its `add ax,3`) makes the
  index 29 and has `XP_NEED`'s next answer the most, which passes the hold by.
- **XP stops at the cap**: at the same site `XP_HOLD` holds the sheet's XP at `LR_SHARE` first, so the game's hold can only take
  it lower.
- **The words**: `XP_SUFFIX` (117) is `PROBE_XP_NEXT` at View Character's `push 1386h`. `LV_ORDINAL` (118) is the level up's
  "th" (`mov ax,2B7Eh`, 959D3h, the message's ending for every level past 3rd): it makes DS:2B7Eh, used nowhere else,
  English's ending ("21st").

What the rest of the sequel does past 20th:

| What | How it goes on |
|---|---|
| THAC0 | It stops at *High Level Campaigns*' Table 39: 8 for a priest, 1 a warrior, 14 a wizard, 11 a rogue (below) |
| Hit points | The fixed gain past the rolled levels (94FF2h) |
| A thief's d6 | To 10th: `PROBE_HD_ROLL` and `PROBE_HD_CON` (113, 114), and a third site (115) for the sequel's `mov` that keeps the levels after the compare |
| Spell slots | `RAV_SLOTS`, 30 rows a table |
| A preserver's picks | CHOOSE A SPELL stops at `WIZ_PICK_MOST`, 10th (`PICK_MOST`: `PICK_ANY`, `PICK_PAGE` and `PICK_TOP` heed it as creation's `CR_CAP`). Rift (113), the monsters' alone, is cut from its pages (`RIFT_CUT`) |
| Psionic powers | The pop-up (688:61h) lists known powers too, and a pick raises a power's number (selector 370h's 9CDh + 22h a member, bits 1-7), so the 34 powers never run out |
| Saves | `SAVE_BASE`'s last row, below |

**The THAC0** is a byte read signed (`cbw`, 5C6E9h). `PRIEST_THAC0` (site 33, run for every class group at the THAC0 routine's
`mov [bp-2],ax`) holds what a group takes off 20 at `THAC0_MOST` (12, 19, 6, 9), and the routine keeps the best group's.

**The saves** (`SAVE_BASE`, site 116, `RULE_HI_TABLES`; `dos/save_bands.inc`, in both helpers) are the Handbook's, a
psionicist's Dark Sun's. The sequel's save routine (954D2h) is SL's (877EBh): the save is the 1st level's less
min((level − 1) x rate / 100, the table's third byte), and that byte is AD&D's last save, not the most a save improves. At its
`mov al,es:[bx+6Ch]` the site gives the Handbook's save plus the game's whole `[BP-2]`, so the game's `sub` leaves the
Handbook's. A dwarf's or halfling's bonus counts at the roll (`RACE_SAVE`: [CON as in AD&D](DEVELOPMENT-RULES.md#con-as-in-add)).

**XP stops at the share too**, in Shattered Lands by the Loader, so that XP past the top level can't be banked for Wake of the
Ravager and no memory of DSCLOG's is spent. The dice log's party tracker (`tracker.py`, `PartyTracker.hold_at_cap`) reads each
member's sheet at every look (four times a second, out of a load and off the creation screen). It writes the sheet's XP (+0, a
dword) back to the share when it is above it, with a line in the dice log: `Hal's XP held at the cap: 749,999 (12,345 not
counted)`. For a share below the cap the line says how it came about.

- **The share** is `game.xp_share` (`tables.xp_share`), `LEVEL_ROOM`'s twin: the classes counted as it counts them, the cap
  divided with the remainder dropped, and a human's old classes (slots 1-2, a level above 0) taken off at the XP table's entry
  before their level, never below 0. `test_dsclog`'s `test_level_room_is_the_xp_share` runs `PROBE_LEVEL` in the emulator
  against it.
- **The order**: the hold runs before the XP line, so the line shows the gain that counted. The prime requisite bonus stops at
  the share too (`_prime_bonuses`).
- **The timing**: the game may level up before the Loader's next look. No level comes of XP above the share, since `LEVEL_ROOM`
  caps the levels by the same share.
- **Any save over the share** is held at the first look after it loads.

Checked in the game ([log](../playtest/logs/2026-11-25-xp-held-at-cap.md)). Without the Loader's check, Shattered Lands can store
up to 2,000,000,000 XP (`tracker.XP_MOST`).

## STORE and RECALL on the creation screen

([In the features page](FEATURES.md#store-and-recall-on-the-creation-screen).)

Always on (`roll_store`, [the switches always on](DEVELOPMENT-RULES.md#the-switches-always-on)): the
buttons are in the Loader's copy of `RESOURCE.GFF` (`icons.write_resources`) and the click's patch in
its copy of `DSUN.EXE` (`gamepatch.ROLL_STORE`).

The buttons: the creation screen is window 3011 in `RESOURCE.GFF`, its buttons
the die (7DAh), EXIT (80Ah), DONE (7D0h) and the rest. In the Loader's copy
(`dsloader/rollstore.py`) it has two more, STORE (8B0h) and RECALL (8B1h),
under the hit points and PSP, after its own items (the name box, an `EBOX`,
among them). Their pictures are the game's carved stone buttons: a blank cut
from DELETE's bevel and face, and letters taken from SAVE, LOAD, DROP and
DELETE (SAVE's and LOAD's letters touch, and are cut where the ink is
thinnest). No button has a C, so it is drawn in the same three tones as the O
(`C_SHAPE`). The game's third frame is out of use on some buttons and lit on
others; these have their first again.

The click: the screen's click routine (its overlay from 65480h) looks the button up in a table of its 22 (`mov cx,16h`,
6625Dh). `PROBE_RS_CLICK` (`INT 8Ah`) does the `mov` and, for STORE or RECALL, its work, then sends the routine on as for a
button not its own (66377h: nothing more).

**A roll** is what the die writes (657BBh):

- the sheet's hit points, hit points rolled and most PSP (`+8`, `+0Ah`, `+0Ch` of DS:119Ch);
- the creature's hit points, PSP and six scores (`+0`, `+2`, `+22h` of DS:11A0h);
- the least and most hit points the classes could roll (DS:4996h);
- the die's total (`RL_POOL`).

**STORE** keeps those with the sheet's race, sex, classes and kit (`+18h`, `+19h`, `+21h` to `+23h`, `+43h`). At each button
pressed the probe forgets the stored roll if those have changed (`RS_SAME`), so RECALL finds none.

**RECALL** shows them as the game would, in two calls:

1. The scores, through the screen's own redraw: the creation overlay's stub, entry BBh, which a score's click calls.
   `RL_SUM` adds the totals.
2. The rest, by running the die's routine from where it has rolled the hit points (659D0h, with its stack frame and DI 1). It
   shows the hit points, works out the PSP again (65B39h, which rolls nothing) and shows it, then the AC and the damage.

Both calls are made with the overlay's segment (the INT's return) in a frame the overlay manager can fix up (`RS_FRAMED`, as
`PROBE_USE_ITEM`'s). The scores' redraw is another overlay's, and loading it can move or drop the creation screen's, which the
manager then puts back, and the frame follows. Without the frame, a RECALL before the die was rolled on that visit to the
screen could jump into what was no longer the die's routine, and DOSBox stopped ("DynrecCore: illegal option").

## New characters and the roster write

What the Loader gives a character made on the creation screen (its weapon specs' defaults and
starting weapon, `weaponchoice.finish_new`; `class_gear`; its kit's gear, `kit_gear`; [fuller
starting gear](#fuller-starting-gear), `startgear.fill`; its age) has to be in it before the
game writes it to the roster (CHARSAVE.GFF), which it does at DONE's end, after the weapon window
and the psionic powers (66E3h: 668C3h): else a character ADDed in a later session has the game's
gear alone. The handshake, DSCLOG's header fields with the Loader's names:

- `GEAR_DUE` (+1830, `TSR_GEAR_DUE`): set by `CR_WEAPONS` for a new member after the weapon window's picks (not for an EDIT
  that kept its race, classes and kit, `ED_SAME`). The dice log's `_gear_due` gives the gear at
  once and clears it, but leaves it set while the weapon window is up (`TSR_CREATING`: the gear
  waits for the specs).
- `GEAR_WHO` (+1867, `TSR_GEAR_WHO`): the new member's sheet index. The game keeps a character
  being made Okay, not New, until after the roster's write, so `game.being_new` counts this one New
  for `finish_new`, `class_gear`, `kit_gear` and `fill`. While the creation screen is up
  (`GameData.creating`) only that one counts: the other New record there is the screen's stand-in,
  whose items the game replaces at DONE, so it gets none (`test_dicelog`'s `test_being_new`).
- `GEAR_GIVEN` (+1831): the members whose items the pass changed, for `GEAR_WAIT` (PROBE_VIEW's,
  VIEW CHARACTER) to draw the screen again with them; `GEAR_HOLD` clears it once the gear is in.
- `LOADER_BEAT` (+1865, `TSR_LOADER_BEAT`): the BIOS timer at the Loader's last beat, written by
  the dice log's stats thread every quarter second (`BEAT_STEP`): how DSCLOG tells the Loader is
  there (STATS aren't kept on the creation screen).
- `GEAR_HOLD`, at `CR_WEAPONS`' end, before the roster write: with `GEAR_DUE` set and the beat
  fresh (`LOADER_FRESH`, about five seconds), waits until `GEAR_DUE` is cleared, at most about
  ten seconds (`GEAR_HOLD_TICKS`); with no Loader, on at once (the game's gear). `GEAR_WAIT` does
  the same on VIEW CHARACTER, a second at most, leaving `GEAR_DUE` set on a timeout.
- DSCLOG itself gives the Myrmidon's polearm spec (`MYRM_POLEARM`, at DONE), so it is in the roster's
  copy with or without the Loader.

Verified: [log](../playtest/logs/2026-11-15-kit-rebalance-checks.md) (part 7), [log](../playtest/logs/2026-11-16-roster-gear.md).

**A member dropped** (VIEW CHARACTER's DROP, both games) keeps its creature record in its slot, name and all, and loses only its
figure on the map. After the next area change the record's item lists are numbers of other people's items. So whatever reads a
member's items (the item watch, loot, picked pockets, dances, wild fights, spell arrows) asks `GameData.in_party` first. A slot
with a name but no figure is empty, unless nobody of the party has a figure (between areas). One dead or knocked out keeps the
figure. `savefile.in_party` is the same for a save (**Show Save**, the transfer to Wake of the Ravager). Tests:
`tests/test_dropped_member.py`.

## Fuller starting gear

([In the features page](FEATURES.md#fuller-starting-gear).)

The game gives a character its gear when DONE is clicked. Then `dsloader/startgear.py`'s `fill` adds what is missing, for each
party member whose status is New and who has items, and for one still being made ([New characters and the roster
write](#new-characters-and-the-roster-write)). The dice log calls it after `weaponchoice.finish_new`, `class_gear` and
`kit_gear`. Its switch, `starting_gear`, is the Loader's alone (`launch.SWITCH_DEFAULTS`, `DiceLog.starting_gear`).

What a character can use (`can_use`) is the game's class lists, or `restrict.kit_allows`; with the class restrictions on,
`restrict.usable` too; and never what `restrict.kit_forbids`. In order, `fill` sees to:

1. **A multiclass preserver's armour.** With the class restrictions, the armour worn by a preserver of two classes or more who
   isn't human (`preserver_bare`, `restrict.is_armour`: not the shield) is left out (`ring.unlink`).
2. **An empty right hand.** It gets a usable melee weapon from the backpack (cells 14 and up), else a plain weapon
   (`weaponchoice.plain_weapon`) of the first kind with a usable type in `PLAIN` or `OTHERS`. The kinds are tried in this
   order: the sheet's chosen ones (not missile ones), then `HAND_ORDER`, or `CLERIC_HAND_ORDER` for a cleric. A weapon for both
   hands isn't given with the left hand full. The game's own lists give an air cleric no melee weapon, as its dagger types'
   class masks leave the air cleric's bit out, so it gets the chatkcha (type 48, thrown).
3. **No missile weapon** (`weaponchoice.MISSILE_KINDS`: a bow, sling, staff sling, javelin or darts). A Battle Dancer, with
   kits on, gets a bow in the missile slot and its arrows in the ammunition slot, both or neither: an item record must be free
   past `ring.RESERVE` for each, and the bow is taken back if its arrows are refused, so that a later pass gives both. Anyone
   else gets a sling (type 64) in the missile slot, else an obsidian chatkcha (48) in the backpack.
4. **The chest, arm and leg slots.** Each that is free gets the game's leather piece, if the character has no item of the type
   (SEGOBJEX templates: types 6, 7, 8; names 07h, 08h, 09h; pictures FC02h, FC01h, FBFEh). A multiclass preserver gets none
   with the class restrictions.
5. **The cloak slot.** With kits on, a Stalker, an Assassin or a Shinobi (`CLOAK_KITS`) gets the plain cloak (type 65, name
   0Eh, picture FBE3h).

Items are made by `npcitems.add_to`, a worn slot only when it's free, and moved with `pickpocket.place`. The list each goes in
(`pickpocket.list_for`) is the one the inventory screen keeps it in: the worn list, the held one for a weapon, or the
backpack's. Each step is skipped once its item or kind is there, so `fill` leaves nothing to do the next time. One line for the
log lists what it gave.

`fill_member` does one character whatever its status, and gives a thri-kreen (race 8, `THRI_KREEN`) nothing. The ready-made
party, already Okay, gets its gear through it (`defaultparty.ready`'s last step, `gear`).

## The ready-made party

([In the features page](FEATURES.md#the-ready-made-party).)

The four are objects in `SEGOBJEX.GFF` (32000 to 32003, and 300, 307, 308 and 313 for their figures): a creature record and a
sheet each, already Okay and with no items. The game gives them their gear and spells as it starts. So the Loader
(`dsloader/defaultparty.py`) changes them in memory while the game is new (its first hour, in the arena: `tools.NEW_GAME`),
each change once. It knows each by name, race and classes together. The changes:

- their weapon kinds, in the sheet's spare bytes;
- Gerakis's club, made a double spear in its place and put in his right hand (`club_to_spear`, `spear_hand`; a bone gythka up to 3.0.8:
  a game begun then has the gythka's weapon spec and is left alone);
- Cilla's plain armour, given back to the free item list (her chest armour is alone in its list, which is left empty, as a new
  list is), and her byte for spell 0 set in the known-spells table;
- with kits, Cermak's kit byte (`+43h`): the Arcanist for his preserver class (place 0), none for his gladiator class (place
  1);
- with fuller starting gear, last, `startgear.fill_member` for each.

**Their own features** (with kits: `set_own`) go by a bit no character made on the creation screen has: the kit byte's bit 6
(`kits.OWN_BIT`, DSCLOG's `OWN_BIT`). Bits 0 to 5 are the classes' kits, two each, and bit 7 is Friends known; every reader of a
kit masks its own two bits. Which feature goes by the race (`OWN_RACE_B`, `kits.own_race`), with `RULE_HI_KITS` only:

| Member | Feature | Where |
|---|---|---|
| Gerakis (half-giant) | Wild Fighting | `wild.py` rolls for him as for a Wild Fury (`kits.wild_fighter`); DSCLOG's effects go by the `KIT_WILD` bits alone |
| K'ratchek (thri-kreen) | A Wasteland Seer's casting and psionics | `SKY_LEVEL` and `PSI_KIT` (`CR_OWN_RACE`) |
| Cilla (elf) | Hiding not halved in daylight, as an Assassin's and a Military Scout's | `stealth.py` (`kits.not_halved_by_sun`) |

The Effects screen's lines are `OWN_LINES` (after the kits', in `EF_LINES_OF`), and the Characters tab's `GameData.kit` adds
`kits.OWN_FEATURES`.

K'ratchek's chatkcha has no line there, as its rate is every thri-kreen's, foes' too. `OWN_THROWS` in `PROBE_ATTACKS` and the
inventory's `PROBE_MISSILE_LINE` gives any thri-kreen (the sheet's race 8) 2 more halves a round with a chatkcha, AD&D's 2/1,
whatever the rules (`GameData.weapon_hits` the same).

**The sequel's ready-made party** ([in RAVAGER](RAVAGER.md#the-sequels-ready-made-party)). `defaultparty.RAV_PARTY` knows
Gerakis, Thy'rokh, Terrannus and Ar'Anda by name, race and classes together (`rav_who`). The dice log's `own_party` pass
(`RavDiceLog._party_pass`) fits them, the bytes it writes made writable for the pass (`rav_ranges`).

*Once for each member*, with weapon specialization or kits on, `rav_ready` gives what the sheet lacks, in a saved game too:

- its weapon kinds, where the spec bytes are empty (`game.respecced`);
- where the kit byte is 0 or open, Terrannus's Crusader, and `kits.OWN_BIT`, the mark of a feature of its own
  (`kits.own_features`):

| Member | Feature |
|---|---|
| Gerakis | Wild Fighting, as in Shattered Lands |
| Thy'rokh (a thri-kreen with no psionicist class) | A Grove Warden's AC by his druid level (`kits.own_warden_level`, DSCLOG2's `OWN_DRUID`) |
| Ar'Anda (an elf with no druid class) | The Shadow-walker's hiding, and casting in light armour (`kits.own_light_cast`, DSCLOG2's `OWN_LIGHT`) |
| Terrannus | None: the bit alone marks that the Loader has made him ready |

*Spell slots.* A member made ready in a game just begun (`rav_new_game`: in Tyr, the clock under `tools.NEW_GAME`) has its spell
slots left made the most the rules give (`rav_fill_slots`), as the sequel's opening data has some spent. In a saved game
further on the slots stay as they are, so that turning a rule on gives no free rest.

*The hands.* Whatever the rules, `rav_hands_due` looks once each time a game is begun or loaded, out of a fight, for a shield in
a member's weapon hand, and `rav_hands` swaps the two (`startgear.weapon_hand`). The game starts Terrannus with his Shield +1
there and his Longsword +1 in the left.

The Effects screen's lines are DSCLOG2's `EF_OWN_LINES`. Tests: `tests/test_defaultparty.py` (`SequelPartyTests`). Played: [the
hands and the Effects lines](../playtest/logs/2026-11-28-ravager-own-party-hands.md), [the
slots](../playtest/logs/2026-11-29-ravager-use-slots-start.md).

## The leader's CHA at shops

([In the features page](FEATURES.md#the-leaders-cha-at-shops); `prices.py`.)

The shop (overlay at 83000h) reads an item's price, the word at its `+6`, straight from the item. The mod changes the price at
each read, with `RULE_HI_CHA_PRICES` (the second rules word's 16: `game.RULE_CHA_PRICES`).

| The game's read | What for | The mod's |
|---|---|---|
| `mov cx,es:[bx+6]` (8384Bh) | Charging it: times the count for a stack, against the party's money, the dword at 2C0:357h. NO DEAL! (DS:2EE7h) if short | `PROBE_PRICE` (`INT 8Dh`) |
| `mov cx,es:[bx+6]` (83BB1h) | The price shown under the item, as `%d$` | `PROBE_PRICE` |
| `movsx eax,word es:[bx+6]` (8310Ch) | The colour of an item the party can't afford | `PROBE_PRICE_EAX` (`INT 8Ch`) |
| `mov si,es:[bx+6]` (83CCAh) | What the shop offers and pays. 9999 is "I COULDN'T SELL THAT" | `SELL_PRICE` (an `INT 98h` site) |

**Buying** (`CHA_PRICE`). The leader is the party member at `DS:4979h` (whose turn it is; outside a fight, the leader), the CHA its
creature record's `+27h`. The price is times (100 − 5 for each point of CHA past 17, at most 40 at CHA 25) / 100, never below
1, with 9999 kept. A price is unsigned: Draj's Smoking Mirror is 63,600. A bought item stays on the pointer until it is put
down (the game's held item, `DS:17A0h`), and the shop takes no other click meanwhile.

**Festival days.** On a festival day of the Merchants' Calendar 10 more is off (`prices.FESTIVAL_STEPS` steps), 40 the most
([festivals](FEATURES.md#festivals)). The dice log's `_festival_shops` sets bit 7 of the header's `FIRE_SUNS` (`FESTIVAL_DAY`);
the sequel has a header word of its own, DSCLOG2's `FESTIVAL_DAY` (+2140).

**Selling.** `SELL_PRICE` gives 60% of the price (`SELL_PERCENT`, `prices.sell_price`), rounded down, never below 1. The best
discount (40% off) rounds down the same way. So nothing bought sells for more than it cost, and at CHA 25 the two are equal.

**Stacks** (a type whose `+0Fh` has 2, as arrows, the count at the item's `+2`). The game got several of their prices wrong:

- **The shop's offer** ("I'll give you %u$", DS:2F1Ah) showed the price of one, while TAKE IT paid that times the count
  (`[BP-2]`, 83D72h). `SELL_COUNT` (a site over 83CE8h's `mov ax,es:[bx+2]`) makes SI the total and the count 1, when the total
  fits a word. The sequel's is DSCLOG2's site 249 (90F83h), with its dword price at `[BP-6]`.
- **The cost of a purchase** was worked out in a word (`mov ax,cx / imul bx / movzx eax,ax`, 838ACh for the test against the
  money and 838C1h for the charge). The patch `stack_cost_test` makes it 32 bits, and the charge takes the test's.
- **A purchase refused**, as the game's table of things is full, kept the money all the same. `purchase_refused` charges after
  the thing is given (the sequel's at 90B39h).
- **The price under the item** was the same word (`imul dx` at 83C0Fh, then sprintf's `%d$`, DS:2EF8h). `stack_price_one` and
  `stack_price_line` make it 32 bits, and `PRICE_LINE` (83C13h) writes DX:AX as "<number>$" in the game's buffer at
  `[BP-56h]` and jumps past the sprintf. The sprintf's far call is left in place, for the overlay's fix-ups.
- **The sequel's price under the item** was the same word (`imul dx` at 90E84h), and added the shopkeeper's markup once to the
  whole stack. The purchase marks up one item and pays it times the count (90AB5h, 90B20h on). With `stack_price_unit` the
  list always marks up one item, and its `PRICE_LINE` (site 151, 90E9Ah, `shelf_price`) multiplies by the count, so the list
  shows what is charged.

Played: [the log](../playtest/logs/2026-12-02-shop-stack-price.md).

## Buying back magical items

([In the features page](FEATURES.md#buying-back-magical-items).)

A magical item sold goes into the merchant's stock, where the party can buy it back. With Shops as in AD&D
(`RULE_HI_CHA_PRICES`; `game.RULE_BUYBACK` names it).

**What the game does.** Once it has paid for an item, the shop empties the item list of the thing holding it (`push word
[179Eh]` / `call 0A0h:1C94h` at 83D9Eh; the routine does nothing for 270Fh), and the items go back on the free list. That
thing is the pointer's (`DS:179Eh`, 523: one of the few past the 520 objects) and is never freed. With nothing held the game
has it all zeros (kind 0).

**DSCLOG's side.** `SELL_KEEP` (an `INT 98h` site over the push) looks at the thing's first item (things table, kind 1). It acts
on one with a plus (`+14h` above 0) or a power (`+0Fh`), and only while the Loader's heartbeat is fresh (`LOADER_BEAT` +1865,
under `LOADER_FRESH` old, as for `GEAR_HOLD`). With the Loader closed nothing would take the item off the pointer, so the game
frees it as usual. Otherwise it:

1. pushes 270Fh in the thing's place (the registers kept, the interrupt's frame moved down a word, the word under it);
2. queues the thing, the merchant and the item in the header (`SOLD_SEQ` +308 counted, `SOLD_Q` +310, four entries,
   `SOLD_ITEMS` +1868 their items). The merchant is `DS:179Ch`, the object whose item lists the shop's list is built from at
   8347Ah.

**The Loader's side** (`buyback.py`, every quarter of a second, the item gate held before it reads the queue):

1. It puts each queued item last in the merchant's last item list, in a backpack cell of its own, if the thing's list still
   starts with it (not one picked up since). A merchant with no list gets one. For a merchant that isn't a person (none
   known) the item is freed as the game would.
2. It marks the entry seen to (its item 0FFFFh), so an entry left by a Loader that went away is seen to by the next. A queue
   that went round more than four times has what it still holds seen to.
3. It zeroes the pointer's thing, as the game leaves it. Left a list, even an empty one, the inventory screen picks nothing up
   after.

Bought back, the item costs its price less the CHA discount, at least 60%: no less than the shop paid. Both sites have
emulator tests and the move unit tests. In the game, a Shield scroll (price 3000) sold to the pens' defiler for 1,800 went into
his stock at 3000, and a plain Cloak (24) sold for 14 was gone.

## Thief skills from AD&D's table

([In the features page](FEATURES.md#thief-skills-from-adds-table).)

Where the game's thief skill routine adds 4 a level, DSCLOG (`INT E4h`) puts AD&D's number for the level in place of the
game's base and level, adds the DEX table's, and jumps past the game's DEX formula to its armour and effects. At the routine's
end (`INT D9h`) DSCLOG keeps the chance to 95 (`THIEF_MOST`). The Loader's screens and the inventory screen's panel work the
chances out the same way.

**Read languages** also gets the mod's INT adjustment: −15 at INT 8 to +17 at INT 22 (`game.INT_READ_ADJUST`). DSCLOG's
`RL_INT` in `PROBE_BELT` adds it at the routine's end, DSCLOG2's in `BELT_SITE`, for a party member, never below 0 and at most
95. The Effects screen's `READ LANG.` line, every thief's in both games, reads the same chance.

Neither game's own scripts roll read languages. These do:

- **A Shinobi's scroll**, and a spellbook read by a thief past 20th in the sequel: the Loader's roll in Shattered Lands (`game.thief_skill_parts`, the header's `+362`), DSCLOG2's
  `SH_READ_LANG` in the sequel (`RL_INT`, its table `rl_int_table` in the tail).
- **A thief at old writing**: the Loader's script changes add the game's own skill check (`do_action 3`, skill 7:
  `scriptfixes.read_languages_test`) in three places. They are GPL 56's slime book in Shattered Lands
  (`scriptfixes._slime_book_thief`), and GPL 38's Pay Schedule and GPL 220's shelf in the sequel (`ravscripts`'
  `thief_reads_pay_schedule` and `thief_reads_shelf`). The shelf works once a game, by number 163 (`SHELF_READ`).

Each detour only adds a reader at the slime book and the shelf: the story's own readers (a class) take the game's way, and
nothing the story tests later is set. At the Pay Schedule a thief's skill is tried first, then an INT roll in place of the game's
INT 17: GPL 69's d20 form, `random(19) + 1 <= INT - PAY_INT_LESS` (16). Reading it sets nothing.

Tests: `test_now.py`'s `test_int_read_languages`, `test_dsclog.py`'s `BeltTests.test_read_languages`, `test_scriptfixes.py`'s
`test_slime_book_thief`, `test_ravager.py`'s `test_thief_reads`, `test_ravthiefgear.py`'s `test_read_languages_int`,
`test_ravshinobi.py`'s `test_scroll_int`.

**Equipment costs no thief skill any more**, whatever the switch. The slots where anything brings the game's penalty (the legs,
the quiver and both hands) are a list of words at the thief table's +D0h, ended by 13 (`game.THIEF_PENALTY_LIST`), and the
patched game empties it (`thief_slots` in `gamepatch.py`, DSUN.EXE 44F70h). The Loader reads the list from the running game, so
its numbers match whichever game it is.

### A lock or a pocket failed: another try a level later

With the same switch.

**Locks.** The game rolls open locks only in its scripts' skill check (803B8h(character, skill, bonus): a d100 under `[BP-2]`,
the chance). A party member who failed a lock has no chance there until their thief level is higher:

- `LOCK_SITE` (`gamepatch` "lock_retry", over `mov [bp-2],ax` at 803D3h) looks the lock up in `LOCK_BARRED` (its offset at
  DSCLOG's header +1844). A match makes the chance `LOCK_NEVER` (−2000), which no roll is under.
- The table has four (region, thing) word pairs for each member 0-3. The thing is the one the running script was started on
  (TALK_TARGET, 3781h:0365h from the load segment), the region the party's (DS:117Ch).
- The dice log sees a party member's open locks fail (PERCENT_SITE's entry) and remembers it with the pockets tried
  (`locks.key`: the party, the region, the thing, the member and its thief level; loading an earlier save undoes it). Each pass
  writes the table: the locks each member failed at the thief level it has now (`locks.barred`).
- The dice log names a barred try ("failed this lock at this thief level").

Verified: [log](../playtest/logs/2026-11-11-lock-retry.md). Tests: `tests/test_locks.py`.

**Pockets.** A thief caught (a failed pick) is remembered as `pickpocket.caught_key`: the person's key, the thief and its thief
level. That person refuses the thief until its thief level is higher. The game's message keeps to the story ("Kurzak remembers
Daaki, and keeps a close hand on their purse."), and the dice log gives the reason. Tests: `tests/test_pickpocket.py`'s
`test_caught`.

## Hiding in shadows to backstab

([In the features page](FEATURES.md#hiding-in-shadows-to-backstab).)

A thief or ranger hides and moves silently as their turn in a fight begins, and if both rolls are made their next attack is from
behind. The parts below: the rolls, where hiding ends, the open sky, the gear that helps, and Merzol's hay in the slave pens.

**The rolls.** The Loader rolls both when the turn passes to the thief (`stealth.turn`: `hide_chance` and `quiet_chance`) and
tells DSCLOG through the header's `STEALTH` word, a bit a member. Where the game has just worked out whether an attack is from
behind and a backstab (`INT EAh`), DSCLOG makes the hidden thief's next one so, by the game's own conditions for a backstab: a
thief, in melee, with a weapon of weight 40 or less.

**How many attacks.** The attack routine multiplies when both backstab flags are set and the round's count of attacks so far
(`[BP-14h]`) is 1 or less (58A71h), so the first two attacks of the round, an off-hand one too. With [the dice
rule](#a-backstab-multiplies-the-weapons-dice-only) only the first is a backstab.

**Hiding ends with the fight** (both games). The turn that clears `STEALTH` never comes after a fight's last one, as the game's
whose-turn word keeps the fight's last. So the dice log clears it once the game's own test says no fight is on
(`DiceLog._end_hiding_after_fight`). In the sequel a change of `STEALTH` also has DSCLOG2 draw the view again (`VIEW_REDRAW`, as
SL's `shadows.redraw`), so the figure turns solid at once. Tests: `test_dicelog`'s `test_hiding_ends_with_the_fight`,
`test_ravlog`'s `StealthPortTests`.

**WAIT keeps the hiding** (both games). WAIT (the turn's end routine with 2: 59208h, the sequel's 5D93Dh) lowers the member's
initiative and leaves it above 0; a turn that is over has it at −1 (59288h, 5D9BDh).

- As the turn passes, `DiceLog._keep_waiting` keeps the `STEALTH` bits of the members who hid this round and whose
  initiative is 0 or more (`stealth.initiative`).
- `_hide_tried` has who rolled this round, emptied with each round's initiative: one try each, so waiting gives no new roll.
- A waiting one a foe attacks (`_attack`) or whose hit points fall (`_found_waiting`) is hidden no longer.
- An attack of opportunity a waiting one makes is their next attack, so it is the one from behind.

Tests: `test_stealth`'s `test_waiting_*`.

**The open sky** (`stealth.daylight`). An outdoor map (`stealth.OUTDOORS`) is all open. On a map with buildings
(`INDOOR_TILES`, the indoor floors' tile numbers by region) it goes by the floor under the thief, read from the game's map of
the region in memory (the far pointer at `DS:2F4Ah`, `MAP_PTR`: a tile number a square, 128 to a row). Any other map is roofed.
The kits' outdoor bonuses, rangers and the Cloak of Elvenkind go by the sky alone (`GameData.outdoors`).

**The sun on a thief** (`stealth.sunlit`) halves hiding. (A ranger's is halved away from the open sky instead.) It takes the open sky, or a roofless map the night tint lights
(`SUN_ONLY`: the slave pens, the Gemfields, the serfs' field; the sequel none), and daytime. Night is `NIGHT_FROM` (18:00) to
`NIGHT_UNTIL` (06:00) on the game's clock (`game.CLOCK_START`'s 08:00 for its 0). With the Options tab's Day and night off
(`stealth.CLOCK`, the dice log's `night_tint`), every hour is day.

**The gear: cloaks, boots and belts.**

- *Shattered Lands.* The patched game's item box (`INT DAh`, where it has drawn the name) asks DSCLOG, which draws the line with
  the game's own text routine when the item's type is worn as a cloak, on the feet or as a belt. At the end of the thief skill
  routine (`INT D9h`, armour and effects counted) DSCLOG adds a belt's 5 to picking pockets and opening locks.
- *Wake of the Ravager* (DSCLOG2's `THIEF GEAR`). `PROT_SCAN`, which reads what a member wears for the protection items, notes
  the gear too (`P_GEAR`). `BELT_BONUS`, first at `BELT_SITE` (site 20, 8C7C5h, the end of the thief skill routine), adds the
  belt's 5 in the game's own rolls, before the kits' (`KIT_SKILL`). `TH_GEAR`, from `C_THIEF`, adds the same to the
  inventory's thief skills, with a cloak's 10 to hiding and boots' 10 to moving silently (no more than `THIEF_MOST`; the
  Elvenkind pair 95 at least). The kits' changes and the effects aren't on the sequel's panel. `IB_SKILLS`, from
  `PROBE_ITEM_BOX`, picks the box's line (in the tail: `IB_SEG`) by the type's worn place (its +05h; SL's +09h).
- *Two of the sequel's own items do more*: its Boots (movement +6; known by their power, `RANGER_BOOTS_POWER` 147h) add
  `RANGER_QUIET`, 20, to moving silently in place of the 10. Its Gloves +3 (`GLOVES_TYPE` 42, a weapon held in a hand) add
  `GLOVES_CLIMB`, 10, to climbing walls, in the game's rolls too. The Loader takes both from `RavGameData.boots_quiet` and
  `climb_gear`; `GameData`'s give 10 and 0 for Shattered Lands.

Verified: [log](../playtest/logs/2026-11-29-ravager-thief-gear.md) (the panel and the boxes; the game's own lock and climb rolls
with a belt or the gloves were not played). Tests: `tests/test_ravthiefgear.py`.

**Merzol's hay, unseen** (`haysneak.py`, Shattered Lands). Script 137's hay asks to search. Then, with Merzol (object 180)
within 6, it warns the party off and offers a fight. In the Loader's copy the party may creep up unseen:

- The distance test jumps to code added after the script's end. Out of a fight, with the game's number 190 above 0, it rolls
  `random(99)` into 192 and, under 190, again into 193. Under 191, it says the party crept up unseen and sets local 9.
- The game's test then counts Merzol only with that local 0. Its IF is reused, with the way back after it, so the IFs stay
  balanced.
- Each pass in the pens the Loader writes 190 and 191, the hiding and moving silently needs of the party's best sneak
  (`best_sneak`: hiding times moving silently, up and about). It tells and clears (−1) any roll in 192 and 193. Without the
  Loader the needs stay 0 and Merzol warns as before.

Tests: `tests/test_haysneak.py`, `test_stealth.py`. Seen in DOSBox: [log](../playtest/logs/2026-12-06-haystack-sneak.md).

### Day and night rules

Both games, with the Options tab's Day and night (`daynight.py`). The night changes an attacker's chance to hit, shots, the
turning of undead and the fire priests' spells.

**What the Loader tells the helpers.** Once a second, whatever the rules, it writes the high bits of the header's
`KIT_OUTDOORS` byte (+350; `dicelog._kit_tick`, and the sequel's `ravlog` makes the byte writable always). The low four bits
are each member's open sky.

| Bit | Set when |
|---|---|
| `DN_NIGHT` 10h | It is night, 18:00 to 06:00 (`stealth.night`) |
| `DN_SUN_MAP` 20h | The map is open to the sun though roofed to the kits (`stealth.SUN_ONLY`: SL's pens, Gemfields and serfs' field; none in the sequel) |
| `DN_DARK` 40h | It is night, with a member under the sky or on such a map |
| `DN_STARLIGHT` 80h | `DN_DARK` is set and it is 00:00 to 03:00, both moons down (`daynight.STARLIGHT_FROM`) |

**To hit at night.** `NIGHT_HIT` runs after `ELF_HIT`: in SL's `PROBE_ATTACKS` (AX taken off the THAC0) and in the sequel's
`OFF_HAND` (`[BP+0Ah]` changed in place).

- An undead attacker (race 9) hits 1 better at night.
- With `DN_DARK` an attack is `MOONLIGHT` (1) worse, or `STARLIGHT` (3) with `DN_STARLIGHT`: *Combat & Tactics*' Limited
  Visibility, its to-hit part only.
- That holds for the races in `NO_INFRAVISION` (a bit a race: human 1, half-giant 5, halfling 6, mul 7, thri-kreen 8). Dwarves,
  elves and half-elves have infravision (60 feet) in the Dark Sun races' write-ups for 2nd edition (athas.org's "Dark Sun
  Races"); the games' own manuals give races none.
- A target in a light is hit as by day (SL's `TARGET` 494Ah, the sequel's 4206h). The Loader sets the top bit
  (`worldlights.LIT`) of the target's kind byte in `WORLD_PROFILES` at night, for every combatant inside the outer octagon of
  a party light, a map light or its own (`worldlights.lit_things`, the radii read from the helper's `light_sizes.inc`
  tables).
- **Attacks with no weapon have a place of their own.** The attack routine sends them (`[BP+12h]` below 0: claws, bites, fists,
  most monsters' attacks) past the weapon branch the other sites sit in (SL 58865h, the sequel's 5CEB3h). `NIGHT_NATURAL`, in
  `CAH_SWING` at the routine's first attack, runs the same `NIGHT_HIT` for them, magical darkness with it. **Another change
  to an attack's to hit needs both places too.** The kits have theirs in
  [`KITS_NATURAL`](DEVELOPMENT-KITS.md#where-each-effect-goes).

**Shots in the dark.** `UNSEEN` makes the game's own line test, when the line is clear, "a wall" (AX −1) for a shot that can't
see its target. SL has it at `LINE_SITE` (NS_IMAGE + 149, over the line test's `mov ax,0` at 898:013Ah, 0DEBAh), the sequel
at `INT VEC_UNSEEN` (F6h, at 0B0Bh:013Ah, 103EAh), as its site table is full. It acts when all of these hold:

- The way back is a shot's: the attack pointer's click (SL 1587:0A95h; the sequel's 198ACh in the program), or one of the
  computer's two in the combat overlay, its choice of an attack (SL IP 0FDEh, the sequel's 1791h) and a target in range (198h,
  the sequel's 283h). Each is told by its IP and the "add sp,0Ch / or ax,ax" after it.
- The distance between the two is above 1. So a polearm's reach of 2 counts as a shot too: SL's helper had no room for
  `REACH_HANDS` there.
- `NIGHT_SIGHT` (SL) or `NIGHT_DARK` (the sequel), the code `NIGHT_HIT` shares, gives `STARLIGHT`.

The click then does nothing, as at a foe behind a wall, and the computer chooses as it does then. The pointer's chance over the
foe still shows.

**Magical darkness** (the Lantern of Continual Darkness; *Combat & Tactics*' total darkness, its to-hit, shots and backstabs).
`SHARED_in_the_dark` reads the thing's `IN_DARK` bit (40h), day and night.

- `SHARED_dark_hit` makes the attacker's THAC0 4 worse in it, and 4 better at a target in it.
- `SHARED_dark_rear` drops the backstab and its 2 to hit when either is in it.
- `UNSEEN` stops a shot with either in it.
- The Loader's chance to hit counts the same (`hitchance.predict`'s `dark`, and `night` for the night's part above).

**Night Vision** (`nightvision.py`; from *The Complete Ninja's Handbook*). A Shinobi, an Assassin, a Shadowblade or a Stalker of
the party always has it. Any other thief or ranger whose race is in `NO_INFRAVISION` rolls d20 at or under WIS − 2 (a 20 never)
when a fight starts in the dark, or as the dark falls on one. What came of it lasts the fight (`FIGHT_OVER`: 2 seconds with no
fight on).

- The Loader sets `NIGHT_EYES` (20h) in the member's own `WORLD_PROFILES` byte. `SHARED_dark_hit` then drops `NIGHT_HIT`'s
  penalty for that attacker, with weapons or without, and `UNSEEN` lets the shot go. Magical darkness stays as it is.
- Foes have no such roll. The book's light that dazzles adjusted eyes is left out: the roll stands for it.

**Turning undead at night.** `NIGHT_HD` (`TU_SITE`; inline in DSCLOG) counts the undead's hit dice as 1 more for the turning
table's cell. The record's HD word has 1 in its high byte, so the dice log reports the extra hit die.

**A fire priest in the sun** casts priest spells 1 level higher (duration, damage), the mod's new priest spells too (SL's
202-211, Ravager's 326-327: `kits.priest_spell`).

- It is a party member with class 3, 7 or 15 (Cleric, Druid or Ranger (fire): `FIRE_PRIESTS`) in any of its three places, with
  the sun on them: no `DN_NIGHT`, and their open-sky bit or `DN_SUN_MAP`, as `stealth.sunlit`.
- In SL the Loader works it out (`daynight.fire_bits`) into the header's `FIRE_SUNS` (+1903, bit N member N), which `SKY_LEVEL`
  adds to CX (`bt` / `adc`). DSCLOG's room is short: every byte of the helper pushes the overlays above it up, and Dark Sun
  Recompiled's `tests/curse_memory.py` wants 2,048 bytes free at Curse.
- DSCLOG2 reads the sheet itself (`FIRE_SUN`, a `bt` on its `FIRE_PRIESTS` mask; `DN_SUNLIT` in `KIT_CAST_LEVEL`'s priest
  branch, DI), before the kits rule's test.

The dice log names the night's part in the THAC0 breakdown (`daynight.night_to_hit`), the extra hit die on the turning line, and
a fire cleric's cast. Tests: `tests/test_daynight.py`, and the helpers' in `test_dsclog.py` (`test_night_hit`, `test_fire_sun`,
`test_turn_undead_manual`), `test_cahulaks.py` (`test_night_natural`), `test_ravpoison.py` (`test_night_hit`,
`test_night_natural`, `test_night_hd`) and `test_ravkitcast.py` (`test_fire_sun`).

### Hunters after dark

`nighthunters.py`, Shattered Lands: more wandering foes by night, and the Rampager only then. Every wilderness map's master
script puts a chance in number 77 and calls GPL 98 as the party arrives. The Loader's copy of GPL 98 jumps from two of its tests
to code added at its end. That code reads the clock itself (variable 89h 41: seconds, 0 at 08:00 of day 1), so it needs no saved
number:

- At 1h, the roll of 0-99 under number 77: from 18:00 to 06:00 the number is doubled first. The script clears it
  after the roll. (The original boxed set's flip-book adventure doubles its wandering monsters for travel by night: 1-2 to
  1-4 on a d10.)
- At 359h, the draw for the rarest creature (under 50 of 0-999, number 62), only where that is the Rampager
  (object 171: the lists of regions 2, 4, 5, 7 and 8): by day such a draw becomes 50 + 0-616, another
  creature's; at night another draw becomes the Rampager's 105 times in 1,000, 15% in all (about 17% on
  the first draw after the last battle, which the game rolls 0-666). *Terrors of the Desert*: "A so-ut only attacks at night."

With Day and night off when the game starts, GPL 98 is the game's. Wake of the Ravager has no shared script of
this kind. Tests: `tests/test_nighthunters.py`, which runs both tests for every hour.

### Arant's camp by night

`arantnight.py`, Shattered Lands: most of Arant's twelve guards sleep by night. The game keeps them (object 82) at their posts
at every hour. The Loader's copy of area 4's master script begins with a part of ours, run as the party arrives:

- From 18:00 to 06:00 it takes them off the map (5Eh to area 255, which takes everyone of the number) and makes two
  again (25h) at (90, 29) and (73, 39), by the gladiators. Both posts have a torch in `npclights.py`. By day it makes
  all twelve again at the game's squares. They stay object 82, so the talk, Arant's "Guards!" (22h 18 and 08h) and the
  gladiators' rising need no change.
- The guard at (74, 68) has the Double Spear +2 by an object of his own (`worldgear.ARANT_SPEARMAN`), so he is taken
  off and made by that number too. `worldgear.mend_kin` gives him 82 back.
- That they are away is bit 4096 of the camp's quest number, 51. The game's scripts test that number by its bits only
  and never touch this one, nor does Karas's payment (`scriptfixes.SOLD`, 2048); a test checks both. So no saved
  number is used. (8192 and 16384 are the Gem Fields' two false domes: `scriptfixes.WEST_DOME`, `EAST_DOME`.)
- Nothing moves once flag 351 (the guards attacked) or 393 (the gladiators attacked the camp) is set, while the camp's
  number says someone is leaving, or without Arant on the map. So nobody the party killed comes back.
- With Day and night off, the part only brings back the ones a night has sent away.
- The watch is made again, not moved, because a shift in a map layout (`areahooks.shift`) moves everyone of a number.

Tests: `tests/test_arantnight.py`.

### House Gazit's second half

`housegazit.py`, Wake of the Ravager ([for players](RAVAGER.md#house-gazit)). SSI wrote and drew the quest's second half and left
no way to it: Garzak's talk in GPL 112 and 111, Oredon's in 110, the psurlons' place in region 60 from column 55, and Acar's last
reward in 128. GPL 349 is ours. Detours in the Loader's copies of 74, 97, 100, 110, 111, 112, 128, 137 and 163 and of two master
scripts call its parts.

- **Flags 791 to 796** are Garzak's place in it, one for each step: waiting in Ikibod's room, met, home among his people, gone with
  the tapestry, in House Gazit, dead. A step taken sets those before it, and none is ever cleared. They are flags because a
  player's own map may count in any saved number the game leaves free. A quest kept in one could start at any step in such a
  save.
- **Flag 790** is ours too: Acar's last reward given. SSI's own test for it reads a mark in Acar's record at a point where the
  script's "this person" is no longer him, so he would pay every time.
- **Flags 330** (the psurlons stopped) **and 178** (the jann gone) are SSI's. Nothing in the stock game sets them.
- **The psurlons** in the dark stand on side 1 and turn on the party one by one as it comes near or strikes one. On their own
  side all eight and Garzak came at once and fought Oredon and each other. `ADEPT` is Garzak's sheet (*Terrors Beyond Tyr*,
  p. 82).
- **The betrayal** (the tapestry given, flag 794): Garzak comes out in the west wing with one psurlon on Easy, two on
  Balanced, three on Hard and four on Hideous. The tapestry is on his body.
- **Oredon** takes the jann home only with number 46 at 7 (the Sultan's business) and bit 64 of 85 (the torn tapestry hung
  again). The camp's emptying is SSI's (GPL 74 at 1058h), run before the party's eyes: behind the black screen it took DOSBox
  14 seconds.
- The quest goes into the copies whole or not at all. Without it Acar's thanks end before his hint of a larger reward, as in 3.0.4
  (`ravscripts.NO_HINT`), so he never promises what can't be earned.
- Where the second half is left out nothing in the game ends the quest, so the Journal doesn't list it as open
  (`ravquests.table` looks for the script in the Loader's copy).
- `RAV_SKIP` name `gazit_second_half`. A script's own flags (0Eh and 8Eh) hold one bit each, and a call into another
  script clears them. Tests: `tests/test_housegazit.py`.

### Feyrs in Tyr's streets

`tyrfeyrs.py`, Wake of the Ravager: packs of feyrs by night. The game has only great feyrs, in Kalak's Pyramid and the Crypt. The
*Monstrous Manual* has common ones stalk a city's streets at night, 1-4 together. The Loader's copy adds them:

- **The creature** is object 7000, made in the copy's OBJEX.GFF from the Great Feyr's (401) with the book's numbers and
  the hit dice's average, 18. Its race is the Great Feyr's, so its bite's fear is the game's own (power 294, "Fear attack" in the log:
  Afraid for 2d6 rounds unless saved against as a spell). Its figure is the Great Feyr's picture at five ninths (`small_bank`), as the copy
  has it by then, so ours and not the original.
- **The streets** are three box triggers (6Ah) put before the last command of Tyr's master script (MAS 50). Each runs a
  part of a script of ours, GPL 340, with the square the pack comes from: (99, 35) before the Pyramid, (75, 37) in the
  middle street, (112, 79) on the south road. It makes them (25h), sets them after the party (08h, 22h 18) and hooks
  the leader within 12 squares of one (1Bh) and a blow at one (65h) to the game's own start of a fight (GPL 23 at 40).
- **Once a night**: saved number 197 keeps the night of the last pack, counted from 1 at 18:00. No pack comes while it is
  tonight's, by day, with one still about, or with flag 188 set (the Mistress of the Garden dead), which thins the
  Pyramid's own feyrs too.
- **Every third night a Great Feyr** (`GREAT_NIGHTS`): the game's own, object 401, in the pack's place,
  never as the first pack. It has a hook of its own in the script (`great`). By day it is taken off without a word, as the book has
  it hide from the day but not die of it. The part that sends a pack moved to the script's end, so the streets' parts keep the
  places a saved game calls.
- **Sunlight**: "Common feyrs are slain by direct sunlight." Any still about are taken off as the party arrives by day,
  or as it comes near one.
- With Day and night off, GPL 340 stays, each part ending at once, as a game saved in Tyr still holds the hooks to it.
  The master script then only takes off any still about.

The hooks are set as the party arrives, so a game saved in Tyr before this needs to leave the city and come back.
Tests: `tests/test_tyrfeyrs.py`.

### Elven evenings

`elvenevenings.py`, both games: the Elven Caravan's evenings in Shattered Lands, and Shadow Square's in the sequel. By night an
elven market has liquor, gambling, music, dancing and the deals nobody makes by day (*Dune Trader*, pages 91-92), elves dance
under the twin moons (*Elves of Athas*, page 5), and Shadow Square is busiest from sunset on (*City-State of Tyr*, page 40).

- **Objects** 7010-7015 in the copy of the objects' file: the fire (also its picture's number, which shines:
  `worldlights.py`), three dancers, the gambler and, in the sequel, the Night Trader with `GOODS` in the pack. Shattered Lands' fire is the
  caravan's own ring's lit frame, placed exactly on the ring, and a click on it is the ring's. It is encoded as the
  game's other pictures are (`icons.encode`): Shattered Lands can't draw the sequel's kind (PLNR).
- **Scripts** GPL 226-232 (Shattered Lands, area 26) and 341-348 (the sequel, area 50), called by the area's master script. Its
  `ARRIVE` puts everyone out with 25h, or takes them off by day (5Eh to area 255). A strip across the map runs `CROSS`,
  so nightfall and dawn during a visit count too. `ARRIVE` goes back to the master script with 19h: 31h would end that
  one too, before it lights the screen (the sequel's last command, 22h 37 with 1). Each dancer's idle hook (6Fh) walks to the next of six squares round
  the fire, and ends the evening when it finds day.
- **No saved number**: the fire on the map says the evening is on. An attack takes the elves off and leaves the fire,
  so they stay away until the party comes by day.
- **Entry points** (chunk GPLI 1): each script has one, as a save keeps a hook by its entry's number. A hook without one
  is lost at the load.
- **Larissa's reading** is a reply put into her menu (GPL 26, `areahooks.put_reply`). It is the first of `READINGS` whose
  flag is clear, each true by what the game's own people say.
- **The sequel's limits**: its table of creatures (DS:19C9h) has 42 rows and Tyr's own people leave 8 free, so
  the square has four dancers and the caravan six. A 25h with no row left makes nobody. Character sheets run out
  sooner (Tyr has 4 to spare): creatures whose sheets have the same own word (offset 14, Shattered Lands' 16) share
  one, as all these elves do. Without that, some never appeared.
- With Day and night off the scripts stay, and only end an evening that a saved game holds. Ended at night, by that or by
  an attack on the caravan, it has the line of the flight; the morning's is for the morning.

Tests: `tests/test_elvenevenings.py`.

### A backstab multiplies the weapon's dice only

Part of Thieves as in AD&D (`thief_table`; `game.RULE_BACKSTAB` names it, `RULE_THIEF_TABLE`;
always on: [above](DEVELOPMENT-RULES.md#the-switches-always-on)). The game's backstab multiplies the whole of a
hit's damage, STR's bonus and the weapon's plus included (x2 to x5 by thief
level, 595C4h); AD&D's multiplies the weapon's dice only, the rest added once,
and only the round's first attack is one. Two `NS_IMAGE` sites in the attack
routine (5883Ah):

- `STAB_ROLL` (`STAB_SITE`, 58A29h, `cmp word [bp+16h],1`, 4 bytes), just after
  the damage's roll: the dice's own sum (the damage less what the routine added
  to them, `[BP-12h]`) kept in `STAB_DICE` (`STAB_KNOWN` set), then the compare
  made and its flags handed back. It also tells `ENL_SITE` a melee hit's dice
  are known ([Enlarge](DEVELOPMENT-RULES.md#enlarge-multiplies-the-weapons-dice-only), which comes
  between and multiplies those dice first, so a backstab multiplies the
  enlarged ones).
- `STAB_TIMES` (`TIMES_SITE`, 58A80h, the game's `push ax / mov ax,[bp-4] / pop
  dx / imul dx / mov [bp-4],ax`, 10 bytes, AX the multiplier): an Assassin's
  multiplier one more first (a party member, `kits.backstab_times`); then on
  the round's first attack (`[BP-14h]` 0) and a hit, the kept dice added again
  once for each time past the first; on the second, no multiplying at all; the
  dice not known, the game's multiplying of the whole.

**Two more things keep a later attack from being a backstab:**

- **`STAB_FIRST`** (in `PROBE_STEALTH`, a party member only). The round's count that `STAB_TIMES` reads leaves the off-hand
  attack out. So a thief with three attacks (two weapons and a weapon spec's extra) would have the third multiplied after a
  first that missed. `STAB_FIRST` keeps each member's last attack by the game's clock (the dword through DS:9B72h's far
  pointer, a round at a time in a fight, `STAB_CLOCK`). A later attack at the same clock has its backstab taken back
  (`[BP-24h]` cleared, its +2 to hit off THAC0 `[BP-20h]`); from behind stays.
- **`REAR_FRESH`**, first in `PROBE_STEALTH`. The attack routine (58019h) sets from behind and backstab (`[BP-1Ah]`,
  `[BP-24h]`) once a call but runs all of a round's attacks in it. For each it loads `[BP-20h]` with the creature's THAC0
  again, and takes the 2s off only when this attack is from behind (the target's facing, 582D0h). So a flag left from an
  earlier attack stayed set with no +2 on the later one, and `STAB_FIRST` then gave back a 2 it hadn't had
  ([log](../playtest/logs/2026-11-19-backstab-str-line.md)). `REAR_FRESH` clears a flag the game didn't pay for this time: the
  creature's THAC0 (+1Fh) less `[BP-20h]` under 2, no from behind; under 4, no backstab. Test: `test_dsclog`'s
  `test_later_attack_flags_its_own`.

The dice log's damage line says it: `+10 backstab (the dice 5 x3 = 15)`
(`dicelog`'s backstab step, the round's count read from the attack's frame,
`parent_local(-0x14)`). Tests: test_dsclog's `test_backstab_dice`,
`test_backstab_first_attack_only`, `test_assassin_backstab`; test_dicelog's
`test_dice_only`, `test_enlarge_before_the_backstab`.

**In Wake of the Ravager** (DSCLOG2, `RULE_THIEF_TABLE` in `ravager.RULES_PORTED`):

- Site 52 `THIEF_SKILL`, at the thief skill routine's 8C716h (SL's 80307h, the same 9 bytes; DEX `[BP-2]`, its "jc" to
  8C795h), does what `PROBE_THIEF_SKILL` does (`THIEF_ADND`, the tables in the resident part). `BELT_SITE` keeps the chance to 95,
  and `C_THIEF` shows the same on the inventory.
- Site 53 `STAB_TIMES` is at 5D11Bh (SL's 58A80h, the same 10 bytes). The round's count is `[BP-16h]`, and the dice are
  `ENL_ROLL`'s `ENL_DICE`, made the enlarged ones by `ENL_SITE`.
- `STAB_FIRST` is called from `MISSILE_REAR` (the clock's far pointer DS:9C0Ch).
- With the kits (`RULE_KITS`) an Assassin's multiplier is one more there, rule or not (the attacker `[BP+0Eh]`, a party member:
  `kits.backstab_times`; `kit_stabs` counts them).
- The dice log reads the round's count at `game.ATTACKS_MADE_LOCAL` (ravlog's −16h).

Tests: `test_ravthief.py` (with `DSUN_WOTR`, the sites in the game's own code too); `test_dicelog`'s `test_rule_off` and
`test_attacks_made_local`. How the sites were found: [Thieves as in AD&D in the
sequel](../playtest/RESEARCH-RAVAGER.md).

## Picking pockets

([In the features page](FEATURES.md#picking-pockets).)

A thief's USE screen has a PICK POCKETS button where a cleric's has Turn Undead. Clicking a person with it armed has the Loader
roll and move the item, and the helper shows what came of it.

**The button** (DSCLOG's PICK POCKETS, sites sharing `INT 98h`). The USE screen's Turn Undead button (APFM 2BEFh, its handler
630h:48h) shows for a character whose sheet's +12h holds a priest's element, its icon 3044 to 3047 by element.

- **Shown** (`PP_SHOW`, 89979h): for a character with thief levels, outside a fight, DSCLOG gives it an element past the game's
  cases (9) and its own icon, ICON 3048 (`icons.pick_icon`: Turn Undead's earth tile, a purse). It lets go of the icon the game
  loaded for the screen if that was another's. The name under the screen is "PICK POCKETS" (`PP_TEXT`).
- **Pressed** (`PP_CLICK`, 8959Bh): the press reaches the handler only after the pointer has rested on the button. The game's
  handler closes the screen (884B3h) and readies Turn Undead. For the thief's the menu button keeps its icon (`PP_LIT`,
  895F2h), no spell is readied (`PP_ARM`, 89610h, to the handler's end; the readied kind the closing set is put back), and the
  pointer is made the one for talking (DS:11B8h = 2; 1 walk, 4 attack). Turning the pointer to another mode puts the try away
  (`PROBE_POINTER`).
- **A right click** (`PP_INFO`) asks the game's description box (8C5F6h) for Turn Undead's kind of entry with the purse's icon:
  its number is 200, Turn Undead's 196 to 199 (the element's icon less 0BE4h, plus 0C4h). Its text is SPIN 1001 in place of Turn
  Undead's 1000 (`PROBE_CHUNK_ID` asks for 999 + `TU_INFO`; a spell arrow's button is 1002-1005), a chunk of the Loader's copy of
  RESOURCE.GFF (`spelltexts.py`). The new spells 196 to 201 share those numbers. So for these two boxes DSCLOG leaves the box's
  spell test (8C64Eh, `NS_CMP_INFO`) as the game has it.

**The try.** The next click on someone with that pointer (`PP_HAND`, 5ECD8h, the start of the routine that opens the box to talk,
trade or look) asks the Loader as `PROBE_USE_ITEM` (`INT FDh`) does for an item used on the map: `USE_ITEM` FF00h and the thief,
`USE_WHO` the thing. The Loader rolls and moves the item, and DSCLOG shows the result instead of the box.

With no answer within `PICK_WAIT` (the Loader held up, or the game busy with its lists) DSCLOG goes on as the game would and
marks the request answered (`USE_REPLY` = `USE_SEQ`), so a late Loader does nothing (the same for spell arrows). Its wait counts
the BIOS's ticks, so it runs with interrupts on.

A known limit: the Loader looks at the request once, at the start of its answer. A timeout while it is already moving the item
(half a second or more inside one pick) lets the game's own handling run alongside. A claim word the Loader set before acting,
which DSCLOG waited on, would close it ([unverified](DEVELOPMENT.md#unverified)).

**A cleric/thief** (a priest's element and thief levels) keeps Turn Undead on its button and has the purse beside it
(`PP_EXTRA_DRAW`), outside fights. It goes in the panel's empty slot APFM 2BE7h (index 1Ah of the spells' 2BCDh), given Turn
Undead's handler (530h:43h, through the stub segments). Its frame and the purse are drawn as the game draws Turn Undead's
(630h:4Dh, 896BCh), with an icon of its own loaded (100h:4A4h) and let go of as the screen closes (`PP_CLOSE`, 88504h). These
calls may load overlays, so they are made in a frame the overlay manager can fix up. The handler tells the two by its button
(`[BP+8]`). Another character on show takes the slot's handler off, and the game's redraw clears it.

**What the Loader rolls.** In this order:

1. **Hiding first.** At night (`stealth.night`), a thief with no light on them rolls hide in shadows (`stealth.hide_chance`, as in
   a fight) before the pick. Hidden, they have `pickpocket.HIDDEN` more (20: the +4 at someone's back, on d100), at most
   `THIEF_MOST`. The light is `NightTint.lit`, the things standing in a light that the night's to hit goes by, or one the thief
   carries (`carried_light`). Nobody hides in a continual darkness lantern's dark (`NightTint.dark`: none can in total darkness,
   the *Player's Handbook*, p. 56). Infravision changes nothing (the same page).
   Played: [log](../playtest/logs/2026-12-23-caught-thief.md).
2. **The pick** itself.
3. **Slipping away**, after a failed pick. `pickpocket.slips_away` rolls move silently by a fight's chance
   (`stealth.quiet_chance`: boots, the Elvenkind pair, the kits, a Swashbuckler's bad luck), `stealth.DROWSY` more at night, at
   most `THIEF_MOST`. Made, `Attempt` has neither `caught` nor a key, so the thief may try again at once. Being hidden adds
   nothing to it. The roll is the mod's own; the *Player's Handbook* has only the pick's.
   Played: [log](../playtest/logs/2026-12-27-slip-away.md).
4. **Talking the way out** (`fasttalk.py`), after both have failed: the thief is caught, and rolls *The Complete Thief's
   Handbook*'s fast-talking (p. 17). It is a d20 at or under CHA, a natural 20 failing, less Table 3's modifiers for the
   listener's INT and WIS (`INTELLIGENCE`, `WISDOM`; the book adds them to the die), more or less the kit's (`fasttalk.kit`: the
   dwarves' two are *The Complete Book of Dwarves*' reaction modifiers, the rest the mod's own).
   - INT 3 or less, INT 20 or WIS 19 on: no roll. Both games give beasts plain 12s, so those the books have at INT 4 or less are
     named in `NO_TALK`.
   - Talked round, `Attempt.caught` is False. The thief is remembered as caught either way (`caught_key`).
   - The Trustee has [his own](DEVELOPMENT-CONTENT.md#the-games-script-bugs).
   - Tests: `test_fasttalk.py`, `test_pickpocket.py`. Played: [log](../playtest/logs/2026-12-25-fast-talk.md).

After a pick made, a slip away or a talk, the helpers show the words (`USE_TAKEN` 1) and start nothing.

**Caught, and attacked** (both games). Otherwise the Loader answers with `PICK_CAUGHT` (3) in `USE_TAKEN` (the sequel's
`PICK_TAKEN`), and once the words are read the helper does what the game does for a hostile spell outside a fight:

- *Shattered Lands*: `CAUGHT_FAR` (the tail's, as 75570h-755A7h) makes the person's side (+1Dh) the foes' (2) and the fight's state
  (377Eh:19h) 1, so the map's main loop starts the fight, and calls 39Dh:02CDh(attacker, attacked). The things table is at
  3972h; the 360h in that code is the overlay manager's number for it.
- *The sequel*: `CAUGHT_T` (as 7E7E6h-7E838h) calls 18C9h:2E0Eh(thing, the thief's side), which picks the side to turn to by
  faction, 3C10h:19h, and 0695h:02ADh.

The last routine of each runs the script the person's 65h command registered for being attacked: friends called in, flags set,
an area layout's `caught` action, or else its `attacked`. A person with neither fights alone. It runs in the same frame as the
message window, as a script may load overlays.

A layout tells a caught thief from an attack by the game's saved number 196 (`pickpocket.CAUGHT_NUMBER`, both games). The Loader
writes 1 there as it answers a failed pick that ends in a fight, and 0 at any other pick and once the fight's first initiative is
rolled. The `caught` script clears it too.

**What the Loader remembers.** Who has caught a thief, or given up their coins, is kept in `settings.json`, for this party, with
the time of the try on the game's clock. A game loaded from before it has the clock behind that time, so the try is forgotten.

**In Wake of the Ravager** (DSCLOG2's PICK POCKETS, sites 180-186; header words from +2000) the same purse takes Turn Undead's
place on a thief's USE screen out of a fight.

- The sites are `ravager.PATCHES`' pp_show to pp_hand: the show routine's element test (97AF4h), the handler 9756Eh's pressed byte,
  icon reads, "push dword 132FFFFh" and name, and the talk routine's start (630F0h).
- The sequel's look pointer is mode 2, so the armed pick is a flag of DSCLOG2's (`pp_armed`), put away by a right click
  (`pp_disarm` in probe_pointer).
- The answer comes from `RavDiceLog._answer_pick` through request words of its own, not USE_ITEM: +2002 seq, +2004 reply, +2006
  who, +2008 thief, +2010 taken, +2012 the text's offset, +2018 late. It shows in the game's message window from the overlay
  frame.
- `pickpocket.attempt` runs as in SL, with `pocket_sized` bound to `ravlog.rav_pocket_sized`. A type goes by its weight ([the
  Loader's](#item-weights-in-wake-of-the-ravager)), and one still weighing 0 by its kind (no armour or shield, a weapon of 4
  damage or less).
- Not ported: the cleric/thief's second button, the right click's description box, and XP for lifted weapons.

Tests: `test_ravpickpocket.py`. Played: [log](../playtest/logs/2026-11-26-ravager-pick-pockets.md).

## Item weights in Wake of the Ravager

([The sequel's page](RAVAGER.md); the game's rules: [weight and
carrying](HOW-THE-GAME-WORKS.md#weight-and-carrying); the study: `reports/wake-of-the-ravager-item-weights.md`.)

SSI left 71 of the sequel's 102 item types at weight 0. `ravager.RAV_WEIGHTS` gives 70 of them a weight.

**What reads a weight.** The sequel's item types (OBJEX.GFF's `ALL 4`, 15 bytes) keep SL's weight as a byte at +2 (SL's word +4),
and its program has every routine of SL's that reads it: two heavy weapons (779CEh/779E0h, over 30 each), the backstab (5C978h,
40 or less), the item box's HEAVY (9A410h) and a creature's equipping (1D3C9h).

**The load check never refuses**, in either game ("Too heavy a load to carry"; seen with STR 1 in memory). The sequel's (77893h)
adds up GPL field 59h over the member and what it holds, against 20186h(member, 1), the STR table's maximum press at DS:07B0h.
But field 59h is the weight of an item *type* (GPL class 4, offset 2), which an item (class 1, its offset −1) hasn't, so the
total is 0.

**Where the weights come from**: SL's type of the same kind and material (ITEMS.BIN's pairs); the Loader's backported sequel
weapons (`npcitems.TYPES` 148-153) for the ones SSI made oddly light (the Twohand Sword and Crystal sword 150, the Lotulis 100);
else the nearest SL item or the *Player's Handbook*. Furniture, doors, bodies and monsters' and spells' missiles keep 0.

**Where they go.** `objects_fixed` writes them into the Loader's `OBJEX2.GFF` (the game's own file is never changed), in `ALL 4`
and in every object's copy of its type (RDFF kind 4, the transfer's added objects too). SSI's byte is checked first: a table that
isn't the GOG release's stops the copy. The type table is read from the file at each start and load, and an item holds only its
type's number, so saves need nothing. DSCLOG2 has no code for it. `RAV_SKIP=weights` (`ravstart.sh`) leaves it out for a control
run.

Tests: `test_ravager.py` (`ItemTypeTests`, `GameFileTests`), `test_ravitems.py`, `test_ravpickpocket.py`.

## Sounds for hiding and picking pockets

([In the features page](FEATURES.md#picking-pockets); `sounds.py`, whose docstring has the
detail.)

The mod adds two sounds: a breath sinking away as a thief or ranger hides and moves silently in a fight (BVOC 140,
`HIDE_SOUND`), and a purse's jingle for a picked pocket, a thing or the coins (BVOC 141, `PICK_SOUND`). A weapon worth the quest's
XP keeps the quest's sound. Their samples are `dsloader/sound-data/*.wav` (8000 Hz, 8-bit mono, the game's form; `make.py` made
them), put in the Loader's copy of RESOURCE.GFF as Creative Voice Files like the game's.

**In Shattered Lands** the game finds a sound through its table of 181 (3A98:08A2h, 6 bytes each: its kind, then a far pointer to
a 12-byte descriptor naming the BVOC). Only 0-130 are digital, so a BVOC numbered past them isn't played by its number. DSCLOG's
`PLAY_SOUND` lends itself entry 131 or 132 for the call, as a digital one with a descriptor of its own, and puts the entry back.
It is one entry for each sound, as the game keeps the last clip it loaded under an entry.

Two header words ask for the sounds:

- `SOUND_REQ` (+1822) is played from the map's main loop (`SOUND_TICK`), and from a shop's screen after S's TAKE IT (`SHOP_LOOP`
  after `SELL_ASK`, the Loader asking before it gives `SB_DONE`). A Spellarcher making spell arrows hears the spell's own cast
  sound through it too (its spell record's +0Fh, `spellarrows.cast_sound`).
- `PICK_SOUND` (+1824) is played with the pick's text (`GIVE_XP`).

Checked in DOSBox with the output recorded (`PT_AUDIO`) and matched with the clips (r 0.995 to 0.997): both on request, in either
order and after one of the game's, entries 131 and 132 as the game had them afterwards, and from a real pick and a real hide.
Tests: `test_sounds.py`, `UseItemTests.test_sound_tick`, `test_pick_sound`.

**In Wake of the Ravager** the same two sounds play, as BVOC 239 and 240 (`sounds.RAV_HIDE_SOUND`, `RAV_PICK_SOUND`;
`sounds.rav_chunks` into the Loader's RESOURC2.GFF, `ravager.MOD_SOUNDS`). The sequel's table of sounds (40C3:0D2Eh, 6 bytes each)
has 241 entries, every one digital, sound N's descriptor naming BVOC N. 140 and 141 are its own sounds, and the last two are ones
the game has no chunks of, so nothing is lent. From 241 on, its routine (3654:04FEh, called from B8h:0A22h) reads past the table: a
"Mel Fatal Error #31".

The Loader asks DSCLOG2 by Shattered Lands' numbers in the same header words (+1822, +1824), and DSCLOG2's `PLAY_SOUND` (the
tail's) turns 140 and 141 into 239 and 240. `SOUND_TICK` runs from `PROBE_SCROLL` (and from `SELL_ASK` after a sale), and
`PP_HAND` plays `PICK_SOUND` as the pick's text is shown. `MOD_SOUNDS` (+1886) counts them.

In both games a hide on a fight's last turn is heard only once the fight's closing message is gone, as the map's main loop doesn't
run under it. Seen in DOSBox, recorded and matched (r 0.994 to 0.996, [log](../playtest/logs/2026-12-06-ravager-thief-sounds.md)).
Tests: `test_sounds.py`'s Ravager classes, `test_ravfinal.ModSoundTests`, `test_ravlog.StealthPortTests`.
