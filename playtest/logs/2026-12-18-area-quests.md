# Packed quest flags in DOSBox

Private copies of both games with the prepared saves at the area editor
test doors. No live memory edits. I used the two layouts in
[areas/flags](../areas/flags/). The watch keeps a whole number. Beacon
and Gate share the following word at bits 0 and 15. I used the druid
in SL and the thief in Ravager.

SL, fresh-sl, Right twice from 41 with a temporary door into 2, then Up
three times to 1. The druid stood east. The first reply changed words
147 and 148 from 0,0000 to 1,8001. His next menu offered to put out the
beacon. I chose it, read 1,8000, pressed F5 and read the same pair from
SAVE 30 in SAVQ01.SAV. The next menu showed the dark beacon, open gate
and posted watch.
I closed the gate. Word 148 fell to 0000 and both gate replies vanished.
F9 and Enter restored 8000, the watch, dark beacon and open gate. Up twice
showed the north road message.

Ravager, fresh-wotr, Left twice then Up four times to 53. Look at the thief.
The same answers took words 151 and 152 from 0,0000 through 1,8001 to
1,8000. I saved with Tab, disk, Save, second slot, Bits, Save, checked
SAVE 31 of SAVE02.SAV and closed the gate. Word 152 fell to 0000.
Tab, disk, Load, second slot, Load restored 8000 and the open gate reply.
Up fired the same message. Both games ran in private Xvfb displays.

Next run, the watch quest in stories, with three blades and a raider.

First dialogue trials. Branching on a multi-valued local of kind 14
left the SL cursor stuck in one trial and skipped both greetings in the
next. The shipped games use kind 14 for booleans and kind 2 for numbers.
With numeric locals, the greeting and return loop ran in both. Both
parties handed in three Gythkas. SL already had one at the start. Both
strength checks and the Fight answer worked. SL logged Gerakis's roll.

The SL raider fell to K'ratchek's claw. His 65h callback brought the third
word to 1. I restarted the two games from the outside saves for the minimum
score check (STR 1 +2 in the fixture) and the mid-quest reload.

Proof run. SL and Ravager: the first reply set Duty, then I handed in
one blade. In SL Gerakis had one equipped. In Ravager I took one from
the rack first. I used “I will come back” then F5 (SL, SAVQ02.SAV) or
Tab, disk, Save, slot three, Watch (Ravager, SAVE03.SAV). The three
words starting at 147 or 151 on disk were 0001, 1, 0. I returned to
the speaker and gave another blade. The live readings changed to
0001, 2, 0. F9 and Enter, or Tab, disk, Load, the third slot and Load,
restored 0001, 1, 0. Each speaker now opened with “Welcome back”.

Two more hand-ins showed “Three blades delivered”. Each party passed
the strength check. The words became 8001, 3, 0. The SL dice log showed
Gerakis and his raw random(19) roll 11 (a 12 on the d20). I chose Back,
Fight, then Walk. I clicked the raider with the attack pointer. Both
games reported 8001, 3, 1 when combat ended. Two steps north in SL showed
the finish message. In Ravager the party ended combat one column east of
the trigger. Up twice led through the door into Tyr.
I went back into area 53 and stepped north through the three-wide rectangle.
The saved deaths, count and flag together allowed the same final message.

Extra trial: a temporary 128-line version of the flag layout. Each line
offers first, next, last and end. I used it to test the 14h split and
the reply which jumps from line 128 to 1.

The first split kept local numbers. 14h has its own locals. Neither
game showed the first greeting. With two global words (180 and 181
in this private run), both went from station 1 to 128 to 1 twice.
I chose Leave, saved and loaded again (SL quick slot three and WR slot
four, Full). All sixteen bits of word 147 and 151 respectively were
set on disk and after reload, FFFFh. I compared all five generated
chunks with the final compiler at the same word and chunk numbers.
All five matched byte for byte in each game (SL GPL 226–230 and
Ravager GPL 332–336).

## First party member and overlapping rectangles

I used a temporary copy of each flag map with 19 triggers on the same
rectangle. Each was to set a different bit. Only the last, the CHA test,
set its bit in either game. The checker now warns about identical rectangles.

I restarted from outside with one trigger there. It required a half-giant
gladiator in SL and an elf thief in Ravager, plus chance 100 and check STR
1 +20. Reading the first sheet gave Gerakis, race 5 and class bits 0040h,
and Ar'Anda, race 3 and class bits 0580h. Both triggers set the bit and
showed the message.

## Pictures

| Step | Shattered Lands | Wake of the Ravager |
| --- | --- | --- |
| Returned after loading | [Druid](../../reports/area-editor/quests/sl-welcome.png) | [Thief](../../reports/area-editor/quests/wotr-welcome.png) |
| After combat | [North road](../../reports/area-editor/quests/sl-end.png) | [North road](../../reports/area-editor/quests/wotr-end.png) |
| Long conversation | [Line 128](../../reports/area-editor/quests/sl-last.png) | [Line 128](../../reports/area-editor/quests/wotr-last.png) |
| Stacked tests | [Gerakis](../../reports/area-editor/quests/sl-stacked.png) | [Ar'Anda](../../reports/area-editor/quests/wotr-stacked.png) |
