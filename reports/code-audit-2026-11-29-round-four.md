# Code audit, round four (2026-11-29)

The project's thermo-nuclear code quality review (`.claude/skills/thermo-nuclear-code-quality-review`),
followed in full, over everything merged since round three ([its report](audit-2026-11-28-round-three.md),
PR #335): the mod's #336 to #375 into `obsidian-edition`, and Dark Sun Recompiled's #19 to #24 into its
`main`. Round three's report and the skill are the instructions this round followed. The rule for both
games was checked for each finding. Fixes are on `claude/code-audit-round-four` in both repositories.
The documentation review is a separate thread's work.

## What was read

- The mod's `dsloader/` diff from #335's merge to #372's (3,966 lines in, 1,109 out): the new modules
  (`namedicons.py`, `ravglow.py`, `ravicons.py`, `ravobjects.py`, `ravscripts.py`), and the changes to
  `ravdress.py`, `ravfigures.py`, `ravlog.py`, `ravkitstart.py`, `ravshine.py`, `ravtransfer.py`,
  `savepages.py`, `icons.py`, `keywatch.py`, `labels.py`, `launch.py`, `__main__.py` and `dosboxx.py`.
- The helpers: `dsclog.asm` (+125 lines), `dsclog2.asm` (+912) and `shared_routines.inc`: the labels'
  edge worked out by LP_VROW, the copies' table sized by name, T_BACK and CR_BACK, the weapon of choice's
  words, the Elementalist's second sphere in DSCLOG2's tail, the sequel's page buttons and MSG_SHOWN.
- Dark Sun Recompiled's runtime and tools: `runtime/main.c`, `modules.c`, `picker.c`, `dsmodule.h`,
  `module_fast.h`, `tools/build_game.py`, `entries_carry.py`, `package_release.sh`, and the release job.

## Fixed in this branch

Each fix keeps behaviour, checked as well as the tests: the outputs were compared before and after.

1. **The sequel's worn gear was Shattered Lands' rule copied.** #351 added `ravdress.worn`, the
   30 lines of `sprites.worn` again (slots, the empty quiver, what counts as magic, the Veiled Robe's dye,
   the magic armour's bits), with two differences: how an item's type and material are read, and how its
   glow is. Now `sprites.worn_gear` is the rule, and the two games give it only their readers:
   `sprites.worn` (the item's own type, its type record's material, the Loader's named blades) and
   `ravdress.worn` (the sequel's type as Shattered Lands', `gear_types`). `sprites._magic` takes the
   Shattered Lands type. Both old functions and the new ones gave the same answer for 12,000 random
   parties (a script, not kept, on both games' object files).
2. **Five copies of one offset mend in `ravfigures.object_chunks`.** The empty throne, Tyr's
   tavernkeeper (#370's), Kovar's shackles, Utella's loom and the wall fixtures each had the same eight
   lines: the record there, its picture and offset the game's, the art the mod's, then the offset
   written. They are now one table, `OFFSET_MENDS` (`OffsetMend`: object, picture, offset, new offset, a
   test of the art), and one loop (`_offsets_mended`, a group moved together or not at all, as the Tyr
   bed's two pieces). A new mend is one line. `object_chunks` gives the same 822 chunks, byte for byte,
   from the sequel's OBJEX.GFF.
3. **The sequel's monster powers named by a copy of Shattered Lands' routine.** #368 gave
   `RavGameData` its own `_power_name`, `GameData._power_name` again but for reading the effect by name.
   Now `GameData.sl_power_effect` is that one difference (the effect in Shattered Lands' numbers; the
   sequel's override finds it by name) and the copy is gone.
4. **Smaller things.** `ravdress.GEAR_FIXES` named the bracers' type as the string `"BRACERS_TYPE"`,
   read back with `getattr`: it now holds `game.BRACERS_TYPE` (not one a layout rebinds). A comment on
   the thri-kreen had slid onto `BUILT_KEPT`'s line. `ravlog.rav_arrows` ran into `RAV_LEATHER` with no
   blank lines. `keywatch.forget` now forgets a held key too, not just the buffer's tail.
5. **Recompiled: `runtime/main.c` went past 1,000 lines** (625 before #20, 1,013 after #24), the
   skill's first rule. The games' modules and the builder (the KNOWN stand-ins, `module_dir`,
   built-from.txt's stamps, `games_init`, `run_builder`, `build_module`, the Build it box) move to
   `runtime/build.c`, with `runtime/build.h` for what `main.c` uses. `main.c` is 744 lines: finding the
   games, the mod and its Loader, the picker and `main`. It builds with no new warning, and a headless
   start from an unbuilt game ran the builder through the moved code.
6. **Recompiled: `DS_BUILD_ARGS` on Windows** was put straight after the last argument's closing quote
   (`--out "x"--foo`); Linux puts a space first. Windows now does too.

## Recommended, not done here

- **`ravshine.icon_of` is the sequel's canonical "object's icon" helper, but `ravglow.chunks`' `picture`,
  `ravglow.sl_runs`, `ravdress.item_glow` and `sprites.item_glow` each read OJFF's icon word themselves.**
  They also guard a short record, which `icon_of` doesn't. Giving `icon_of` that guard and using it in
  all four would remove the copies. It is left for the next figure or glow change, since each reader's
  fallback differs (none, the blue glow).
- **`ravkitstart.kit_member` walks the worn items twice** since #352 (the second pass for a forbidden
  weapon in the backpack). It is clear enough, but the function is long; a `_forbidden_left(...)`
  step would read better.
- **`savepages.LOOKS` is now read only by the tests** (the colours come from EXIT's own picture,
  SAMPLES), and `WINDOW`, `EXIT` and `PAGES` are kept as aliases of `SHATTERED`'s. Fine for now; the
  tests could read `SHATTERED` and the aliases go.
- **`launch.RECOMPILED_NOW` is a module global set once by `--recompiled`**, so a Loader window started
  by Dark Sun Recompiled's picker starts the recompiled program for every game it starts, whatever the
  Options tab says. That is what the picker asks for, but it means the Options tab's engine choice
  does nothing in that window. Worth a line on the Options tab, or a per-start argument rather than a
  global, if users find it confusing.
- **DSCLOG2's EL_MARK reads its caller's CX** (EL_MARKS's loop counter, 4 down to 1) to find the row's
  mark. DSCLOG's does the same. It works, but the contract is hidden: worth a comment, or the row passed
  on the stack, the next time either is touched.
- **LP_VROW is run once a row in each of the four planes**, so each row's three-row mask is worked out
  four times. It is 4 dwords a row and runs only while a label shows, so it costs nothing that matters;
  noted in case the timer's budget ever gets tight.
- **The recompiled release's guard** (`package_release.sh`) refuses images, modules, translated code and
  game files by name. The top-level `dsun.exe` is trusted to be the one built with `GAME_BUILDS=none`
  just before. That holds as the script is written; a check that it links no game (its size, or a
  symbol) would make it hold if the script changes.

## Checked and fine

- **File sizes.** No mod file crossed 1,000 lines this round. `ravager.py` went down by 297 lines (#340's
  split), and the rest grew by at most 27 lines (`ravlog.py`, `launch.py`). Recompiled's `main.c` was the
  one that crossed, and it is fixed above.

- Recompiled releases still carry no game code: the program is built with no game, the builder
  folder holds only the project's tools, the lifter, headers and free tools, and `entries/` holds
  addresses, not code. The release job uploads only that folder.
- LP_VROW's edge is the Loader's old edge mask exactly (the tests compare them), and its reads stay
  inside the slot (16-byte rows, dword steps to 12). The copies' table's new `times -(...)` line is a
  build-time length check.
- `label_stamp` keeps all 32 bits (#368's PUSHAD) in both helpers; `RavDiceLog`'s squares key uses
  `keywatch.pressed`, so a held R is one press.
- Both games: the worn-gear rule, the figure mends (the sequel's alone) and the power names were
  checked in each game's tests and on each game's files.

## Tests

The mod's suite on both games' real files (DSUN_SL, DSUN_WOTR and the files' variables set), and the
start-up tests (`tests/test_start_files.py`), before every push. Recompiled: built on Linux with
`GAME_BUILDS=none`; CI builds Windows.
