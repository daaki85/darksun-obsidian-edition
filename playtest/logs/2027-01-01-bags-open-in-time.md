# Bags that stood shut too long (2027-01-01)

Daaki's film: a bag in the inventory stands shut about 0.65 seconds before it opens. Played on Dark Sun Recompiled on Linux, window 1930x1113 (the picture
1920x1080), with the mod; the change is in Recompiled's repository (pull request 565), none in the mod.

- **The game's wait**: the shut bag is shown for 15 vertical retraces (0.2 s), in both games. The loop reads port 3DAh. Retraces that passed while Recompiled
  did work of its own were lost, and the bag waited for more.
- **Shattered Lands**, `pens-after-arena`, two bags from `giveobj.py 0 1060 1060`, a right click on each in turn, six times: 0.24 to 0.30 s before, 0.20 to
  0.21 s after. With 9 ms of added work at a time: 0.46 to 0.74 s before, 0.20 to 0.21 s after.
- **Wake of the Ravager**, `ravager-storeroom-done`, two of Ar'Anda's things made bags (`ravsetitem.py 233 2225 234 2225`), the same clicks: 0.23 to 0.33 s before,
  0.20 to 0.21 s after. With the added work: 0.56 to 0.84 s before, 0.20 to 0.21 s after.
- **A thing made a bag in Wake** is drawn as it was until another member is shown and the first again. Object 1015 is a cabinet, which opens the same way.
- Not played: Windows, the HD-2D view, the games without the mod.
- Water: no new area.
