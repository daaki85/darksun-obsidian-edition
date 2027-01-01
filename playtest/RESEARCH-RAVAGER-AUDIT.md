# Research recipes: Wake of the Ravager's port audit and its spells in a fight

Part of the playtest guide's [research recipes](RESEARCH.md) (read the startup procedure of [PLAYTESTING.md](PLAYTESTING.md#startup-procedure) before any
in-game test). Tools: [TOOLS.md](TOOLS.md). How to run the sequel with a part of the Loader's work left out, how to set up a spell, a power, a level up or an
item for a test there, and how the sequel works out its effects, saves and attacks. Setting up and driving the sequel:
[RESEARCH-RAVAGER.md](RESEARCH-RAVAGER.md).

Addresses like 83606h are places in the sequel's DSUN.EXE, and DS:2100h in its data segment. "SL's" gives Shattered Lands' address for the same thing. Clicks
are `ravclick.py`'s, in the 320x200 game's pixels. A test edit in memory is never saved.

## A control run: RAV_SKIP

`RAV_SKIP=NAME,NAME,...` on `ravstart.sh` (with `RAV_LOADER=1`) leaves those parts of the Loader's work out of the copy, so a test can show the game's own
behaviour beside the mod's. The names are read once, all together:

| Kind | Names | What is left out | Files changed in the mod's `dos` folder | Expected |
|---|---|---|---|---|
| An executable patch | any `name` in `dsloader.ravager.PATCHES` | the patch's bytes put back to the game's (each checked to be the patch's first) | `DSUNLOG2.EXE` | the game's own behaviour at that site |
| A script fix | any key of `ravscripts.SCRIPT_FIXES` | the fix | `GPLDAT2.GFF` | the game's script |
| An object part | `mod_types`, `new_items`, `new_spells` (the spellbooks only, `ravgear.BOOKS`: the spells stay), `item_shine`, `weights`, `spell_arrows`, `melee_range`, `materials` (the club's, bow's and sling's SL materials), `object_types` (Dragonsbane SL's metal: `ravager.RAV_OBJECT_TYPES`) | that part of the objects, all the named parts in one write of the copy | `OBJEX2.GFF` | e.g. `weights`: the sequel's items weigh 0 again |
| `spell_arrows`, also | the same name | the arrows' icons and names too | `RESOURC2.GFF` as well | no arrow buttons, no arrow objects |
| The redrawn figures | `figures` | the redrawn figures (`ravfigures`): the pictures, the moved objects, the Tarrasque and drakes, the dining room | `OBJEX2.GFF`, `RESOURC2.GFF`, and no Forest, Alliance or Mines 3 region copies | the sequel's own figures. DSCLOG2's COPIED word (header +146) uses bits 16, 32 and 8 for the Forest, Alliance and Mines 3 region copies respectively |
| An object part, also | `dart_rate`, `single_necks` (neck items a stack again), `book_dice` (the lotulis' and double spear's dice), `bracers_of_defense`, `sword_attacks`, `item_icons`, `shine_match`, `transfer_items`, any name in `ravobjects.OBJECT_MENDS` | the same | `OBJEX2.GFF` | the game's own objects and pictures |
| A resource part | any key of `ravager.SPELL_FIXES` and `RAV_SPELL_FIXES`, `dodge`, `slay_text`, `spell_texts`, `spell_grid`, `spell_immunity_icon`, `sunstroke`, `weapon_window`, `kit_pages`, `roll_buttons`, `pick_icon`, `pick_pointer`, `mod_sounds`, `inventory_art`, `save_pages` | that spell fix, window, icon or sound; `sunstroke` and `pick_pointer` take their patches of the program out too | `RESOURC2.GFF` (and `DSUNLOG2.EXE`) | the game's own |
| The lantern slot | `light_slot` | its icons, the lantern's own slot and its patches | `DSUNLOG2.EXE`, `OBJEX2.GFF`, `RESOURC2.GFF` | lanterns worn at the waist |
| A region's mend | `sorrows_bags`, or any other name in `ravobjects.REGION_MENDS` | Under Tyr's three "Bag" things (object 3229) made coin bags (910) | no `RGN0452.GFF` (when the figures leave it as it is too) | the game's "Bag", worth nothing. `ravcopied.py` names every COPIED bit (RGN045's is 512) |
| Shattered Lands' interface | `sl_interface` | its 45 screen pictures and 221 icons (`ravui`) | `RESOURC2.GFF` | the sequel's own screens and icons: `BMP 10000` in the copy is the game's |
| The class outfits | `class_outfits` | the party's pictures made from the Loader's Shattered Lands figures with room for an outfit (`ravdress.copy_chunks`); the running dresser then finds no room and writes nothing | `OBJEX2.GFF` | the shipped figures' plain Shattered Lands party (`ravfigures`), no outfits |
| The talk portraits' size | `small_portraits` | the five `small_portraits_*` patches, the smaller faces, the talk window and the empty frame (`ravportraits`) | `DSUNLOG2.EXE`, `GPLDAT2.GFF`, `RESOURC2.GFF` | the sequel's 72 by 72 faces, the talk box 72 high, its text from x 75 |

Any other name stops the script with `RAV_SKIP: no such patch NAME`, and `$WORK/rav.conf` starts with `# left out: ...` when the run went ahead. Without
`RAV_LOADER=1` nothing is copied, so nothing is left out. The new items' pictures come from `$GAME`'s Shattered Lands (`RAV_SL=` for none, which also leaves out
the new items and the spell arrows' objects).

To check a run, look at the copy (the bytes at the patch's offset, or the chunk in `OBJEX2.GFF`), not at the printed list.

## Starting, loading and the display

- **Starting a new game from `ravstart.sh`'s title menu**: click in the window first (the pointer isn't captured until then), then S. The dragon picture waits:
  Escape, a few seconds, Return gives the opening talk (3, Return four times: the ambush).
- **After a load** ([log](logs/2026-11-24-ravager-48h-sheet-play.md)) a picture (the dragon's orb, a progress bar under it) waits for a click (`ravclick.py 160
  100`). If the game's pointer is stuck at the LOAD button, an `xdotool mousemove` with a `mousemove_relative` frees it.
- **The camera scrolls while the pointer rests at the window's edge**: the save screen then shows another part of the map behind it. H brings it back to the
  party.
- **A Computer Control click on USE can fail to take**, and a member's turn then waits for ever: look for the orange lit icon by each portrait and click again.
- **The dragon picture that never leaves** ([log](logs/2026-12-24-wake-crossing.md)): a `startat.py --rav` jump hangs there if a helper of yours is writing
  creatures' HP in memory, or if the opening talk in Tyr isn't over. Stop the helper and finish the scene first.
- **`import -window` can hang the display**: with an empty window number it waits for a click and holds the pointer, and one left running when its DOSBox is
  killed holds the X server. Run it under `timeout`, and kill a stuck one by pid.
- **`ravdice.py | head -N`** ends the dice log at the Nth line (SIGPIPE): a pass waiting out LOAD_SETTLE never runs.
- **Attach `ravdice.py` before a fight begins**: attached in round 1 it is a round behind the helper till the fight ends
  ([log](logs/2027-01-01-lotulis-double-spear.md#learned)).
- **Quick saves off for a test-edit run**: give `ravdice.py` `RAV_NO_SAVES=1`, for it doesn't read settings.json's `quick_save` and `autosave`. `ravquick.py`
  must show keys FFFF FFFF.
- **Two dice logs on one game** (a control: the commit before checked out with `git worktree add --detach`, its `ravdice.py` run beside this one) give the same
  rolls. Both make the Python side's hiding rolls and write the stealth word, so the hide results differ between them.
- **A fresh container** may lack DOSBox and the tools: `apt-get install dosbox xdotool innoextract imagemagick poppler-utils`, then `setup_game.sh` and
  `setup_ravager.sh` (a few minutes).

## DSCLOG2's audit words, and what to check with them

- **DSCLOG2.EXE is checked in**: after any change to `dos/dsclog2.asm`, run `nasm -f bin -I ./ -o DSCLOG2.EXE dsclog2.asm` in `obsidian-edition/dos` before a
  play, for the Loader starts the file, not the source. `test_audit_builds` fails until it is rebuilt. In `ravaudit.py` a stale one shows its header words past
  the end as 9090h (37008).
- **`ravaudit.py`** prints DSCLOG2's audit words: LOCK_BARRED's rows, lock_bars (+2116), gl_bare (+2118), ai_walls (+2120), kreen_cuts (+2122), the region and
  the talk thing.
- **The gladiator's armour (GL_ARMOUR)** in the ambush: `ravitems.py 3 --bare` puts Gerakis's leg and chest armour (slots 6, 9) in pack cells 21 and 23 (a test
  edit, never saved), and `--dress` puts it back. Attacked bare, his AC is 9 and gl_bare rises; dressed, AC 8 and gl_bare holds. To have the foes reach him
  before the party ends the fight, raise the foes' hit points to 300. Gerakis is below 5th gladiator level, so the bonus (1 a 5 levels) is 0 either way: the
  count is what shows the test.
- **PSP_SCORES** at the ambush's level ups: each member's PSP gain goes by that member's own WIS (2 x WIS - 10), with CON and INT the game's own to 22.
  Terrannus, Thy'rokh and Gerakis gain 28, 28 and 28 with the fix, where the game gave 26, 26 and 34.
- **KREEN_CLAWS**: kreen_cuts counts 2 for each of Thy'rokh's natural attacks seen, for the magic test runs twice for one.
- **The dice log's PSP, ability and effect lines**, to check with a test edit (Ar'Anda's creature +2 PSP -5 and +19h STR +1, put back after): "spends 5 PSP (96
  -> 91)", "STR 18 -> 19", then "regains" and "19 -> 18". A level up's higher most shows as "regains N PSP". Effect lines: "Thy'rokh#2 gives Paralyzed to
  Draxan#21", "Controlled ends on Draxan#26".
- **The ambush's end is often not logged**: the last foes' blows and the kills are missing and the summary says "0 kills" (3 of 3 runs). Nobody has looked into
  it.

## Casting for a test

- **Teaching a wizard spell**: Ar'Anda's known-spells bitset is 15 bytes at 3F3DCh in the Draxans' fight from `ravhold.sh` (bit n spell n; Enlarge bit 5 of the
  first byte). The USE screen then shows it at once. The spells by number: wizard 0 to 114, priest 115 to 234, psionic 235 to 268, the monsters' powers after
  (RESOURCE.GFF's DATA names). `ravknow.py` does it by a tool.
- **Casting on a party member**: on USE, click the spell (it hangs on the pointer, its name in the bottom bar), then click the member's portrait on the same
  screen (Gerakis's at (120,117)); the slots line drops by one. An area spell (Fireball) closes USE and aims on the map instead.
- **A class for a test**: the sheet's classes at +1Bh, levels +1Eh (three each); Thy'rokh made a ranger by writing 15 and 12 there (`ravfight.py until 2` first,
  for his turn).
- **The USE screen by hand** ([log](logs/2026-11-28-multishot-spend.md)): U opens it. [Its icons](RESEARCH-RAVAGER.md#its-spells) stand 19 apart from x 176, y 60.
  MAGE (151,171) picks the kind, LEVEL (197,171) goes round the levels with spells known, RETURN is (265,171). A right click on an icon names it (its
  description box; a left click outside closes it): check the icon before casting. A druid's "hand" is Hesitation, not Hold Person.
  - `ravfight.py end` on a turn whose Q menu isn't up presses E into the EFFECTS screen, and while it stands Tab + Return attacks nothing: grab the window after
    each step.
- **The real damage, not the log's**: the dice log's "hits ... for N" is its own sum; the target's "now X/Y HP (-Z)" lines are the game's, so compare the two
  when a rule changes the damage (Enlarge found so: the log's line had missed it).
- **Abilities and a spell cast for a test** ([log](logs/2026-11-21-ravager-flame-biofeedback.md)): the abilities STR DEX CON INT WIS CHA are the creature's +19h
  on and the sheet's +15h on (write both).
  1. In `ravhold.sh`'s fight open USE (`ravclick.py 22 17`), go round the levels with LEVEL (`ravclick.py 197 171`; the screen opens on the last level shown),
     and take the spell's icon. Its name shows in the bar below.
  2. Click **on a combatant**. `ravfight.py state` gives their places: game x = state x + 7, y = state y + 14 to 19 in this street. A foe under the spell's
     pointer shows red, a friend yellow. A click on bare street does nothing, and a figure drawn behind another can't be picked.
  3. A spell cast again (Flaming Arrow's second bolt) puts its icon up as the pointer for the next target.
  4. For the caster's next turn put the others under Computer Control and use `ravfight.py wait`, with the party's hit points raised. `ravfight.py until 0` ends
     the others' turns, so the Draxans win.
  - **The undead** are the sheet's race (+12h) 9: a test can make a kind undead there (the sheet is shared by the kind). **The caster's level** is the class
    level (sheet +1Eh).
- **Casting in a fight** ([log](logs/2026-11-22-ravager-spell-to-hit.md)): a member hit this round has every spell crossed out on USE ("YOU WERE HIT" in the
  bar). So raise the party's base AC (sheet +21h, -10) so the Draxans miss, and end the turn (`ravfight.py end`) to get a fresh round. A missile spell can't
  take a foe right beside the caster (the barred sign).
- **The opening party's slots** ([log](logs/2026-11-29-ravager-use-slots-start.md)): SSI's opening data starts some of them spent (Ar'Anda WIZ 3/4, Thy'rokh 6 5
  4 1 at a druid's 6 6 4 1). `defaultparty.rav_ready` fills them as it makes the party ready (once: a game begun).
- **Turn Undead** ([log](logs/2026-11-21-ravager-turn-undead.md)): the opening party's cleric is Terrannus (member 1, earth cleric 7), whose USE screen has a
  TURN UNDEAD icon under SPELLS LEFT (`ravclick.py 157 145`). It puts a circle round the pointer on the map, and a click turns every undead foe in it. Reach is
  about 100 game pixels, and walls block it (the barred sign).
  - **Undead for it**: the ambush's real ones (Giant Skeletons, sheet 9) stand far off, so make a near kind undead (its sheet's race, +12h, 9; hit dice +1Eh).
  - `ravfight.py until 1` gives Terrannus the next turn. The camera moves with whoever acts, so read `ravfight.py state` again before aiming. Its object numbers
    are the combatants' (a dead one's record is all FFh).
- **The sequel's spell rules played** ([log](logs/2026-11-28-ravager-spell-rules.md)): a picked icon on USE names its spell or power in the bottom bar.
  Ar'Anda's Metabolic page (`ravkits.py power 0 7` added) has Energy Containment first (game 175,59: cast on the self at once, "Protected vs Energy" in the dice
  log), Cellular Adjustment fourth.
  - **Energy Containment's protection is not the creature record's +9 bit 4**: setting the bit blocks nothing. Use the real power.
  - **A charged weapon**: the item's +0Eh word the charges, +10h the spell + 1 (9 Magic Missile), +16h the plus (15 to hit for sure;
    `logs/files/2026-11-28-charge.py`).
  - **Whirlwind** cast on the party's own fight sweeps them as well: aim it away, or the funnel takes the party's turns for 18 rounds.
- **The sequel's spell records are read from RESOURC2.GFF each cast**: an edit of the Loader's copy (an effect byte at +19h of the 73-byte DATA record,
  `gff.index_places`) takes at once in a running game. Haste (29) made Berserk 7 and cast from USE out of a fight landed on the caster (Haste's area), a timed
  Berserk with an event.
- **One effect a spell**: a second cast of a spell already on the creature takes the slot and adds nothing, so to put several effects on by RESOURC2's effect
  byte use different spells. Armor's handler sets its effect (5) itself, whatever the byte.

## Effects and the event queue

- **The effect records** are at (load + 3E71h):24Dh, 10 bytes each: +0 the owner (the combatant's number), +2 the caster, +4 the spell, +6 the effect (a byte),
  +7 the handle, +8 the charges, +9 extra (Berserk's kept side). The count is a word at DS:2100h. The effects' names are 31-byte records at file 41A70h.
- **The event queue**: a far pointer at DS:2A63h, the count at DS:2A6Bh, 11h bytes an event: +0 the time (a dword, the game clock's seconds), +4 the kind (7: an
  effect ends), +5 the thing (a word: the combatant's number, a party member 0 to 3 out of a fight too), +7 the effect's handle. A timed effect has one. An
  effect that runs down by uses (Armor) or an item's power (charges byte a stray 15) has none.
- **Bringing an end forward** (a test edit): write the event's time as the clock + a few seconds; out of a fight the clock (the far pointer at DS:9C0Ch) runs at
  about one to two game seconds a real one.
- **An effect with charges** runs down by rounds or longer rests, not by standing or a short walk outside a fight.
- **A test Berserk**: make 7 the effect byte (+19h of the 73-byte DATA record) of the ten effect-20 spells (2, 39, 61, 82, 94, 131, 230, 239, 255, 256) and
  Armor (0, effect 5) in the Loader's copy, `dos/RESOURC2.GFF`. Every start rewrites it, so the edit goes after ravstart.sh. In the ambush Thy'rokh's Charm
  Mammal takes on a Draxan, and Ar'Anda's Armor on Gerakis from USE gives Berserk out of a fight.
- **The effect module** (618h, file 81770h):
  - **The add check** 0AF9h is a switch of 19 effects at cs:0FB4h, its default "jmp 0F1Eh" at 822A1h. [BP+6] is the thing, [BP+0Ah] the effect, [BP+0Ch] a far
    pointer to the record's +9 byte, where Confused 21 and Controlled 20 save the creature's side (+15h).
  - **The end** 1017h is a switch at cs:13BAh, its default "jmp 12E9h" at 827D6h. DX is the record's index, and case 120Dh puts the side back from +9.
  - **Berserk 7 is in neither.** Effect 102 (named Berserk too) is Tenser's Transformation, whose case 106Dh only clamps the hit points. The AI's side routine
    618h:000Eh rolls a d2 side for Berserk (byte 0 bit 7) and Confused, a bug shared with Shattered Lands. DSCLOG2's sites 245 and 246 sit on the two defaults.
- **The Effects screen's cells** (8AB13h, the event at [BP+0Ah]): each cell's name is a far push of 318h:effect x 31, the segment word fixed up by the overlay
  manager (8ABB9h), then "push 2C06h / push dword [1431h]" at 8ABBDh and the far call 5F0h:61h. The character on show is 370h:0B44h. DSCLOG2's EF_CHARGES (site 247)
  sits on the second push and changes the name's far pointer.
- **The Effects screen's other lines** (DSCLOG2's EC_MOD, EC_REFLECT in EF_CHARGES): the Loader writes EF_STATS (the tail's, offset at header +2134: a member's
  Enlarge level, then the AC of Barkskin, Flesh Armor, Magical Vestments, -128 none) each quarter second; the sequel's AC routine (85BA7h) gives the armour
  spells SL's AC (6 - level/4, 10 - level, 5 less 1 a 3 levels past 5). `ravaudit.py` prints EF_STATS and ef_mod_lines (+2136).
- **The Effects screen in the ambush**: the top-left icon (22,17) opens USE for the member whose turn it is (a clicked portrait: ONLY ACTIVE CHAR CAN CAST),
  then EFFECTS (120,171). A portrait click there shows that member's panel, in a fight too.

## The computer's spells

- **The AI's spell choice** (5EEB6h, called by the area cast 5EE00h, 570h:20h, from the computer's turn 5BEB5h): for each spell of the list (588h:52h with 3) a
  party member's must pass 628h:7Fh or 588h:48h. Its score is rand() x the spell's **weight** / 8000h, the weight a signed byte a spell at selector 310h
  (segment 3C78h: file 5200h + 3C78h x 16), and the best above 0 is taken.
- **Most walls weigh 0, so the computer never casts them**: Wall of Fog (11), Wall of Force, Wall of Stone, Death Fog, Prismatic Wall, Wall of Ash, Blade
  Barrier, Wall of Thorns. Wall of Fire (54) and Wall of Ice (55) weigh 20, the priests' Wall of Fire (207)
  40. The turn tries a spell only with the creature's +1Ch (INT) above 9, its 308h:+B2h byte 0 (set when a try finds nothing), DS:420Ch not 1, and the target
      within 24 squares.
- **To see a computer's wall**: [walls.py](logs/files/2026-11-27-ravager-effects-lines-walls.py) (Ar'Anda knows Wall of Fire and Wall of Ice, first level 9),
  Tyr's thieves under Computer Control: she cast Wall of Fire on her first turn, a thief beside her (ai_walls 1).

## Spells in the code, and the kits' casting

- **The level a spell is cast at** ([log](logs/2026-11-26-ravager-kit-casting.md)), for its duration and damage, is 628AFh's (SL's 5E25Ch; [BP+6] the caster,
  [BP+8] the spell): a loop over the three class places ([BP-1]) keeping the best level in DI, ending at 629FEh and "mov ax,di" (62A0Ah). KIT_CAST_LEVEL (site 205)
  takes the INC at 629FEh, so nothing on the stack moves. The spell levels a member may cast are 97DC5h's (the caster level), not this one's.
- **Kit spell slots** ([log](logs/2026-11-26-ravager-kit-slots.md)): the slot routine 626B7h (member, kind 1 wizard or 2 priest, spell level) runs each class
  place 0 to 2, asks 62B45h whether the class casts the kind (spell 8 at 627D3h for wizard, 73h at 62818h for priest), then 62A10h for that class's count at
  62893h (ADND_SLOTS, site 34), and sums. So the kits' slots go per class there (SLOT_BEHIND, BEHIND_LEAST, KIT_TABLE). Only wizard classes 11 and 18 are asked,
  so a Shinobi's thief class is let in by SHINOBI_MAGE (site 190 on 627D6h's "add sp,4").
  - **The caster level routine** 97DC5h starts its best at 0 and compares signed (`cmp dx,di / jng`): a class whose level less the drop is below 0 counts 0,
    never less.
  - **A test**: `ravload.sh ravager-roost` on a throwaway copy, the members edited (`ravkits.py set`, `levels`; kit byte 80h for a control, so the Loader leaves
    the party's features alone), **Terrannus made alive** (creature +14h 7 in that save: the rest skips the dead), the Roost's rest, then `ravlevel.py show`
    (the casts left) and `ravlevel.py counts kt_count sb_count sh_mages`. The USE screen offers MAGE or CLERIC by class and spells known, not by slots.
- **The handler for spells with rules of their own** is Shattered Lands' at other addresses: its switch at 656D0h (81 cases at CS:28C1h, the overlay's CS:0 at
  file 642E0h). The heals all go to 65811h ("push di / call 628h:43h"):

  | Spell | At | Heals |
  |---|---|---|
  | Cure Light Wounds (117) | 6648Ah | the dice call at 6653Dh, then 66545h |
  | Cure Serious Wounds (170) | 66493h | 2d8 + 1 |
  | Cure Critical Wounds (194) | 664A5h, after 628h:8Eh with D5h | 3d8 + 3 |
  | Blood Flow (166) | 6652Bh | only on the caster's own side |
  | Cell Adjustment (248) | 664C5h | CELL_HEAL, site 11 |
- **The spells' damage** ([log](logs/2026-11-26-ravager-kit-casting.md)): 80278h (spell, level, a near pointer to the most) called by the area routine at 7E7A0h
  (stored at 7E7A6h "mov [bp-14h],ax", the most [BP-16h]; SL's 754ECh) and the one-creature routine at 7F721h (7F727h "mov [bp-6],ax", the most [BP-8]; SL's
  761A9h).
- **The sequel's spells for the kits** (RESOURCE.GFF's names): wizard spells 0 to 72h, priest 73h to EAh. Cure Light Wounds 117, Cause Light 118, Cause Disease
  149, Blood Flow 166, Cure Serious 170, Cause Serious 171, Poison 179, Cure Critical 194, Cause Critical 195, Slay Living 204, Heal 210, Harm 211, Waters of
  Life 215.
  - **The sphere byte 20h** (the druids') is the sphere of the cosmos: Abjure, Cloak of Bravery and of Fear, Cure Serious and Critical Wounds and their Causes,
    Free Action, Neutralize Poison, Poison, Protection from Evil 10', Dispel Evil, Rainbow, Raise Dead, Slay Living, Blade Barrier, Heal, Harm, Wall of Thorns,
    Confusion, Creeping Doom, Restore, Energy Drain, the three Symbols, Rift.
  - **DSCLOG2's counters** `kc_levels`, `kc_cures`, `kc_causes`, `kc_cosmos`, `kc_barred` and `kc_cells` (the header's +2064 on): `ravlevel.py counts kc_levels
    ...`.
- **Death Spell's slaying** has a routine of its own, 628h:D9h (86D9Fh, called at 7E75Bh where the cast's routine tests `cmp di,47h`): a 4d20 of hit dice spent
  by tiers (under 2, 5, 7, 9 HD), each victim given 598h:7Fh's damage of 10,000 ("push dword 2710FFFFh" at 86EC7h). The immunity routine's answer and the effect
  routine F's damage (598h:6Bh, called after for each creature in the area) don't stop it.
- **The sound routine** B8h:0A22h is resident (load + 1C5Fh, file 22212h), a far call with the sound byte at [BP+6]; the flags DS:13F7h and 1435h say sound is
  on. The touch spells' cast sounds are their records' +0Fh: Chill Touch and Shocking Grasp FFh (none) in the sequel, Vampiric Touch 6Eh (SL's 4Eh, 51h, 6Eh).

## Psionics

- **A psionic power for a test**: `ravkits.py power MEMBER POWER` gives one and 200 PSP. The sequel's powers are spells EBh to 10Ch (RESOURCE.GFF's names:
  Psionic Blast is power 31, spell 266; Absorb Disease power 9, spell 244), and each member's byte for each is at selector 370h (the load + 3E71h):9CDh + member
  x 22h + power, 02h a power known.
  - **On USE** the class button (150,171) turns to PSIONIC, the discipline button (195,171) goes round Metabolic and Telepath (Telepath's second icon, 192,59,
    is Psionic Blast; Metabolic's third, 212,60, Absorb Disease). A use costs 10 PSP, a failed power check 5.
  - **Every icon is crossed out** for a member hit this round, or with a foe beside the user (CAN'T START THAT PSIONIC). The USE panel reads the PSP when it
    opens.
- **Aiming a power at a party member**: [the side byte's trick](RESEARCH-RAVAGER.md#its-spells), for both members when two stand on one spot (0 and 1 start
  together, 2 and 3 together): `logs/files/2026-11-25-ravager-blast-log-side.py`. To have the target fail its save, make its sheet's five saves (+30h) 30
  (`logs/files/2026-11-25-ravager-blast-log-saves.py`). The members' objects at (x, y) are hit by a click at about (x + 11, y + 11).
- **Psionic Blast** ([log](logs/2026-11-25-ravager-blast-log.md)): the effect routine's case is at 6660Ah (SL's 796CBh, the same code: the loss, hit points less
  a fifth of the most, in `[bp-16h]`, DI the target). It jumps to a tail shared with other cases (656FAh: the damage, then "or byte [bx],1"), so DSCLOG2's
  BLAST_LOSS (site 79) takes the loss at "mov [bp-16h],dx" (6662Dh). The damage routine's death test is SL's at other addresses (5CC51h, 5CC54h; the Out Cold
  case at 5CC96h reads only DX and BX), so BLAST_KO (site 80) makes AX DX + 1 there. The sequel's dead status is 7 (SL's 5).
- **Kit PSP costs and hit dice** ([log](logs/2026-11-26-ravager-kit-psp-hd.md)): the power routines are Shattered Lands' code at 615xxh to 61Fxxh with the
  powers' table at 3D0h:7E0h, **3 bytes a power** (+1 the cost, +2 the upkeep; SL's 8), BX the power x 3. The powers are Shattered Lands' 34 in its order
  (Enhanced Strength 0Fh, Domination 14h and 15h).
  - The USE screen's hover ("PSIONIC BLAST 18 10") reads the table (97135h), so it shows the plain cost whatever the kit.
  - **A member's PSP** is the creature's +2; `ravkits.py`'s 200 is held to the sheet's most (+0Ch) at a round's start. A failed power check costs half, with
    "Message: psionic power check fails" in the dice log.
  - **The level up's hit points** (94F60h: `[BP+8]` the class, `[BP-4]` the sheet) read the group's die at 95014h and its gain past the dice at 95000h. To see a
    level up's most PSP whole, make the sheet's +0Ch 1 first: the game writes it only when more.
- **The hit's mark** ([log](logs/2026-11-26-ravager-kit-psp-hd.md)) is a byte a creature at 308h:0B2h (the helper's `hr_seg` holds the segment the last hit
  used), cleared at a round's start. A member hit before its turn in the round has its spells and powers crossed out on USE. To have a member hit first, make
  its DEX 3 (creature +1Ah, sheet +16h; a test edit): it acts last. A kit byte changed between turns takes at once (a control in the same fight).

## Levels, ages and the DUAL window

- **A level up for a test** ([log](logs/2026-11-21-ravager-int-levelup.md)): in `ravhold.sh`'s fight lower a class's level (the sheet's +1Eh + the class's
  place) **and** its best level reached (+39h + the place). The game gives a new level's extras (a preserver's CHOOSE A SPELL) only for a level above +39h.
  Ar'Anda (member 0: preserver 6, psionicist 6, thief 7; 40,000 XP) made a 5th-level preserver levels up when the fight's XP comes, after its "Each party member
  receives 10000" box is clicked (`ravclick.py 160 100`).
  - Ar'Anda's INT is the creature's +1Ch **and** the sheet's +18h (the creature's is written again from the sheet after a fight).
  - A level up with no dice log attached is the game's own: the control.
- **The weapon window at a level up** ([log](logs/2026-11-26-ravager-high-levels.md)): DSCLOG2's LV_WEAPONS (site 150) opens it after the level up's other
  windows when a member has fewer specialisations than `lv_due` (a gladiator 2, 3, 4, then one more every 4 levels past 9th; a fighter a second at 13th).
  - **To set it up**: a member with `ravlevel.py set`, its specialisations with `logs/files/2026-11-26-ravager-high-levels-specs.py MEMBER KIND,...` (the packed
    form and the age roll kept; the 5th to 8th in +45h to +47h), then win the fight. The sequel's own party has none, so any of their level ups asks too.
  - **Its slots** are from (75,37), 35 apart, rows at y 37, 70, 100 and 133. Grab the screen between box clicks at (160,100), for one can land on a slot. The
    Effects screen pages the lines with MORE (180,146).
- **XP, THAC0 and slots** ([log](logs/2026-11-22-ravager-class-tables.md)): a sheet's XP is its +0 dword. The class needs the XP table's entry at the index **of
  its level** (an 11th-level cleric needs entry 11, 900,000, the 12th level's), and the level up caps the XP at the entry 3 above. A combatant's THAC0 is the
  creature's +16h, worked out only at a level up. The slots left are the game's bytes at DS:4469h + level (wizard) and DS:4474h + level (priest), a member 22h
  on. A rest at the Roost's ring sets them from the slot routine.
- **The Roost's ring**: the look pointer, two right clicks from the arrow, talks to Reyhan and rests at the ring. After Reyhan's "Goodbye." and Space one more
  right click gives the arrow. The second doorway's steps were at game (253, 90), then (253, 118) to step through, the ring at (267, 121) or (267, 110) after Up
  six times: the view differs from run to run, so look at a grab first.
- **Regeneration** ([log](logs/2026-11-22-ravager-con.md)) runs outside a fight once the clock is 300 s past DS:19B8h (a dword): put that back 3600 s and it
  runs at once (a member needs CON 20 or more).
- **A save that takes CON's adjustment** is the paralysis, poison and death save (kind 1): Stinking Cloud's (spell 22, `ravknow.py 22`, USE level 2, the third
  icon at 213, 60), not Hold Person's (the spell save). To make a foe a dwarf, its sheet's +12h 2 (the kind's sheet, shared).
- **Ages** ([log](logs/2026-11-22-ravager-ages.md)): the age is at the sheet's +41h, the only byte no instruction touches. The game clock is a scale byte at
  DS:9C0Ah and the dword through the far pointer at DS:9C0Ch (seconds x scale). It stands still during a turn and runs with the fight's rounds. Ar'Anda's Haste
  (USE, LEVEL 3, the middle icon at 196, 60) aims on the map, for it is an area spell. With class restrictions on Ar'Anda can't cast it (rules 4804h for a
  test).
- **The DUAL window** ([log](logs/2026-11-22-ravager-dual-class.md)): the inventory (I), a right click on a portrait (game 30, 69 for the second member) gives
  EDIT NAME / DROP / DUAL (CANCEL when it isn't offered), DUAL at (70, 98), the window's EXIT at (219, 146). On View Character ((70, 56), (120, 56), (70, 117),
  (120, 117)) the menu's third line is at (165, 81).
  - Only a human (sheet +12h 1) gets it. A dead member (creature +14h 7) can be made Okay with +14h 1 and some hit points.
  - Its class buttons: FIGHTER (189, 87), the others about 9 apart down the list.
  - **The new class is put first** ([log](logs/2026-11-22-ravager-class-restrictions.md)): Terrannus (cleric 7) as a fighter has classes 9, 2, levels 1, 7 and
    class bits (+10h) the fighter's alone.

## The creation screen and the starting party

- **The creation screen by hand** (game coordinates, ravclick.py): the die (145,92), CON (40,154), DONE (270,182); after DONE a psionicist's powers window (the
  first icon greyed: 138,59 five times); the roster's exit (267,170); START GAME on the title (158,74). Without the dice log attached the screen has no AGE or
  SUM: `ravcreation.py 1` attaches it and sets them.
- **A kit's hit points and PSP at creation** ([log](logs/2026-11-26-ravager-kit-psp-hd.md), step 4): the creation rolls' overlay is stub segment 5C0h.
  - **Its 66h is the hit points' routine** (6D1EDh). It copies the sheet being made to the member's party sheet with 6E6D8h, rolls each level there by the level
    up's routine 690h:20h, and copies it back with 6EE5Eh, which leaves a taken-back kit, KIT_OPEN, none. **Its 6Bh is the PSP routine** (6D75Dh, all its own
    code).
  - **The numbers**: the least and most hit points are DS:42D8h and 42D6h, the places DS:1224h (hit points) and 122Ch (PSP), x then y, their backdrop words at
    368h:70h/84h and 72h/86h, the backdrop routine the root's 0C8h:3B30h, the numbers drawn by the panel's stub 5B8h's 3Eh and 43h.
  - **A creation sheet's class** is 1 to 8 (5 preserver, 6 psionicist); the copy to the party sheet makes it 1 to 17.
  - **What to expect**: a 7th-level human preserver with CON 18 has 21 to 42, a Battle Mage 21 to 56, an Arcanist 21 to 35. A click on CON moves the range.
    `ravkits.py page` prints them.
- **The creation screen's ability roll** is at 6C504h (SL's 6490Dh): four 4d4 (`push 4 / push 4 / call 0B0h:391Dh`), each + DS:42DAh (the race's adjustment + 4:
  the races' table at the load + 3E4Fh:120h, SL's 38D4h:14Dh, the same 96 bytes), the best kept, raised to DS:42D4h (the classes' least: the game's own rule, a
  prime requisite 17). DSCLOG2's RL_TRY (site 81) at "add ax,[42DAh]" (6C585h). About 147 4d4 a press of the die as it tumbles.
- **The starting gear's routine (6EF49h) is an if/else chain** on the sheet's class flags (+10h of the 42h record in that routine's read): a thri-kreen (race 8)
  first, then fighter 20h, druid 10h, gladiator 40h, ranger 200h, cleric 0Fh, thief 400h, psionicist 100h, preserver 80h, else entries 7-8. A multiclass gets
  one class's set only.
- **The sequel's own party's gear at START GAME**: only Terrannus starts with a shield in the right hand (slot 3), as `ravitems.py 0` to `3` in Tyr shows before
  any pass. Shattered Lands' own party (`carried.py NAME` after START GAME) has every weapon in the right hand.
- **A roster longer than the ADD list's 10 rows** for a test: [the list](RESEARCH-RAVAGER-RECORDS.md#the-transfer) offers the CHARSAVE places whose CACT word
  isn't 0. The install has CHAR 29 to 43 and 50 to 53, with only 36 to 39 on, so give CACT 29 to 35 ids (8021h up) in a throwaway copy. The list's down arrow is
  (221,148), its last row (120,144), DELETE (245,164), YES (145,93).

## The sequel's save modifiers and THAC0 line in the dice log

From [this log](logs/2026-11-25-ravager-save-mods.md) where no other is named.

- **The saving throw's frame** (66D26h): the target's creature record's far pointer is at `[bp-0Ah]`:`[bp-8]` (SL's `[bp-1Eh]`), set before the d20 (66E33h,
  `push dword 140001h` to the dice routine 0B0h:391Dh). The number needed is `[bp-1]`, the save `[bp-6]`, the spell `[bp+0Ah]` as SL's. A natural 1 leaves
  before the save probe. The modifiers come from 628h:A7h (AL) and the spell record's +1Fh bits 1 to 4.
- **The save modifiers' routine** (628h:A7h, 83606h): [bp+6] the target, [bp+8] the caster, [bp+0Ah] and [bp+0Eh] their effect bit sets (608h:25h, 7FE93h:
  effect N at bit N%8 of byte N/8, only for combatants below 30h), [bp+12h] the save, [bp+14h] the spell, [bp+16h] the level. In order:

  | What | Modifier |
  |---|---|
  | Life Drained (59) | -2 x its +8 byte |
  | Spells 32, 58, 69 and 93 | Protected vs Weather (80) +6, Vulnerable (107) -20 |
  | Entranced (33) against spells 2, 39, 94, 131 and 255 | -3 |
  | Bound By Thorns (16) against spell 188 | -4 |
  | Heat Exhaustion (44); effect 88 | -2; -1 |
  | Spirit Armored (94) unless the save is 1 | +3 |
  | Barkskin (6); Blessed (9) | +1 each |
  | Protected vs Evil (75) when the caster's sheet +14h is 3, 6 or 9 | +2 |
  | The spell's kinds | 80h with 78 +4; 4 with 73 +3; 2 with 77 +4 |
  | Prayer (72) | +1 from one's own side, else -1 |
  | A caster below 30h who can't see the target (Blind 10; Invisible 53 without Detect Invisible 25; 54 against an undead caster), the spell at one creature | +4 |
  | Brave (18) against fear (category 100h) | +4 |
  | Druids (classes 5 to 8) against kinds 82h | +2 |
  | A psionicist (98h:C1h class 12) against category 6 | +2 |
  | Category 40h; 1Eh | less the DEX AC table (DS:866h); the WIS table (DS:89Ah) |
  | Save 1 | a dwarf's or halfling's CON x 2/7 and the CON table (DS:880h) |

  - **At one creature** means the size of the spell's area at level 1 (680h:20h, in quarter feet: Bless 200, Fireball 80; 8 for a spell at one) is 8 or less, as
    in Shattered Lands.
  - Chaos, Cloudkill, Dismissal and Scare (-100, +100, levels) are the save line's own cases.
  - `RavGameData.save_modifiers` models it, with DSCLOG2's PROT_SAVE (rings 45, cloak 103 without metal armour or a shield, robe 127), KIT_SAVE, BLUR_SAVE and
    FSHIELD_SAVE.
- **The save routine** (954D2h, sheet +31h to +35h the five numbers needed) runs on the creation screen too (the die, a click on CON) and at every level up. Its
  site SAVE_BASE (116, 955DFh) reads DSCLOG2's bands. The stock game (`ravager narrow` on a copy, a plain `ravstart.sh`) is the control for any number a sheet
  holds.
  - A dwarf or halfling warrior's CON bonus could take a high level's save under 0, stored as a byte (254): SAVE_BASE gives 2 at least.
- **The saves at a load** (`savemend.py`, both games): the game's routine as Python, checked against the numbers the game put in eight real sheets.
- **Negative Plane Protection's save** (84DD2h) is reached only when the caster's sheet +12h is 9 (undead), the spell's flags byte has 80h and the call's flags
  word 100h: a party member made race 9 loses an elf's kit (NO SPELLS IN ARMOUR), and Life Drain out of a fight on a party member is INVALID TARGET. The
  emulated test holds it.
- **The sequel's spell table has 320 records** (Psionic Blast 266), past the 255 where Shattered Lands' `spell_record` stops: `RavGameData` reads them all.
- **The attack set-up's locals** (5C5E1h; si the attacker, di the target): [BP-1Eh] the THAC0 (SL's [BP-20h]), [BP-8] the weapon's bonus (its plus, 0 under Anti
  Magic Shell, effect 4; the material, 98h:3B1h; two weapons, 5DE34h; difficulty-1 from DS:143Ah for combatants 4 and up), bytes [BP-19h] from behind and
  [BP-21h] backstab, [BP-20h] the natural attacks, [BP-16h] weapons ready. `ravdice.py` with `RAV_FRAMES=1` prints them after each THAC0 line.
- **The to-hit routine** (628h:66h, 8599Eh; [bp+6] the target, di the attacker):

  | What | To hit |
  |---|---|
  | The target's Life Drained | -2 x |
  | Blessed (9); Weapon Grafted (106) | +1 each |
  | Cursed (22) | -1 |
  | Slowed (91) | -4 |
  | Impeded (50); Heat Exhaustion (44) | -2 each |
  | Berserk (102), at level L in class 11 | (L-1) - (L-1)/3 |
  | Extra HP (34) from Soothe (187), in melee | -2 |
  | The target's Blurry (13) | -2 |
  | A halfling with a missile (range above 1Ch, type flags 10h, or 2 without 8) | +1 |

  Prayer (72) counts too, STR (98h:2C0h) in melee and DEX (98h:2D9h) for missiles. DSCLOG2's STINK_SWING adds a Nauseated (12) attacker's -2 after it.
- **The cahulaks and the kits**: the cahulaks' branch of DSCLOG2's PROBE_TWO sets `two_base` -2 and calls `kit_two` (a Ghetto Fighter 2 better, a Twin-blade or
  Battle Dancer in light armour none), as DSCLOG does.
- **Cahulak users** in the sequel's data (OBJEX RDFF): 153 Weaponer, 203 a Draxan, 320 Salesperson, 438 Tantris, 514 and 516 Gladiators, placed in Limbo
  (RGN0FF) and Gladiator2 in the Pyramid (RGN034); none in the Tyr ambush. For a test, make a member's weapon type 24
  (`logs/files/2026-11-25-ravager-save-mods-type.py ITEM 24`) and lower its DEX (`...-ability.py CREATURE 1 12`): a creature's ability edit goes back to the
  sheet's at the round's turn.
- **Known gap**: a Battle Dancer's first swing in the round the dance starts falls back to "in bonuses", for the game's THAC0 lacks the dance's +1 the log
  already counts.

## Creatures and items for a test

- **A creature's resistance class for a test**: its record's +0Fh (the creature records at the far DS:19C9h, 31h bytes each, the name at +21h), e.g. the
  ambush's Draxans given 17 (the intellect devourers' class, DV_HIT) to play a creature found late in the game.
- **A creature as a devourer for a test**: its name (+21h) made "Int.Devourer" (DSCLOG2's DV_IS goes by it): `logs/files/2026-11-28-devourer-name.py`.
- **The Draxans' hit points for a test** ([log](logs/2026-11-25-ravager-blast-saves-join.md)): the dice log's numbers (Draxan#21 to 27) are combatant numbers,
  not creature indices: `ravkits.py hp 21` writes creature 21 (not a Draxan) and the sheet's +8, which three Draxans share as their most. Write the hit points
  at +0 of the creature records whose +15h is 7 (indices 25, 26, 29 and 31 in the ambush).
- **Tyr's thieves** ([log](logs/2026-11-26-ravager-kit-psp-hd.md)): `ravgo.py y 1224 x 1839` from `ravager-after-ambush`, then 2 and Space; `ravfight.py fight`
  there often gets "NO PATH FROM HERE": click the foe yourself (the walk arrow over a foe shows its to-hit, "7+ (70%)").
- **The facing byte** a missile's rear check reads is at (load+3C4Fh)*16+5Eh **+ the creature number** (`entry(n)[1]`), not the combatant number: a write by
  combatant does nothing. 255 is none yet, 0 north, then clockwise (hitchance.WAYS). "Rear" is the way from target to attacker equal to (facing+4)%8. The game
  sets it at 5C929h to 5C99Ah.
- **The combatants' table** ((load + 3F49h):C33h, 3 bytes: kind, word index; creatures at [DS:19C9h], 31h bytes): a killed creature leaves it at once, often
  before the dice log's next look saw its last fall. Its record keeps its name, which is how hp_changes still finds it.
- **An equip test** ([log](logs/2026-11-22-ravager-class-restrictions.md)): the inventory on the member, the chest armour (game 173, 80) to the backpack (195, 35)
  and back, the shield at (65, 90). The item's worn slot (+13h) says how it went (9 the chest, 255 still on the pointer).
  - **To test the Loader's rule alone**, edit a member's classes and race (sheet +1Bh, +12h) and leave the class bits (+10h), so that the game's own test
    passes.
  - **A bow** goes in the slot at the top left (65, 50), which the game lights when the bow is picked up (in a hand: "ILLEGAL PLACEMENT").
  - **A priest's weapons**: Shattered Lands' rule counts every class's sphere (a human's earlier class too), so an air ranger's sphere lets a cleric use a bow.
    Test a ranger's bow with an earth ranger (class 14).
- **The bar under the inventory** (game y 185 to 188; hovering names each): VIEW CHARACTER 170, VIEW INVENTORY 197, CAST SPELL/USE PSIONIC 218, CURRENT SPELL
  EFFECTS 242, GAME MENU 267, RETURN TO GAME 302. On USE and EFFECTS the same row, with EFFECTS at (120,171). The portraits are at (22,25), (22,71), (22,117)
  and (22,165) on the inventory, (70,57), (120,57), (70,115) and (120,115) on USE and EFFECTS.
- **Swap a weapon in the inventory, not in memory**: the game works out the attack as the item is put in the hand.
- **An item's picture for a test** ([log](logs/2026-11-28-ravager-item-icons.md)): `ravshop.py entity ITEM OBJ` makes an item record show object OBJ (a test
  edit, never saved). The inventory keeps a picture once drawn, so edit before the member's inventory is first shown (reload, edit, then I).
- **A scroll for a test**: copy a real scroll's item record (in the after-ambush save, item 58: entity -7939h, type 77, a wizard scroll) over a party member's
  carried item (+0 the entity, +0Ah the type, +14h the name), its power (+10h) the spell + 1; on the inventory screen right-click the item, then click the
  spell's icon at the box's right (`ravclick.py X Y right`; xdotool alone doesn't move the game's pointer). The party's items are the first item records
  (Ar'anda's 1-3 there).
- **A new object number has a picture number too** ([log](logs/2026-12-24-wake-crossing-study.md)): 30100 is free in OBJEX.GFF but is a figure's BMP in
  RESOURCE.GFF, so an item given it shows a person. Check both files.
- **Ability scores** (0628h:0039h, file 8527Bh, module 83400h): an item power 140h to 147h counts only when 568h:7Fh's top place is 10h (worn; the pack's is 4).
  It is called by the ready 77C5Ah and unready 77D07h, the effect end and remove, and spell handlers. The unready recomputes while the item still counts, so one
  taken off to the pack keeps its score until the next recompute.
  - **The powers** ([log](logs/2026-11-28-ravager-item-powers.md)), the switch at 802B6h (table CS:2376h):

    | Power | What | By the item's +0Eh word |
    |---|---|---|
    | 140h to 145h | STR, DEX, CON, INT, WIS, CHA | under 10h added, 10h to 1Fh the least, 20h and up taken off (v - 1Fh) |
    | 146h | nothing there: Psionic Restore, used (the powerstone, the lemon). 94A56h sets the creature's +2 to the sheet's +0Ch | the charges |
    | 147h | movement (the creature's +13h, from the sheet's +22h) | as above, but Promere's Armor's objects 802 (chest) 3 less, 803 (legs) and 804 (arms) 2 less |

  - **A weapon in a hand doesn't count** in the game. The Loader's `held_scores` (8548Fh) counts the hands (11h) too, as Shattered Lands does.
  - Never edit an item while it is on the pointer: it was lost.
- **`ravthief.py --helper` and hear noise**: for Terrannus the routine leaves early for hear noise (8C6C1h, after its test at 8C802h), the rule's site never
  reached, and the emulator then runs on past the routine's return: its number for that skill is no reading (94 here). Check the trace for an INT F5h before
  trusting a skill's line.
- **The redrawn figures**: [the project's handoff](logs/2026-11-22-ravager-figure-project.md) indexes the 18-figure review build and its comparisons.

## Shops and spellbooks

- **The shop** ([log](logs/2026-11-25-ravager-shops-scrolls.md)) is Shattered Lands' at 90xxxh. Its list of the merchant's items, 10 bytes an entry, is at the
  far DS:619Dh, built by C8h:2196h from the merchant's thing DS:1A30h (SL's 179Ch). The thing on the pointer is DS:1A32h (523 as SL's 179Eh), its slot DS:1A34h.
  - **The price** is the item's +6 word as in Shattered Lands, then the sequel's own markups: 370h:36h buying (914A5h) and 370h:34h selling (915B8h), 0 at
    Notaku's.
  - **The reads**: 90E2Ah the price shown, 90AA7h the price charged (times the count for a stack, 2E8h:357h the money), 9036Ch the list's greying, 90F4Dh what
    the shop offers ("I'll give you %lu$"), 91043h the free of the sold item's thing.
  - Items in the merchant's list carry backpack cells 14 and up till the shop opens, and numbers 1, 2, 3 and on after.
- **A shop in Tyr** ([log](logs/2026-11-25-ravager-shops-scrolls.md)): [Notaku's stall](RESEARCH-RAVAGER-RECORDS.md#its-inventory-items-and-shops) in Shadow
  Square (map object 33 at world 312, 904). "Show me your goods." is the fourth reply after declining his job. He sells magic items, a one-use scroll of Shield
  at 300 among them. MORE (254,164) pages the list and draws it again (twice for the first page), TAKE IT is at (120,92) or (145,92) as the box falls.
  `ravshop.py` reads the shop and edits CHA, INT, scrolls and known spells.
- **Who sells, and the spellbooks** ([log](logs/2026-11-26-ravager-spell-books.md)): GPL op 24h (36) opens a shop on the merchant its argument names (`('n',
  -153)` the weaponer, or the talker): scripts 43, 53, 54, 143, 144, 148, 153 (Notaku), 155, 157, 158 (the ranged stall 323) and 221 (the weaponer).
  - **Of the sellers only Notaku has spellbooks** (OBJEX.GFF: 31402, 31023). Other wizards' books are carried (Melantha 51, Fermin 160, Kalaobuta 290, Solurnis
    436, Raenika 496, a Crypt body 3088).
  - **The wizard spellbooks** are 31002 to 31061 by level (3000 a level, all one picture: their OJFF's icon, BMP 1969; name 4, "Spellbook"). 31190 to 31199 are
    free.
- **A merchant with more than 12 pack items** (Notaku with the books: 14): the game gives cells 14-25 and 255 to the rest, and the shop lists all 14 (three
  pages).
- **A spellbook can't be read in the shop's screen**: the box's icon clicked closes the box, and nothing is learnt. Leave the shop and open the inventory. Money
  for a test: `logs/files/2026-11-26-ravager-spell-books-money.py N` (the dword at (load + 3C13h):357h).

## Talks, scripts and locks

- **The dialogue window** ([log](logs/2026-11-25-ravager-loader-tabs.md)): its input is 87BA0h (SL's 7CE83h, the same code with a check more; the dialogue stub
  476Ch's entry 25h): (kind, far text, word), with SL's kinds: 0 a reply, its number in the word; 1 a portrait; 2 text, word 115; 3 the replies shown. "END"
  comes on each page, "CLOSE" once the last is clicked away.
  - **Addresses**: the replies' copies at DS:6356h + n x 33h, the row clicked DS:25BAh (FFh till then), the scroll DS:6321h (SL's 5537h, 1F0Ah, 5502h). The
    thing a script was started on is at (load + 3C13h):365h (SL's 3781h).
  - **DSCLOG2's TEXT** (sites 93, 94) copies it and the message box into its text buffer, and `ravtext.py` prints the last records.
  - **Somebody to talk to**: Uhubito, [his route from the save's start](logs/2026-12-16-loader-tab-trim.md).
- **The scripts' numbers and flags** ([log](logs/2026-11-28-ravager-quests.md)): the global numbers' pointer (SL's DS:1356h) is DS:15F6h (the 200 words of SAVE
  chunk 31), the flags' (SL's 1352h) DS:15F2h (the 101 bytes of SAVE chunk 30), ravlog's FLAGS_PTR. The journal keeps its head in numbers 198 and 199, as in
  Shattered Lands.
  - All 350 scripts decode. The reward routines are script 27's at 112 (each party member) and 148 (one person), the amount in number 3 (SL's 74, 135, 171 and
    16). Script 27 at 228 to 353 clears the regions' scratch numbers and flags, as SL's 74 at 251 does.
- **The message box** (560h:2Ah at 59A0Bh; its stub's entry 5DBh in the overlay at file 59430h) opens window 2905h (5B0h:48h, kept at 300h:7), writes the text,
  waits `[26B7h]` x 100 ms with the game's delay (0:12FAh, Borland's, on the PIT) and closes it. In the game it is never seen: the windows are drawn only as a
  new picture is shown (3328h:0B4Ch, from the main loop; 0B0h:2A81h with 1 marks one due and shows it), and the delay is over at once. DSCLOG2's MSG_SHOWN does
  both (the picture, then the time on the BIOS clock).
- **A script anywhere, for a test** (never saved): the triggers are 13-byte records at far DS:40C0h (+0 the place, +2 the script, +4 the object), their lists'
  heads at (load + 3C10h) +0Fh talk, +11h attack, +13h look, +15h use, +17h use with, +0Bh in a record the next. Point every talk trigger of the region at
  (place, script) and talk to anyone (the look pointer, two right-clicks, on a person): the script runs. Put them back after.
- **The open-locks checks** (DO_ACTION 3; `gpl.checks` on the sequel's GPLDATA.GFF finds 37 thief-skill checks: open locks 4, find and remove traps 14, hear
  noise 6, move silently 4, pick pockets 4, climb walls 3, hide in shadows 2). None of the four is near Tyr:
  - GPL 9 at 4378: the Pyramid's grate under the Garden ("finds a trap concealed in the grate!").
  - GPL 40 at 6218: Magnolia's chain, Humbleton Forest.
  - GPL 89 at 7826: the mind flayers' chest (MAS 58's use trigger, place 7120, object -5102).
  - GPL 264 at 1154: the Generoe acolyte's cage, with a jammed-picks lock-out of its own.

## The program's layout

- **Overlay stubs**: a far call to a selector below 600h is an overlay stub; its target is the stub block's (selector / 8 in the segment table at the FBOV
  header's exeinfo) descriptor's payload + the area (as `build_image.py` reads them) plus the stub's entry word (stub + 2, the stub at block + 20h + 5n).
- **The map up**: DS:0DABh is 1 on the map (SL's 0BC9h, which in the sequel holds 0A2Eh): the combat log's panel is drawn only while it is (DiceLog._map_up
  through quicksave.SCREEN_IS).
- **Anything DSCLOG2 reaches through TAIL_SEG (or TAIL_FS) must be in `section tail` or `tailz`**: bands left in the segment made every save come out as the
  tail's bytes (81/2/235/0/208). `tests/test_tail_reads.py` holds that rule for both helpers.
