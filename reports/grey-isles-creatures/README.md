# The Grey Isles

[Desert](proof/desert.png) · [Stone](proof/stone.png) · [Tyr](proof/ravager.png) · [Walk](proof/walk.gif) · [Attack](proof/attack.gif) · [Hit and death](proof/fall.gif) · [Change](proof/change.gif) · [Picture sizes](budget.md)

The paired sheets show the stock figure on the left and the island figure on the right at one game pixel per image pixel. These are offline composites of the packed pictures. The floors use Shattered Lands RGN2B tiles 50–53 and RGN29 tile 28, and Wake of the Ravager RGN032 tile 2. The GIFs enlarge the pictures three times for review.

## Second pass

[First pass and revision in motion](proof/revision.gif) · [Giant comparison](proof/giants.png)

The doppelganger carries one forearm across the body and trails the other hand. The pose study used the supplied Baldur’s Gate screenshot. Each of the nine reveals ends on the revised stance. The island giant takes its stance, stride and punches from the [approved Ptar redraw](../ravager-figure-redraws/catalogue/approved/914-ptar.zip). Davin from the [village lineup](../ravager-figure-redraws/catalogue/giant-figures.md) was the reference for the head and shoulder light.

The druid’s hem lifts over the leading leg, and the agent shifts the crossbow between both hands. The tribe, household and guards shift weight over each step. The erdlu dips its neck, the kank’s packs follow the shell and the floater’s filaments trail its drift.

## Figures

| Art | Model and details |
|---|---|
| [Doppelganger](sheets/doppelganger.png) | Original. A shadowed face, bent knees, hooked wrists and a long reach. The Shadow is a scale reference. |
| [Dirssa](sheets/dirssa.png) | Ssurran 280 with a heavier build, facial scar, metal rings and the house's teal silk. |
| [Warrior](sheets/warrior.png), [female](sheets/female.png), [chief](sheets/chief.png) | One 280 body with silt markings, bone spines, beaded ornaments and a chief's crown. |
| [Patriarch](sheets/patriarch.png), [matriarch](sheets/matriarch.png), [daughter](sheets/daughter.png) | Human figures 354 and 154 in peacock blue and red with gold and stones. |
| [Spear guard](sheets/guard.png), [crossbow agent](sheets/agent.png) | Caravan Guard 384 in two house outfits. The profile shot includes the departing bolt. |
| [Druid](sheets/druid.png) | Druid of Waters 1448 with a grey mantle, white beard and forked bone staff. |
| [Kivssan](sheets/kivssan.png) | The chief in cold light. Gaps in the indexed drawing let the ground show through, especially at the feet. |
| [Floater](sheets/floater.png) | Original. A ribbed gas sac above trailing feeding filaments. The air elemental gives the scale. |
| [Island giant](sheets/giant.png) | The approved Ravager Beasthead Giant 914 redraw with a shaven human head, bronze skin, bone torque and a red wrap. Compare the Shattered Lands half-giant 2072. |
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

Each packed frame was decoded and checked against its sheet and anchor, with palette conversion for Ravager. The art banks were checked for identical stock picture chunks and individual frames in both object archives and the Shattered Lands portrait collection. Stock comparisons and floor samples appear only in the review composites. No in-game test was run.
