# Part 1 • Prismatic Sphere and magic resistance in Wake

Obsidian Edition v3.0.4 on Dark Sun Recompiled v0.3.4-alpha, 1920×1080 wide under Linux. Two runs from [AfterAmbush.SAV](AfterAmbush.SAV) with [CHARSAVE.GFF](CHARSAVE.GFF), the supplied ravager-after-ambush files. These are the last unedited files before setup. No save made after changing the scene.

## What I saw

Ar’Anda cast [Prismatic Sphere](Spell.png) in the Crypt. Thy’rokh cast [Elemental Swarm](Swarm.png) while the sphere was still up. Under Detail, expanded, Saves, the elemental’s magic resistance was against **Prismatic Wall**. The next line, its saving throw, was against **Prismatic Sphere**. Ar’Anda had cast no wall.

* [Air](Air.png). Resistance 25%, d100 51, did not resist. Saving throw 8, saved. The elemental had 114/114 HP.
* [Fire](Fire.png). Resistance 25%, d100 44, did not resist. Saving throw 1, failed. The [summon](Flames.png) took 90 from Prismatic Sphere and died.

The name was right for the damage on both the Draxans and my party. The broad naming problem is in [the previous notes, row 21](../../known/spells-and-powers.md). The 3.0.4 changelog says the name is fixed. This remaining case concerns the resistance roll.

## Shorter route I used on the second load

1. In a copy with both automatic and quick saves off, prepare the kit’s area jumps. Load the save, use `startat.py --rav 0x43 7 87` and dismiss the intruder warning. I left the clock in the morning on this run. On the first run I had set it to midnight and tried two other Crypt locations before going to the southwest.
2. Use the 17 December ravager-know helper on member 0 with spell 109. Set Ar’Anda’s levels to 18/6/7 with a level 9 wizard cast. Set Thy’rokh to a level 30 fire cleric (air on the first run) with a level 10 priest cast. I used ravlevel and ravmem, set all four current HP to 240, and cleared the hit flag for Thy’rokh before casting. Do not save this setup.
3. Listen through the grate. Inspect the niche to its north and [go down](Passage.png). Choose the first threat. In round one, use Ar’Anda’s Mage level 9 spell on the cluster around her. On Thy’rokh’s turn cast the level 10 cleric spell near the sphere. At 3× zoom I got a summon at screen (119,608) on the second run. Two other squares gave NO LINE OF SIGHT.
4. Expand the Detail log with + and select Saves. Read the two lines about the greater elemental.

Played by Codex
