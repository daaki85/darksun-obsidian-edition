# Wake of the Ravager: the sequel's last gaps (2026-11-29)

**Under test** (branch `claude/sequel-gaps`): RAVAGER.md's "Not in the sequel yet" list. The sequel in DOSBox
with the Loader (`RAV_LOADER=1`), the dice log attached (`ravdice.py`) for the dresser, `autosave` and
`quick_save` false. Memory edits for the tests, never saved.

**A second member with the same figure** (`ravager-fayina`, Tyr): Gerakis's figure set to Terrannus's (the
creature's +10h, 8 to 0). Within a pass the dresser drew Gerakis from his spare, picture 7E03h (map thing 3's
+19h), its own BMP in the Loader's OBJEX2.GFF (6,595 bytes, Terrannus's 0x19 7,552): his gladiator outfit and gear,
not Terrannus's. The first try did nothing: with no `game_dir` in `obsidian-edition/settings.json` (a fresh
container) the dresser finds no Shattered Lands folder and never starts (`_dress_pass` returns quietly).

**The hair greying** : Terrannus's age byte (the sheet's +41h) set to 100 (115 years: venerable). The dresser
wrote his picture again (the BMP's bytes changed). His figure wears a helm, so on screen nothing showed; built
apart (`ravdress.Sources.pictures(300, stage=3)`) the hair pixels change (9 in the first frame).

**The chatkcha**: Thy'rokh's inventory with his +1 Chatkcha: `2x1D6+3` (`img/2026-11-29-ravager-chatkcha-dam.png`,
left); his race set to human (sheet +12h 8 to 1) for a control: `1D6+3` (right). One more throw a round, as in
Shattered Lands, with or without weapon specialization.

**The cahulaks**: `ravtail.py` all as built; the Loader's UNTANGLED bits (the header's +1840) all 0 in Tyr's
street (no shapeless creature or named one among its combatants), as they should be. Not played against an
elemental.

**Sunstroke** (`start2.sh`, the Tyr ambush; Thy'rokh a fire druid of 18th, `setup.py`): on the USE screen at
CLERIC LEVEL 6 its icon is the fourth of the first row (233,62). Before the fix: a Draxan that failed its save
got Sunstroke (101) and Paralyzed (69) for good; one that saved got Heat Exhaustion (44: -2 to saves) for good.
With the record's time alone (2 rounds a level), 101 ended (its deadline moved near with `due.py` to see it: the
burn 70 to 67 once, then none) but 69 stayed: the Draxan held for good. With the fixes (`sunstroke_saved`,
`sunstroke_held`): a failed save gives 101 and 69 both for 2,160 game seconds (36 rounds), the burn each round
(70 to 64), and both end together, the burn stops. A save giving nothing wasn't seen: the next casts missed
their target (the Draxans stood on the party), and the USE screen keeps the LEVEL last shown, so a fixed number
of LEVEL clicks lands on another level (a level-4 slot was spent).

**Water**: Tyr's street and Fayina's house, no new area.
