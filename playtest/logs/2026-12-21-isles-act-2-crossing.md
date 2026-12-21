# 2026-12-21: Grey Isles Act 2, the way over

Under test: branch `claude/grey-isles-act-2-crossing`. The staged tunnel (22) and Merchants' Isle (36) from
`grey-isles/areas/sl/`, copied into `areas/sl/` for the play only (taken out again before the tests and the
commit). DOSBox 0.74 with the Loader's patched game, `selling-junk-celgor`, jumps with `kalprobe.py`
(`5e7ffe00160070001d8f00` for the fall). Memory edits with `gameflags.py`; never saved.

## The Watcher's promise

- Line 9 offers "Is there another way across?" until the promise, then "Which lamp comes first?".
- "We'll tell him." sets Promised (word 152 bit 8: `n152=264` with Act 1's bit 3).
- "We can't promise that." ends on "Then go back the way you came."

## The five lamps

- A lamp out of order: "The light falters, and the lamps go dim." Lamps (word 160) back to 0.
- With Lamps at 3 (memory edit), the fourth lamp: "The lamp flares and burns bright!" and word 160 = 4.
- With Lamps at 4 (memory edit) and Promised set, the fifth lamp (1520,949): "All five lamps blaze at once!
  Beside the fall, fitted stones grind open." Word 160 = 5, word 152 = 768 (Promised and Crawlway open).
- The seal at (1736,383) now shows its open frame. Before the fix it stayed shut: 22h 5 plays the object's
  animation script (SCMD) from slot 34, and the imported seal had none. `islesart.TOGGLES` scenery now gets one.

## The crawl and back

- First crawl, square (108,24): "You crawl a long way in the dark, then climb a stair cut for small feet."
  (split after the play into "You crawl a long way in the dark. Then you climb a stair cut for small feet!":
  16 words broke the style guide's 15)
  then "There's no keeper at the top, and no bell." Crossed set (word 152 = 1792). The party lands on the
  isle's halfling stair at (488,632).
- The isle's stair top (29..31,35) takes the party back to the tunnel at (1736,440). The seal is still open.
- Second crawl: no words, straight to (488,632).
- A keepers' stone on the isle, used with no Preserver in the party: "Rows of small marks are cut into the
  stone." The Preserver's line was not played.

## Lessons

- A walk trigger doesn't fire on the square a party arrives on. Words for an arrival go before the move.
- The Look box's buttons sit at y 143 in a 320x200 shot when the thing is mid-screen (not 170).
- `pointer.py look` with no point right-clicks in the combat log panel and changes nothing; give it a floor
  point (`pointer.py look 60 150`).
- A small lamp only opened its Look box from the bottom of its picture box (176,108 for a box 166,86 21x21).
- Narration from a switch shows the last speaker's portrait (here the stone face). Polish for later.
- The lamps' Look box names them "Lever" (the donor switch's name). Polish for later.

## Water

- No water, jug or waterskin by the seal, on the crawl or at the isle's stair.
