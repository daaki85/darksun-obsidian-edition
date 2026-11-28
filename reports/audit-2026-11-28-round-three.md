# Audit, round three (2026-11-28)

The code audit (the project's thermo-nuclear code quality review) and the documentation review over
everything merged into `obsidian-edition` since round two (PR #314): #315, #316, #317, #318, #319,
#320, #321, #322, #323, #325, #326, #327, #329, #330, #331, #332 and #334. The rule for both games
(each change in Shattered Lands and in Wake of the Ravager where it applies) was checked for every
change. Fixes are in this branch, `claude/audit-round-three`.

## What was read

- The diff of `obsidian-edition/dsloader/` and `obsidian-edition/dos/` from #314's merge to #334's:
  `ravager.py` (+408 lines), `ravlog.py`, `ravspells.py`, `scriptfixes.py`, `sfxvolume.py` (new),
  `launch.py`, `gamepatch.py`, `startgear.py`, `defaultparty.py`, `game.py`, `gpl.py`,
  `shared_routines.inc`, the new routines' headers and bodies in `dsclog2.asm` (the Whirlwind sites,
  DV_*, MS_*, AMMO_*, SAVE_*) beside their Shattered Lands copies in `dsclog.asm`.
- The docs those PRs touched and the pages that describe the same things: `RAVAGER.md` (its "Not in
  the sequel yet" list in full), `GAME-BUGS.md` (both sequel tables), `FEATURES.md`, `KITS.md`,
  `PLAYER-GUIDE.md`'s spell lists, `CHANGELOG.md`'s unreleased section, `PATCH-NOTES.md` and the
  manual pages made from them.
- Checked against the games' own files: Shattered Lands' damage routine (its `jnz` at 7B57Fh, the
  sequel's `jz` the bug), the intellect devourers' names in both games' OBJEX.GFF (none in Shattered
  Lands; in the sequel only "Int.Devourer" and "Int. Devourer" start with "Int."), the Healer's
  cosmos spells (`game.PRIEST6_MASKS`, `ravager.RAV_COSMOS_MORE`, DSCLOG2's `COSMOS_MORE`).

## Code: fixed in this branch

Each fix keeps behaviour: the Loader's patch lists are the same before and after (all 468 of
Shattered Lands', all 821 of the sequel's, compared whole), as are the sequel's switch sets and its
script fixes' names. The suite runs on both games' real files.

1. **Four copies of one file finder.** `launch._find_file`, `ravager._find_file`, `art._find` and,
   new in #322, `sfxvolume._find` were the same case-blind lookup. Now `dsloader/files.find_file`,
   used by the 16 modules and 4 tests that called any of them.
2. **The sequel's start copied three times.** #320 (Dark Sun Recompiled) added a third launcher, and
   #322 then added the roster volume to all three: the copies, the widened sheets and the volume are
   now `launch._prepare_wotr`, called by the GOG DOSBox, DOSBox-X and recompiled starts.
3. **A devourer known two ways.** The objects fix matched the two full names, and the Look box
   compared `rec[0x21:0x25] == b"Int."` at a hard-coded offset. Now there is one
   `ravager.is_devourer` (DSCLOG2's DV_IS rule, the name's "Int.", at `creature_field`), used by both.
4. **New as Okay built twice.** The sequel rebuilt gamepatch's `new_okay_*` and `ammo_okay_*`
   patches by hand and read gamepatch's private `_OKAY_JUMPS`. Now `gamepatch.new_as_okay` and
   `gamepatch.ammo_okay` take the compare's bytes (SL's at +1Ch, the sequel's at +14h).
5. **`objects_fixed` grew three copy-pasted blocks** (Xarax's potion, the devourers, the crystal
   rod). Now they are one loop over `ravager.OBJECT_MENDS`.
6. **Magic names in `ravager.skipped`.** `"ww_setup", "ww_gate", "ww_draw"` are now
   `ravspells.SWITCHED_PATCHES`, beside the patches they name.
7. **A magic address in ravlog.** Whirlwind's range read its area's table through
   `(load_seg + 0x45E8) * 16 + 0x3D0`. That is now `ravspells.WHIRL_AREAS_SELECTOR`, said where
   DSCLOG2's WW_SETUP points it.
8. **The funnel's colours read the regions again.** `write_objects` had its own loop over
   `RGN*.GFF`, which missed lower-case names, beside `ravitems.region_palettes`, which doesn't. The loop
   now uses `ravitems.region_palettes`. `ravui.region_palettes`, a pass-through to it, is gone.
9. **Small fixes.** `_party_pass` read its own `_party_changed_at` through `getattr` with a `None`
   fallback, although `DiceLog.__init__` always sets it. `ravager._text_name` was an identity wrapper.
   The multi-shot comment sat above the devourer patches, not its own. Two imports were unused
   (`ravspells`' `os`, `icons`' `art`).

## Code: recommended, not done here

- **`ravager.py` is 2,746 lines, 408 more than at round two.** Most of the growth is script data:
  `POTION_CLOCK`, `RACE_SEX`, `TEXT_FIXES`, the ambush and potion fixes and their helpers, about 330
  lines that only `script_fixed` reads. Moving them, with `SCRIPT_FIXES` and `SCRIPT_DETOURS`, to a
  `ravscripts.py`, and the object mends to a `ravobjects.py`, would take about 600 lines out. Many
  tests read these names through `ravager`, so this needs a PR of its own. It joins the three
  restructurings held since round one.
- **The hands fix is bolted into `_party_pass`.** It has its own clock, its own once-a-load
  bookkeeping and its own writable window, all inside the specs pass. Like #317's walkers, it could be
  its own entry in `RavDiceLog.PASS`. `defaultparty.rav_hands_due` also repeats
  `startgear.weapon_hand`'s shield test.
- **`dsclog2.asm` is 28,168 lines (+1,183).** The archer's fix (AMMO_CAP, AMMO_TURN, AMMO_OKAY) and
  SAVE_SUM are separate code in each helper. That is fair: the frames differ (`[bp-8]` against
  `[bp-0Ah]`), the returns differ (`iret` against `retf 2`), and SL's has the second foe and the size
  rule. Only SAVE_NAT is shared. Nothing to change, but a future fix to one must be checked in the
  other.
- `game.SPEED_EFFECTS` encodes the speed as the strings `"x2"` and `"/2"`. That is a nit.

## Both games

| Change | Shattered Lands | Wake of the Ravager |
|---|---|---|
| Engine fixes port (#315, #317): Scare, natural 20, the quiver, New as Okay, script buffer, least scores, DAM speed, stuck walkers | had them | ported |
| Race and sex in talk, typos (#318) | had race/sex; 25 typos fixed | 17 reads, 56 typos |
| Sound effect volume (#322) | 79 in DOSBox-X only (its MIDI music needs no more) | full in both emulators |
| Walkthrough bugs (#323): protection halving | not needed (SL's `jnz`, checked in its DSUN.EXE) | fixed |
| Detonate at a level up | **not checked**: SL's list routine is different code, not found by its bytes | fixed |
| Weapons' charges on a hit (#331) | not needed (SL's hit casts with no use) | fixed |
| Energy Containment / Control | fixed | fixed |
| Several shots cancelled after a shot (#332) | fixed | fixed; a recast too (SL crosses the icons out instead) |
| Whirlwind, Restore Youth, 6th-level spheres, Produce Fire 1d6, Water of Life | the rule's source | as Shattered Lands' |
| Intellect devourers (#332, #334) | none in the game (its OBJEX.GFF checked) | the Monstrous Manual's rules |
| Xarax, the ranger's ambush, the crystal rod, Terrannus's hands, furniture (#319) | the sequel's own | fixed |
| Outfit colours round 2 (#326) | yes | yes (the same layers) |

The one open point is **Detonate in Shattered Lands**. Whether SL's level-up list skips the first
power, as the sequel's did, needs a psionicist's level up played in Shattered Lands (or its routine
found by reading the code). It is not on the gap list until someone knows it is a gap.

## Docs: fixed in this branch

- **"Not in the sequel yet" was stale.** Its Spells line still listed "a Healer cleric's two more
  cosmos spells (Heal and Restore Youth)". #331 put Restore Youth in the sequel and in DSCLOG2's
  `COSMOS_MORE`, and Heal is a druids' spell there, so a Healer has had both since then. The line now
  names only Sunstroke's heat. The same claim was fixed in `FEATURES.md` (ages; 6th-level priest
  spells) and `KITS.md` (Healer, twice). The rest of the list was checked against the code and still
  holds (outfits' worn gear, cahulaks, chatkcha DAM, the quests, the fight's music).
- **`CHANGELOG.md` had no entry for five merged PRs**: #315 and #317 (the engine fixes ported), #326
  (outfit colours round 2), #325 and #330 (playtest tools). They are added in merge order.
- **`PATCH-NOTES.md` stopped at #322.** Shattered Lands' own new fixes (Energy Containment, several
  shots, 25 typos) and the sequel's since then (the spells as Shattered Lands', the reported bugs,
  the devourers, Terrannus) are added, in the notes' style. `patch-notes.html` and the manual pages
  were made again.

## Docs: noted, not changed

- The manual's links into `reports/` point at the `v2.19.2` tag, where this month's reports don't
  exist yet. They work once the next release is tagged, because the generator links to the release
  being made. No change.
- In `GAME-BUGS.md`'s two sequel tables, the rows this round added or changed were checked against the
  patches and DSCLOG2's sites: energy, several shots, the quiver, the least scores, the walkers, the
  DAM speed and the walkthrough's bugs. Nothing was wrong.
