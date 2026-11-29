# 2026-11-29: the kept bugs of Shattered Lands Enhanced, the fixes we lacked

Under test: four fixes written from DSUN.EXE after reading Enhanced's list of the original's bugs
(reports/enhanced-kept-bugs-2026-11-29.md): the free attack's striker and mover (`free_attack_striker`,
`free_attack_mover`), a creature sent to another (`order_target_x`), the recent spells' panel
(`recent_psionic`, SL only) and a talk menu's paging (`menu_page` in SL; `menu_page_up` and
`menu_page_down` in the sequel).

## Shattered Lands

- Built and checked in place (`buildcheck.py`): every patch applied.
- `pens-after-scar`, Kurzak's talk: the list paged down once, DS:1F0Bh read 1. Goodbye, talked again:
  1F0Bh 0 at the open, the first line at the top. The game alone kept 1 (the menu opened one line down).
- The recent spells' panel: statically only (the routine 55F4Fh asks about the power before its icon's
  offset now).
- The free attack: not seen. Its "may react" mark (348h:231h + index) is set only when a computer
  creature ends its turn beside someone with its attack unused (57F1Fh). In Pehtucl's ambush the guards
  shot from range, none got the mark, so no free attack fired, with the fix or without. Statically: the
  actions routine is now asked about the creatures' handles.

## Wake of the Ravager

- First try: a patch at 883A0h (the menu's opening) moved a `mov ax,480h`. Reyhan's talk froze at its
  menu. A control with that patch left out (RAV_SKIP) talked as usual: the overlay's fix-up of that
  segment word landed on the moved bytes. A hung DOSBox here ignored SIGTERM: `kill -9` by its pid.
- Second try: the paging blocks themselves (88BC2h, 88C30h), each move counted from the menu's first
  line (6321h). Reyhan's talk opens, pages and closes as usual. The paging is held by an emulated test
  (`tests/test_menu_paging.py`, unicorn): the same as the game's within one menu for every count 0-19,
  and a new menu after a stale page starts from its first line.
- Keys: `xdotool key --window` delivers nothing in the sequel's window; windowfocus, then key.

## The tests

`DSUN_SL=/tmp/playtest/inst DSUN_WOTR=/tmp/playtest/rav python3 -m pytest obsidian-edition/tests/`:
3,522 passed, 158 skipped (the start-up tests among them).
