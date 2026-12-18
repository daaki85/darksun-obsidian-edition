# Borrowing area art in DOSBox

Private copies of both games with the [two layouts](../areas/imports/) installed. DOSBox 0.74-3
on a private display. Same local saves and access door as the [doorway tests](2026-12-17-area-editor.md). No memory edits.
SL starts with the pens save and the test doorway from 41 to 2. Ravager starts in Tyr.

SL started at 320x240 in region 41. Right twice reached 2 at 984,968. Up three times reached 1
at 984,968. A grey frame, dark paving and the chest appeared.
Down twice took the leader to 984,1000 across the new paving. No water source added.

Ravager started at 640x480 in area 50 at square 78,87. Left twice and Up four times crossed into
53. The borrowed chest was visible but the floor was black. The built map used tile number zero
for the import. Its picture decoded correctly from the file. Reserve zero and try the common
sand and Tyr paving tiles, with the visitor further from the gate.

With tile 0 reserved, the same Tyr route led to 53 at 75,84. Brown SL sand now covered the
arrival spot. The grey frame and chest stood west of the party.
Down three times crossed the imported sand to 75,87. No water added.

SL repeated the route and walked three squares south to 984,1016. Tyr paving showed, but a menu
frame appeared at the visitor's feet in both games. Both RESOURCE files have BMP 12000. Exclude
their chunks from private number allocation and restart both games.

After excluding RESOURCE ids, SL showed Tyr paving, a Ravager thief and the green chest. Down
twice took the leader from 984,968 to 984,1000. Ravager showed the SL visitor, red chest and
Gythka. Down three times took the leader from 75,84 to 75,87 across SL sand. Both games stayed
out of combat. No usable water, jugs or waterskins seen at either entrance.

![SL - At the doorway](../../reports/area-editor/sl-imports-arrival.png)

![SL - After walking south](../../reports/area-editor/sl-imports-walk.png)

![WotR - At the doorway](../../reports/area-editor/wotr-imports-arrival.png)

![WotR - After walking south](../../reports/area-editor/wotr-imports-walk.png)
