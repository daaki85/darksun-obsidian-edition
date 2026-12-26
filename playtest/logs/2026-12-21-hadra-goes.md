# 2026-12-21: Hadra goes to Toma and asks for a cure

Under test: branch `claude/grey-isles-hadra-goes`. Daaki's pick: Hadra goes to her brother once she knows he lives,
and asks the party to find a cure. DOSBox 0.74 with the Loader's patched game, `selling-junk-celgor`, jumps with
`kalprobe.py` (the Cliff near Toma `5e7ffe0001002f00398f00`, the Far Sands camp `5e7ffe0013001f00238f00`; written
here first a byte short, issue #1234).
Flags set with `gameflags.py` while the jump's talk was open, before Space. Never saved.

## The Cliff, the cord already delivered

- Number 150 = 6 (Found Toma, Cord given), no cord carried. Hadra stands by Toma's bedding
  ([img](img/2026-12-21-hadra-goes/hadra-by-toma.png)).
- Her talk: "He's burning up, and he won't let me near the bite. He says the halflings knew a cure. Find it,
  traveller!" ([img](img/2026-12-21-hadra-goes/hadra-cliff-cure.png)), then "Where would we look?": the halflings'
  tunnel to the isles ([img](img/2026-12-21-hadra-goes/hadra-cliff-where.png)).
- Toma: "Hadra came anyway. Stubborn as a kank! Keep her back when the bite burns."
  ([img](img/2026-12-21-hadra-goes/toma-hadra-came.png)).

## The Far Sands, the handover

- Number 151 = 4 (Asked about Toma). The cord put in a member's pack in memory (`giveobj.py` fails on the Loader's
  area items, whose RDFF holds a bare record: a copy reading `dataitems.records(raw)[0][0].data` worked). The first
  talk after the give didn't offer the answer; the next one did.
- "Any sign of Toma?" now offers "We found Toma. He sent this." ([img](img/2026-12-21-hadra-goes/hadra-offer.png)),
  which leads to the handover (it led to the wrong line before): "His tally cord! He's alive.... Take our salt money,
  it's all we have. I'm going to him, whatever he says!" and 1,500 XP
  ([img](img/2026-12-21-hadra-goes/hadra-handover.png)). A level-up spell pick opened (picked, EXIT).
- Hadra is gone from the camp ([img](img/2026-12-21-hadra-goes/hadra-gone.png)); number 151 = 12 (Told Hadra).
  Garr: "Hadra's gone after her brother. I keep the stack till she's back. Buy or move on."
  ([img](img/2026-12-21-hadra-goes/garr-after.png)).

## Not played

- Leaving and re-entering the Far Sands after she left (a jump reloads the save). The 5Eh move to 255 is the stock
  way to take someone off the map; if she ever stood there again, her greeting sends her off once more.
- A Cliff visit before the handover (no Hadra): `test_grey_isles` holds her creation behind the encounter's gate.

## After the play

Daaki asked where the halfling mark came from: no Dark Sun book has such a custom, so Toma's line and the rope scrap
lose it ("It burns at night, and it won't heal. I've tried everything I know."; "There's dried blood on it, and the
marks of teeth."). The guards' line is Daaki's own wording. Hadra still sends the party to the halflings for a cure.
