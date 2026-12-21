# A stall and working bars in both games

I used fresh-sl and fresh-wotr from the quest checks in disposable
copies. I built the areas through the Loader and decoded the resulting
scripts (262 and 354). Both games ran with the Loader's log attached
and saving off. The first Wake launch lacked a display. I stopped
that copy and ran it on its own Xvfb display.

Use the doorways from the round 7 follow-up fixtures, SL via area 2
to 1 and Wake via 50 to 53. Start with the cleared rooms from 28 and
58. Place Hold Bars with Door at (63,47), Silk Stall Timed at (56,48),
and a barrier along row 47 either side of the door. The arrival is
(60,50). Put a walk trigger for open 63 47 on (61,50) and another
for close 63 47 on (62,45).

* SL, 320 by 240. Right twice then Up three times. Bars shut and stall
  open. Clock 1564 to 54000 in the test copy. Right three times.
  The bars opened and the stall shutter came down at 23:00. Restored
  1564. Up five and Left. The party stood north of the closed bars
  and the goods showed again.
* Wake, 640 by 480. Left twice then Up four times. Bars shut and goods
  visible. Clock 317 to 54000. The stall closed. I used the walk pointer
  to cross the trigger after the arrow keys missed it. I saw the bars
  rise and the leader stand in the door at (1016,760). Restored 317
  and walked north. I resumed the emulator after the calendar took
  focus. Crossing the close trigger shut the bars behind the party.
  The stall showed its goods again. The daytime fixture showed a pink
  floor strip on arrival. It went away on walking.

In each game the loaded door and stall both went from frame 0 to 1
and back to 0. No save made. The glyph and seal use the same mechanism
and have build tests. I didn't change the campaign layouts.

To repeat, keep the stall and door in view. Check the door's anchor
and the passage separately. The game's hinge stands one square west
of the passage. Use the walk pointer for narrow triggers in Wake.
