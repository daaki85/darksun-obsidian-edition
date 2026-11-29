# The dice log after RECALL (2026-11-29)

**Under test:** branch `claude/dicelog-recall-hp`: the dice log gives the recalled roll's lines after RECALL on the
creation screen (before: no line, so its last `hit points` line was the last roll's, though the character had the
recalled one: found while recording the trailer, logs/2026-11-29-youtube-trailer.md). Loader only (dicelog.py's
`_creation_recall`, also run by ravlog.py's creation step): no DSCLOG or DSCLOG2 byte changed.

## Shattered Lands

`start.sh` with the game's own roster, the title, CREATE CHARACTERS (165,92), a right-click on slot 1 (64,52), NEW
(110,57): a human fighter, its roll logged (`hit points 22`, scores 16 16 14 15 16 19, add up to 96). Then (kitdrive's
clicks, game pixels) STORE (115,190), the die (152,96) twice: two rolls logged (95, `hit points 21`; 96, `hit points
30`). RECALL (176,190): within a second the log gave

    Character creation: RECALL puts back the stored roll, as it was rolled:
    Character creation, STR 16: best of four 4d4 (11, 12, 9, 12) = 12, +4 = 16
    ... (the six as first logged)
    Character creation: the six scores add up to 96
    Character creation, hit points 22: Fighter d10 per level: 9 (the better of 9 and 3) + 5 ... = 22

and `creationscores.py` read 16 16 14 15 16 19 on screen. Clicks on CHA's square (6,174) down and up, then CON's
(6,154): no line (a click is no recall).

## Wake of the Ravager

`ravcreation.sh 0` (NEW on the roster's first slot), `ravdice.py` attached. The sequel's hit dice come as level lines
(`T'Jun's 7th Fighter level: hit points d10 = 9 and 3, the better 9`), never as the creation screen's total, so a roll
now ends with the hit points the screen shows (`Character creation, hit points 61`). The die (145,92), STORE (114,192),
the die twice (`hit points 80`, `68`), RECALL (175,192): the recalled roll's lines again, `hit points 61` last;
`ravstore.py roll` read hp 61, scores 17 15 16 15 16 18, rs_recalls 2.

Water: no new area.
