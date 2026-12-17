# Wake of the Ravager: Dragon Kings' spell slots past 20th (2026-12-17)

What was played: the phase 2 slots (a wizard's 10th level, a cleric's 8th to 10th, Dragon Kings' tables from 20th
to 30th: `tables.DK_WIZARD_TENTH`, `tables.DK_PRIEST_HIGH`), on the Loader's patched game with DSCLOG2 built from
the branch. Test edits only (levels, XP, slots left), never saved.

## A rest refills them

`logs/files/2026-12-17-ravager-dk-slots-rest.sh`: the Roost, Ar'anda a 25th-level preserver, Thy'rokh a 30th-level
air cleric, the rent, the ring. After the rest (`ravlevel.py show`, `ravmem.py`):

- Ar'anda: wizard slots 5 at levels 1-9 and **2 at 10th** (Dragon Kings' 25th: 2).
- Thy'rokh: priest slots 12, 12, 11, 10, 9, 9, 8 (9 each plus WIS 18's bonus) and **4, 3, 3 at 8th, 9th, 10th**
  (Dragon Kings' 30th: 4, 3, 3; WIS gives nothing above 7th).
- The dead get nothing: Terrannus is dead in the Roost save (status 7), and his slots stayed 0 at the rest. The
  first tries made him the cleric and read that as a failed refill.
- Without the dice log attached the rules are off (`rules 0x0000`): the game's own rule gave a 25th-level
  preserver 4 at 10th and a cleric 7, 6, 4, 2. Attach it before the look at the ring.

## The USE screen

The LEVEL button now goes round 1-10 for both (pictures `files/2026-12-17-ravager-wizard-10th.png`,
`files/2026-12-17-ravager-priest-8-10.png`): the cleric's 8th page Reverse Winds (PRI 4/4), 9th Disruption (3/3),
10th Insect Host (3/3), and no Rift (234: EL_SPHERE refuses it to a party member). Ar'anda's 10th: Wall of Ash
(taught with `ravknow.py 114`), WIZ 2/2.

**Found and fixed**: the 10th page's SPELLS LEFT had no line for either. The lines are the dice log's
(`dicelog.slots_lines`, from `game.spell_slots`, spell levels 1 to `SPELL_LEVELS`, 9): the sequel's layout now
sets `SPELL_LEVELS` 10 (`ravlog.py`), and the 10th line shows (keys 9Ah and AAh).

## The level up

`logs/files/2026-12-06-ravager-high-spells-levelup.sh` with `HS_XP=4124000 HS_LEVEL=20` (the street fight, Ar'anda
20th to 21st): CHOOSE A SPELL opens on LEVEL 10 with Dome of Invulnerability, Magical Plague and Wall of Ash, and
no Rift (113: RIFT_CUT takes it off the page). Picture `files/2026-12-17-ravager-pick-10th.png`.

## Not played

A cast from the new priest pages (Reverse Winds, Disruption, Insect Host) in a fight.
