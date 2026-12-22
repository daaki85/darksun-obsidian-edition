# The jars and Melantha’s hut in the Cloud

Checked all 13 furniture placements in region 42h against stock and installed Obsidian Edition art in DOSBox. The three pottery bitmaps are the only changes to the figure pack. The placement table, object numbers, mobile figures and the figure redraw’s bed and chair resources stayed the same.

[Whole Cloud map beside Gedron](../../reports/ravager-furniture/cloud-whole-maps.png) · [Pottery at both sides of the entrance](../../reports/ravager-furniture/cloud-pottery.png) · [Melantha’s room and dialogue](../../reports/ravager-furniture/cloud-melantha.png) · [Placement and camera coordinates](../../reports/ravager-furniture/cloud-placements.csv)

## The cloud across the jar

At (1321, 1389), part of the jar shows behind a white foreground cloud. The cloud has one stored frame. Its overlap with the jar stayed fixed through 65 captures over approximately 12 seconds in each of the stock and revised games. The 66% squash hid most of the black opening. With the jar at 82% height, 390 jar pixels show around and through the cloud, up from 302. Of those visible jar pixels, 50 are nearly black, compared with 13 on the previous mod and 103 in stock (RGB channels below 16). The loose lid beside it and the jar with a leaning lid on the other side of the doorway take the same treatment. The floor points and original widths still match. The Shattered Lands reference is the group of jars beside the folding screens in Gedron.

The larger shapes flanking the entrance belong to the hut artwork. Inside, the jug, dish, stool and rug are painted into three adjoining scenery pictures, 2227–2229. Keep those pieces together. There is also a separate fire pit nearby. No drinking-water interaction was verified.

## Melantha and the bed

The straw bed occupies five object slots, 2230–2234. The approved 82% drawing fits in four of those slots. The small eastern corner (2234) is fully transparent in the mod. In stock it contributes 201 visible pixels. The bed in the native captures has a continuous blanket, a complete straw edge and a gap between its side and Melantha’s chair. Lowering the bed again would undo the scale chosen in the figure redraw.

Objects 560 and 3339 make the seated giant and her chair. The upper drawing is 2783. The lower drawing is 2784 and includes the feet and the end of the turquoise throw. Eight occupied poses matched their visible reference pixels in both builds. For this check, shorten the eight idle delays to seven in a private copy of 2783’s animation script, leaving each drawing and anchor intact. To inspect the stored empty chair separately, set the upper object’s empty state and select frame 1 on the lower object. All 1,300 opaque pixels of the revised upper empty-chair drawing matched the gameplay capture. The corresponding stock figure had 1,972. The seated comparison uses the same resting pose in both games.

## Returning the flute

1. Start from the Roost in a private run with autosave and quick save disabled. Put the party at square (118, 88) in region 42h. To stage the flute without changing the Cloud initialization or Melantha’s dialogue, run the game’s item-award instructions from GPL 1 bytes 4527–4541 in Reyhan’s travel callback before the jump.
2. Look at Melantha. She asks for the flute so she can return to her tribe. In a separate visit without it, asking her name elicited “My name is Melantha. The only silt giant with no tribe.”
3. Choose **Yes, take the flute**. In stock and the mod, the chair disappeared and Melantha stood beside the bed. The chair visible in the staged empty-chair capture is a stored art state. The flute handover removes the placed chair. GPL 2 replaces the upper object, sends the lower part to Limbo and brings in mobile object 51.

The furniture census used fixed cameras. For each placed drawing with visible pixels, a native capture matched all visible reference pixels to DOS palette precision. The separate whole maps and Gedron reference are scene renders. The Ravager close-ups are game captures.

## DOS helper

Merging current development into the furniture branch left the helper 16 bytes short of its required 2 KiB of segment headroom. Moving the nine copy-path strings to the resident tail restored that margin. With the rebuilt helper installed in DOSBox, a separate open-file check read the expected contents from all nine alternate paths, used each original when its copy was absent and opened a similarly named unrelated file normally. Replayed the west jars and furnished room with the rebuilt helper.

The full suite with both games installed passed 3,571 tests and 876,173 subtests, with 33 skipped.
