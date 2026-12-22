# 2026-12-22: feyrs in Tyr's streets

The common feyr and its packs at night (`tyrfeyrs.py`), played in Wake of the Ravager in DOSBox (stock engine, 320x240,
save `ravager-roost`, the clock moved with `ravclock.py`, `startat.py --rav` out to the forest (0x01, 73 86) and back to
Tyr (0x32), no saves).

| Place and hour | What came |
|---|---|
| Before the Pyramid, 21:00 | the first line, one feyr; killed, 975 XP shared; no other pack that night |
| Middle street, 21:00 (a fresh load) | four feyrs, and a fight |
| South road (89, 79) walking east, 21:00 (a fresh load) | the first line, three feyrs, and a fight |
| The same, the clock put on to 09:00 with the three on their way | gone as they came near, the sunlight's line, no XP |
| The next night, stepping into the box again | a new pack, no line; number 197 went to that night's |
| Flag 188 set (the Mistress of the Garden dead), night | none; with the flag cleared again, a pack at once |

- **The bite**: THAC0 17 and 1d4, as the book. For the test their attack bonus was raised in memory. Each hit calls
  special attack 294: Afraid for 2d6 rounds unless saved against as a spell. A party with its own saves made every one
  (Ar'Anda needs 10 with +6). With the saves set to 30 in memory, Thy'rokh and Ar'Anda were Afraid: the computer moved
  them and they couldn't attack.
- **The figure** is about waist-high to a half-giant, and its eyes and teeth still show.
- Not played: Day and night off, a pack still about when the party arrives by day (both have tests), Dark Sun Recompiled.

## Learned

- **The game's own keyboard code can freeze it** (both games). In the middle street's fight every key and click went
  dead while the timer ran on. The keyboard interrupt's handler (DSUN.EXE file 39E15h, Shattered Lands' 355FFh) looks
  for a key (INT 16h, AH 1) and then reads it (AH 0). Its guard against a second keyboard interrupt in between is
  `test byte [cs:10h],0`, which is never true. So a second key event, in that moment, takes the key, and the first
  handler waits for one for ever, with each later key taken in the same way. `xdotool key`'s press and release close
  together did it. Setting the test's 0 to 1 in memory, and the flag to 1, brought the frozen game back at the next key.
- `freeze.report_text` says where a frozen game is: read the first 110000h bytes for the helper's header
  (`DSCLOGR1`), as it can be in upper memory.
- `ravfight.py end` takes 5 s. A shorter `timeout` kills it between its Q and its E.
- A new DOSBox has a new window id: ask `xdotool search --pid` again after each `ravload.sh`.
- `startat.py --rav` says "did not step" while a talk is up. Its jump still waits, and happens at the next step.
- The forest's start square has two talks (Space through both) before the party can step.

Water: none seen (three streets of Tyr, no jugs by the party's way).
