# A click skips Shattered Lands' opening logos at once

**Under test:** the owner's report that a click on SL's opening splash (the SSI logo) doesn't skip
it, where Wake of the Ravager's intro skips at a click. Branch `claude/sl-splash-click` (on top of
`claude/party-spread-free-squares`, #414, for the site numbers), DSCLOG's new CINE_WAIT (site 141).

**Build:** start.sh's patched game, DSCLOG.EXE built from the branch. No save (the intro and a new game).

## Why

- Stock (the branch before the change): clicks at 1, 2, 3 s on the SSI logo, the logo stayed to its
  end (about 5-6 s), then the whole intro was skipped. Space at 1 s: the same. So the click and the
  key were seen, but only after the hold.
- Where the game waits (the freeze report's TICKS read live, `dsloader.freeze.ticks`): all 16 notes at
  an overlay address whose code is DSUN.EXE 927BBh, the scenes' wait opcode (927A1h: BX ticks, a busy
  loop on the timer's count, no event read). The step check (929F5h, DSCLOG's CINE_STEP) runs only
  after each opcode.

## The change seen

- No click: SSI logo about 6 s, the AD&D logo about 6 s, the title: as before (timing unchanged).
- Click at 1 s (DOSBox's first click only takes the mouse) and 2 s: the logo ended at 2 s.
- Clicks at 1, 8 (on the AD&D logo) and 14 s: the AD&D logo ended at once.
- Space at 2 s: the logo held to its end, then the intro skipped (keys as before: the queue is only
  read at a step).
- A pending click (clicked at 30,30 on the menu), then S: the king's decree shows and stays.
- topartyfight.sh: START GAME, the opening, the arena gate, to the fight's first round: as before.
- The grey screen of about 5 s between the skipped logos and the main menu is the stock game's too:
  the music changing (a 5,000 fade the game waits out), not a scene. The owner asked to shorten it:
  `music_fade` makes the fade 1,000. Clicks at 1 and 2 s: the logo ended at 2 s, the grey screen
  about 1 s, the menu up by 4-5 s (was 10 s). topartyfight.sh to the arena fight again: as before.
  The music itself goes to General MIDI here (no ALSA sequencer), so the fade wasn't heard: the
  owner to listen.
- Start-up tests on both games' files: 3 passed. The whole suite: 3,402 passed, 303 skipped.

## On the recompiled program

- Built from the branch's helper (`tools/build_mod.sh`), started by hand from its repository.
- No click: SSI logo about 7 s, then the AD&D logo. Click at 3 s (its first click counts): the logo
  ended at once, the main menu after the music's grey screen. No `no function at` in its log.
- Entry lists not saved: `tools/converge_mod.sh` on this helper (recompiled at #33) still ends the
  arena and pens runs with garbage addresses after the arena click at 100 s, the crash recompiled #33
  reports for #414's helper (00bf6e62, left out there: a port fix, not lists). The intro and the
  click skip run clean.

No new area, so no water to note.
