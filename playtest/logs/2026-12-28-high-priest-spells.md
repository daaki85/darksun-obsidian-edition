# 2026-12-28: four high spells for Wake's clerics, played

Under test: `claude/high-priest-spells`: Shooting Stars (fire 9th), Storm of Vengeance (water 9th), Mountainous Barrier (earth 9th) and
Elemental Swarm (every element, 10th). Wake of the Ravager only. DOSBox, and Recompiled at 1920x1080, from `ravager-after-ambush`, Thy'rokh a
priest of each element in turn, the foes' hit points raised to 400 in memory, nothing saved. The steps:
[2026-12-28-high-priest-wide.sh](files/2026-12-28-high-priest-wide.sh).

- **Shooting Stars**: 6d10 to everyone within 5 squares, the party too, saves at -4; then a 48-point star on up to four foes, never on the
  party. The rain covers the area and draws in for about a second.
- **Storm of Vengeance**: acid, lightning (four foes there, 8d8, saves), hail (3d10 to both sides, no save), then wind with Can't Cast in the
  character box. The clouds stand at the back of the area, so the fighters stay in sight.
- **Mountainous Barrier**: the crags rise, take 10d6 (save: none) from who stands there and stay as a wall.
- **Elemental Swarm**: air, earth, fire and water each come. Plain weapons do nothing to them, their own resistance. The earth elemental hit a
  Thug for 34 on its turn.

Faults found in play and mended:

- Shooting Stars struck nobody: the record's reach (+9) was still Flame Strike's one square.
- The game takes an instant spell's picture away in a tenth of a second. The rain now stays a second.
- The new areas' size was written a byte early, so the rain bunched up in the middle. Volcanic Circle has had the same fault since it came in.
  Cast once with the mended size and once with the old one put back in memory: four fireballs apart in a square, then the same few in a
  clump, about as wide and no taller. A small difference, gone in a tenth of a second. The damage was as before (8d10, no save, party too).
- A wide picture of the rain covered so much that Recompiled's wide view left it out. It is one small drawing scattered now.
- The storm's bolts ran together into white columns, and its rain was thickest over the wall behind the fighters: a cloud flashes at one
  time in 16 now, and the clouds' own rain is thinner than the rain in front.
- In Recompiled the bolts split and turned gray halfway down. Its wide view is drawn in passes that each have their own copy of the helper's memory, so
  what a copy shows must follow from its place and the time alone, never from what was drawn before it. And the smoothing of a breathing figure
  took in the spell over it: a spell's area changes at once now (`publish_areas` in Recompiled).

Played again joined with 3.0.2 and the rangers' species enemies (DOSBox, the Draxans in Tyr's street), a storm left up as its fight ended:

- The storm stays on the map after the fight and does nothing there. It should have gone after 10 rounds, but it stayed for 30: a lasting area's
  time is in its row of the areas' table, not in the spell's record, and its row was Stinking Cloud's, a round a level. Mended in `WW_SETUP`. Watched
  by its event (DS:2A63h, kind 3): due 581 seconds after the cast now, and it acts at 10 rounds' starts (with 10 rounds in the row it acted 11 times).
- Reverse Winds had the same fault since it came in: Insect Host's row, 36 turns at any level.

Every added lasting area then checked against its book and played again (DOSBox; seconds left right after the cast, read from the event queue):

| Spell | Book | Before | Now |
|---|---|---|---|
| Reverse Winds (Wake, caster 30) | 10 turns a level, *Dragon Kings* p. 128 | 21,600 | 180,021 |
| Mountainous Barrier (Wake) | 1 day, *Dragon Kings* p. 130 | no end (Wall of Stone's row) | 86,581 |
| Blade Barrier (Shattered Lands, caster 15) | 3 rounds a level, *Player's Handbook* p. 288 | a round a level (Wall of Fire's row) | 2,901 |
| Wall of Thorns (Shattered Lands, caster 15) | 1 turn a level, *Player's Handbook* p. 291 | a round a level (Wall of Fire's row) | 9,201 |

- The seconds past the book's time are the row's own offsets (its +0Eh and +10h). Wake's own Blade Barrier and Wall of Thorns had the book's rows already.
- Reverse Winds with its event moved to 90 seconds on (a memory edit): there the next round, gone with its event the round after.
- **A summons has no clock in the sequel**: the summoning routine (86600h on) adds no event, so the elemental stays until it falls or the fight
  ends. Elemental Swarm's text said an hour (the book's 6 turns, *Tome of Magic* p. 113); it now says that it leaves when the fight ends.
- For a Shattered Lands 6th-level priest spell in `fountain-user`: `sheetbyte.py 2 0x22 1` makes Ester an air cleric (2 earth), `spellsetup.py 2=15`
  gives the slots, five LEVEL clicks, the icon at 176,58, then the wall's two ends. Cast the wall away from her: one hurt this round can't cast.

Not tried: two storms at once, the wizard's summons while an elemental is out, a save and load with a storm up. Water: none new.
