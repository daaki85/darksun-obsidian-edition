# The Grey Isles

[Desert](proof/desert.png) · [Stone](proof/stone.png) · [Tyr](proof/ravager.png) · [Walk](proof/walk.gif) · [Attack](proof/attack.gif) · [Hit and death](proof/fall.gif) · [Change](proof/change.gif) · [Picture sizes](budget.md)

The floor sheets show one game pixel per image pixel. For each facing the top six rows show the stock figure, the reviewed art from `8f8e7695` and the current art. Kivssan appears twice to show the unchanged spirit tint. The remaining rows pair the stock and island figures. The tiles come from Shattered Lands RGN2B 50–53, RGN29 28 and Wake of the Ravager RGN032 2. The motion GIFs above are enlarged 3×.

## Colour review

![Doppelgangers in the slave pens before and after the colour pass](proof/in-game.png)

The [Shattered Lands test](../../playtest/logs/2026-12-17-grey-isles-colours.md) used the same save twice. The upper panels show native DOSBox captures and the lower panels show the same scene at 3×. The torso already read dark on stone. Softer highlights on the crown and long forearms and a warmer middle grey keep the fingers visible against the body.

Dirssa and the three living tribe variants use charcoal shadows, grey scales and small sage highlights beside ssurran 280. The ornaments, cloth and face portraits retain their colours. The [nine changes](proof/change.gif) pair the reviewed palette on the left with the new one on the right. All poses, frame counts and anchors are unchanged.

## Earlier figure studies

[Walk and attack study before the colour pass](proof/revision.gif) · [Davin and the island giant](proof/giants.png)

The island giant adapts the head and torso of [Davin, figure 2469](../ravager-figure-redraws/catalogue/giant-figures.md), from the [approved Ravager redraws](../ravager-figure-redraws/catalogue/approved/four-giant-figures.zip). The front stance is 42 pixels tall. The head sits low between the shoulders, and the arms swing close to the body as the giant steps into a punch.

The doppelganger follows the supplied Baldur’s Gate pose study. One forearm crosses the dark chest while the other hand hangs near the knee. The longer neck, narrow waist and staggered feet carry through the walk and lunge. All nine reveals end in the new stance.

## Movement

The druid’s hem lifts over the leading leg, and the agent shifts the crossbow between both hands. The tribe, household and guards shift weight over each step. The erdlu dips its neck, the kank’s packs follow the shell and the floater’s filaments trail its drift.

## Figures

| Art | Model and details |
|---|---|
| [Doppelganger](sheets/doppelganger.png) | Original. A blank face, hunched shoulders, pale forearms and a long reach. The Shadow is a scale reference. |
| [Dirssa](sheets/dirssa.png) | Ssurran 280 with a heavier build, facial scar, metal rings and the house's teal silk. |
| [Warrior](sheets/warrior.png), [female](sheets/female.png), [chief](sheets/chief.png) | One 280 body with silt markings, bone spines, beaded ornaments and a chief's crown. |
| [Patriarch](sheets/patriarch.png), [matriarch](sheets/matriarch.png), [daughter](sheets/daughter.png) | Human figures 354 and 154 in peacock blue and red with gold and stones. |
| [Spear guard](sheets/guard.png), [crossbow agent](sheets/agent.png) | Caravan Guard 384 in two house outfits. The profile shot includes the departing bolt. |
| [Druid](sheets/druid.png) | Druid of Waters 1448 with a grey mantle, white beard and forked bone staff. |
| [Kivssan](sheets/kivssan.png) | The chief in cold light. Gaps in the indexed drawing let the ground show through, especially at the feet. |
| [Floater](sheets/floater.png) | Original. A ribbed gas sac above trailing feeding filaments. The air elemental gives the scale. |
| [Island giant](sheets/giant.png) | Davin 2469 with a silver belt, metal bracers and a new stride and punch. Compare the Shattered Lands half-giant 2072. |
| [Pack kank](sheets/kank.png) | Screamer Beetle 2079 with dark chitin, moving mandibles, panniers and a bedroll. |
| [Erdlu](sheets/erdlu.png) | Vrock 772 breast and beak restyled for a red, long-legged ground bird. |

## Talk faces

![Dirssa, patriarch, matriarch, daughter, druid and Kivssan](proof/faces.png)

The [six originals](talk) are 32×32 indexed PNGs in reading order above. They use GPLDATA PAL 1 indices 16–79 and 128–223. The plate is enlarged four times. The portrait designs were generated for this set, reduced to the game grid and finished with palette-index details.

## Picture layout

[Download the art banks](pictures.zip). Each figure has a folder under both `sl/` and `wr/`. The archive contains picture chunks and an `anchors.json` file. There are no assigned picture IDs, scripts, objects or maps. The six `talk.chunk` files use the Shattered Lands talk palette. The Ravager map figures use the stable colours selected across its region palettes by `sl_figures.colour_table`.

The [editable sheets](sheets) use the Shattered Lands palette, index 0 clear. Each cell measures 72×64 with its ground point at (36, 56), counting from zero. Rows run south, north, east. Mirror east for west, including the anchor. Each cropped picture's anchor is an [x, y] pair measured from its upper left. A mirrored anchor has x equal to width minus one minus the original x.

| Columns from zero | File | Frame numbers in the bank |
|---|---|---|
| 0 | base.chunk | Stances 0, 1, 2 |
| 1–4 | base.chunk | Walk south 3–6, north 7–10, east 11–14 |
| 5–7 | combat.chunk | Attack south 0–2, north 3–5, east 6–8, then return to stance |
| 8–9 on the first row | combat.chunk | Shared hit 9 and death 10 |

This follows the 15 base and 11 combat pictures of the Shattered Lands animated statue 2246. The shared hit and death pictures are used from any direction. The [size table](budget.md) compares each bank with stock art of comparable size.

The nine `-change.png` sheets and `change.chunk` banks cover Dirssa, all three tribe variants, all three merchants and both house outfits. Start on the disguise's stance, play south 0–3, north 4–7 or east 8–11, then hold the matching doppelganger stance. Mirror the east sequence for west. These are options for later placement and leave the impostors' identities open.

## Checks

Each packed frame was decoded and checked against its sheet and anchor, with palette conversion for Ravager. The art banks were checked for identical stock picture chunks and individual frames in both object archives and the Shattered Lands portrait collection. Stock comparisons and floor samples appear only in the proofs. The live test covered the doppelganger standing and walking in Shattered Lands. The floor sheets and animations are offline composites from the packed pictures.
