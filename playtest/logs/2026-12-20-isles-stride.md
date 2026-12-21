# The east fork and the Old Watcher

I used two disposable Shattered Lands installs in DOSBox at 320 by 240.
Both started from pens-after-arena with active levels set to 8, saves
off and a test step to (56,53) in 22. I kept PT_NO_EDIT=1 and KEEP_HP=1.
In each run I gave the four weapons +3 for the elemental alone, then
put all four plus bytes back to zero.

## Walk and strike

The elemental fell in one round. I took the south exit at (14,96) and
returned through the Cliff arch at (103,21). The first roll missed.
The second put two 27 HP wall-walkers on the fork. I left them alive,
went out and came back to the same two creatures, 44 and 46.

At (36,43) I panned to (424,680) and captured at 30 fps. Right twice,
then down twice brought the hunters in. In successive frames the upper
hunter turned west and crossed the paving diagonally in four poses.
The other closed from below. In the attack the front claws rose and
reached, the back legs held and the body settled back. The dice log
shows a miss and hits for 11 and 5 on Cilla. Tab and Return finished
the pair in one round, 62 dealt and 16 taken. The clips on the PR
show the same frames at game speed and at one fifth speed.

I compared the generated commands for all eight walks and four strikes
with SL SCMD 2, shared by the Dark Spider, Thri-kreen, Dune Reaper and
Slig. Frame order, timing, mirror flags and displacement agree. The old
writer omitted movement on diagonals and applied it when taking a hit.

For each stance, walking pose and strike I compared every opaque pixel
with the ground tile directly beneath it using palette 22. The mean
absolute luma difference (0 to 255, weights 0.299, 0.587, 0.114) rose
from 56.5 to 71.1 at (36,53) and from 65.2 to 77.2 at (39,50).
For comparison the stock Thri-kreen's standing frame gave 69.8 and 67.7.
This measures separation from the floor, excluding scenery and shadows.

## Lamp keeper

In the other copy the elemental fell in two rounds. At (93,62) I checked
the Watcher on the paving, used Look and the lips, then asked about
going back. His robe and white hair break up the dark rim visible in
the earlier build. His talk portrait is unchanged. He warned us about
the pair on the fork. I stopped both copies without saving.

Check area on 22 had no findings. It counted 31 records, 213 draw rows
and 45 pictures using 115,178 bytes. Both games passed the local area,
Grey Isles and start-up tests. The DOSBox runs here were in SL only.
