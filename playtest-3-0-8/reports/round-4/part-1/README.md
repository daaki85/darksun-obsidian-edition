# Round 4 · Part 1 · Movement in combat

Obsidian Edition `e97bdc8092a3a337d99dc20d3323c854c93b3927`  
Dark Sun Recompiled `e375c0d9e2c0693f34422890a3265676f117f546`  
Linux, 1920 × 1080 wide view.

**No movement fault reproduced.** No turn hung. Both parties combined two slow members with two fast ones. I did not try four slow members together.

## Shattered Lands

I used a copy of the old pens-after-arena save. Gerakis and K’ratchek were already a half-giant and thri-kreen. I set only the race bytes for Cermak and Cilla to dwarf and halfling in the copy before loading. This checks conversion of old rates with a staged roster. [Before](sl-before.SAV) · [After F5](sl-pens.SAV) · [Load log](sl-load.txt).

| Member | Old | First turn box | After F5 and reload, before combat |
|---|---:|---:|---:|
| [Gerakis](slspider-0-2.png) | 12 | 15 | 15 |
| [K’ratchek](slspider-1-1.png) | 15 | 18 | 18 |
| [Cermak](slspider-2-1.png) | 12 | 6 | 6 |
| [Cilla](slspider-3-1.png) | 12 | 6 | 6 |

I jumped to area 5 at (88,32) and added Dark Spiders 147 and 255 at (77,31) and (90,41). Other creatures joined in. The [spider](slspider-39-1.png) had Move 15 and reached the party. K’ratchek killed one in the first round. One target was out of reach that turn, and play continued. Cermak went down from poison. The fight [ended](spider-end.png) in five rounds, with nine kills counted, including five tool kills. No permanent stall. This was a mixed-speed party.

I started without aid. In round two I lowered hostile side 2 to 1 HP. The Shadows needed enchanted weapons, so I removed five with the playtest kill routine and healed the three standing members in round three. [Combat log](sl-fight.txt) · [Turns](sl-turns.txt) · [Reload](sl-reloaded.txt).

For the second fight I reloaded in the pens, restored HP, staged level 7 spellcasting, added a Dune Reaper at (97,21), then held the non-party combatants after the opening attacks. Legcrusher knocked out Cilla before she could change shape, so I made Gerakis a level 7 druid for the check. Cermak cast Haste. Gerakis showed [30](haste-cast.png), [48 as a wyvern](sl-wyvern.png), [30 back in his own shape](sl-normal-300.png), then [15 when Haste expired](sl-normal-150.png). K’ratchek and Cermak went from 360 and 120 points to 180 and 60. Cilla had no second turn. I stopped this fight after expiry. [Log](sl-shape.txt) · [Turns](sl-shape-turns.txt).

### Control from round 3.0.5

I also loaded [Wyrm’s Belly](sl-wyrm-old.SAV) without changing its roster. Tezral went from 12 to 15, Rick from 12 to 6 and Bzz’klkd’ng from 15 to 18. A local fight ended before the three got their turns. I [saved](wyrm-save.png) before that fight and [reloaded](sl-wyrm.SAV). [Readings](wyrm.txt).

After reload I added a Guard and Dune Reaper in the same room. I raised both to 300 HP to keep them alive for the turn checks. [Tezral](ctrl-0-2.png) showed 15, [Rick](ctrl-2-1.png) 6 and [Bzz’klkd’ng](ctrl-3-1.png) 18. I stopped after seeing their boxes.

## Wake of the Ravager

I staged the same four races in a copy of ravager-after-ambush by setting Ar’Anda to halfling and Terrannus to dwarf. Thy’rokh and Gerakis were already a thri-kreen and a half-giant. [Before](wake-before.SAV) · [F5 in Tyr](wake-tyr.SAV) · [Load log](wake-load.txt).

| Member | Old | First turn box |
|---|---:|---:|
| [Ar’Anda](elem-0-1.png) | 12 | 6 |
| [Terrannus](elem-1-1.png) | 12 | 6 |
| [Thy’rokh](elem-2-2.png) | 15 | 18 |
| [Gerakis](elem-3-1.png) | 12 | 15 |

I [placed](wake_spawns.png) objects 425, 423 and 62 at (76,76), (79,78) and (73,80) on Tyr’s street and put their creatures 25, 26 and 28 on side 7. I topped up the party before the attack, including Terrannus from 1 to 64 HP. I passed the first round after Thy’rokh opened on Prosser. The [Fire Elemental](elem-26-1.png) reached Terrannus that round. The [Water Elemental](elem-23-1.png) reached Thy’rokh in round two. [Prosser](elem-27-1.png), the verini, paralyzed Gerakis at range. Extra copies appeared during this staged encounter and fought one another. That limits what this fight says about difficulty. [Mid-fight](wake-mid.png) · [Combat log](wake-fight.txt) · [Turns](wake-turns.txt).

Across the original three foes’ observed turns, the starting totals were always 60, 120 and 150 points respectively. No enemy was weakened. The [fight ended](wake-over.png) in four rounds. I [reloaded](wake-reload.txt) and found all four rates unchanged. I jumped to the soldiers’ house in Tyr (94,8) for the second set of turn boxes. [Ar’Anda](wd-0-1.png) 6, [Terrannus](wd-1-1.png) 6, [Thy’rokh](wd1.png) 18 and [Gerakis](wd-3-1.png) 15.

I made Terrannus a level 7 druid with 130 HP and restored the party’s health for the second fight. I topped him up once during it. He shifted from 6 to [24 as a wyvern](wd-wyvern.png) and [back to 6](wd-return.png). I stopped on that turn. [Log](wake-shape.txt) · [Turns](wake-shape-turns.txt). I played the timed Haste check in Shattered Lands only.

In the turn traces the columns are elapsed seconds, map object, creature number, name, HP, side, sprite column and row, base movement and current points. The initial sample can precede combat. A moving creature may have spent points before capture.

Played by Codex
