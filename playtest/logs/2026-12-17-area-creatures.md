# Grey Isles in DOSBox

Private copies of both games and the round 4 local doorway saves. No live memory edits.

Both games used a private empty copy of the example map, with all 16
figures around the entrance. I first tried the template with the original people, then removed them
to isolate the figures for the fight and picture count. SL reported 45 picture slots and 186,412 bytes on
entry. In SL I used Look at 192,85 and the lips at 217,117. The description
needed Continue. In Ravager two right clicks selected Look, then the same
two clicks went straight to the conversation.

I chose Pay me first. In SL ceramics went from 0 to 25, the first XP
entries of the four sheets went from 7433/3636/4433/3636 to
7873/3777/4873/3782, and party items went from 11 to 12. In Ravager the
same readings were 5000 to 5025, 44332/66000/38500/88000 to
44465/66400/38700/88400, and 15 to 16. These are sheet readings, including
class splits and bonuses. I chose Take back the blade. The counts fell to
11 and 15. The extra Gythka was gone. The saved word changed from 0 to 1
(147 or 151). F5 in SL and Tab, disk, Save, second row, Isles, Save in
Ravager. I spoke again. The unless condition hid Pay me first.

I used Lead us home to reach area 2 at 984,968 or Tyr (area 50) at
1208,1400. I loaded the save inside again for Leave us. The speaker
disappeared in both games. Another load and Fight me made him attack.
For SL the new quick save was in slot four. The older first slot still
had the previous creatures. For Ravager I used Tab, disk, Load, second
row, Load, then cycled to Look again. Both saves kept the payment flag.

The first reveal sent SL back into Dirssa's own talk. Its callback had
the talk's script number. I checked the live order and decoded the
prepared GPL. The compiler now finishes writing the answers before it
assigns the talk number. I reserved free numbers between 5000 and 7999
for the figures. In the first Ravager test with a higher number the
speaker disappeared and the replacement never appeared. I returned to
the outside saves after each change to the compiled scripts.

I chose Show your true face and right-clicked on clear ground to let the
walk run. The first doppelganger looked transparent in battle with a
Shadow for its base. With the local reptile base I saw it change shape
and the fight begin. SL's log showed the doppelganger taking its turn.
The reveal took SL to 47 picture slots and 200,451 bytes and Ravager to
21 slots and 183,612 bytes.

For Call the herd I chose reply 5 before the payment. I pressed G to
guard with each party member. The giant closed the gap. The SL kank
used Psychic Crush at range with a Screamer Beetle's stats. I switched
it to a Dune Reaper and repeated the run. Ravager's giant and kank
both closed with the party. That fight took 23 picture slots and
200,732 bytes. I read the count and entries using ravdress's CACHE
constants and the same entry format as slotcount.py.
No usable water, jugs or waterskins seen.

With the Dune Reaper base in SL both creatures walked. Their turns
were in the log, the kank moving north and the giant moving south.
The final count was 45 slots and 186,412 bytes. The two combatants
did not exhaust the store. This check covers the test maps. A crowded
template with more art of its own can use more space.

## Files for a repeat

Use the [layouts](../areas/isles/) and the
[playtest steps](../PLAYTESTING.md#walking-the-view-and-doors). The recordings
use DOSBox window captures. Some sequences are slowed down so the
individual frames of the change can be seen.

| Scene | Shattered Lands | Wake of the Ravager |
| --- | --- | --- |
| Talk | [Dirssa](../../reports/area-editor/isles/sl-dirssa.gif) | [Dirssa](../../reports/area-editor/isles/wotr-dirssa.gif) |
| Change and fight | [Reveal](../../reports/area-editor/isles/sl-reveal.gif) | [Reveal](../../reports/area-editor/isles/wotr-reveal.gif) |
| Giant and kank | [Walk](../../reports/area-editor/isles/sl-herd.gif) | [Walk](../../reports/area-editor/isles/wotr-herd.gif) |
