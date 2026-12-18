# 2026-12-17: thieves' illusions past 20th and the Shinobi's (branch claude/thief-illusions)

Phase 3 of Daaki's high-level spells plan, played in both games with the branch's Loader (worktree on
claude/high-level-slots-dk with claude/spells-all-levels-review merged). Test edits only, never saved.

## Wake of the Ravager

**A 28th-level thief of no kit casts illusions** (street fight from a new game, `th-run.sh` as
`logs/files/2026-12-17-ravager-priest-fight.sh` with the thief's edits):

- Gerakis (member 3) made a 28th-level thief (`ravlevel.py set 3 5625000 5 17,0,0 28,0,0`), spells known set
  with `logs/files/2026-12-17-ravager-know.py 3 clear 4 17 41 44 49 65 86 92` (Color Spray, Invisibility, Fear,
  Improved Invisibility, Rainbow Pattern, Summon Shadow, Mass Invisibility, and 92, an 8th-level spell not on
  the thieves' list), wizard slots 5 5 5 5 4 2 (`ravmem.py wslots=...`, the ROGUE_SLOTS row of 28th).
- His turn, C: the USE screen opens on MAGE, LEVEL 1. The LEVEL button pages 1, 2, 4, 5, 7 and back
  ([pages](files/2026-12-17-ravager-thief-illusion-pages.png)): 1 Color Spray, 2 Invisibility, 4 Fear /
  Improved Invisibility / Rainbow Pattern, 5 Summon Shadow, 7 Mass Invisibility crossed out (known, no
  slot: a 28th-level thief has no 7th-level slot, [picture](files/2026-12-17-ravager-thief-7th-no-slot.png)).
  No 3rd or 6th page (nothing known there), and the 8th-level spell 92 is not offered.
- **Summon Shadow cast**: icon (175,58), then a floor click (215,83): a shadow stands beside the party
  ([picture](files/2026-12-17-ravager-thief-summon-shadow.png)), 5th-level slots 4 -> 3.

**A rest fills the slots past 20th** (`logs/files/2026-12-17-ravager-thief-rest.sh`, the Roost, a
night from Reyhan, a look at the ring): Ar'anda made a 25th-level Shinobi (kit byte 3), Thy'rokh a
28th-level thief of no kit, slots zeroed. After the rest: Shinobi **7 7 6 6 6 4 2** (SHINOBI_HIGH's 25th
row), thief **5 5 5 5 4 2 0** (ROGUE_SLOTS' 28th row). (Thy'rokh's priest slots are left over from the
save's cleric: the edit changed the classes only.)

## Shattered Lands

**The Shinobi's new 4th-level spells** (`fountain-user`): Lex made a 13th-level Shinobi (`kitset.py 0 17
13 3`), Fear and Rainbow Pattern taught (`spellsetup.py 0=13 hp=200 43 50`), Pehtucl's speech clicked
away, `toturn.sh 0`, U: LEVEL pages 1 and 4; page 4 shows **Fear and Rainbow Pattern**, WIZ 9/1
([picture](files/2026-12-17-sl-shinobi-4th-page.png)). **Fear cast** (icon 176,59, Tab, Return): "Fear
lasts 9 rounds (caster level 8 ...)", the thief level 13 less 5; two Arena Guards failed their saves
and turned Afraid.

## Learned

- Wake of the Ravager's spells known can be set for a test with `2026-12-17-ravager-know.py` (selector 320h,
  load + 3D62h: 39Ch + 15 a member, bit n spell n; spells 0-119 only).
- A spell known with no slot at its level still gets a page, its icon crossed out.
