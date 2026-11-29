# Thri-kreen arms on the creation screen

The stock Shattered Lands portrait supplies the outlines of the two folded arms on the viewer’s right. The repaired shared painting restores the elbow, the forearm crossing the waist and the curled claw behind it. The body outside the repair keeps the previous drawing.

[Compare the stock, previous and repaired arms](../../reports/thri-kreen-portrait/arms-comparison.png) · [Native 79 × 95 PNG](../../reports/thri-kreen-portrait/thri-kreen/general.png)

Wake of the Ravager was opened to CREATE CHARACTERS in DOSBox using the Loader’s prepared game. The female thri-kreen showed the same painting with Fighter selected, after deselecting Fighter, and with Gladiator selected. The panel was identical in all three captures. Every opaque portrait pixel in the Gladiator capture matched the converted game asset within four RGB levels per channel.

[Gladiator creation screen](../../reports/thri-kreen-portrait/ravager-creation.png)

For each game, the Loader produced one identical repaired picture for the 16 thri-kreen class keys and the classless key. All other picture chunks matched the branch baseline byte for byte. The inventory-art and real-installation startup tests passed for both games.

## Arm detail pass

The second pass changes 257 opaque pixels inside the repaired arms. It carries the original repaint’s shoulder facets down to the elbow, gives the folded wrist a raised lip, and restores the small reflected light inside the rear claw. The 79 × 95 transparency mask matches the first repair exactly.

The comparison sheet shows the four stages at native size and the same crop at 5×. Its bottom row compares two actual Ravager creation captures at 2×. In the new DOSBox run the revised painting matched the prepared game resource at (11, 13) in all three class states. Both games’ Loader outputs were also checked against the first repair. Only the 17 thri-kreen keys changed in each game.

## Stray fragment above the abdomen

A triangular piece of the original repaint survived outside the folded-arm repair. Clearing 25 opaque pixels restored the gap between the rear claw and the abdomen. In a fresh DOSBox creation run, all 25 positions matched the bare parchment visible at those same coordinates with a narrower character selected. Every other pixel in the portrait rectangle matched the previous Gladiator capture. Fighter and the classless state displayed the same correction. The lower pair on the comparison sheet shows the affected area in the two Gladiator captures.
