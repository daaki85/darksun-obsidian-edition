# 2026-12-08: the Chitinward spread over Shattered Lands' thri-kreen, the champion's DEX 18

Under test: branch `claude/chitinward-spread` (the Loader's copies built from it at the start). Daaki's ask: the
champions' Tohr-kreen keeps only the Chitinward's chest, the arms and legs go to other thri-kreen foes (the Wyrm
School's Guardian, Skycutter's Gemfields hunter: Daaki's pick), and the champion's DEX 22 becomes 18. Save
`pens-after-scar`, DOSBox, `PT_NO_EDIT=1` (no memory edit).

1. `PT_NO_EDIT=1 sh arenatrip.sh`. The first run's last click into the arena's gap landed on the combat log panel
   (shown by default since mod #620): "NO PATH FROM HERE", and Kurzak's time ran out (the alarm). `toarena.sh`
   now hides the panel (`panel.sh hide`) before that click; the second run reached the arena.
2. `walkto.py 504 360`, `viewto.py 504 360`, `panel.sh hide`, a click at (144, 145): the champions' bout (the
   first walk stopped at (488, 216): walked again).
3. At its start every champion's AC (`acs.py`, the dice log's "target AC" on the party's attacks the same):
   Tohr-kreen **−3** (base 3, DEX 18 −4, Chitinward chest −2), halfling and elf 0, mul and dwarf 1, defiler 2,
   half-giant 3 (helms counted 1: the Options' *Helms give AC 1*, on by default). `acs.py` first read the helms
   as 0: `live.py` made its GameData without the settings' rules. It now reads them from `settings.json`.
4. `arenawaves.sh` won the bout (the 600 s call ended it mid-way; K'ratchek's level up then showed PICK A
   PSIONIC POWER: the red icon at (158, 62), FINISHED (112, 139)). `bodyitems.py`: the Tohr-kreen's body (2666)
   holds Bone Kreenfang +1, the Obsidian Chatkcha and **Chitinward +1** only. Its window (the look pointer at
   (226, 105), beside Cilla's figure): [the three items](files/2026-12-08-kreen-champion-body.png).
5. The Loader's `dos/SEGOBJEX.GFF` from this start: the Guardian (216) carries the Chatkcha +1, a gythka,
   Ironbulwark and **Chitinward Arms +1**; Skycutter's thri-kreen (2598, entity 22 of the copy of `RGN06.GFF`)
   Skycutter and **Chitinward Legs +1**. Not played to (no save near the Wyrm School or the Gemfields).

Water: nothing new (the arena: none).
