# Party weapons in DOSBox, 20 December 2026

I ran the Loader on disposable copies with saving off. I restored the edited items and saved no game.

## Shattered Lands

I loaded fountain-user at 320 × 240. On the first two loads the build check flagged label_put alone. A third load passed the full check and a second check of label_put after the conversation. The first two results resemble the [6 December observation](../HISTORY.md). No DOS helper changed.

* I dismissed Pehtucl's speech, held combatants 24 and 25 with effect 34 in test memory and guarded until Ester could fire across six squares. With her wooden bow she hit the Templar on 17 and 9. On reload I made item 10 the Loader's obsidian javelin before the conversation. Ester hit the same Templar on 13. I moved the pointer off the combat log before pressing L to hide it.
* I used outfitlive.py to take off and restore Lex's leather shield (member 0, slot 10) and Seneca's Shadowseeker (3, slot 3). Seneca is a cloaked halfling Fighter/Thief with another magical blade in the other hand. The first Lex comparison picked no class for the half-elf. I corrected the checker to follow the dresser's layer lookup. On the third load both the walking and combat pictures matched byte for byte after each change for both members.

![Ester using her bow](img/2026-12-20-sl-bow.png)
![Ester throwing her javelin](img/2026-12-20-sl-javelin.png)

Seneca walked to the Templar. While he stood there, pixels (220,146) and (222,144) cycled through three blue shades without a pose change. He missed on 7 and hit on 15 with Shadowseeker +1, then hit on 16 with Bone Hayneedle +1 in the other hand.

![Seneca striking the Templar](img/2026-12-20-sl-dual.png)

## Wake of the Ravager

I started in Tyr at 640 × 480, checked the DSCLOG2 tail and attached the dice log with saves disabled. Before the ambush I copied Gerakis's two hand records, then used `ravsetitem.py 14 700::2 13 701::1:24` for a bow and arrows. I ended the other turns. Gerakis hit Draxan 23 with a wooden arrow on 17 for 3 damage. I changed item 14 to 702 in slot 2. At close range Gerakis hit Draxan 21 with the obsidian javelin on 4 for 13 damage.

![Gerakis's arrow hits](img/2026-12-20-tyr-bow.png)
![Gerakis's javelin hits](img/2026-12-20-tyr-javelin.png)

The figures overlap in Tyr. The combat log identifies the hits. I also checked the Loader's OBJEX2.GFF directly. For each RavDresser.wanted() entry I compared the BMP and CBMP with Sources.pictures built from the live gear, class and age. Both banks matched for all four members including half-giant Gladiator 308 with the javelin. After restoring items 13 and 14 I checked again. Both of his banks matched with two magic swords.

## Limits

These are live examples. The 291 outfits per palette were checked separately in the rendered review. I did not observe a long-range metal javelin shot in Tyr or measure its palette timing. I used the opening encounter for Wake and reloaded the fountain save in Shattered Lands. No new areas or water sources.

## Renderer comparisons

[Shattered Lands](img/2026-12-20-sl-party.gif) · [Wake of the Ravager](img/2026-12-20-tyr-party.gif)

Each side shows native size and 3×. From the top, a half-giant Gladiator fires a javelin, a halfling Fighter/Thief uses a pick and mace, and a half-elf Fighter/Preserver carries a sword and wood shield. Both columns use the same poses and offsets. The GIFs hold the release for comparison and show the palette cycle at preview speed. The Wake release illustrates the ranged pose. The ordinary javelin used the close attack in the fight above.

I also compared the cycling palette indices in the shared renderer against the earlier pictures for 14 magical loadouts across 291 class and body combinations. The counts matched in each of the 15 standing and walking frames and nine melee frames. Both games use these poses. This test runs before Wake's palette conversion.
