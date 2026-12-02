# Carryable lights in both games

On December 2, the Loader built both copies from the installed game files. In Shattered Lands, Melkor’s record on the tint branch had eleven top-level items before the lights. Pehtucl’s chest had four. In Wake of the Ravager, Notaku had fifteen and the deepest mine’s crate had five. The shops receive the torch and hooded lantern. The containers receive the Eternal Coin. These are object-file checks. A purchase and a route to each treasure remain to be played.

## Shattered Lands

Loaded `pens-after-arena` in DOSBox 0.74 at 320 × 240. The build check matched all 127 vectors and found the Loader’s item types and names in memory. With both save switches off, added the test records to empty equipment slots. Member 1 showed Torch in the left hand. Member 0 showed Hooded Lantern at the waist and Eternal Coin at the neck. The first build called it Leather Hooded Lantern. The repeat with its own material-free girdle type showed Hooded Lantern. Charging one game minute to the equipped torch left 59.

Captured the slave pens with the palette reader attached. An earlier capture made before attachment mapped almost the whole screen to one colour. Use the captures below for the verified palette.

[Day](../reviews/carried-light-items/sl-day.png) · [Midnight](../reviews/carried-light-items/sl-midnight.png)

## Wake of the Ravager

Loaded `ravager-after-ambush` in DOSBox 0.74. The tail signature and five checked tables matched the built helper. Installed the records in empty slots in memory. Thy’rokh showed Torch in the left hand and Ar’Anda showed Hooded Lantern at the waist and Eternal Coin at the neck. Calling the fuel update for one minute left 59. Advancing it past the remaining fuel reported “Thy'rokh's torch burns out.” The torch was gone from that character’s items. The test exercised the fuel code directly. It did not time an hour of walking or test the inventory screen’s hand restrictions.

[Day](../reviews/carried-light-items/rav-day.png) · [Midnight](../reviews/carried-light-items/rav-midnight.png)

Both pairs show the existing map tint. Local pools of light are a separate play check. No game was saved after the equipment or tint edits.

In the Shattered Lands inventory, clicked K’ratchek’s torch, placed it in an empty backpack cell, picked it up again and clicked the left-hand slot. The game reported the torch in the backpack after the first move and in the left hand after the second. The two inventory views show the necklace and lantern on Gerakis and the torch on K’ratchek.

[Lantern and necklace](../reviews/carried-light-items/sl-inventory.png) · [Torch](../reviews/carried-light-items/sl-torch.png)

A preliminary walking baseline in the slave pens with the midnight table and steady pace enabled measured 14.4 shown frames per second over 15.2 seconds, 1.7 frames per second skipped, and 94 game-clock ticks per second. DOSBox was running alongside the test suite. The largest free upper-memory block was 21,936 bytes. This measures the existing tint before adding light rings.
