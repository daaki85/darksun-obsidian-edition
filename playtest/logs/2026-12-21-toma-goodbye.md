# 2026-12-21: Toma's one tally cord, the "Goodbye." route

Under test: branch `claude/toma-one-cord-goodbye` (Codex's follow-up on #1230: take the cord, answer "Goodbye." to
"Take her my tally cord", go to Hadra, come back, and Toma gave a second cord). Toma's "Take her my tally cord" line
now has the cord as its own condition and sets Cord given (number 150, bit 2) as it is said, whatever the reply.
DOSBox 0.74 with the Loader's patched game, `selling-junk-celgor`, the jump `kalprobe.py 5e7ffe0001002f00398f00` (the
Cliff by Toma), the pens' defiler's Talk and Space. Never saved.

- **Full pack** (Gerakis leading, 12 items): through the bite, "We'll tell Hadra you live.": "The party gains 1,000
  experience points!" (Cermak's level-up window came between: EXIT, EXIT), then "You can't carry any more!"
  ([img](img/2026-12-21-toma-goodbye/full-pack.png)) and the talk ended, with no "Take her my tally cord". Number 150
  = 2 (Found Toma only).
- **The retry**: Cilla made leader (I, the face button at 7,152: "CILLA IS LEADER", Escape). Talking again: "Tell
  Hadra not to come", with "We'll tell Hadra you live." on offer ([img](img/2026-12-21-toma-goodbye/retry-offered.png)).
  Answer 2: "Take her my tally cord" ([img](img/2026-12-21-toma-goodbye/cord-line.png)), and number 150 was already 6
  (Cord given) with the menu still up.
- **"Goodbye."** there, then talking again: "Tell Hadra not to come" with only "What happened on the isle?" and
  "Goodbye." ([img](img/2026-12-21-toma-goodbye/after-goodbye.png)): no second cord. Hadra's side doesn't touch
  number 150, so the walk to her and back wasn't played; `test_grey_isles` walks that route (and every other) on the
  layouts.

## Learned

- **The 5Eh jump's bytes**: `5e7ffe`, then region, column and row each as `00` and one byte, then `8f00` (the Cliff by
  Toma `5e7ffe0001002f00398f00`, the Far Sands camp `5e7ffe0013001f00238f00` in the same form, not played here). The people log's spaced form
  (`5e7ffe 1300 ...`) drops the first `00`: that jump stops the game at the Talk ("The game stopped with an error"),
  twice here, or leaves a purple screen with region 1300h.
- From `selling-junk-celgor`, `walkto.py` towards Celgor can stop short (1560,712, behind his pen's wall) and then
  never move. Clicking a floor square beside him on screen walked there; the Look box's Talk button is its first
  diamond (about 23 pixels in from the box's left edge, 105 down).
