# 2026-12-06: the party stuck after learning a scroll's spell (Recompiled)

Daaki's video (Recompiled, wide view, the slave pens): Cermak learns Wall of Fog from a scroll on the inventory
screen ("YOU LEARN THE SPELL"), goes back to the map through View Character, and no click walks the party; the
pointer moves and the view scrolls at the edges.

## Reproduced

- **DOSBox** (`pens-after-arena`, `scrolltest.py give`, I, Cermak's portrait 20,106, his first scroll's box
  195,27 right, its icon 288,20 with a slow press): the message, Escape, a click on the floor: the party walks.
  The View Character way back (its icon 168,187, RETURN TO GAME 266,170) walks too.
- **Recompiled** (the same save, `PT_TARGET=recomp`, `SDL_RENDER_DRIVER=software`, the window made 960x540 and
  driven by window pixels: Cermak 70,280, the scroll 402,102 right, its spell icon 897,90, the map 400,240): after
  the learn, Escape, no click walks, the pointer the red no-walk ring even over the floor, and right-clicks no
  longer cycle it. Opening and closing the scroll's box without learning, then walking: fine. `DS_TRACE_MOUSE=1`
  shows the game's handler getting each click ("handler ev=02 at 106,80"): the clicks arrive, the game ignores them.
  The game's event queue (DS:3CD8h..) was empty and whole.

## Cause

A helper built with BOX_NUDGE off (probe_tick clearing `box_nudge` and calling nothing) walked after the learn: the
nudge was it. In the lifted helper (`build/ds1o/gen`), BOX_NUDGE's `push cs / call mouse_event` is a near call that
expects its way back (B89Fh) in `cpu->ip`, but MOUSE_EVENT ends in RETF, whose lift turns a real return address into
0FFFFh; the caller took that as "went on elsewhere", left through its resume block, and skipped its `pop es / pop ds /
popa / ret`. The timer's code (PROBE_TICK, then the game's timer handler) ran on with the nudge's registers and
stack, which left the game unable to move the party. (`dsun.log`'s "sent on to B010:D8C1/B865" lines were what the
miss looked like; B865, line_cleared's, is caught by its own function's resume block and harmless.)

## Fix

BOX_NUDGE calls MOUSE_EVENT's GIVE (`call mouse_event.give`, a near routine ending in RET), which calls the game's
handler as MOUSE_EVENT did; nothing else of MOUSE_EVENT's matters for a move with no button changed. Same size
(78,944 bytes). Test: `test_interrupt_hygiene.TickTests.test_nudge_calls_the_handler_part_near` (fails on the old
helper).

## Checked with the fix

- **Recompiled** (rebuilt with `tools/build_mod.sh`): the learn shows YOU LEARN THE SPELL on the line under the
  paper doll a second later, the pointer not moved; Escape; the party walks (leader 1672,344 to 1624,328).
- **DOSBox**: the same, the message on the line, the party walks.
- **Kalzith's talk on Recompiled** (Daaki's freeze report, the same session, after five "Show us what you have"
  and Farewell): `selling-junk-user`, the talk pointer on him (two right-clicks over him), Talk (window 492,236),
  1, the lines clicked through, then five rounds of 1 (Show us what you have), the shop's exit icon (773,467), and
  Farewell: "Come back when you've earned some coin.", back on the map, the party walks. No freeze with the fixed
  helper.
- `pytest tests` (3737 passed) and the start-up tests on both games' files (5 passed).
