# 2026-12-06: the nine 8th and 9th-level wizard spells in a Wake of the Ravager fight

The build under test: branch `claude/ravager-high-wizard-spells`, DSCLOG2 assembled from it, the Loader's
start of a fresh copy of the sequel (`logs/files/2026-12-06-ravager-high-spells-run.sh TAG`): Ar'anda a
preserver of 18th level knowing all nine, HP 250 for the four, base AC -10 for her, the Draxans in Tyr's street
400 HP. Test edits only; nothing saved (autosaves off). Dice logs kept as hs-TAG.txt in the work folder.

## What was played

| Spell | Run | Seen |
|---|---|---|
| Fireball (control) | a5 | works; a Fireball copy numbered 331 did nothing: the program's 148h limit |
| Tempest | a6 | 20d10 to each in the area; "saved: no damage" on a save; three Draxans killed |
| Lightning Storm | a9 | 6d12 = 40 to a Draxan (failed), 17 of 34 to Thy'rokh (saved: half). It reaches the party too |
| Iron Body | a9, b1 | "effect 117 on Ar'Anda"; her portrait and the top box read Iron Body. a9 (the first try): her Lightning Storm still cast. b1 (HS_LIMIT): her next wizard spell did nothing, the slot spent (WIZ 1/2 after two casts). No foe struck her, so the damage rule wasn't seen |
| Laeral's Invisible Blade | b2 | the sword appears where aimed, named Mordenk's Sword (the summons' own), 300 HP, AC -10, fights at its turn |
| Sunstrike | b2 | 8d8 = 32, the Draxan saved: 16 |
| Volcanic Circle | b2 | 8d10 to each in the circle, no save (45 to a Draxan, 44 to the blade beside it) |
| Sunburst | b2 | "lasts 6 rounds unless saved against (2d4)"; the Draxan failed: Blind |
| Mystic Shield | b2 | dropped on Terrannus's portrait: "gives Spell Invulnerability to Terrannus" (Minor Globe's effect) |
| Immunity to Undeath | b2, b3 | effect 118 on everyone in the area, the Draxans too: HS_WARD_SAVE changed to help no foe (b3). The portrait's line overran with the full name: the effect is now Undead Ward. The +20 itself wasn't seen (no Draxan casts a warded spell; Hold Person found NO TARGET on one) |

## Found and fixed

- **The spell limit**: casts of 328 and up did nothing (80593h, 96E93h, 754D6h compare with 148h).
- **The area key**: an area spell acts as its area entry's key spell; each new area spell got an entry.
- **DOSBox died at the fight's first blow** (a7, a8: the game quit to DOS): DV_HIT, in the tail, near-called
  HS_IRON_HIT in the segment. Now by SEG_CALL; b1-b3 fought on without a fault.
- **Iron Body's no-wizard-spells** was first a "not known" answer at NS_KNOW, which the USE screen never asks;
  now at the cast (HS_LIMIT, site 175).
- **Immunity to Undeath** went on foes in its area; their saves no longer gain.
- **Undead Ward**: the effect's shorter name for the portrait line.

## Water

No new area (Tyr's street, as before).
