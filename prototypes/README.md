# Prototypes

Scripts used to design and check the party's class outfits, the races' bodies and the worn gear before
the Loader drew them (`obsidian-edition/dsloader/`: `figures.py`, `classoutfits.py` and the rest). They are for
developers. `world-map/draw.py` makes the world map's pictures (`obsidian-edition/art/world-map/`), and nothing else here is
about the map. None ships in the release zip, and none is part of the Loader. They read the player's own
installed game, and nothing made from it is committed. Two inputs are kept here: `inventory-human.png`
(`inventoryart.py`'s plates) and `outfit_finishes.zip` (`outfitfinishes.py`'s hand-painted edits).
`outfit_fixes.txt` (`outfitfixes.py`'s corrections by hand) stays on the player's machine (`.gitignore`). How to
see a prototype's pictures in the game: [the playtest guide's research
recipes](../playtest/RESEARCH-PICTURES.md#the-figure-prototypes-in-the-game-outfitgamepy).
The review pages they made are in [`obsidian-edition/docs/class-outfits/`](../obsidian-edition/docs/class-outfits/).

`wornreview.py` and `weaponmotionreview.py` follow the Loader. The other review scripts that cut its pictures to one
margin for every frame (`sprites.room`) were written before the weapons in the hand gave each frame its own
(`Pictures.margins`): run them on a checkout of `95343213` or older.

Each script's first docstring sentence:

| Script | What it does |
|---|---|
| `armordyeaudit.py` | Compare armor with the same pose's original class outfit in encoded Loader pictures |
| `armordyereview.py` | Compare Loader outfit dyes at game size and 3x |
| `armormaterialreview.py` | Compare armor materials across the roster using pictures from two Loader checkouts |
| `bodyreview.py` | Compare original map art, reconstructed skin and two fitted outfits on the same floor |
| `check_class_frames.py` | Check registered human and dwarf outfits against the player's installed figures |
| `classdesign.py` | A first design for each class, drafted on one figure (the human man), to be looked at before any is carried to the other figures |
| `classfigures.py` | A figure for each class, made the way the Loader makes the half-elves' (obsidian-edition/dsloader/figures.py), with the class in the race's place |
| `cloakhemreview.py` | Check cloak dye against the registered cloth and render the profile examples |
| `dwarfoutfits.py` | Render a dwarf outfit study from the player's own Shattered Lands figures |
| `elfcloak.py` | Paint the trailing male elf cloak from the matching retail Mage pose |
| `elfmantlestudy.py` | Render the male elf Preserver fold proposal beside the retail Mage and Thief |
| `elfoutfits.py` | Build the registered elf bodies, class outfits and review galleries from a Shattered Lands installation |
| `elfreview.py` | Elf roster, equipment, and face review boards from the registered loader pictures |
| `equipmentfitreview.py` | Compare the fitted equipment slots and the rear cape against an earlier Loader |
| `fittedraceequipment.py` | Encode the fitted race study poses and their native equipment surfaces |
| `gladiatorhide.py` | Finish the short halfling and Mul harnesses within their existing pose cuts |
| `gladiatorleatherreview.py` | Compare shipped Gladiators with their previous Loader build and retail party pictures |
| `halfelfbody.py` | Paint the anatomical planes exposed by the half-elves’ changed builds and hair |
| `halfelfbodyreview.py` | Compare the male half-elf's reconstructed skin in every pose on the game floor |
| `halfelfequipmasks.py` | Register equipment ownership on the approved half-elf class garments, one pose at a time |
| `halfelfequipment.py` | Export every half-elf single, pair and triple from its approved study drawing |
| `halfelfequipreview.py` | Review both fitted armor looks and the half-elf weapon grips through every pose |
| `halfelfimportaudit.py` | Check the imported half-elf outfits against the approved study and the previous Loader |
| `halfelfloaderreview.py` | Render fitted half-elf garments and equipment through the Loader's native picture builder |
| `halfelfpairs.py` | Borrow a garment detail on the visible cloth of each half-elf single |
| `halfelfstudy.py` | Draw the half-elf single-class outfit study on the Loader's actual figure geometry |
| `halfgiantequipment.py` | Build the Loader garments and equipment surfaces on the two half-giants |
| `halfgiantfit.py` | Native-pixel sewing lines for the half-giant outfit study |
| `halfgiantpairs.py` | Render both half-giants' legal pairs beside their parent singles |
| `halfgiantstudy.py` | Render an art study on the two retail half-giants |
| `halflingequipment.py` | Export the approved halfling outfits with their fitted equipment surfaces |
| `halflingmultis.py` | Render the twelve halfling pairs and two triples from the approved single outfits |
| `halflingsingles.py` | Druid, Psionicist, Ranger and Thief studies on the fitted halfling bodies |
| `halflingstudy.py` | First three halfling outfits |
| `hipprofilereview.py` | Compare the human Warrior's profile carry and cloak to a specific earlier Loader |
| `hipwalkreview.py` | Show hip equipment on a moving party figure before and after its fitting |
| `humanbody.py` | Author the human body planes on the registered skin paint preceding this pass |
| `humanfolds.py` | Finish the human wrap and kilt folds in native pose coordinates |
| `humanlimbs.py` | Turn the exposed human limbs at their pose-specific elbows, knees and calves |
| `inventoryart.py` | Pack the indexed human inventory plates |
| `kreenstudy.py` | Study two kinds of pigment on the retail Thri-kreen's own thoracic plates |
| `limbstrokes.py` | Short skin highlights and their turning edges, registered on individual cels |
| `linenfolds.py` | Pose guides for the human Priest and the cream skirts in the SL figures |
| `magicgearitems.py` | Equipment for the magic surface comparisons, resolved through the Loader's worn() |
| `magicgearreview.py` | Render all 29 equipped Loader poses with Shattered Lands' cycling palette indices |
| `materialfoldreview.py` | Render the body, Gladiator and cloth comparisons from two checkouts |
| `muldetailreview.py` | Compare the detail pass with the three pose sheets saved from eaaf23e |
| `mulequipment.py` | Export the approved Mul art and its pose-fitted equipment surfaces |
| `mulfittingreview.py` | Review each Mul single against its previous fitting, human parent and retail material |
| `mulfront.py` | Front-facing Mul garments, drawn in the palette of the map figures |
| `mulmultis.py` | Fit the legal Mul multiclasses to the approved single-class study |
| `mulracecomparison.py` | Compare the Mul singles with the other fitted races at native map scale |
| `mulsingles.py` | Fit and review the six single-class Mul studies on retail terrain |
| `mulstudy.py` | Fit leather, bone and linen to the retail Mul in each map pose |
| `multiclasscolor.py` | Shattered Lands palette steps for fitted multiclass hoods and shoulder scales |
| `namedrobereview.py` | Compare both named robes with their earlier Loader pictures on the arena floor |
| `outfitbench.py` | The bench corrections by hand are made at without the review page: a figure's frames drawn large with their pixels numbered, a frame's colour numbers, and the faulty pixels outfitcheck.py finds, each ... |
| `outfitcheck.py` | Every picture outfits.py makes, checked by rule, so the ones worth a look are found without reading 1,500 pictures by eye (13 figures, 4 outfits, 29 frames) |
| `outfitcompare.py` | Each outfit's pictures beside the game's own, and an audit of what changed, part by part (outfitparts.py's reading of the figure's own picture) |
| `outfitdetail.py` | Finish the cloth in registered outfit archives, using the player's game palette |
| `outfitfinishes.py` | Apply the final pose-painted edits after fitting the garment and its equipment |
| `outfitfixes.py` | Corrections by hand to the pictures outfits.py makes, kept as text so they outlive the rules that make the pictures |
| `outfitpalette.py` | Fit steady material colours to the existing registered art |
| `outfitparts.py` | What outfits.py takes each pixel of a figure for |
| `outfitreview.py` | A page to judge outfits.py's pictures on, as they are seen in the game: moving, small, on the ground's colours |
| `outfits.py` | Class outfits for the party's figures, from the clothes of the game's own people |
| `platefitreview.py` | Compare the plate fits and the half-giant Psionicist's hem to the previous Loader |
| `platemidtones.py` | Build a review-only full plate study from original, softened and refitted Loader pictures |
| `presets.py` | Class outfits as presets of the gear the Loader already draws (the back-up to outfits.py) |
| `shoulderscale.py` | Native-pixel shoulder paintings in each study's feet-down fitting coordinates |
| `studyarmordetail.py` | Preview armor dyes on unregistered class art, before fitting the actual item slots |
| `studygeartest.py` | Exercise equipment on all registered party outfits and compare with the original art studies |
| `studymagicreview.py` | Animate magical leather and bone dyes on the approved, unregistered outfits |
| `thiefhood.py` | Hood panels in native pixels, anchored to the head in each pose |
| `wardenplatereview.py` | Render current ordinary and magical plate on the three midtone-study subjects |
| `weaponmotionreview.py` | Render party weapon fits and a retail reference at native scale and 3x |
| `wornlooks.py` | The party's figures by what they wear, as Baldur's Gate does it, sketched on one figure (the human man) to be looked at before anything goes into the Loader |
| `wornreview.py` | Render equipment comparisons through the party picture builder |
