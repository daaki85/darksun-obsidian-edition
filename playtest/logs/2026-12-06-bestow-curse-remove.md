# Test log 2026-12-06: does Remove Curse end Bestow Curse? (Shattered Lands)

**Under test**: whether Remove Curse (priest spell 103) ends Bestow Curse's Cursed (effect 12), and
whether Dispel Magic does; the Cursed -1 to hit in the dice log. The docs disagreed: the mod's spell
text for Bestow Curse (spelltexts.py, SPIN 105) said "Can be reversed with dispel magic or remove
curse"; HOW-THE-GAME-WORKS.md (from disassembly, never cast) said Remove Curse doesn't end it.

**Build**: origin/obsidian-edition at c61fca2 (branch claude/bestow-curse-check), settings with
`autosave` and `quick_save` false (memory edits follow). **Save**: `fountain-user`.

## Steps

1. Container set up (dosbox, xdotool, capstone, unicorn installed; setup_game.sh and
   setup_ravager.sh). `loadsave.sh fountain-user`: window 320x240. buildcheck.py: everything the
   same as dos/DSCLOG.EXE (nasm rebuild identical) but `label_put` (image +E0F6) "DIFFERS" in
   memory; nothing here touches labels, so the run went on.
2. `dismiss.sh` (the ambush starts), `spellsetup.py 0=9 2=9 hp=200 26 103 104` (Lex and Ester at 9,
   taught Dispel Magic 26, Remove Curse 103, Bestow Curse 104), `hp.py 150`. Ester's priest level 3
   page, by hovering: Conjure Lesser Fire Elemental (176,59), Cure Blindness or Deafness, Cause
   Blindness or Deafness, Cure Disease, Cause Disease; Dispel Magic (176,79), Magical Vestments,
   Negative Plane Protection, Prayer, Protection from Fire; Remove Curse (176,97), Bestow Curse
   (194,97), Remove Paralysis (212,97). Her first turn: hit just before it, icons crossed: passed.
3. **Bestow Curse on a party member** (Ester's turn, round 2): Jenna's creature +1Dh/+1Eh made 2/2
   for the click: "Ester can't cast Bestow Curse there: too far away" (two squares off: it is a
   touch range, record +0Ch 4). Jenna put back, Seneca's made 2/2 (diagonally beside Ester): the
   cast landed: `Seneca's saving throw vs Bestow Curse from Ester (spell): d20 = 8, needs 12 (45% to
   save) -> failed`, `Ester gives Cursed to Seneca: -1 to hit`. Two Arena Guard attacks later, at
   Seneca's own turn: **`Cursed ends on Seneca`**: effects.py shows no Cursed. Seneca's side put back.
   The record (41F70h + 20h x 104): +4 10h (0 dice of 1 side), +5 0 a level, +7 3Ch (a round):
   a time of **0 rounds**, not "no time".
4. **Cursed for good, in memory**: `addeffect.py 3 12 104` (owner Seneca, untimed). The Effects
   screen (E): Seneca's portrait says **Cursed**. Seneca's attack (Tab, Return): `THAC0 19, -1
   Cursed, +2 STR, +1 weapon, +1 specialized = 16`: **the -1 to hit shows in the dice log**.
5. **Remove Curse on Seneca** (Ester's turn, round 3): USE, level 3, Remove Curse (176,97), then
   Seneca's portrait (112,108). The log: `Ester casts in the sun: a fire priest's spell 1 level
   higher`, then the next turn; no line about the curse. Ester's 3rd-level priest slots 9 -> 7 (the
   two casts). effects.py: **Cursed still on Seneca**, and Seneca's attack of opportunity on the
   Templar after it: `THAC0 19, -1 Cursed, ...`. **Remove Curse does not end Cursed.**
6. **Dispel Magic on Seneca** (the memory-made curse still on): every foe Paralyzed first
   (`foeset.py C eff=34`: the archers and the Guard hit Lex before each of his turns and crossed his
   icons out, twice). Lex's turn: USE, LEVEL to 3, Dispel Magic (176,59), a click on Seneca: `Dispel
   Magic on Seneca's Cursed: d100 = 20, needs 95 or less (50 + 5 x 9) -> dispelled`, then `Cursed
   ends on Seneca`. **Dispel Magic ends Cursed.** (It took the Paralyzed off the Templar and the
   Guard beside him too, and Seneca's Detect Invis.)
7. **How long a cast curse lasts**: Templar and Guard held again; Ester's Bestow Curse on Seneca
   (side 2/2) twice: saved (d20 = 17), saved (natural 20). Then Seneca given Paralyzed in memory
   (`addeffect.py 3 34`: a Paralyzed creature fails every save) and cast again, effects.py read at
   once: `Effect(owner=3, caster=2, id=12) secs 0 | Cursed (0 rounds)`; a second later gone. The log:
   `Ester gives Cursed to Seneca: -1 to hit`, the Guard's three swings at Lex, then `Cursed ends on
   Seneca` before Jenna's turn (Seneca's own, held, came between). **The curse's time is 0 rounds:
   it is gone by the target's next turn** (the 2026-11-08 log saw the same on the Templar: "Cursed
   ends on Templar came in the same round"). Seneca's side and Paralyzed put back.
8. **The new spell text in the box**: the game restarted with the changed Loader (`loadsave.sh
   fountain-user`), `spellsetup.py 2=9 104`, Ester's turn, USE, level 3, a right-click on Bestow
   Curse (194,97): the box shows the new text in seven lines, the last inside the box's edge.
9. Stopped: the watchdog, the dice log and DOSBox by their pids, the lock's holder. Nothing saved
   (autosave and quick_save off for the whole run).

## What the game does

- **Bestow Curse** (priest 3rd, spell 104): Cursed (effect 12), -1 to hit only (`-1 Cursed` in the
  attack's THAC0 line), a save allowed (the mod's `bestow_curse_save`), **0 rounds**: the record's
  +4 is 10h (0d1), +5 0 a level, +7 3Ch (a round). It is gone by the target's next turn, so a cursed
  foe hardly ever swings under it. Its range is a touch's: "too far away" two squares off,
  diagonally beside it cast.
- **Remove Curse** (spell 103, a touch spell: the target's portrait) does not end Cursed; nothing in
  the log for it.
- **Dispel Magic** ends Cursed (d100 against 50 + 5 x the dispeller's level).
- **Wake of the Ravager**: its Bestow Curse (158) is 0d1 + 1 turn a level; the Loader's
  `bestow_curse_lasting` (2026-12-06) writes Shattered Lands' 0 a level, the unit a round, taking SL's
  curse to last until removed: by the record that makes the sequel's as short as SL's. Not played in
  the sequel. ("Until removed" in these records is the unit D8F1h, -9999: the sequel's own Remove
  Curse, 157, has it.)

## Docs put right

spelltexts.py's Bestow Curse text (SPIN 105), HOW-THE-GAME-WORKS.md (Bestow Curse, Remove Curse),
RAVAGER.md, ravager.py's comment on `bestow_curse_lasting`, reports/spells-against-the-manual.md and
reports/ravager-spells-against-the-manual.md.
