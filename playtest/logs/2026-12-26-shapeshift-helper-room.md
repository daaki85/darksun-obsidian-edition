# 2026-12-26: room for Shapeshift in both helpers

Under test: branch `claude/shapeshift-helper-room` (DSCLOG e154cf3a, DSCLOG2 271894a9) against `obsidian-edition` a468b74b
(DSCLOG e3e96303, DSCLOG2 184a9cd1). `KIT_FORBIDS_ONE` of both helpers, DSCLOG's `NS_SETUP` and DSCLOG2's `SCROLL_LEARN`
run from the tails.

| | Segment past its margin | Upper memory left (`UMB_KEPT`) |
|---|---|---|
| DSCLOG before | 0 bytes | 414 paragraphs, 382 past the test's 32 |
| DSCLOG now | 1,040 bytes | 412 paragraphs, 380 past the test's 32 (6,080 bytes) |
| DSCLOG2 before | 112 bytes | 307 paragraphs |
| DSCLOG2 now | 912 bytes | 303 paragraphs (4,848 bytes) |

**Old against new** ([the script](files/2026-12-26-shapeshift-room-equiv.py), an emulated CPU on random game memory: the same
registers, flags, game memory and helper variables):

- `KIT_FORBIDS_ONE`: 1,500 cases in each helper, forbidden and allowed, a specialized kind and none.
- `NS_SETUP`: 300 cases, the new spells on and off, with and without room for the records and the objects' copy.
