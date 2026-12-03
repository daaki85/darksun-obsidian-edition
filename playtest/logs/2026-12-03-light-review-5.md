# Day and night, review 5

## The Fire Fields in Shattered Lands

DOSBox 0.74-3 started a disposable copy with the game's region-start options `-k911 -r27 -x14 -y9 -s`. The native loader read region 1Bh and the party entered combat with its original Lesser Fire Elementals. The party stood at (232,152), with the camera at (72,48). No prop, sprite or actor record was substituted. The clock passed to the lighting calculation was held at midnight. The Linux test used file-backed guest RAM so the ordinary Loader and the playtest reader could share this DOSBox instance.

The original picture was 1077. Map thing 29 resolved to creature 10, **Lsr Fire Elem**, with 20 HP. Its feet appeared at (256,168). For the left image I cleared only its light profile. For the right I restored the Loader's two bytes, 2 and 23, and requested a fresh native redraw. The centre buffer contained (144,57), (208,105) and (176,137) in both exposures. The right image also had **(256,153), profile 2**, on the elemental at lower right. The lava continued animating between exposures.

![Same Fire Fields combat camera. Lower-right elemental's pool suppressed on the left and restored on the right](../reviews/npc-lights/fire-fields-elemental.png)

## What dropped

| Trial | Observation |
|---|---|
| SL hostile guard, fountain ambush | The native death drop moved full torch item 262, object 2750, into loot list 148. The neutral guard had no torch before Pehtucl's ambush. [Original trace](2026-12-03-npc-lights.md#hostile-drop-in-pehtucls-ambush) |
| Ravager, Tyr, before the attack | The Tyrian Soldier at (1512,440), map thing 38, creature 14, belonged to side 1. Its four equipment pictures were 816, 811, 821 and 607. The friendly miner and Caravan Master had no light items either. |
| Ravager, hostile soldier | I positioned the test party beside the original soldier and attacked with the sword pointer. The game changed the soldier to side 7. In the instrumented fight I gave the soldier 900 HP to keep it alive during inspection. The Loader added one item, 221, object 22750 with 60 minutes of fuel, to list 488. After repeated polls the list still had one torch. Both neutral NPCs still had none. |
| Ravager, native death | I reduced the soldier's remaining 874 HP to one and let the game resolve the attacks. The combat log recorded the kill. Creature 14 reached zero HP, the soldier left its live map slot and the very same item 221 appeared in list 465, still with 60 minutes. The scan found one torch across all item lists. |
| Ravager, normal-HP first trial | The soldier died, but the post-fight scan found no torch in any list or item record. That run did not record the per-poll placement identity. The longer-lived trial proves the path can succeed, but does not establish a guaranteed drop. |

Autosave and quick save were disabled in the disposable fights. The regression covers each of the 48 original placements in the two games, including hostile eligibility, a same-picture neighbour, a pre-existing matching item and the different fuel defaults for torch and lantern. These checks simulate the item insertion. The two native traces above follow actual item numbers to loot.

On the combined branch I repeated Tyr with the soldier’s original 61 HP. Before the attack his equipment occupied list 488 without a torch. The game changed his side from 1 to 7 and the Loader added torch 221. The next observations showed 61, 36, 10 and finally zero HP. After the native kill, the same torch was in loot list 465 with all 60 minutes. The other newly hostile carrier, creature 6, received a separate torch (234, list 509). The miner and Caravan Master remained neutral and received neither. This repeat used the ordinary attack and native HP throughout.

## PR order and helper identity

The foundation before the lantern slot is mod #524 followed by #555, and Recompiled #68 before #69.

| Step | Mod | Recompiled |
|---|---|---|
| Lantern slot | [#556](https://github.com/daaki85/darksun-obsidian-edition/pull/556) | [#69](https://github.com/daaki85/darksun-recompiled/pull/69) |
| Helper memory pass | [#570](https://github.com/daaki85/darksun-obsidian-edition/pull/570) | [#75](https://github.com/daaki85/darksun-recompiled/pull/75) |
| Carried-light radii and rest | [#569](https://github.com/daaki85/darksun-obsidian-edition/pull/569) | [#74](https://github.com/daaki85/darksun-recompiled/pull/74) |
| World and NPC lights | [#572](https://github.com/daaki85/darksun-obsidian-edition/pull/572) | [#76](https://github.com/daaki85/darksun-recompiled/pull/76) |

The last branch in each repository includes the preceding feature branch and targets it as its PR base. Review and land bottom-up after Daaki approves. At the combined tip, DSCLOG.EXE has MD5 `862c2d94739cc39884328f0d6ee8f61a`; DSCLOG2.EXE has `b221cefb361d27db9ed7ef5f2f8e124f`. Recompiled selects `ds1o-862c2d94` and `ds2o-b221cefb`. The combined startup, light and helper checks passed 46 tests and 29 subtests.
