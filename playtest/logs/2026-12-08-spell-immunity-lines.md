# 2026-12-08: a spell's immunity in the dice log (both games)

**Daaki's ask** (after the thri-kreen Hold Person, logs/2026-12-08-hold-person-thri-kreen.md): "Perhaps all spells
should say when a creature is immune to it." Both games drop a spell on an immune target before any saving throw,
silently; the dice log now asks the same tests (dsloader/immunity.py, at the cast's event) and says why.

**The code read.** Shattered Lands: 78C19h (what a spell does to a creature) asks 7A085h (the spell's switch 7A897h:
Hold Person and the like, Hold Undead on the undead only; Englobed against spells of the 1st to 3rd level and
Disintegrate), then 7A539h (landing), then 7A1BFh (Stoneskin/Ironskin, a fire cleric of the 5th level against fire
through 4F8:84h(creature, 3), the damage percent, magic resistance, Free Action or Protection from Paralysis against
Paralyzed or Slowed, WIS and INT 19+ against mind-affecting spells and illusions up to the score - 18's level, the
undead against mind-affecting spells, draining and poison, Graft Weapon twice, Web on kind 12). Wake of the Ravager:
8451Ah, its own (Absorbing Spells 92, Spell Invulnerability 55 by its amount, Free Action 41 or Immune to Paralysis
48 against Paralyzed 69 or Slowed 91, WIS and INT, the undead; per-kind spell tables not ported).

**Played, Shattered Lands** (`loadsave.sh fountain-user`, `dismiss.sh`, `spellsetup.py 0=9 2=9 hp=200 ...`, autosave
and quick saves off: memory edits, never saved; the Templar, combatant 25):
- Hold Undead on the living Templar: the time line, then nothing (no save). With the change:
  `Hold Undead: Templar is not undead -> unaffected (no saving throw)`.
- Templar given Free Action (`foeset.py 25 eff=21`): Ester's Hold Person, no save, nothing; with the change
  `Hold Person: Templar has Free Action: can't be Paralyzed -> unaffected (no saving throw)`.
- WIS 20 (the creature's +26h): Ester's Hold Person (2nd level) gave no save; WIS 12 back, the next shot saved.
  WIS 21 and Lex's Hold Person (3rd): `... has WIS 21: immune to mind-affecting spells of the 3rd level or lower`.
- Englobed (eff=26): `... is inside a Minor Globe of Invulnerability ...`, no save.
- Blink (eff=5) on the Templar: Hold Person rolled a save and held him: 7A1BFh's tests through 5C0:20h (effect 5
  with the spells marked 4 among them) are not "has the effect", so they are left out.
- Templar's race 9: `Charm Monster: Templar is undead: immune to Charm Monster`, no save; Hold Person:
  `... is undead, not a person`.
- Jenna made a 5th-level fire cleric (sheet class 3): Lex's Burning Hands rolled its damage and nothing else (no save,
  no HP change). A cone's [BP+8] is no creature, so no line there: lines come for one-target spells only.
- A hang: after `addeffect.py del 25 34` took away a real Hold Person's Paralyzed (its timer still queued), the game
  stopped at an Arena Guard's turn (pointer frozen). A test edit's doing; the guide now warns.

**Played, Wake of the Ravager** (`RAV_LOADER=1 ravhold.sh`, `ravdice.py`): the Draxans' WIS (+1Dh) set to 21:
Ar'Anda's Hold Person: `Hold Person: Draxan has WIS 21: immune to mind-affecting spells of the 3rd level or lower ->
unaffected (no saving throw)`; WIS 14 back, the next shot: `Draxan's saving throw vs Hold Person ... -> saved`.

**Water:** no new area (the arena ambush, Tyr's street).
