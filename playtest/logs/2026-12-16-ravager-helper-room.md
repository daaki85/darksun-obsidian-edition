# Room in Wake of the Ravager's helper (2026-12-16)

**Under test**: DSCLOG2 with `PROT_SCAN`, `CON_SHARE` and `WS_BUILD` moved from its segment to its tail (branch
`claude/ravager-helper-room`; helper md5 `8d75e815` against the old `2c28ef6a`; after the rebase onto the festivals PR #971, `176a5ab5` against `#971`'s, the emulated replay below run again on that pair, all the same). The segment went from 128 bytes past
`test_dsclog2_room`'s 2 KB margin to 1,168. Nothing in play should change.

**Build**: the branch's `dos/DSCLOG2.EXE`, assembled and checked with `ravtail.py` (segment CA1Bh, tail as built).
Save `ravager-roost`, `ravload.sh`, then `ravdice.py 7200 OUT` (it needs the seconds: with none it stops at once and
the helper's rules words stay 0, so the rule-gated code never runs; `ravlevel.py show`'s last line shows them).

**Steps and what was seen**

1. New helper: the inventory (I), each portrait clicked in turn (game 25,25 / 25,69 / 25,117 / 25,165); after each,
   `files/2026-12-16-ravager-helper-room-probe.py` read DSCLOG2's PROT_SCAN results (`p_flags`..), its counters and
   the far block's DARK table. `p_flags` 08h, 0Ch, 00h, 08h (armour, and Terrannus's metal armour), DARK built once,
   md5 `ab02b876`.
2. The old helper (`2c28ef6a`) in its place, a fresh DOSBox, the same save and clicks: the same `p_flags` for each
   member, the same DARK table. The four inventory screens are the same pixel for pixel but for the pointer
   (`img/2026-12-16-ravager-helper-room-gerakis.png`: AC, DEF, THAC0, saves, damage lines alike).
3. `CON_SHARE` runs only at a level up (DEVELOPMENT-RULES.md), so it, and the other two again, were run on both
   builds in an emulated CPU (`files/2026-12-16-ravager-helper-room-equiv.py`, unicorn): 60 random game memories for
   PROT_SCAN and CON_SHARE (48 of them took the multiclass way), 4 palettes for WS_BUILD; registers, the helper's
   variables and every byte of game memory (the far block's DARK for WS_BUILD) the same in all 124. After Codex's review of #981, three equipped cases too (a +3 cloak of protection chained to elven boots on creatures 0, 3 and 39): cloak 3, gear 16h, GS kept, old and new alike.

**Learned**: a probe of a DSCLOG2 variable must take its offset from the build under test's map (the old and new
builds' variables sit at other offsets). The game pointers in an emulated run must point away from the helper's
image, or two builds read their own (different) code bytes as game data.

The start-up tests (5/5) and the whole suite (4,467 passed; the two known local-only `test_codex_832_835`
subtests, no tkinter) pass. No new area was reached (no water to note).
