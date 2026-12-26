# 2026-12-22: the Isles figures on film

Asked for: proof that the 35 redrawn Isles figures (pull request #1286) move as they should in both games. Filmed with
`figfilm.py`'s first version: Shattered Lands (save `selling-junk-celgor`, `startat.py 19 65 79`, Far Sands) and Wake of
the Ravager (save `ravager-roost`, area 53, the party at 77, 90), with test layouts that put three to five hostile copies
of a figure round the party.

- **Every walking and attack picture drawn by the game matches the art file pixel for pixel**, facing either way, where
  nothing stands in front of the figure.
- **A map thing's record says which picture is drawn.** Shattered Lands (DS:6694h, 20h bytes each): +0 what plays (10h
  standing, 31h walking, 15h the combat bank, bit 8 turned round), +3 and +5 the picture's top left on the map, +11h its
  number, +12h its width, +13h its height, +17h the next step of its SCMD. Wake (DS:67BBh, 25h bytes): +0 is 18h, 39h and
  1Dh, and from +12h on everything is one byte later. The window shows the change 2 to 5 grabs later (60 a second).
- **Neither game shows the "hurt" picture (combat 9) when a foe is wounded, nor the "fallen" one (combat 10) when it
  dies.** The red splash goes over the figure where it stands, and a dead foe dissolves. Our SCMD has both (slots 5, 13,
  21, 29 and 32), and the game draws them when the record's step is written by hand.
- **To see an attack to the front or the back**, start a foe on the square straight above or below a member. A foe that
  walks up stops at a corner and attacks sideways.
- **The Isles floater** spends its turns on Psychic Crush from afar. With its PSP at 0 it comes in and strikes.
- **The patriarch, the Druid and the well heir** never fight on their own records: their pictures were filmed on the
  guard's, the agent's and the chief's.
- **Computer Control in Wake lets Ar'Anda cast Web** over the foes: leave her on Guard.
- **A layout with its actors taken out crashes the Far Sands** on entering, because its scripts still name them. Add the
  test foes and move the area's own out of the way instead.
- The window's rows: Shattered Lands at 320x240 shows game row r at r + r // 5, Wake at 640x480 at r * 12 // 5.
- In Shattered Lands a figure goes black for two or three grabs just before it strikes, the party's too: the game's
  own signal.
- Once in a few hundred grabs DOSBox shows the title menu for one frame as the view scrolls (the page left in video
  memory).
- Water: none seen that isn't in ROUTE.md already.
