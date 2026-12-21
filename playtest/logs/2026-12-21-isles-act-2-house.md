# 2026-12-21: Grey Isles Act 2, the house (part 1)

Under test: branch `claude/grey-isles-act-2-house`. The staged tunnel (22), Merchants' Isle (36) and Tsalaxa
outpost (24) from `grey-isles/areas/sl/`, copied into `areas/sl/` for the play only. DOSBox 0.74 with the
Loader's patched game, `selling-junk-celgor`, jumps with `kalprobe.py` (`5e7ffe0024003f00218f00` for the isle
by the gate, `5e7ffe0018003f00308f00` for the hall). Memory edits and a clock change only; never saved.

## The isle

- By day the gate (62..64,30) moves the party into the hall at (1016,984). The hall's south door (62..64,65)
  brings it back out at (1016,520).
- With the clock at 22:00 (`clockset.py 136800`; the dice log set the isle's Night word, 161, to 1): "The gate
  is barred for the night." A Night word set by hand alone is reset to 0 by the dice log within seconds.
- The house agent stands by the spice stall by day: "Looking for work? House Tsalaxa pays in good ceramic. Ask
  for the patriarch in the hall!", then both answers. In the first build he spoke under the stone emblem (no
  face for his figure); he now has SSI's unused portrait 111 (a bearded trader in a hat).

## The house

- The patriarch at the audience place by day (word 165 rolled at 100): "Travellers! No skimmer brought you, so
  you came up the old stair...". "What kind of work?", "How much will you pay?" and "We'll stop them." set Met
  and Hired (word 164 = 3). Talked again: "The raiders come after dark. Be at the docks when they do."
- The bell (63,42), used with no Preserver in the party: "An old bell hangs from a beam, green with age. Small
  marks are cut around its rim." In the first build this showed under the patriarch's face (the last talker);
  the builder now clears the face for every used thing (switch, water, door, search), as walk triggers did.
  Played again right after the patriarch's talk: the stone emblem.
- The matriarch: "You are my husband's new hirelings? ..." and "His wife. That is all you need to know."
- The daughter: "Mother says I can't talk to hirelings..." and her brother line.
- The heir on the sickroom bed, talked to from beside it: "So hot.... Don't look at my arm. Please don't
  look...." under the son's portrait.
- The captain in the barracks, after the hire: "So he hired you for the raids. Fine...."

## Lessons

- **Talk to anyone, stock or ours, with the lips: the FIRST button of the Look box**, when it is lit. The third
  is Use (scenery). The box sits beside the clicked figure: read its buttons from a shot each time.
- **The dice log keeps the talk**: `dice.txt` has every spoken line, `[Narration]` for a speaker with no
  portrait, the answers offered and the one picked. Read it instead of a shot to check words.
- A party member over a figure takes the click: `underpointer.py X Y` finds a point on the figure's own box
  (often its head).
- `clockset.py` with no number prints the clock (seconds from 08:00 of the first day).

## Water

- None seen in the hall, family rooms, sickroom or barracks (the kitchen and the slave hold's trough were not
  visited).
