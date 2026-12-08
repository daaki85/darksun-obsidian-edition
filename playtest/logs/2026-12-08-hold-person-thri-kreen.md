# 2026-12-08: Hold Person on a thri-kreen (Shattered Lands)

**Daaki's report** (2026-12-07, 2.21.0 on Recompiled 0.2.0): a priest's Hold Person, all four shots at the Tohr-kreen
champion in the arena, no saving throw in the dice log and no hold.

**The code.** DSUN.EXE's "can the spell take on it" switch (its table at file 7A96Fh, the segment's base 78BA0h:
spells 2, 29, 30, 31, 34, 37, 60, 69, 70, 80, 82, 86, 107, 190) sends Charm Person (2) and both Hold Persons (30, 86)
to 7AFE7h: the target's sheet race 1 to 7 (human to mul) or nothing. Charm Person or Mammal (82) goes to 7AF9Eh: a
person or race 12. The Tohr-kreen champion (object 2660, from the arena's 292) has race 8. The sequel has the same
test (its table at 9299Eh, 2, 30 and 136 to 9290Ch: race 1 to 7), where the aim refuses the target ("NO TARGET").

**Played** (`loadsave.sh fountain-user`, `dismiss.sh`, `spellsetup.py 2=9 hp=200`, autosave and quick saves off in
settings.json: memory edited, never saved). Ester's turn, U, LEVEL to 2, Hold Person (176,79), the Templar
(combatant 25, at 240,128):
- Templar's sheet race set to 8 (`/tmp` script writing sheet +18h): the click cast (the fire priest's sun line came),
  no save, no effect, the aim stayed up for the next shot.
- Race set back to 1, the next shot: `Templar's saving throw vs Hold Person from Ester (spell): d20 = 2 +1 Ring of
  Protection = 3, needs 12 (50% to save) -> failed`, then `Ester gives Paralyzed to Templar`.
- With the change (the Loader restarted, the same steps, race 8): each of the four shots logged `Hold Person: Templar
  is a thri-kreen, not a person -> unaffected (no saving throw)`, and the turn passed after the fourth: the shots are
  spent.
- The new spell text (a right-click on the icon) fits the box: "HOLD PERSON: Holds humans, demi-humans or humanoids
  up to man-sized (not thri-kreen or half-giants) unable to move...".

**Water:** no new area (the arena's ambush only).
