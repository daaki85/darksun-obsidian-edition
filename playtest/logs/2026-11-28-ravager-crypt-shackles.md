# The Lord Warrior’s Crypt and Kovar’s wall plates

Compared 47 placed furnishings and fixtures in region 43h in stock Ravager and Obsidian Edition. The earlier inventory listed 15 placements. A second review of all 175 distinct placed pictures added 32 placements of coffins, stonework and lights. The empty shackles used by the rescue are a separate object whose starting placement is in Limbo.

[Whole Crypt beside the Shattered Lands upper castle](../../reports/ravager-furniture/crypt-whole-maps.png) · [Kovar before and after release](../../reports/ravager-furniture/crypt-kovar-shackles.png) · [Key, staff and lamps](../../reports/ravager-furniture/crypt-key-tomb-and-lamps.png) · [Placement measurements](../../reports/ravager-furniture/crypt-placements.csv)

## Kovar’s rescue

The captive is object 191 at (224, 1119). His picture, 1617, includes the chains, both metal plates and a patch of wall. All three captive poses matched the visible picture pixels in the native captures. To record each pose, the test copies shortened the three idle delays. The release itself used the original animation timing.

1. Start at the Roost with autosave and quick save off. Jump to Crypt square (15, 70). To isolate the encounter, retain the three captive setup calls from MAS 67 bytes 970–995 and pin the camera on the cell.
2. Speak to Kovar. Ask if he wants to be freed. Choose **Kalak would demand that you defend Tyr**, **You’ll follow my lead if I free you**, then **All right, I will free you now**. The game reports that the party leader breaks the locks on the chains. Kovar stands in front of the wall and asks for equipment.
3. Compare the two grey bolt plates against the stone recess before and after the rescue. In stock and the previous mod, the separate empty picture moved eight pixels right and seven up. Object 1017 carries picture 3542, which matches the fourth stored drawing of the captive. GPL 11 offset 3833 uses the replacement. GPL 5 offset 990 also refers to the same template.
4. The game draws the replacement at (232, 1112), the centre of the captive’s tile. Changing only its drawing offset from (31, 52) to (39, 45) puts the art back at (193, 1067). In a fresh run with this change, all 86 light-grey metal pixels matched at the original position after the rescue. In both controls all 86 matched at the displaced position. The mod uses the same mobile figure and release dialogue.

## Jumah’s key and the barracks

The key, picture 2016, is object 2994 at (1738, 1042). The green table and seat leave 48 of its pixels visible. From square (109, 66), selecting the key while Jumah was watching triggered his call for the guards. A second visit staged the cooperation flag, 29, which GPL 10 sets after Jumah sees the evidence. The ordinary pickup then put the key on the pointer. Opening the inventory and dropping it into an empty slot gave the party an item identified as **Key**. Both stock and the mod behaved the same way. Keep that furniture and its original overlap with the key.

The four small beds use two blankets on the same 36-pixel-wide frame. Both pictures go from 63 to 42 visible rows in the existing furniture pass. The bench placements still flank their tables. The Shattered Lands upper castle shows the beds and traffic space in a furnished room at the same scale.

## Sarcophagi, statues and lights

The plain sarcophagi, the open stone coffins, the carved tomb and the stone pedestals retain their original shape. The lid pieces fit their stone rims. At square (32, 33), using a plain sarcophagus woke its occupant and started a fight. A separate staged run selected the plain sarcophagus’s second stored picture at all four placements. All 556 pixels that distinguish its interior from the closed drawing matched the alternate pose at each site in both builds. At (74, 41), using the carved sarcophagus gave the party the elemental staff and 10,000 experience per party member. Dismissing the messages revealed the open tomb. These checks used the original Use handlers from MAS 67. The later rune and portal sequence was outside this furniture check.

The three low coal bowls have short feet. The standing coal bowls and candle stands are 24–28 pixels high. The Shattered Lands reference brazier in region 27h is 22 pixels wide and 27 high. At native size the Crypt stands already have comparable height, distinct rims and visible stems. Keep the existing artwork. The later rune puzzle includes a font. Drinking-water use was unverified.

## Verification

The whole maps and Shattered Lands panels are renders. The Ravager close-ups are DOSBox captures. Fixed-camera runs over the installed Loader files provided the placement comparisons. The shackles correction affects the drawing offset of one Limbo template. It leaves all original Crypt placements and bitmaps intact, so the before-correction room captures also cover the unchanged furnishings. The rescue was repeated with the revised object file.

Every placement in the CSV matched at least 97% of the visible reference pixels in each build. The smaller differences on the flames and coals came from their cycling colours. One plain sarcophagus had a few pixels covered in the captured room. The CSV gives the measured counts.

The full suite with both games installed passed 3,572 tests and 876,173 subtests, with 33 skipped. The focused two-game startup, manual and figure tests also passed.
