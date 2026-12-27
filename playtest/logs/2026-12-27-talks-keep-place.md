# Talks that lost their place after an award (2026-12-27)

**Corrected the same day** ([log](2026-12-27-runner-eggs-and-asquir.md)): the measured calls had no `34 (29)` and `34 (30)`
round them. Notaku's and Asquir's have, which keeps the locals, so their two mends here do nothing the game didn't. They
stay as guards. The Hot Springs' mend is needed.

Branch `claude/talks-keep-place`, on `claude/wake-quest-repeats`. The Hot Springs repair stopped the game (a play of
`codex/quest-repairs`, 2 of 2). DOSBox, Wake of the Ravager, the Loader's copies, `ravload.sh`.

**Measured**: coming back from another script clears every local. `startat.py --rav 0x32 22 62 --run HEX`, global
numbers 86 and 87 set to 99 first and read after:

| Script | Number after |
|---|---|
| Local number 9 = 7, then 86 = local 9 (`1600078209 1682098756`) | 7 |
| The same with an award between them (`1600018703 140070001b`: number 3 = 1, GPL 27 from 112) | 0 |
| Local flag 33 = 1, the award, 87 = flag 33 | 0 |

The code is SL's D0BEh and Wake's F6ADh: 72 flags, 32 numbers, 10 long numbers and 10 texts, at each change of script.

**Notaku**, a playtester's save with two air drake hides, number 86 set to 32 (no deal made):

| Step | Seen |
|---|---|
| "I have the skin of an air drake.", Yes | 30,000 XP each, "You cannot guess how much this means to me.", his replies back, the hide's gone |
| Money | 37,518$ before, 39,518$ after (2,000$ for the two) |
| Number 86 | 800 (32, and 256 and 512 for this deal) |

Not played: the Hot Springs and Asquir with this mend (the tests' talk model now clears the locals and finds all three
faults without it), and the recompiled program.
