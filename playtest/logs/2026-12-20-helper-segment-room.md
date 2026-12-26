# 2026-12-20: room in both helpers' segments (six low-risk moves to the tails)

Under test: branch `claude/helper-segment-room` (Daaki's pick of the memory pass's low-risk list). Both
helpers' 64 KB segments were 16 bytes past their test's margin (DSCLOG `kept_end` 65,264; DSCLOG2 `IMAGE_END`
63,472). Moved:

- DSCLOG: `NS_PATCHES` (the new spells' record changes) and `EF_KINDS` (the weapon kinds' names) to the tail,
  `EF_KIND_TEXT` copying the name asked for into `EF_KIND_NAME`; `WHIRL_TICK` through `TAIL_GO` (its closing
  `jmp dust_nudge` now carry set back to the stub). 640 bytes freed: `kept_end` 64,624.
- DSCLOG2: `EF_KINDS` to the tail with an `EF_KIND_TEXT` of its own, `XP_FIXES` to the tail (FS), `WC_ARCHER`,
  `PSI_ASK` and `TOME_READ`'s reading through `TAIL_CALL` (GS the segment). 896 bytes freed: `IMAGE_END` 62,576.
  PR 1187 (merged the same evening) had moved `WC_ARCHER` the same way, line for line; on top of it this
  branch frees 720 bytes: `IMAGE_END` 62,656, 832 past `MARGIN`. DSCLOG after the rebase: `kept_end` 64,608,
  672 past its margin.

## Old and new side by side (unicorn)

[files/2026-12-20-helper-room-equiv-sl.py](files/2026-12-20-helper-room-equiv-sl.py) and
[-rav.py](files/2026-12-20-helper-room-equiv-rav.py) (with [-lib.py](files/2026-12-20-helper-room-equiv-lib.py)) run
each moved routine in the build before and after, on the same random game memory and registers, and compare
the registers, the flags the callers read, the game's memory and the helper's variables:

- SL `WHIRL_TICK`: the same in 200 cases (186 turned a funnel and went on to `DUST_NUDGE`, 14 returned); its
  caller pops the flags, so they aren't compared.
- SL `NS_SETUP`: the same in 120 cases, but for words that point at the new spells' names (the names are where
  they were in the segment less the bytes moved before them: compared as the same label).
- SL `EF_KIND_TEXT`: all 22 names the same, every other register kept.
- Wake `WC_ARCHER` (300 cases, 20 reaching a caster), `PSI_ASK` (300), `TOME_READ` (300, as an interrupt's
  handler back through IRET: 13 tomes read): the same. The game's far pointers are kept off the helper's
  image (else a random pointer reads the helper's own bytes, which moved).
- Wake `EF_KIND_TEXT`: all 22 names as the old table had them.

The whole suite: 4,475 passed. `test_ravspecialize.test_effects_names` now reads the names in the tail.
`test_codex_832_835`'s two subtests fail the same way before the change (the container's game folders).
Start-up tests on both games' files: 6 passed.

## Shattered Lands in DOSBox

The build in memory: `buildcheck.py` (EXE 81,568 bytes; `label_put`'s lone DIFFERS is the live `lp_v`
after its stub, as before). `fountain-user`, the ambush:

- Jenna's turn, E: the Effects screen, KIT: STALKER, EXPERT IN LONG SWORD, BOW (the names from the tail).
  ![](img/2026-12-20-helper-room-sl-effects.png)
- Ester made an air priest 12 in memory (`sheetbyte.py 2 0x22 5`, `spellsetup.py 2=12`; never saved): her
  6th page HEAL, HARM, BLADE BARRIER, WHIRLWIND, RESTORE YOUTH; Whirlwind on the Templar (240,128, the
  panel hidden first: L). The dice log: "Whirlwind damage: 2d8", Jenna's save failed, "swept off its feet:
  loses its next turn". The funnel turns (six frames of 222 grabbed in 6 s).
  ![](img/2026-12-20-helper-room-sl-whirlwind.png)

## Wake of the Ravager in DOSBox

`ravload.sh ravager-roost`; `ravtail.py`: tail_paras F47h, as built. The party has no weapon specs and the
rules word read 0, so for a look (memory only) the specs were written in the packed form
([files/2026-12-20-helper-room-setspec.py](files/2026-12-20-helper-room-setspec.py)) and RULE_SPECIALIZE set
([-ravrules.py](files/2026-12-20-helper-room-ravrules.py)): Gerakis SPECIALIZED IN TWO-HANDED SWORD (the longest
name, 18 letters, whole), TRIKAL; Thy'rokh MASTER OF QUARTERSTAFF, SPECIALIZED IN BOW, DARTS.
![](img/2026-12-20-helper-room-wake-effects-gerakis.png)
![](img/2026-12-20-helper-room-wake-effects-thyrokh.png)

Not played: the tome, the spell arrows and the psionicists' picks (each needs a transferred party in a fight
or the creation screen); their unit tests (`test_ravprotect`'s `test_tome_read` and `test_spell_arrows`,
`test_ravlevelcap`) and the side-by-side runs above cover them.

## Dark Sun Recompiled

The helpers after the rebase onto 1187 (DSCLOG md5 5c6cf0f8, DSCLOG2 688864f0) built into the program
(`tools/build_mod.sh`, both games) and converged clean in round 1 each (darksun-recompiled `entries/ds1o-5c6cf0f8`,
`entries/ds2o-688864f0`). On the program with the Loader's dice log: SL `fountain-user`, the ambush played to its
end (`fightout.sh`, 11 passes) with Jenna's Effects screen on the way and Whirlwind's tail turn running on every
pass of the map's loop; Wake `ravager-roost` (`DS_WIDE=0`), Gerakis's Effects screen (TWO-HANDED SWORD, TRIKAL).
No `no function` in `dsun.log` in either. Not done there: a rest (`resthere.sh`'s ring is at DOSBox's screen
places, and `loadsave.sh` with `DS_WIDE=0` left SL on an empty VIEW CHARACTER screen) and the sequel's fights.
![](img/2026-12-20-helper-room-recompiled-wake-effects.png)

Learned: `untilturn.sh` waits out every turn not in `PARTY` (default another party's names): with
`fountain-user` give `PARTY="Lex|Jenna|Seneca"`. `ravload.sh`'s game had rules 0 (no settings.json in the
container): a rule's screen needs its bit set for the look. On the program, `ravclick.py`'s relative moves
stick after the first click (the pointer stays where it went): `ravclick_recomp.py` moves it absolutely and works,
with `DS_WIDE=0`; with the wide view on, neither moved the sequel's pointer.
