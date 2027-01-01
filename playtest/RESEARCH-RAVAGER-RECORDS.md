# Research recipes: Wake of the Ravager's records, transfer, kits, saves and gear

Part of the playtest guide's [research recipes](RESEARCH.md) (read the startup procedure of [PLAYTESTING.md](PLAYTESTING.md#startup-procedure) before any
in-game test). Tools: [TOOLS.md](TOOLS.md). How the sequel keeps its characters, items and saves, what the Loader's ports of the kits, the saves and the gear
hook, and how to test each. Setting up and driving the sequel: [RESEARCH-RAVAGER.md](RESEARCH-RAVAGER.md).

Addresses like 6A782h are places in the sequel's DSUN.EXE, and DS:19C5h in its data segment. "SL's" gives Shattered Lands' address for the same thing. A site is
a place where the Loader's patch calls DSCLOG2.

## The transfer

- **Its transfer program, CHARTRAN.EXE** ([the study](../reports/wake-of-the-ravager.md)): `sh chartran.sh SAVE.SAV OUTDIR DEBUG` runs it in a headless DOSBox
  of its own in 15 seconds, with no Loader and no lock. `C:\DSUN` holds the save as SAVE01.SAV, `C:\RAVAGER` CHARTRAN, `ITEMS.BIN`, `OBJEX.GFF` and the
  install's roster from `__support/save`. The script types Enter (the paths screen) and A (the one save), and leaves the roster in
  `OUTDIR/C/RAVAGER/CHARSAVE.GFF` and the screen in `OUT.TXT`.
  - **`DEBUG`** writes `DEBUG.DAT`: each item `OLD: -<SL object>, NEW: <WotR object>` and each spell or psionic aptitude it couldn't carry. 900 is a money bag,
    for anything not in `ITEMS.BIN`'s 234 pairs of words, so for every mod item.
  - **The party goes into free `CHAR` slots** (32 to 35 of the install's roster, their `CACT` set from 0 to the entity's number).
  - **A `CHAR` record** is the creature record at `+0Ah` (name `+2Bh`), then the sheet at `+45h`: Shattered Lands' sheet less `+0Eh`, `+0Fh`, `+14h` to `+17h`
    (the mod's weapon specialisations, lost) and `+3Ch`. Shattered Lands' `+43h` (the mod's kit byte) lands at `+3Dh` and `+45h` (the second sphere) at `+3Fh`.
- **The kit's and the second sphere's bytes are the high bytes of two sound numbers.** The sequel reads the words `+3Ch` (6012Ah) and `+3Eh` (89859h) whole, as
  the sounds of a member's turn in a fight, so a kit stopped the game ("Mel Fatal Error") about one fight in four. `ravager.PATCHES`' `sound_3c` and `sound_3e`
  make it read the low bytes alone. ravlog's layout reads the kit at `+3Dh` and the second sphere and new spells at `+3Fh`.
- **The Loader's transfer by hand** ([log](logs/2026-11-22-ravager-transfer-items.md)): `python -m dsloader.ravtransfer SAVE.SAV RAVFOLDER [SL_FOLDER
  DOS_FOLDER]` on a copy of `$WORK/rav`, its roster first reset from `__support/save/CHARSAVE.GFF`. With the two folders, the items the sequel lacks become the
  Loader's objects, kept in the dos folder's RAVITEMS.GFF. Then `RAV_LOADER=1 RAV_MENU=1 sh ravstart.sh COPY` and `ravdice.py` attached.
  - **The clicks** (`ravclick.py`'s 320x200): CREATE CHARACTERS (160,92); a slot right-clicked ((70,56), (120,56), (70,115), (120,115)), ADD 45 right and 14
    down of it; the ADD list's rows at y 45, 56, 67, 78 and on (x 130), its ADD button (252,47); the inventory icon (75,171); an item right-clicked for its box,
    the box's spell icon (287,83) right-clicked for the spell's summary.
  - **Starting**: Escape goes back to the title menu, and S there starts a new game with the party (the opening talk: "Lead on!" at (100,171)). A party of one
    loses the opening fight.
  - **The sequel's scrolls**: types 4Dh (wizard: One-use Scroll, 313xx, +0Eh 1; Spellbook, 310xx) and 4Eh (priest), the spell at +2 and +10h. Shattered Lands'
    wizard spell n is the sequel's spell_place(n) + 1, its priest scroll word w is w + 97.
- **The roster the ADD list offers** is CHAR 1 to 39 (the list's builder at 58475h, "full" at 6FB12h), a place listed while its CACT word isn't 0.
  - **The CACT** is the character's number, its creature's +6. EDIT NAME writes the character into the place with its number (6E4D6h), NEW takes the lowest free
    one from 8015h (6ED7Dh), and DELETE writes CACT 0 at once and keeps the CHAR.
  - **Shattered Lands' parties all have the same numbers** (8001h to 8004h or 82FDh to 8300h), so the Loader's transfer gives each member a free one from 82FCh
    down (`ravtransfer.NUMBERS`).
- **A transferred item in the sequel without a new game** ([log](logs/2026-12-21-grey-scale-plus.md)):
  1. Write the item into a scratch copy of a Shattered Lands save (SAVE 7's 15h records, written back with `icons.with_chunks`).
  2. Run `python -m dsloader.ravtransfer SAVE RAVCOPY SL_DIR DOSCOPY 0` on copies. The sequel's copy needs `__support/save`'s GFFs at its top: CHARSAVE.GFF is
     read there.
  3. Copy DOSCOPY's RAVITEMS.GFF into `obsidian-edition/dos/` and `ravload.sh` any sequel save. The Loader's OBJEX2 copy then has the made objects, 2xxxx.
  4. `ravsetitem.py ITEM OBJ:PLUS` onto a member's item.
- **What an item from Shattered Lands becomes** ([log](logs/2026-11-27-ravager-weapon-materials.md)):
  1. Write it into a party member's backpack item in a copy of a Shattered Lands save (`logs/files/2026-11-27-weapon-materials-save.py`). SAVE 7 has 15h bytes
     an item: +0 the object negated, +6 the value, +0Ah the type, +12h the name, +14h the plus. Keep +4 the next item, +8 the contents and +11h the slot.
  2. Transfer it into a copy of the sequel with the Loader's code and with the control's (a `git worktree` of origin).
  3. Compare the rosters' items offline (`logs/files/2026-11-27-weapon-materials-roster.py`: type, kind, material) before any play.
- **Item names past 256 show only with the dice log attached**, which writes DSCLOG2's ITEM_NAMES. Without it a box shows a blank name bar for the transfer's
  items, and "BONE" for a bone weapon's ([log](logs/2026-12-09-ravager-carried-names-and-armour.md)).
  - **On Dark Sun Recompiled** attach `ravdice.py` (or `widedice.py` with the wide sheets) with `$WORK/rav.pid` the program's pid, and click with
    `ravclick_recomp.py`.
  - A made item's type is in `dos/RAVITEMS.GFF`'s RDFF record (+0Ah); 9 is a keepsake's, worn nowhere. After a change to the names' places, move that file away
    and transfer again: its objects keep the name numbers they were made with.
- **Wake the pointer on a fresh title menu** ([log](logs/2026-12-21-grey-scale-transfer.md), with the ADD-and-inventory clicks for a transferred member): one
  `xdotool mousemove 510 405 click 1` on the window (640x480 at 192,184) before the first `ravclick.py`. Without it a first `ravclick.py 160 92 left` can be
  lost, or start a new game instead of CREATE CHARACTERS.
- **The party's money and the game's numbers in a new game** ([log](logs/2026-12-12-ravager-ceramics.md)): the live far pointers are in the money's segment (the
  load + 3C13h, selector 2E8h): 343h and 347h the numbers, 34Bh the flags, the money a dword at 357h. `logs/files/2026-12-12-ravager-money-numbers.py` reads
  them.
  - DS:15F2h and 15F6h (`ravlog`'s FLAGS_PTR, NUMBERS_PTR) are the save table's copies, written only at 70B95h. They stay 0 in a new game until it is saved or
    loaded.
  - On the title menu and CREATE CHARACTERS (the party ADDed) the numbers, the clock and Tyr's region are already there and the money is 0. START GAME makes it 5000.
  - The game's DELETE rewrites CHARSAVE.GFF and keeps chunk types it doesn't know (the transfer's CERA).
- **A control for a DSCLOG2 change**: git's build before (`git show HEAD:obsidian-edition/dos/DSCLOG2.EXE > obsidian-edition/dos/DSCLOG2.EXE`), the new one kept
  aside and put back after. `ravstart.sh`'s Loader way copies it.
- **An equip test on the roster's inventory** ([log](logs/2026-11-23-ravager-item-wield.md)): a click picks an item up, a click on a pack square or its slot
  puts it down. A refusal says CANNOT USE THIS ITEM and leaves it on the pointer.
- **The party's worn gear on the figures** ([log](logs/2026-11-29-ravager-worn-gear.md)): the dresser draws it once the dice log is attached (`ravdice.py` with
  `RAV_NO_SAVES=1`), within seconds, on the map and in a fight. To render a look offline, use `ravdress.Sources.from_files(SL, WOTR).pictures(obj, role, gear,
  armour)`, with gear from `ravdress.worn` between `ravlog.apply_layout()` and `restore_layout()` (the sequel's item fields), in RESOURCE.GFF's PAL 1000. The
  sequel's armour types 1-5 are SL's arm pieces, 30-34 its chest pieces and 62-66 its leg pieces (`ravdress.gear_types`).

## The 48h character sheet

The Loader's copy of the sequel has a character sheet six bytes longer than the game's, for the weapon specialisations.

- **What it holds** ([log](logs/2026-11-24-ravager-48h-sheet-play.md)): the sequel's sheet is 42h bytes (`ravager.GAME_SHEET_SIZE`), the Loader's copy's 48h
  (`SHEET_SIZE`). +42h to +44h hold Shattered Lands' +14h to +16h as `game.packed_specs` packs them (the specialisations base 17, the roll, the flag bits). +45h
  to +47h are spare (0). The age stays at +41h.
- **The patches** (`ravager.PATCHES`' `sheet_*`, each checking its original bytes):
  - `sheet_stride_*`: every `imul r,r,42h` before a load of the sheets' pointer (386 of them), a one-byte change each.
  - `sheet_party_loop` (`add di,42h`, 1C57Bh in the image) and `sheet_table` (6DE4Dh, 17 x 48h).
  - `sheet_record_size` (6DD62h), the record-size table 6D0h:6169h + 2 x (kind - 1), which the record writer 1F6BDh and the generic accessors use.
  - `sheet_record_load` (6B17Ch `push 42h`), the copy of a sheet record's data into its slot: an ADD from the roster, a map's monsters from OBJEX's RDFF.
  - `sheet_save_size`, SAVE 6's dword in the table at 378h:0 (file 44594h).
  - `sheet_new_tail`, DSCLOG2's `NEW_SHEET` (site 50), for the template below.
- **Kept at 42h**: the creation screen's template (360h:29h) has the creature's at 360h:6Bh right after it, so its copies 6950Bh, 69560h and 69C67h stay as they
  were. An edit leaves +42h to +47h alone. A new character's six would be the slot's last owner's, so `NEW_SHEET` clears them after 69560h's copy.
- **The files**: kind-3 records are always sheets in the sequel's OBJEX.GFF (352, RDFF) and CHARSAVE.GFF (19, CHAR), and no other file has any.
  - `objects_fixed` widens OBJEX2's (`wide_sheets`). `ravager.widen_files(game_dir)` widens CHARSAVE.GFF, DARKRUN.GFF, DARKSAVE.GFF and SAVEnn.SAV, at the
    Loader's launch and in `ravstart.sh` with RAV_LOADER: sheet records 42h to 48h, SAVE 6 462h to 4C8h (17 sheets), each by length, the file copied first to
    NAME.42H.
  - `python -m dsloader.ravager narrow FOLDER` does the reverse (NAME.48H backups), for the game started by itself. The game writes DARKRUN.GFF as it plays,
    with the region's sheets in it, so `narrow` changes it too.
- **The tests** are `tests/test_ravsheet.py`'s: each patch shape run, the patched program scanned for a 42h left over, NEW_SHEET run, and widening and narrowing
  there and back. After a change, play also: create a character (its +42h to +47h 0), ADD an old and a transferred one, save and load an old and a new save,
  level up, a fight, a talk.
- **Reading it in play**: the table is at far DS:19C5h in steps of 48h (`ravhold.sh`, `ravscare.sh` and `ravknow.py` take it so with RAV_LOADER). On CREATE
  CHARACTERS the creation sheet (far DS:1429h) is the table's slot 0 until NEW, then the template. The dice log reads the specialisations, rolls and ages
  through `ravlog.apply_layout()` (`game.spec_kinds`, `game.sheet_roll`, `aging.age_of`).
- **The TOC of a GFF file the Loader writes**: SSI's is the type table, then a word, the count of free holes, where its second dword says, then 8 bytes a hole.
  So the second dword must be the type table's end, and the TOC's length that place + 2 + 8 x the count (`test_free_list_count`). A writer that leaves the count
  out has the game's next roster write put its count on the last entry's length, and the file can't be read. Files written so before the fix keep one bad
  length, the last type's last entry: repair it by hand.

## Finding why the sequel quits

- **What the game says** ([log](logs/2026-11-25-ravager-illegal-op.md)): `RAV_STDOUT=1` on `ravstart.sh` sends the game's printing to `STDOUT.TXT` in the game
  folder ("Illegal Op (gpl=49)" was one message; the sound case prints nothing there). `RAV_MARK=1` writes `ENDED.TXT` when the program ends. `RAV_SOUND=1`
  keeps DOSBox's sound on (SDL's dummy device).
- **A probe where it dies**: `RAV_POKE=OFF=HEX` puts bytes in the patched program. At the illegal-op routine (2660Ch) or `exit` (55DFh) use
  `5031C08EC0268926F20426892EF60426C706F004EFBEEBFE`: SS:SP and BP to 0:4F2h, a flag to 0:4F0h, then a hang. A dump of the guest's memory when the flag comes
  gives the call chain by BP. The overlaid code is only in the dump, not at its file offsets.
  - **A probe must not cover a relocated word**, such as a far call's segment: DOSBox then says "Illegal GRP4".
  - **The fatal routine (file 3EFEFh) is no place for one**: it returns at once for trap 6Ah, and the sound loader reports that trap for every sound over its
    25000-byte buffer, so a probe there turns harmless warnings into hangs.
- **A patch's site can be a jump's target.** "Illegal Op (gpl=49)" in the Tyr ambush was the spell immunity routine's "immune" exit (7F362h in the image)
  jumping to the `pop di` that `spell_hit` (84AAFh) had made its site number. `tests/test_ravager.py`'s `JumpIntoSiteTests` scans for such jumps. Check a byte
  scan's calls and short jumps against a disassembly: most are data or the middle of an instruction.
- **DOSBox dying with no message at the opening talk** (the dice log's next read: "Input/output error"): a DSCLOG2 handler in the segment ended with a jump to a
  label of the tail. nasm assembles the tail's offset, and the game runs whatever is there. Bisect such a death with `RAV_SKIP=name` (one patch off a run).
  `tests/test_dsclog2_room.py` fails on any jump or call into another part.
- **Take every grab with `timeout`** ([log](logs/2026-11-23-ravager-girdles-amulet.md)): an `import -window` on a dead window never returns, and the display
  then stops answering (`timeout 10 xdpyinfo` fails) even with every DOSBox killed. Only a new Xvfb gets it back.

## Armour class, saves and items' spells

From [this log](logs/2026-11-23-ravager-protection.md) where no other is named.

- **The AC function** is at 5D520h. SI is the combatant (things at 388h:SI*3 + 0C33h, kind 2 a creature). [BP-4] is the AC, starting from the creature's +21h.
  [BP-6] is the other total (DEX, the Armor spell's call 628h:6Bh). [BP-7] is 0 when effect 4 is on, and then no plus counts.
- **Its worn list** is at [BP-324h], 10 bytes an entry. Each worn item counts only with its type's +0Bh bit 80h (the test at 5D61Ah), as its plus (+16h) plus
  its type's AC (+0Eh).
- **The save modifiers** are at 83606h. [BP+6] is the one saving, DI the modifier (higher is better), [BP+14h] the spell.
- **Slots and rings.** The item slots (+13h) are SL's: fingers 4 and 11, the back 12, the feet 13. The sequel's Ring is type 45, of no AC. Its own rings carry a
  spell power and plus 0.
- **The inventory panel's saves** are the sheet's in the game's own panel: a ring's save bonus shows only in a fight. With the dice log attached the panel shows
  [the Loader's](RESEARCH-RAVAGER-SCREENS.md#its-items-sheets-and-screens-in-the-program).
- **An item's spell in the sequel** ([log](logs/2026-11-23-ravager-on-hit.md)): the item's +10h word, the spell + 1 (its box's icon the +2 word, the same); a
  weapon's is cast on the one hit at level 6 (5D2CCh), and for a shot the ammunition's first (a word at 308h:[7]). To try one, write both words in memory on a
  held weapon or on arrows (the Draxans' are type 18, items 154, 148 and 142 in ravhold.sh's fight). SL and the sequel number spells apart: match them by name
  (`ravtransfer.spell_map`).
- **A worn item's spell** ([log](logs/2026-11-23-ravager-worn.md)): readied (77C1Ah, 5E8h:39h: the creature, the item) it is cast on the wearer if the spell is
  the self kind. Unreadied (77CDBh) it ends (628h:BBh, 864EDh: the wearer's effects of that spell), which only the Loader's `worn_spell_off` makes work. A
  roster member added on the ADD screen is readied by DSCLOG2's JOIN_READY.
- **To test the ADD screen with a powered item** ([log](logs/2026-11-23-ravager-worn.md)): a copy of `$WORK/rav` (`cp -al`, then the roster replaced by a real
  file) with a roster CHAR's item records changed through `icons.with_chunks` on the original file (`ravtransfer._gff_file` makes a file the ADD list reads as
  empty). Read effects raw at the load + 3E71h:24Dh (owner, caster, spell, the effect's id at +6). `shot.sh` fails for the sequel's copy; `import -window ID`
  (xdotool search --pid) grabs it.
- **Using an item from its box** ([log](logs/2026-11-23-ravager-tome-scrolls.md)): the tome's icon works only in a fight, on the member's turn (the opener
  99260h sets `[9D8Ch]` from its caller, 1 only in a fight). A spellbook is learnt outside a fight, not in one nor on the roster's inventory: the book is kept
  there, and the gate wasn't found.
  - **The handler** 995AFh goes on through 9986Fh, 999A9h and 999CDh (`[bp-4]` the spell, power - 1; learning from objects 31000 to 31199 and 31400 to 31499;
    spells 0EBh to 10Ch psionic, 10Dh up "CANNOT LEARN"). 99B44h uses the item up with the message at `[bp-56h]`, 99B67h shows it only. DSCLOG2's TOME_READ
    (site 48) is the tome's case there. The same site at 75BE6h, the class test as the box opens, is BOOK_USE: a spellbook's icon takes a
    thief's click ([log](logs/2027-01-01-ravager-thief-spellbooks.md)).
  - **The known spells** are at `(load + 3D62h):39Ch` + 15 a member.
- **A shot's items and a skipped cast** ([log](logs/2026-11-24-ravager-spell-arrows.md)): in the sequel's items arrows are type 6 (slot 1) and a bow type 18
  (slot 2); the attack's item SI is the bow, and `308h:[7]` the arrows' power (first). The cast on a hit starts with 5F0h:D4h (5D285h) before its pushes: skip a
  cast before that (the game's own test of the spell at 5D24Eh, PLAIN_ARROW's way), never after it (a skipped 608h:89h crashed the game a round later). A test
  archer: memory edits (power at +10h and +2, plus at +16h), never saved.
- **The monsters' poison** ([log](logs/2026-11-26-ravager-poison-arrows.md)): the sequel's spell records 273, 274 and 275 are Shattered Lands' 176, 177 and 178
  but for the name (`Mons273`: poison 10 damage, 30, 20; the damage at the record's +1Ch). A weapon hit with no spell of its own and nothing in `308h:[7]`
  leaves at 5D212h (`cmp word [es:bx+10h],0` at 5D20Dh), so a spell put on a plain weapon's hit goes in there (DSCLOG2's POISON_HIT).
- **The ammunition's plus** ([log](logs/2026-11-26-ravager-poison-arrows.md)): the routine 5D3BAh ([BP+0Ah] the weapon's item, [BP+0Ch] its type, DI the arrows)
  keeps it at `308h:[9]` (5D456h), SL's `ES:[6]`. The shot's damage adds it (5D021h), and the damage kinds take it where it is better than the weapon's
  (5C7B5h). `ravitems.py N --fine` names a combatant's bows the Fine Bow (a test edit, never saved).
- **Telling foes of one name apart in the dice log**: `ravdice.py --numbers` puts each combatant's number after its name ("Draxan#26"), the number `ravitems.py`
  and `ravfight.py state` use. The Draxans' ambush has a fourth "Draxan", combatant 21 (sheet 14, its armour unworn: AC 7, no DEX).

## The kits

From [this log](logs/2026-11-25-ravager-kits.md) where no other is named.

- **Giving a kit for a test**: `ravkits.py show` lists each member's race, classes (sheet +1Bh, the sheet's numbering: 1-4 clerics, 5-8 druids, 9 fighter, 10
  gladiator, 11 preserver, 12 psionicist, 13-16 rangers, 17 thief), levels and kit byte (+3Dh); `ravkits.py match C1,C2 BYTE [RACE|- [CLASS...]]` edits the
  member with those classes (a race edit makes a multiclass group: race 2 dwarf, 3 elf, 4 half-elf, 5 half-giant, 6 halfling, 7 mul). Never save after. The
  `fountain-user` party transferred already has kits: Lex 81h, the others 01h (Ester an elf Battle Dancer).
- **DSCLOG2's rules word is 0 until the dice log attaches** (`ravdice.py`): an equip tried before it tests nothing, for no class or kit limit runs. Read its
  counters by name with `logs/files/2026-11-27-dsclog2-words.py` (the segment from `ravtail.py`).
- **A kit's weapons come before the class limits** (KIT_ALLOWS, then CLASS_FORBIDS): a fire cleric Battle Dancer keeps a bone long sword and a bow. Pick a
  character with no kit for a sphere test. A two-handed weapon also needs the other hand free.
- **The rules word**: DSCLOG2's assembled `rules`/`rules_hi` hold only the always-on rules; the Loader's dice log writes the switched ones (kits are `rules_hi`
  bit 0). A tool that writes the header must start from `game.rules_from_settings`, as `ravdice.py` now does; `ravkits.py count` shows the words.
- **Seeing a kit work**: `ravkits.py count`'s counters count the changes each kit routine made (AC, to hit, damage, rates, saves, skills, rears, moves, two
  weapons, initiative), so a control run (`RAV_RULES_OFF=0x10000`) reads all 0. The game's AC in the dice log is DSCLOG2's (PROBE_AC), so a kit's AC shows there
  even with the Python side's kits off; initiative's lines are the Python side's.
- **The sites**: initiative's "add dx,14h" at 5B7E9h (SI the creature: site 60); the caster level routine's "sub dx,7" for a ranger at 97E00h ([BP+6] the
  combatant: site 61). Priest spheres are asked per use by 62B45h (spell, class) through a jump table (CL 01 air, 02 earth, 04 fire, 08 water): the
  Elementalist's second sphere is hooked after its callers instead (next).
- **The equip test** ([log](logs/2026-11-26-ravager-kit-gear.md)): "may this character equip it" is 77514h ([BP+6] the item, [BP+8] show the message, [BP+0Ah]
  the sheet, far), its one caller the equip routine 7761Bh ([BP+6] the item, [BP+8] the slot, DI: the worn slot + 4, so 7 the right hand, 14 the left; [BP+0Ah]
  show). Every other "no" of 77514h (no such item, its +4 flags 10h/20h, a thri-kreen's) leaves before 775FDh (to 77561h), so CU_SITE's AL 0 is the classes'
  lists alone and the kit's own may make it yes. The slot is read through the frame under 77514h's ([BP] the equip routine's BP).
- **Giving a kit for an equip test** on the roster's inventory: `ravkits.py set 0 BYTE RACE CLASS...` and `ravkits.py flags 0 WORD` (the class bits: 80h a
  preserver alone makes the game's lists say no to a bow, A0h fighter and preserver yes). `ravkits.py count`'s `kit_refused` and `kit_allowed` count the kits'
  answers (several a try: the screen asks to light the slots, then on the click).
- **A kind specialized in** is never a kit's limit (SL's): pick a test item of no kind (arrows) or a character without that spec to see a Ravager's missile
  refused.
- **Every kit made in both games** ([log](logs/2026-11-28-kits-both-games.md)): `kitsweep.py` (Shattered Lands) and `ravkitsweep.py` (the sequel) make
  `kitspecs.py`'s characters by script, keeping each one's creation screen, View Character, inventory and Effects shots.
- **`ravstart.sh` kills no older DOSBox**: kill yours by pid before every start, or the tools attach to the newest of a pile. Export `DISPLAY=:55` in every
  script step. An Xvfb of yours that stops answering (`xdotool` hangs) is killed by pid and started again by hand, then the game reloaded.
- **The far heap (`dosmem.py`) after each character made** shows a leak at once: it must come back to the same size (183 KB here) after the creation screen
  closes. A pop-up asked while the creation screen is still open (the psionic powers, at CR_PICKS) kept 24 KB, and the fourth character closed the game ("Failed
  to open window").

## The priests' spheres and the Elementalist's second sphere

From [this log](logs/2026-11-25-ravager-sphere.md) where no other is named.

- **The sequel keeps no spells known for a priest.** A wizard's are bits a member (selector 320h, +39Ch, 0Fh bytes a member); a priest's are worked out every
  time: the USE screen's list (62500h, a level's spells from the tables DS:656h/661h) asks 6260Ah "does member SI know spell N", which for a priest spell
  (73h-EAh) asks 62C00h (spell, member: does one of its classes cast it) and then the spell's level (62AC5h) against the member's highest (97E9Ch, from the
  caster level of spell 73h).
- **62B45h (spell, class)** answers by a byte a spell (selector 3D0h:7D3h, file 478E3h: 1 air, 2 earth, 4 fire, 8 water, 10h every priest's, 20h the druids')
  met by the class's mask from its jump table (CS:0ADAh, the overlay's code from file 62100h): a cleric 10h + its element, a druid 30h + its element, a ranger
  as its element's cleric, class 19 all; wizard spells (below 73h) classes 11 and 18. So a cleric never casts a 20h spell (Cure Serious Wounds, Raise Dead,
  Heal...: the druids' alone in the sequel), which is where SL's Healer's cosmos would go (its water cleric's 20h spells) with the same hook.
- **Its callers**: four in its own overlay (62C00h at 62CABh, 628AFh at 629BBh, 626B7h's two at 627D3h and 62818h, the slot count's "is this class a caster"
  with spells 8 and 73h), and one far, 97DC5h (the caster level) at 97DDCh through its stub 588h:20h.
  - **DSCLOG2's EL_SPHERE** (sites 90 to 92) replaces the "add sp,4" after each call that asks for a member (62C00h has it in DI, 628AFh and 97DC5h at [BP+6]).
    It reads the frame's two words (spell, class) and makes AL 1 for an Elementalist's own cleric class and a spell of its second sphere.
  - `tests/test_ravsphere.py` runs 62B45h from DSUN.EXE against `ravager.class_spheres` and checks no other call to it exists.
- **Finding an overlay routine's callers** (scratch, in the log's files): the module from `ravimg/layout.json`'s `modules` (`file`, `size`, `stubs`: `entry` an
  offset in the module, `stub_off`, `stub_seg` with the load segment 418 added), then "0E E8 rel16" inside the module and "9A stub_off selector" anywhere, the
  selector found by its segment-table word.
- **Giving a member a second sphere for a test**: `ravkits.py set M 0x01 - C` (a single-class cleric C: the Elementalist is a cleric's kit, and a multiclass
  character's kit is its group's), `ravkits.py levels M 5`, `ravkits.py sphere M S` (1 air, 2 earth, 3 fire, 4 water); `ravkits.py count`'s `el_spheres` counts
  the game's no made yes (thousands: USE asks at every redraw). Never save after.
- **Playing a spell on a chosen member's turn** (the log's run script): [Computer Control](RESEARCH-RAVAGER.md#fights-and-shots) for the others, and a test base
  AC of -10 for the caster, for a caster hit in the round finds every spell crossed out ("YOU WERE HIT"). Wait for the member's name in the top-right panel (a
  crop compared with `compare -metric AE`), then the top-left icon and the bar's third (97,171), CAST SPELL. A click on an adjacent foe ends a turn.

## The Shinobi's wizard spells

A Shinobi is a thief kit (the sheet's kit byte +3Dh 11h, class 17) that casts preserver spells by thief level (its slots: SHINOBI_MAGE, site 190).

From [this log](logs/2026-11-27-ravager-shinobi-spells.md) where no other is named.

- **Where the game asks**: the USE screen's MAGE list (DS:43E8h a list a member, the 1 = MAGE) comes when 62C00h finds a known wizard spell the member casts;
  its levels stop at 698:2Ah (97D1Fh, the highest wizard level with a known spell) capped by 97E9Ch (member, 1), from the caster level 97DC5h (member, spell 0)
  as (level+1)/2. 97DC5h's loop takes, for each class 588:20h says yes to, 98:C1h (member, class) the class's level, then "add sp,4" at 97DF1h, then "sub dx,7"
  for classes 13-16 alone. Wizard knowledge is 6260Ah's bitset (selector 320h, +39Ch, 0Fh bytes a member); the new spells 320-325 the sheet's bits (+3Fh 40h,
  08h, 80h; 325 the kit byte's 80h).
- **The hooks** (DSCLOG2's THE SHINOBI'S SPELLS):

  | Where | What it does |
  |---|---|
  | EL_SPHERE's sites 90 to 92 (SH_SPHERE_DI, SH_SPHERE_BP) | says yes for a Shinobi's class 17 and any wizard spell. The Shinobi learns only its list's, so it knows no other in play |
  | Site 209, 97DF1h (SHINOBI_CAST_LEVEL) | the caster level: thief level less 5, 11 at most, none below 6th |
  | Site 210, 957ABh (SHINOBI_LEVEL_UP), the level-up's "is it class 0Bh" | a thief from 6th picks a spell through 688:66h (93160h), as a preserver does |
  | PICK_ANY, PICK_PAGE, PICK_LIST, PICK_TOP | keep the pick to its list and its slot levels |
  | Site 87, creation's CR_PICKS (SH_FIRST_SPELLS) | the first spells, a CHOOSE A SPELL a pick |
  | SCROLL_LEARN (99A2Fh) and NS_SCROLL (site 148) | THAT IS NOT A SHINOBI SPELL for a scroll not its own, YOU CAN NOT LEARN THAT SPELL for a thief past 20th, then the READ LANG. roll (YOU CAN NOT READ THE BOOK), then the INT chance |
  | NS_SPOOK_SAVE | counts its casting level |

  The READ LANG. chance with AD&D's tables is the thief table's skill 7 with race, 95 at most, else 5% a level with race. The header's +2076 to +2087 hold
  learn_read, learn_read_chance, learn_spell_hi and the counters SH_LEVELS_N, SH_ASKS, SH_PAGED and SH_SCROLLS (`ravlevel.py counts`).
- **To see one** (the log): Ar'Anda made a thief 13th Shinobi on her turn in the Draxans' ambush (`ravkits.py set 0 0x43 - 17`, `levels 0 13`) has MAGE LEVEL 1
  to 4, WIZ slots 3 3 2 1, and at thief 10th levels 1 to 3 only. The control (kit byte 0x40, no kit) has PSIONIC only. `RavGameData.effects_left()` reads how
  long a spell lasts.
- **Tests**: `tests/test_ravshinobi.py` runs the hooks on the emulator against `kits.RAV_SHINOBI_SPELLS` and `kits.rav_pick_top`; its list test reads the
  sequel's spell names (DSUN_WOTR).
- **Not ported**: armour and effects in read languages (`SH_READ_LANG` is the level's and the race's); a preserver-thief multiclass Shinobi (its preserver class
  casts as a preserver's). The Effects screen's READ LANG. line came later (`RL_LINE_OF`, from `EF_LINES_OF`).

## The creation screen: kits, STORE, RECALL and DUAL

From [this log](logs/2026-11-25-ravager-kit-choice.md) where no other is named.

- **The creation overlay is Shattered Lands' code at other addresses** (overlay 6AFE0h to 6CE93h, its stub 46CCh, the same entries as SL's 421Dh: 66h the rows
  marked 6BC81h, 7Ah back to the disciplines 6BF3Fh). The next overlay is 6D090h to 6F3B0h, stub 46DDh.
  - **Finding an overlay's place**: a stub's header is `CD 3F 00 00`, then the overlay's file offset as a dword, its size, fixups and entries. File offset = the
    dword + 57580h (the root image's end + 10h; SL's + 52EB0h). Side by side with SL's (`paste` of two disassemblies) the routines line up byte for byte but the
    DS addresses:

    | What | The sequel | Shattered Lands |
    |---|---|---|
    | the panel's windows | DS:1134h, 1138h | EA2h, EA6h |
    | their marks | 42C0h, 42C2h | 4980h, 4982h |
    | the sheet being made | 1429h | 119Ch |
    | EDIT's member | 112Eh | 0E9Ch |
    | the marks' window and table | 11C4h, 360h:17Eh | F32h, 338h:1ABh |
    | the title's format | 109Fh | E11h |
    | the ink | 2D16h (F0h) | 3270h (34h) |

  - **The window ids** are the sequel's own: the creation screen 19503, the disciplines 19504, the spheres 19505 (SL's 3011 to 3013). The buttons' ids are SL's.
    The sites: `ravager.PATCHES`' kp_* (62 to 69).
- **Its labels are planar pictures**: after the width and height, FFh "PLAN", a word the planes, then each plane's colour byte and its bits (MSB first, the rows
  run on unpadded). SL's RLE form decoded them as empty; `art.decode_frame` reads both, `art.planar_frames` writes it. The letters are SL's shapes, so
  `weaponpages.glyphs` and its CUTS work on the sequel's icons.
- **After DUAL**: the routine that changes a human's class is 9493Ch (SI the member, [BP+8] the new class; SL's 86C80h), its "cmp word [bp+8],0Ch" at 94A57h
  (site 76); the game's three-choice menu (the new cleric's sphere's) is its call 560:25h at 94878h, read from the code at run time.
- **The DUAL window and its sphere menu** ([log](logs/2026-11-29-ravager-sl-gaps.md)): the window is 9439Eh; its class loop calls the class test 94B07h at
  943CFh, then "or al,al / je 943E3h" at 943D5h (site 89, DUAL_BAN: a class a kit bars greyed, SL's PROBE_DUAL_BAN). The sphere menu's texts are DS:2B4Bh (SL's
  30A5h, 29 bytes), its answer's "cmp ax,1" at 94880h (site 103, DUAL_SPHERE), the change call at 948A4h and "jmp" (no change) at 948AAh. The menu's title row
  is not a button: its close (207,113) is the title's answer (air). DSCLOG2's counters: dual_bars, sphere_bars, dual_seconds; wp_asks for the weapon window
  after DUAL.
- **Looking at it**: [`ravkits.py page`](RESEARCH-RAVAGER.md#its-creation-screen) shows the sheet being made, the panel's windows by id, and DSCLOG2's counters
  (kit_pages_shown, kit_rows_taken; dual_asks, dual_kits for DUAL).
- **NEW on the roster's right-click menu** is at another place for each slot (`ravkitsweep.py`'s SWEEP_SLOT picks one). A lower slot's menu opens upwards, so a
  click one row down is ADD:

  | Slot | Portrait | NEW | ADD |
  |---|---|---|---|
  | 1 | 70,56 | 110,57 | 110,69 |
  | 2 | 120,56 | 160,57 | |
  | 3 | 70,127 | 105,117 | 105,129 |
  | 4 | 120,127 | 157,117 | 157,129 |
- **The click overlay** ([log](logs/2026-11-25-ravager-store-gear.md), as the next two) (6D090h-6F3B0h, stub 46DDh, SL's from 65480h) has SL's code with DS
  addresses moved: the button lookup "mov cx,16h" at 6DE85h (its way on for another button 6DF97h), the die's routine 6D3CEh (stub entry 5Ch; its argument a
  byte [BP+6], 1 a roll, where SL's took DI) with the hit points rolled by 6D5EBh and "cmp byte [bp+6],0" at 6D5F1h after; the scores' redraw is the creation
  overlay's (46CCh) entry **B6h** (6CD7Bh), SL's BBh (the sequel's stub entries are SL's less 5 from about there: raw "call 5B8:xx" in an overlay is 46CCh's
  stub). The new character's routine 46DDh:20h (6E6D8h: the template copied, the classes, thri-kreen's claws); DONE calls the game's gear (6F197h, entry 7Fh)
  then the roster write (6E4D6h, entry 4Dh) at 6E2ECh-6E2FDh.
- **The sequel's carved buttons** (SAVE 18108, LOAD 18102, ADD 18104, DROP 18106, EXIT 18109, DELETE 18110, DONE 19100; BUTN 18300-18303, 19304) are packed
  pictures: FFh "PLAN", a byte BITS, 2^BITS palette bytes, then each pixel's index, BITS a pixel (`art.decode_packed`); four frames. A one-colour label's planar
  form is the same bytes.
- **Its items** (OBJEX.GFF RDFF records, 17h bytes): the name number is TEXT 1000's line counted from 1 (a list read from 0 is one off: type 91 the Shield, not
  a cloak). Armour types in fives by place: 1-5 the arms (slot 0), 30-34 the chest (9), 62-66 the legs (6); leather is "Armor" 32/3/64. A new fighter: bone
  arm/chest/legs (4, 33, 65), a +1 shield (91) in slot 3 and a +1 metal long sword (97) in slot 10; a thief leather chest, the long sword in slot 3, an obsidian
  dagger, a sling; a cleric leather, the shield, a wooden club in the pack (a fire cleric's useless). `ravitems.py N` lists them with slots.

## Weapon specialisations at creation

DSCLOG2's WEAPON PICKS (sites 120 to 125) shows the Loader's weapon window on the psionicists' pop-up in weapon mode, as Shattered Lands' PROBE_PK_* do.

From [this log](logs/2026-11-26-ravager-spec-pick.md) where no other is named.

- **DONE** (6E0B9h) runs the powers (6E906h), the spells (6EA10h, CR_PICKS at 6ED55h), frees the screen's windows, then "push si / nop / push cs" (6E2ECh:
  CR_WEAPONS, site 120) and the call for the starting gear (6F197h; GEAR_DONE, site 85, at 6E2F2h). The pick runs there, after the spells and powers (SL asks
  for the weapons before the powers).
- **The pop-up** (688:61h, 93B62h):
  - Its event loop's "or ax,ax / jnz" is at 93BBAh (PK_HOVER). The window routine 93BE4h has "push 2B0050h", the place, then "push 445Dh", the window, at 93C94h
    (PK_WIN).
  - The title is "push ds / push 2ACCh" at 93D63h (PK_TITLE; the colours E7h and E3h at 93D6Bh and 93D71h, width 9Fh at 93D6Fh, y "push 46h" at 93D73h), the two
    lines' routine 93930h.
  - The powers' list is filled from 93DECh (PK_FILL) to 93F7Eh ("xor ax,ax"). A button in use or not is 168:71Fh (its far address at 93D09h), a button's text
    168:7FFh (at 93CF4h).
  - The click handler is 93F8Dh, its "mov ax,[bp+8]" at 93FABh (PK_CLICK), the stay 9403Eh and the close 94047h.
  - The window's far pointer is DS:1431h. The pop-up writes the member's sheet and creature to DS:1429h and 142Dh (put back after it).
- **EDIT**: the creation screen's EDIT is 6E696h (5C0:48h). View Character's right-click menu offers it only while the creature's status (+14h) is 0 ("New";
  else EDIT NAME). The creation screen copies only 42h bytes of the sheet, so the specs (+42h..+44h) and +45h survive an EDIT; DONE after an EDIT asks only for
  what is still due.
- **The pictures**: the sequel's are PLNR (FFh "PLNR", BITS, a colour map, codes with the escape 0: "0 0" a pixel of colour 0, "0 k" the last code k+2 more
  times); `art.plnr_frames` writes it. Its UI palette is PAL 1000: blue-greys 233-238, the marble's bevel 247/231; the marble is BMP 17001, the powers' window
  WIND 17501, its buttons' BUTN 7FAh. The weapons' pictures are OBJEX objects (`weaponpages.RAV_PICTURES`; no short sword: the long sword's at three quarters).
- **Testing it**: a new character made with neither the Loader nor the dice log attached gets no window, for DSCLOG2's rules word is 0. `ravspecs.py` reads the
  party's specialisations and the pick's counters (wp_asks, wp_picked, wp_filled), and `ravspecs.py check` compares the routines in memory with dos/DSCLOG2.EXE.
  The roster (CHARSAVE.GFF) keeps the picks. START GAME takes the party CREATE CHARACTERS has, empty after a restart (ADD the roster's). The new characters are
  7th level: a gladiator is due 3.
- **A new fighter's attacks a round** ([log](logs/2026-11-26-ravager-spec-pick.md), part 9): the sequel's creation gives a 7th-level fighter 4 halves (2 a
  round) at the sheet's +24h. Party member 0 of a new game also has an Obsidian Dragonsbane +4 (73) in slot 14, which Computer Control readies in the left hand:
  for a rate test make any second weapon a shield (type 91), with the dice log attached and never saved. Seen: a long sword specialist (mastery) 2 every round,
  a club specialist with the long sword 2, 1, 2, 1, a fighter with no specialisation the game's 2.

## The starting gear

- **The starting gear's table and the weapon hand** ([log](logs/2026-11-26-ravager-starting-gear.md)): 6F197h (DONE's gear call) gives a new character (creature
  +14h 0) its items through 6EF49h, from a table of 3-byte entries (word: the OBJEX object; byte: the worn slot) at file 43680h, load + 3E48h in memory. Each
  class has a range by its flags (sheet +12h, fighter tested first: the log's table). Each item is put in its slot by c8:288Ch, or dropped back into the pack
  where the class can't use it.
  - **The hands**: the game puts the weapon of most classes in the left hand (10). The Loader's patch `gear_hands` (ravager.GEAR_HANDS: seven slot bytes) puts
    each weapon in the right hand and the shield in the left, so a new fighter needs no test edit for its attacks a round (`RAV_SKIP=gear_hands` for the
    game's).
  - **The OBJEX objects**: an RDFF chunk's item record starts at +0Ah (17h bytes: the type at +0Ah, the plus at +16h).
- **The starting weapon of the first pick** ([log](logs/2026-11-26-ravager-first-pick-weapon.md)): `ravfirstweapon.fill` in ravlog's `_gear_pass` (GEAR_DONE:
  after CR_WEAPONS' picks and the game's gear, before the roster write; `RAV_NO_FIRST_WEAPON=1` on ravdice.py turns it off for a control) makes the weapon in
  hand over in place (the record's picture, count, value, type, power, +12h byte, name and plus; its ITEM_NEXT and slot kept).
- **The sequel takes a double spear that isn't first in the creature's item list (+0Ah) for no weapon**, in its weapon lines and its attack: "(2x1D1+1)", the
  bare hand. `weapon_first` rotates the records' contents so the weapon in hand is first, as the inventory's equip leaves it. A double spear specialist swings
  once a round even so.
- **The sequel's type records** (15 bytes): flags +0, material +4, two-handed +0Bh 40h, classes +0Ch: air 1, earth 2, fire 4, water 8, druid 10h, fighter 20h,
  gladiator 40h, preserver 80h, psionicist 100h, ranger 200h, thief 400h. Its daggers (37, 72) lack the air cleric's bit (ravager.mod_types_table adds it), and
  its club (29) has no material (40h), so the sphere rule would refuse it to earth and water clerics (`ravager.RAV_MATERIALS` makes it wood, as Shattered
  Lands').
- **The creation screen for a weapon test**: the sphere's AIR clicked off at (240,106), then EARTH 114, FIRE 122, WATER 130. A gladiator needs FIGHTER (255,29)
  clicked off first. The weapon window's slots are at x 75, 109, 143, 177, 211, 245 and y 32, 66, 100, 134 in specialize.KINDS' order. A ranger can't pick the
  bow (greyed). The roster's ADD lists the roster newest first.
- **The kits' starting gear** ([log](logs/2026-11-26-ravager-kit-start-gear.md)): `ravkitstart.kit_gear` then `weaponchoice.class_gear` in ravlog's `_gear_pass`
  (after ravfirstweapon.fill, before startgear.fill; `RAV_NO_KIT_START=1` on ravdice.py a control).
- **The game's give routine drops what the equip test refuses into the backpack** ([log](logs/2026-11-26-ravager-kit-start-gear.md)): with DSCLOG2's KIT_FORBIDS
  at CU_SITE a new Ravager's Shield +1 and ring armour (33, 4, 65) land in cells 14 to 17, not worn. So a kit's gear step must look in the pack too (a weapon
  there with the right hand empty, armour by its type's place on the body: the type's +5, 1 the chest, 3 the arms, 0Ah the legs, 5 a hand). It must run before
  class_gear, which leaves kit-forbidden armour behind.

## Item weights

From [this log](logs/2026-11-26-ravager-item-weights.md) where no other is named.

- **Item weights in the sequel** ([log](logs/2026-11-26-ravager-item-weights.md)): the weight is a byte at +2 of each of `OBJEX.GFF` `ALL 4`'s 102 types (15
  bytes each; in memory from DS:19CDh), SSI's 0 for 71 of them; each object's `RDFF` record holds a copy of its type (level 3, kind 4, number the type's), all
  equal to `ALL 4`. The Loader writes SL's weights into both in `OBJEX2.GFF` (`ravager.RAV_WEIGHTS`; `RAV_SKIP=weights` for the control). What reads it: two
  heavy weapons (779CEh/779E0h, "CANNOT USE TWO HEAVY WEAPONS" DS:1C3Eh), backstab 40 or less (5C978h), HEAVY in the item box (9A410h), equipping a creature
  (1D3C9h).
- **The load check never refuses, in either game** ([log](logs/2026-11-26-ravager-first-pick-weapon.md)): the sequel's (77893h) sums GPL field 59h, which only
  the item-type class has (class 4, offset 2; an item, class 1, has -1), and SL's (6F248h, field 6) came to nothing too: STR 1 took 45 lb in the sequel, a long
  sword in SL. The STR table (weight allowance, maximum press, x10) is at SL DS:0740h, the sequel's DS:07B0h, the same values.
- **Probing it**: [`ravweights.py`](ravweights.py) prints each combatant's items with their weights, the total, STR (creature +19h) and maximum press; `--str
  N=S` sets a STR (a test edit, never saved), `--types` all 102 weights.
- **The control's message**: with the weights left out, two long swords give "CANNOT USE THIS ITEM", a later check, not "CANNOT USE TWO HEAVY WEAPONS".

## Two weapons, charges' labels and the sounds

From [this log](logs/2026-11-25-ravager-small-ports.md) where no other is named.

- **The sequel's two-weapon routine** (5DE34h) is SL's (595ECh) on the sequel's records: its test for a ranger is "test word es:[bx+10h],200h" at 5DE67h (the
  sheet's flags +10h, SL's +12h; DSCLOG2's site 78 RG_TWO now), then "jnz" to no penalty. A party member's flags: `ravkits.py flags MEMBER [+WORD]` (`show`
  lists them too).
- **Armor for a test**: `ravknow.py 0` teaches the transferred party's member 0 (Lex) Armor too (the bitset at 3F3DCh is member 0's whoever it is); on Lex's
  turn U, the first icon (game 175,58), then a portrait on USE (Jenna's 120,117) casts it on that member: 10 charges at caster level 2.
- **A creature's DEX** is its record's +1Ah (`CREATURE_ABILITIES` +1 in ravlog's layout). An edit holds through a fight's turns but not a spell cast on the
  creature: Armor cast on Jenna read her DEX from her sheet again.
- **An item's worn slot** (+13h): trading two items' slots (the chest's leather and an armour from the pack) puts a member into other armour at once, for the
  game's routines and DSCLOG2's ARMOUR_WORN alike (no screen needed).
- **The event queues** (timed effects' ends) are two far pointers at DS:2A63h and two counts at DS:2A6Bh, 11h bytes an event (SL's 2FBEh, 2FC6h: `ravds.py
  --fuzzy`; the queue routines from 2C4FCh). The charges pass (DiceLog.count_charges) reads them; `RAV_CHARGES_OFF=1` for `ravdice.py` takes the pass out for a
  control.
- **A label on screen**: DSCLOG2 puts a slot's label up only as the game draws the map, so a charge used during a foe's blow shows once its picture is done, and
  one written and gone within a blow's animation (two charges in one turn) isn't seen at all. To catch labels: grab the window every 0.3 s and watch the slots
  (number, width, thing at the tail's LBL_SLOTS) with the time; the label's ink is one palette colour (#9AE3FF for the charges' blue in Tyr's street), so
  `convert FRAME -format %c histogram:info:` finds the frames with it.
- **The sequel's speech level** ([log](logs/2026-11-28-ravager-voice-volume.md)): its speech is the CD's `SPEECH\SPCHn.VOC` and the opening's `INTR\INTR49.VOC`
  (21,739 Hz 8-bit).
  - **The volumes**: the menu's SOUND EFFECT VOLUME is DS:26B5h (file 4F6B5h; Shattered Lands' DS:232Fh, file 4AC8Fh) and starts at 63 of 127. The mixer makes
    that 16 dB (0.74) or 24 dB (DOSBox-X) under the recordings; at 127 both play them as recorded. The byte before it is the MUSIC volume and the byte after it
    the top of the music bar ([log](logs/2026-12-14-music-volume-notch.md)).
  - **A loaded game** takes the three from the roster's PREF 100 (+2, +3, +4). The Loader starts the sequel's effects at full and sets the roster (`sfxvolume`).
    `volbytes.py --sequel` reads them.
  - The narration and Bakula's first line play with no CD track under them.
- **The sequel's music** is its CD's audio (README.TXT: "no MIDI music (just off the CD)"; SOUND.INI `[MidiNotEnabled]`; GOG's SOUND.CFG the SB Pro II's FM and
  digital drivers; 40 .ogg tracks): the Loader's music device is Shattered Lands' alone.

## Saves: quick saves, GREQ, the window and the roster

From [this log](logs/2026-11-25-ravager-quick-saves.md) where no other is named.

- **The save call**: the LOAD/SAVE window's wrapper saves with `lcall 5D8:84h` (file far, name far) at 7D84Ah, the result in AL (SL's 4242h:89h). The selector
  table is at file 4B080h (8 bytes a selector; SL's 46770h): 5D8h→46EFh the save stub, 600h→4736h the window's stub (20h load, 25h save), 5D0h→46E9h the roster
  file's open (52h) and close (57h), 2E0h→3C10h the fight state (+19h, F1's "CAN'T SAVE DURING COMBAT" test at 79AFDh), 2F8h→3C4Ch the list window's data (+0
  the chosen row, +2 the first row shown).
- **Its strings**: the save path DS:44F2h; "SAVE??.SAV" at DS:2085h (the page letter 2088h), "SAVE%.2d.SAV" at DS:20B6h (20B9h); SCREEN_IS DS:0DABh. The window
  allocates 10 entries of 7Dh bytes and takes the number from SAVEnn.
- **GREQ** is how a save keeps the map's limits. After the save the wrapper writes into the roster file (DS:144Ah) PREF 100 and **GREQ slot**, 9 bytes: the
  limits DS:14D7h to 14DDh (4 words, set by a script at 8C322h, 0,0,800h,620h at an area change) and the byte at DS:4459h. The load reads GREQ (es:[2] = row +
  1, 7DA2Bh to 7DA48h) and puts them back.
  - **The calls**: open 46E9:52, check 27ED:64(dword [144Ah]) (nonzero: skip), delete 27FC:5C5(type, id), write 27FC:E8(far buffer, 9, type, id), close 46E9:57.
  - **A quick save writes GREQ 100+slot** (DSCLOG2's `greq_write`), and site 84 (7DA30h, `mov ax,es:[2]`) adds 100 when the page letter is Q, so a quick load
    gets its own limits and not those of the manual save in the same row. `ravquick.py greq FOLDER` lists them.
- **The game's keys** (the main loop's table at cs:1F44h, code base 78340h): F1 the save window, F2 the load window (`lcall 600:20` at 79B74h), F3 the exit
  question, F4 the music, **F5 the sound effects**, F6 the animations. F9 isn't taken. DSCLOG2 takes F5 and F9 only on the bare map while the Loader is there
  (`loader_fresh`) with the quick save on. Otherwise, or with the game menu up, F5 is the game's. The sequel has no camp, so the camp autosave has no side in
  it.
- **The roster holds 40 already** (28h at 58380h, 58A34h, 585C0h, 591F5h, 6E541h, 6EDFAh, 6EE05h, 6FB08h; SL 14h), and the roster window scrolls with 2F8:0/2
  (58742h sets the first row).
- **More save pages** ([log](logs/2026-11-28-ravager-save-pages.md)): the keys' default jump 7DABCh (`jmp 7E00Fh`, site 238; SL's save_page 74901h) and, as the
  window opens, the `add sp,4` at 7D691h after its opening routine (7D54Bh) draws it (site 216).
  - **The way back of a 3-byte site is the site + 3** (7DABFh): a byte less shuts the game on the first PgDn.
  - **The window's routine sees only buttons (message 2) and keys (6)**: nothing else comes to its way out 7DAA0h, so a label must be drawn from the opening
    routine.
  - **Nothing easy tells that the window is up**: WIN_SHOWN (DS:1431h) is 0 and PROBE_SCROLL doesn't run while F2's window waits. The window's far pointer
    (load+40AFh) is cleared as it shuts.
  - **A far call in an overlay is no site**: its segment is fixed up as the overlay loads, over the site's bytes.
  - **The text routine draws into the window's picture**, so the window's draw (2A8E:060D) goes first and the text after it. Its y isn't the screen's: y 64, x
    228 is just under EXIT.
  - **A key for the window from a click**: post it through 3464:0230 (1, 0Ah, 0, the key, the shift keys) from the mouse's handler, as the game's keyboard
    handler (39E35h) does, and the window takes it at once. One written into the BIOS's buffer waits there until a key is pressed.
  - **The window keeps its chosen row** (load+3C4Ch) when it shuts: the page-back sets it to 0 with the letter, or the window opens on page 1 with an empty row
    chosen.
- **The page buttons, as Shattered Lands'** ([log](logs/2026-11-29-ravager-page-buttons.md)): the save and load window is **WIND 18500** in RESOURCE.GFF (SL's
  3009 renumbered: the same 14 items at the same places): title 18300, SAVE/LOAD 18301, EXIT 18302, rows 18304 to 18313, name box 18400. Its buttons' pictures
  are in a field of their own (BUTN +60h: EXIT's is ICON 18109). WIND 18501 (a title at 110, DELETE 18303 and scroll arrows) is another window.
  - **The routine's button branch** (7DD38h: `[BP+8]` the button, its table at the overlay's CS:D14h, the overlay's CS at file 7D300h) leaves an unknown one by
    `jmp 7E008h` at 7DD51h (site 238 too; `[BP+6]` 2 a button, 6 a key). Its key table (CS:D48h, 7E048h) is Esc, Enter, Up, Down, with Enter going to LOAD/SAVE
    (7DE21h).
  - **To check by play**: PAGE 1 to 4 and QUICK under EXIT in both windows, the page shown greyed, an empty QUICK with LOAD greyed and Enter doing nothing
    there, PgDn in the save window on to QUICK, a save on PAGE 2 (SAVB01.SAV) and F2 opening on PAGE 2, F5 twice and F9 on QUICK with the newest chosen, F1
    after it back on PAGE 2.
- **DOSBox caches a mounted folder's listing**: a save written into the folder by the Loader from outside (a named save put back) isn't in the game's list until
  DOSBox restarts. The quick saves are the game's own writes, so they show. The sequel's save rows are narrower than SL's, so its autosave names are short
  ("Auto Day 1, 08:06 fight", `ravlog.region_short`, at most 28 letters).
- **F9's LOAD window runs on the main loop** ([log](logs/2026-11-25-ravager-loot-keys.md)): the window's routine (600:20) **returns with the window up**, and
  the map's main loop then runs the window, PROBE_SCROLL with it, with SCREEN_IS (DS:0DABh) 2. So "the main loop is running" doesn't mean the window has shut:
  DSCLOG2 takes the QUICK page off only when SCREEN_IS is 1.
- **The save window's name** ([log](logs/2026-11-25-ravager-loot-tabs-join.md)): a click on an empty row puts the cursor in the name box at the bottom, and the
  letters typed go there (the mod's T, S, M/U/I, F5 and F9 take none of them).
- **SAVE (252,46) or Return with the box empty saves at once, with an empty name**, in the plain sequel as with the mod. Escape in the name box doesn't close
  the window; EXIT (252,67) does. A save's name is `namedsaves.save_name(data, wotr=True)`.

## Looting, selling and the pointer

From [this log](logs/2026-11-25-ravager-loot-keys.md) where no other is named.

- **The pointer's modes** (DS:1440h): 1 the walk arrow, 4 the sword, 2 the eye (look), 3 an item held. Right-click turns 1 → 4 → 2. The eye on a body opens its
  container window. The eye on an item on the ground picks it up onto the pointer (thing 523), and a click then puts it into the leader's pack.
- **Containers**: DS:05D6h is the container whose window is open (SL's 05E6h), 9999 none. The things' table is at (load+3F49h):0C33h, 3 bytes a thing (kind,
  first item).
  - Dynamic things: the free list's head is DS:56EFh, the count out DS:55C6h. There are 200 (135 free and 65 out after the ambush).
  - Items: 400 records of 17h bytes at the far pointer DS:19C1h. The free items' head is DS:5AF3h, linked by +4. The power is a word at +10h (SL's a byte:
    `game.POWER_BYTES`).
- **The shop**: the byte DS:143Dh is 1 while a merchant's shop is open (set at 7BCA6h), and its merchant is DS:1A30h (SL's 179Ch). The shop's loop is at 88D52h,
  its test `cmp byte [143Dh],1` at 88D99h (site 82, `shop_loop`).
  - The character on show is at (load+3E71h):0B44h, selector 370h (SL's 3931h:25Bh).
  - The party's money is a dword at (load+3C13h):357h, selector 2E8h.
- **Status names**: far pointers at DS:1463h. 0 New, 1 Okay, 2 Stunned, 3 Out Cold, 4 Dying, 5 Animated, 6 Petrified, 7 Dead, 8 Gone (SL's numbering differs:
  `ravlog.ADDRESSES["STATUS_NAMES"]`).
- **Keys**: O is the sequel's overhead map, so DSCLOG2's M is made O there. U and I are USE and the inventory, as in Shattered Lands.
- **Loading a save by the keyboard** ([log](logs/2026-11-27-ravager-furniture.md)): at the title menu press L, then Return on the slot screen with AFTER AMBUSH
  highlighted. The purple chair at Tyr (1341, 238) is visible from the street, so an ordinary screenshot there shows whether the furniture package is in.
- **A creature's item lists** (+08h, +0Ah, +0Ch) hold thing numbers, not items: Notaku (creature 19) has 476, so `ravshop.py thing 476` lists his pack
  ([log](logs/2026-11-29-ravager-hidden-items.md)).
- **Notaku** (Tyr, south of Shadow Square; arrow keys y 1224, x 296, y 936 from `ravager-after-ambush`; the eye on him, talk 3, 1, 3, 2) sells.
- **Notaku's talk drops "Show me your goods" for the rest of the conversation after any visit to the shop** ([log](logs/2026-11-25-ravager-loot-tabs-join.md)),
  in the plain sequel too. A new talk offers it again. The Loader's offer for an item is the mod's `sell_price` (28 for Bone Brigandine Armor, where the plain
  sequel offers 48). `ravloot.py` shows all of the above.
- **The plain sequel as a control** (no Loader, no DSCLOG2, no patch): `ravstart.sh` without `RAV_LOADER`, `RAV_MENU=1`, on a fresh copy of `rav` with the
  save's three files copied in (narrow as they come from `saves/`), then `ravload.sh`'s three clicks ([the
  script](logs/files/2026-11-25-ravager-loot-tabs-join-plain.sh)). `dosmem.py` shows no DSCLOG2 (upper memory 9FFFh SC and D000h free). The view doesn't follow
  the leader the same way there (no `centre`), so look for a figure before clicking on it.
- **A merchant's script tells a sale from none by the money** ([log](logs/2026-11-25-ravager-loot-keys.md)): Notaku's (GPL 153) keeps the party's money
  (variable 85h 0, the dword at 2E8h:357h) in 89h 42 before the shop (3EFh), and tests it again as the shop returns (400h). Changed: "Thank you, your business
  is appreciated."; not: "Sometimes the wisest purchase is none at all, yes?".
  - Other scripts test 85h 0 too: 28, 91, 129, 140, 157 to 159, 165, 174, 322 and 325 (SL's 2, 24, 65, 88, 135, 149, 152 and 206). So the Loader's S must pay
    before the shop returns to the script: SELL_ASK holds the game until the Loader has sold, two seconds at most (`sb_done`, SELL_DONE_WAIT).
  - A memory diff around a sale didn't find this. The script's decode did (`dec.py` with `GPLDATA` the sequel's, from 0 to the line).
- **The pointer's mode before a click on someone**: right-clicks cycle 1 arrow, 4 sword, 2 eye (DS:1440h). After the inventory is closed the mode isn't always
  the arrow, so read it: a sword's click on Notaku started a fight.

## R, F10 and Alt

The Loader's squares.py, moveback.py and usable.py run on the sequel with `ravlog.RAV_FIGHT_KEYS` (applied by `apply_layout`).

From [this log](logs/2026-11-25-ravager-fight-keys.md) where no other is named.

- **Squares**: the live walk map DS:0538h (SL's 0556h), the step costs 10/14 at DS:0551h, the movement points and turn flags at (load + 3C4Fh):22Eh and :1D8h
  (SL's 37BDh:22Bh/:1D5h), whose turn DS:426Dh (SL's 4979h), positions 67C5h stride 25h. The sequel's palette has no light for stone: LIGHT (DSCLOG2 header
  +1926, the far block's 256 bytes) falls back to DARK, so the crosses are dark on Tyr's grey street. DSCLOG2's squares pass is DSCLOG's TINT_FAR, its map at
  PSP:5Ch; the header's view_redraw (+1922) asks its `redraw_tick` (in the main loop's PROBE_SCROLL) to draw the view again once nothing is drawing, as
  `shadows.redraw` does in SL.
- **F10**: the handler is 1EC05h (SL's 1B83Ah), the turn's start points, y and x at DS:4258h, 425Ah and 425Ch (SL's 4964h to 4968h). After the last step the
  sequel opens **END <name>'s MOVE: GUARD / WAIT / END TURN**, and F10 does nothing while it is up (Escape closes it).
  - **The flags' bit 0**: the game's F10 gives the points back but leaves it clear, so the step routine (5D8F1h) walks nowhere. moveback.py sets it again (flags
    0x3EE to 0x3EF).
  - **Site 100** (F10_PIN, 1EC36h) sits at its standing-still test (1F3FCh, the map record 67BBh + 25h x thing, bit 20h): a member under Paralyzed (69) or
    Cannot Move (66) stays put, anyone else goes back even after the last step.
  - **The walk's next step and steps left** are (load + 3F49h):374h + 1Ch x thing and :8A7h + 13h x thing; the swings +184h and attack commands +1AEh (bytes)
    off the points' segment.
- **Alt**: the draw list is a far pointer at DS:67B7h, its count DS:264Eh, 8 bytes an entry (x, y, two bytes, thing), **873 entries for the whole map**, so SL's
  cap of 600 is too low (DRAW_MOST 2000). The map record's object is at +1Bh.
  - **Triggers**: a far pointer at DS:40C0h, 13-byte records, the heads at (load + 3C10h) offsets 0Dh to 17h.
  - **What gets a ring**: doors are items of type 41 named "Door", bodies object 2200 (a container, type 58: its ring sits at the item's feet, the corpse drawn
    below right of it), foes by the side mask 0F80h; the dead have status 7.
  - **The gold rings** use the Tab ring's DSCLOG2 drawing: a 520-byte RING_TAB in the far block (header +246), each mark's kind a byte, the gold tints through
    RED while marks are up.
- `ravkeys.py` reads all this (the state line, `things`, `marks`) and gives or takes effects for a test (`effect OWNER EFFECT`, `del OWNER EFFECT`: the sequel's
  effects table at (load + 3E71h):24Dh, count DS:2100h). The dice log's switches `RAV_NO_SQUARES`, `RAV_NO_MOVEBACK`, `RAV_NO_USABLE` (and `RAV_NO_SAVES`) make
  a control.

## Where DSCLOG2's far block goes

- **Where DSCLOG2's far block goes** ([log](logs/2026-11-26-ravager-hma.md)): FAR_INIT asks XMS for the HMA (01h).
  - GOG's DOSBox 0.74 always answers 90h (no HMA) though A20 and 100000h work, so the HMA is used when FAR_RING to FAR_TOP is all zero.
  - 91h (DOS=HIGH, DOSBox-X's default) goes straight to upper memory (strategy 42h: the top of it), then conventional memory. No room anywhere: "no memory for
    its ring", exit 4C01h, nothing hooked.
  - A20 is checked by the wrap test before any write, and an HMA given but unusable is handed back (02h). Nothing ever releases them (a TSR).
  - **To see it**: `dosmem.py` (the chains, A20) and the header's +142 (FAR_SEG: FFFFh the HMA). The emulator tests are `tests/test_far_init.py`.
- **To take the HMA for a test** in 0.74, where XMS gives it to nobody: put bytes in it before DSCLOG2 (`logs/files/2026-11-26-hmagrab.asm`, run from a
  throwaway config's autoexec before `lh d:\dsclog2.exe`). The far block then lands at E02Fh.
- **A second launch of `dosbox` by `setsid nohup ... &`**: `$!` is setsid's pid when setsid forks, not DOSBox's. Find DOSBox with `pgrep -x dosbox` and its
  start time before writing rav.pid.

## Picking pockets

DSCLOG2's PICK POCKETS (sites 180 to 186) puts Shattered Lands' purse in the place of the sequel's Turn Undead button.

From [this log](logs/2026-11-26-ravager-pick-pockets.md) where no other is named.

- **Turn Undead's button**: the routine that shows the USE screen's buttons (97ACDh) tests the element word DS:9C1Ch at 97AF4h (pp_show: a thief out of a fight
  gets element 9 and icon 3048 in DS:9D77h).
  - **The handler** 9756Eh (end 9772Bh): its pressed byte DS:9D76h is tested at 97623h (pp_click), the icon read at 9767Bh (pp_lit) and 97716h (pp_info, the
    right click's box skipped to 97726h), "push dword 132FFFFh" at 97699h (pp_arm: the purse arms the pointer and leaves by 9772Bh), the name "push ds / push
    2D08h" ("TURN UNDEAD") at 975CBh and 97702h (pp_text).
  - **The button's cache** DS:2B9Ah keeps a member's button: it is let go when the purse was shown, or a cleric viewed next shows the purse.
  - The sheet's far pointer for the member shown is DS:1429h; the fight word is QS_FIGHT_SEG 3C10h +19h.
- **The pointer**: the sequel's mode DS:1440h 2 is the look pointer (SL's 2 is a pick-pocket pointer of its own); a click with it runs the talk routine 630F0h
  (SL's 5ECD0h; its end 6373Fh), patched at 630F8h (pp_hand: an armed pick asks the Loader and shows its answer through the overlay frame, as unlook's window).
  A right click (mode 1) disarms (probe_pointer's pp_disarm). The thing under the click: the combatants' kinds at 388h:C33h (2 a creature).
- **The Loader's side**: `_answer_pick` under itemgate (the NPC's item-list head made writable), SL's `pickpocket.attempt` with the sequel's layout:
  LIFTABLE_TYPES/NAMES and OWN_POCKETS empty, and `pocket_sized = ravlog.rav_pocket_sized`, since **the sequel's item types have no weight** (the byte at raw
  +2, SL's word +4, is 0 for its dagger, long sword, shield and armour): without it a long sword came out of a pocket.
- **Testing it**: `RAV_PICK_ROLL=N` on `ravdice.py` fixes every pick's d100 (1 a success, 100 caught). The header's words from +2000 (on, seq, reply, who,
  thief, taken, text offset, shown, armed, late): late counts picks the Loader didn't answer in time (0 in the play). The purse is ICON 3048 in the Loader's
  RESOURCE copy.
- **Whom to rob** ([log](logs/2026-12-16-pickpocket-lights.md)): Notaku. `ravgo.py y 1224 x 296 y 936` from `ravager-after-ambush`, then U, Ar'Anda's portrait
  (67,56), the purse (156,145), Notaku at game (159,17). He carries the Loader's torch and lantern after its top-up. The Caravan Master answers `NO LINE OF
  SIGHT` from the street: he is inside the stall.

## Spell arrows

DSCLOG2's SPELL ARROWS puts Shattered Lands' arrows buttons on the sequel's USE screen through PICK POCKETS' sites (180 to 185) and site 240. What came after is
on the Loader's side alone ([log](logs/2026-11-27-ravager-arrow-leftovers.md)).

From [this log](logs/2026-11-27-ravager-spell-arrows-made.md) where no other is named.

- **The places beside Turn Undead's**: WIND 11500 is the same in both games. Turn Undead is APFM 2BEFh at (148,129), and the spare places 2BE7h to 2BEAh (index
  1Ah on) right of it take the second to fourth buttons. On the screen the first sits at (157,147), the second at (176,147), as in Shattered Lands.
- **The routines they call** are reached through the selector table at file (45E8h x 16 + 5200h) + selector, segments less the load segment:

  | Selector | Segment | What |
  |---|---|---|
  | 4D8h | 45C9h | the USE window |
  | 370h | 3E71h | the frame; USE_WHO at :0B44h |
  | 5B0h | 46BDh | the button register stub, entry 4Dh |
  | 128h | 28FFh | the chunk load, :4ABh |
  | 698h | 47C1h | the USE overlay's stub: the handler entry 66h (9756Eh), the draw entry 6Bh (97743h) |
  | 1D0h | 344Ch | the free, :92h |
- **Closing**: site 240 at 9659Eh (`cmp dword [2B9Ah],0`, the button cache's test as the screen closes) lets the extra buttons' icons go.
- **The known spells**: selector 320h (load + 3D62h):39Ch + 15 x member, bit n for spell n (Chill Touch 3, Shocking Grasp 10, Vampiric Touch 38); wizard slots
  left at DS:4469h + 22h a member (ravlog's SLOTS_LEFT).
- **The arrow**: a 17h-byte item of type 6, power the spell + 1, name 256 + 42 + row (ravager.mod_name 16Ch + row), object 22616/22618/22620
  (ravitems.own_object of SL's pictures 2616-2620), in OBJEX2.GFF with no transfer needed.
- **Testing it**: the header's words from +2098 (on, seq, reply, who, row, shown, late, drawn; [the reader](logs/files/2026-11-27-ravager-spell-arrows-hdr.py)).
  `RAV_NO_ARROWS=1` on `ravdice.py` turns the buttons off (the control), and `RAV_SKIP=spell_arrows` leaves the objects out of OBJEX2.GFF (no buttons either).
  - The arrows go to the pack when the quiver holds other arrows: [the quiver edit](logs/files/2026-11-27-ravager-spell-arrows-quiver.py), or the inventory
    screen, swaps them in for a shot.
  - After a shot the game says "Out of ammo" when the stack holds fewer than the round's shots: its own cut, not the Loader's.
- **A new game's party for it**: the title menu forgets the party at each start of the sequel (START GAME with no one ADDed plays the ready-made four). ADD them
  again: the roster keeps a new character.
  - A new 6/6 Spellarcher with three roster members loses the Draxans' ambush under Computer Control, and wins it with 250 hit points (a test edit, [the
    script](logs/files/2026-11-27-ravager-spell-arrows-hp250.py)). Computer Control's icons toggle, so a second round of clicks in the next fight turns it off.
  - The leader starts that game in the house west of the ambush's street (world 1072, 1322). `ravgo.py` can't leave it, but a click on the street (game 250,125)
    can. Then `ravgo.py y 1224 x 1839` and Right four times meet Tyr's thieves.
- **Starting arrows**: at DONE a new character's known wizard spells are already in selector 320h's bitset, so `ravarrows.starting_arrows` (from
  `ravkitstart.fine_bow`) reads the picks there and swaps the plain arrows (type 6) for 24 of each touch spell's arrows, the first in the quiver.
- **Strays**: `ravarrows.return_strays` (RavDiceLog._strays_pass) uses spellarrows.return_strays on the sequel's names (299-301), with the map-up word DS:0DABh
  (1: the map) for SL's inventory_up: nothing moves while a screen is up.
- **The item names**: the dice log named the Loader's own names (256 on) "item N"; `RavGameData.item_name` reads them from the table `_write_item_names` wrote
  (or ravager.item_names()).
- **The hover light**: Turn Undead's handler (9756Eh) draws its hover cases (975AEh, 975F3h) at `push word [2B9Eh]` (22h, Turn Undead's place), the press case
  at [bp-2], the button's own. `arrows_lit_on` and `arrows_lit_off` patch FF369E2B to FF76FE90 at 975B2h and 975F7h. `RAV_SKIP=arrows_lit_on,arrows_lit_off` is
  the control, never run so far.
- **The cast sound**: the sequel's sound routine is selector B8h:0A22h (a byte sound number, FFh none); the spell record's cast sound is +0Fh, the landing +16h.
  Chill Touch's and Shocking Grasp's are FFh, Vampiric Touch's 6Eh. Not played on a make (it would need DSCLOG2 code).
- **Shooting in a test**: the new Spellarcher's pack holds an Obsidian Dragonsbane +4 and its left hand a Longsword +1, which Computer Control takes up: give
  them to another member first.
  - With a foe beside it a member punches though a bow is readied, and Tab and Enter walk up and punch. Computer Control with no melee weapon shoots.
  - The game picks a shot's arrows before the round, so a stack swapped into the quiver in mid-round waits.
  - A PRESS CONTINUE after a refusal shuts with a click on Continue (22,157), not Return.
  - Tyr's thieves leave the map after their fight, so a second shot test needs a new game.

## Its inventory, items and shops

- **To see the sequel's item report**, free a party item's record with a test edit (its +0 word 0: `logs/files/2026-11-27-ravager-item-watch-edit.py`). Two
  seconds on the dice log names the report in `obsidian-edition/crash-logs/` (git ignores it). An item of an ordinary type (an arrow, 6) freed says nothing.
- **The inventory by clicks** ([log](logs/2026-11-27-ravager-item-watch.md)): Ar'Anda's left hand (173,90), missile (65,50), right hand (65,91), arm (66,70),
  chest (173,70); the backpack's cells from (196,27), 18 down; DROP (206,135). The portraits are at x 30, y 25, 71, 117 and 162. The USE screen opens from the
  top-left icon (22,17), and there the inventory is (75,171). View Character is (170,188) on the inventory.
- **Notaku's shop by clicks**: SELL (292,164) with an item on the pointer first, TAKE IT (145,92), the list's first place (253,88), MORE (255,164). The list is
  drawn one change behind, so read `ravshop.py shop` before buying. From `ravager-after-ambush` at y 1224, x 296, y 936 with the look pointer up, Notaku is at
  (175,16) and his Look box's talk button at (195,66). The keys 3, 1, 3, 2 then open the shop ([log](logs/2026-12-27-item-prices.md)).
- **An item's AC** ([log](logs/2026-11-29-docs-pictures-bracers.md)): read the inventory panel's `AC:` line (with `ravdice.py` attached) after another portrait
  and back, twice. An item's slot byte (+13h) written in memory moves it (0 the arm slot, 14 and up the pack). Read each step right after its edit: a save left
  open in the inventory can run on into a fight.
- **A one-use scroll's spell icon out of a fight** gives a casting pointer that finds no valid target. A right click ends it.
- **A defiler for a test** ([log](logs/2026-11-27-ravager-defiler-scrolls.md)), with `RAV_DEFILER_CHANCE=100`: `startat.py --rav 0x34 45 32` is the Pyramid
  (RGN034), among its five Defilers (creatures 15, 17, 21, 22 and 23, object 363 in the running game).
  - **In a smaller fight**, give one of Tyr's ambush's Draxans (creatures 25, 26, 29 and 31 in the fight; 5, 7 and 8 are the street's) the Defiler's object
    (`logs/files/2026-11-27-ravager-defiler-crobj.py 25 369`) and start the dice log again: a running log keeps its answer for the fight.
- **Mod items in the inventory** ([log](logs/2026-11-29-leather-bracers.md)): an item held over another portrait goes to that member. A mod item's box shows its
  name only with the dice log attached. A thri-kreen's arm slot refuses bracers ("THRIKREEN CAN'T USE"): `ravlevel.py set` (race 1) for a test of a druid's.
- **The Chitinward, armour for a thri-kreen only** ([log](logs/2026-11-30-chitinward.md)): `ravsetitem.py ITEM 19907:1 ITEM 19908:1 ITEM 19909:1` on held items
  (the greater set's objects, `ravgear.picture_object`). Thy'rokh is combatant 2 of `ravager-after-ambush`, Ar'Anda 0.
- **Backpack gear for a sequel member, for a test** (for the shop's S): `pickpocket.place` inside the dice log's `_items_writable()` (a slot number alone leaves
  the item in the worn list, which S never reads).
- **The sequel's shop prices need the dice log** ([log](logs/2026-12-02-shop-stack-price.md)): The sequel's rules words stay 0 until `ravdice.py` attaches
  (`ravshop.py helper`): a shop test without it runs the game's own prices.
- **An item type's damage** ([log](logs/2026-12-22-terror-blade.md)) is shots, sides, dice, in that order, at +7, +8 and +9 (Shattered Lands' +0Bh, +0Ch, +0Dh).
  The first counts for missiles only: `02 04 01` is 1d4, not 2d4.
