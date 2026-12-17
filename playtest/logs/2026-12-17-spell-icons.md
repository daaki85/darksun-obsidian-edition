# Two wizard signs on USE

2026-12-17, DOSBox with the Loader from codex/spell-icons. Both pictures came from the running
games. Both resource copies matched the generated signs byte for byte, kept the outer frames
pixel for pixel and left the Turning icons unchanged.

![Gaze Reflection, Minor Spell Turning, Spell Immunity and Spell Turning at 6×](img/spell-icons/pairs.png)

## Shattered Lands

Loaded pens-after-arena with quick saves and autosaves off. At 320×240 the build check reported
only the previously recorded label_put difference. Opened USE, set Cermak's known byte for spell
6 from 0 to 1 and selected him. The eye was second on Mage level 1. Hovering at game (200,65)
showed GAZE REFLECTION. Restored the known byte and stopped without saving.

![Cermak's USE screen](img/spell-icons/gaze.png)

## Wake of the Ravager

Loaded ravager-after-ambush in a separate game folder, checked the helper with ravtail.py and
kept the sequel's 640×480 window. RAV_SKIP=new_spells left the new records in RESOURC2.GFF,
so this picture is with New Spells present. The resource tests exercise both settings.
Recorded Ar'anda's known spells, wizard slots and first level before running ravknow.py 101 18.
Opened USE and pressed LEVEL three times. The blue shield on level 8 read SPELL IMMUNITY at
game (182,65). Restored all three values and stopped without saving.

![Ar'anda's USE screen](img/spell-icons/immunity.png)
