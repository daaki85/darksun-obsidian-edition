# New shines for magic items (2026-12-29)

Both games on Dark Sun Recompiled (`--headless`, 1920x1080, zoom 5) with the Loader, on 3.0.4's and 0.3.4's branches with their features. Items were written into the
pack and the hands in memory; nothing was saved.

| Case | Seen |
| --- | --- |
| Shattered Lands' inventory (`pens-after-arena`): Bloodwrath, El's Shield, Terror Blade, Soulcrusher, Drake Armor, Dragonsbane, plain +1 to +3 weapons | Fire, ripples, violet, sparks and glints, 60 pictures a second |
| Wake's inventory (`ravager-aurumvorax`): El's Shield, Bloodletter, Life Stealer, the Crystal sword, plain weapons, a ring | The same; the ring and a necklace shine as the game has them |
| The party with weapons, a shield and armor, standing and walking, both games by day | Each in its own way, the rest of the figure as before |
| Midnight in Tyr | The shine stays bright on a darkened weapon |
| Shattered Lands under a talk box | Dimmed with the map |
| `DS_WIDE_SHINE=0` | The games' own shine |
| On the ground, both games: named and plain magic weapons dropped in a pile | They shine there too, 60 pictures a second |
| Wake's ranged-weapon stall, and Celgor's shop in the pens (`selling-junk-celgor`) with magic items in the pack | The magic goods and the pack shine; prices and buttons as before |
| A fight, Shattered Lands (`fountain-user`) and Wake (the Draxans' ambush of a new game), Computer Control | The weapons shine while their bearers stand, walk and strike; the bursts and words over them are right |

**Not seen**: Shattered Lands at midnight outside a talk.

**Found and mended on the way**: icons over 16 dots wide or tall kept the old shine. A window inside another keeps *twice* the other's number in the
game's table of places, and the program read it as the number. Bare skin beside magic arm guards lost its own
shade when the guards were marked as shining; skin is never marked now (GitHub's tests on the game files found it, a look at the figures had not). **Not new**: when a member walked away from someone who stands and breathes, bits of
the member stayed behind for a third of a second (`DS_WIDE_EASE=0` had none). Recompiled's pull request 477 mends it; played with both together, they are gone.

**Ways**: a second game at the same time needs a mod folder of its own, for two Loaders in one folder dress and shade only one of the games. In the pens, moving the
clock to midnight brings Kurzak's call after a few seconds, so film before it or in Tyr.
Celgor's shop: the look eye, a click on Celgor (144,56), the talk icon (163,86), answer 1, clicks through the talk, answer 1.
The ambush in Wake: START NEW GAME, about 80 seconds of film, answer 3, then Return for each box. Computer Control is bit 20h of the creature record's +18h there;
`autoplay.py` writes Shattered Lands' +21h, which in Wake is a letter of the name.

## The items that had no shine

Played in Recompiled, wide, both games, with the items given to the first member (`stillshine.py`).

| Looked at | Seen |
| --- | --- |
| Shattered Lands' inventory: a plain letter, two spell scrolls, two psionic rings, the Helm +1, the Braxat Shield, Grey's Scale and its helm, the founder's ring, Ular's Collar, the Wyrm Silk Robe | All shine but the letter, whose picture is the scrolls' |
| Shattered Lands' inventory: 12 of the magic fruits | Each shines in its own color |
| Wake's inventory: a one-use scroll, the purple potion, 10 magic fruits | The same |

**Not seen**: DOSBox (the icons are the game's own kind of cycled picture, as the older shines are), the Helm +1 and the Braxat Shield on a figure.
