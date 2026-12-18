# Unused SSI art in DOSBox, 18 December 2026

I used private game copies and the fresh-sl and fresh-wotr saves from the
area tests. I switched off autosaves and quick saves in both. Each layout
uses the two fires, circle and giant together. A talk answer starts the
fight. No game files are part of these examples.

First pass. From area 41 in SL I went right twice through the temporary
door into 2, then Up three times to 1. In Wake I went left twice and up
four times to 53 via 50. The prepared talks decoded to GPL 226 and 332,
portrait 34 in SL and 9 in Wake. L hid the panel. Both games showed the
circle and both fires. At 23:00 only the western fire cast light.
The giant closed and attacked Cermak in SL. In Wake the guards killed
him in the first round. I restored 1352 and 311 seconds and quit.

Day replay. I set the test giant to 450 HP and AC -6 so that the party
would have time to see him swing. I used the complete private animation
with Wake's original north and east sequences. After the doorway I hid
the panel, used Look and clicked the lips. I chose the first answer,
returned to Walk and pressed G on party turns. The giant walked east and
attacked K'ratchek in SL. In Wake he attacked Gerakis, missed on a
natural 1 and then hit for 9. No clock changes or saves on this run.

Night replay. I entered through both doors again, set 23 with
`gameclock.py` or `ravclock.py`, checked 23:00 on the panel and
hid it with L. The lit fire brightened a patch of sand in SL and paving
in Wake. The eastern ring of stones and the circle stayed dark. I spoke
to the druid and the thief again. This time the giant hit Gerakis in
both games, for 10 in SL and 9 in Wake. I restored the original clocks
(1334 and 307 seconds), stopped both sessions and made no saves.
No usable water, jugs or waterskins at either camp.

## Repeat the test

Start with the [flag layouts](../areas/flags/) and their doorway route.
Keep the druid or thief. Remove the triggers, flags and other scenery.
Clear a path to the party. Use the following pixel positions, measured
at the feet. Add the four objects from **Unused SSI art**.

| Game | Cold fire | Lit fire | Circle | Giant | Talker |
| --- | --- | --- | --- | --- | --- |
| SL | 1064,990 | 898,992 | 952,1000 | 884,958 | 1016,968 |
| Wake | 1304,1406 | 1138,1408 | 1192,1416 | 1124,1374 | 1256,1384 |

Give the peaceful giant the group Giant. Set the talker's Face to
34 or 9. Use this talk and choose the first answer.

```text
Line Beware the giant by the fire.
Answer end I'll face him.
fight Giant
Answer end I need more time.
```

[Full DOSBox captures and editor views](../../reports/area-editor/unused/).
The fight clips slow down the approach and hold the ending.

| Game | Day | 23:00 | Face | Day fight | Night fight |
| --- | --- | --- | --- | --- | --- |
| SL | [Camp](../../reports/area-editor/unused/sl-day.png) | [Camp](../../reports/area-editor/unused/sl-night.png) | [34](../../reports/area-editor/unused/sl-talk.png) | [Watch](../../reports/area-editor/unused/sl-day-fight.gif) | [Watch](../../reports/area-editor/unused/sl-night-fight.gif) |
| Wake | [Camp](../../reports/area-editor/unused/wotr-day.png) | [Camp](../../reports/area-editor/unused/wotr-night.png) | [9](../../reports/area-editor/unused/wotr-talk.png) | [Watch](../../reports/area-editor/unused/wotr-day-fight.gif) | [Watch](../../reports/area-editor/unused/wotr-night-fight.gif) |
