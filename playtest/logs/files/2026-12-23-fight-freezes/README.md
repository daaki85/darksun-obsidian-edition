The scripts of [the log](../../2026-12-23-fight-freezes.md). Run from `playtest/`; memory edits, so never save after.

- `cc_archer.py MEMBER MOVE SECONDS` (Shattered Lands): a member under Computer Control, Move set each round.
- `cc_archer_rav.py MEMBER SECONDS`: the same in Wake of the Ravager, with every foe held where it stands.
- `edge.py SECONDS`: Shattered Lands, the pointer held at the screen's edge through every foe's turn.
- `trial_layout.py REPOSITORY`: a test map for each game with a fight, a question and a trigger that brings more foes.
- `bpaudit.py` (from `obsidian-edition/`): the helpers' calls into the game made with BP not the game's own.
