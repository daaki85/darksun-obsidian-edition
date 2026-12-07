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
| Iron Body | a9, b1, c1 | "effect 117 on Ar'Anda"; her portrait and the top box read Iron Body. a9 (the first try): her Lightning Storm still cast. b1 (HS_LIMIT): her next wizard spell did nothing, the slot spent (WIZ 1/2 after two casts). c1: her own blow "+8 STR 20"; walked among the Draxans (her thief class taken off, so she didn't hide), two Bone Mace hits for 3 and 1 left her at 250 HP |
| Laeral's Invisible Blade | b2, c2 | the sword appears where aimed, 300 HP, AC -10, fights at its turn. b2: named Mordenk's Sword (the summons' own); c2: Laeral's Blade (HS_BLADE writes creature 4's name), in the dice log and the turn order |
| Sunstrike | b2 | 8d8 = 32, the Draxan saved: 16 |
| Volcanic Circle | b2 | 8d10 to each in the circle, no save (45 to a Draxan, 44 to the blade beside it) |
| Sunburst | b2 | "lasts 6 rounds unless saved against (2d4)"; the Draxan failed: Blind |
| Mystic Shield | b2 | dropped on Terrannus's portrait: "gives Spell Invulnerability to Terrannus" (Minor Globe's effect) |
| Immunity to Undeath | b2, b3 | effect 118 on everyone in the area, the Draxans too: HS_WARD_SAVE changed to help no foe (b3). The portrait's line overran with the full name: the effect is now Undead Ward. c1: Undead Ward on all, then her own Fear over party and Draxans: Gerakis "+20 other = 38 ... saved", the Draxans' saves plain (Terrannus rolled a 1) |

## Found and fixed

- **The spell limit**: casts of 328 and up did nothing (80593h, 96E93h, 754D6h compare with 148h).
- **The area key**: an area spell acts as its area entry's key spell; each new area spell got an entry.
- **DOSBox died at the fight's first blow** (a7, a8: the game quit to DOS): DV_HIT, in the tail, near-called
  HS_IRON_HIT in the segment. Now by SEG_CALL; b1-b3 fought on without a fault.
- **Iron Body's no-wizard-spells** was first a "not known" answer at NS_KNOW, which the USE screen never asks;
  now at the cast (HS_LIMIT, site 175).
- **Immunity to Undeath** went on foes in its area; their saves no longer gain.
- **Undead Ward**: the effect's shorter name for the portrait line.
- **Laeral's Blade**: the summons now has its own name (the coordinator's review).
- **Icons drawn** (Daaki's ask): nine of the mod's own in place of recoloured templates (ravhigh.ART), seen on
  USE's levels 8 and 9 (d1: ![8th level](img/2026-12-06-high-spells-icons-8th.png)).
- **The descriptions read UNKNOWN on USE's right click** (d1): NS_INFO took every new spell's number there as an
  item's power with no text (the item box's rule for the lemon and its kind), the USE screen calling the same
  INFO. NS_HELD now asks whether the item at the caller's [BP-0Eh] has that power; d2 and d3 show each text.
  Laeral's and Tempest's were cut to fit the box's 7 lines (d3: ![Tempest](img/2026-12-06-high-spells-tempest-description.png)).

## Water

No new area (Tyr's street, as before).

## A level up offers them (Daaki's question, runs L1-L3)

`logs/files/2026-12-06-ravager-high-spells-levelup.sh TAG`: nothing taught, Ar'anda a single-class preserver one kill
short of the next level (the mod's table: 16th at 2,250,000, 18th at 3,000,000), the Draxans at 1 HP, Computer
Control for all.

- **L2, 15th to 16th**: "Ar'Anda is now a 16th level Preserver", then CHOOSE A SPELL at LEVEL 8: the game's six
  8th-level spells, then Lightning Storm, Sunstrike, Laeral's, Mystic Shield, Sunburst, Iron Body
  (![8th](img/2026-12-06-high-spells-levelup-8th.png)). LEVEL cycles 1-8 only: no 9th-level page at 16th.
- **L3 (HS_XP=2999000 HS_LEVEL=17), 17th to 18th**: LEVEL 9 shows the game's nine and Tempest, Volcanic Circle,
  Immunity to Undeath (![9th](img/2026-12-06-high-spells-levelup-9th.png)).
- L1 was lost: the script's first Escape, with no screen up, brought EXIT GAME, and a click after it quit the game.
  The script now presses only `c` there.
- HP read 250/129 on the portrait box: the test's HP 250 edit over her own most (a test edit, not the game's).

## Iron Body's and Immunity to Undeath's icons redrawn (Daaki's picks, run L4)

Daaki didn't like the two as first drawn (solid shaded pictures). The game's own spell icons, all of them seen up
close, are a mottled ground of one colour family with a symbol carved in: a one-pixel dark line with a lit pixel
to its right or below, never a shaded object. Options were drawn that way
(![Iron Body](img/2026-12-06-high-spells-iron-body-options.png),
![Immunity to Undeath](img/2026-12-06-high-spells-undeath-options.png)); Daaki chose I-G, a great helm on black
iron, and U-F, an ankh on sun gold. L4 (17th to 18th) shows both in the level up's pages
(![9th and 8th](img/2026-12-06-high-spells-new-icons-levelup.png)).
