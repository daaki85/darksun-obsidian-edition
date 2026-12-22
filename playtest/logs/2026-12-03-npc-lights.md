# Approved NPC lights in the native games

DOSBox loaded disposable copies of the slave-pens and templar-offices saves. A clock fixture set midnight. A camera and party-position fixture brought each original placement into view. In each pair the left exposure suppressed only the selected NPC’s light. The right exposure restored the Loader’s published profile.

![Slave pens guard at midnight](../reviews/npc-lights/sl-guard.png)

Shattered Lands, slave pens. Map thing 226 retained placement 22 and object 90. The guard’s warm 20-pixel pool centred at screen (152, 77). The other light at (133, 143) stayed on through both exposures.

![Tyr templar at midnight](../reviews/npc-lights/rav-templar.png)

Wake of the Ravager, Tyr. Map thing 46 retained placement 61 and object 122. The templar’s torch contributed the sole visible centre at (162, 63). Suppressing that profile reduced the native centre count to zero.

Both guards used a nine-pixel vertical offset in their standing pose. The Loader reads each actor’s native sprite height and the renderer follows its current position. The eight-placement regression checks both record layouts, same-picture neighbours, daytime roof filtering, death and the hostile-loot gate.

## Hostile drop in Pehtucl’s ambush

In a disposable copy of the fountain ambush save, none of the NPCs held a torch before the fight. When Pehtucl turned the guards against the party, the Loader staged one full torch, item 262, on creature 5 (map thing 32, original placement 22). The combat fixture reduced enemy HP to one and put that guard within the party’s reach. The party used the game’s normal attacks. After the kill the guard’s HP was zero, thing 32 no longer resolved to a creature, and the same item 262 was in loot container 148 with object 2750 and all 60 minutes. No save was made after the fixture changes.
